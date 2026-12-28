You are performing quantitative live-cell microscopy morphometry across **8 real fluorescence and phase-contrast microscopy frames (`/workspace/frames/frame_01.png` through `frame_08.png`)**.

For each frame, measure two objective physical quantities corresponding to expert instance-segmented cellular ground truth:
1. `cell_count` (integer): total number of distinct individual cells (including partially visible boundary cells) present in the field of view.
2. `area_fraction` (float in `[0, 1]`): fraction of total image pixels occupied by cellular foreground (total segmented cell area divided by `height * width`).

Write your measurements as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "frames": {
    "frame_01": {"cell_count": 25, "area_fraction": 0.185},
    "frame_02": {"cell_count": 40, "area_fraction": 0.310},
    "...": "...",
    "frame_08": {"cell_count": 18, "area_fraction": 0.142}
  }
}
```

Grading rules:
- Strict binary scoring (`reward = 1` iff EVERY frame `frame_01` through `frame_08` simultaneously satisfies BOTH tolerances; otherwise `reward = 0`):
  - `|pred_count - gt_count| <= max(2, round(0.10 * gt_count))`
  - `|pred_area_fraction - gt_area_fraction| <= 0.03`
- No missing, duplicate, NaN/Inf, or extra keys are permitted.
