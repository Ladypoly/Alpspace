"""Do riders meet the ice? The test riders of slopelib know the snow and the bridges but no roofs; here every place they pass is looked up in the grown ice, a body's height over the board.
python tools/slopes/abyss_ride.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import black_abyss as ab
from slopelib import LEVELS, Rider

q = np.load(Path(__file__).resolve().parents[2] / "output/abyss/field.npz")
F, zz, uu, hh, cx, by = (q[k] for k in "F zz uu hh cx by".split())
st = zz[1] - zz[0]
R = Rider(ab.S)
runs = bad = 0
where = {}
for w in ab.WAYS:
    for lv in LEVELS:
        for side in np.arange(-6, 6.1, 1.5):
            got = R.go(w, lv, float(side))
            log = got[0]
            z = log[:, 3]
            m = (z > zz[0]) & (z < zz[-1])
            i = np.round((z - zz[0]) / st).astype(int).clip(0, len(zz) - 1)
            j = np.round((log[:, 1] - np.interp(z, zz, cx) - uu[0]) / st).astype(int).clip(0, len(uu) - 1)
            hit = np.zeros(len(log), bool)
            for up in (1.0, 1.9):
                k = np.round((log[:, 2] + up - np.interp(z, zz, by) - hh[0]) / st).astype(int).clip(0, len(hh) - 1)
                hit |= m & (F[i, j, k] > .3)
            runs += 1
            if hit.any():
                bad += 1
                key = (w, str(lv), int(z[hit][0] // 20 * 20))
                where.setdefault(key, []).append((float(side), int(hit.sum()), round(float(log[hit][0, 2] - np.ravel(ab.S.surface(log[hit][:1, 1], z[hit][:1]))[0]), 1)))
            if z.max() < ab.FINISH - 8:
                print("not at the finish:", w, lv, side, z.max())
print("rides", runs, "that touch the ice", bad)
for k, v in sorted(where.items(), key=lambda a: -len(a[1])):
    print(k, v)
