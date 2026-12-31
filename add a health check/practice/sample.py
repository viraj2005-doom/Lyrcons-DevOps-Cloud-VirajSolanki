import json
import sys
from datetime import datetime, timedelta, timezone

from app import load_config


def make_sample(case):
    now = datetime.now(timezone.utc)
    rows = [{"route": route, "state": "On time", "updated_at": now.isoformat(),
             "version": 1} for route in "ABCDEF"]
    if case == "duplicate":
        rows[-1]["route"] = "B"
    elif case == "old":
        rows[-1]["updated_at"] = (now - timedelta(days=1)).isoformat()
    elif case == "empty":
        return "[]"
    elif case == "broken":
        return "[{"
    elif case != "good":
        raise ValueError("Choose good, broken, empty, duplicate or old")
    return json.dumps(rows, indent=2)


if __name__ == "__main__":
    _, folder = load_config("settings.json")
    path = folder / "status.json"
    case = sys.argv[1] if len(sys.argv) > 1 else "good"
    path.write_text(make_sample(case), encoding="utf-8")
    print("Wrote", case, "sample to", path)
