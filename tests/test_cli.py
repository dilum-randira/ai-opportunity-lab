"""Regression coverage for the offline CLI JSON loader."""
import tempfile
import unittest
from pathlib import Path

from orderpilot.cli import _load


class JsonInputTests(unittest.TestCase):
    def load_text(self, raw):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "input.json"
            path.write_text(raw, encoding="utf-8")
            return _load(str(path))

    def test_rejects_duplicate_catalog_sku(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            self.load_text('{"NUT250": "1200.00", "NUT250": "2500.00"}')

    def test_rejects_duplicate_message_field(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            self.load_text('[{"id": "first", "id": "second", "text": "1 x NUT250"}]')

    def test_rejects_duplicate_nested_key(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON key"):
            self.load_text('{"config": {"currency": "LKR", "currency": "USD"}}')

    def test_allows_same_key_in_distinct_objects(self):
        messages = self.load_text(
            '[{"id": "one", "text": "1 x NUT250"}, '
            '{"id": "two", "text": "2 x NUT250"}]'
        )
        self.assertEqual([message["id"] for message in messages], ["one", "two"])

    def test_accepts_valid_catalog(self):
        self.assertEqual(
            self.load_text('{"NUT250": "1200.00", "NUT500": "2000.00"}'),
            {"NUT250": "1200.00", "NUT500": "2000.00"},
        )


if __name__ == "__main__":
    unittest.main()
