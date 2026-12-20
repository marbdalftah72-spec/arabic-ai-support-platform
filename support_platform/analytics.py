"""Conversation analytics computed from the SQLite store."""
import json
from collections import Counter

from .normalize import tokenize
from .store import Store


def dashboard(store: Store) -> dict:
    conn = store.conn
    total_conv = conn.execute("SELECT COUNT(*) c FROM conversations").fetchone()["c"]
    questions = conn.execute(
        "SELECT COUNT(*) c FROM messages WHERE role='user'").fetchone()["c"]
    decisions = {r["decision"]: r["c"] for r in conn.execute(
        "SELECT decision, COUNT(*) c FROM messages WHERE role='assistant'"
        " GROUP BY decision")}
    answered = decisions.get("answered", 0)
    escalated = decisions.get("escalate", 0)
    avg_conf = conn.execute(
        "SELECT AVG(confidence) a FROM messages WHERE role='assistant'"
    ).fetchone()["a"] or 0.0
    reasons: Counter[str] = Counter()
    for row in conn.execute("SELECT reason FROM escalations"):
        reasons.update(r for r in row["reason"].split(",") if r)
    leads_by_intent = {r["intent"]: r["c"] for r in conn.execute(
        "SELECT intent, COUNT(*) c FROM leads GROUP BY intent")}
    total_leads = sum(leads_by_intent.values())
    feedback = {r["helpful"]: r["c"] for r in conn.execute(
        "SELECT helpful, COUNT(*) c FROM feedback GROUP BY helpful")}
    helpful, not_helpful = feedback.get(1, 0), feedback.get(0, 0)

    # Terms customers asked about that we could not answer: KB gap report.
    gap_terms: Counter[str] = Counter()
    rows = conn.execute(
        "SELECT u.text FROM messages u JOIN messages a"
        " ON a.conversation_id=u.conversation_id AND a.id=u.id+1"
        " WHERE u.role='user' AND a.decision='escalate'").fetchall()
    for row in rows:
        gap_terms.update(set(tokenize(row["text"])))

    daily = [dict(r) for r in conn.execute(
        "SELECT substr(created_at,1,10) day, COUNT(*) questions"
        " FROM messages WHERE role='user' GROUP BY day ORDER BY day")]
    passages = conn.execute("SELECT COUNT(*) c FROM passages").fetchone()["c"]

    decided = answered + escalated
    return {
        "passages": passages,
        "conversations": total_conv,
        "questions": questions,
        "answered": answered,
        "escalated": escalated,
        "resolution_rate": round(answered / decided, 4) if decided else 0.0,
        "escalation_rate": round(escalated / decided, 4) if decided else 0.0,
        "avg_confidence": round(float(avg_conf), 4),
        "escalation_reasons": dict(reasons.most_common()),
        "leads": total_leads,
        "leads_by_intent": leads_by_intent,
        "feedback_helpful": helpful,
        "feedback_not_helpful": not_helpful,
        "satisfaction_rate": round(helpful / (helpful + not_helpful), 4)
        if (helpful + not_helpful) else None,
        "kb_gap_terms": gap_terms.most_common(10),
        "daily_volume": daily,
    }
