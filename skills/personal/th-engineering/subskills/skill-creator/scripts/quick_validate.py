#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6"]
# ///
"""Run the th-engineering package audit from the creator CLI."""

import argparse
import sys
from pathlib import Path

# The router ships the creator and the canonical auditor together.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skill-standards" / "scripts"))
from audit_skill import audit_one, valid_name


def validate_skill(skill_path, *, staged=False):
    report = audit_one(Path(skill_path).resolve(), stale_days=180, staged=staged)
    messages = [f"ERROR  {error}" for error in report.errors]
    messages.extend(f"WARN   {warning}" for warning in report.warnings)
    return not report.errors, "\n".join(messages) or "Skill is valid!"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_directory")
    valid, message = validate_skill(parser.parse_args().skill_directory)
    print(message)
    sys.exit(0 if valid else 1)
