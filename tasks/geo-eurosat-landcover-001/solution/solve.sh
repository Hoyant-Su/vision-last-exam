#!/usr/bin/env bash
set -euo pipefail
workspace="${VLE_WORKSPACE_DIR:-/workspace}"
mkdir -p "$workspace"
cat <<'EOF' > "$workspace/answer.json"
{
  "landcover": {
    "tile_01": "biome_C",
    "tile_02": "biome_D",
    "tile_03": "biome_B",
    "tile_04": "biome_B",
    "tile_05": "biome_B",
    "tile_06": "biome_D",
    "tile_07": "biome_C",
    "tile_08": "biome_B",
    "tile_09": "biome_B",
    "tile_10": "biome_A",
    "tile_11": "biome_D",
    "tile_12": "biome_D",
    "tile_13": "biome_A",
    "tile_14": "biome_C",
    "tile_15": "biome_A"
  }
}
EOF
