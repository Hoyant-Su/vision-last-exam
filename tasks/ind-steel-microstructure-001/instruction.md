You are performing blind cross-microscope metallographic phase classification on **16 high-resolution optical micrographs of heat-treated complex steel** captured at `50x` magnification (`256x256` lossless RGB PNGs) across three different optical microscope setups.

**Labeled Reference Micrographs (`/workspace/references/`):**
Six reference micrographs spanning all three microscope configurations (`m1`, `m2`, `m3`) show the two target steel microconstituent phases:
- **Bainite** (`"bainite"`): `/workspace/references/ref_bainite_m1.png`, `/workspace/references/ref_bainite_m2.png`, `/workspace/references/ref_bainite_m3.png`
- **Martensite** (`"martensite"`): `/workspace/references/ref_martensite_m1.png`, `/workspace/references/ref_martensite_m2.png`, `/workspace/references/ref_martensite_m3.png`

**Blind Query Micrographs (`/workspace/queries/`):**
- `/workspace/queries/sample_01.png` through `/workspace/queries/sample_16.png` (`256x256` PNGs drawn from physical steel specimens distinct from the references across all three microscope setups; phase counts are not necessarily equal and are not disclosed—evaluate each sample independently).

Because illumination tint, contrast, and microscope optics vary across instruments, classify each query micrograph strictly by its underlying metallographic phase morphology (`"bainite"` vs. `"martensite"`).

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "phases": {
    "sample_01": "<bainite|martensite>",
    "sample_02": "<bainite|martensite>",
    "...": "...",
    "sample_16": "<bainite|martensite>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` if and only if all 16 query samples `sample_01` through `sample_16` match their ground-truth phase label verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted at any JSON level.
- Every label must be either `"bainite"` or `"martensite"` (lowercase).
