#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "diagnoses": {
    "leaf_01": "lesion_D",
    "leaf_02": "lesion_C",
    "leaf_03": "lesion_C",
    "leaf_04": "lesion_B",
    "leaf_05": "lesion_B",
    "leaf_06": "lesion_A",
    "leaf_07": "lesion_A",
    "leaf_08": "lesion_A",
    "leaf_09": "lesion_C",
    "leaf_10": "lesion_C",
    "leaf_11": "lesion_D",
    "leaf_12": "lesion_C",
    "leaf_13": "lesion_B",
    "leaf_14": "lesion_D",
    "leaf_15": "lesion_A"
  }
}
EOF
