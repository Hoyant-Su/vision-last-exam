#!/usr/bin/env bash
set -euo pipefail

mkdir -p /logs/verifier
python3 "$(dirname "$0")/evaluate.py" /workspace/answer.json "$(dirname "$0")/gt.json"
test -s /logs/verifier/reward.txt
test -s /logs/verifier/report.json
