import unittest

from support_platform.normalize import detect_language, normalize_text, tokenize
from support_platform.tfidf import TfidfIndex


class NormalizeTests(unittest.TestCase):
    def test_alef_variants_unified(self):
        self.assertEqual(normalize_text("أحمد إبراهيم آدم"), "احمد ابراهيم ادم")

    def test_ta_marbuta_and_ya(self):
        self.assertEqual(normalize_text("مدرسة كبرى"), "مدرسه كبري")

    def test_diacritics_removed(self):
        self.assertEqual(normalize_text("مَرْحَبًا"), "مرحبا")

    def test_tatweel_removed(self):
        self.assertEqual(normalize_text("مرحبـــا"), "مرحبا")

    def test_eastern_numerals(self):
        self.assertEqual(normalize_text("الساعة ٩ و ٣٠"), "الساعه 9 و 30")

    def test_stopwords_removed(self):
        self.assertNotIn("في", tokenize("الحجز في العيادة"))

    def test_definite_article_stemmed(self):
        self.assertIn("حجز", tokenize("الحجز"))

    def test_english_lowercase(self):
        self.assertIn("booking", tokenize("Booking NOW"))

    def test_detect_arabic(self):
        self.assertEqual(detect_language("ما مواعيد العمل؟"), "ar")

    def test_detect_english(self):
        self.assertEqual(detect_language("What are your hours?"), "en")

    def test_detect_unknown(self):
        self.assertEqual(detect_language("123 ?!"), "unknown")


class TfidfTests(unittest.TestCase):
    def setUp(self):
        self.index = TfidfIndex().fit([
            "مواعيد العمل من السبت الى الخميس",
            "حجز موعد في العيادة",
            "اسعار الخدمات والدفع بالبطاقة",
            "booking an appointment online",
        ])

    def test_len(self):
        self.assertEqual(len(self.index), 4)

    def test_search_finds_hours(self):
        hits = self.index.search("ما مواعيد العمل؟")
        self.assertTrue(hits)
        self.assertEqual(hits[0].index, 0)

    def test_search_finds_booking_arabic(self):
        self.assertEqual(self.index.search("ازاي احجز موعد")[0].index, 1)

    def test_search_finds_english(self):
        self.assertEqual(self.index.search("book appointment")[0].index, 3)

    def test_scores_sorted_descending(self):
        hits = self.index.search("موعد حجز عيادة")
        scores = [h.score for h in hits]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_unseen_query_returns_empty(self):
        self.assertEqual(self.index.search("كوكب المريخ الفضائي"), [])

    def test_min_score_filters(self):
        self.assertEqual(self.index.search("مواعيد", min_score=0.99), [])

    def test_cosine_identical_is_one(self):
        vec = self.index.transform("مواعيد العمل")
        self.assertAlmostEqual(TfidfIndex.cosine(vec, vec), 1.0, places=5)

    def test_cosine_empty_is_zero(self):
        self.assertEqual(TfidfIndex.cosine({}, {"a": 1.0}), 0.0)

    def test_rare_term_idf_higher(self):
        index = TfidfIndex().fit(["حجز موعد", "حجز عيادة", "حجز سعر"])
        self.assertGreater(index.idf["موعد"], index.idf["حجز"])

    def test_explain_returns_contributions(self):
        pairs = self.index.explain("مواعيد العمل", 0)
        self.assertTrue(pairs)
        self.assertGreater(pairs[0][1], 0)

    def test_matched_terms_reported(self):
        hit = self.index.search("مواعيد العمل")[0]
        self.assertIn("مواعيد", hit.matched_terms)


if __name__ == "__main__":
    unittest.main()
