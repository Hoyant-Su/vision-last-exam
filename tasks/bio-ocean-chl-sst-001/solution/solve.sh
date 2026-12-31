#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "matches": {
    "chl_01.png": {
      "parent": "sst_04.png",
      "center_x": 117.02,
      "center_y": 100.81,
      "rotation_deg": 118.92
    },
    "chl_02.png": {
      "parent": "sst_01.png",
      "center_x": 144.49,
      "center_y": 127.43,
      "rotation_deg": 296.57
    },
    "chl_03.png": {
      "parent": "sst_05.png",
      "center_x": 101.28,
      "center_y": 160.98,
      "rotation_deg": 106.63
    },
    "chl_04.png": {
      "parent": "sst_13.png",
      "center_x": 142.93,
      "center_y": 106.32,
      "rotation_deg": 237.23
    },
    "chl_05.png": {
      "parent": "sst_12.png",
      "center_x": 122.07,
      "center_y": 105.95,
      "rotation_deg": 236.43
    },
    "chl_06.png": {
      "parent": "sst_09.png",
      "center_x": 135.48,
      "center_y": 147.5,
      "rotation_deg": 48.7
    },
    "chl_07.png": {
      "parent": "sst_03.png",
      "center_x": 100.28,
      "center_y": 119.72,
      "rotation_deg": 352.74
    },
    "chl_08.png": {
      "parent": "sst_10.png",
      "center_x": 102.53,
      "center_y": 91.68,
      "rotation_deg": 139.32
    },
    "chl_09.png": {
      "parent": "sst_11.png",
      "center_x": 110.54,
      "center_y": 119.17,
      "rotation_deg": 92.09
    },
    "chl_10.png": {
      "parent": "sst_06.png",
      "center_x": 140.3,
      "center_y": 90.24,
      "rotation_deg": 68.73
    },
    "chl_11.png": {
      "parent": "sst_08.png",
      "center_x": 114.76,
      "center_y": 117.71,
      "rotation_deg": 187.14
    },
    "chl_12.png": {
      "parent": "sst_02.png",
      "center_x": 80.31,
      "center_y": 126.06,
      "rotation_deg": 62.44
    },
    "chl_13.png": {
      "parent": "sst_07.png",
      "center_x": 111.63,
      "center_y": 124.45,
      "rotation_deg": 258.01
    }
  }
}
EOF
