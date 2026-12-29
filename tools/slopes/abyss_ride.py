"""Do riders meet the ice? The test riders of slopelib know the snow and the bridges but no roofs; here every place they pass is looked up in the grown ice, a body's height over the board.
python tools/slopes/abyss_ride.py [abc]"""
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import black_abyss as ab
from slopelib import LEVELS, Rider

FIELDS = Path(os.environ.get("ABYSS_FIELDS", Path(__file__).resolve().parents[2] / "output/abyss"))
BL = [b for b in "abc" if b in "".join(sys.argv[1:]) or len(sys.argv) < 2]  # which blocks of the mountain
G = [{k: q[k] for k in "F zz uu hh cx by".split()} for q in (np.load(FIELDS / f"field_{b}.npz") for b in BL)]


def meets(z, x, y):
    out = np.zeros(len(z), bool)
    for g in G:
        zz, uu, hh = g["zz"], g["uu"], g["hh"]
        st = zz[1] - zz[0]
        m = (z > zz[0]) & (z < zz[-1])
        i = np.round((z - zz[0]) / st).astype(int).clip(0, len(zz) - 1)
        j = np.round((x - np.interp(z, zz, g["cx"]) - uu[0]) / st).astype(int).clip(0, len(uu) - 1)
        for up in (1.0, 1.9):
            k = np.round((y + up - np.interp(z, zz, g["by"]) - hh[0]) / st).astype(int)
            out |= m & (k >= 0) & (k < len(hh)) & (g["F"][i, j, k.clip(0, len(hh) - 1)] > .3)
    return out


R = Rider(ab.S)
runs = bad = 0
where = {}
for w in ab.WAYS:
    for lv in LEVELS:
        for side in np.arange(-6, 6.1, 1.5):
            got = R.go(w, lv, float(side))
            log = got[0]
            z = log[:, 3]
            hit = meets(z, log[:, 1], log[:, 2])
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
