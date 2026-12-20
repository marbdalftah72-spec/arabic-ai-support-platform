"""SQLite persistence: passages, conversations, leads, escalations, feedback."""
import json
import sqlite3
import threading
from datetime import datetime, timezone

from .kb import Passage

SCHEMA = """
CREATE TABLE IF NOT EXISTS passages(
  passage_id TEXT PRIMARY KEY, title TEXT, text TEXT, source TEXT, tags TEXT);
CREATE TABLE IF NOT EXISTS conversations(
  id INTEGER PRIMARY KEY AUTOINCREMENT, session_id TEXT, channel TEXT,
  started_at TEXT, last_at TEXT, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS messages(
  id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER,
  role TEXT, text TEXT, confidence REAL, decision TEXT, citations TEXT,
  created_at TEXT);
CREATE TABLE IF NOT EXISTS leads(
  id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, contact TEXT,
  intent TEXT, note TEXT, created_at TEXT,
  UNIQUE(contact, intent));
CREATE TABLE IF NOT EXISTS escalations(
  id INTEGER PRIMARY KEY AUTOINCREMENT, conversation_id INTEGER,
  reason TEXT, priority TEXT, status TEXT DEFAULT 'pending', created_at TEXT);
CREATE TABLE IF NOT EXISTS feedback(
  id INTEGER PRIMARY KEY AUTOINCREMENT, message_id INTEGER,
  helpful INTEGER, created_at TEXT);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Store:
    def __init__(self, path: str = ":memory:") -> None:
        self.path = path
        self._lock = threading.Lock()
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        with self._lock:
            self.conn.executescript(SCHEMA)
            self.conn.commit()

    # -- knowledge base -------------------------------------------------
    def save_passages(self, passages: list[Passage]) -> int:
        added = 0
        with self._lock:
            for p in passages:
                cur = self.conn.execute(
                    "INSERT OR IGNORE INTO passages VALUES (?,?,?,?,?)",
                    (p.passage_id, p.title, p.text, p.source, json.dumps(p.tags)))
                added += cur.rowcount
            self.conn.commit()
        return added

    def load_passages(self) -> list[Passage]:
        rows = self.conn.execute("SELECT * FROM passages ORDER BY title").fetchall()
        return [Passage(r["title"], r["text"], r["source"],
                        json.loads(r["tags"] or "[]")) for r in rows]

    # -- conversations --------------------------------------------------
    def conversation_for(self, session_id: str, channel: str = "widget") -> int:
        with self._lock:
            row = self.conn.execute(
                "SELECT id FROM conversations WHERE session_id=? AND status='open'",
                (session_id,)).fetchone()
            if row:
                self.conn.execute("UPDATE conversations SET last_at=? WHERE id=?",
                                  (_now(), row["id"]))
                self.conn.commit()
                return row["id"]
            cur = self.conn.execute(
                "INSERT INTO conversations(session_id,channel,started_at,last_at)"
                " VALUES (?,?,?,?)", (session_id, channel, _now(), _now()))
            self.conn.commit()
            return cur.lastrowid

    def add_message(self, conversation_id: int, role: str, text: str,
                    confidence=None, decision=None, citations=None) -> int:
        with self._lock:
            cur = self.conn.execute(
                "INSERT INTO messages(conversation_id,role,text,confidence,"
                "decision,citations,created_at) VALUES (?,?,?,?,?,?,?)",
                (conversation_id, role, text, confidence, decision,
                 json.dumps(citations or [], ensure_ascii=False), _now()))
            self.conn.commit()
            return cur.lastrowid

    def recent_user_messages(self, conversation_id: int, limit: int = 5) -> list[str]:
        rows = self.conn.execute(
            "SELECT text FROM messages WHERE conversation_id=? AND role='user'"
            " ORDER BY id DESC LIMIT ?", (conversation_id, limit)).fetchall()
        return [r["text"] for r in reversed(rows)]

    def unanswered_streak(self, conversation_id: int) -> int:
        rows = self.conn.execute(
            "SELECT decision FROM messages WHERE conversation_id=?"
            " AND role='assistant' ORDER BY id DESC LIMIT 5",
            (conversation_id,)).fetchall()
        streak = 0
        for row in rows:
            if row["decision"] == "escalate":
                streak += 1
            else:
                break
        return streak

    # -- leads / escalations / feedback ---------------------------------
    def save_lead(self, contact: str, intent: str, name: str = "",
                  note: str = "") -> bool:
        with self._lock:
            cur = self.conn.execute(
                "INSERT OR IGNORE INTO leads(name,contact,intent,note,created_at)"
                " VALUES (?,?,?,?,?)", (name, contact, intent, note, _now()))
            self.conn.commit()
            return cur.rowcount > 0

    def list_leads(self) -> list[dict]:
        return [dict(r) for r in
                self.conn.execute("SELECT * FROM leads ORDER BY id DESC")]

    def add_escalation(self, conversation_id: int, reason: str,
                       priority: str = "normal") -> int:
        with self._lock:
            cur = self.conn.execute(
                "INSERT INTO escalations(conversation_id,reason,priority,created_at)"
                " VALUES (?,?,?,?)", (conversation_id, reason, priority, _now()))
            self.conn.commit()
            return cur.lastrowid

    def list_escalations(self) -> list[dict]:
        return [dict(r) for r in self.conn.execute(
            "SELECT * FROM escalations ORDER BY id DESC")]

    def add_feedback(self, message_id: int, helpful: bool) -> None:
        with self._lock:
            self.conn.execute(
                "INSERT INTO feedback(message_id,helpful,created_at) VALUES (?,?,?)",
                (message_id, 1 if helpful else 0, _now()))
            self.conn.commit()

    def close(self) -> None:
        self.conn.close()
