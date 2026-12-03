"""Unit tests for the local QA reference checker."""

import tempfile
import unittest
from pathlib import Path

from check_references import check_file_references, references, resolve_reference


class ReferenceCheckerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        (self.root / "docs" / "qa").mkdir(parents=True)
        (self.root / "data").mkdir()
        self.source = self.root / "docs" / "qa" / "record.md"
        self.source.write_text("", encoding="utf-8")
        (self.root / "docs" / "qa" / "good.jpg").write_bytes(b"img")
        (self.root / "data" / "source.jpg").write_bytes(b"img")

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_markdown_link(self):
        self.source.write_text("[good](good.jpg)\n", encoding="utf-8")
        self.assertEqual(check_file_references(self.source, self.root), (1, [], []))

    def test_broken_markdown_link(self):
        self.source.write_text("[missing](missing.jpg)\n", encoding="utf-8")
        self.assertEqual(check_file_references(self.source, self.root), (1, ["missing.jpg"], []))

    def test_json_evidence_path_and_null(self):
        p = self.root / "docs/qa/record.json"
        p.write_text('{"evidence":"../../data/source.jpg","optional":null}', encoding="utf-8")
        self.assertEqual(references(p), ["../../data/source.jpg"])
        self.assertEqual(check_file_references(p, self.root), (1, [], []))

    def test_csv_evidence_path(self):
        p = self.root / "docs/qa/record.csv"
        p.write_text("evidence\n../../data/source.jpg\n", encoding="utf-8")
        self.assertEqual(references(p), ["../../data/source.jpg"])
        self.assertEqual(check_file_references(p, self.root), (1, [], []))

    def test_relative_path(self):
        self.assertEqual(resolve_reference(self.source, "good.jpg", self.root), self.root / "docs/qa/good.jpg")

    def test_root_relative_project_path(self):
        self.assertEqual(resolve_reference(self.source, "data/source.jpg", self.root), self.root / "data/source.jpg")

    def test_external_url(self):
        self.source.write_text("[external](https://example.com/a.jpg)\n", encoding="utf-8")
        self.assertEqual(check_file_references(self.source, self.root), (0, [], []))

    def test_null_evidence_is_not_a_reference(self):
        p = self.root / "docs/qa/record.json"
        p.write_text('{"evidence":null}', encoding="utf-8")
        self.assertEqual(references(p), [])

    def test_historical_asset_is_still_checked_as_a_file(self):
        p = self.root / "docs/qa/record.json"
        p.write_text('{"status":"HISTORICAL_REJECTED_PROPOSAL","evidence":"docs/qa/good.jpg"}', encoding="utf-8")
        self.assertEqual(check_file_references(p, self.root), (1, [], []))

    def test_directory_traversal_is_rejected(self):
        self.source.write_text("[unsafe](../../../../outside.jpg)\n", encoding="utf-8")
        self.assertEqual(check_file_references(self.source, self.root), (0, [], ["../../../../outside.jpg"]))

    def test_missing_asset(self):
        self.source.write_text("[missing](missing.jpg)\n", encoding="utf-8")
        self.assertEqual(check_file_references(self.source, self.root), (1, ["missing.jpg"], []))


if __name__ == "__main__":
    unittest.main()
