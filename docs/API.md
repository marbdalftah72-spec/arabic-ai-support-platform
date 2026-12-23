# HTTP / JSON API Reference

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![JSON](https://img.shields.io/badge/JSON-API-000000?logo=json&logoColor=white)

The platform serves a small JSON API from the Python standard library
(`http.server`), with no external packages and no API keys. Start it with:

```bash
python3 -m support_platform.cli serve --host 127.0.0.1 --port 8765
```

All JSON responses use `Content-Type: application/json; charset=utf-8`.
Unknown routes return `404` with `{"error": "not found"}`.

## Pages

| Route | Serves |
|---|---|
| `GET /` or `GET /admin` | Arabic RTL admin dashboard (`web/admin.html`) |
| `GET /widget` | Embeddable chat widget demo (`web/widget.html`) |
| `GET /web/<file>` | Static files from `web/` |

## Read endpoints

| Route | Response |
|---|---|
| `GET /health` | `{"ok": true, "passages": <count>}` |
| `GET /api/analytics` | Dashboard aggregates computed from the SQLite store |
| `GET /api/leads` | `{"leads": [...]}` captured leads |
| `GET /api/escalations` | `{"escalations": [...]}` human-escalation queue |
| `GET /api/passages` | `{"passages": [{"id", "title", "source", "text"}, ...]}` |

## Ask a question

```bash
curl -X POST http://127.0.0.1:8765/api/ask \
  -H 'Content-Type: application/json' \
  -d '{"question": "ما مواعيد العمل؟", "session_id": "demo", "channel": "widget"}'
```

Request fields: `question` (required; an empty question returns `400`
with `{"error": "question is required"}`), plus optional `session_id`
(default `"web"`), `channel` (default `"widget"`) and `name`.

Response fields: `text` (the cited extractive answer), `confidence`,
`decision`, `reasons`, `intent`, `language`, `lead_captured`,
`ask_for_contact`, `priority`, `message_id`, and `citations` (the
knowledge-base passages the answer is grounded in). When retrieval
cannot support an answer, the decision escalates to a human instead of
inventing one.

## Ingest knowledge

```bash
curl -X POST http://127.0.0.1:8765/api/ingest \
  -H 'Content-Type: application/json' \
  -d '{"filename": "faq.md", "content": "# المواعيد\nنعمل من الأحد إلى الخميس."}'
```

Request fields: `content` (required; empty content returns `400`) and
`filename` (default `"document.txt"`; the extension selects the parser
for FAQ / Markdown / CSV / plain text). Unparseable content returns
`400` with a `parse failed: ...` error. On success the response is
`{"parsed": <n>, "added": <n>, "total_passages": <n>}` after
deduplication, and the TF-IDF index is rebuilt immediately.

## Feedback

```bash
curl -X POST http://127.0.0.1:8765/api/feedback \
  -H 'Content-Type: application/json' \
  -d '{"message_id": 1, "helpful": true}'
```

Records whether the answer identified by `message_id` (from
`/api/ask`) was helpful, and returns `{"ok": true}`.

## Related guides

- [Quickstart](QUICKSTART.md) — seed the demo knowledge base and ask
  your first Arabic question.
- [Architecture](ARCHITECTURE.md) — how normalization, TF-IDF
  retrieval, cited answers and escalation fit together.
- Runnable scripts live in [`examples/`](../examples/):
  `quickstart.py` and `ingest_markdown.py`.
