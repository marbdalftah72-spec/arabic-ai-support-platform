"""Algorithms lab: inspect the retrieval math behind the platform.

Run from the repository root:

    python3 examples/algorithms_lab.py

This lab uses only the public pieces already in ``support_platform``:
Arabic/English normalization and tokenization (``normalize.py``) and the
from-scratch TF-IDF index with cosine search (``tfidf.py``). It prints
each intermediate step so the ranking is auditable, and it self-checks
that the per-term ``explain()`` contributions add up to the hit score.

The passages below are illustrative example data written for this file;
they are not a real business knowledge base.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from support_platform.normalize import normalize_text, tokenize  # noqa: E402
from support_platform.tfidf import TfidfIndex  # noqa: E402

PASSAGES = [
    "مواعيد العمل من السبت إلى الخميس، من الساعة 9 صباحا حتى 9 مساء",
    "يمكنك حجز موعد باختيار الخدمة واليوم والساعة، وسيصلك تأكيد الحجز",
    "We accept cash on arrival, bank cards and mobile wallets",
    "سياسة الإلغاء: يمكن إلغاء الحجز قبل الموعد بساعتين دون رسوم",
]

QUERY = "ازاي ألغي الحجز قبل الموعد؟"


def main() -> int:
    print("1) Normalization (letter variants, digits, diacritics unified)")
    sample = "الإلغاءُ قبلَ المَوْعِدِ بـ٢ ساعة"
    print(f"   raw:        {sample}")
    print(f"   normalized: {normalize_text(sample)}")
    print(f"   tokens:     {tokenize(sample)}")

    print("\n2) Indexing (sublinear TF, smoothed IDF, L2-normalized vectors)")
    index = TfidfIndex().fit(PASSAGES)
    print(f"   documents:  {len(index)}")
    print(f"   vocabulary: {len(index.vocabulary)} terms")
    rarest = sorted(index.idf.items(), key=lambda kv: kv[1], reverse=True)[:5]
    print("   highest-IDF (rarest) terms:")
    for term, weight in rarest:
        print(f"     {term}: idf={weight:.4f}")

    print(f"\n3) Cosine search for: {QUERY}")
    print(f"   query tokens: {tokenize(QUERY)}")
    hits = index.search(QUERY, top_k=3)
    for hit in hits:
        print(f"   doc {hit.index}  score={hit.score:.6f}  "
              f"matched={hit.matched_terms}")
        print(f"     {PASSAGES[hit.index]}")

    print("\n4) Explain the top hit (per-term contribution to the score)")
    if hits:
        top = hits[0]
        contributions = index.explain(QUERY, top.index)
        for term, value in contributions:
            print(f"   {term}: {value:.6f}")
        total = sum(value for _, value in contributions)
        print(f"   sum of contributions = {total:.6f} "
              f"(hit score = {top.score:.6f})")
        # The explanation must reconstruct the score (rounding aside).
        assert abs(total - top.score) < 1e-5, "explain() must sum to score"
        # Cosine of a vector with itself is 1; with an empty vector, 0.
        vec = index.transform(QUERY)
        assert abs(TfidfIndex.cosine(vec, vec) - 1.0) < 1e-9
        assert TfidfIndex.cosine(vec, {}) == 0.0
        print("   self-checks passed: explain sums to score, "
              "cosine(v, v) = 1, cosine(v, {}) = 0")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
