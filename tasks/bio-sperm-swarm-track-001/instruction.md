You are given a silent live-cell optical microscopy video `/workspace/input.mp4` (`1320×1080`, `59.94 fps`, `481` contiguous frames indexed `0` through `480`, duration `8.02 s`, `0` audio streams) recorded at `200×` magnification, capturing a dense swarm of over 150 rapidly swimming human sperm cells crossing and colliding across the field of view.

In the initial frame (`frame 0`), **8 target sperm heads** (`S01` through `S08`) are marked with yellow circles in `/workspace/frame_000_labeled.png` at the following initial pixel centroids (`x` rightward in `[0, 1320]`, `y` downward in `[0, 1080]`):

| Target | Initial `x` (`frame 0`) | Initial `y` (`frame 0`) |
| :---: | :---: | :---: |
| `S01` | `667.5` | `294.5` |
| `S02` | `1156.9` | `549.5` |
| `S03` | `1161.9` | `178.0` |
| `S04` | `507.4` | `380.0` |
| `S05` | `750.1` | `97.5` |
| `S06` | `442.8` | `596.0` |
| `S07` | `388.8` | `484.5` |
| `S08` | `859.2` | `558.5` |

### Task

Track each of the 8 target sperm heads (`S01` through `S08`) continuously through the dense swimming swarm and report its final head-centroid pixel coordinates `(x, y)` in the **last frame (`frame 480`)**.

Write your final answer to `/workspace/answer.json` in the exact JSON structure below:

```json
{
  "final_positions": {
    "S01": {"x": 660.0, "y": 540.0},
    "S02": {"x": 660.0, "y": 540.0},
    "S03": {"x": 660.0, "y": 540.0},
    "S04": {"x": 660.0, "y": 540.0},
    "S05": {"x": 660.0, "y": 540.0},
    "S06": {"x": 660.0, "y": 540.0},
    "S07": {"x": 660.0, "y": 540.0},
    "S08": {"x": 660.0, "y": 540.0}
  }
}
```

*(The center-of-frame coordinates above are formatting placeholders only.)*

### Verification Requirements

- `final_positions` must contain exact keys `"S01"` through `"S08"` (no missing, extra, duplicate, or whitespace-padded keys), each mapping to `{"x": <number>, "y": <number>}` with finite coordinates in `x ∈ [0, 1320]` and `y ∈ [0, 1080]`.
- Binary pass/fail (`1` or `0`): reward is `1` if and only if **all 8 out of 8** target centroids in `frame 480` fall within **`<= 20.0` pixels** Euclidean distance (inclusive) of the manual ground-truth head centroids.
- Per-target error diagnostics (`err_px`, `mean_err_px`, `max_err_px`) are written to `/logs/verifier/report.json`.
- Missing files, malformed JSON, out-of-range coordinates, or non-finite numbers exit `0` with `reward = 0`.
