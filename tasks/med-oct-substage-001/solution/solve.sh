#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "diagnoses": {
    "scan_01": "AMD_intermediate",
    "scan_02": "NO",
    "scan_03": "AMD_late",
    "scan_04": "DME",
    "scan_05": "DME",
    "scan_06": "AMD_early",
    "scan_07": "ERM",
    "scan_08": "NO",
    "scan_09": "RVO",
    "scan_10": "RAO",
    "scan_11": "AMD_early",
    "scan_12": "VID_VMT",
    "scan_13": "RVO",
    "scan_14": "VID_LH",
    "scan_15": "VID_MH",
    "scan_16": "AMD_intermediate"
  }
}
EOF
