#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "tissues": {
    "patch_01": "tissue_D",
    "patch_02": "tissue_A",
    "patch_03": "tissue_B",
    "patch_04": "tissue_A",
    "patch_05": "tissue_B",
    "patch_06": "tissue_C",
    "patch_07": "tissue_A",
    "patch_08": "tissue_C",
    "patch_09": "tissue_C",
    "patch_10": "tissue_D",
    "patch_11": "tissue_C",
    "patch_12": "tissue_B",
    "patch_13": "tissue_A",
    "patch_14": "tissue_C",
    "patch_15": "tissue_D"
  }
}
EOF
