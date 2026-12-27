#!/usr/bin/env python3
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

TASK_DIR = Path(__file__).resolve().parent.parent
GT_PATH = TASK_DIR / "tests" / "gt.json"
SCENES_PATH = TASK_DIR / "environment" / "assets" / "scenes.json"
EVAL_PY = TASK_DIR / "tests" / "evaluate.py"
SOLVE_SH = TASK_DIR / "solution" / "solve.sh"


def run_eval(pred_obj: dict) -> dict:
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        p_pred = td_p / "answer.json"
        p_rew = td_p / "reward.txt"
        p_rep = td_p / "report.json"
        p_pred.write_text(json.dumps(pred_obj), encoding="utf-8")
        subprocess.run(
            [sys.executable, str(EVAL_PY), "--gt", str(GT_PATH), "--pred", str(p_pred), "--reward", str(p_rew), "--report", str(p_rep)],
            check=True,
            capture_output=True,
        )
        return json.loads(p_rep.read_text(encoding="utf-8"))


def main() -> None:
    scenes = json.loads(SCENES_PATH.read_text(encoding="utf-8"))["scenes"]

    const_pred = {"scenes": {sid: {"depth_A_mm": 2500.0, "depth_B_mm": 2500.0, "distance_AB_mm": 1200.0} for sid in scenes}}
    r_const = run_eval(const_pred)

    mono_pred = {"scenes": {}}
    for sid, s in scenes.items():
        d_guess = 0.5 * s["max_disparity_hint"]
        z = s["fx"] * s["baseline_mm"] / (d_guess + s["doffs"])
        p_a = np.array([(s["landmark_A"]["u"] - s["cx0"]) * z / s["fx"], (s["landmark_A"]["v"] - s["cy0"]) * z / s["fy"], z])
        p_b = np.array([(s["landmark_B"]["u"] - s["cx0"]) * z / s["fx"], (s["landmark_B"]["v"] - s["cy0"]) * z / s["fy"], z])
        mono_pred["scenes"][sid] = {"depth_A_mm": float(z), "depth_B_mm": float(z), "distance_AB_mm": float(np.linalg.norm(p_a - p_b))}
    r_mono = run_eval(mono_pred)

    prov = json.loads((TASK_DIR / "authoring" / "provenance.json").read_text(encoding="utf-8"))["scenes"]
    nodoffs_pred = {"scenes": {}}
    for item in prov:
        sid = item["scene_id"]
        s = scenes[sid]
        d_a, d_b = item["gt_disparity_A_px"], item["gt_disparity_B_px"]
        z_a = s["fx"] * s["baseline_mm"] / d_a
        z_b = s["fx"] * s["baseline_mm"] / d_b
        p_a = np.array([(s["landmark_A"]["u"] - s["cx0"]) * z_a / s["fx"], (s["landmark_A"]["v"] - s["cy0"]) * z_a / s["fy"], z_a])
        p_b = np.array([(s["landmark_B"]["u"] - s["cx0"]) * z_b / s["fx"], (s["landmark_B"]["v"] - s["cy0"]) * z_b / s["fy"], z_b])
        nodoffs_pred["scenes"][sid] = {"depth_A_mm": float(z_a), "depth_B_mm": float(z_b), "distance_AB_mm": float(np.linalg.norm(p_a - p_b))}
    r_nodoffs = run_eval(nodoffs_pred)

    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        (td_p / "stereo_pairs").symlink_to(TASK_DIR / "environment" / "assets" / "stereo_pairs")
        (td_p / "scenes.json").symlink_to(SCENES_PATH)
        env = dict(os.environ, VLE_WORKSPACE_DIR=str(td_p), VLE_PYTHON=sys.executable)
        subprocess.run(["bash", str(SOLVE_SH)], check=True, env=env)
        oracle_pred = json.loads((td_p / "answer.json").read_text(encoding="utf-8"))
    r_oracle = run_eval(oracle_pred)

    summary = {
        "constant_prior": {k: r_const[k] for k in ("reward", "mre", "max_rel_err", "within_3pct_count")},
        "calibration_only_no_vision": {k: r_mono[k] for k in ("reward", "mre", "max_rel_err", "within_3pct_count")},
        "naive_stereo_ignoring_doffs": {k: r_nodoffs[k] for k in ("reward", "mre", "max_rel_err", "within_3pct_count")},
        "oracle_solve_sh": {k: r_oracle[k] for k in ("reward", "mre", "max_rel_err", "within_3pct_count", "spearman_depth", "spearman_distance")},
    }
    print(json.dumps(summary, indent=2))
    assert r_const["reward"] == 0
    assert r_mono["reward"] == 0
    assert r_nodoffs["reward"] == 0
    assert r_oracle["reward"] == 1


if __name__ == "__main__":
    main()
