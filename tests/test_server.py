import json
import threading
import unittest
import urllib.request
from pathlib import Path

from support_platform.engine import SupportEngine
from support_platform.kb import ingest_faq_json
from support_platform.server import serve
from support_platform.store import Store

DEMO = Path(__file__).resolve().parent.parent / "data" / "demo_kb.json"


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = Store(":memory:")
        passages = ingest_faq_json(DEMO.read_text(encoding="utf-8"),
                                   "demo_kb.json")
        cls.store.save_passages(passages)
        cls.engine = SupportEngine(passages, cls.store)
        cls.server = serve(cls.engine, cls.store, "127.0.0.1", 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.store.close()

    def get(self, route):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.port}{route}", timeout=5) as res:
            return res.status, res.read().decode("utf-8")

    def post(self, route, payload):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{route}",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=5) as res:
            return res.status, json.loads(res.read().decode("utf-8"))

    def test_health(self):
        status, body = self.get("/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["ok"])

    def test_admin_page_rtl(self):
        status, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertIn('dir="rtl"', body)

    def test_widget_page(self):
        status, body = self.get("/widget")
        self.assertEqual(status, 200)
        self.assertIn("widget.js", body)

    def test_ask_api(self):
        status, data = self.post("/api/ask", {"question": "ما مواعيد العمل؟",
                                              "session_id": "web-test"})
        self.assertEqual(status, 200)
        self.assertEqual(data["decision"], "answered")
        self.assertTrue(data["citations"])

    def test_ask_empty_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self.post("/api/ask", {"question": "  "})
        self.assertEqual(ctx.exception.code, 400)

    def test_ingest_api_grows_kb(self):
        before = len(self.engine.passages)
        status, data = self.post("/api/ingest", {
            "filename": "extra.md",
            "content": "# الضمان\nالضمان التجريبي سنة كاملة على كل المنتجات."})
        self.assertEqual(status, 200)
        self.assertEqual(data["added"], 1)
        self.assertEqual(len(self.engine.passages), before + 1)

    def test_analytics_api(self):
        status, body = self.get("/api/analytics")
        data = json.loads(body)
        self.assertEqual(status, 200)
        self.assertIn("resolution_rate", data)


if __name__ == "__main__":
    unittest.main()
