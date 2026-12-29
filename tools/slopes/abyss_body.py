"""Do riders run into the body of the ice as the game has it (output/abyss/solid.npz, thinned out from the grown ice)? Every step of every test rider as a short line at the height of the knees and of the chest.
python tools/slopes/abyss_body.py"""
import sys
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import black_abyss as ab
from slopelib import LEVELS, Rider

q = np.load(Path(__file__).resolve().parents[2] / "output/abyss/solid.npz")
A = q["V"].astype(float)[q["T"]]
lo, hi, CELL = A.min(1), A.max(1), 3.0
n = int(ab.Z1 / CELL) + 40
bins = [[] for _ in range(n)]
for k, (a, b) in enumerate(zip((lo[:, 2] / CELL).astype(int), (hi[:, 2] / CELL).astype(int))):
    for i in range(max(a, 0), min(b, n - 1) + 1):
        bins[i].append(k)
start = np.r_[0, np.cumsum([len(b) for b in bins])]
flat = np.array([k for b in bins for k in b])


@njit(cache=True)
def meets(P, A, lo, hi, start, flat, up):
    out = np.zeros(len(P), np.bool_)
    for i in range(len(P) - 1):
        a, b = P[i].copy(), P[i + 1].copy()
        a[1] += up
        b[1] += up
        d = b - a
        for c in range(max(int(a[2] / 3.0), 0), min(int(b[2] / 3.0), len(start) - 2) + 1):
            for m in flat[start[c]:start[c + 1]]:
                if (np.maximum(a, b) < lo[m]).any() or (np.minimum(a, b) > hi[m]).any():
                    continue
                e, f, s = A[m, 1] - A[m, 0], A[m, 2] - A[m, 0], a - A[m, 0]
                h = np.cross(d, f)
                det = (e * h).sum()
                if abs(det) < 1e-9:
                    continue
                g = np.cross(s, e)
                u, v, t = (s * h).sum() / det, (d * g).sum() / det, (f * g).sum() / det
                if u >= 0 and v >= 0 and u + v <= 1 and 0 <= t <= 1:
                    out[i] = True
    return out


R, where, rides = Rider(ab.S), {}, 0
for w in ab.WAYS:
    for lv in LEVELS:
        for side in np.arange(-6, 6.1, 1.5):
            L = R.go(w, lv, float(side))[0]
            P = np.ascontiguousarray(L[:, 1:4])
            rides += 1
            for up in (.7, 1.5):
                for i in np.flatnonzero(meets(P, A, lo, hi, start, flat, up))[:1]:
                    where.setdefault((int(P[i, 2] // 10 * 10), w), []).append((str(lv), float(side), up, round(float(P[i, 0] - ab.S.centre(P[i, 2])), 1), round(float(P[i, 1] - np.ravel(ab.S.surface(P[i:i + 1, 0], P[i:i + 1, 2]))[0]), 1)))
print("rides", rides, "triangles", len(A))
for k, v in sorted(where.items()):
    print(*k, "|", len(v), v[:4])
