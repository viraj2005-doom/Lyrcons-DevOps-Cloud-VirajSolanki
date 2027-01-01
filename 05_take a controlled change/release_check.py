import json
import subprocess
import sys
from pathlib import Path

from validate import validate


def read_routes(revision):
    # Older commits used the original day005 folder name.
    current = f"{Path(__file__).resolve().parent.name}/public/status.json"
    paths = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", revision, "--",
         current, "day005/public/status.json"],
        encoding="utf-8",
    ).splitlines()
    if not paths:
        sys.exit(f"FAIL: missing status.json in {revision}")
    path = current if current in paths else paths[0]
    text = subprocess.check_output(
        ["git", "show", f"{revision}:{path}"],
        encoding="utf-8",
    )
    errors = validate(text)
    if errors:
        sys.exit("FAIL: " + " | ".join(errors))

    routes = {row["route"]: row["state"] for row in json.loads(text)}
    print(revision, sorted(routes), "C =", routes.get("C", "missing"))
    return routes


if len(sys.argv) != 3:
    sys.exit("Usage: python release_check.py OLD NEW")

before = read_routes(sys.argv[1])
after = read_routes(sys.argv[2])

deleted = sorted(before.keys() - after.keys())
if deleted:
    sys.exit(f"FAIL: deleted routes {deleted}")

if sorted(before) != list("ABCDEF") or sorted(after) != list("ABCDEF"):
    sys.exit("FAIL: expected routes A through F")

print("PASS: both versions contain all six routes")
