# Algorithms lab

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

How retrieval works in this platform, step by step, with a runnable lab
that prints every intermediate value:

```bash
python3 examples/algorithms_lab.py
```

Everything below describes the code as it exists in
`support_platform/normalize.py` and `support_platform/tfidf.py`
(standard library only, implemented from scratch).

## 1. Normalization and tokenization

`normalize_text()` prepares Arabic and English text for matching:

- Unicode NFKC normalization, then lowercasing and whitespace collapsing.
- Eastern Arabic digits (`٠١٢٣٤٥٦٧٨٩` and `۰۱۲۳۴۵۶۷۸۹`) become `0-9`.
- Arabic letter variants are unified: `أ إ آ ٱ` → `ا`, `ى ئ` → `ي`,
  `ؤ` → `و`, `ة` → `ه`.
- Diacritics (tashkeel) and tatweel are removed.

`tokenize()` then extracts word/number tokens, drops a small Arabic and
English stopword list, and applies a deliberately conservative light
stemming to Arabic tokens (trimming a leading `ال`/`وال` and one common
suffix such as `ات`/`ون`/`ين` when the token is long enough). Tokens
shorter than two characters are dropped unless they are digits.

## 2. TF-IDF indexing

`TfidfIndex.fit(documents)` builds sparse vectors:

- **Sublinear term frequency:** a term occurring `c` times in a document
  contributes `1 + log(c)`, so repetition helps but with diminishing
  returns.
- **Smoothed inverse document frequency:** for a term appearing in `df`
  of `n` documents, `idf = log((1 + n) / (1 + df)) + 1`. Rare terms
  weigh more, and the smoothing avoids division by zero.
- **L2 normalization:** each document vector is scaled to unit length,
  so longer passages do not win just by being longer.

## 3. Cosine search

`search(query, top_k=5, min_score=0.0)` vectorizes the query the same
way and scores every document by cosine similarity — the dot product of
the two unit vectors, computed over the smaller vector's terms. Hits
above `min_score` are returned best-first as `SearchHit(index, score,
matched_terms)`, where `matched_terms` are ordered by their individual
contribution to the score.

The scan is linear in the number of documents, which keeps the
implementation simple and exact; it is a deliberate trade-off for a
small, auditable knowledge base rather than a large corpus.

## 4. Explaining a score

`explain(query, index)` returns the per-term products
`query_weight * document_weight` for shared terms, sorted descending.
Those contributions sum to the hit's cosine score (up to rounding) —
the lab asserts this, so any ranking can be audited term by term
instead of trusted blindly.

## Try it

- Change `QUERY` in `examples/algorithms_lab.py` and watch the matched
  terms and contributions move.
- Add a passage that repeats one word many times and see sublinear TF
  dampen its effect.
- Query with diacritics or Eastern Arabic digits and confirm the tokens
  match the undiacritized, Western-digit form.
