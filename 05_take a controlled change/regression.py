"""Verify both Day 003 settings against a temporary copy of the earlier app."""

import json
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen


def verify(project, settings_file):
    config = json.loads((project / settings_file).read_text(encoding="utf-8"))
    public_folder = project / config["public_folder"]
    base = f'http://127.0.0.1:{config["port"]}'
    print(f"python app.py {settings_file} | {base} | {public_folder.name}", flush=True)
    with subprocess.Popen(
        [sys.executable, "-u", "app.py", settings_file],
        cwd=project, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
    ) as server:
        try:
            for _ in range(15):
                if server.poll() is not None:
                    raise RuntimeError(server.stdout.read().strip())
                try:
                    with urlopen(f"{base}/status.json", timeout=2) as response:
                        status = response.status
                        body = response.read()
                    break
                except HTTPError:
                    raise
                except OSError:
                    time.sleep(0.1)
            else:
                raise RuntimeError(f"Server did not respond at {base}")
            assert status == 200 and body == (public_folder / "status.json").read_bytes()
            with urlopen(f"{base}/", timeout=2) as response:
                assert response.status == 200
                assert response.read() == (public_folder / "index.html").read_bytes()
            summary = json.loads(body)
            print(f'HTTP 200 for / and /status.json | {summary["version"]} | '
                  f'{", ".join(summary["routes"])} | PASS', flush=True)
        finally:
            server.terminate()


if __name__ == "__main__":
    earlier = Path(__file__).resolve().parents[2] / "repeatable local service"
    print(datetime.now().astimezone().isoformat(), sys.version, flush=True)
    with tempfile.TemporaryDirectory() as temporary:
        project = Path(temporary) / "day-003"
        shutil.copytree(earlier, project, ignore=shutil.ignore_patterns("__pycache__", ".git"))
        for name in ("settings-1.json", "settings-2.json"):
            verify(project, name)
    print("Both Day 003 configurations passed.")
