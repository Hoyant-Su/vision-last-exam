You are given 10 rectified stereo image pairs of real indoor and workshop scenes in `/workspace/stereo_pairs/` (`scene_01` through `scene_10`, each with `left` and `right` views) together with exact camera calibration parameters and query surface landmarks in `/workspace/scenes.json`.

Each stereo pair is epipolar-rectified so corresponding scene points lie on the same image row `v`, with horizontal disparity `d = u_left - u_right > 0`. Because the left and right rectified cameras have distinct horizontal principal points `cx0` and `cx1`, their offset `doffs = cx1 - cx0` enters the metric depth equation directly:

```text
Z = fx * baseline_mm / (d + doffs)
X = (u - cx0) * Z / fx
Y = (v - cy0) * Z / fy
```

where `(u, v)` is the pixel coordinate in the left image (`0`-indexed, `u` right, `v` down), `baseline_mm` is the stereo baseline in millimeters, and `P = (X, Y, Z)` is the 3D surface point in the left camera frame in millimeters.

### Scene Summary

Full calibration parameters (`fx`, `fy`, `cx0`, `cy0`, `cx1`, `doffs`, `baseline_mm`, `max_disparity_hint`) and exact pixel coordinates are stored in `/workspace/scenes.json`.

| Scene | Resolution | Baseline mm | `doffs` px | Landmark A `(u, v)` | Landmark B `(u, v)` |
| :---: | :---: | :---: | :---: | :---: | :---: |
| `scene_01` | `986x641` | `236.92` | `25.74` | `(369, 45)` | `(585, 501)` |
| `scene_02` | `988x666` | `193.00` | `41.45` | `(393, 81)` | `(549, 273)` |
| `scene_03` | `785x665` | `379.96` | `169.78` | `(141, 93)` | `(693, 177)` |
| `scene_04` | `996x669` | `177.29` | `58.06` | `(69, 453)` | `(501, 201)` |
| `scene_05` | `877x662` | `380.13` | `269.73` | `(537, 609)` | `(801, 177)` |
| `scene_06` | `924x660` | `144.17` | `41.06` | `(297, 513)` | `(801, 249)` |
| `scene_07` | `980x672` | `174.94` | `114.17` | `(417, 297)` | `(657, 105)` |
| `scene_08` | `960x662` | `176.25` | `69.69` | `(165, 333)` | `(657, 69)` |
| `scene_09` | `932x661` | `171.55` | `159.83` | `(429, 261)` | `(561, 513)` |
| `scene_10` | `940x640` | `178.09` | `41.26` | `(129, 153)` | `(585, 297)` |

### Task

For each scene `scene_01` through `scene_10`, measure from the stereo pair and calibration data:

1. `depth_A_mm`: camera-frame depth `Z` of landmark `A` in millimeters.
2. `depth_B_mm`: camera-frame depth `Z` of landmark `B` in millimeters.
3. `distance_AB_mm`: 3D Euclidean distance `||P_A - P_B||_2` between landmarks `A` and `B` in millimeters.

Write your results to `/workspace/answer.json` using this exact schema:

```json
{
  "scenes": {
    "scene_01": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_02": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_03": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_04": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_05": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_06": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_07": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_08": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_09": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    },
    "scene_10": {
      "depth_A_mm": 0.0,
      "depth_B_mm": 0.0,
      "distance_AB_mm": 0.0
    }
  }
}
```
