You are performing quantitative ophthalmic microvascular morphometry across **10 clinical color retinal fundus photographs (`/workspace/fundus/fundus_01.png` through `fundus_10.png`)** from the DRIVE benchmark.

For each retinal fundus image, segment the visible retinal blood vessel tree (arterioles and venules down to fine capillaries, excluding the black circular field-of-view border) and compute two objective pixel-derived vascular quantities:
1. `vessel_area_fraction` (float in `[0, 1]`): fraction of total image pixels (`height * width`) belonging to the retinal blood vessel tree.
2. `superior_inferior_ratio` (float `> 0`): ratio of vessel pixel count in the upper half of the image (`rows 0 .. height//2 - 1`) divided by vessel pixel count in the lower half (`rows height//2 .. height - 1`).

Write your measurements as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "fundus": {
    "fundus_01": {"vessel_area_fraction": 0.085, "superior_inferior_ratio": 1.04},
    "fundus_02": {"vessel_area_fraction": 0.092, "superior_inferior_ratio": 0.96},
    "...": "...",
    "fundus_10": {"vessel_area_fraction": 0.078, "superior_inferior_ratio": 1.12}
  }
}
```

Grading rules:
- Strict binary scoring (`reward = 1` iff ALL 10 retinal images `fundus_01` through `fundus_10` simultaneously satisfy BOTH tolerances; otherwise `reward = 0`):
  - `|pred_vessel_area_fraction - gt_vessel_area_fraction| <= 0.012`
  - `|pred_superior_inferior_ratio - gt_superior_inferior_ratio| <= 0.15`
- No missing, duplicate, NaN/Inf, or extra keys are permitted.
