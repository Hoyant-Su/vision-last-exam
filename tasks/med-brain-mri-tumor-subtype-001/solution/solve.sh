#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "findings": {
    "scan_01": "finding_B",
    "scan_02": "finding_B",
    "scan_03": "finding_D",
    "scan_04": "finding_C",
    "scan_05": "finding_D",
    "scan_06": "finding_D",
    "scan_07": "finding_A",
    "scan_08": "finding_D",
    "scan_09": "finding_A",
    "scan_10": "finding_C",
    "scan_11": "finding_D",
    "scan_12": "finding_C",
    "scan_13": "finding_B",
    "scan_14": "finding_A",
    "scan_15": "finding_B"
  }
}
EOF
