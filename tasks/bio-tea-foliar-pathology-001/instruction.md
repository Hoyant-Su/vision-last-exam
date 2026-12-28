You are performing blind plant-pathology differential diagnosis on **15 field photographs of diseased tea leaves (`512x512` lossless RGB PNGs)** affected by four closely related fungal foliar blight diseases anonymized as `blight_A`, `blight_B`, `blight_C`, and `blight_D`.

**Labeled Reference Leaves (`/workspace/references/`, 3 specimens per blight class):**
- `blight_A`: `/workspace/references/blight_A_ref_1.png` through `blight_A_ref_3.png`
- `blight_B`: `/workspace/references/blight_B_ref_1.png` through `blight_B_ref_3.png`
- `blight_C`: `/workspace/references/blight_C_ref_1.png` through `blight_C_ref_3.png`
- `blight_D`: `/workspace/references/blight_D_ref_1.png` through `blight_D_ref_3.png`

**Blind Query Leaves (`/workspace/queries/`):**
- `/workspace/queries/leaf_01.png` through `/workspace/queries/leaf_15.png` (each strictly disjoint from all references and queries; class frequencies are unequal and not disclosed).

Examine diagnostic lesion micro-morphology—concentric necrotic zonation, pale gray vs. reddish-brown lesion center, translucent blister depression/convexity, margin halo coloration, and acervuli/fruiting-body speckling—to assign each query leaf to its exact blight code.

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "diagnoses": {
    "leaf_01": "<blight_A|blight_B|blight_C|blight_D>",
    "leaf_02": "<blight_A|blight_B|blight_C|blight_D>",
    "...": "...",
    "leaf_15": "<blight_A|blight_B|blight_C|blight_D>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` iff all 15 leaves `leaf_01` through `leaf_15` match ground truth verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted.
- Every label must be one of `"blight_A"`, `"blight_B"`, `"blight_C"`, or `"blight_D"`.
