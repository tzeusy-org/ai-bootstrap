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
        fields = {
            "EXECUTABLE_SHAPE": "EXECUTABLE" if flags == "none" else "OVERGROWN",
            "SHAPE_SIZE_FLAGS": flags,
            "ACTIVE_CHANGE_COUNT": 2,
            "STALE_CHANGE_COUNT": 0,
            "REQ_COUNT": 9,
            "REQ_TEST_CITED_COUNT": 9,
            "INSTRUCTION_FILE_LINES": 80,
            "GOVERNANCE_FILE_COUNT": 45,
            "PRODUCT_FILE_COUNT": 40,
            "GOVERNANCE_DOC_MAX_LINES": 900,
            "GOVERNANCE_TOTAL_LINES": 2500,
        }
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

    def test_compare_relative_document_burden(self):
        prior = self.scan("docs-exceed-code")
        for docs, product, expected in (
            (46, 43, "check"),
            (90, 80, "check"),
            (47, 41, "full"),
            (45, 0, "full"),
        ):
            with self.subTest(docs=docs, product=product):
                current = self.scan(
                    "docs-exceed-code",
                    GOVERNANCE_FILE_COUNT=docs,
                    PRODUCT_FILE_COUNT=product,
                )
                self.assertEqual(checkpoint(current, prior), expected)

        no_product = self.scan("docs-exceed-code", PRODUCT_FILE_COUNT=0)
        more_docs = self.scan(
            "docs-exceed-code", PRODUCT_FILE_COUNT=0, GOVERNANCE_FILE_COUNT=46
        )
        self.assertEqual(checkpoint(more_docs, no_product), "full")

    def test_unknown_staleness_requires_inspection_without_a_full_loop(self):
        unknown = self.scan("stale-changes", STALE_CHANGE_COUNT="unknown")
        known = self.scan("stale-changes", STALE_CHANGE_COUNT=1)
        self.assertEqual(checkpoint(unknown, known), "full")
        self.assertEqual(checkpoint(unknown, unknown), "check")
        self.assertEqual(checkpoint(unknown, unknown, delivered=2), "governance")
        self.assertEqual(checkpoint(known, unknown), "full")

    def test_new_cited_obligations_still_need_review(self):
        current = self.scan(REQ_COUNT=10, REQ_TEST_CITED_COUNT=10)
        self.assertEqual(checkpoint(current, self.scan()), "governance")

    def test_spec_drift_even_when_size_is_stable(self):
        prior = self.scan("oversized-doc")
        self.assertEqual(
            checkpoint(self.scan("oversized-doc", REQ_COUNT=10), prior), "governance"
        )
        self.assertEqual(checkpoint(self.scan(), spec_growth=True), "governance")
        self.assertEqual(
            checkpoint(self.scan(EXECUTABLE_SHAPE="UNPROVEN")), "governance"
        )

    def test_drag_flags_trigger_full_and_avoid_loops(self):
        apparatus = self.scan(DRAG_FLAGS="apparatus-tax", APPARATUS_COMMIT_PCT_100=40)
        self.assertEqual(checkpoint(apparatus), "full")
        self.assertEqual(checkpoint(apparatus, apparatus, delivered=1), "check")
        self.assertEqual(checkpoint(apparatus, apparatus, delivered=2), "governance")
        worse = self.scan(DRAG_FLAGS="apparatus-tax", APPARATUS_COMMIT_PCT_100=45)
        self.assertEqual(checkpoint(worse, apparatus), "full")
        improved = self.scan(DRAG_FLAGS="apparatus-tax", APPARATUS_COMMIT_PCT_100=38)
        self.assertEqual(checkpoint(improved, apparatus), "check")

        # Saturated stale PRs ("100+"): worsening to 100+ triggers full, stable 100+ does not loop, improving to 50 stays check.
        ten_prs = self.scan(DRAG_FLAGS="stale-prs", STALE_PR_COUNT=10)
        saturated = self.scan(DRAG_FLAGS="stale-prs", STALE_PR_COUNT="100+")
        fifty_prs = self.scan(DRAG_FLAGS="stale-prs", STALE_PR_COUNT=50)
        self.assertEqual(checkpoint(saturated, ten_prs), "full")
        self.assertEqual(checkpoint(saturated, saturated), "check")
        self.assertEqual(checkpoint(fifty_prs, saturated), "check")

        # New epic-sprawl after clean prior scan escalates to full.
        sprawl = self.scan(DRAG_FLAGS="epic-sprawl", OPEN_EPIC_COUNT=6)
        self.assertEqual(checkpoint(sprawl, self.scan()), "full")

    def test_invalid_information_cannot_clear_review(self):
        for fields in (
            {"REQ_COUNT": None},
            {"REQ_COUNT": 3},
            {"EXECUTABLE_SHAPE": "OVERGROWN"},
            {"DRAG_FLAGS": "bogus-drag"},
            {"DRAG_FLAGS": "epic-sprawl"},
            {"DRAG_FLAGS": "epic-sprawl", "OPEN_EPIC_COUNT": "unknown"},
        ):
            with self.assertRaises((ValueError, KeyError)):
                self.scan(**fields)
        with self.assertRaises(ValueError):
            checkpoint(self.scan(), delivered=-1)


if __name__ == "__main__":
    unittest.main()
