# Multi-Epoch Dense Star-Field Registration and Stellar Proper-Motion Inversion

You are given 10 deep-sky fields (`field_01` through `field_10`) imaged across two historical astronomical epochs separated by 31 to 47 years. Each field provides two lossless grayscale sky-plate images in `/workspace/sky_plates/` and exact calibration metadata in `/workspace/fields.json`:

- `epoch1_image`: Epoch-1 sky plate oriented strictly **North-up, East-left** (`+x` increases rightward toward celestial West, `+y` increases downward toward celestial South), with exact angular scale `epoch1_scale_arcsec_per_px` (arcseconds per pixel).
- `epoch2_image`: Epoch-2 sky plate imaged `delta_t_years` later with exact angular scale `epoch2_scale_arcsec_per_px`, rotated counter-clockwise by an **unknown** angle `rotation_deg` relative to `epoch1_image` and cropped strictly inside the rotated plate so no corner border artifacts exist.
- `search_shift_range_arcsec`: physical angular displacement window `[25.0, 220.0]` arcseconds for the single high-proper-motion foreground star in each field.

## Objective

For each of the 10 fields (`field_01` through `field_10`), register the dense stationary background star field between Epoch 1 and Epoch 2 to recover the unknown relative plate rotation, then locate the unique foreground star that shifted across the background between Epoch 1 and Epoch 2 and recover its physical proper-motion vector:

1. `rotation_deg`: Counter-clockwise rotation angle in degrees (`[0, 360)`) mapping Epoch-1 image orientation to Epoch-2 image orientation (equivalently, rotating `epoch2_image` clockwise by `rotation_deg` aligns it with North-up, East-left `epoch1_image`).
2. `pm_total_arcsec_yr`: Total angular proper-motion speed $\mu = \sqrt{\mu_{\alpha^*}^2 + \mu_\delta^2}$ in arcseconds per Julian year (`> 0`).
3. `pm_pa_deg`: Celestial proper-motion position angle East of North in degrees (`[0, 360)`), where `0` is due North (`-y` in Epoch 1), `90` is due East (`-x` in Epoch 1), `180` is due South (`+y`), and `270` is due West (`+x`), i.e., $\mathrm{PA} = \mathrm{atan2}(\mu_{\alpha^*}, \mu_\delta) \bmod 360^\circ$.
4. `epoch1_xy`: `[x1, y1]` 0-indexed `(col, row)` pixel coordinates of the moving star in `epoch1_image`.
5. `epoch2_xy`: `[x2, y2]` 0-indexed `(col, row)` pixel coordinates of the moving star in `epoch2_image`.

## Output Schema

Write your answer to `/workspace/answer.json` as a strict JSON object with the exact key `fields` containing all 10 field IDs (`field_01`..`field_10`), no extra keys, no duplicate or whitespace-colliding keys, and finite numeric values:

```json
{
  "fields": {
    "field_01": {
      "rotation_deg": <number>,
      "pm_total_arcsec_yr": <number>,
      "pm_pa_deg": <number>,
      "epoch1_xy": [<number>, <number>],
      "epoch2_xy": [<number>, <number>]
    }
  }
}
```

## Grading Rule

Strict binary `{0, 1}` reward (`1` if and only if every condition holds across all 10 fields without pre-threshold rounding):

- `rotation_deg` circular error `<= 1.0` deg on every field;
- `epoch1_xy` Euclidean error `<= 3.0` px and `epoch2_xy` Euclidean error `<= 4.5` px on every field;
- `pm_total_arcsec_yr` relative error `<= 5.0%` on every field AND mean relative error `<= 3.0%` across all 10 fields (evaluated against independent ESA Gaia DR3 astrometry);
- `pm_pa_deg` circular error `<= 4.0` deg on every field AND mean circular error `<= 2.0` deg across all 10 fields (evaluated against independent ESA Gaia DR3 astrometry);
- Spearman rank correlation `>= 0.95` on `pm_total_arcsec_yr` across the 10 fields.

Missing files, malformed JSON, duplicate or extra keys, wrong types, or `null`/`NaN`/`Inf` values receive `reward = 0`.
