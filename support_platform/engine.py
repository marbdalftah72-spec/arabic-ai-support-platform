"""Answer drafting with citations, lead capture and human-escalation rules.

Retrieval-based by design: every factual sentence in an answer is copied from
a retrieved knowledge-base passage and carries a citation. Nothing is
generated from a language model, so the system cannot invent policy.
"""
import re
from dataclasses import dataclass, field

from .kb import Passage
from .normalize import detect_language, normalize_text, tokenize
from .store import Store
from .tfidf import TfidfIndex

EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE_RE = re.compile(r"(?:\+?20)?0?1[0125]\d{8}|\+?\d[\d\s-]{8,}\d")

HUMAN_REQUEST = ("موظف", "انسان", "بشر", "خدمه عملاء", "اكلم حد", "human",
                 "agent", "real person", "representative")
SENSITIVE = {
    "legal": ("محامي", "قضيه", "محكمه", "legal", "lawsuit", "lawyer"),
    "medical_emergency": ("طوارئ", "نزيف", "اغماء", "emergency", "bleeding"),
    "payment_dispute": ("خصم مرتين", "سرقه", "نصب", "charged twice", "fraud"),
    "refund": ("استرداد", "استرجاع فلوس", "refund", "money back"),
}
ANGRY = ("زفت", "قرف", "غاضب", "مستفز", "terrible", "angry", "furious",
         "اسوا", "worst")
INTENTS = {
    "pricing": ("سعر", "اسعار", "تكلفه", "بكام", "price", "cost", "pricing"),
    "booking": ("حجز", "احجز", "موعد", "booking", "appointment", "reserve"),
    "demo": ("تجربه", "عرض", "demo", "trial"),
    "purchase": ("اشتري", "شراء", "اطلب", "buy", "order", "purchase"),
    "support": ("مشكله", "عطل", "لا يعمل", "problem", "broken", "error"),
}


@dataclass
class Citation:
    marker: int
    passage_id: str
    title: str
    source: str
    excerpt: str
    score: float


@dataclass
class Answer:
    text: str
    confidence: float
    decision: str                      # "answered" | "escalate"
    reasons: list[str] = field(default_factory=list)
    citations: list[Citation] = field(default_factory=list)
    intent: str = "general"
    language: str = "ar"
    lead_captured: bool = False
    ask_for_contact: bool = False
    priority: str = "normal"
    message_id: int | None = None
    conversation_id: int | None = None


def classify_intent(text: str) -> str:
    norm = normalize_text(text)
    for intent, words in INTENTS.items():
        if any(w in norm for w in words):
            return intent
    return "general"


def extract_contact(text: str) -> str | None:
    email = EMAIL_RE.search(text or "")
    if email:
        return email.group(0)
    phone = PHONE_RE.search(re.sub(r"[()]", "", text or ""))
    if phone:
        digits = re.sub(r"\D", "", phone.group(0))
        if len(digits) >= 10:
            return digits
    return None


def _best_sentences(passage: Passage, query_tokens: set[str],
                    limit: int = 2) -> list[str]:
    sentences = [s.strip() for s in re.split(r"(?<=[.!؟?])\s+", passage.text)
                 if s.strip()]
    if not sentences:
        return [passage.text]
    scored = sorted(
        sentences,
        key=lambda s: len(query_tokens & set(tokenize(s))),
        reverse=True)
    chosen = [s for s in scored[:limit]
              if query_tokens & set(tokenize(s))] or scored[:1]
    # Keep original order for readability.
    return [s for s in sentences if s in chosen]


class SupportEngine:
    def __init__(self, passages: list[Passage], store: Store | None = None,
                 answer_threshold: float = 0.16) -> None:
        self.passages = list(passages)
        self.index = TfidfIndex().fit([p.searchable for p in self.passages])
        self.store = store
        self.answer_threshold = answer_threshold

    def rebuild(self, passages: list[Passage]) -> None:
        self.passages = list(passages)
        self.index = TfidfIndex().fit([p.searchable for p in self.passages])

    def _escalation_reasons(self, question: str, confidence: float,
                            streak: int) -> tuple[list[str], str]:
        norm = normalize_text(question)
        reasons, priority = [], "normal"
        if any(w in norm for w in HUMAN_REQUEST):
            reasons.append("explicit_human_request")
        for label, words in SENSITIVE.items():
            if any(w in norm for w in words):
                reasons.append(f"sensitive:{label}")
                if label == "medical_emergency":
                    priority = "urgent"
        if any(w in norm for w in ANGRY):
            reasons.append("negative_sentiment")
            priority = "high" if priority == "normal" else priority
        if confidence < self.answer_threshold:
            reasons.append("low_confidence")
        if streak >= 2:
            reasons.append("repeated_unanswered")
        return reasons, priority

    def ask(self, question: str, session_id: str = "demo",
            channel: str = "widget", name: str = "") -> Answer:
        question = (question or "").strip()
        language = detect_language(question)
        intent = classify_intent(question)
        hits = self.index.search(question, top_k=3)
        confidence = hits[0].score if hits else 0.0

        conversation_id, streak = None, 0
        if self.store is not None:
            conversation_id = self.store.conversation_for(session_id, channel)
            streak = self.store.unanswered_streak(conversation_id)
            self.store.add_message(conversation_id, "user", question)

        reasons, priority = self._escalation_reasons(question, confidence, streak)
        contact = extract_contact(question)
        lead_captured = False
        if contact and self.store is not None:
            lead_captured = self.store.save_lead(
                contact, intent if intent != "general" else "contact",
                name=name, note=question[:300])
        elif contact:
            lead_captured = True
        ask_for_contact = intent in ("pricing", "booking", "demo", "purchase") \
            and not contact

        citations: list[Citation] = []
        if reasons:
            decision = "escalate"
            if language == "en":
                text = ("I could not answer this confidently from our help "
                        "content, so I have passed it to a human teammate. "
                        "Please leave your phone or email and we will follow up.")
            else:
                text = ("مش قادر أجاوب على السؤال ده بثقة من محتوى المساعدة "
                        "المتاح، فحوّلته لزميل بشري يكمل معاك. سيب رقم "
                        "موبايلك أو إيميلك وهنرجع لك.")
            # Still show the closest passage as a hint when one exists.
            if hits and confidence >= 0.08:
                p = self.passages[hits[0].index]
                citations.append(Citation(1, p.passage_id, p.title, p.source,
                                          p.text[:220], hits[0].score))
        else:
            decision = "answered"
            query_tokens = set(tokenize(question))
            lines = []
            strong = [h for h in hits
                      if h.score >= max(self.answer_threshold,
                                        confidence * 0.65)][:2]
            for marker, hit in enumerate(strong, 1):
                passage = self.passages[hit.index]
                for sentence in _best_sentences(passage, query_tokens):
                    lines.append(f"{sentence} [{marker}]")
                citations.append(Citation(marker, passage.passage_id,
                                          passage.title, passage.source,
                                          passage.text[:220], hit.score))
            text = " ".join(lines)
            if ask_for_contact:
                text += (" لو حابب أكمل معاك خطوة بخطوة، سيب رقم موبايلك "
                         "أو إيميلك." if language != "en" else
                         " Leave your phone or email and I will follow up.")
            if lead_captured:
                text += (" تم تسجيل بيانات التواصل، شكرًا لك."
                         if language != "en" else
                         " Your contact details were saved, thank you.")

        answer = Answer(text=text, confidence=round(confidence, 4),
                        decision=decision, reasons=reasons,
                        citations=citations, intent=intent, language=language,
                        lead_captured=lead_captured,
                        ask_for_contact=ask_for_contact, priority=priority,
                        conversation_id=conversation_id)
        if self.store is not None and conversation_id is not None:
            answer.message_id = self.store.add_message(
                conversation_id, "assistant", text, confidence=confidence,
                decision=decision,
                citations=[vars(c) for c in citations])
            if decision == "escalate":
                self.store.add_escalation(conversation_id,
                                          ",".join(reasons), priority)
        return answer
