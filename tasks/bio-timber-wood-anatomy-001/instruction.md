You are performing blind forensic wood-anatomy identification on **15 transverse semi-thin histological micrographs (`2.5x`, `512x512` lossless RGB PNGs)** belonging to four closely related congeneric African mahogany timber species (*Entandrophragma* spp.) anonymized as `timber_A`, `timber_B`, `timber_C`, and `timber_D`.

**Labeled Reference Sections (`/workspace/references/`, 3 distinct tree vouchers per species):**
- `timber_A`: `/workspace/references/timber_A_ref_1.png` through `timber_A_ref_3.png`
- `timber_B`: `/workspace/references/timber_B_ref_1.png` through `timber_B_ref_3.png`
- `timber_C`: `/workspace/references/timber_C_ref_1.png` through `timber_C_ref_3.png`
- `timber_D`: `/workspace/references/timber_D_ref_1.png` through `timber_D_ref_3.png`

**Blind Query Sections (`/workspace/queries/`):**
- `/workspace/queries/section_01.png` through `/workspace/queries/section_15.png` (each cut from a unique, unambiguous physical xylarium tree voucher strictly disjoint from all references and from all other queries; class frequencies across the four species are unequal and not disclosed—evaluate each section independently).

Examine diagnostic transverse wood-anatomical micro-features—axial parenchyma distribution (banded, confluent, aliform, marginal, or vasicentric), vessel pore diameter and radial-multiple grouping, ray width and spacing, and growth-ring boundary structure—to assign each query section to its exact species code.

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "species": {
    "section_01": "<timber_A|timber_B|timber_C|timber_D>",
    "section_02": "<timber_A|timber_B|timber_C|timber_D>",
    "...": "...",
    "section_15": "<timber_A|timber_B|timber_C|timber_D>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` if and only if all 15 sections `section_01` through `section_15` match their ground-truth species code verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted at any JSON level.
- Every label must be one of `"timber_A"`, `"timber_B"`, `"timber_C"`, or `"timber_D"`.
