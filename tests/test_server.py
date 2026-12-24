import json
import threading
import unittest
from urllib.error import HTTPError
from urllib.request import urlopen

from morningstar_local.reporting import DISCLAIMER, FREQUENCIES
from morningstar_local.server import make_server


def fake_report(frequency="weekly"):
    if frequency not in FREQUENCIES:
        raise ValueError("Fréquence invalide")
    return {
        "generated_at": "2026-12-24T00:00:00+00:00",
        "frequency": frequency,
        "frequency_label": FREQUENCIES[frequency],
        "summary": ["Résumé de test"],
        "trend": {"label": "Neutre", "confidence": "faible", "reasons": []},
        "calendar": {"events": [], "sources": []},
        "indicators": [],
        "watchlist": [],
        "scenarios": [],
        "risks": [],
        "keywords": [],
        "sources": [],
        "verification": ["Test"],
    }


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.server = make_server(port=0, report_generator=fake_report)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base_url = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def test_dashboard(self):
        with urlopen(self.base_url + "/") as response:
            self.assertEqual(response.status, 200)
            self.assertIn("text/html", response.headers["Content-Type"])
            self.assertIn(b"Morningstar local", response.read())

    def test_health(self):
        with urlopen(self.base_url + "/api/health") as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["status"], "ok")

    def test_report_json_contains_markdown(self):
        with urlopen(self.base_url + "/api/report?frequency=weekly") as response:
            payload = json.loads(response.read())
        self.assertEqual(payload["frequency"], "weekly")
        self.assertIn("Rapport Morningstar", payload["markdown"])

    def test_report_markdown(self):
        with urlopen(self.base_url + "/api/report.md?frequency=weekly") as response:
            self.assertIn("text/markdown", response.headers["Content-Type"])
            body = response.read().decode("utf-8")
        self.assertIn(DISCLAIMER, body)

    def test_invalid_frequency_returns_400(self):
        with self.assertRaises(HTTPError) as context:
            urlopen(self.base_url + "/api/report?frequency=invalid")
        self.assertEqual(context.exception.code, 400)

    def test_unknown_route_returns_404(self):
        with self.assertRaises(HTTPError) as context:
            urlopen(self.base_url + "/api/unknown")
        self.assertEqual(context.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
