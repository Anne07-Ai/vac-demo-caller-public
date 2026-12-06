"""Serve a synthetic role fixture on loopback for the VAC CI check."""

import hmac
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

TEMPLATE = Path(__file__).with_name("index.html").read_text(encoding="utf-8")
TOKENS = {role: os.environ[f"APP_DEMO_{role.upper()}"] for role in ("admin", "viewer")}
if not all(TOKENS.values()) or TOKENS["admin"] == TOKENS["viewer"]:
    raise SystemExit("Set two distinct fixture credentials")

REVENUE = "Revenue 42000"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path == "/health":
            self.reply(200, "application/json", '{"status":"ok"}')
            return
        value = self.headers.get("Authorization", "").encode()
        role = next((role for role, token in TOKENS.items()
                     if hmac.compare_digest(value, f"Bearer {token}".encode())), None)
        if role is None:
            self.reply(401, "application/json", '{"error":"Sign in required"}')
        elif self.path == "/identity":
            self.reply(200, "application/json", json.dumps({"role": role}))
        elif self.path == "/api/report":
            payload = {"report": "Quarterly report"}
            if role == "admin":
                payload["revenue"] = REVENUE
            self.reply(200, "application/json", json.dumps(payload))
        elif self.path == "/":
            summary = ('<p class="summary" data-testid="revenue">' + REVENUE + "</p>"
                       if role == "admin" else '<p class="summary">Revenue withheld</p>')
            markup = TEMPLATE.replace("{{ROLE}}", role).replace("{{SUMMARY}}", summary)
            self.reply(200, "text/html; charset=utf-8", markup)
        else:
            self.reply(404, "application/json", '{"error":"Not found"}')

    def reply(self, status: int, content_type: str, body: str) -> None:
        payload = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    with ThreadingHTTPServer(("127.0.0.1", 8001), Handler) as server:
        server.serve_forever()
