#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "phases": {
    "sample_01": "bainite",
    "sample_02": "bainite",
    "sample_03": "bainite",
    "sample_04": "martensite",
    "sample_05": "martensite",
    "sample_06": "martensite",
    "sample_07": "martensite",
    "sample_08": "bainite",
    "sample_09": "martensite",
    "sample_10": "bainite",
    "sample_11": "bainite",
    "sample_12": "martensite",
    "sample_13": "bainite",
    "sample_14": "bainite"
  }
}
EOF
