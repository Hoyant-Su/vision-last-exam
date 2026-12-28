#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "diagnoses": {
    "leaf_01": "blight_D",
    "leaf_02": "blight_A",
    "leaf_03": "blight_B",
    "leaf_04": "blight_B",
    "leaf_05": "blight_B",
    "leaf_06": "blight_C",
    "leaf_07": "blight_C",
    "leaf_08": "blight_D",
    "leaf_09": "blight_B",
    "leaf_10": "blight_D",
    "leaf_11": "blight_A",
    "leaf_12": "blight_C",
    "leaf_13": "blight_A",
    "leaf_14": "blight_A",
    "leaf_15": "blight_B"
  }
}
EOF
