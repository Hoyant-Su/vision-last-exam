#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "final_positions": {
    "S01": {
      "x": 628.5,
      "y": 416.0
    },
    "S02": {
      "x": 1277.5,
      "y": 372.5
    },
    "S03": {
      "x": 1065.8,
      "y": 225.0
    },
    "S04": {
      "x": 865.7,
      "y": 173.0
    },
    "S05": {
      "x": 537.4,
      "y": 524.5
    },
    "S06": {
      "x": 806.1,
      "y": 908.5
    },
    "S07": {
      "x": 728.1,
      "y": 390.5
    },
    "S08": {
      "x": 895.2,
      "y": 237.0
    }
  }
}
EOF
