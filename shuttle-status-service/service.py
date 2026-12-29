
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from validate import validate

BASE_DIR = Path(__file__).resolve().parent
STATUS_FILE = BASE_DIR / "status.json"


def load_status():
    """Read and validate the status file."""

    try:
        content = STATUS_FILE.read_text(encoding="utf-8")
    except FileNotFoundError:
        return None, ["status file is missing"]
    except OSError as exc:
        return None, [f"cannot read status file: {exc}"]

    errors = validate(content)

    if errors:
        return None, errors

    return json.loads(content), []


class ShuttleHandler(BaseHTTPRequestHandler):

    def send_json(self, code, data):
        response = json.dumps(data, indent=2).encode("utf-8")

        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()

        self.wfile.write(response)

    def do_GET(self):

        if self.path == "/healthz":
            self.send_json(200, {
                "status": "healthy",
                "message": "Process is alive"
            })

        elif self.path == "/readyz":
            rows, errors = load_status()

            if errors:
                self.send_json(503, {
                    "status": "not ready",
                    "errors": errors
                })
            else:
                self.send_json(200, {
                    "status": "ready"
                })

        elif self.path == "/status":
            rows, errors = load_status()

            if errors:
                self.send_json(503, {
                    "status": "unavailable",
                    "errors": errors
                })
            else:
                self.send_json(200, {
                    "status": "success",
                    "version": max(row["version"] for row in rows),
                    "routes": rows
                })

        else:
            self.send_json(404, {
                "error": "endpoint not found"
            })


if __name__ == "__main__":

    server = ThreadingHTTPServer(
        ("127.0.0.1", 8000),
        ShuttleHandler
    )

    print("Shuttle service running at http://127.0.0.1:8000")
    print("Press CTRL+C to stop")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server...")
    finally:
        server.server_close()
