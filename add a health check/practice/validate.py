
import json
from datetime import datetime

STATES = {"On time", "Delayed", "Cancelled"}

KEYS = {"route", "state", "updated_at", "version"}


def unique_keys(pairs):
    """Reject duplicate keys in a JSON object."""
    result = {}

    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key!r}")

        result[key] = value

    return result


def reject_constant(value):
    """Reject non-standard JSON constants such as NaN."""
    raise ValueError(f"invalid JSON constant: {value}")


def aware(value):
    """Check whether a timestamp is ISO 8601 with an offset."""

    if not isinstance(value, str):
        return False

    try:
        parsed = datetime.fromisoformat(value)
        return (
            parsed.tzinfo is not None
            and parsed.utcoffset() is not None
        )
    except ValueError:
        return False


def validate(text):
    """Return all validation errors. Empty list means valid."""

    if not text.strip():
        return ["file is empty"]

    try:
        rows = json.loads(
            text,
            object_pairs_hook=unique_keys,
            parse_constant=reject_constant
        )
    except ValueError as exc:
        return [f"not valid JSON: {exc}"]

    if not isinstance(rows, list) or not rows:
        return ["top level must be a non-empty list"]

    errors = []
    seen = {}

    for n, row in enumerate(rows, 1):

        if not isinstance(row, dict) or set(row) != KEYS:
            errors.append(
                f"row {n}: fields must be {sorted(KEYS)}"
            )
            continue

        route = row["route"]

        if not isinstance(route, str) or not route.strip():
            errors.append(f"row {n}: route is blank")

        else:
            normalized_route = route.strip().casefold()

            if normalized_route in seen:
                errors.append(
                    f"row {n}: route {route!r} repeats "
                    f"row {seen[normalized_route]}"
                )
            else:
                seen[normalized_route] = n

        state = row["state"]

        if not isinstance(state, str) or state not in STATES:
            errors.append(
                f"row {n}: unknown state {state!r}"
            )

        if not aware(row["updated_at"]):
            errors.append(
                f"row {n}: updated_at needs ISO 8601 with offset"
            )

        version = row["version"]

        if type(version) is not int or version < 1:
            errors.append(
                f"row {n}: version must be an integer >= 1"
            )

    return errors
