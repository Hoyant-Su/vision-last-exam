#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "matches": {
    "ct_01.png": {
      "pet": "pet_13.png",
      "ct_coronal_y": 166.5,
      "pet_axial_z": 168.12
    },
    "ct_02.png": {
      "pet": "pet_04.png",
      "ct_coronal_y": 126.5,
      "pet_axial_z": 123.81
    },
    "ct_03.png": {
      "pet": "pet_09.png",
      "ct_coronal_y": 152.5,
      "pet_axial_z": 182.88
    },
    "ct_04.png": {
      "pet": "pet_11.png",
      "ct_coronal_y": 126.5,
      "pet_axial_z": 109.04
    },
    "ct_05.png": {
      "pet": "pet_07.png",
      "ct_coronal_y": 92.5,
      "pet_axial_z": 123.81
    },
    "ct_06.png": {
      "pet": "pet_10.png",
      "ct_coronal_y": 132.5,
      "pet_axial_z": 111.5
    },
    "ct_07.png": {
      "pet": "pet_03.png",
      "ct_coronal_y": 124.5,
      "pet_axial_z": 163.19
    },
    "ct_08.png": {
      "pet": "pet_02.png",
      "ct_coronal_y": 144.5,
      "pet_axial_z": 165.65
    },
    "ct_09.png": {
      "pet": "pet_01.png",
      "ct_coronal_y": 160.5,
      "pet_axial_z": 143.5
    },
    "ct_10.png": {
      "pet": "pet_06.png",
      "ct_coronal_y": 154.5,
      "pet_axial_z": 195.19
    },
    "ct_11.png": {
      "pet": "pet_12.png",
      "ct_coronal_y": 118.5,
      "pet_axial_z": 131.19
    },
    "ct_12.png": {
      "pet": "pet_08.png",
      "ct_coronal_y": 138.5,
      "pet_axial_z": 116.42
    },
    "ct_13.png": {
      "pet": "pet_05.png",
      "ct_coronal_y": 116.5,
      "pet_axial_z": 141.04
    }
  }
}
EOF
