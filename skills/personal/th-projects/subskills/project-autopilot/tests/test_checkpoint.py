#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Exercise review cadence and warning changes against the scanner format."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from checkpoint import checkpoint, read_scan


class CheckpointTest(unittest.TestCase):
    def scan(self, flags="none", **changes):
        fields = dict(
            EXECUTABLE_SHAPE="EXECUTABLE" if flags == "none" else "OVERGROWN",
            SHAPE_SIZE_FLAGS=flags,
            ACTIVE_CHANGE_COUNT=2,
            STALE_CHANGE_COUNT=0,
            REQ_COUNT=9,
            REQ_TEST_CITED_COUNT=9,
            INSTRUCTION_FILE_LINES=80,
            GOVERNANCE_FILE_COUNT=45,
            PRODUCT_FILE_COUNT=40,
            GOVERNANCE_DOC_MAX_LINES=900,
            GOVERNANCE_TOTAL_LINES=2500,
        )
        fields.update(changes)
        with tempfile.TemporaryDirectory() as root:
            path = Path(root) / "scan"
            path.write_text(
                "## Machine Check\n"
                + "".join(f"{k}={v}\n" for k, v in fields.items() if v is not None)
            )
            return read_scan(path)

    def test_stable_warning_does_not_cancel_cadence(self):
        scan = self.scan("oversized-doc")
        self.assertEqual(checkpoint(scan), "full")
        self.assertEqual(checkpoint(scan, scan, delivered=1), "check")
        self.assertEqual(checkpoint(scan, scan, delivered=2), "governance")
        self.assertEqual(checkpoint(scan, scan, milestone=True), "full")

    def test_changed_risk_under_same_or_new_flag(self):
        prior = self.scan("oversized-doc")
        for scan in (
            self.scan("oversized-doc", GOVERNANCE_DOC_MAX_LINES=901),
            self.scan("oversized-doc,governance-lines"),
        ):
            self.assertEqual(checkpoint(scan, prior, delivered=2), "full")
        prior = self.scan("docs-exceed-code")
        self.assertEqual(
            checkpoint(self.scan("docs-exceed-code", PRODUCT_FILE_COUNT=39), prior),
            "full",
        )

    def test_spec_drift_even_when_size_is_stable(self):
        prior = self.scan("oversized-doc")
        self.assertEqual(
            checkpoint(self.scan("oversized-doc", REQ_COUNT=10), prior), "governance"
        )
        self.assertEqual(checkpoint(self.scan(), spec_growth=True), "governance")
        self.assertEqual(
            checkpoint(self.scan(EXECUTABLE_SHAPE="UNPROVEN")), "governance"
        )

    def test_invalid_information_cannot_clear_review(self):
        for fields in (
            dict(REQ_COUNT=None),
            dict(REQ_COUNT=3),
            dict(EXECUTABLE_SHAPE="OVERGROWN"),
        ):
            with self.assertRaises((ValueError, KeyError)):
                self.scan(**fields)
        with self.assertRaises(ValueError):
            checkpoint(self.scan(), delivered=-1)


if __name__ == "__main__":
    unittest.main()
