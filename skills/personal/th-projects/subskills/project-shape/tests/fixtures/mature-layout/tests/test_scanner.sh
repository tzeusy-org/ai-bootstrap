#!/usr/bin/env bash
# Spec: REQ-scanner-001
set -euo pipefail
grep -q 'SHAPE_LEVEL=MATURE' <<< "$(bash scripts/scan.sh)"
