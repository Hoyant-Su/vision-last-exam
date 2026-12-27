#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "classifications": {
    "specimen_01": "species_F",
    "specimen_02": "species_B",
    "specimen_03": "species_E",
    "specimen_04": "species_E",
    "specimen_05": "species_B",
    "specimen_06": "species_D",
    "specimen_07": "species_D",
    "specimen_08": "species_E",
    "specimen_09": "species_D",
    "specimen_10": "species_A",
    "specimen_11": "species_C",
    "specimen_12": "species_C",
    "specimen_13": "species_C",
    "specimen_14": "species_A",
    "specimen_15": "species_B",
    "specimen_16": "species_A",
    "specimen_17": "species_F",
    "specimen_18": "species_A"
  }
}
EOF
