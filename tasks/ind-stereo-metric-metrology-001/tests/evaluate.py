#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def _ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    indexed = sorted(enumerate(vals), key=lambda x: x[1])
    out = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[indexed[k][0]] = avg_rank
        i = j + 1
    return out


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    rx = _ranks(xs)
    ry = _ranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def _is_valid_pos_number(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val) and float(val) > 0.0


def evaluate(gt_data: dict, pred_path: Path) -> tuple[int, dict]:
    gt_scenes = gt_data["scenes"]
    if not pred_path.is_file():
        return 0, {"passed": False, "error": f"Prediction file not found: {pred_path}"}

    try:
        pred_data = json.loads(pred_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return 0, {"passed": False, "error": f"Invalid JSON in prediction file: {exc}"}

    if not isinstance(pred_data, dict) or not isinstance(pred_data.get("scenes"), dict):
        return 0, {"passed": False, "error": "Top-level JSON must be an object with a 'scenes' mapping"}

    pred_scenes = pred_data["scenes"]
    per_scene = {}
    all_rel_errs: list[float] = []
    gt_depths: list[float] = []
    pred_depths: list[float] = []
    gt_dists: list[float] = []
    pred_dists: list[float] = []
    missing_or_invalid: list[str] = []

    fields = ("depth_A_mm", "depth_B_mm", "distance_AB_mm")
    for sid in sorted(gt_scenes):
        g = gt_scenes[sid]
        p = pred_scenes.get(sid)
        if not isinstance(p, dict):
            missing_or_invalid.append(sid)
            per_scene[sid] = {"error": "missing scene entry"}
            continue
        sc_rep = {}
        ok_scene = True
        for f in fields:
            val = p.get(f)
            if not _is_valid_pos_number(val):
                missing_or_invalid.append(f"{sid}.{f}")
                ok_scene = False
                continue
            pv = float(val)
            gv = float(g[f])
            rel = abs(pv - gv) / gv
            all_rel_errs.append(rel)
            sc_rep[f] = {"gt": gv, "pred": pv, "rel_err": round(rel, 6)}
            if f in ("depth_A_mm", "depth_B_mm"):
                gt_depths.append(gv)
                pred_depths.append(pv)
            else:
                gt_dists.append(gv)
                pred_dists.append(pv)
        if not ok_scene:
            sc_rep["error"] = "missing or non-positive field(s)"
        per_scene[sid] = sc_rep

    if missing_or_invalid:
        return 0, {
            "passed": False,
            "error": "Missing or invalid fields",
            "missing_or_invalid": missing_or_invalid,
            "per_scene": per_scene,
        }

    mre = sum(all_rel_errs) / len(all_rel_errs)
    max_rel = max(all_rel_errs)
    within_tol = sum(1 for e in all_rel_errs if e <= 0.03)
    rho_depth = spearman_rho(gt_depths, pred_depths)
    rho_dist = spearman_rho(gt_dists, pred_dists)

    passed = (
        mre <= 0.015
        and max_rel <= 0.03
        and rho_depth >= 0.95
        and rho_dist >= 0.95
    )
    report = {
        "passed": passed,
        "reward": 1 if passed else 0,
        "mre": round(mre, 6),
        "max_rel_err": round(max_rel, 6),
        "within_3pct_count": within_tol,
        "total_measurements": len(all_rel_errs),
        "spearman_depth": round(rho_depth, 6),
        "spearman_distance": round(rho_dist, 6),
        "thresholds": {
            "max_mre": 0.015,
            "max_single_rel_err": 0.03,
            "min_spearman_depth": 0.95,
            "min_spearman_distance": 0.95,
        },
        "per_scene": per_scene,
    }
    return (1 if passed else 0), report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gt", required=True)
    parser.add_argument("--pred", required=True)
    parser.add_argument("--reward", required=True)
    parser.add_argument("--report", required=True)
    args = parser.parse_args()

    gt_data = json.loads(Path(args.gt).read_text(encoding="utf-8"))
    reward, report = evaluate(gt_data, Path(args.pred))

    Path(args.reward).write_text(f"{reward}\n", encoding="utf-8")
    Path(args.report).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "per_scene"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
