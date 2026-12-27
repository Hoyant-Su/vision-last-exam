You are performing blind fine-grained clinical staging and differential diagnosis of **16 anonymized macular Optical Coherence Tomography (OCT) cross-sectional B-scans** in `/workspace/scans/`:
- `/workspace/scans/scan_01.png` through `/workspace/scans/scan_16.png` (all standardized to `768x320` grayscale-RGB PNGs via aspect-ratio-preserving scaling with uniform black top/bottom padding; no calibrated pixel-to-micron scale bar is provided, so staging relies on scale-invariant retinal layer morphology and relative proportions).

Each scan comes from a distinct patient and belongs to exactly one of the following **11 ophthalmologist-verified OCTDL clinical diagnostic categories** (class frequencies are unequal and not disclosed; evaluate each scan independently):
- `"AMD_early"` — Early Age-Related Macular Degeneration (discrete sub-RPE drusen deposits beneath a continuous RPE layer without pigment epithelial detachment, double-layer neovascular elevation, geographic atrophy, or exudative fluid)
- `"AMD_intermediate"` — Intermediate Age-Related Macular Degeneration (focal RPE elevation, drusenoid/non-exudative pigment epithelial detachment, or double-layer RPE-Bruch's separation with suspected non-exudative macular neovascularization, without overt intraretinal cystoid fluid, subretinal fluid, or geographic atrophy)
- `"AMD_late"` — Late Age-Related Macular Degeneration (overt exudative macular neovascularization with active subretinal fluid, intraretinal cystoid fluid, or hyperreflective fibrovascular CNV complex, or geographic atrophy)
- `"DME"` — Diabetic Macular Edema (diffuse intraretinal thickening, diabetic cystoid spaces, and hyperreflective hard exudates)
- `"ERM"` — Epiretinal Membrane (hyperreflective pre-retinal membrane along the inner limiting membrane with inner-retinal surface wrinkling)
- `"NO"` — Normal Retina (intact foveal contour and preserved retinal lamination without macular pathology)
- `"RAO"` — Retinal Artery Occlusion (inner-retinal hyperreflectivity and edema with loss of inner-layer contrast and posterior shadowing)
- `"RVO"` — Retinal Vein Occlusion (marked cystoid macular edema, subretinal fluid, or inner-retinal disorganization secondary to venous occlusion)
- `"VID_MH"` — Vitreomacular Interface Disease: Full-Thickness Macular Hole (complete full-thickness foveal neurosensory defect down to the RPE)
- `"VID_LH"` — Vitreomacular Interface Disease: Lamellar Macular Hole (partial-thickness irregular foveal defect with intact outer photoreceptor/RPE base)
- `"VID_VMT"` — Vitreomacular Interface Disease: Vitreomacular Traction (anomalous posterior hyaloid adhesion exerting tractional foveal distortion without full-thickness hole)

Write your predictions as a UTF-8 JSON object to `/workspace/answer.json` with this exact schema (placeholder values shown):

```json
{
  "diagnoses": {
    "scan_01": "<AMD_early|AMD_intermediate|AMD_late|DME|ERM|NO|RAO|RVO|VID_MH|VID_LH|VID_VMT>",
    "scan_02": "<AMD_early|AMD_intermediate|AMD_late|DME|ERM|NO|RAO|RVO|VID_MH|VID_LH|VID_VMT>",
    "...": "...",
    "scan_16": "<AMD_early|AMD_intermediate|AMD_late|DME|ERM|NO|RAO|RVO|VID_MH|VID_LH|VID_VMT>"
  }
}
```

Grading rules:
- Exact binary scoring (`reward = 1` if and only if all 16 scan IDs `scan_01` through `scan_16` match their ground-truth diagnostic label verbatim; otherwise `reward = 0`).
- No missing, duplicate, whitespace-colliding, or extra keys are permitted at any JSON level.
- Every label must be one of the 11 exact strings listed above.
