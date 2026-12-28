You are performing blind H&E histopathology tissue classification on **15 colorectal biopsy microscopy patches (`512x512` lossless RGB PNGs)** spanning four visually overlapping histological tissue compartments (smooth muscle, normal colon mucosa, cancer-associated stroma, and colorectal adenocarcinoma epithelium) anonymized as `tissue_A`, `tissue_B`, `tissue_C`, and `tissue_D`.

**Labeled Reference Patches (`/workspace/references/`, 3 patches per compartment):**
- `tissue_A`: `/workspace/references/tissue_A_ref_1.png` through `tissue_A_ref_3.png`
- `tissue_B`: `/workspace/references/tissue_B_ref_1.png` through `tissue_B_ref_3.png`
- `tissue_C`: `/workspace/references/tissue_C_ref_1.png` through `tissue_C_ref_3.png`
- `tissue_D`: `/workspace/references/tissue_D_ref_1.png` through `tissue_D_ref_3.png`

**Blind Query Patches (`/workspace/queries/`):**
- `/workspace/queries/patch_01.png` through `/workspace/queries/patch_15.png` (each strictly disjoint from all references and queries; class frequencies are unequal and not disclosed).

Inspect micro-architectural histological hallmarks—elongated eosinophilic fascicles with cigar-shaped nuclei, organized tubular crypts lined by goblet cells, reactive desmoplastic collagen bundles with spindle fibroblasts, and crowded pleomorphic hyperchromatic malignant glands—to assign each patch to its exact tissue code.

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "tissues": {
    "patch_01": "<tissue_A|tissue_B|tissue_C|tissue_D>",
    "patch_02": "<tissue_A|tissue_B|tissue_C|tissue_D>",
    "...": "...",
    "patch_15": "<tissue_A|tissue_B|tissue_C|tissue_D>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` iff all 15 patches `patch_01` through `patch_15` match ground truth verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted.
- Every label must be one of `"tissue_A"`, `"tissue_B"`, `"tissue_C"`, or `"tissue_D"`.
