
import os
import sys
import shutil
import tempfile
from pathlib import Path

from validate import validate

BASE_DIR = Path(__file__).resolve().parent
STATUS_FILE = BASE_DIR / "status.json"
BACKUP_FILE = BASE_DIR / "status.json.bak"


def atomic_replace(content):

    errors = validate(content)

    if errors:
        print("Update refused:")
        for error in errors:
            print("-", error)
        return False

    temp_path = None

    try:
        # Create temporary file in the same directory.
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=BASE_DIR,
            delete=False
        ) as temp:

            temp.write(content)
            temp.flush()
            os.fsync(temp.fileno())
            temp_path = Path(temp.name)

        # Preserve the previous valid version.
        if STATUS_FILE.exists():
            shutil.copy2(STATUS_FILE, BACKUP_FILE)

        # Atomically replace the original file.
        os.replace(temp_path, STATUS_FILE)

        print("Status file updated successfully.")
        return True

    finally:
        if temp_path and temp_path.exists():
            temp_path.unlink()


def rollback():

    if not BACKUP_FILE.exists():
        print("No backup file available.")
        return False

    content = BACKUP_FILE.read_text(encoding="utf-8")
    errors = validate(content)

    if errors:
        print("Backup is invalid:", errors)
        return False

    return atomic_replace(content)


if __name__ == "__main__":

    if len(sys.argv) == 2 and sys.argv[1] == "--rollback":
        rollback()

    elif len(sys.argv) == 2:
        candidate = Path(sys.argv[1])

        if not candidate.is_absolute():
            candidate = BASE_DIR / candidate

        try:
            content = candidate.read_text(encoding="utf-8")
            atomic_replace(content)
        except OSError as exc:
            print(f"Cannot read candidate: {exc}")

    else:
        print("Usage:")
        print("python update_status.py samples/valid.json")
        print("python update_status.py --rollback")
