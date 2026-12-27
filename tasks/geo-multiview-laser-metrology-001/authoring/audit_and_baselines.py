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
SITES_PATH = TASK_DIR / "environment" / "assets" / "sites.json"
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
    sites = json.loads(SITES_PATH.read_text(encoding="utf-8"))["sites"]

    # 1. Constant prior baseline
    const_pred = {"sites": {sid: {"relative_rotation_deg": 15.0, "range_P_m": 8.0, "range_Q_m": 8.0, "span_PQ_m": 4.0} for sid in sites}}
    r_const = run_eval(const_pred)

    # 2. Baseline-proportional no-vision heuristic (scales fixed depth multiplier by baseline_m)
    scale_pred = {"sites": {}}
    for sid, s in sites.items():
        b = s["baseline_m"]
        z = 8.0 * b
        p_p = np.array([(s["landmark_P_view0"]["u"] - s["cx"]) * z / s["fx"], (s["landmark_P_view0"]["v"] - s["cy"]) * z / s["fy"], z])
        p_q = np.array([(s["landmark_Q_view0"]["u"] - s["cx"]) * z / s["fx"], (s["landmark_Q_view0"]["v"] - s["cy"]) * z / s["fy"], z])
        scale_pred["sites"][sid] = {
            "relative_rotation_deg": 15.0,
            "range_P_m": float(np.linalg.norm(p_p)),
            "range_Q_m": float(np.linalg.norm(p_q)),
            "span_PQ_m": float(np.linalg.norm(p_p - p_q)),
        }
    r_scale = run_eval(scale_pred)

    # 3. Genuine computational unposed photogrammetry oracle (solution/solve.sh)
    with tempfile.TemporaryDirectory() as td:
        td_p = Path(td)
        (td_p / "views").symlink_to(TASK_DIR / "environment" / "assets" / "views")
        (td_p / "sites.json").symlink_to(SITES_PATH)
        env = dict(os.environ, VLE_WORKSPACE_DIR=str(td_p), VLE_PYTHON=sys.executable)
        subprocess.run(["bash", str(SOLVE_SH)], check=True, env=env)
        oracle_pred = json.loads((td_p / "answer.json").read_text(encoding="utf-8"))
    r_oracle = run_eval(oracle_pred)

    keys = ("reward", "mean_rot_err_deg", "max_rot_err_deg", "mre", "max_rel_err", "within_5pct_count", "spearman_range", "spearman_span")
    print(json.dumps({
        "constant_prior": {k: r_const[k] for k in keys},
        "baseline_proportional_no_vision": {k: r_scale[k] for k in keys},
        "oracle_solve_sh": {k: r_oracle[k] for k in keys},
    }, indent=2))
    assert r_const["reward"] == 0
    assert r_scale["reward"] == 0
    assert r_oracle["reward"] == 1


if __name__ == "__main__":
    main()
