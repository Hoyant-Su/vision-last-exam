#!/usr/bin/env python3
import json
import math
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

TASK_DIR = Path(__file__).resolve().parent.parent
GT_PATH = TASK_DIR / "tests" / "gt.json"
CAL_PATH = TASK_DIR / "environment" / "assets" / "calibration.json"
MP4_PATH = TASK_DIR / "environment" / "assets" / "input.mp4"
EVAL_PY = TASK_DIR / "tests" / "evaluate.py"
SOLVE_SH = TASK_DIR / "solution" / "solve.sh"


def run_eval(pred_obj: dict) -> dict:
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        p_pred, p_rew, p_rep = td_p / "answer.json", td_p / "reward.txt", td_p / "report.json"
        p_pred.write_text(json.dumps(pred_obj), encoding="utf-8")
        subprocess.run(
            [sys.executable, str(EVAL_PY), "--gt", str(GT_PATH), "--pred", str(p_pred), "--reward", str(p_rew), "--report", str(p_rep)],
            check=True,
            capture_output=True,
        )
        return json.loads(p_rep.read_text(encoding="utf-8"))


def main() -> None:
    cfg = json.loads(CAL_PATH.read_text(encoding="utf-8"))
    clips = cfg["clips"]

    # 1. Zero-rotation / constant-direction prior
    zero_pred = {"clips": {c["clip_id"]: {"rotation_angle_deg": 0.0, "rotvec_deg": [0.0, 0.0, 0.0], "translation_dir": [-1.0, 0.0, 0.0]} for c in clips}}
    r_zero = run_eval(zero_pred)

    # 2. Naive 2D optical flow baseline (treats median pixel shift as pure lateral translation with zero rotation)
    cap = cv2.VideoCapture(str(MP4_PATH))
    frames = []
    while True:
        ok, frm = cap.read()
        if not ok:
            break
        frames.append(cv2.cvtColor(frm, cv2.COLOR_BGR2GRAY))
    cap.release()

    flow_pred = {"clips": {}}
    for c in clips:
        sub = frames[c["start_frame"]:c["end_frame"] + 1]
        dx_tot, dy_tot = 0.0, 0.0
        for i in range(0, len(sub) - 1, 2):
            fl = cv2.calcOpticalFlowFarneback(sub[i], sub[i + 1], None, 0.5, 3, 15, 3, 5, 1.2, 0)
            dx_tot += float(np.median(fl[:, :, 0]))
            dy_tot += float(np.median(fl[:, :, 1]))
        v = np.array([-dx_tot, -dy_tot, 1.0], dtype=np.float64)
        v /= np.linalg.norm(v)
        flow_pred["clips"][c["clip_id"]] = {"rotation_angle_deg": 0.0, "rotvec_deg": [0.0, 0.0, 0.0], "translation_dir": v.tolist()}
    r_flow = run_eval(flow_pred)

    # 3. Genuine computational SfM oracle (solution/solve.sh)
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        (td_p / "input.mp4").symlink_to(MP4_PATH)
        (td_p / "calibration.json").symlink_to(CAL_PATH)
        env = dict(os.environ, VLE_WORKSPACE_DIR=str(td_p), VLE_PYTHON=sys.executable)
        subprocess.run(["bash", str(SOLVE_SH)], check=True, env=env)
        oracle_pred = json.loads((td_p / "answer.json").read_text(encoding="utf-8"))
    r_oracle = run_eval(oracle_pred)

    keys = ("reward", "mean_rot_err_deg", "max_rot_err_deg", "mean_dir_err_deg", "max_dir_err_deg", "spearman_rotation_angle")
    print(json.dumps({
        "constant_prior": {k: r_zero[k] for k in keys},
        "naive_2d_optical_flow": {k: r_flow[k] for k in keys},
        "oracle_solve_sh": {k: r_oracle[k] for k in keys},
    }, indent=2))
    assert r_zero["reward"] == 0
    assert r_flow["reward"] == 0
    assert r_oracle["reward"] == 1


if __name__ == "__main__":
    main()
