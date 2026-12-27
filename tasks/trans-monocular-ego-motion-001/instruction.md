You are given a silent calibrated monocular video at `/workspace/input.mp4` (`640x480`, `15 fps`, `30.0 s`, `450` frames, `0` audio streams) together with camera intrinsics and clip frame boundaries in `/workspace/calibration.json`.

The video contains 10 consecutive, non-overlapping `3.0 s` camera motion clips (`CLIP_01` through `CLIP_10`, `45` frames each) recorded with a pre-undistorted pinhole camera with zero lens distortion:

- `fx = 535.4`, `fy = 539.2`, `cx = 320.1`, `cy = 247.6`
- Camera optical coordinate frame: `+X` right, `+Y` down, `+Z` forward along the optical axis.
- No depth images, IMU telemetry, stereo baseline, or metric scene scale are provided.

### Clip Windows in `/workspace/input.mp4`

| Clip | Time Window s | Frame Range inclusive |
| :---: | :---: | :---: |
| `CLIP_01` | `0.0 - 3.0` | `0 - 44` |
| `CLIP_02` | `3.0 - 6.0` | `45 - 89` |
| `CLIP_03` | `6.0 - 9.0` | `90 - 134` |
| `CLIP_04` | `9.0 - 12.0` | `135 - 179` |
| `CLIP_05` | `12.0 - 15.0` | `180 - 224` |
| `CLIP_06` | `15.0 - 18.0` | `225 - 269` |
| `CLIP_07` | `18.0 - 21.0` | `270 - 314` |
| `CLIP_08` | `21.0 - 24.0` | `315 - 359` |
| `CLIP_09` | `24.0 - 27.0` | `360 - 404` |
| `CLIP_10` | `27.0 - 30.0` | `405 - 449` |

### Task

For each clip `CLIP_01` through `CLIP_10`, recover the 3D relative camera motion from the clip's first frame `start_frame` to its last frame `end_frame`, expressed in the starting camera's optical coordinate frame:

1. `rotvec_deg`: 3-element Rodrigues rotation vector `[rx, ry, rz]` in degrees representing `R_rel = R_start^T @ R_end`, the orientation of the camera at `end_frame` relative to its orientation at `start_frame`.
2. `rotation_angle_deg`: scalar geodesic rotation magnitude `||rotvec_deg||_2` in degrees.
3. `translation_dir`: 3-element unit vector `[ux, uy, uz]` with `||u||_2 = 1` pointing from the camera center at `start_frame` toward the camera center at `end_frame`, expressed in the starting camera's optical coordinate frame: `u = R_start^T @ (p_end - p_start) / ||p_end - p_start||_2`.

Write your final answer to `/workspace/answer.json` using this exact schema:

```json
{
  "clips": {
    "CLIP_01": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_02": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_03": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_04": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_05": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_06": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_07": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_08": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_09": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    },
    "CLIP_10": {
      "rotation_angle_deg": 0.0,
      "rotvec_deg": [0.0, 0.0, 0.0],
      "translation_dir": [0.0, 0.0, 1.0]
    }
  }
}
```
