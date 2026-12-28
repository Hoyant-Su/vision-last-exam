#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "fundus": {
    "fundus_01": {
      "vessel_area_fraction": 0.0747,
      "superior_inferior_ratio": 1.165
    },
    "fundus_02": {
      "vessel_area_fraction": 0.0903,
      "superior_inferior_ratio": 1.083
    },
    "fundus_03": {
      "vessel_area_fraction": 0.0658,
      "superior_inferior_ratio": 1.164
    },
    "fundus_04": {
      "vessel_area_fraction": 0.1159,
      "superior_inferior_ratio": 1.041
    },
    "fundus_05": {
      "vessel_area_fraction": 0.096,
      "superior_inferior_ratio": 1.002
    },
    "fundus_06": {
      "vessel_area_fraction": 0.0836,
      "superior_inferior_ratio": 1.219
    },
    "fundus_07": {
      "vessel_area_fraction": 0.0881,
      "superior_inferior_ratio": 0.978
    },
    "fundus_08": {
      "vessel_area_fraction": 0.0977,
      "superior_inferior_ratio": 1.081
    },
    "fundus_09": {
      "vessel_area_fraction": 0.0841,
      "superior_inferior_ratio": 0.999
    },
    "fundus_10": {
      "vessel_area_fraction": 0.0784,
      "superior_inferior_ratio": 0.789
    }
  }
}
EOF
