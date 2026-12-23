# Architecture

Arabic AI Customer-Support Platform is a retrieval-based support system in
pure Python (standard library only). It does not call a language model:
factual sentences in an answer are copied from retrieved knowledge-base
passages and carry citations, so an answer can always be traced back to its
source text.

## Request flow

```text
question
  -> normalize.py   Arabic/English normalization and tokenization
  -> tfidf.py       TF-IDF cosine search over indexed passages
  -> engine.py      cited answer drafting, intent and escalation rules,
                    lead capture
  -> store.py       SQLite: passages, conversations, messages, leads,
                    escalations, feedback
  -> analytics.py   resolution/escalation rates, leads, KB-gap report
  -> server.py      stdlib HTTP server, JSON API, RTL admin UI, widget
  -> cli.py         demo / ask / ingest / stats / serve
```

## Modules (line counts measured in this repository)

| Module | Lines | Responsibility |
|---|---:|---|
| `support_platform/engine.py` | 211 | Cited answers, escalation rules, lead capture |
| `support_platform/store.py` | 145 | SQLite persistence |
| `support_platform/kb.py` | 124 | FAQ JSON / CSV / Markdown / text ingestion, chunking, dedupe |
| `support_platform/server.py` | 116 | HTTP server and JSON API |
| `support_platform/tfidf.py` | 83 | TF-IDF index and cosine search, from scratch |
| `support_platform/cli.py` | 77 | Command-line entry points |
| `support_platform/normalize.py` | 68 | Arabic-aware normalization and tokenization |
| `support_platform/analytics.py` | 65 | Dashboard metrics and KB-gap report |
| `support_platform/__init__.py` | 9 | Public exports, version `1.0.0` |

## Design decisions

- **Grounded answers.** `engine.py` selects sentences from retrieved
  passages instead of generating new text. When retrieval confidence is
  below the engine threshold (default `0.16`), the question escalates to a
  human queue instead of receiving an invented answer.
- **Arabic-first retrieval.** Normalization unifies letter variants,
  removes diacritics and tatweel, converts Eastern-Arabic numerals, applies
  light stemming, and drops Arabic and English stopwords before TF-IDF
  indexing (sublinear TF, smoothed IDF, L2-normalized sparse vectors).
- **Escalation is a rule layer, not a guess.** Explicit human requests,
  sensitive topics (legal, medical emergency, payment dispute, refund),
  negative sentiment, low confidence, and repeated unanswered questions
  each produce a named reason and a priority (`normal` / `high` / `urgent`).
- **No external packages, no API keys.** Ingestion, retrieval, storage,
  and the HTTP server all run on the Python standard library, which keeps
  setup to a single `python3` command.
- **Demo data is labeled.** `data/demo_kb.json` holds 18 FAQ entries with
  invented business details, marked as demo data in the file itself.
  Replace it with real help content before production use.

## Surfaces

- Admin dashboard (Arabic RTL): `http://127.0.0.1:8765/`
- Embeddable widget demo: `http://127.0.0.1:8765/widget`
- JSON API: `POST /api/ask`, `POST /api/ingest`, `POST /api/feedback`,
  `GET /api/analytics`, `GET /api/leads`, `GET /api/escalations`,
  `GET /api/passages`, `GET /health`

## Honest limits

- Retrieval quality depends on knowledge-base coverage and wording; this is
  extractive retrieval with rules, not language understanding.
- Single-process stdlib HTTP server with SQLite suits a small business
  site or an internal tool, not a multi-tenant backend.
