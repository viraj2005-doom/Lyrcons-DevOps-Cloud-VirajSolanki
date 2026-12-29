
import json
import unittest

from validate import validate

GOOD = {
    "route": "A",
    "state": "On time",
    "updated_at": "2026-12-29T10:00:00+05:30",
    "version": 1
}


class TestShuttleValidator(unittest.TestCase):

    def test_valid_file(self):
        self.assertEqual(validate(json.dumps([GOOD])), [])

    def test_blank_route(self):
        row = {**GOOD, "route": " "}
        self.assertTrue(
            any("route is blank" in e
                for e in validate(json.dumps([row])))
        )

    def test_repeated_route(self):
        rows = [GOOD, {**GOOD, "version": 2}]
        self.assertTrue(
            any("repeats row 1" in e
                for e in validate(json.dumps(rows)))
        )

    def test_unknown_state(self):
        row = {**GOOD, "state": "Late"}
        self.assertTrue(
            any("unknown state" in e
                for e in validate(json.dumps([row])))
        )

    def test_bad_timestamp(self):
        row = {**GOOD, "updated_at": "2026-12-29T10:00:00"}
        self.assertTrue(
            any("ISO 8601 with offset" in e
                for e in validate(json.dumps([row])))
        )

    def test_empty_file(self):
        self.assertEqual(validate(""), ["file is empty"])

    def test_invalid_version(self):
        row = {**GOOD, "version": True}
        self.assertTrue(
            any("version must be an integer" in e
                for e in validate(json.dumps([row])))
        )

    def test_duplicate_json_key(self):
        raw = '[{"route":"A","route":"B","state":"On time",' \
              '"updated_at":"2026-12-29T10:00:00+05:30",' \
              '"version":1}]'
        self.assertTrue(
            any("duplicate key" in e for e in validate(raw))
        )

    def test_missing_fields(self):
        row = {"route": "A", "state": "On time"}
        self.assertTrue(
            any("fields must be" in e
                for e in validate(json.dumps([row])))
        )


if __name__ == "__main__":
    unittest.main()
