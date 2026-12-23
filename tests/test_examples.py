"""Tests for the examples/ quickstart passages and Markdown ingestion.

These run against the same in-memory example data as examples/quickstart.py
and examples/ingest_markdown.py, so the documented behaviour stays true.
"""
import unittest

from support_platform import Passage, SupportEngine
from support_platform.kb import dedupe, ingest_markdown


def example_engine() -> SupportEngine:
    return SupportEngine([
        Passage(title="مواعيد العمل",
                text="مواعيد العمل من السبت إلى الخميس، من الساعة 9 صباحًا "
                     "حتى 9 مساءً، ويوم الجمعة من 2 ظهرًا حتى 9 مساءً.",
                source="example"),
        Passage(title="حجز موعد",
                text="يمكنك حجز موعد باختيار الخدمة واليوم والساعة، "
                     "وسيصلك تأكيد الحجز برسالة.",
                source="example"),
        Passage(title="Payment methods",
                text="We accept cash on arrival, bank cards and mobile "
                     "wallets.",
                source="example"),
    ])


class QuickstartExampleTests(unittest.TestCase):
    def test_arabic_question_answered_with_citation(self):
        answer = example_engine().ask("ما مواعيد العمل؟",
                                      session_id="t1")
        self.assertEqual(answer.decision, "answered")
        self.assertTrue(answer.citations)
        self.assertEqual(answer.citations[0].source, "example")

    def test_english_question_answered(self):
        answer = example_engine().ask(
            "What payment methods do you accept?", session_id="t2")
        self.assertEqual(answer.decision, "answered")
        self.assertIn("cash", answer.text)

    def test_human_request_escalates(self):
        answer = example_engine().ask("عايز أكلم موظف", session_id="t3")
        self.assertEqual(answer.decision, "escalate")
        self.assertIn("explicit_human_request", answer.reasons)


class MarkdownIngestionExampleTests(unittest.TestCase):
    def test_headings_become_titles(self):
        markdown = "# الشحن\nيصل الطلب خلال يومين.\n\n# الإرجاع\n" \
                   "يمكن إرجاع المنتج خلال أربعة عشر يومًا.\n"
        passages = dedupe(ingest_markdown(markdown, source="example.md"))
        self.assertEqual([p.title for p in passages], ["الشحن", "الإرجاع"])

    def test_ingested_passages_are_searchable(self):
        markdown = "# الشحن\nيصل الطلب خلال يومين إلى ثلاثة أيام عمل.\n"
        engine = SupportEngine(
            dedupe(ingest_markdown(markdown, source="example.md")))
        answer = engine.ask("الشحن بياخد قد ايه؟", session_id="t4")
        self.assertEqual(answer.decision, "answered")


if __name__ == "__main__":
    unittest.main()
