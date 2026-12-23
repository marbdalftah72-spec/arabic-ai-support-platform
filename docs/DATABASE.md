# Database Lab — SQLite Persistence

![SQLite](https://img.shields.io/badge/SQLite-stdlib%20sqlite3-003B57?logo=sqlite&logoColor=white)

All persistence lives in `support_platform/store.py` and runs on the Python
standard library `sqlite3` module — no external database server, no extra
packages, no API keys. This page is a hands-on lab for that layer: the
schema, the invariants the code relies on, and read-only SQL you can run
against a local database file to inspect what the platform stored.

## Schema at a glance

The schema is created with `CREATE TABLE IF NOT EXISTS` when a `Store` is
opened, so opening an existing file is safe and opening `:memory:` gives a
throwaway database (that is how the tests run).

```mermaid
erDiagram
    conversations ||--o{ messages : "conversation_id"
    conversations ||--o{ escalations : "conversation_id"
    messages ||--o{ feedback : "message_id"
    passages {
        TEXT passage_id PK
        TEXT title
        TEXT text
        TEXT source
        TEXT tags "JSON array"
    }
    conversations {
        INTEGER id PK
        TEXT session_id
        TEXT channel
        TEXT started_at
        TEXT last_at
        TEXT status "default open"
    }
    messages {
        INTEGER id PK
        INTEGER conversation_id
        TEXT role
        TEXT text
        REAL confidence
        TEXT decision
        TEXT citations "JSON array"
        TEXT created_at
    }
    leads {
        INTEGER id PK
        TEXT name
        TEXT contact
        TEXT intent
        TEXT note
        TEXT created_at
    }
    escalations {
        INTEGER id PK
        INTEGER conversation_id
        TEXT reason
        TEXT priority
        TEXT status "default pending"
        TEXT created_at
    }
    feedback {
        INTEGER id PK
        INTEGER message_id
        INTEGER helpful "1 or 0"
        TEXT created_at
    }
```

Relationships are logical, enforced by the application code in `store.py`;
the schema itself declares no `FOREIGN KEY` constraints (see Honest limits).

## Invariants worth knowing

- **Idempotent ingestion.** `passages.passage_id` is the primary key and
  `save_passages()` uses `INSERT OR IGNORE`, so re-ingesting the same
  knowledge base adds `0` rows instead of duplicating passages. The return
  value is the number of rows actually added.
- **Lead deduplication.** `leads` carries `UNIQUE(contact, intent)`, and
  `save_lead()` also uses `INSERT OR IGNORE`: the same contact asking about
  the same intent twice is stored once, while a different intent from the
  same contact is a new lead. It returns `True` only when a row was added.
- **One open conversation per session.** `conversation_for(session_id)`
  reuses the existing `open` conversation for that session (refreshing
  `last_at`) and only inserts a new row for a new session.
- **JSON in TEXT columns.** `passages.tags` and `messages.citations` are
  JSON arrays stored as text (`json.dumps` on write, `json.loads` on read),
  which keeps the schema flat while preserving structured citations.
- **UTC timestamps.** Every `*_at` value is an ISO-8601 UTC string with
  second precision, produced by one helper (`_now()`), so lexicographic
  ordering matches chronological ordering.
- **Thread safety.** A single connection is opened with
  `check_same_thread=False` and every write is serialized through a
  `threading.Lock`, which matches the single-process stdlib HTTP server.

## Lab: inspect a database with SQL

Point `sqlite3` at the database file your server or CLI run created (or
build a small in-memory one through `Store(":memory:")` in Python), then
try these read-only queries. Each one was verified against the real
`Store` code before being written here.

List the tables:

```sql
SELECT name FROM sqlite_master WHERE type = 'table' ORDER BY name;
```

Conversation load by status:

```sql
SELECT status, COUNT(*) AS n FROM conversations GROUP BY status;
```

How assistant turns were decided (answered vs. escalated):

```sql
SELECT decision, COUNT(*) AS n
FROM messages
WHERE role = 'assistant'
GROUP BY decision;
```

Pending human-escalation queue by priority:

```sql
SELECT priority, COUNT(*) AS n
FROM escalations
WHERE status = 'pending'
GROUP BY priority;
```

Share of feedback marked helpful (`helpful` is stored as `1`/`0`):

```sql
SELECT AVG(helpful) FROM feedback;
```

Recent leads, newest first (the same ordering `list_leads()` returns):

```sql
SELECT id, name, contact, intent, created_at
FROM leads
ORDER BY id DESC
LIMIT 10;
```

## Backup and reset

Because the whole database is one SQLite file, backing up is copying that
file while the server is stopped (or using SQLite's `.backup` command from
the `sqlite3` CLI). Deleting the file and starting again recreates an empty
schema on the next `Store` open — passages then need to be re-ingested from
the knowledge-base source files, which remain the source of truth.

## Honest limits

- No migration framework: schema changes are additive `IF NOT EXISTS`
  creations, so changing an existing column means a manual migration.
- No foreign-key constraints and no secondary indexes beyond the primary
  keys and the `leads` unique constraint; that is fine at the scale this
  project targets (a small business site or an internal tool, per
  `docs/ARCHITECTURE.md`) and would be the first thing to revisit for a
  larger deployment.
- A single writer process is assumed; the lock protects threads inside one
  process, not multiple server processes sharing one file.
