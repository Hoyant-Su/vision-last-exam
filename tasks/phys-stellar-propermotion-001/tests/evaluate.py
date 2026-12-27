#!/usr/bin/env python3
"""Deterministic binary {0, 1} verifier for phys-stellar-propermotion-001."""
from __future__ import annotations
import json, math, os, sys
from pathlib import Path

TOL_ROT_DEG = 1.0
TOL_XY1_PX = 3.0
TOL_XY2_PX = 4.5
TOL_PM_REL_MAX = 0.05
TOL_PM_REL_MEAN = 0.03
TOL_PA_DEG_MAX = 4.0
TOL_PA_DEG_MEAN = 2.0
MIN_SPEARMAN_PM = 0.95


def _strict_pairs_hook(pairs: list[tuple[str, object]]) -> dict[str, object]:
    out: dict[str, object] = {}
    norm_seen: dict[str, str] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON key: {k!r}")
        nk = k.strip()
        if nk in norm_seen:
            raise ValueError(f"Whitespace-colliding JSON keys: {norm_seen[nk]!r} vs {k!r}")
        norm_seen[nk] = k
        out[k] = v
    return out


def _as_finite_float(v: object, name: str) -> float:
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f"{name} must be numeric")
    f = float(v)
    if not math.isfinite(f):
        raise ValueError(f"{name} must be finite")
    return f


def _circ_err_deg(a: float, b: float) -> float:
    return abs(((a - b + 180.0) % 360.0) - 180.0)


def _spearman(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    def ranks(vals: list[float]) -> list[float]:
        order = sorted(range(n), key=lambda i: vals[i])
        r = [0.0] * n
        i = 0
        while i < n:
            j = i
            while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
                j += 1
            avg = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / n, sum(ry) / n
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return 0.0 if den == 0.0 else num / den


def evaluate(answer_path: Path, gt_path: Path) -> tuple[int, dict]:
    gt_root = json.loads(gt_path.read_text(encoding="utf-8"))
    gt_fields: dict = gt_root["fields"]

    if not answer_path.exists() or not answer_path.is_file():
        return 0, {"error": f"Missing answer file: {answer_path}"}
    raw_text = answer_path.read_text(encoding="utf-8", errors="strict")
    if not raw_text.strip():
        return 0, {"error": "Empty answer file"}
    try:
        pred_root = json.loads(raw_text, object_pairs_hook=_strict_pairs_hook)
    except Exception as exc:
        return 0, {"error": f"Invalid JSON: {exc}"}

    if not isinstance(pred_root, dict) or set(pred_root.keys()) != {"fields"}:
        return 0, {"error": "Top-level JSON must be an object with exact key 'fields'"}
    pred_fields = pred_root["fields"]
    if not isinstance(pred_fields, dict):
        return 0, {"error": "'fields' must be a JSON object"}
    if set(pred_fields.keys()) != set(gt_fields.keys()):
        return 0, {"error": f"Field keys mismatch: expected {sorted(gt_fields.keys())}, got {sorted(pred_fields.keys())}"}

    expected_item_keys = {"rotation_deg", "pm_total_arcsec_yr", "pm_pa_deg", "epoch1_xy", "epoch2_xy"}
    rot_errs, xy1_errs, xy2_errs, pm_rels, pa_errs = [], [], [], [], []
    gt_pms, pred_pms = [], []
    per_field = {}

    for fid in sorted(gt_fields.keys()):
        g = gt_fields[fid]
        p = pred_fields[fid]
        if not isinstance(p, dict) or set(p.keys()) != expected_item_keys:
            return 0, {"error": f"{fid}: must have exact keys {sorted(expected_item_keys)}"}
        try:
            rot = _as_finite_float(p["rotation_deg"], f"{fid}.rotation_deg")
            pm = _as_finite_float(p["pm_total_arcsec_yr"], f"{fid}.pm_total_arcsec_yr")
            pa = _as_finite_float(p["pm_pa_deg"], f"{fid}.pm_pa_deg")
            xy1 = p["epoch1_xy"]
            xy2 = p["epoch2_xy"]
            if not (isinstance(xy1, list) and len(xy1) == 2 and isinstance(xy2, list) and len(xy2) == 2):
                raise ValueError(f"{fid}: epoch1_xy and epoch2_xy must be 2-element numeric lists")
            x1, y1 = _as_finite_float(xy1[0], f"{fid}.epoch1_xy[0]"), _as_finite_float(xy1[1], f"{fid}.epoch1_xy[1]")
            x2, y2 = _as_finite_float(xy2[0], f"{fid}.epoch2_xy[0]"), _as_finite_float(xy2[1], f"{fid}.epoch2_xy[1]")
        except ValueError as exc:
            return 0, {"error": str(exc)}

        if pm <= 0.0:
            return 0, {"error": f"{fid}: pm_total_arcsec_yr must be > 0"}

        e_rot = _circ_err_deg(rot, float(g["rotation_deg"]))
        e_xy1 = math.hypot(x1 - float(g["epoch1_xy"][0]), y1 - float(g["epoch1_xy"][1]))
        e_xy2 = math.hypot(x2 - float(g["epoch2_xy"][0]), y2 - float(g["epoch2_xy"][1]))
        e_pm_rel = abs(pm - float(g["pm_total_arcsec_yr"])) / float(g["pm_total_arcsec_yr"])
        e_pa = _circ_err_deg(pa, float(g["pm_pa_deg"]))

        rot_errs.append(e_rot)
        xy1_errs.append(e_xy1)
        xy2_errs.append(e_xy2)
        pm_rels.append(e_pm_rel)
        pa_errs.append(e_pa)
        gt_pms.append(float(g["pm_total_arcsec_yr"]))
        pred_pms.append(pm)
        per_field[fid] = {
            "rot_err_deg": e_rot,
            "xy1_err_px": e_xy1,
            "xy2_err_px": e_xy2,
            "pm_rel_err": e_pm_rel,
            "pa_err_deg": e_pa,
        }

    mean_pm_rel = sum(pm_rels) / len(pm_rels)
    mean_pa_err = sum(pa_errs) / len(pa_errs)
    rho_pm = _spearman(gt_pms, pred_pms)

    passed = (
        max(rot_errs) <= TOL_ROT_DEG
        and max(xy1_errs) <= TOL_XY1_PX
        and max(xy2_errs) <= TOL_XY2_PX
        and max(pm_rels) <= TOL_PM_REL_MAX
        and mean_pm_rel <= TOL_PM_REL_MEAN
        and max(pa_errs) <= TOL_PA_DEG_MAX
        and mean_pa_err <= TOL_PA_DEG_MEAN
        and rho_pm >= MIN_SPEARMAN_PM
    )
    report = {
        "reward": 1 if passed else 0,
        "max_rot_err_deg": max(rot_errs),
        "max_xy1_err_px": max(xy1_errs),
        "max_xy2_err_px": max(xy2_errs),
        "mean_pm_rel_err": mean_pm_rel,
        "max_pm_rel_err": max(pm_rels),
        "mean_pa_err_deg": mean_pa_err,
        "max_pa_err_deg": max(pa_errs),
        "spearman_pm": rho_pm,
        "per_field": per_field,
    }
    return (1 if passed else 0), report


def main() -> int:
    answer_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/answer.json")
    gt_path = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).resolve().parent / "gt.json"
    out_dir = Path(os.environ.get("VERIFIER_OUT_DIR", "/logs/verifier"))
    out_dir.mkdir(parents=True, exist_ok=True)
    reward, report = evaluate(answer_path, gt_path)
    (out_dir / "reward.txt").write_text(f"{reward}\n", encoding="utf-8")
    (out_dir / "report.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
