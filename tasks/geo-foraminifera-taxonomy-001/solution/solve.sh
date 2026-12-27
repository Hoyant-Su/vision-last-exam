#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "classifications": {
    "specimen_01": "species_A",
    "specimen_02": "species_B",
    "specimen_03": "species_F",
    "specimen_04": "species_D",
    "specimen_05": "species_F",
    "specimen_06": "species_D",
    "specimen_07": "species_E",
    "specimen_08": "species_A",
    "specimen_09": "species_A",
    "specimen_10": "species_E",
    "specimen_11": "species_C",
    "specimen_12": "species_A",
    "specimen_13": "species_C",
    "specimen_14": "species_B",
    "specimen_15": "species_E",
    "specimen_16": "species_D",
    "specimen_17": "species_B",
    "specimen_18": "species_C"
  }
}
EOF
