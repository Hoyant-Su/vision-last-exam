#!/usr/bin/env python3
"""Deterministic, offline strict verifier for vle/med-echocardiogram-lvef-001."""

from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation
import json
import math
from pathlib import Path
import stat

TASK = "vle/med-echocardiogram-lvef-001"
EXPECTED_CASES = tuple(f"case_{i:02d}" for i in range(1, 11))
MAX_ANSWER_BYTES = 65536


def unique_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    seen_exact: set[str] = set()
    seen_stripped: set[str] = set()
    out: dict[str, object] = {}
    for k, v in pairs:
        if k in seen_exact:
            raise ValueError(f"duplicate JSON key: {k!r}")
        ks = k.strip()
        if ks in seen_stripped:
            raise ValueError(f"whitespace-colliding JSON key: {k!r}")
        if k != ks:
            raise ValueError(f"leading/trailing whitespace in JSON key: {k!r}")
        seen_exact.add(k)
        seen_stripped.add(ks)
        out[k] = v
    return out


def reject_constant(token: str) -> None:
    raise ValueError(f"non-finite JSON constant not allowed: {token!r}")


def parse_number_decimal(token: str) -> Decimal:
    try:
        d = Decimal(token)
    except InvalidOperation as exc:
        raise ValueError(f"invalid number token: {token!r}") from exc
    if not d.is_finite():
        raise ValueError(f"non-finite number: {token!r}")
    return d


def read_json_strict(path: Path) -> object:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode) or info.st_size == 0 or info.st_size > MAX_ANSWER_BYTES:
        raise ValueError("expected a non-empty regular JSON file up to 64 KiB")
    text = path.read_text(encoding="utf-8")
    return json.loads(
        text,
        object_pairs_hook=unique_pairs,
        parse_float=parse_number_decimal,
        parse_int=parse_number_decimal,
        parse_constant=reject_constant,
    )


def validate_answer(obj: object) -> dict[str, Decimal]:
    if type(obj) is not dict or set(obj.keys()) != {"lvef_pct"}:
        raise ValueError("top-level JSON object must contain only the key 'lvef_pct'")
    ef_map = obj["lvef_pct"]
    if type(ef_map) is not dict or set(ef_map.keys()) != set(EXPECTED_CASES):
        raise ValueError("lvef_pct must contain exact keys case_01 through case_10")
    lo, hi = Decimal("0"), Decimal("100")
    parsed: dict[str, Decimal] = {}
    for cid in EXPECTED_CASES:
        val = ef_map[cid]
        if type(val) is not Decimal or not val.is_finite():
            raise ValueError(f"{cid}: expected finite number")
        if val < lo or val > hi:
            raise ValueError(f"{cid}: LVEF {val} out of range [0, 100]")
        parsed[cid] = val
    return parsed


def avg_ranks(vals: list[Decimal]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_r = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_r
        i = j + 1
    return ranks


def spearman_rho(xs: list[Decimal], ys: list[Decimal]) -> float:
    rx = avg_ranks(xs)
    ry = avg_ranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    dx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    dy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if dx == 0.0 or dy == 0.0:
        return 0.0
    return num / (dx * dy)


def evaluate(gt_obj: dict, pred: dict[str, Decimal]) -> dict:
    gt_ef = {k: Decimal(str(v)) for k, v in gt_obj["lvef_pct"].items()}
    mae_tol = Decimal(str(gt_obj["mae_tol_pp"]))
    max_tol = Decimal(str(gt_obj["max_err_tol_pp"]))
    min_rho = float(gt_obj["min_spearman"])

    abs_errs: list[Decimal] = []
    within = 0
    per_case: dict[str, dict] = {}
    gt_vec: list[Decimal] = []
    pr_vec: list[Decimal] = []
    for cid in EXPECTED_CASES:
        g = gt_ef[cid]
        p = pred[cid]
        err = abs(p - g)
        ok = err <= max_tol
        within += int(ok)
        abs_errs.append(err)
        gt_vec.append(g)
        pr_vec.append(p)
        per_case[cid] = {
            "pred_lvef_pct": float(p),
            "gt_lvef_pct": float(g),
            "abs_err_pp": float(err),
            "within_tol": ok,
        }
    mae = sum(abs_errs, Decimal(0)) / Decimal(len(EXPECTED_CASES))
    max_err = max(abs_errs)
    rho = spearman_rho(gt_vec, pr_vec)
    # Inclusive boundaries without pre-threshold rounding (use 1e-12 guard only for IEEE spearman exact tie)
    passed = (mae <= mae_tol) and (within == len(EXPECTED_CASES)) and (rho + 1e-12 >= min_rho)
    return {
        "valid_format": True,
        "mae_pp": float(mae),
        "max_abs_err_pp": float(max_err),
        "cases_within_tol": within,
        "total_cases": len(EXPECTED_CASES),
        "spearman_rho": rho,
        "mae_tol_pp": float(mae_tol),
        "max_err_tol_pp": float(max_tol),
        "min_spearman": min_rho,
        "continuous_score": max(0.0, 1.0 - float(mae) / 20.0),
        "passed": passed,
        "per_case": per_case,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    for name in ("gt", "pred", "reward", "report"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    args = parser.parse_args()

    gt_obj = json.loads(args.gt.read_text(encoding="utf-8"))
    try:
        raw_pred = read_json_strict(args.pred)
        parsed = validate_answer(raw_pred)
    except (ValueError, OSError, OverflowError, RecursionError, UnicodeDecodeError) as exc:
        report = {
            "task": TASK,
            "valid_format": False,
            "error": str(exc)[:200],
            "continuous_score": 0.0,
            "passed": False,
            "reward": 0,
        }
    else:
        report = evaluate(gt_obj, parsed)
        report["task"] = TASK
        report["reward"] = 1 if report["passed"] else 0

    args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    args.reward.write_text(f"{report['reward']}\n", encoding="ascii")
    print(json.dumps(report))


if __name__ == "__main__":
    main()
