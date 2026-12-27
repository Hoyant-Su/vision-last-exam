#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "attributions": {
    "plate_01": "authentic",
    "plate_02": "authentic",
    "plate_03": "forgery",
    "plate_04": "forgery",
    "plate_05": "authentic",
    "plate_06": "forgery",
    "plate_07": "forgery",
    "plate_08": "authentic",
    "plate_09": "authentic",
    "plate_10": "authentic",
    "plate_11": "forgery",
    "plate_12": "forgery",
    "plate_13": "forgery",
    "plate_14": "authentic",
    "plate_15": "authentic",
    "plate_16": "authentic"
  }
}
EOF
