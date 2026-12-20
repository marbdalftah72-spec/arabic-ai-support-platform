import json
import unittest
from pathlib import Path

from support_platform.analytics import dashboard
from support_platform.engine import (SupportEngine, classify_intent,
                                     extract_contact)
from support_platform.kb import ingest_faq_json
from support_platform.store import Store

DEMO = Path(__file__).resolve().parent.parent / "data" / "demo_kb.json"


def make_engine():
    store = Store(":memory:")
    passages = ingest_faq_json(DEMO.read_text(encoding="utf-8"), "demo_kb.json")
    store.save_passages(passages)
    return SupportEngine(passages, store), store


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.engine, self.store = make_engine()

    def tearDown(self):
        self.store.close()

    def test_hours_answered_with_citation(self):
        a = self.engine.ask("ما مواعيد العمل؟", session_id="t1")
        self.assertEqual(a.decision, "answered")
        self.assertTrue(a.citations)
        self.assertIn("[1]", a.text)

    def test_booking_answered(self):
        a = self.engine.ask("ازاي أحجز موعد؟", session_id="t2")
        self.assertEqual(a.decision, "answered")
        self.assertEqual(a.intent, "booking")

    def test_english_question_answered_in_english_kb(self):
        a = self.engine.ask("What are your opening hours?", session_id="t3")
        self.assertEqual(a.language, "en")
        self.assertEqual(a.decision, "answered")

    def test_unknown_question_escalates(self):
        a = self.engine.ask("ما عاصمة كوكب المريخ؟", session_id="t4")
        self.assertEqual(a.decision, "escalate")
        self.assertIn("low_confidence", a.reasons)

    def test_explicit_human_request_escalates(self):
        a = self.engine.ask("عايز أكلم موظف بشري", session_id="t5")
        self.assertEqual(a.decision, "escalate")
        self.assertIn("explicit_human_request", a.reasons)

    def test_medical_emergency_urgent(self):
        a = self.engine.ask("عندي نزيف وحالة طوارئ", session_id="t6")
        self.assertEqual(a.priority, "urgent")
        self.assertEqual(a.decision, "escalate")

    def test_angry_customer_escalates_high(self):
        a = self.engine.ask("خدمة زفت وأنا غاضب جدًا", session_id="t7")
        self.assertEqual(a.decision, "escalate")
        self.assertIn("negative_sentiment", a.reasons)

    def test_pricing_asks_for_contact(self):
        a = self.engine.ask("ما أسعار الخدمات؟", session_id="t8")
        self.assertEqual(a.intent, "pricing")
        self.assertTrue(a.ask_for_contact)

    def test_lead_captured_from_phone(self):
        a = self.engine.ask("عايز أعرف الأسعار، رقمي 01001234567",
                            session_id="t9")
        self.assertTrue(a.lead_captured)
        self.assertEqual(len(self.store.list_leads()), 1)

    def test_lead_captured_from_email(self):
        a = self.engine.ask("ابعتولي الأسعار على test@example.com",
                            session_id="t10")
        self.assertTrue(a.lead_captured)

    def test_escalation_row_written(self):
        self.engine.ask("سؤال غامض تمامًا عن الفضاء", session_id="t11")
        self.assertTrue(self.store.list_escalations())

    def test_confidence_between_zero_and_one(self):
        a = self.engine.ask("مواعيد العمل", session_id="t12")
        self.assertGreaterEqual(a.confidence, 0)
        self.assertLessEqual(a.confidence, 1)

    def test_classify_intents(self):
        self.assertEqual(classify_intent("بكام الخدمة؟"), "pricing")
        self.assertEqual(classify_intent("عندي مشكلة في الطلب"), "support")
        self.assertEqual(classify_intent("مرحبًا"), "general")

    def test_extract_contact(self):
        self.assertEqual(extract_contact("a@b.com"), "a@b.com")
        self.assertIsNone(extract_contact("لا يوجد رقم هنا"))


class AnalyticsTests(unittest.TestCase):
    def test_dashboard_counts(self):
        engine, store = make_engine()
        engine.ask("ما مواعيد العمل؟", session_id="a1")
        engine.ask("سؤال فضائي غامض", session_id="a2")
        engine.ask("الأسعار؟ رقمي 01009998877", session_id="a3")
        data = dashboard(store)
        self.assertEqual(data["questions"], 3)
        self.assertGreaterEqual(data["answered"], 1)
        self.assertGreaterEqual(data["escalated"], 1)
        self.assertEqual(data["leads"], 1)
        self.assertIn("low_confidence", data["escalation_reasons"])
        self.assertTrue(data["kb_gap_terms"])
        store.close()

    def test_feedback_satisfaction(self):
        engine, store = make_engine()
        a = engine.ask("ما مواعيد العمل؟", session_id="f1")
        store.add_feedback(a.message_id, True)
        store.add_feedback(a.message_id, False)
        self.assertEqual(dashboard(store)["satisfaction_rate"], 0.5)
        store.close()


if __name__ == "__main__":
    unittest.main()
