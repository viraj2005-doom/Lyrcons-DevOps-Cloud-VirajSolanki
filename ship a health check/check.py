
import sys
import json
import urllib.request
import urllib.error


def check_health(url, expected_version):

    try:
        # Send HTTP GET request
        with urllib.request.urlopen(url, timeout=5) as response:

            # Read response status
            status_code = response.status

            # Read JSON response
            body = json.loads(response.read().decode())

        # Verify status and version
        if (
            status_code == 200
            and body.get("status") == "ok"
            and body.get("version") == expected_version
        ):
            print(
                f"PASS: status={status_code}, "
                f"version={body.get('version')}"
            )
            return 0

        else:
            print(
                f"FAIL: status={status_code}, "
                f"version={body.get('version')}"
            )
            return 1

    except Exception as error:

        print(f"FAIL: {error}")
        return 1


if __name__ == "__main__":

    if len(sys.argv) != 3:
        print("Usage: python check.py URL EXPECTED_VERSION")
        sys.exit(1)

    url = sys.argv[1]
    expected_version = sys.argv[2]

    sys.exit(check_health(url, expected_version))
