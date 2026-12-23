"""Quickstart: build an engine from in-memory passages and ask questions.

Run from the repository root:

    python3 examples/quickstart.py

The passages below are illustrative example data written for this file;
they are not a real business knowledge base.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from support_platform import Passage, SupportEngine  # noqa: E402

PASSAGES = [
    Passage(
        title="مواعيد العمل",
        text="مواعيد العمل من السبت إلى الخميس، من الساعة 9 صباحًا حتى "
             "9 مساءً، ويوم الجمعة من 2 ظهرًا حتى 9 مساءً.",
        source="example",
    ),
    Passage(
        title="حجز موعد",
        text="يمكنك حجز موعد باختيار الخدمة واليوم والساعة، وسيصلك "
             "تأكيد الحجز برسالة.",
        source="example",
    ),
    Passage(
        title="Payment methods",
        text="We accept cash on arrival, bank cards and mobile wallets.",
        source="example",
    ),
]


def main() -> int:
    engine = SupportEngine(PASSAGES)
    questions = [
        "ما مواعيد العمل؟",
        "ازاي احجز موعد؟",
        "عايز أكلم موظف",
        "What payment methods do you accept?",
    ]
    for question in questions:
        answer = engine.ask(question, session_id="quickstart")
        print(f"\nQ: {question}")
        print(f"A [{answer.decision} {answer.confidence:.2f}]: {answer.text}")
        for citation in answer.citations:
            print(f"   [{citation.marker}] {citation.title} "
                  f"({citation.source}, score {citation.score:.2f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
