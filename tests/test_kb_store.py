import json
import unittest

from support_platform.kb import (Passage, chunk_text, dedupe, ingest_auto,
                                 ingest_csv, ingest_faq_json, ingest_markdown)
from support_platform.store import Store


class KbTests(unittest.TestCase):
    def test_chunk_short_text(self):
        self.assertEqual(chunk_text("نص قصير"), ["نص قصير"])

    def test_chunk_empty(self):
        self.assertEqual(chunk_text("  "), [])

    def test_chunk_long_splits(self):
        text = " ".join(f"جملة رقم {i} عن الحجز والمواعيد." for i in range(60))
        chunks = chunk_text(text, max_chars=300)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(c) <= 420 for c in chunks))

    def test_markdown_headings_become_titles(self):
        passages = ingest_markdown("# الشحن\nالتوصيل يومين.\n# الدفع\nنقبل البطاقة.")
        self.assertEqual([p.title for p in passages], ["الشحن", "الدفع"])

    def test_faq_json(self):
        content = json.dumps([{"question": "س؟", "answer": "ج.",
                               "tags": ["حجز"]}])
        passages = ingest_faq_json(content)
        self.assertEqual(len(passages), 1)
        self.assertEqual(passages[0].tags, ["حجز"])

    def test_faq_json_skips_empty_answer(self):
        self.assertEqual(ingest_faq_json('[{"question":"س","answer":""}]'), [])

    def test_csv_ingest(self):
        passages = ingest_csv("question,answer\nس؟,ج.\n")
        self.assertEqual(len(passages), 1)

    def test_auto_dispatch_by_extension(self):
        self.assertEqual(len(ingest_auto("# عنوان\nنص", "a.md")), 1)
        self.assertEqual(len(ingest_auto('[{"answer":"ج"}]', "a.json")), 1)

    def test_dedupe(self):
        p = Passage("عنوان", "نص")
        self.assertEqual(len(dedupe([p, p, Passage("آخر", "نص2")])), 2)

    def test_passage_id_stable(self):
        self.assertEqual(Passage("t", "x").passage_id,
                         Passage("t", "x").passage_id)


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.store = Store(":memory:")

    def tearDown(self):
        self.store.close()

    def test_save_and_load_passages(self):
        self.assertEqual(self.store.save_passages([Passage("أ", "نص")]), 1)
        self.assertEqual(len(self.store.load_passages()), 1)

    def test_duplicate_passage_ignored(self):
        p = Passage("أ", "نص")
        self.store.save_passages([p])
        self.assertEqual(self.store.save_passages([p]), 0)

    def test_conversation_reused_per_session(self):
        a = self.store.conversation_for("s1")
        b = self.store.conversation_for("s1")
        c = self.store.conversation_for("s2")
        self.assertEqual(a, b)
        self.assertNotEqual(a, c)

    def test_lead_deduped_by_contact_intent(self):
        self.assertTrue(self.store.save_lead("01001234567", "pricing"))
        self.assertFalse(self.store.save_lead("01001234567", "pricing"))
        self.assertTrue(self.store.save_lead("01001234567", "booking"))

    def test_escalation_saved(self):
        conv = self.store.conversation_for("s1")
        self.store.add_escalation(conv, "low_confidence", "high")
        rows = self.store.list_escalations()
        self.assertEqual(rows[0]["priority"], "high")

    def test_unanswered_streak(self):
        conv = self.store.conversation_for("s1")
        self.store.add_message(conv, "assistant", "x", decision="escalate")
        self.store.add_message(conv, "assistant", "y", decision="escalate")
        self.assertEqual(self.store.unanswered_streak(conv), 2)
        self.store.add_message(conv, "assistant", "z", decision="answered")
        self.assertEqual(self.store.unanswered_streak(conv), 0)


if __name__ == "__main__":
    unittest.main()
