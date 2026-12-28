You are performing blind Sentinel-2 optical remote-sensing classification on **15 satellite imagery tiles (`512x512` lossless RGB PNGs)** spanning four visually overlapping vegetative and agricultural land-cover classes (annual crop, herbaceous vegetation, pasture, and permanent crop) anonymized as `biome_A`, `biome_B`, `biome_C`, and `biome_D`.

**Labeled Reference Tiles (`/workspace/references/`, 3 tiles per class):**
- `biome_A`: `/workspace/references/biome_A_ref_1.png` through `biome_A_ref_3.png`
- `biome_B`: `/workspace/references/biome_B_ref_1.png` through `biome_B_ref_3.png`
- `biome_C`: `/workspace/references/biome_C_ref_1.png` through `biome_C_ref_3.png`
- `biome_D`: `/workspace/references/biome_D_ref_1.png` through `biome_D_ref_3.png`

**Blind Query Tiles (`/workspace/queries/`):**
- `/workspace/queries/tile_01.png` through `/workspace/queries/tile_15.png` (each strictly disjoint from all references and queries; class frequencies are unequal and not disclosed).

Inspect parcel geometry, tillage striping, row-crop orchard/vineyard micro-textures, irregular uncultivated scrub canopies, and uniform grazing meadow boundaries to assign each tile to its exact biome code.

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "landcover": {
    "tile_01": "<biome_A|biome_B|biome_C|biome_D>",
    "tile_02": "<biome_A|biome_B|biome_C|biome_D>",
    "...": "...",
    "tile_15": "<biome_A|biome_B|biome_C|biome_D>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` iff all 15 tiles `tile_01` through `tile_15` match ground truth verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted.
- Every label must be one of `"biome_A"`, `"biome_B"`, `"biome_C"`, or `"biome_D"`.
