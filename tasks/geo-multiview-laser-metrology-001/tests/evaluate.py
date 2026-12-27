#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def _is_pos(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val) and float(val) > 0.0


def _ranks(vals: list[float]) -> list[float]:
    n = len(vals)
    idx = sorted(enumerate(vals), key=lambda x: x[1])
    out = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and idx[j + 1][1] == idx[i][1]:
            j += 1
        avg = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            out[idx[k][0]] = avg
        i = j + 1
    return out


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    if len(xs) != len(ys) or len(xs) < 2:
        return 0.0
    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return num / (dx * dy) if dx > 0.0 and dy > 0.0 else 0.0


def evaluate(gt_data: dict, pred_path: Path) -> tuple[int, dict]:
    gt_sites = gt_data["sites"]
    if not pred_path.is_file():
        return 0, {"passed": False, "error": f"Prediction file not found: {pred_path}"}

    try:
        pred_data = json.loads(pred_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return 0, {"passed": False, "error": f"Invalid JSON in prediction file: {exc}"}

    if not isinstance(pred_data, dict) or not isinstance(pred_data.get("sites"), dict):
        return 0, {"passed": False, "error": "Top-level JSON must be an object with a 'sites' mapping"}

    pred_sites = pred_data["sites"]
    per_site = {}
    rot_errs: list[float] = []
    metric_rel_errs: list[float] = []
    gt_ranges: list[float] = []
    pred_ranges: list[float] = []
    gt_spans: list[float] = []
    pred_spans: list[float] = []
    invalid: list[str] = []

    for sid in sorted(gt_sites):
        g = gt_sites[sid]
        p = pred_sites.get(sid)
        if not isinstance(p, dict):
            invalid.append(sid)
            continue
        fields = ("relative_rotation_deg", "range_P_m", "range_Q_m", "span_PQ_m")
        if not all(_is_pos(p.get(f)) for f in fields):
            invalid.append(sid)
            continue

        r_err = abs(float(p["relative_rotation_deg"]) - float(g["relative_rotation_deg"]))
        rot_errs.append(r_err)

        rep_s = {"rot_err_deg": round(r_err, 4)}
        for f in ("range_P_m", "range_Q_m", "span_PQ_m"):
            pv, gv = float(p[f]), float(g[f])
            rel = abs(pv - gv) / gv
            metric_rel_errs.append(rel)
            rep_s[f] = {"gt": gv, "pred": pv, "rel_err": round(rel, 6)}
            if f in ("range_P_m", "range_Q_m"):
                gt_ranges.append(gv)
                pred_ranges.append(pv)
            else:
                gt_spans.append(gv)
                pred_spans.append(pv)
        per_site[sid] = rep_s

    if invalid:
        return 0, {"passed": False, "error": "Missing or invalid site entries", "invalid": invalid, "per_site": per_site}

    mean_rot = sum(rot_errs) / len(rot_errs)
    max_rot = max(rot_errs)
    mre = sum(metric_rel_errs) / len(metric_rel_errs)
    max_rel = max(metric_rel_errs)
    within_5pct = sum(1 for e in metric_rel_errs if e <= 0.05)
    rho_rng = spearman_rho(gt_ranges, pred_ranges)
    rho_span = spearman_rho(gt_spans, pred_spans)

    passed = (
        mean_rot <= 0.5
        and max_rot <= 1.0
        and mre <= 0.025
        and max_rel <= 0.05
        and rho_rng >= 0.95
        and rho_span >= 0.90
    )
    report = {
        "passed": passed,
        "reward": 1 if passed else 0,
        "mean_rot_err_deg": round(mean_rot, 4),
        "max_rot_err_deg": round(max_rot, 4),
        "mre": round(mre, 6),
        "max_rel_err": round(max_rel, 6),
        "within_5pct_count": within_5pct,
        "total_metric_measurements": len(metric_rel_errs),
        "spearman_range": round(rho_rng, 6),
        "spearman_span": round(rho_span, 6),
        "thresholds": {
            "max_mean_rot_err_deg": 0.5,
            "max_single_rot_err_deg": 1.0,
            "max_mre": 0.025,
            "max_single_rel_err": 0.05,
            "min_spearman_range": 0.95,
            "min_spearman_span": 0.90,
        },
        "per_site": per_site,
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
    print(json.dumps({k: v for k, v in report.items() if k != "per_site"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
