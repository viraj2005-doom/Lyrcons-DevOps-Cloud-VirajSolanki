import json
import os

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timezone
from urllib.parse import urlsplit

# Application configuration
VERSION = os.environ.get("APP_VERSION", "1.0.0")
HOST = os.environ.get("APP_HOST", "127.0.0.1")
PORT = int(os.environ.get("APP_PORT", "8000"))


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path == "/health":
            code = 200
            body = {
                "status": "ok",
                "version": VERSION
            }
        else:
            code = 404
            body = {
                "error": "not found"
            }

        data = json.dumps(body).encode()

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

        log_entry = {
            "time": datetime.now(timezone.utc).isoformat(),
            "path": urlsplit(self.path).path,
            "status": code
        }

        print(json.dumps(log_entry), flush=True)

    def log_message(self, format, *args):
        pass


if __name__ == "__main__":
    print(f"version {VERSION} on {HOST}:{PORT}", flush=True)

    server = ThreadingHTTPServer((HOST, PORT), Handler)
    server.serve_forever()
