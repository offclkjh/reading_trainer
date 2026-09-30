"""Local Reading Trainer server. Run with: python3 app.py"""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json
import mimetypes
import os
import re

from trainer.content import PASSAGES
from trainer.store import Store, InvalidAction
from trainer.analysis import DemoAnalyzer


ROOT = Path(__file__).resolve().parent
STATIC = ROOT / "static"
store = Store(Path(os.environ.get("READING_TRAINER_DB", ROOT / ".data" / "trainer.sqlite3")))
analyzer = DemoAnalyzer()


class Handler(BaseHTTPRequestHandler):
    def send_json(self, status, data):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def body(self):
        size = int(self.headers.get("Content-Length", "0"))
        if size > 2_000_000:
            raise InvalidAction("요청 크기가 너무 큽니다.")
        try:
            value = json.loads(self.rfile.read(size))
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise InvalidAction("JSON 형식이 올바르지 않습니다.")
        if not isinstance(value, dict):
            raise InvalidAction("객체 형식의 입력이 필요합니다.")
        return value

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/passages":
            return self.send_json(200, list(PASSAGES.values()))
        if path == "/api/sessions":
            return self.send_json(200, store.list_sessions())
        match = re.fullmatch(r"/api/sessions/(\d+)", path)
        if match:
            result = store.get_session(int(match.group(1)))
            return self.send_json(200 if result else 404, result or {"error": "회차를 찾을 수 없습니다."})
        if path == "/":
            path = "/index.html"
        file = (STATIC / path.lstrip("/")).resolve()
        if not file.is_relative_to(STATIC) or not file.is_file():
            return self.send_json(404, {"error": "파일을 찾을 수 없습니다."})
        body = file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(file)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            path = urlparse(self.path).path
            data = self.body()
            if path == "/api/sessions":
                return self.send_json(201, store.create_session(data.get("passage_id")))
            match = re.fullmatch(r"/api/sessions/(\d+)/(submit|delivered|close)", path)
            if not match:
                return self.send_json(404, {"error": "요청을 찾을 수 없습니다."})
            session_id, action = int(match.group(1)), match.group(2)
            if action == "submit":
                result = store.submit(session_id, data, analyzer)
            elif action == "delivered":
                result = store.delivered(session_id, data.get("plan_event_id"))
            else:
                result = store.close(session_id)
            return self.send_json(200, result)
        except InvalidAction as exc:
            return self.send_json(400, {"error": str(exc)})


if __name__ == "__main__":
    host = os.environ.get("READING_TRAINER_HOST", "127.0.0.1")
    port = int(os.environ.get("READING_TRAINER_PORT", "8000"))
    print(f"Reading Trainer: http://{host}:{port}")
    ThreadingHTTPServer((host, port), Handler).serve_forever()
