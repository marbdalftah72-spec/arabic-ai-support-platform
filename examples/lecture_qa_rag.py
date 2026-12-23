"""Lecture QA with retrieval-grounded answers (extractive RAG pattern).

Run from the repository root:

    python3 examples/lecture_qa_rag.py

This example reuses the same engine as ``examples/quickstart.py`` but with
lecture-note passages instead of a support knowledge base. It shows the
three contracts that make retrieval-augmented QA trustworthy:

1. Grounding   -- every answer sentence is copied from a retrieved
                  passage and printed with its citation marker.
2. Coverage    -- a question the notes cannot support is not answered
                  from thin air; the engine escalates instead.
3. Provenance  -- each citation names the lecture section it came from,
                  so a reader can open the source and check the claim.

Honest scope: this is extractive TF-IDF retrieval over the passages
below, not a generative language model. The lecture notes are short
illustrative example data written for this file, not real course
material. To use your own notes, ingest them first (see
``examples/ingest_markdown.py``: Markdown headings become passage
titles) and ask questions against the ingested passages.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from support_platform import Passage, SupportEngine  # noqa: E402

LECTURE_PASSAGES = [
    Passage(
        title="Lecture 1 - What TF-IDF measures",
        text="TF-IDF weights a term by how often it appears in one "
             "document compared with how many documents contain it. "
             "Rare, specific terms therefore carry more weight than "
             "words that appear everywhere.",
        source="lecture-notes-example",
    ),
    Passage(
        title="Lecture 1 - Cosine similarity",
        text="Cosine similarity compares two TF-IDF vectors by the "
             "angle between them, so a long document and a short "
             "question can still match when they use the same "
             "important terms.",
        source="lecture-notes-example",
    ),
    Passage(
        title="المحاضرة ٢ - التطبيع العربي",
        text="التطبيع العربي يوحّد صور الحروف ويزيل التشكيل والتطويل "
             "قبل الفهرسة، حتى تتطابق صيغ الكلمة الواحدة عند البحث "
             "مهما اختلفت طريقة كتابتها.",
        source="lecture-notes-example",
    ),
    Passage(
        title="Lecture 2 - Why citations matter",
        text="A grounded answer cites the passage each sentence came "
             "from. If no retrieved passage supports an answer, the "
             "system should say so instead of inventing one.",
        source="lecture-notes-example",
    ),
]

QUESTIONS = [
    "What does TF-IDF measure?",
    "Why use cosine similarity for a short question?",
    "ما فائدة التطبيع العربي قبل الفهرسة؟",
    # Not covered by the notes above: expect escalation, not invention.
    "What is the exam date for this course?",
]


def main() -> int:
    engine = SupportEngine(LECTURE_PASSAGES)
    for question in QUESTIONS:
        answer = engine.ask(question, session_id="lecture-qa")
        print(f"\nQ: {question}")
        print(f"A [{answer.decision} {answer.confidence:.2f}]: {answer.text}")
        for citation in answer.citations:
            print(f"   [{citation.marker}] {citation.title} "
                  f"({citation.source}, score {citation.score:.2f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
