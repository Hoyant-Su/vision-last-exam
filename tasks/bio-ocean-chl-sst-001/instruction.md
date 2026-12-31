You are given cross-modal biological oceanography circular apertures covering 15 distinct open-ocean mesoscale eddy fields across major western and eastern boundary currents (zero land masses or coastlines appear in any field):

- `/workspace/references/ref_01_parent.png`, `ref_01_query.png`, `ref_02_parent.png`, `ref_02_query.png`, and `/workspace/references/reference_annotations.json`: two labeled example pairs showing a `256 x 256` circular North-up locally normalized scalar Sea Surface Temperature field (`parent`, GHRSST MUR 1 km, brighter = warmer water, darker = colder water) paired with a `128 x 128` circular locally normalized marine phytoplankton Chlorophyll-a concentration sub-ROI (`query`, VIIRS and MODIS ocean color, brighter = higher phytoplankton biomass), together with the exact ground-truth `(center_x, center_y, rotation_deg, scale)` convention.
- `/workspace/sst/sst_01.png` .. `sst_13.png` (256 x 256 circular grayscale PNG): 13 blind North-up open-ocean Sea Surface Temperature mesoscale eddy discs.
- `/workspace/chlorophyll/chl_01.png` .. `chl_13.png` (128 x 128 circular grayscale PNG): 13 independently shuffled blind phytoplankton Chlorophyll-a sub-ROIs. Each chlorophyll disc covers an off-center circular interior sub-region of one unique SST eddy field (`48%` to `60%` of the parent diameter, varying independently per eddy field) at an arbitrary azimuth rotation in `[0, 360)` degrees.

Coordinate and rotation convention (demonstrated in `/workspace/references/reference_annotations.json`):
- `center_x` and `center_y` are the pixel coordinates of the chlorophyll disc center inside its matched `256 x 256` SST disc (`x` increases right from 0, `y` increases downward from 0).
- `rotation_deg` is the counter-clockwise rotation angle in `[0, 360)` degrees matching `M = cv2.getRotationMatrix2D((center_x, center_y), rotation_deg, scale)` with translation shifted so `(center_x, center_y)` maps to the `128 x 128` query center `(63.5, 63.5)`.

For each blind chlorophyll disc `chl_01.png` through `chl_13.png`, determine its unique matched `parent` SST eddy field (`sst_01.png` .. `sst_13.png`, forming a one-to-one bijection), `center_x`, `center_y`, and `rotation_deg`.

Write your predictions to `/workspace/answer.json` using this exact JSON schema (all 13 keys required, each `sst_XX.png` used exactly once):

```json
{
  "matches": {
    "chl_01.png": {
      "parent": "<sst_filename>",
      "center_x": 115.0,
      "center_y": 142.0,
      "rotation_deg": 210.0
    },
    "chl_02.png": {
      "parent": "<sst_filename>",
      "center_x": 148.5,
      "center_y": 98.0,
      "rotation_deg": 65.0
    }
  }
}
```

Verification rule: strict binary `{0, 1}`. You receive reward `1` if and only if `/workspace/answer.json` is valid strict JSON (no duplicate or whitespace-colliding keys, no non-standard constants), forms a valid 13-to-13 bijection over all `chl_01.png` .. `chl_13.png` and `sst_01.png` .. `sst_13.png`, and every ocean eddy field matches the exact ground-truth `parent` with Euclidean center error `<= 14.0` px and circular rotation error `<= 12.0` deg.
