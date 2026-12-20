"""Render the 4 LinkedIn images (2400x1800) from real project data."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from support_platform.analytics import dashboard
from support_platform.engine import SupportEngine
from support_platform.kb import ingest_faq_json
from support_platform.store import Store

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "images"
W, H = 2400, 1800
BG, CARD, LINE = (13, 22, 40), (24, 38, 63), (51, 71, 105)
CYAN, TEAL, GREEN, AMBER, RED = (56, 189, 248), (45, 212, 191), (74, 222, 128), (251, 191, 36), (248, 113, 113)
WHITE, MUTED = (241, 245, 249), (148, 163, 184)
EN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
ENB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
AR = "/usr/share/fonts/truetype/noto/NotoSansArabic-Regular.ttf"
ARB = "/usr/share/fonts/truetype/noto/NotoKufiArabic-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def canvas(title, subtitle):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 18], fill=CYAN)
    d.text((110, 80), title, font=font(ENB, 92), fill=WHITE)
    d.text((112, 205), subtitle, font=font(EN, 44), fill=MUTED)
    return img, d


def card(d, box, fill=CARD, outline=LINE, radius=28):
    d.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=3)


def wrap(d, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = f"{line} {word}".strip()
        if d.textlength(trial, font=fnt) <= max_width:
            line = trial
        else:
            lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def para(d, xy, text, fnt, fill, max_width, leading=1.35):
    x, y = xy
    for line in wrap(d, text, fnt, max_width):
        d.text((x, y), line, font=fnt, fill=fill)
        y += int(fnt.size * leading)
    return y


def ar(d, xy_right, text, size, fill=WHITE, bold=False):
    d.text(xy_right, text, font=font(ARB if bold else AR, size), fill=fill,
           anchor="ra", direction="rtl", language="ar")


def pill(d, xy, text, color):
    fnt = font(ENB, 36)
    width = d.textlength(text, font=fnt) + 56
    x, y = xy
    d.rounded_rectangle([x, y, x + width, y + 68], radius=34,
                        fill=(16, 42, 67), outline=color, width=3)
    d.text((x + 28, y + 13), text, font=fnt, fill=color)
    return x + width + 24


# ---------------------------------------------------------------- demo run
def demo_stats():
    store = Store(":memory:")
    passages = ingest_faq_json(
        (ROOT / "data" / "demo_kb.json").read_text(encoding="utf-8"),
        "demo_kb.json")
    store.save_passages(passages)
    engine = SupportEngine(passages, store)
    questions = [
        "ما مواعيد العمل؟", "ازاي أحجز موعد؟", "ما أسعار الخدمات؟",
        "ما طرق الدفع؟", "هل يوجد توصيل؟", "أين العنوان؟",
        "كيف أتابع طلبي؟", "هل توجد خصومات للطلاب؟", "كيف ألغي الحجز؟",
        "هل الخدمة متاحة أونلاين؟", "ما مدة الجلسة؟", "هل توجد باقات شهرية؟",
        "What are your opening hours?", "How do I book an appointment?",
        "What payment methods do you accept?",
        "عايز أعرف الأسعار، رقمي 01001234567",
        "ابعتولي تفاصيل الحجز على demo@example.com",
        "عايز أكلم موظف بشري", "ما عاصمة كوكب المريخ؟",
        "خدمة سيئة وأنا غاضب", "عايز استرداد فلوسي فورًا",
        "ما سياسة الاستبدال؟", "كيف أتواصل مع خدمة العملاء؟",
        "سؤال عن رحلات الفضاء والكواكب",
    ]
    for i, q in enumerate(questions):
        engine.ask(q, session_id=f"img-{i}")
    return dashboard(store)


STATS = demo_stats()

# ---------------------------------------------------------------- image 1
img, d = canvas("Arabic Customer-Support Platform",
                "Cited answers from your own help content — or a human, never a guess")
kpis = [("18", "demo KB passages"), ("62", "tests passing"),
        ("0", "API keys needed"), ("4", "ingest formats")]
for i, (num, label) in enumerate(kpis):
    x = 110 + i * 560
    card(d, [x, 330, x + 510, 560])
    d.text((x + 45, 365), num, font=font(ENB, 110), fill=CYAN)
    d.text((x + 45, 495), label, font=font(EN, 40), fill=MUTED)

card(d, [110, 640, 1330, 1690])
d.text((170, 690), "Built end to end", font=font(ENB, 58), fill=WHITE)
features = [
    ("Knowledge-base ingestion", "FAQ JSON, CSV, Markdown, text — chunked, deduped"),
    ("TF-IDF from scratch", "Arabic normalization, hand-written index, cosine rank"),
    ("Citations on every answer", "Each sentence traced to its source passage [1] [2]"),
    ("Human escalation rules", "Low confidence, sensitive topics, angry customers"),
    ("Lead capture", "Pricing and booking intents collect phone or email"),
    ("Analytics + RTL admin", "Resolution rate, KB gaps, leads, escalation queue"),
]
y = 800
for title, desc in features:
    d.ellipse([170, y + 14, 198, y + 42], fill=TEAL)
    d.text((230, y), title, font=font(ENB, 46), fill=WHITE)
    d.text((230, y + 62), desc, font=font(EN, 38), fill=MUTED)
    y += 148

card(d, [1410, 640, 2290, 1690], fill=(18, 32, 54))
d.rounded_rectangle([1410, 640, 2290, 770], radius=28, fill=(2, 105, 161))
ar(d, (2220, 668), "مساعد الدعم", 52, WHITE, bold=True)
# user bubble
card(d, [1690, 830, 2220, 960], fill=(3, 105, 161), outline=(3, 105, 161))
ar(d, (2170, 862), "ما مواعيد العمل؟", 48)
# bot bubble
card(d, [1480, 1000, 2070, 1455], fill=(38, 55, 82), outline=(38, 55, 82))
lines = ["مواعيد العمل التجريبية", "من السبت إلى الخميس،", "من 9 صباحًا حتى 9 مساءً،", "والجمعة من 2 ظهرًا."]
yy = 1035
for line in lines:
    ar(d, (2010, yy), line, 44)
    yy += 72
ar(d, (2010, yy + 16), "المصدر: ما هي مواعيد العمل؟", 36, CYAN)
x = 1480
x = pill(d, (x, 1490), "answered", GREEN)
x = pill(d, (x, 1490), "confidence 0.52", CYAN)
pill(d, (1480, 1590), "citation [1] attached", TEAL)
img.save(OUT / "01_cover.png")

# ---------------------------------------------------------------- image 2
img, d = canvas("How an answer is produced",
                "Retrieval pipeline — every step inspectable, nothing invented")
steps = [
    ("1  INGEST", CYAN, ["FAQ JSON / CSV", "Markdown headings", "plain text",
                          "chunk + overlap", "hash dedupe"]),
    ("2  NORMALIZE", TEAL, ["alef variants unified", "ta marbuta unified", "diacritics removed",
                            "Eastern numerals", "light stemming"]),
    ("3  TF-IDF", GREEN, ["sublinear TF", "smoothed IDF",
                                "L2-normalized", "sparse vectors",
                                "written from scratch"]),
    ("4  RANK", AMBER, ["cosine similarity", "top-3 passages",
                        "matched terms", "per-term score", "explanation"]),
    ("5  DECIDE", RED, ["confidence gate", "sensitive topics",
                        "human request", "sentiment check",
                        "answer or escalate"]),
]
for i, (title, color, items) in enumerate(steps):
    x = 90 + i * 452
    card(d, [x, 380, x + 412, 1080])
    d.rounded_rectangle([x, 380, x + 412, 500], radius=28, fill=(16, 42, 67))
    d.text((x + 34, 415), title, font=font(ENB, 44), fill=color)
    yy = 545
    for item in items:
        d.ellipse([x + 36, yy + 16, x + 58, yy + 38], fill=color)
        para(d, (x + 78, yy), item, font(EN, 38), WHITE, 310)
        yy += 104
    if i < 4:
        d.text((x + 412, 690), "›", font=font(ENB, 90), fill=MUTED)

card(d, [110, 1170, 1130, 1690])
d.text((170, 1220), "The math, in the open", font=font(ENB, 54), fill=WHITE)
for i, line in enumerate([
        "tf(t)  = 1 + ln(count)",
        "idf(t) = ln((1 + N) / (1 + df)) + 1",
        "score  = cosine(query, passage)"]):
    d.text((170, 1320 + i * 78), line, font=font(MONO, 40), fill=CYAN)
d.text((170, 1565), "Title terms are weighted: a heading match",
       font=font(EN, 40), fill=MUTED)
d.text((170, 1620), "outranks a passing body mention.",
       font=font(EN, 40), fill=MUTED)

card(d, [1210, 1170, 2290, 1690])
d.text((1270, 1220), "Two exits only", font=font(ENB, 54), fill=WHITE)
y = 1310
for color, title, desc in [
        (GREEN, "ANSWERED", "sentences copied from passages, each with [1] [2]"),
        (RED, "ESCALATED", "human queue: reason + priority attached")]:
    x = pill(d, (1270, y), title, color)
    para(d, (1270, y + 88), desc, font(EN, 40), WHITE, 950)
    y += 200
img.save(OUT / "02_pipeline.png")

# ---------------------------------------------------------------- image 3
img, d = canvas("Escalation rules + lead capture",
                "The system knows when to stop answering and start helping")
card(d, [110, 340, 1400, 1690])
d.text((170, 390), "Route to a human when…", font=font(ENB, 56), fill=WHITE)
rules = [
    ("explicit_human_request", "«عايز أكلم موظف»", "normal", CYAN),
    ("low_confidence", "best passage score < 0.16", "normal", AMBER),
    ("sensitive: refund / legal", "money disputes, lawyers, courts", "normal", AMBER),
    ("sensitive: medical_emergency", "طوارئ / نزيف / إغماء", "URGENT", RED),
    ("negative_sentiment", "angry wording detected", "high", RED),
    ("repeated_unanswered", "2 escalations in a row, same session", "normal", CYAN),
]
y = 520
for reason, example, priority, color in rules:
    d.text((170, y), reason, font=font(MONO, 42), fill=color)
    d.text((170, y + 58), example, font=font(EN, 40), fill=MUTED)
    pill(d, (1080, y + 6), priority, color)
    y += 188

card(d, [1480, 340, 2290, 1040])
d.text((1540, 390), "Lead capture", font=font(ENB, 56), fill=WHITE)
para(d, (1540, 480),
     "Pricing, booking, demo and purchase intents ask for a phone or email. "
     "Contacts inside the message are extracted and stored once per "
     "contact + intent.", font(EN, 42), WHITE, 690, leading=1.4)
x = 1540
for label in ("pricing", "booking", "demo"):
    x = pill(d, (x, 820), label, TEAL)
pill(d, (1540, 920), "purchase", TEAL)

card(d, [1480, 1110, 2290, 1690], fill=(18, 32, 54))
ar(d, (2220, 1150), "عايز أعرف الأسعار، رقمي 01001234567", 40)
para(d, (1540, 1280), "intent = pricing", font(MONO, 42), CYAN, 700)
para(d, (1540, 1360), "contact extracted + saved", font(MONO, 42), GREEN, 700)
para(d, (1540, 1440), "answer cited from KB [1]", font(MONO, 42), TEAL, 700)
ar(d, (2220, 1550), "تم تسجيل بيانات التواصل، شكرًا لك.", 42, GREEN)
img.save(OUT / "03_escalation_leads.png")

# ---------------------------------------------------------------- image 4
img, d = canvas("Analytics dashboard",
                "Scripted demo session — 24 questions against the labeled demo KB")
s = STATS
kpis = [(str(s["questions"]), "questions"), (str(s["answered"]), "answered"),
        (str(s["escalated"]), "escalated"), (str(s["leads"]), "leads captured")]
for i, (num, label) in enumerate(kpis):
    x = 110 + i * 560
    card(d, [x, 330, x + 510, 560])
    d.text((x + 45, 365), num, font=font(ENB, 110), fill=CYAN)
    d.text((x + 45, 495), label, font=font(EN, 40), fill=MUTED)

card(d, [110, 640, 1400, 1690])
d.text((170, 690), "Resolution without a human", font=font(ENB, 54), fill=WHITE)
pct = round(s["resolution_rate"] * 100)
d.text((170, 790), f"{pct}%", font=font(ENB, 150), fill=GREEN)
d.rounded_rectangle([170, 1010, 1340, 1080], radius=35, fill=(38, 55, 82))
d.rounded_rectangle([170, 1010, 170 + int(1170 * s["resolution_rate"]), 1080],
                    radius=35, fill=GREEN)
d.text((170, 1130), f"average confidence {s['avg_confidence']:.2f}",
       font=font(EN, 44), fill=MUTED)
d.text((170, 1240), "Escalation reasons", font=font(ENB, 50), fill=WHITE)
y = 1340
for reason, count in list(s["escalation_reasons"].items())[:4]:
    d.text((170, y), reason, font=font(MONO, 42), fill=AMBER)
    d.text((1250, y), str(count), font=font(ENB, 46), fill=WHITE)
    y += 84

card(d, [1480, 640, 2290, 1690])
d.text((1540, 690), "Knowledge-base gaps", font=font(ENB, 54), fill=WHITE)
para(d, (1540, 780),
     "Terms customers asked about that the KB could not answer — "
     "your next help articles, ranked.", font(EN, 42), MUTED, 690, leading=1.4)
y = 1010
for term, count in s["kb_gap_terms"][:6]:
    ar(d, (2050, y), term, 46, CYAN)
    d.text((2130, y + 6), f"×{count}", font=font(ENB, 44), fill=WHITE)
    y += 92
para(d, (1540, y + 10), "Plus leads by intent, satisfaction "
     "and daily volume from SQLite.", font(EN, 40), MUTED, 690, leading=1.35)
img.save(OUT / "04_analytics.png")

print("stats:", {k: s[k] for k in ("questions", "answered", "escalated",
                                  "leads", "resolution_rate",
                                  "avg_confidence")})
print("images written to", OUT)
