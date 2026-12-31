import json
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

from app import load_config
from validate import validate

port, folder = load_config("settings.json")
settings = json.loads(Path(__file__).with_name("settings.json").read_text())
max_age = timedelta(minutes=settings["max_age_minutes"])
url = f"http://127.0.0.1:{port}/status.json"


def check():
    try:
        with urlopen(url, timeout=2) as response:
            print("HTTP", response.status)
            if response.status != 200:
                return 2, "Unexpected HTTP status"
            body = response.read()
    except HTTPError as error:
        print("HTTP", error.code)
        return 2, "Missing status.json" if error.code == 404 else "HTTP error"
    except OSError as error:
        return 1, f"Connection or timeout failure: {error}"

    try:
        text = body.decode("utf-8")
        rows = json.loads(text)
    except ValueError as error:
        return 3, f"Malformed JSON: {error}"

    if rows == []:
        return 4, "Empty route list"
    errors = validate(text)
    if errors:
        return 4, " | ".join(errors)
    if sorted(row["route"] for row in rows) != list("ABCDEF"):
        return 4, "Expected exactly routes A through F"

    now = datetime.now(timezone.utc)
    for row in rows:
        if now - datetime.fromisoformat(row["updated_at"]) > max_age:
            return 5, f"Stale timestamp on route {row['route']}"
    return 0, "Ready: routes A-F are valid and fresh"


def run(attempts=1):
    start = time.perf_counter()
    print(url)
    for attempt in range(1, attempts + 1):
        before = time.perf_counter()
        code, message = check()
        end = time.perf_counter()
        print(f"Attempt {attempt} at +{before-start:.3f}s, took {end-before:.3f}s: {message}")
        if code != 1 or attempt == attempts:
            break
        time.sleep(1)
    print(f"Total {end-start:.3f}s, exit {code}")
    return code


if __name__ == "__main__":
    sys.exit(run(5 if "--retry" in sys.argv else 1))
