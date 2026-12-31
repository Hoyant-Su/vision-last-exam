You are given 90-degree orthogonal cross-modal 3D clinical torso slices from 15 distinct patients who underwent co-registered whole-body PSMA-PET/CT imaging (strictly cropped to the abdomen and lower thorax, zero head or face anatomy):

- `/workspace/references/ref_01_ct.png`, `ref_01_pet.png`, `ref_02_ct.png`, `ref_02_pet.png`, and `/workspace/references/reference_annotations.json`: two labeled example patients showing a `256 x 256` axial abdominal CT slice (`ct`, soft-tissue window `[-160, 240]` HU, anterior at top, posterior/spine at bottom, patient's right on image left) paired with a `256 x 256` orthogonal coronal PSMA-PET slice (`pet`, log-compressed SUV radiotracer uptake showing intense physiological uptake in liver, spleen, bilateral kidneys, and duodenum/bowel with zero bone or air edges, superior at top, inferior at bottom), sharing the exact same left-right physical horizontal FOV box (`x` coordinate maps 1-to-1 between paired CT and PET images). Each coronal PET slab is asymmetrically cropped along the superior-inferior axis so the axial intersection row `pet_axial_z` is NOT fixed at the vertical image midpoint.
- `/workspace/ct/ct_01.png` .. `ct_13.png` (`256 x 256` grayscale PNG): 13 blind axial abdominal CT slices rendered at uniform physical FOV scale across all patients.
- `/workspace/pet/pet_01.png` .. `pet_13.png` (`256 x 256` grayscale PNG): the 13 corresponding orthogonal coronal PSMA-PET slices, independently shuffled and asymmetrically slab-cropped.

Coordinate convention (demonstrated in `/workspace/references/reference_annotations.json`):
- `ct_coronal_y` is the horizontal row index (`0` at top/anterior to `255` at bottom/posterior) inside the axial CT image where the matched coronal PET plane cuts across the body.
- `pet_axial_z` is the horizontal row index (`0` at top/superior to `255` at bottom/inferior) inside the coronal PET image where the matched axial CT plane cuts across the torso.

For each blind axial CT slice `ct_01.png` through `ct_13.png`, identify its unique matching patient's coronal PSMA-PET slice (`pet_01.png` .. `pet_13.png`, forming a one-to-one 13-to-13 bijection) and localize both orthogonal plane intersection rows `ct_coronal_y` and `pet_axial_z`.

Write your predictions to `/workspace/answer.json` using this exact JSON schema (all 13 keys required, each `pet_XX.png` used exactly once):

```json
{
  "matches": {
    "ct_01.png": {
      "pet": "<pet_filename>",
      "ct_coronal_y": 118.5,
      "pet_axial_z": 146.0
    },
    "ct_02.png": {
      "pet": "<pet_filename>",
      "ct_coronal_y": 142.0,
      "pet_axial_z": 95.5
    }
  }
}
```

Verification rule: strict binary `{0, 1}`. You receive reward `1` if and only if `/workspace/answer.json` is valid strict JSON (no duplicate or whitespace-colliding keys, no non-standard constants), forms a valid 13-to-13 bijection over all `ct_01.png` .. `ct_13.png` and `pet_01.png` .. `pet_13.png`, and every patient matches ground truth with both `|ct_coronal_y - gt| <= 10.0` px and `|pet_axial_z - gt| <= 10.0` px.
