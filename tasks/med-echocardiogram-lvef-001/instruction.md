You are given 10 silent clinical 2D transthoracic echocardiogram cine videos (`/workspace/cases/case_01.mp4` through `/workspace/cases/case_10.mp4`, each `640×320`, `15 fps`, `76` frames = `5.07 s`, `0` audio streams) from 10 distinct adult patients spanning reduced to normal systolic function.

Each video displays two synchronized standard apical ultrasound views of the same patient's heart side by side over two smooth cardiac cycles (starting at end-diastole `ED`, contracting to end-systole `ES` at frame `19`, and returning to `ED`):
- **Left panel (`x ∈ [0, 319]`):** Apical 4-chamber (`A4C`) view
- **Right panel (`x ∈ [320, 639]`):** Apical 2-chamber (`A2C`) view

All 10 acquisitions have verified good acoustic window quality with visible left ventricular endocardial borders in both views, and each panel preserves exact isotropic physical aspect ratio via black letterboxing. Ejection fraction is the dimensionless volume ratio `LVEF = 100 × (EDV − ESV) / EDV`, evaluated against the modified biplane Simpson's 20-disk rule (`V = (π/4) · (L/20) · Σ_{i=1}^{20} d_{4CH,i} · d_{2CH,i}`, with `L = max(L_4CH, L_2CH)`) applied to expert cardiologist end-diastolic and end-systolic left ventricular endocardial tracings.

### Task

For each patient (`case_01` through `case_10`), estimate the **Left Ventricular Ejection Fraction (`LVEF`) in percent (`%`)** (a number in `[0, 100]`).

Write your final answer to `/workspace/answer.json` with this exact JSON schema (illustrative placeholder values only):

```json
{
  "lvef_pct": {
    "case_01": 50.0,
    "case_02": 50.0,
    "case_03": 50.0,
    "case_04": 50.0,
    "case_05": 50.0,
    "case_06": 50.0,
    "case_07": 50.0,
    "case_08": 50.0,
    "case_09": 50.0,
    "case_10": 50.0
  }
}
```

### Verification Requirements

- Binary pass/fail (`reward = 1` or `0`): reward is `1` if and only if ALL three conditions hold (inclusive boundaries, compared against cardiologist biplane ground truth):
  1. Mean Absolute Error (`MAE`) across all 10 cases `<= 6.0` percentage points, AND
  2. Every individual case (`10 / 10`) satisfies `|pred_lvef - gt_lvef| <= 12.0` percentage points, AND
  3. Spearman rank correlation `rho >= 0.85` across the 10 cases.
- Continuous diagnostics (`mae_pp`, `max_abs_err_pp`, `spearman_rho`, `cases_within_tol`, `per_case`) are written to `/logs/verifier/report.json`.
- Any missing/extra/duplicate key, out-of-range value (`< 0` or `> 100`), non-finite number, or malformed JSON exits `0` with `reward = 0`.
