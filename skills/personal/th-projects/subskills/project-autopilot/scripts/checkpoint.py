#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Recommend review depth from shape-scan output. No project writes."""

import argparse
from pathlib import Path
from typing import NamedTuple

METRICS = {
    "instruction-file": ("INSTRUCTION_FILE_LINES",),
    "docs-exceed-code": ("GOVERNANCE_FILE_COUNT", "PRODUCT_FILE_COUNT"),
    "oversized-doc": ("GOVERNANCE_DOC_MAX_LINES",),
    "governance-lines": ("GOVERNANCE_TOTAL_LINES",),
    "stale-changes": ("ACTIVE_CHANGE_COUNT", "STALE_CHANGE_COUNT"),
}

DRAG_METRICS = {
    "apparatus-tax": ("APPARATUS_COMMIT_PCT_100",),
    "epic-sprawl": ("OPEN_EPIC_COUNT",),
    "stale-prs": ("STALE_PR_COUNT",),
}


class Scan(NamedTuple):
    shape: str
    flags: set[str]
    counts: dict[str, int | None]
    uncited: int
    drag_flags: set[str]
    drag_counts: dict[str, tuple[int, bool] | None]


def parse_drag_metric(key: str, value: str) -> tuple[int, bool] | None:
    if value == "unknown":
        return None
    if key == "STALE_PR_COUNT" and value == "100+":
        return (100, True)
    if value.isdecimal():
        return (int(value), False)
    raise ValueError(f"invalid {key}")


def read_scan(path: Path) -> Scan:
    _, marker, body = path.read_text().partition("## Machine Check\n")
    if not marker or marker in body:
        raise ValueError("expected one Machine Check section")
    fields = {}
    for line in body.splitlines():
        key, sep, value = line.partition("=")
        if sep and key.isupper():
            if key in fields:
                raise ValueError(f"duplicate {key}")
            fields[key] = value
    shape = fields["EXECUTABLE_SHAPE"]
    flags = set(fields["SHAPE_SIZE_FLAGS"].split(",")) - {"none"}
    if shape not in {"OVERGROWN", "UNPROVEN", "NONE", "EXECUTABLE"} or (
        bool(flags) != (shape == "OVERGROWN") or flags - METRICS.keys()
    ):
        raise ValueError("inconsistent executable shape")
    counts = {}
    for key in {"REQ_COUNT", "REQ_TEST_CITED_COUNT"}.union(*METRICS.values()):
        value = fields[key]
        if key == "STALE_CHANGE_COUNT" and value == "unknown":
            counts[key] = None
        elif value.isdecimal():
            counts[key] = int(value)
        else:
            raise ValueError(f"invalid {key}")
    uncited = counts["REQ_COUNT"] - counts["REQ_TEST_CITED_COUNT"]
    if uncited < 0:
        raise ValueError("citations exceed requirements")

    raw_drag = fields.get("DRAG_FLAGS", "none")
    drag_flags = set(raw_drag.split(",")) - {"none", ""}
    if drag_flags - DRAG_METRICS.keys():
        raise ValueError("unknown drag flag")
    drag_counts: dict[str, tuple[int, bool] | None] = {}
    for flag, keys in DRAG_METRICS.items():
        for key in keys:
            if key in fields:
                drag_counts[key] = parse_drag_metric(key, fields[key])
            elif flag in drag_flags:
                raise ValueError(f"missing {key} for {flag}")
            if flag in drag_flags and drag_counts.get(key) is None:
                raise ValueError(f"inconsistent {flag} with unknown {key}")

    return Scan(shape, flags, counts, uncited, drag_flags, drag_counts)


def worsened(flag, current, prior):
    if flag == "docs-exceed-code":
        docs, product = METRICS[flag]
        # Compare ratios without rounding. With no product, compare docs alone.
        if current[product] == prior[product] == 0:
            return current[docs] > prior[docs]
        return current[docs] * prior[product] > prior[docs] * current[product]
    for key in METRICS[flag]:
        now, before = current[key], prior[key]
        if now == before:
            continue
        if now is None or before is None or now > before:
            return True
    return False


def worsened_drag(flag, current, prior):
    for key in DRAG_METRICS[flag]:
        now, before = current.get(key), prior.get(key)
        if now == before:
            continue
        if now is None or before is None or now > before:
            return True
    return False


def checkpoint(
    current, reviewed=None, *, delivered=0, spec_growth=False, milestone=False
):
    shape, flags, counts, uncited, drag_flags, drag_counts = current
    if delivered < 0:
        raise ValueError("negative delivery count")
    if milestone:
        return "full"
    for flag in flags:
        if not reviewed or flag not in reviewed.flags:
            return "full"
        if worsened(flag, counts, reviewed.counts):
            return "full"
    for flag in drag_flags:
        if not reviewed or flag not in reviewed.drag_flags:
            return "full"
        if worsened_drag(flag, drag_counts, reviewed.drag_counts):
            return "full"
    if (
        delivered >= 2
        or spec_growth
        or (reviewed and counts["REQ_COUNT"] > reviewed.counts["REQ_COUNT"])
        or (shape == "UNPROVEN" and (not reviewed or reviewed.shape != shape))
        or uncited > (reviewed.uncited if reviewed else 0)
    ):
        return "governance"
    return "check"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scan", type=Path)
    parser.add_argument("--reviewed", type=Path)
    parser.add_argument("--delivered", type=int, required=True)
    parser.add_argument("--spec-growth", action="store_true")
    parser.add_argument("--milestone", action="store_true")
    args = parser.parse_args()
    try:
        print(
            checkpoint(
                read_scan(args.scan),
                args.reviewed and read_scan(args.reviewed),
                delivered=args.delivered,
                spec_growth=args.spec_growth,
                milestone=args.milestone,
            )
        )
    except (KeyError, ValueError, OSError) as error:
        parser.error(f"cannot assess checkpoint: {error}")


if __name__ == "__main__":
    main()
