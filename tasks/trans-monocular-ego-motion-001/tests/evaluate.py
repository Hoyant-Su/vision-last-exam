#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path


def _is_num(val: object) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _rodrigues(rv_deg: list[float]) -> list[list[float]]:
    rx, ry, rz = [math.radians(v) for v in rv_deg]
    theta = math.sqrt(rx * rx + ry * ry + rz * rz)
    if theta < 1e-12:
        return [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    kx, ky, kz = rx / theta, ry / theta, rz / theta
    c, s = math.cos(theta), math.sin(theta)
    v = 1.0 - c
    return [
        [c + kx * kx * v,      kx * ky * v - kz * s, kx * kz * v + ky * s],
        [ky * kx * v + kz * s, c + ky * ky * v,      ky * kz * v - kx * s],
        [kz * kx * v - ky * s, kz * ky * v + kx * s, c + kz * kz * v],
    ]


def _geodesic_deg(r1: list[list[float]], r2: list[list[float]]) -> float:
    # trace(r1^T r2) = sum_ij r1[i][j] * r2[i][j]
    tr = sum(r1[i][j] * r2[i][j] for i in range(3) for j in range(3))
    cos_t = max(-1.0, min(1.0, 0.5 * (tr - 1.0)))
    return math.degrees(math.acos(cos_t))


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
    gt_clips = gt_data["clips"]
    if not pred_path.is_file():
        return 0, {"passed": False, "error": f"Prediction file not found: {pred_path}"}

    try:
        pred_data = json.loads(pred_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return 0, {"passed": False, "error": f"Invalid JSON in prediction file: {exc}"}

    if not isinstance(pred_data, dict) or not isinstance(pred_data.get("clips"), dict):
        return 0, {"passed": False, "error": "Top-level JSON must be an object with a 'clips' mapping"}

    pred_clips = pred_data["clips"]
    per_clip = {}
    rot_errs: list[float] = []
    dir_errs: list[float] = []
    gt_angs: list[float] = []
    pred_angs: list[float] = []
    invalid: list[str] = []

    for cid in sorted(gt_clips):
        g = gt_clips[cid]
        p = pred_clips.get(cid)
        if not isinstance(p, dict):
            invalid.append(cid)
            continue
        ang = p.get("rotation_angle_deg")
        rv = p.get("rotvec_deg")
        ud = p.get("translation_dir")
        if (
            not _is_num(ang)
            or float(ang) < 0.0
            or not isinstance(rv, list)
            or len(rv) != 3
            or not all(_is_num(x) for x in rv)
            or not isinstance(ud, list)
            or len(ud) != 3
            or not all(_is_num(x) for x in ud)
        ):
            invalid.append(cid)
            continue
        u_norm = math.sqrt(sum(float(x) ** 2 for x in ud))
        if not (0.95 <= u_norm <= 1.05):
            invalid.append(f"{cid}.translation_dir_norm={u_norm:.4f}")
            continue
        rv_f = [float(x) for x in rv]
        rv_norm = math.sqrt(sum(x * x for x in rv_f))
        if abs(rv_norm - float(ang)) > 0.5:
            invalid.append(f"{cid}.rotvec_angle_mismatch")
            continue

        r_gt = _rodrigues([float(x) for x in g["rotvec_deg"]])
        r_pr = _rodrigues(rv_f)
        r_err = _geodesic_deg(r_gt, r_pr)

        u_gt = [float(x) for x in g["translation_dir"]]
        u_gn = math.sqrt(sum(x * x for x in u_gt))
        u_gt = [x / u_gn for x in u_gt]
        u_pr = [float(x) / u_norm for x in ud]
        dot = max(-1.0, min(1.0, sum(a * b for a, b in zip(u_gt, u_pr))))
        d_err = math.degrees(math.acos(dot))

        rot_errs.append(r_err)
        dir_errs.append(d_err)
        gt_angs.append(float(g["rotation_angle_deg"]))
        pred_angs.append(float(ang))
        per_clip[cid] = {
            "rot_err_deg": round(r_err, 4),
            "dir_err_deg": round(d_err, 4),
            "gt_angle_deg": float(g["rotation_angle_deg"]),
            "pred_angle_deg": float(ang),
        }

    if invalid:
        return 0, {"passed": False, "error": "Missing or invalid clip entries", "invalid": invalid, "per_clip": per_clip}

    mean_r = sum(rot_errs) / len(rot_errs)
    max_r = max(rot_errs)
    mean_d = sum(dir_errs) / len(dir_errs)
    max_d = max(dir_errs)
    rho = spearman_rho(gt_angs, pred_angs)

    passed = (
        mean_r <= 2.5
        and max_r <= 5.0
        and mean_d <= 5.0
        and max_d <= 10.0
        and rho >= 0.90
    )
    report = {
        "passed": passed,
        "reward": 1 if passed else 0,
        "mean_rot_err_deg": round(mean_r, 4),
        "max_rot_err_deg": round(max_r, 4),
        "mean_dir_err_deg": round(mean_d, 4),
        "max_dir_err_deg": round(max_d, 4),
        "spearman_rotation_angle": round(rho, 6),
        "thresholds": {
            "max_mean_rot_err_deg": 2.5,
            "max_single_rot_err_deg": 5.0,
            "max_mean_dir_err_deg": 5.0,
            "max_single_dir_err_deg": 10.0,
            "min_spearman_rotation_angle": 0.90,
        },
        "per_clip": per_clip,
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
    print(json.dumps({k: v for k, v in report.items() if k != "per_clip"}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
