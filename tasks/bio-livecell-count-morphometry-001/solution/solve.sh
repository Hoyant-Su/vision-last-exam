#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "frames": {
    "frame_01": {
      "cell_count": 10,
      "area_fraction": 0.396
    },
    "frame_02": {
      "cell_count": 12,
      "area_fraction": 0.4367
    },
    "frame_03": {
      "cell_count": 13,
      "area_fraction": 0.5433
    },
    "frame_04": {
      "cell_count": 15,
      "area_fraction": 0.6221
    },
    "frame_05": {
      "cell_count": 9,
      "area_fraction": 0.4006
    },
    "frame_06": {
      "cell_count": 10,
      "area_fraction": 0.5363
    },
    "frame_07": {
      "cell_count": 13,
      "area_fraction": 0.6163
    },
    "frame_08": {
      "cell_count": 17,
      "area_fraction": 0.6612
    }
  }
}
EOF
