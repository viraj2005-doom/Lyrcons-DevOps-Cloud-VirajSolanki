"""Run from the practice folder. Only uses disposable fictional samples."""
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from health import folder
from sample import make_sample

python = sys.executable
path = folder / "status.json"


def test(label, expected, *args):
    print(f"\n{label} | expected {expected} | python {' '.join(args)}", flush=True)
    result = subprocess.run([python, *args])
    print("Observed exit", result.returncode, flush=True)
    if result.returncode != expected:
        sys.exit("Unexpected result. Investigate before continuing.")


if __name__ == "__main__":
    if Path.cwd() != Path(__file__).resolve().parent:
        sys.exit("Open the practice folder first.")
    if path.exists():
        sys.exit("Move public/status.json to a safe location before this demo.")
    print(datetime.now().astimezone().isoformat(), sys.version, flush=True)
    test("Stopped", 1, "health.py")
    test("Missing file before startup", 1, "start.py")
    good = make_sample("good")
    path.write_text(good, encoding="utf-8")
    server = subprocess.Popen([python, "-u", "start.py", "--delay"])
    try:
        test("Delayed startup", 0, "health.py", "--retry")
        test("Healthy", 0, "health.py")
        path.unlink()
        test("Missing while running", 2, "health.py")
        path.write_text(good, encoding="utf-8")
        test("Restored", 0, "health.py")
        for case, code in [("broken", 3), ("empty", 4), ("duplicate", 4), ("old", 5)]:
            path.write_text(make_sample(case), encoding="utf-8")
            test(case, code, "health.py")
        path.write_text(good, encoding="utf-8")
        test("Normal again", 0, "health.py")
    finally:
        server.terminate()
        server.wait()
        path.unlink(missing_ok=True)
