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
cfg = json.loads((ws / "calibration.json").read_text(encoding="utf-8"))
cam = cfg["camera"]
K = np.array(
    [[cam["fx"], 0.0, cam["cx"]], [0.0, cam["fy"], cam["cy"]], [0.0, 0.0, 1.0]],
    dtype=np.float64,
)
Kinv = np.linalg.inv(K)

cap = cv2.VideoCapture(str(ws / "input.mp4"))
frames = []
while True:
    ok, frm = cap.read()
    if not ok:
        break
    frames.append(cv2.cvtColor(frm, cv2.COLOR_BGR2GRAY))
cap.release()


def solve_clip(clip_frames: list[np.ndarray]) -> tuple[np.ndarray, np.ndarray]:
    sift = cv2.SIFT_create(nfeatures=4000)
    bf = cv2.BFMatcher(cv2.NORM_L2)

    def match_imgs(im_a: np.ndarray, im_b: np.ndarray, ratio: float = 0.72):
        kp_a, des_a = sift.detectAndCompute(im_a, None)
        kp_b, des_b = sift.detectAndCompute(im_b, None)
        if des_a is None or des_b is None or len(kp_a) < 20 or len(kp_b) < 20:
            return kp_a, des_a, kp_b, des_b, [], np.zeros((0, 2)), np.zeros((0, 2))
        ms = bf.knnMatch(des_a, des_b, k=2)
        good = [m for m, n in ms if m.distance < ratio * n.distance]
        p_a = np.float64([kp_a[m.queryIdx].pt for m in good])
        p_b = np.float64([kp_b[m.trainIdx].pt for m in good])
        return kp_a, des_a, kp_b, des_b, good, p_a, p_b

    def refine_two_view(p_a: np.ndarray, p_b: np.ndarray, r_ba: np.ndarray, t_ba: np.ndarray):
        rvec0, _ = cv2.Rodrigues(r_ba)
        t0 = t_ba.ravel() / (np.linalg.norm(t_ba) + 1e-12)
        x1 = (Kinv @ np.hstack([p_a, np.ones((len(p_a), 1))]).T).T
        x2 = (Kinv @ np.hstack([p_b, np.ones((len(p_b), 1))]).T).T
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
            ess = tx @ r_cur
            ex1 = (ess @ x1.T).T
            etx2 = (ess.T @ x2.T).T
            num = np.sum(x2 * ex1, axis=1)
            den = np.sqrt(ex1[:, 0] ** 2 + ex1[:, 1] ** 2 + etx2[:, 0] ** 2 + etx2[:, 1] ** 2 + 1e-12)
            return (num / den) * cam["fx"]

        res = least_squares(residuals, np.concatenate([rvec0.ravel(), [0.0, 0.0]]), loss="huber", f_scale=1.0, max_nfev=80)
        r_opt, _ = cv2.Rodrigues(res.x[:3])
        t_opt = t0 + res.x[3] * b1 + res.x[4] * b2
        t_opt /= np.linalg.norm(t_opt)
        return r_opt, t_opt

    _, _, _, _, good0n, p0, pn = match_imgs(clip_frames[0], clip_frames[-1])
    if len(good0n) >= 100:
        ess, mask = cv2.findEssentialMat(p0, pn, K, method=cv2.USAC_MAGSAC, prob=0.99999, threshold=0.8)
        if ess is not None and mask is not None and int(mask.sum()) >= 70:
            n_ch, r_ba, t_ba, mask2 = cv2.recoverPose(ess, p0, pn, K, mask=mask)
            if n_ch >= 65:
                inl = mask2.ravel() > 0
                r_ba, t_ba = refine_two_view(p0[inl], pn[inl], r_ba, t_ba)
                r_rel = r_ba.T
                u_dir = (-r_ba.T @ t_ba).ravel()
                u_dir /= np.linalg.norm(u_dir)
                return r_rel, u_dir

    kf_idx = [0, 11, 22, 33, len(clip_frames) - 1]
    kps, dess = [], []
    for i in kf_idx:
        kp, des = sift.detectAndCompute(clip_frames[i], None)
        kps.append(kp)
        dess.append(des)

    def match_kf(a: int, b: int, ratio: float = 0.72):
        ms = bf.knnMatch(dess[a], dess[b], k=2)
        good = [m for m, n in ms if m.distance < ratio * n.distance]
        pa = np.float64([kps[a][m.queryIdx].pt for m in good])
        pb = np.float64([kps[b][m.trainIdx].pt for m in good])
        return good, pa, pb

    _, pa, pb = match_kf(0, 1)
    ess, mask = cv2.findEssentialMat(pa, pb, K, method=cv2.USAC_MAGSAC, prob=0.99999, threshold=0.8)
    _, r_10, t_10, mask2 = cv2.recoverPose(ess, pa, pb, K, mask=mask)
    inl = mask2.ravel() > 0
    r_10, t_10 = refine_two_view(pa[inl], pb[inl], r_10, t_10)
    r_list = [np.eye(3), r_10.T]
    c_list = [np.zeros(3), (-r_10.T @ t_10).ravel()]

    def tri(ia: int, ib: int, ra: np.ndarray, ca: np.ndarray, rb: np.ndarray, cb: np.ndarray) -> dict:
        proj_a = K @ np.hstack([ra.T, (-ra.T @ ca).reshape(3, 1)])
        proj_b = K @ np.hstack([rb.T, (-rb.T @ cb).reshape(3, 1)])
        good, p1, p2 = match_kf(ia, ib, ratio=0.72)
        x4 = cv2.triangulatePoints(proj_a, proj_b, p1.T, p2.T)
        x3 = (x4[:3] / (x4[3:] + 1e-12)).T
        mp = {}
        for idx_m, m in enumerate(good):
            pt = x3[idx_m]
            xa = ra.T @ (pt - ca)
            xb = rb.T @ (pt - cb)
            if xa[2] <= 0.1 or xb[2] <= 0.1 or xa[2] > 80.0 or xb[2] > 80.0:
                continue
            ua = K @ (xa / xa[2])
            ub = K @ (xb / xb[2])
            if np.hypot(ua[0] - p1[idx_m, 0], ua[1] - p1[idx_m, 1]) < 1.5 and np.hypot(ub[0] - p2[idx_m, 0], ub[1] - p2[idx_m, 1]) < 1.5:
                mp[m.trainIdx] = pt
        return mp

    prev_map = tri(0, 1, r_list[0], c_list[0], r_list[1], c_list[1])
    for k in range(2, len(kf_idx)):
        good, _, _ = match_kf(k - 1, k, ratio=0.72)
        obj, img = [], []
        for m in good:
            if m.queryIdx in prev_map:
                obj.append(prev_map[m.queryIdx])
                img.append(kps[k][m.trainIdx].pt)
        obj_arr, img_arr = np.float64(obj), np.float64(img)
        _, rvec, tvec, inl = cv2.solvePnPRansac(obj_arr, img_arr, K, None, iterationsCount=2000, reprojectionError=1.5, confidence=0.9999)
        rvec, tvec = cv2.solvePnPRefineLM(obj_arr[inl.ravel()], img_arr[inl.ravel()], K, None, rvec, tvec)
        r_c0, _ = cv2.Rodrigues(rvec)
        r_0c = r_c0.T
        c_0c = (-r_c0.T @ tvec).ravel()
        r_list.append(r_0c)
        c_list.append(c_0c)
        prev_map = tri(k - 1, k, r_list[k - 1], c_list[k - 1], r_0c, c_0c)

    u_dir = c_list[-1] / (np.linalg.norm(c_list[-1]) + 1e-12)
    return r_list[-1], u_dir


out_clips = {}
for c in cfg["clips"]:
    cid = c["clip_id"]
    sub = frames[int(c["start_frame"]):int(c["end_frame"]) + 1]
    r_rel, u_dir = solve_clip(sub)
    rv, _ = cv2.Rodrigues(r_rel)
    rv_deg = (rv.ravel() * (180.0 / math.pi)).tolist()
    ang_deg = float(np.linalg.norm(rv_deg))
    out_clips[cid] = {
        "rotation_angle_deg": round(ang_deg, 3),
        "rotvec_deg": [round(float(x), 3) for x in rv_deg],
        "translation_dir": [round(float(x), 5) for x in u_dir.tolist()],
    }

(ws / "answer.json").write_text(json.dumps({"clips": out_clips}, indent=2) + "\n", encoding="utf-8")
INNER_PY
