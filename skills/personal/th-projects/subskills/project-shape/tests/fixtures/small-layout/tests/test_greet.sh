#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

# Spec: REQ-greeter-001
[ "$(bash src/greet.sh Ada)" = "Hello, Ada" ]
# Spec: REQ-greeter-002
[ "$(bash src/greet.sh)" = "Hello, world" ]
# Spec: REQ-greeter-003
if bash src/greet.sh --shout 2>/dev/null; then exit 1; fi
bash src/greet.sh --shout 2>&1 | grep -q -- '--shout'
