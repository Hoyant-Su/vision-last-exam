You are performing blind micropaleontological taxonomic classification of **18 calcareous planktonic foraminifera microfossils** belonging to six morphologically cryptic globigeriniform paleoceanographic species anonymized as `species_A` through `species_F`. All micrographs are standardized to `320x320` RGB PNGs imaged on darkfield microscope backgrounds across arbitrary 3D specimen orientations (umbilical, spiral, and edge views).

**Labeled Reference Specimens (`/workspace/references/`, 3 specimens per species):**
- `species_A`: `/workspace/references/species_A_ref_1.png` through `species_A_ref_3.png`
- `species_B`: `/workspace/references/species_B_ref_1.png` through `species_B_ref_3.png`
- `species_C`: `/workspace/references/species_C_ref_1.png` through `species_C_ref_3.png`
- `species_D`: `/workspace/references/species_D_ref_1.png` through `species_D_ref_3.png`
- `species_E`: `/workspace/references/species_E_ref_1.png` through `species_E_ref_3.png`
- `species_F`: `/workspace/references/species_F_ref_1.png` through `species_F_ref_3.png`

**Blind Query Specimens (`/workspace/queries/`):**
- `/workspace/queries/specimen_01.png` through `/workspace/queries/specimen_18.png` (class frequencies across the six species are unequal and not disclosed—evaluate each specimen independently).

Examine diagnostic 3D micro-morphological traits—chiral trochospiral coiling direction (sinistral vs. dextral), final-whorl chamber count and inflation, primary umbilical/extraumbilical aperture arch and lip/tooth/bulla morphology, supplementary spiral apertures, suture depression, and calcareous wall micro-perforation/cancellate pore texture—across arbitrary 3D orientations to assign each query specimen to its exact species code.

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "classifications": {
    "specimen_01": "<species_A|species_B|species_C|species_D|species_E|species_F>",
    "specimen_02": "<species_A|species_B|species_C|species_D|species_E|species_F>",
    "...": "...",
    "specimen_18": "<species_A|species_B|species_C|species_D|species_E|species_F>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` if and only if all 18 specimens `specimen_01` through `specimen_18` match their ground-truth species code verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted at any JSON level.
- Every label must be one of `"species_A"`, `"species_B"`, `"species_C"`, `"species_D"`, `"species_E"`, or `"species_F"`.
