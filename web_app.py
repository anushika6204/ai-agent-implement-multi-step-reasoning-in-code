"""Minimal HTTP adapter for hosting the existing synthetic demo on Render."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
import json
import os

from implement_multi_step_reasoning_in_code.core import run_troubleshooting


def serialize(result):
    payload = dict(result.__dict__)
    payload["status"] = result.status.value
    return payload


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, payload, content_type="application/json; charset=utf-8"):
        body = payload if isinstance(payload, bytes) else json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        # Ignore query strings and tolerate optional trailing slashes.
        path = urlsplit(self.path).path.rstrip("/") or "/"

        if path == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        if path == "/healthz":
            return self._send(200, {"status": "ok"})
        if path in ("/", "/api", "/api/demo"):
            normal, unresolved = run_troubleshooting()
            if path in ("/", "/api"):
                page = (
                    "<!doctype html><html><head><meta charset='utf-8'>"
                    "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                    "<title>Multi-Step Reasoning Demo</title></head><body>"
                    "<h1>Implement Multi-Step Reasoning in Code</h1>"
                    "<p>Deterministic, evidence-gated synthetic troubleshooting demo.</p>"
                    "<p><a href='/api/demo'>View demo JSON</a></p>"
                    "<p><a href='/healthz'>Health check</a></p></body></html>"
                )
                return self._send(200, page.encode("utf-8"), "text/html; charset=utf-8")
            return self._send(200, {
                "normal": serialize(normal),
                "unresolved": serialize(unresolved),
            })
        return self._send(404, {"error": "not_found", "path": path})

    def log_message(self, fmt, *args):
        # Avoid logging request payloads or application context.
        return


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    ThreadingHTTPServer(("0.0.0.0", port), Handler).serve_forever()
