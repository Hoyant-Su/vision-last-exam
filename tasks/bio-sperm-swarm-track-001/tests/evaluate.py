#!/usr/bin/env python3
"""Verifier for bio-sperm-swarm-track-001."""

from __future__ import annotations

import argparse
import json
import math
from decimal import Decimal
from pathlib import Path
from typing import Any


def _no_dup_hook(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    seen: set[str] = set()
    for k, v in pairs:
        if k in out:
            raise ValueError(f"Duplicate JSON key: {k!r}")
        kn = k.strip()
        if kn != k or kn in seen:
            raise ValueError(f"Whitespace-padded or colliding key: {k!r}")
        seen.add(kn)
        out[k] = v
    return out


def _write(reward_path: Path, report_path: Path | None, reward: int, report: dict[str, Any]) -> None:
    reward_path.parent.mkdir(parents=True, exist_ok=True)
    reward_path.write_text(f"{reward}\n", encoding="utf-8")
    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def _parse_coord(val: Any, name: str, lo: Decimal, hi: Decimal) -> Decimal:
    if isinstance(val, bool) or not isinstance(val, (int, float)):
        raise ValueError(f"{name} must be a finite number, got {type(val).__name__}")
    if not math.isfinite(float(val)):
        raise ValueError(f"{name} is not finite")
    d = Decimal(str(val))
    if d < lo or d > hi:
        raise ValueError(f"{name}={d} outside [{lo}, {hi}]")
    return d


def evaluate(gt_path: Path, pred_path: Path, reward_path: Path, report_path: Path | None) -> int:
    gt = json.loads(gt_path.read_text(encoding="utf-8"))
    gt_targets: dict[str, dict[str, Any]] = gt["targets"]
    expected_ids = set(gt_targets.keys())
    tol_px = Decimal(str(gt["tol_px"]))
    tol_sq = tol_px * tol_px
    min_correct = int(gt.get("min_correct", len(expected_ids)))
    width = Decimal(str(gt["width"]))
    height = Decimal(str(gt["height"]))

    report: dict[str, Any] = {
        "task_id": gt.get("task_id", "bio-sperm-swarm-track-001"),
        "passed": False,
        "reward": 0,
        "correct": 0,
        "total": len(expected_ids),
        "min_correct": min_correct,
        "tol_px": float(tol_px),
        "mean_err_px": None,
        "max_err_px": None,
        "error": None,
        "per_target": {},
    }

    if not pred_path.is_file():
        report["error"] = f"Prediction file not found: {pred_path}"
        _write(reward_path, report_path, 0, report)
        return 0

    try:
        raw = pred_path.read_text(encoding="utf-8")
        if not raw.strip():
            raise ValueError("Empty prediction file")
        data = json.loads(raw, object_pairs_hook=_no_dup_hook)
    except Exception as exc:
        report["error"] = f"Invalid JSON: {exc}"
        _write(reward_path, report_path, 0, report)
        return 0

    if not isinstance(data, dict) or set(data.keys()) != {"final_positions"}:
        report["error"] = "Top-level JSON must be an object with sole key 'final_positions'"
        _write(reward_path, report_path, 0, report)
        return 0

    preds = data["final_positions"]
    if not isinstance(preds, dict) or set(preds.keys()) != expected_ids:
        report["error"] = f"'final_positions' keys must exactly match {sorted(expected_ids)}"
        _write(reward_path, report_path, 0, report)
        return 0

    correct = 0
    errs: list[float] = []
    per_target: dict[str, Any] = {}

    for tid in sorted(expected_ids):
        entry = preds[tid]
        if not isinstance(entry, dict) or set(entry.keys()) != {"x", "y"}:
            report["error"] = f"Target {tid} must be an object with exact keys 'x' and 'y'"
            _write(reward_path, report_path, 0, report)
            return 0
        try:
            px = _parse_coord(entry["x"], f"{tid}.x", Decimal("0"), width)
            py = _parse_coord(entry["y"], f"{tid}.y", Decimal("0"), height)
        except ValueError as exc:
            report["error"] = str(exc)
            _write(reward_path, report_path, 0, report)
            return 0

        gx = Decimal(str(gt_targets[tid]["end_xy"][0]))
        gy = Decimal(str(gt_targets[tid]["end_xy"][1]))
        dx = px - gx
        dy = py - gy
        dist_sq = dx * dx + dy * dy
        dist = math.sqrt(float(dist_sq))
        ok = dist_sq <= tol_sq
        if ok:
            correct += 1
        errs.append(dist)
        per_target[tid] = {
            "pred": [float(px), float(py)],
            "gt": [float(gx), float(gy)],
            "err_px": round(dist, 3),
            "within_tol": ok,
        }

    passed = correct >= min_correct
    reward = 1 if passed else 0
    report["passed"] = passed
    report["reward"] = reward
    report["correct"] = correct
    report["mean_err_px"] = round(sum(errs) / len(errs), 3)
    report["max_err_px"] = round(max(errs), 3)
    report["per_target"] = per_target

    _write(reward_path, report_path, reward, report)
    return reward


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--gt", type=Path, required=True)
    parser.add_argument("--pred", type=Path, required=True)
    parser.add_argument("--reward", type=Path, required=True)
    parser.add_argument("--report", type=Path, default=None)
    args = parser.parse_args()
    evaluate(args.gt, args.pred, args.reward, args.report)


if __name__ == "__main__":
    main()
