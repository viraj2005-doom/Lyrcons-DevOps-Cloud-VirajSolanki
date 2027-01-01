
import json
import sys
from pathlib import Path
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial

BASE_DIR = Path(__file__).resolve().parent


def load_config(config_file):
    config_path = (BASE_DIR / config_file).resolve()

    if not config_path.is_relative_to(BASE_DIR):
        raise ValueError("Invalid configuration file path")

    if not config_path.is_file():
        raise FileNotFoundError("Configuration file not found")

    with config_path.open("r", encoding="utf-8") as file:
        config = json.load(file)

    # Safe defaults
    port = config.get("port", 8000)
    folder = config.get("public_folder", "public-v1")

    if isinstance(port, bool) or not isinstance(port, int):
        raise ValueError("Port must be an integer")

    if not 1024 <= port <= 65535:
        raise ValueError("Port must be between 1024 and 65535")

    if not isinstance(folder, str) or not folder.strip():
        raise ValueError("Invalid public folder")

    public_dir = (BASE_DIR / folder).resolve()

    if not public_dir.is_relative_to(BASE_DIR):
        raise ValueError("Public folder must be inside project")

    if not public_dir.is_dir():
        raise FileNotFoundError("Public folder does not exist")

    return port, public_dir


def main():
    config_file = sys.argv[1] if len(sys.argv) > 1 else "settings-1.json"

    try:
        port, public_dir = load_config(config_file)

        handler = partial(
            SimpleHTTPRequestHandler,
            directory=str(public_dir)
        )

        server = ThreadingHTTPServer(
            ("127.0.0.1", port),
            handler
        )

        print(f"Server running at http://127.0.0.1:{port}")
        print(f"Serving folder: {public_dir}")
        print("Press CTRL+C to stop.")

        server.serve_forever()

    except KeyboardInterrupt:
        print("\nServer stopped.")

    except (ValueError, FileNotFoundError, json.JSONDecodeError, OSError) as error:
        print(f"ERROR: {error}")


if __name__ == "__main__":
    main()
