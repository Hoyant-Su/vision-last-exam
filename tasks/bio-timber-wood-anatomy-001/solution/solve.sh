#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "species": {
    "section_01": "timber_D",
    "section_02": "timber_B",
    "section_03": "timber_A",
    "section_04": "timber_D",
    "section_05": "timber_C",
    "section_06": "timber_A",
    "section_07": "timber_A",
    "section_08": "timber_B",
    "section_09": "timber_D",
    "section_10": "timber_D",
    "section_11": "timber_C",
    "section_12": "timber_D",
    "section_13": "timber_A",
    "section_14": "timber_A",
    "section_15": "timber_B"
  }
}
EOF
