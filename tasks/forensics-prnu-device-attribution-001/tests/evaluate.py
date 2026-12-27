#!/usr/bin/env python3
"""Deterministic binary {0, 1} verifier for forensics-prnu-device-attribution-001."""
from __future__ import annotations
import json, os, sys
from pathlib import Path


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


def evaluate(answer_path: Path, gt_path: Path) -> tuple[int, dict]:
    gt_root = json.loads(gt_path.read_text(encoding="utf-8"))
    gt_map: dict[str, str] = gt_root["attributions"]
    valid_devices = set(gt_map.values())

    if not answer_path.exists() or not answer_path.is_file():
        return 0, {"error": f"Missing answer file: {answer_path}"}
    raw_text = answer_path.read_text(encoding="utf-8", errors="strict")
    if not raw_text.strip():
        return 0, {"error": "Empty answer file"}
    try:
        pred_root = json.loads(raw_text, object_pairs_hook=_strict_pairs_hook)
    except Exception as exc:
        return 0, {"error": f"Invalid JSON: {exc}"}

    if not isinstance(pred_root, dict) or set(pred_root.keys()) != {"attributions"}:
        return 0, {"error": "Top-level JSON must be an object with exact key 'attributions'"}
    pred_map = pred_root["attributions"]
    if not isinstance(pred_map, dict):
        return 0, {"error": "'attributions' must be a JSON object"}
    if set(pred_map.keys()) != set(gt_map.keys()):
        return 0, {"error": f"Query key mismatch: expected {sorted(gt_map.keys())}, got {sorted(pred_map.keys())}"}

    correct = 0
    per_query = {}
    for qid in sorted(gt_map.keys()):
        val = pred_map[qid]
        if not isinstance(val, str) or val not in valid_devices:
            return 0, {"error": f"{qid}: predicted device {val!r} must be one of {sorted(valid_devices)}"}
        hit = (val == gt_map[qid])
        if hit:
            correct += 1
        per_query[qid] = {"predicted": val, "correct": hit}

    passed = (correct == len(gt_map))
    return (1 if passed else 0), {
        "reward": 1 if passed else 0,
        "correct": correct,
        "total": len(gt_map),
        "accuracy": correct / len(gt_map),
        "per_query": per_query,
    }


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
