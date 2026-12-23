# Arabic AI Customer-Support Platform

A complete, original customer-support platform I built in pure Python
(standard library only — no external packages, no API keys) with an Arabic
RTL admin dashboard and an embeddable chat widget.

## What it does

- **Knowledge-base ingestion** — FAQ JSON, CSV, Markdown (headings become
  passage titles) and plain text, with sentence-aware chunking, overlap and
  hash-based deduplication.
- **Retrieval from scratch** — Arabic-aware normalization (letter-variant
  unification, diacritic/tatweel removal, Eastern-Arabic numerals, light
  stemming, Arabic + English stopwords) feeding a hand-written TF-IDF index
  (sublinear TF, smoothed IDF, L2-normalized sparse vectors, cosine search,
  per-term score explanations for auditability).
- **Answers with citations** — every factual sentence is copied from a
  retrieved passage and marked `[1]`, `[2]` with its source title, file and
  excerpt. The system is retrieval-based, **not a trained language model**,
  so it cannot invent prices or policy: if the knowledge base does not
  contain the answer, it says so and escalates.
- **Human-escalation rules** — explicit human requests, low retrieval
  confidence, sensitive topics (legal, medical emergency, payment disputes,
  refunds), negative sentiment and repeated unanswered questions all route
  to a human queue with a priority (normal / high / urgent).
- **Lead capture** — pricing, booking, demo and purchase intents ask for a
  phone number or email; contacts found in the message are extracted,
  validated and stored deduplicated by contact + intent.
- **Analytics dashboard** — resolution rate, escalation rate and reasons,
  average confidence, leads by intent, satisfaction from feedback, daily
  volume, and a knowledge-base gap report (terms customers asked about that
  could not be answered).
- **Arabic RTL admin UI + embeddable widget** — dashboard, assistant tester,
  one-click content ingestion, leads and escalation tables; the widget is a
  dependency-free vanilla-JS chat bubble you can drop into any page.
- **SQLite persistence** — passages, conversations, messages with citations,
  leads, escalations and feedback.

## Run it

```bash
python3 -m support_platform.cli demo          # seed demo KB + sample Q&A
python3 -m support_platform.cli serve         # http://127.0.0.1:8765/
python3 -m support_platform.cli ask "ما مواعيد العمل؟"
python3 -m support_platform.cli ingest my_faq.json notes.md
python3 -m support_platform.cli stats
python3 -m unittest discover -s tests         # 62 tests
```

- Admin dashboard: `http://127.0.0.1:8765/`
- Widget demo page: `http://127.0.0.1:8765/widget`
- JSON API: `POST /api/ask`, `POST /api/ingest`, `POST /api/feedback`,
  `GET /api/analytics`, `GET /api/leads`, `GET /api/escalations`,
  `GET /api/passages`, `GET /health`

## Honest scope

- The bundled knowledge base in `data/demo_kb.json` is **demo data** with
  invented business details, clearly labeled; replace it with real help
  content before any production use.
- Retrieval quality depends on knowledge-base coverage and wording. This is
  an extractive retrieval system with rules — it does not understand or
  generate language the way a large language model does, and that is exactly
  why its answers stay grounded in cited source passages.
- Single-process stdlib HTTP server and SQLite: right for a small business
  site or an internal tool, not a multi-tenant SaaS backend.

## Layout

```
support_platform/
  normalize.py   Arabic/English normalization + tokenization
  tfidf.py       TF-IDF index + cosine search, from scratch
  kb.py          FAQ/Markdown/CSV/text ingestion + chunking
  engine.py      cited answers, escalation rules, lead capture
  store.py       SQLite persistence
  analytics.py   dashboard metrics + KB gap report
  server.py      stdlib HTTP server + JSON API
  cli.py         demo / ask / ingest / stats / serve
web/             RTL admin UI, widget demo page, widget.js, styles
data/demo_kb.json  labeled demo knowledge base (18 entries)
tests/           62 unit/integration tests
```


## 🖼️ Project Snapshot

<p align="center"><img src="https://capsule-render.vercel.app/api?type=waving&color=0:11998e,100:38ef7d&height=160&section=header&text=Arabic%20AI%20Support%20Platform&fontSize=36&fontColor=ffffff&animation=fadeIn" alt="Arabic AI Support Platform cover" width="100%"/></p>

<p align="center"><a href="https://github.com/marbdalftah72-spec/arabic-ai-support-platform"><img src="https://github-readme-stats.vercel.app/api/pin/?username=marbdalftah72-spec&repo=arabic-ai-support-platform&theme=tokyonight&hide_border=true" alt="Arabic AI Support Platform card"/></a></p>

<p align="center"><a href="https://marbdalftah72-spec.github.io/portfolio/">🌐 Portfolio</a> · <a href="https://github.com/marbdalftah72-spec">GitHub Profile</a></p>

## More projects

- [ele261-workbench](https://github.com/marbdalftah72-spec/ele261-workbench) — industrial defect-detection workbench: image processing, dataset protocol, preprocessing and unified evaluation ([live site](https://marbdalftah72-spec.github.io/ele261-workbench/)).
- [inventory-optimization-rl](https://github.com/marbdalftah72-spec/inventory-optimization-rl) — warehouse inventory optimization with tabular Q-learning, DQN and PPO, benchmarked against base-stock policies.
- [portfolio](https://github.com/marbdalftah72-spec/portfolio) — portfolio site repository; live site: [marbdalftah72-spec.github.io/portfolio](https://marbdalftah72-spec.github.io/portfolio/).

## Documentation and examples

- [Architecture](docs/ARCHITECTURE.md) — request flow, module map with
  measured line counts, design decisions, and honest limits.
- `examples/quickstart.py` — build an engine from in-memory passages and
  ask Arabic and English questions, printing decisions and citations:
  `python3 examples/quickstart.py`
- `examples/ingest_markdown.py` — Markdown headings become passage titles,
  then the ingested passages answer a question:
  `python3 examples/ingest_markdown.py`
- `tests/test_examples.py` — 5 tests pinning the examples' documented
  behaviour, bringing the suite to 67 tests:
  `python3 -m unittest discover -s tests`

## ⭐ Featured projects

<p align="center">
  <a href="https://github.com/marbdalftah72-spec/ele261-workbench"><img src="https://img.shields.io/badge/ele261--workbench-Image%20Processing-11998e?style=for-the-badge&logo=python&logoColor=white" alt="ele261-workbench — image processing"/></a>
  <a href="https://github.com/marbdalftah72-spec/inventory-optimization-rl"><img src="https://img.shields.io/badge/inventory--optimization--rl-Reinforcement%20Learning-8B5CF6?style=for-the-badge&logo=numpy&logoColor=white" alt="inventory-optimization-rl — reinforcement learning"/></a>
  <a href="https://github.com/marbdalftah72-spec/portfolio"><img src="https://img.shields.io/badge/portfolio-GitHub%20Pages-06B6D4?style=for-the-badge&logo=githubpages&logoColor=white" alt="portfolio — GitHub Pages"/></a>
</p>

## API at a glance

Starting the server with `python3 -m support_platform.cli serve` exposes
the JSON API below on `http://127.0.0.1:8765/` by default. Every route
here is implemented in `support_platform/server.py`; request and
response field names are copied from that file.

| Method | Endpoint | What it does |
|---|---|---|
| `GET` | `/health` | Returns `{"ok": true, "passages": <count>}` — a quick check that the server is up and how many knowledge-base passages are loaded. |
| `GET` | `/api/analytics` | Dashboard metrics: resolution and escalation rates and reasons, average confidence, leads by intent, satisfaction, daily volume, and the knowledge-base gap report. |
| `GET` | `/api/leads` | Captured leads under a `leads` key. |
| `GET` | `/api/escalations` | The human-escalation queue under an `escalations` key. |
| `GET` | `/api/passages` | Ingested passages under a `passages` key; each item carries `id`, `title`, `source`, and `text`. |
| `POST` | `/api/ask` | Ask a question. JSON body: `question` (required), plus optional `session_id`, `channel`, and `name`. Returns `text`, `confidence`, `decision`, `reasons`, `intent`, `language`, `lead_captured`, `ask_for_contact`, `priority`, `message_id`, and `citations`. An empty question returns HTTP 400 with `{"error": "question is required"}`. |
| `POST` | `/api/ingest` | Ingest content. JSON body: `content` (required) and optional `filename` (defaults to `document.txt`, which also selects the parser). Returns `parsed`, `added`, and `total_passages`. Empty content returns HTTP 400. |
| `POST` | `/api/feedback` | Record feedback with `message_id` and `helpful`; returns `{"ok": true}`. |

Ask a question from the terminal once the server is running:

```bash
curl -s http://127.0.0.1:8765/api/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "ما مواعيد العمل؟"}'
```

The reply's `citations` list names the source passage behind every
factual sentence; when the knowledge base cannot answer, `decision`
routes the conversation to the human queue instead of inventing one.
