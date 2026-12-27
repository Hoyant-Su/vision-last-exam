#!/usr/bin/env python3
"""Blind computational PRNU silicon-sensor fingerprint attribution solver for forensics-prnu-device-attribution-001.
Reads only /workspace/manifest.json and /workspace/images/*.png."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, uniform_filter
from PIL import Image

def extract_channel_residual(ch: np.ndarray) -> np.ndarray:
    W = ch - gaussian_filter(ch, sigma=1.0)
    W -= W.mean(axis=0, keepdims=True)
    W -= W.mean(axis=1, keepdims=True)
    lv = uniform_filter(W * W, size=5)
    return W / (lv + 16.0)

def prnu_rgb_fingerprint(paths: list[Path]) -> list[np.ndarray]:
    num = [0.0, 0.0, 0.0]
    den = [1.0, 1.0, 1.0]
    for p in paths:
        arr = np.asarray(Image.open(p).convert("RGB"), dtype=np.float64)
        for c in range(3):
            I = arr[..., c]
            W = extract_channel_residual(I)
            num[c] = num[c] + W * I
            den[c] = den[c] + I * I
    Ks = []
    for c in range(3):
        K = num[c] / den[c]
        K -= K.mean(axis=0, keepdims=True)
        K -= K.mean(axis=1, keepdims=True)
        Ks.append(K)
    return Ks

def pce_2d(a: np.ndarray, b: np.ndarray) -> float:
    a = a - a.mean()
    b = b - b.mean()
    a = a / (np.linalg.norm(a) + 1e-12)
    b = b / (np.linalg.norm(b) + 1e-12)
    cc = np.fft.irfft2(np.fft.rfft2(a) * np.conj(np.fft.rfft2(b)), s=a.shape)
    peak = cc[0, 0]
    mask = np.ones_like(cc, dtype=bool)
    mask[:6, :6] = mask[:6, -5:] = mask[-5:, :6] = mask[-5:, -5:] = False
    ne = float(np.mean(cc[mask] ** 2))
    return float(np.sign(peak) * (peak ** 2) / (ne + 1e-18))

def score_query_rgb(Ks: list[np.ndarray], q_path: Path) -> float:
    arr = np.asarray(Image.open(q_path).convert("RGB"), dtype=np.float64)
    # Luminance-weighted RGB PCE sum (G carries 2x Bayer photosites on RGGB CMOS)
    weights = (0.299, 0.587, 0.114)
    total = 0.0
    for c in range(3):
        I = arr[..., c]
        W = extract_channel_residual(I)
        total += weights[c] * pce_2d(Ks[c], W * I)
    return total

def main():
    ws = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/workspace")
    manifest = json.loads((ws / "manifest.json").read_text(encoding="utf-8"))
    ref_Ks = {
        dev_id: prnu_rgb_fingerprint([ws / rel for rel in rels])
        for dev_id, rels in manifest["reference_devices"].items()
    }
    preds = {}
    for qid, rel in sorted(manifest["queries"].items()):
        q_path = ws / rel
        scores = {dev_id: score_query_rgb(Ks, q_path) for dev_id, Ks in ref_Ks.items()}
        preds[qid] = max(scores, key=scores.get)
    (ws / "answer.json").write_text(json.dumps({"attributions": preds}, indent=2) + "\n", encoding="utf-8")

if __name__ == "__main__":
    main()
