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

## Component diagram

```mermaid
flowchart LR
    visitor["Visitor / widget.js"] --> server["server.py<br/>ThreadingHTTPServer + JSON API"]
    admin["Admin dashboard<br/>web/ RTL UI"] --> server
    cli["cli.py<br/>demo / ask / ingest / stats / serve"] --> engine
    server --> engine["engine.py<br/>SupportEngine.ask()"]
    engine --> normalize["normalize.py<br/>normalization + tokenization"]
    engine --> tfidf["tfidf.py<br/>TfidfIndex.search(top_k=3)"]
    kb["kb.py<br/>JSON / CSV / Markdown / text ingestion"] --> store
    server -->|"POST /api/ingest"| kb
    cli -->|"ingest"| kb
    engine --> store["store.py<br/>SQLite"]
    analytics["analytics.py<br/>dashboard(store)"] --> store
    server --> analytics
    store -->|"load_passages() + engine.rebuild()"| engine
```

Ingestion and answering are separate paths that meet in SQLite: new
content is parsed by `kb.ingest_auto()`, deduplicated, saved with
`Store.save_passages()`, and only then is the in-memory TF-IDF index
rebuilt from `Store.load_passages()` (`SupportEngine.rebuild()`), so the
index never serves passages that were not persisted first.

## Data model

Six tables, created by the `SCHEMA` string in `support_platform/store.py`
(`CREATE TABLE IF NOT EXISTS`, so opening an existing database is safe):

| Table | Key columns | Notes |
|---|---|---|
| `passages` | `passage_id` (PK), `title`, `text`, `source`, `tags` (JSON) | `INSERT OR IGNORE` makes re-ingesting the same passage a no-op |
| `conversations` | `id` (PK), `session_id`, `channel`, `started_at`, `last_at`, `status` | One open conversation per `session_id`; reuse updates `last_at` |
| `messages` | `id` (PK), `conversation_id`, `role`, `text`, `confidence`, `decision`, `citations` (JSON), `created_at` | Assistant rows carry the confidence, decision and citations behind the reply |
| `leads` | `id` (PK), `name`, `contact`, `intent`, `note`, `created_at` | `UNIQUE(contact, intent)` deduplicates repeat contacts for the same intent |
| `escalations` | `id` (PK), `conversation_id`, `reason`, `priority`, `status`, `created_at` | `reason` is the comma-joined rule names; new rows start as `pending` |
| `feedback` | `id` (PK), `message_id`, `helpful` (0/1), `created_at` | Feeds the satisfaction metric in `analytics.dashboard()` |

Relationships are by convention, not foreign-key constraints:
`messages.conversation_id` and `escalations.conversation_id` point at
`conversations.id`, and `feedback.message_id` points at `messages.id`
(the `message_id` returned by `POST /api/ask`).

## Concurrency model

- `server.serve()` returns a `ThreadingHTTPServer`, so requests are
  handled on separate threads inside one process.
- All `Store` writes go through a single `threading.Lock`, and the SQLite
  connection is opened with `check_same_thread=False` so those handler
  threads can share it safely.
- The TF-IDF index itself is plain in-memory state on the engine; it is
  replaced wholesale by `rebuild()` after ingestion rather than mutated
  passage by passage.

## Extension points

- **New content format:** add a parser next to `ingest_markdown()` /
  `ingest_csv()` in `kb.py` that returns `list[Passage]`, then route its
  filename suffix in `ingest_auto()`. Chunking (`chunk_text()`, 700 chars
  with 120 overlap by default) and `dedupe()` are shared.
- **New escalation or intent rule:** extend the keyword tables at the top
  of `engine.py` (`HUMAN_REQUEST`, `SENSITIVE`, `ANGRY`, `INTENTS`);
  `_escalation_reasons()` and `classify_intent()` pick the new entries up
  without further wiring.
- **Stricter or looser answering:** pass `answer_threshold` to
  `SupportEngine` (default `0.16`); below it, `ask()` escalates with the
  `low_confidence` reason instead of answering.
- **New metric:** compute it in `analytics.dashboard(store)` from the
  tables above; `GET /api/analytics` returns that dict unchanged.
