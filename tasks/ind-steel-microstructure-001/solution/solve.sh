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
    "sample_04": "bainite",
    "sample_05": "martensite",
    "sample_06": "bainite",
    "sample_07": "martensite",
    "sample_08": "bainite",
    "sample_09": "bainite",
    "sample_10": "martensite",
    "sample_11": "martensite",
    "sample_12": "bainite",
    "sample_13": "martensite",
    "sample_14": "martensite",
    "sample_15": "bainite",
    "sample_16": "martensite"
  }
}
EOF
