#!/usr/bin/env bash
set -euo pipefail

workspace="${VLE_WORKSPACE_DIR:-/workspace}"
py_bin="${VLE_PYTHON:-python3}"

"$py_bin" - "$workspace" <<'INNER_PY'
import json
import math
import sys
from pathlib import Path

import cv2
import numpy as np

ws = Path(sys.argv[1])
cfg = json.loads((ws / "scenes.json").read_text(encoding="utf-8"))["scenes"]


def backproject(u: float, v: float, d: float, s: dict) -> np.ndarray:
    z = s["fx"] * s["baseline_mm"] / (d + s["doffs"])
    x = (u - s["cx0"]) * z / s["fx"]
    y = (v - s["cy0"]) * z / s["fy"]
    return np.array([x, y, z], dtype=np.float64)


def estimate_disparities(img_l: np.ndarray, img_r: np.ndarray, ndisp_hint: int, pts: list[tuple[int, int]]) -> list[float]:
    h, w = img_l.shape[:2]
    g_l = cv2.cvtColor(img_l, cv2.COLOR_BGR2GRAY).astype(np.float32)
    g_r = cv2.cvtColor(img_r, cv2.COLOR_BGR2GRAY).astype(np.float32)

    num_disp = max(64, int(math.ceil((ndisp_hint * 1.15) / 16.0)) * 16)
    pad_l = cv2.copyMakeBorder(img_l, 0, 0, num_disp, 0, cv2.BORDER_REPLICATE)
    pad_r = cv2.copyMakeBorder(img_r, 0, 0, num_disp, 0, cv2.BORDER_REPLICATE)
    bs = 5
    matcher = cv2.StereoSGBM_create(
        minDisparity=0,
        numDisparities=num_disp,
        blockSize=bs,
        P1=8 * 3 * bs * bs,
        P2=32 * 3 * bs * bs,
        disp12MaxDiff=2,
        uniquenessRatio=8,
        speckleWindowSize=100,
        speckleRange=2,
        mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY,
    )
    disp_full = matcher.compute(pad_l, pad_r).astype(np.float32)[:, num_disp:] / 16.0

    gx_l = cv2.Sobel(g_l, cv2.CV_32F, 1, 0, ksize=3)
    gx_r = cv2.Sobel(g_r, cv2.CV_32F, 1, 0, ksize=3)
    f_l = img_l.astype(np.float32)
    f_r = img_r.astype(np.float32)

    results = []
    r = 9
    for u, v in pts:
        win = disp_full[max(0, v - 3):min(h, v + 4), max(0, u - 3):min(w, u + 4)]
        valid = win[win > 1.0]
        d_sgbm = float(np.median(valid)) if len(valid) >= 5 else -1.0

        max_d = min(int(math.ceil(ndisp_hint * 1.1)), u - r - 1)
        strip_rgb = f_r[v - r:v + r + 1, :u + r + 1]
        strip_gx = gx_r[v - r:v + r + 1, :u + r + 1]
        res_rgb = np.mean([
            cv2.matchTemplate(strip_rgb[:, :, c], f_l[v - r:v + r + 1, u - r:u + r + 1, c], cv2.TM_CCOEFF_NORMED)[0]
            for c in range(3)
        ], axis=0)
        res_gx = cv2.matchTemplate(strip_gx, gx_l[v - r:v + r + 1, u - r:u + r + 1], cv2.TM_CCOEFF_NORMED)[0]
        scores_x = 0.65 * res_rgb + 0.35 * res_gx

        idx_lo = max(0, (u - r) - max_d)
        idx_hi = (u - r) - 1
        sub = scores_x[idx_lo:idx_hi + 1]
        best_rel = int(np.argmax(sub))
        best_idx = idx_lo + best_rel
        peak = float(scores_x[best_idx])

        mask = np.ones(len(sub), dtype=bool)
        mask[max(0, best_rel - 6):min(len(sub), best_rel + 7)] = False
        second = float(np.max(sub[mask])) if np.any(mask) else -1.0

        def refine_idx(idx: int) -> float:
            d_est = float((u - r) - idx)
            if 0 < idx < len(scores_x) - 1:
                sm, s0, sp = float(scores_x[idx - 1]), float(scores_x[idx]), float(scores_x[idx + 1])
                denom = sm - 2.0 * s0 + sp
                if abs(denom) > 1e-9:
                    delta = 0.5 * (sm - sp) / denom
                    if abs(delta) <= 0.75:
                        d_est = float((u - r) - (idx + delta))
            return d_est

        if peak >= 0.80 and (peak - second) >= 0.06:
            d_final = refine_idx(best_idx)
        elif d_sgbm > 1.0:
            c_idx = int(round((u - r) - d_sgbm))
            lo2, hi2 = max(idx_lo, c_idx - 4), min(idx_hi, c_idx + 4)
            loc_idx = lo2 + int(np.argmax(scores_x[lo2:hi2 + 1]))
            d_final = refine_idx(loc_idx)
        else:
            d_final = refine_idx(best_idx)
        results.append(d_final)
    return results


out_scenes = {}
for sid in sorted(cfg):
    s = cfg[sid]
    p_l = ws / "stereo_pairs" / f"{sid}_left.jpg"
    p_r = ws / "stereo_pairs" / f"{sid}_right.jpg"
    img_l = cv2.imread(str(p_l))
    img_r = cv2.imread(str(p_r))
    if img_l is None or img_r is None:
        raise FileNotFoundError(f"Missing stereo pair for {sid}")
    u_a, v_a = int(s["landmark_A"]["u"]), int(s["landmark_A"]["v"])
    u_b, v_b = int(s["landmark_B"]["u"]), int(s["landmark_B"]["v"])
    d_a, d_b = estimate_disparities(img_l, img_r, int(s["max_disparity_hint"]), [(u_a, v_a), (u_b, v_b)])
    p_a = backproject(u_a, v_a, d_a, s)
    p_b = backproject(u_b, v_b, d_b, s)
    dist_ab = float(np.linalg.norm(p_a - p_b))
    out_scenes[sid] = {
        "depth_A_mm": round(float(p_a[2]), 2),
        "depth_B_mm": round(float(p_b[2]), 2),
        "distance_AB_mm": round(dist_ab, 2),
    }

(ws / "answer.json").write_text(json.dumps({"scenes": out_scenes}, indent=2) + "\n", encoding="utf-8")
INNER_PY
