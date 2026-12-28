You are performing blind neuroradiology classification on **15 cranial MRI slices (`512x512` lossless RGB PNGs)** spanning four diagnostic categories (three intracranial tumor entities and normal control) anonymized as `finding_A`, `finding_B`, `finding_C`, and `finding_D`.

**Labeled Reference Scans (`/workspace/references/`, 3 scans per category):**
- `finding_A`: `/workspace/references/finding_A_ref_1.png` through `finding_A_ref_3.png`
- `finding_B`: `/workspace/references/finding_B_ref_1.png` through `finding_B_ref_3.png`
- `finding_C`: `/workspace/references/finding_C_ref_1.png` through `finding_C_ref_3.png`
- `finding_D`: `/workspace/references/finding_D_ref_1.png` through `finding_D_ref_3.png`

**Blind Query Scans (`/workspace/queries/`):**
- `/workspace/queries/scan_01.png` through `/workspace/queries/scan_15.png` (each strictly disjoint from all references and queries; class frequencies are unequal and not disclosed).

Inspect anatomical compartment and lesion morphology—intra-axial infiltrative parenchymal mass with surrounding edema, extra-axial dural-based well-circumscribed enhancing mass, sellar/suprasellar mass expanding the pituitary fossa, or symmetric unremarkable intracranial parenchyma—to assign each scan to its exact finding code.

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "findings": {
    "scan_01": "<finding_A|finding_B|finding_C|finding_D>",
    "scan_02": "<finding_A|finding_B|finding_C|finding_D>",
    "...": "...",
    "scan_15": "<finding_A|finding_B|finding_C|finding_D>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` iff all 15 scans `scan_01` through `scan_15` match ground truth verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted.
- Every label must be one of `"finding_A"`, `"finding_B"`, `"finding_C"`, or `"finding_D"`.
