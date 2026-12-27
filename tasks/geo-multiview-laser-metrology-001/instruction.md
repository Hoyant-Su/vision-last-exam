You are given 8 wide-baseline, unposed pairs of undistorted DSLR photographs (`view0` and `view1`) from real outdoor and architectural sites in `/workspace/views/` (`site_01` through `site_08`), together with calibrated pinhole intrinsics, surveyed camera-station baselines, and query architectural landmarks in `/workspace/sites.json`.

For each site:
- Both views are undistorted pinhole photographs sharing known intrinsics `fx`, `fy`, `cx`, `cy` in `/workspace/sites.json`.
- Camera extrinsics (relative 3D rotation `R` and translation direction `t`) are NOT provided.
- Only the scalar metric 3D distance `baseline_m` in meters between the two camera optical centers `C0` and `C1` is provided to fix global metric scale.
- Two structural landmarks `P` and `Q` are specified ONLY by their 0-indexed pixel coordinates `(u, v)` in `view0`.

### Site Summary

| Site | Resolution | Baseline m | Landmark P in `view0` | Landmark Q in `view0` |
| :---: | :---: | :---: | :---: | :---: |
| `site_01` | `1240x826` | `0.8839` | `(571, 283)` | `(787, 667)` |
| `site_02` | `1241x827` | `0.5405` | `(909, 362)` | `(983, 525)` |
| `site_03` | `1240x826` | `1.1364` | `(809, 276)` | `(1185, 211)` |
| `site_04` | `1241x826` | `0.7795` | `(295, 492)` | `(585, 477)` |
| `site_05` | `1244x828` | `0.5762` | `(639, 457)` | `(1013, 68)` |
| `site_06` | `1241x827` | `0.8832` | `(1139, 517)` | `(1149, 286)` |
| `site_07` | `1240x827` | `2.3733` | `(356, 466)` | `(424, 579)` |
| `site_08` | `1242x827` | `0.7095` | `(418, 276)` | `(950, 164)` |

### Task

For each site `site_01` through `site_08`, recover from the two unposed views, pinhole intrinsics, and camera-station baseline:

1. `relative_rotation_deg`: 3D geodesic rotation angle in degrees between the camera orientations of `view0` and `view1`.
2. `range_P_m`: metric 3D Euclidean distance `||X_P - C0||_2` in meters from the `view0` camera center to landmark `P`.
3. `range_Q_m`: metric 3D Euclidean distance `||X_Q - C0||_2` in meters from the `view0` camera center to landmark `Q`.
4. `span_PQ_m`: metric 3D Euclidean architectural span `||X_P - X_Q||_2` in meters between landmarks `P` and `Q`.

Write your final answer to `/workspace/answer.json` using this exact schema:

```json
{
  "sites": {
    "site_01": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    },
    "site_02": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    },
    "site_03": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    },
    "site_04": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    },
    "site_05": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    },
    "site_06": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    },
    "site_07": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    },
    "site_08": {
      "relative_rotation_deg": 0.0,
      "range_P_m": 0.0,
      "range_Q_m": 0.0,
      "span_PQ_m": 0.0
    }
  }
}
```
