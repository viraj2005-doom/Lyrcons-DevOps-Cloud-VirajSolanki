"""Check for the required file before starting the Day 003 server."""
import sys
import time

from app import load_config, main

if "--delay" in sys.argv:
    time.sleep(3)
_, folder = load_config("settings.json")
if not (folder / "status.json").is_file():
    sys.exit(f"Cannot start: missing {folder / 'status.json'}")
sys.argv = ["app.py", "settings.json"]
main()
