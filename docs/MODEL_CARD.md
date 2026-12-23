# Model Card — Arabic AI Customer-Support Platform

<p align="center">
  <img src="https://img.shields.io/badge/Python-stdlib%20only-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python, standard library only"/>
  <img src="https://img.shields.io/badge/SQLite-persistence-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite persistence"/>
  <img src="https://img.shields.io/badge/Retrieval-TF--IDF%20from%20scratch-11998e?style=for-the-badge" alt="TF-IDF retrieval implemented from scratch"/>
</p>

## Model / system summary

This is **not a trained model and not a language model**. There are no learned
weights, no training run, and no external API calls. The "model" documented
here is a deterministic, extractive retrieval system written in pure Python
(standard library only):

| Component | Implementation | Source |
|---|---|---|
| Arabic/English normalization | NFKC, letter-variant unification (أ/إ/آ/ٱ → ا, ى/ئ → ي, ؤ → و, ة → ه), diacritic and tatweel removal, Eastern-Arabic numerals → Western digits, Arabic + English stopwords, conservative light stemming | `support_platform/normalize.py` |
| Index | TF-IDF from scratch: sublinear TF `1 + log(count)`, smoothed IDF `log((1 + n) / (1 + df)) + 1`, L2-normalized sparse vectors | `support_platform/tfidf.py` |
| Ranking | Cosine similarity over the sparse vectors; per-term score contributions exposed via `TfidfIndex.explain()` for auditability | `support_platform/tfidf.py` |
| Answering | Extractive: up to 2 strong passages (score ≥ max(threshold, 0.65 × top score)), best-matching sentences copied verbatim, each marked with a citation `[1]`, `[2]` | `support_platform/engine.py` |
| Escalation | Rule-based routing to a human queue (see below) | `support_platform/engine.py` |
| Persistence | SQLite: passages, conversations, messages with citations, leads, escalations, feedback | `support_platform/store.py` |

## Intended use

- Answering customer-support questions **from a supplied knowledge base**
  (FAQ JSON, CSV, Markdown, or plain text) in Arabic or English, with a
  citation for every factual sentence.
- Small-business sites or internal tools: single-process stdlib HTTP server,
  embeddable vanilla-JS chat widget, Arabic RTL admin dashboard.

## Out of scope

- Open-ended conversation, generation, summarization, or translation — the
  system can only quote passages that exist in the knowledge base.
- Medical, legal, or payment-dispute advice: those topics are escalated to a
  human by rule, never answered.
- Multi-tenant SaaS scale: the server and SQLite store are sized for a small
  site or internal tool.

## How a decision is made

1. The question is normalized and tokenized the same way as the passages.
2. The index returns the top 3 passages by cosine score; the top score is the
   reported `confidence`.
3. The question is **escalated instead of answered** when any rule fires:
   - explicit request for a human (`explicit_human_request`),
   - sensitive topic — legal, medical emergency (priority `urgent`),
     payment dispute, or refund (`sensitive:<label>`),
   - negative-sentiment wording (`negative_sentiment`, priority `high`),
   - top score below the answer threshold, default `0.16`
     (`low_confidence`),
   - two or more consecutive unanswered questions in the session
     (`repeated_unanswered`).
4. Otherwise the answer is assembled only from retrieved sentences, with
   citations carrying passage title, source file, excerpt, and score.
5. Pricing / booking / demo / purchase intents additionally ask for a phone
   number or email; a contact found in the message is extracted, validated,
   and stored deduplicated by contact + intent.

Because answers are copied from the knowledge base, the system cannot invent
prices or policy: if the answer is not in the knowledge base, it says so and
escalates.

## Data

- **No training data.** The index is built at runtime from whatever knowledge
  base is ingested; rebuilding (`SupportEngine.rebuild`) refits TF-IDF on the
  new passages.
- `data/demo_kb.json` (18 entries) is **labeled demo data with invented
  business details**. Replace it with real help content before any production
  use; answers will faithfully quote whatever is ingested, right or wrong.

## Evaluation

There is no benchmark accuracy claim for this system — retrieval quality
depends entirely on knowledge-base coverage and wording. What is verified is
behaviour, by the test suite:

```bash
python3 -m unittest discover -s tests
```

The suite covers normalization, TF-IDF ranking, ingestion/chunking, engine
decisions (answered vs. escalated, citations, lead capture), the SQLite
store, the HTTP server, and the documented examples. The analytics dashboard
additionally reports resolution rate, escalation rate and reasons, average
confidence, and a knowledge-base gap report (terms customers asked about that
could not be answered) so coverage can be improved from real traffic.

To evaluate on your own content: ingest your knowledge base, ask your most
common real questions with `python3 -m support_platform.cli ask "..."`, and
check that the cited passage is the one you would have sent — then close the
gaps the dashboard reports.

## Limitations and risks

- **Lexical matching only.** TF-IDF has no semantics: a question phrased with
  synonyms that never appear in the knowledge base will score low and
  escalate, even when the answer exists. Light stemming and normalization
  reduce, but do not remove, this gap.
- **Threshold sensitivity.** The default `0.16` answer threshold trades
  coverage against wrong-passage answers; tune `answer_threshold` on your own
  questions before production use.
- **Keyword rules can misfire.** Escalation, sentiment, and intent detection
  are substring keyword lists (Arabic + English); sarcasm, negation, and
  dialect forms outside the lists are not understood.
- **Knowledge-base quality is the ceiling.** Outdated or incorrect passages
  will be quoted verbatim with full confidence; keep the source content
  reviewed.
- **Contact data.** Lead capture stores phone numbers/emails in SQLite;
  protect the database file and follow your local privacy obligations.

## Reproducibility

- Pure Python standard library — no packages to install, no API keys, no
  network calls at runtime.
- Deterministic: the same knowledge base and question always produce the same
  ranking, answer, and citations (vocabulary is sorted; scores are exact
  arithmetic, rounded only for display).
- Try it: `python3 -m support_platform.cli demo`, then
  `python3 -m support_platform.cli ask "ما مواعيد العمل؟"`.
