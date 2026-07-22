from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, HTTPServer


def handler_for(name: str, capability: str):
    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, payload: dict) -> None:
            body = json.dumps(payload).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:  # noqa: N802
            self._send(200 if self.path == "/health" else 404, {"worker": name, "capability": capability, "status": "ok"})

        def do_POST(self) -> None:  # noqa: N802
            self._send(200 if self.path == "/infer" else 404, {"worker": name, "mode": "mock"})

        def log_message(self, _format: str, *_args: object) -> None:
            return

    return Handler


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--capability", default="llm")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    HTTPServer(("0.0.0.0", args.port), handler_for(args.name, args.capability)).serve_forever()


if __name__ == "__main__":
    main()
