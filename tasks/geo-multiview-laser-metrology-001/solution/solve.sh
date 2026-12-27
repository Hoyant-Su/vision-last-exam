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
from scipy.optimize import least_squares

ws = Path(sys.argv[1])
sites = json.loads((ws / "sites.json").read_text(encoding="utf-8"))["sites"]


def rot_deg(r_mat: np.ndarray) -> float:
    return math.degrees(math.acos(float(np.clip((np.trace(r_mat) - 1.0) * 0.5, -1.0, 1.0))))


def solve_site(im0_bgr: np.ndarray, im1_bgr: np.ndarray, k_mat: np.ndarray, baseline_m: float, uvs: list[tuple[int, int]]):
    g0 = cv2.cvtColor(im0_bgr, cv2.COLOR_BGR2GRAY)
    g1 = cv2.cvtColor(im1_bgr, cv2.COLOR_BGR2GRAY)
    sift = cv2.SIFT_create(nfeatures=8000)
    kp0, des0 = sift.detectAndCompute(g0, None)
    kp1, des1 = sift.detectAndCompute(g1, None)
    bf = cv2.BFMatcher(cv2.NORM_L2)
    ms = bf.knnMatch(des0, des1, k=2)
    good = [m for m, n in ms if m.distance < 0.75 * n.distance]
    p0 = np.float64([kp0[m.queryIdx].pt for m in good])
    p1 = np.float64([kp1[m.trainIdx].pt for m in good])

    ess, mask = cv2.findEssentialMat(p0, p1, k_mat, method=cv2.USAC_MAGSAC, prob=0.99999, threshold=0.6)
    _, r_10, t_10, mask2 = cv2.recoverPose(ess, p0, p1, k_mat, mask=mask)
    inl = mask2.ravel() > 0
    p0_in, p1_in = p0[inl], p1[inl]

    kinv = np.linalg.inv(k_mat)
    x1 = (kinv @ np.hstack([p0_in, np.ones((len(p0_in), 1))]).T).T
    x2 = (kinv @ np.hstack([p1_in, np.ones((len(p1_in), 1))]).T).T
    rvec0, _ = cv2.Rodrigues(r_10)
    t0 = t_10.ravel() / np.linalg.norm(t_10)
    e = np.array([1.0, 0.0, 0.0]) if abs(t0[0]) < 0.8 else np.array([0.0, 1.0, 0.0])
    b1 = np.cross(t0, e)
    b1 /= np.linalg.norm(b1)
    b2 = np.cross(t0, b1)

    def residuals(params: np.ndarray) -> np.ndarray:
        r_cur, _ = cv2.Rodrigues(params[:3])
        t_cur = t0 + params[3] * b1 + params[4] * b2
        t_cur /= np.linalg.norm(t_cur)
        tx = np.array(
            [[0.0, -t_cur[2], t_cur[1]], [t_cur[2], 0.0, -t_cur[0]], [-t_cur[1], t_cur[0], 0.0]]
        )
        em = tx @ r_cur
        ex1 = (em @ x1.T).T
        etx2 = (em.T @ x2.T).T
        num = np.sum(x2 * ex1, axis=1)
        den = np.sqrt(ex1[:, 0] ** 2 + ex1[:, 1] ** 2 + etx2[:, 0] ** 2 + etx2[:, 1] ** 2 + 1e-12)
        return (num / den) * k_mat[0, 0]

    opt = least_squares(residuals, np.concatenate([rvec0.ravel(), [0.0, 0.0]]), loss="huber", f_scale=0.6, max_nfev=120)
    r_10, _ = cv2.Rodrigues(opt.x[:3])
    t_unit = t0 + opt.x[3] * b1 + opt.x[4] * b2
    t_unit /= np.linalg.norm(t_unit)
    t_metric = t_unit * baseline_m

    proj0 = k_mat @ np.hstack([np.eye(3), np.zeros((3, 1))])
    proj1 = k_mat @ np.hstack([r_10, t_metric.reshape(3, 1)])

    x4_in = cv2.triangulatePoints(proj0, proj1, p0_in.T, p1_in.T)
    x3_in = (x4_in[:3] / (x4_in[3:] + 1e-12)).T
    x1_in = (r_10 @ x3_in.T).T + t_metric
    valid_in = (x3_in[:, 2] > 0.3) & (x1_in[:, 2] > 0.3) & (x3_in[:, 2] < 120.0)
    p0_v, x3_v = p0_in[valid_in], x3_in[valid_in]

    h_im, w_im = g0.shape
    f0 = im0_bgr.astype(np.float32)
    f1 = im1_bgr.astype(np.float32)
    r = 10
    grid_y, grid_x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float64)

    out_x = []
    for u0, v0 in uvs:
        dists2d = np.hypot(p0_v[:, 0] - u0, p0_v[:, 1] - v0)
        nbrs = np.argsort(dists2d)[:25]
        z_nbrs = x3_v[nbrs, 2]
        z_lo = max(0.5, float(np.percentile(z_nbrs, 5)) * 0.45)
        z_hi = min(100.0, float(np.percentile(z_nbrs, 95)) * 2.2)

        tpl = f0[v0 - r:v0 + r + 1, u0 - r:u0 + r + 1]
        tpl0 = tpl - tpl.mean(axis=(0, 1), keepdims=True)
        tpl_norm = float(np.linalg.norm(tpl0)) + 1e-9

        ray0 = kinv @ np.array([u0, v0, 1.0])
        inv_z_grid = np.linspace(1.0 / z_hi, 1.0 / z_lo, 900)
        pts_h = np.stack([u0 + grid_x.ravel(), v0 + grid_y.ravel(), np.ones((2 * r + 1) ** 2)], axis=0)
        kr_rays = k_mat @ (r_10 @ (kinv @ pts_h))
        kt = (k_mat @ t_metric).reshape(3, 1)

        scores_arr, uv1_arr = [], []
        last_u, last_v = -999.0, -999.0
        for inv_z in inv_z_grid:
            c_proj = k_mat @ (r_10 @ ray0 + inv_z * t_metric)
            if c_proj[2] <= 1e-4:
                continue
            uc, vc = c_proj[0] / c_proj[2], c_proj[1] / c_proj[2]
            if uc < r + 2 or uc >= w_im - r - 2 or vc < r + 2 or vc >= h_im - r - 2:
                continue
            if math.hypot(uc - last_u, vc - last_v) < 0.45:
                continue
            last_u, last_v = uc, vc

            proj = kr_rays + inv_z * kt
            u_map = (proj[0] / proj[2]).reshape(2 * r + 1, 2 * r + 1).astype(np.float32)
            v_map = (proj[1] / proj[2]).reshape(2 * r + 1, 2 * r + 1).astype(np.float32)
            warped = cv2.remap(f1, u_map, v_map, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            w0 = warped - warped.mean(axis=(0, 1), keepdims=True)
            sc = float(np.sum(tpl0 * w0) / (tpl_norm * (float(np.linalg.norm(w0)) + 1e-9)))
            scores_arr.append(sc)
            uv1_arr.append(inv_z)

        bi = int(np.argmax(scores_arr))
        z_c = uv1_arr[bi]
        step = abs(uv1_arr[min(bi + 1, len(uv1_arr) - 1)] - uv1_arr[max(bi - 1, 0)]) + 1e-6
        fine_grid = np.linspace(max(1e-4, z_c - step), z_c + step, 41)
        best_fsc, best_fz = -2.0, z_c
        for iz in fine_grid:
            proj = kr_rays + iz * kt
            u_map = (proj[0] / proj[2]).reshape(2 * r + 1, 2 * r + 1).astype(np.float32)
            v_map = (proj[1] / proj[2]).reshape(2 * r + 1, 2 * r + 1).astype(np.float32)
            warped = cv2.remap(f1, u_map, v_map, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            w0 = warped - warped.mean(axis=(0, 1), keepdims=True)
            sc = float(np.sum(tpl0 * w0) / (tpl_norm * (float(np.linalg.norm(w0)) + 1e-9)))
            if sc > best_fsc:
                best_fsc = sc
                best_fz = iz
        out_x.append(ray0 / best_fz)
    return r_10, out_x


out_sites = {}
for sid in sorted(sites):
    s = sites[sid]
    im0 = cv2.imread(str(ws / "views" / f"{sid}_view0.jpg"))
    im1 = cv2.imread(str(ws / "views" / f"{sid}_view1.jpg"))
    k_mat = np.array([[s["fx"], 0.0, s["cx"]], [0.0, s["fy"], s["cy"]], [0.0, 0.0, 1.0]], dtype=np.float64)
    u_p, v_p = int(s["landmark_P_view0"]["u"]), int(s["landmark_P_view0"]["v"])
    u_q, v_q = int(s["landmark_Q_view0"]["u"]), int(s["landmark_Q_view0"]["v"])
    r_10, (x_p, x_q) = solve_site(im0, im1, k_mat, float(s["baseline_m"]), [(u_p, v_p), (u_q, v_q)])
    out_sites[sid] = {
        "relative_rotation_deg": round(rot_deg(r_10), 3),
        "range_P_m": round(float(np.linalg.norm(x_p)), 4),
        "range_Q_m": round(float(np.linalg.norm(x_q)), 4),
        "span_PQ_m": round(float(np.linalg.norm(x_p - x_q)), 4),
    }

(ws / "answer.json").write_text(json.dumps({"sites": out_sites}, indent=2) + "\n", encoding="utf-8")
INNER_PY
