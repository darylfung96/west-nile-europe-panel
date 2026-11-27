"""Bibliography ledger: format, blocks, and citation agreement.

The ledger is the only place a reference can enter the paper. These tests check
that a malformed line cannot be skipped silently, that a duplicate key cannot
shadow an earlier entry, and that a citation in the manuscript resolves to
exactly one ledger row.
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import check_bibliography as B  # noqa: E402

GOOD = (
    "## Entries\n"
    "- [@alpha] A Author, B Author|2024|A title|J Test|12|1-10|"
    "10.1234/abc|wnv-europe|2026-11-19|supports the first claim\n"
)
SECOND = (
    "- [@beta] C Author|2023|B title|J Test|3|11-20|"
    "10.1234/def|climate-vector|unverified|supports the second claim\n"
)


class TestParse(unittest.TestCase):
    def _write(self, text: str) -> Path:
        handle = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False)
        handle.write(text)
        handle.close()
        return Path(handle.name)

    def test_good_entry_parses(self):
        entries, errors = B.parse(self._write(GOOD))
        self.assertEqual(errors, [])
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0]["key"], "alpha")
        self.assertEqual(entries[0]["block"], "wnv-europe")

    def test_wrong_field_count_is_an_error(self):
        text = "## Entries\n- [@gamma] only|three|fields\n"
        entries, errors = B.parse(self._write(text))
        self.assertEqual(entries, [])
        self.assertTrue(errors)

    def test_duplicate_key_is_an_error(self):
        entries, errors = B.parse(self._write(GOOD + GOOD.split("\n", 1)[1]))
        self.assertEqual(len(entries), 2)
        self.assertTrue(any("duplicate" in e for e in errors))

    def test_unknown_block_is_an_error(self):
        text = GOOD.replace("wnv-europe", "made-up-block")
        _, errors = B.parse(self._write(text))
        self.assertTrue(any("unknown block" in e for e in errors))

    def test_malformed_doi_is_an_error(self):
        text = GOOD.replace("10.1234/abc", "not-a-doi")
        _, errors = B.parse(self._write(text))
        self.assertTrue(any("DOI" in e for e in errors))

    def test_empty_claim_is_an_error(self):
        text = GOOD.rstrip("\n")[:-len("supports the first claim")] + "\n"
        _, errors = B.parse(self._write(text))
        self.assertTrue(any("claim" in e for e in errors))

    def test_comments_and_blanks_are_skipped(self):
        entries, errors = B.parse(self._write("# a heading\n\n" + GOOD))
        self.assertEqual(errors, [])
        self.assertEqual(len(entries), 1)

    def test_prose_before_the_entries_heading_is_not_an_entry(self):
        # The ledger opens with a format table and a block table. Parsing those
        # as entries was the bug that made the checker report 20 false errors.
        text = ("# References\n\nA sentence.\n\n| Block | Holds |\n|---|---|\n"
                "| `wnv-europe` | WNV |\n\n" + GOOD)
        entries, errors = B.parse(self._write(text))
        self.assertEqual(errors, [])
        self.assertEqual(len(entries), 1)


class TestCitations(unittest.TestCase):
    def test_citation_keys_are_found(self):
        text = "As shown [@alpha], and also [@beta] and [@alpha] again."
        self.assertEqual(B.cited_keys(text), {"alpha", "beta"})

    def test_malformed_citation_is_ignored(self):
        self.assertEqual(B.cited_keys("[@] and [alpha] and [@alpha]"), {"alpha"})


class TestBlocks(unittest.TestCase):
    def test_minimums_sum_below_the_target(self):
        # A target above the sum of the minimums is what stops a short block
        # being filled with any citation that happens to exist.
        self.assertLess(sum(B.BLOCKS.values()), B.TARGET)
        self.assertEqual(sum(B.BLOCKS.values()), 77)

    def test_block_counts_count_every_entry(self):
        entries = [{"block": "wnv-europe"}, {"block": "wnv-europe"},
                   {"block": "transfer"}]
        counts = B.block_counts(entries)
        self.assertEqual(counts["wnv-europe"], 2)
        self.assertEqual(counts["transfer"], 1)
        self.assertEqual(counts["land-water"], 0)


if __name__ == "__main__":
    unittest.main()
