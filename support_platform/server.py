"""Stdlib HTTP server: Arabic RTL admin UI, chat widget demo, JSON API."""
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .analytics import dashboard
from .engine import SupportEngine
from .kb import dedupe, ingest_auto
from .store import Store

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


def make_handler(engine: SupportEngine, store: Store):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):  # keep console clean
            pass

        def _json(self, payload, status=200):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _file(self, name: str):
            path = (WEB_DIR / name).resolve()
            if WEB_DIR.resolve() not in path.parents or not path.is_file():
                return self._json({"error": "not found"}, 404)
            body = path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type",
                             mimetypes.guess_type(path.name)[0] or "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _body(self) -> dict:
            length = int(self.headers.get("Content-Length") or 0)
            raw = self.rfile.read(length) if length else b"{}"
            try:
                return json.loads(raw.decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                return {}

        def do_GET(self):
            route = urlparse(self.path).path
            if route in ("/", "/admin"):
                return self._file("admin.html")
            if route == "/widget":
                return self._file("widget.html")
            if route.startswith("/web/"):
                return self._file(route[len("/web/"):])
            if route == "/health":
                return self._json({"ok": True, "passages": len(engine.passages)})
            if route == "/api/analytics":
                return self._json(dashboard(store))
            if route == "/api/leads":
                return self._json({"leads": store.list_leads()})
            if route == "/api/escalations":
                return self._json({"escalations": store.list_escalations()})
            if route == "/api/passages":
                return self._json({"passages": [
                    {"id": p.passage_id, "title": p.title, "source": p.source,
                     "text": p.text} for p in engine.passages]})
            return self._json({"error": "not found"}, 404)

        def do_POST(self):
            route = urlparse(self.path).path
            data = self._body()
            if route == "/api/ask":
                question = str(data.get("question") or "").strip()
                if not question:
                    return self._json({"error": "question is required"}, 400)
                answer = engine.ask(
                    question,
                    session_id=str(data.get("session_id") or "web"),
                    channel=str(data.get("channel") or "widget"),
                    name=str(data.get("name") or ""))
                return self._json({
                    "text": answer.text, "confidence": answer.confidence,
                    "decision": answer.decision, "reasons": answer.reasons,
                    "intent": answer.intent, "language": answer.language,
                    "lead_captured": answer.lead_captured,
                    "ask_for_contact": answer.ask_for_contact,
                    "priority": answer.priority,
                    "message_id": answer.message_id,
                    "citations": [vars(c) for c in answer.citations]})
            if route == "/api/ingest":
                content = str(data.get("content") or "")
                filename = str(data.get("filename") or "document.txt")
                if not content.strip():
                    return self._json({"error": "content is required"}, 400)
                try:
                    passages = dedupe(ingest_auto(content, filename))
                except (ValueError, KeyError) as exc:
                    return self._json({"error": f"parse failed: {exc}"}, 400)
                added = store.save_passages(passages)
                engine.rebuild(store.load_passages())
                return self._json({"parsed": len(passages), "added": added,
                                   "total_passages": len(engine.passages)})
            if route == "/api/feedback":
                store.add_feedback(int(data.get("message_id") or 0),
                                   bool(data.get("helpful")))
                return self._json({"ok": True})
            return self._json({"error": "not found"}, 404)

    return Handler


def serve(engine: SupportEngine, store: Store, host: str = "127.0.0.1",
          port: int = 8765) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(engine, store))
