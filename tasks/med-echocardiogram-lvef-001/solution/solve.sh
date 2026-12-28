#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "lvef_pct": {
    "case_01": 50.7,
    "case_02": 58.5,
    "case_03": 70.4,
    "case_04": 36.9,
    "case_05": 74.2,
    "case_06": 42.5,
    "case_07": 31.2,
    "case_08": 28.9,
    "case_09": 62.1,
    "case_10": 62.6
  }
}
EOF
