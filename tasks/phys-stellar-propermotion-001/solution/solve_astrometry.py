#!/usr/bin/env python3
"""Blind computational astrometry solver for phys-stellar-propermotion-001.
Uses only /workspace/fields.json and /workspace/sky_plates/*.png."""
import json, math, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, maximum_filter
from scipy.spatial import cKDTree
from PIL import Image

def detect_stars(img_u8, max_stars=150, border=10):
    f = img_u8.astype(np.float64)
    sub = f - gaussian_filter(f, sigma=10.0)
    sm = gaussian_filter(sub, sigma=1.1)
    sigma = np.median(np.abs(sm - np.median(sm))) * 1.4826 + 1e-6
    ys, xs = np.where((sm == maximum_filter(sm, size=7)) & (sm > 3.8 * sigma))
    H, W = img_u8.shape
    pts = []
    for y, x in zip(ys, xs):
        if x < border or x >= W - border or y < border or y >= H - border:
            continue
        patch = np.clip(sub[y-2:y+3, x-2:x+3], 0, None)
        s = patch.sum()
        if s <= 0:
            continue
        gy, gx = np.mgrid[y-2:y+3, x-2:x+3]
        pts.append((float((patch * gx).sum() / s), float((patch * gy).sum() / s), float(sm[y, x] / sigma), float(s)))
    pts.sort(key=lambda p: p[2], reverse=True)
    return pts[:max_stars], sm / sigma

def solve_field(u1, u2, sc1, sc2, dt_years, shift_min=25.0, shift_max=220.0):
    s1, snr1 = detect_stars(u1, max_stars=150, border=10)
    s2, snr2 = detect_stars(u2, max_stars=170, border=10)
    pts1 = np.array([[p[0], p[1]] for p in s1], dtype=np.float64)
    pts2 = np.array([[p[0], p[1]] for p in s2], dtype=np.float64)
    p1_as = pts1 * sc1
    p2_as = pts2 * sc2

    N1, N2 = min(48, len(p1_as)), min(75, len(p2_as))
    seg2 = []
    for i in range(N2):
        for j in range(i + 1, N2):
            dx, dy = p2_as[j, 0] - p2_as[i, 0], p2_as[j, 1] - p2_as[i, 1]
            L = math.hypot(dx, dy)
            if 25.0 <= L <= 340.0:
                seg2.append((L, i, j, math.atan2(dy, dx)))
    seg2.sort(key=lambda x: x[0])
    L2_arr = np.array([x[0] for x in seg2])
    tree2 = cKDTree(p2_as)

    best_inliers, best_model = -1, None
    M1 = min(40, N1)
    for i in range(M1):
        for j in range(i + 1, M1):
            dx1, dy1 = p1_as[j, 0] - p1_as[i, 0], p1_as[j, 1] - p1_as[i, 1]
            L1 = math.hypot(dx1, dy1)
            if not (25.0 <= L1 <= 340.0):
                continue
            ang1 = math.atan2(dy1, dx1)
            lo = np.searchsorted(L2_arr, L1 - 1.8)
            hi = np.searchsorted(L2_arr, L1 + 1.8)
            for idx2 in range(lo, hi):
                _, a, b, ang2 = seg2[idx2]
                for (u, v, a2) in ((a, b, ang2), (b, a, ang2 + math.pi)):
                    phi = a2 - ang1
                    c, s = math.cos(phi), math.sin(phi)
                    R = np.array([[c, -s], [s, c]])
                    t = p2_as[u] - R @ p1_as[i]
                    pred2 = (p1_as @ R.T) + t
                    dists, _ = tree2.query(pred2)
                    inliers = int(np.sum(dists < 2.4))
                    if inliers > best_inliers:
                        best_inliers = inliers
                        best_model = (R, t, pred2)

    R, t, pred2 = best_model
    dists, nn_idx = tree2.query(pred2)
    inl = dists < 2.4
    for _ in range(2):
        P, Q = p1_as[inl], p2_as[nn_idx[inl]]
        Pm, Qm = P.mean(axis=0), Q.mean(axis=0)
        U, _, Vt = np.linalg.svd((P - Pm).T @ (Q - Qm))
        R = Vt.T @ U.T
        if np.linalg.det(R) < 0:
            Vt[-1, :] *= -1
            R = Vt.T @ U.T
        t = Qm - R @ Pm
        pred2 = (p1_as @ R.T) + t
        dists, nn_idx = tree2.query(pred2)
        inl = dists < 2.2

    theta_ccw = (-math.degrees(math.atan2(R[1, 0], R[0, 0]))) % 360.0
    p1_in_2 = (p1_as @ R.T) + t
    p2_in_1 = (p2_as - t) @ R
    H1, W1 = u1.shape
    H2, W2 = u2.shape
    tree1 = cKDTree(p1_as)
    d12, _ = tree2.query(p1_in_2)
    d21, _ = tree1.query(p2_in_1)

    def local_max_snr(snr_map, x, y, rad=4):
        ix, iy = int(round(x)), int(round(y))
        return float(np.max(snr_map[max(0, iy-rad):iy+rad+1, max(0, ix-rad):ix+rad+1]))

    u1_cands = []
    for i1, (x_as, y_as) in enumerate(p1_in_2):
        x2, y2 = x_as / sc2, y_as / sc2
        if 12 <= x2 <= W2 - 12 and 12 <= y2 <= H2 - 12 and d12[i1] > 6.0:
            s_here = s1[i1][2]
            s_there = local_max_snr(snr2, x2, y2, rad=4)
            if s_here > 7.5 and s_there < 4.5:
                u1_cands.append((i1, s_here))

    u2_cands = []
    for i2, (x_as, y_as) in enumerate(p2_in_1):
        x1, y1 = x_as / sc1, y_as / sc1
        if 12 <= x1 <= W1 - 12 and 12 <= y1 <= H1 - 12 and d21[i2] > 6.0:
            s_here = s2[i2][2]
            s_there = local_max_snr(snr1, x1, y1, rad=4)
            if s_here > 7.5 and s_there < 4.5:
                u2_cands.append((i2, s_here))

    pairs = []
    for i1, b1 in u1_cands:
        for i2, b2 in u2_cands:
            dx_as = p2_in_1[i2, 0] - p1_as[i1, 0]
            dy_as = p2_in_1[i2, 1] - p1_as[i1, 1]
            dist_as = math.hypot(dx_as, dy_as)
            if shift_min <= dist_as <= shift_max:
                score = min(b1, b2) / (1.0 + 0.5 * abs(math.log((b1 + 1.0) / (b2 + 1.0))))
                pairs.append((score, i1, i2, dx_as, dy_as, dist_as))
    if not pairs:
        raise RuntimeError(f"No moving star pair found (u1={len(u1_cands)}, u2={len(u2_cands)})")
    pairs.sort(key=lambda x: x[0], reverse=True)
    _, i1, i2, dx_as, dy_as, dist_as = pairs[0]
    pm_ra = -dx_as / dt_years
    pm_dec = -dy_as / dt_years
    return {
        "rotation_deg": round(theta_ccw, 4),
        "pm_total_arcsec_yr": round(dist_as / dt_years, 4),
        "pm_pa_deg": round(math.degrees(math.atan2(pm_ra, pm_dec)) % 360.0, 4),
        "epoch1_xy": [round(float(pts1[i1, 0]), 2), round(float(pts1[i1, 1]), 2)],
        "epoch2_xy": [round(float(pts2[i2, 0]), 2), round(float(pts2[i2, 1]), 2)],
        "_inliers": int(np.sum(inl)),
        "_n_u1": len(u1_cands),
        "_n_u2": len(u2_cands),
    }

def main():
    ws = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace")
    meta = json.loads((ws / "fields.json").read_text(encoding="utf-8"))
    ans = {}
    for fid, f in meta["fields"].items():
        u1 = np.asarray(Image.open(ws / f["epoch1_image"]).convert("L"))
        u2 = np.asarray(Image.open(ws / f["epoch2_image"]).convert("L"))
        sr = f["search_shift_range_arcsec"]
        res = solve_field(u1, u2, f["epoch1_scale_arcsec_per_px"], f["epoch2_scale_arcsec_per_px"], f["delta_t_years"], sr[0], sr[1])
        ans[fid] = {k: v for k, v in res.items() if not k.startswith("_")}
    out = ws / "answer.json"
    out.write_text(json.dumps({"fields": ans}, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
