#!/usr/bin/env python3
"""Boundary and robustness unit tests for bio-mouse-stpt-nissl-001 verifier."""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

TESTS_DIR = Path(__file__).resolve().parent
EVAL_PY = TESTS_DIR / "evaluate.py"
GT_PATH = TESTS_DIR / "gt.json"


def run_eval(pred_text):
    with tempfile.TemporaryDirectory() as td:
        t = Path(td)
        p = t / "pred.json"
        if pred_text is not None:
            p.write_text(pred_text, encoding="utf-8")
        r = t / "reward.txt"
        rep = t / "report.json"
        proc = subprocess.run(
            [sys.executable, str(EVAL_PY), "--gt", str(GT_PATH), "--pred", str(p), "--reward", str(r), "--report", str(rep)],
            capture_output=True, text=True, check=False,
        )
        assert proc.returncode == 0, f"Verifier crashed: {proc.returncode} {proc.stderr}"
        return int(r.read_text().strip()), json.loads(rep.read_text())


def main():
    gt = json.loads(GT_PATH.read_text())
    base = {"matches": {k: {"parent": v["parent"], "center_x": v["center_x"], "center_y": v["center_y"], "rotation_deg": v["rotation_deg"]} for k, v in gt["matches"].items()}}

    # 1. Exact GT -> 1
    rew, _ = run_eval(json.dumps(base))
    assert rew == 1, f"Exact GT failed: {rew}"

    # 2. Exact inclusive boundary (pos=18.0, rot=12.0 with wraparound) -> 1
    b2 = json.loads(json.dumps(base))
    first_k = sorted(b2["matches"])[0]
    b2["matches"][first_k]["center_x"] = round(b2["matches"][first_k]["center_x"] + 18.0, 6)
    b2["matches"][first_k]["rotation_deg"] = round((b2["matches"][first_k]["rotation_deg"] - 12.0) % 360.0, 6)
    rew, _ = run_eval(json.dumps(b2))
    assert rew == 1, f"Exact inclusive boundary failed: {rew}"

    # 3. Slightly outside pos boundary (18.0001) -> 0
    b3 = json.loads(json.dumps(base))
    b3["matches"][first_k]["center_x"] = round(b3["matches"][first_k]["center_x"] + 18.0001, 6)
    rew, _ = run_eval(json.dumps(b3))
    assert rew == 0, f"Over-pos boundary should be 0, got {rew}"

    # 4. Slightly outside rot boundary (12.0001) -> 0
    b4 = json.loads(json.dumps(base))
    b4["matches"][first_k]["rotation_deg"] = round((b4["matches"][first_k]["rotation_deg"] + 12.0001) % 360.0, 6)
    rew, _ = run_eval(json.dumps(b4))
    assert rew == 0, f"Over-rot boundary should be 0, got {rew}"

    # 5. Non-bijection (duplicate parent) -> 0
    b5 = json.loads(json.dumps(base))
    ks = sorted(b5["matches"])
    b5["matches"][ks[1]]["parent"] = b5["matches"][ks[0]]["parent"]
    rew, _ = run_eval(json.dumps(b5))
    assert rew == 0, f"Non-bijection should be 0, got {rew}"

    # 6. Malformed / missing / empty / NaN / duplicate key / whitespace key -> all exit 0 with reward 0
    bad_cases = [
        None,
        "",
        "{bad json",
        '{"matches": {}, "matches": {}}',
        '{"matches": {}, " matches ": {}}',
        json.dumps(base).replace(str(base["matches"][first_k]["center_x"]), "NaN", 1),
        json.dumps(base).replace(str(base["matches"][first_k]["center_x"]), "Infinity", 1),
    ]
    for bc in bad_cases:
        rew, _ = run_eval(bc)
        assert rew == 0, f"Bad case should be 0: {bc!r}"

    print("ALL VERIFIER BOUNDARY TESTS PASSED:", "bio-mouse-stpt-nissl-001")


if __name__ == "__main__":
    main()
