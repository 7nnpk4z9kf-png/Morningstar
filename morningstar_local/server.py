from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .reporting import generate_report, report_to_markdown
from .sources import ROOT, collect_indicators, load_json


class RequestHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        try:
            if parsed.path == "/":
                self._send_bytes((ROOT / "static" / "index.html").read_bytes(), "text/html; charset=utf-8")
            elif parsed.path == "/api/health":
                self._send_json({"status": "ok", "service": "morningstar-local"})
            elif parsed.path == "/api/report":
                frequency = self._frequency(parsed.query)
                report = self.server.report_generator(frequency=frequency)
                payload = dict(report)
                payload["markdown"] = report_to_markdown(report)
                self._send_json(payload)
            elif parsed.path == "/api/report.md":
                frequency = self._frequency(parsed.query)
                report = self.server.report_generator(frequency=frequency)
                self._send_text(report_to_markdown(report), "text/markdown; charset=utf-8")
            elif parsed.path == "/api/indicators":
                self._send_json({"indicators": collect_indicators()})
            elif parsed.path == "/api/calendar":
                self._send_json(load_json(ROOT / "data" / "calendar.json"))
            elif parsed.path == "/api/watchlist":
                self._send_json(load_json(ROOT / "data" / "watchlist.json"))
            elif parsed.path == "/api/keywords":
                self._send_json(load_json(ROOT / "data" / "keywords.json"))
            else:
                self._send_json({"error": "Not found"}, 404)
        except ValueError as error:
            self._send_json({"error": str(error)}, 400)
        except Exception:
            self._send_json({"error": "Erreur interne"}, 500)

    def _frequency(self, query: str) -> str:
        return parse_qs(query).get("frequency", ["weekly"])[0]

    def _send_json(self, payload, status: int = 200):
        self._send_bytes(
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            "application/json; charset=utf-8",
            status,
        )

    def _send_text(self, text: str, content_type: str, status: int = 200):
        self._send_bytes(text.encode("utf-8"), content_type, status)

    def _send_bytes(self, content: bytes, content_type: str, status: int = 200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)


def make_server(port: int = 8000, report_generator=generate_report) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer(("127.0.0.1", port), RequestHandler)
    server.report_generator = report_generator
    return server


def run(port: int = 8000):
    server = make_server(port=port)
    print(f"Dashboard : http://127.0.0.1:{server.server_port}/")
    print(f"API locale : http://127.0.0.1:{server.server_port}/api/health")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
