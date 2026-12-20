"""Knowledge-base ingestion: FAQ JSON, Markdown and plain text -> passages."""
import csv
import hashlib
import io
import json
import re
from dataclasses import dataclass, field


@dataclass
class Passage:
    title: str
    text: str
    source: str = "manual"
    tags: list[str] = field(default_factory=list)

    @property
    def passage_id(self) -> str:
        raw = f"{self.source}|{self.title}|{self.text}".encode("utf-8")
        return hashlib.sha1(raw).hexdigest()[:12]

    @property
    def searchable(self) -> str:
        # Title repeated once: a heading match should outrank a body mention.
        return f"{self.title} {self.title} {' '.join(self.tags)} {self.text}"


def chunk_text(text: str, max_chars: int = 700, overlap: int = 120) -> list[str]:
    """Split long text on paragraph/sentence boundaries with overlap."""
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]
    sentences = re.split(r"(?<=[.!؟?])\s+", text)
    chunks, current = [], ""
    for sentence in sentences:
        if len(current) + len(sentence) + 1 <= max_chars:
            current = f"{current} {sentence}".strip()
        else:
            if current:
                chunks.append(current)
            tail = current[-overlap:] if overlap and current else ""
            current = f"{tail} {sentence}".strip() if tail else sentence
            while len(current) > max_chars:  # one very long sentence
                chunks.append(current[:max_chars])
                current = current[max_chars - overlap:]
    if current:
        chunks.append(current)
    return chunks


def ingest_markdown(content: str, source: str = "document.md") -> list[Passage]:
    passages, title, buffer = [], "بدون عنوان", []

    def flush():
        body = "\n".join(buffer).strip()
        for chunk in chunk_text(body):
            passages.append(Passage(title=title, text=chunk, source=source))

    for line in (content or "").splitlines():
        heading = re.match(r"^#{1,6}\s+(.*)", line)
        if heading:
            flush()
            title, buffer = heading.group(1).strip(), []
        else:
            buffer.append(line)
    flush()
    return [p for p in passages if p.text]


def ingest_text(content: str, source: str = "document.txt",
                title: str = "مستند") -> list[Passage]:
    return [Passage(title=title, text=c, source=source)
            for c in chunk_text(content)]


def ingest_faq_json(content: str, source: str = "faq.json") -> list[Passage]:
    data = json.loads(content)
    if isinstance(data, dict):
        data = data.get("faq") or data.get("items") or []
    passages = []
    for item in data:
        question = str(item.get("question") or item.get("q") or "").strip()
        answer = str(item.get("answer") or item.get("a") or "").strip()
        if not answer:
            continue
        tags = item.get("tags") or []
        if isinstance(tags, str):
            tags = [t.strip() for t in tags.split(",") if t.strip()]
        passages.append(Passage(title=question or "سؤال شائع", text=answer,
                                source=source, tags=list(tags)))
    return passages


def ingest_csv(content: str, source: str = "faq.csv") -> list[Passage]:
    passages = []
    for row in csv.DictReader(io.StringIO(content or "")):
        question = (row.get("question") or row.get("q") or "").strip()
        answer = (row.get("answer") or row.get("a") or "").strip()
        if answer:
            passages.append(Passage(title=question or "سؤال شائع",
                                    text=answer, source=source))
    return passages


def ingest_auto(content: str, filename: str = "document.txt") -> list[Passage]:
    name = filename.lower()
    if name.endswith(".json"):
        return ingest_faq_json(content, filename)
    if name.endswith(".csv"):
        return ingest_csv(content, filename)
    if name.endswith((".md", ".markdown")):
        return ingest_markdown(content, filename)
    return ingest_text(content, filename)


def dedupe(passages: list[Passage]) -> list[Passage]:
    seen, out = set(), []
    for passage in passages:
        if passage.passage_id not in seen:
            seen.add(passage.passage_id)
            out.append(passage)
    return out
