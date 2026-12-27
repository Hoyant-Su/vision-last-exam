#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "species": {
    "section_01": "timber_B",
    "section_02": "timber_D",
    "section_03": "timber_A",
    "section_04": "timber_C",
    "section_05": "timber_A",
    "section_06": "timber_D",
    "section_07": "timber_C",
    "section_08": "timber_C",
    "section_09": "timber_A",
    "section_10": "timber_A",
    "section_11": "timber_C",
    "section_12": "timber_A",
    "section_13": "timber_D",
    "section_14": "timber_D",
    "section_15": "timber_B",
    "section_16": "timber_B"
  }
}
EOF
