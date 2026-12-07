#!/usr/bin/env bash
set -euo pipefail
case "${1:-}" in
  --*) echo "unknown flag: $1" >&2; exit 2 ;;
  *) echo "Hello, ${1:-world}" ;;
esac
