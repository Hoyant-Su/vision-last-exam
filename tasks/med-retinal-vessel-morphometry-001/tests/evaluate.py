#!/usr/bin/env python3
"""Offline deterministic binary {0, 1} grader for med-retinal-vessel-morphometry-001."""
import json, math, sys
from pathlib import Path

def strict_pairs_hook(pairs):
    out, seen = {}, set()
    for k, v in pairs:
        if not isinstance(k, str) or k != k.strip() or k in out or k.strip() in seen:
            raise ValueError(f"Invalid key: {k!r}")
        seen.add(k.strip()); out[k] = v
    return out

def write_out(reward, report, rp, rep):
    rp.parent.mkdir(parents=True, exist_ok=True); rep.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text(f"{reward}\n"); rep.write_text(json.dumps(report, indent=2) + "\n")

def main():
    ans_p = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace/answer.json")
    gt_p = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "gt.json"
    rp = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("/logs/verifier/reward.txt")
    rep = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("/logs/verifier/report.json")
    gt = json.loads(gt_p.read_text())["fundus"]
    if not ans_p.exists():
        write_out(0, {"reward": 0, "error": "Missing answer.json"}, rp, rep); return
    try:
        data = json.loads(ans_p.read_text(), object_pairs_hook=strict_pairs_hook)
    except Exception as e:
        write_out(0, {"reward": 0, "error": str(e)}, rp, rep); return
    if not isinstance(data, dict) or set(data.keys()) != {"fundus"}:
        write_out(0, {"reward": 0, "error": "Top-level key must be {'fundus'}"}, rp, rep); return
    preds = data["fundus"]
    if not isinstance(preds, dict) or set(preds.keys()) != set(gt.keys()):
        write_out(0, {"reward": 0, "error": "Fundus key mismatch"}, rp, rep); return
    passed, details = 0, {}
    for k in sorted(gt.keys()):
        item = preds[k]
        if not isinstance(item, dict) or set(item.keys()) != {"vessel_area_fraction", "superior_inferior_ratio"}:
            write_out(0, {"reward": 0, "error": f"Bad schema for {k}"}, rp, rep); return
        pf, pr = item["vessel_area_fraction"], item["superior_inferior_ratio"]
        if isinstance(pf, bool) or not isinstance(pf, (int, float)) or not math.isfinite(pf) or isinstance(pr, bool) or not isinstance(pr, (int, float)) or not math.isfinite(pr):
            write_out(0, {"reward": 0, "error": f"Invalid numeric type for {k}"}, rp, rep); return
        gf, gr = gt[k]["vessel_area_fraction"], gt[k]["superior_inferior_ratio"]
        ok = (abs(float(pf) - gf) <= 0.012) and (abs(float(pr) - gr) <= 0.15)
        if ok: passed += 1
        details[k] = {"pred": item, "gt": gt[k], "ok": ok}
    reward = 1 if passed == len(gt) else 0
    write_out(reward, {"reward": reward, "passed": passed, "total": len(gt), "details": details}, rp, rep)

if __name__ == "__main__":
    main()
