You are performing blind phytopathology differential diagnosis on **15 solanaceous leaf photographs (`512x512` lossless RGB PNGs)** representing four visually overlapping foliar pathologies (bacterial spot, early blight, late blight, and Septoria leaf spot) anonymized as `lesion_A`, `lesion_B`, `lesion_C`, and `lesion_D`.

**Labeled Reference Leaves (`/workspace/references/`, 3 specimens per pathology):**
- `lesion_A`: `/workspace/references/lesion_A_ref_1.png` through `lesion_A_ref_3.png`
- `lesion_B`: `/workspace/references/lesion_B_ref_1.png` through `lesion_B_ref_3.png`
- `lesion_C`: `/workspace/references/lesion_C_ref_1.png` through `lesion_C_ref_3.png`
- `lesion_D`: `/workspace/references/lesion_D_ref_1.png` through `lesion_D_ref_3.png`

**Blind Query Leaves (`/workspace/queries/`):**
- `/workspace/queries/leaf_01.png` through `/workspace/queries/leaf_15.png` (each strictly disjoint from all references and queries; class frequencies are unequal and not disclosed).

Examine diagnostic foliar micro-lesions—concentric bullseye target rings, dark greasy water-soaked necrotic blotches, angular dark bacterial speckling with yellow halos, and small gray-centered circular Septoria lesions with dark borders—to assign each leaf to its exact pathology code.

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "diagnoses": {
    "leaf_01": "<lesion_A|lesion_B|lesion_C|lesion_D>",
    "leaf_02": "<lesion_A|lesion_B|lesion_C|lesion_D>",
    "...": "...",
    "leaf_15": "<lesion_A|lesion_B|lesion_C|lesion_D>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` iff all 15 leaves `leaf_01` through `leaf_15` match ground truth verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted.
- Every label must be one of `"lesion_A"`, `"lesion_B"`, `"lesion_C"`, or `"lesion_D"`.
