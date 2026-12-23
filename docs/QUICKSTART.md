# Quickstart — Arabic AI Customer-Support Platform

> From clone to a cited Arabic answer in under five minutes.
> Pure Python, standard library only — no external packages, no API keys.

This is a retrieval system, not a trained language model: every factual
sentence in an answer is copied from a retrieved knowledge-base passage and
marked with a citation such as `[1]`. If the knowledge base does not contain
the answer, the platform says so and escalates to a human queue instead of
inventing a reply.

## Prerequisites

- Python 3 (standard library only; nothing to install)
- Git

## 1. Clone

```bash
git clone https://github.com/marbdalftah72-spec/arabic-ai-support-platform.git
cd arabic-ai-support-platform
```

## 2. Seed the demo knowledge base and see sample Q&A

```bash
python3 -m support_platform.cli demo
```

The bundled knowledge base in `data/demo_kb.json` is labeled demo data
(18 entries) with invented business details. Replace it with real help
content before any production use.

## 3. Ask a question from the terminal

```bash
python3 -m support_platform.cli ask "ما مواعيد العمل؟"
```

Expect an answer grounded in a retrieved passage, with its source title,
file, and excerpt shown as a citation — or an honest escalation if the
knowledge base has no matching passage.

## 4. Run the dashboard and chat widget

```bash
python3 -m support_platform.cli serve
```

Then open:

- Admin dashboard (Arabic RTL): `http://127.0.0.1:8765/`
- Widget demo page: `http://127.0.0.1:8765/widget`

## 5. Ingest your own content

FAQ JSON, CSV, Markdown (headings become passage titles), and plain text
are supported:

```bash
python3 -m support_platform.cli ingest my_faq.json notes.md
python3 -m support_platform.cli stats
```

## 6. Use the JSON API

| Endpoint | Purpose |
|---|---|
| `POST /api/ask` | Ask a question, get a cited answer or escalation |
| `POST /api/ingest` | Ingest knowledge-base content |
| `POST /api/feedback` | Record satisfaction feedback |
| `GET /api/analytics` | Resolution/escalation rates, confidence, gaps |
| `GET /api/leads` | Captured leads |
| `GET /api/escalations` | Human-escalation queue |
| `GET /api/passages` | Indexed passages |
| `GET /health` | Health check |

## 7. Run the examples

```bash
python3 examples/quickstart.py        # in-memory passages, Arabic + English questions
python3 examples/ingest_markdown.py   # Markdown headings become passage titles
```

## 8. Verify your checkout

```bash
python3 -m unittest discover -s tests
```

## Troubleshooting

- **`ModuleNotFoundError: support_platform`** — run commands from the
  repository root, the directory that contains `support_platform/`.
- **Port 8765 already in use** — stop the other process using that port,
  then run the `serve` command again.
- **The answer escalates instead of replying** — that is by design when
  retrieval confidence is low or the topic is sensitive (legal, medical
  emergency, payment disputes, refunds). Ingest content that covers the
  question, then ask again.
- **Answers look like demo business details** — you are still on
  `data/demo_kb.json`. Ingest your real help content (step 5).

## Where to go next

- [Architecture](ARCHITECTURE.md) — request flow, module map, design
  decisions, and honest limits.
- [README](../README.md) — full feature list, layout, and scope notes.

## Honest scope

Single-process stdlib HTTP server and SQLite: right for a small business
site or an internal tool, not a multi-tenant SaaS backend. Retrieval
quality depends on knowledge-base coverage and wording.
