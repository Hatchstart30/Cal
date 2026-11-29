"""Lightweight local server for the Civil Engineering Workbench."""

from __future__ import annotations

import json
import mimetypes
import os
import sys
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
DATA_DIR = ROOT_DIR / "data"
PROJECTS_FILE = DATA_DIR / "saved_calculations.json"

# Ensure .js / .mjs / .css / .svg resolve cleanly on Windows
mimetypes.add_type("application/javascript", ".js")
mimetypes.add_type("application/javascript", ".mjs")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("image/svg+xml", ".svg")


def _load_saved() -> list[dict]:
    if not PROJECTS_FILE.exists():
        return []
    try:
        data = json.loads(PROJECTS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def _save_all(records: list[dict]) -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROJECTS_FILE.write_text(json.dumps(records, indent=2), encoding="utf-8")


class CivilEngHandler(SimpleHTTPRequestHandler):
    """Serves static workbench files and JSON calculation log endpoints."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def _send_json(self, status: int, payload: object) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/api/health":
            self._send_json(HTTPStatus.OK, {"status": "ok", "app": "CivilEng Workbench"})
            return
        if self.path == "/api/calculations":
            self._send_json(HTTPStatus.OK, {"items": _load_saved()})
            return
        super().do_GET()

    def do_POST(self) -> None:
        if self.path != "/api/calculations":
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            item = json.loads(raw.decode("utf-8"))
        except json.JSONDecodeError:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body"})
            return

        records = _load_saved()
        records.insert(0, item)
        records = records[:200]
        _save_all(records)
        self._send_json(HTTPStatus.CREATED, {"saved": True, "count": len(records)})

    def do_DELETE(self) -> None:
        if not self.path.startswith("/api/calculations/"):
            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})
            return
        target_id = self.path.removeprefix("/api/calculations/")
        records = [r for r in _load_saved() if str(r.get("id")) != target_id]
        _save_all(records)
        self._send_json(HTTPStatus.OK, {"deleted": target_id, "count": len(records)})


def main() -> None:
    port = int(os.environ.get("PORT", "8765"))
    server = ThreadingHTTPServer(("127.0.0.1", port), CivilEngHandler)
    print(f"Civil Engineering Workbench running at http://127.0.0.1:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down.", flush=True)
        server.server_close()


if __name__ == "__main__":
    sys.exit(main())
