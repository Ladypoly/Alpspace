"""Test rides down The Frozen Wave for Unity to replay: output/long_wave/rides/<line>_<level>_<side>.csv (t, x, y, z, speed, state) and rides.json with what happened on each."""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import numpy as np
import slopelib as L
import frozen_wave as c

out = ROOT / "output/long_wave/rides"
out.mkdir(parents=True, exist_ok=True)
R, rows = L.Rider(c.S), []
for w in c.S.WAYS:
    for lv in L.LEVELS:
        for side in (0.0, -3.5, 3.5):
            log, ev, end, t = R.go(w, lv, side)
            name = f"{w}_{lv}_{side:+.1f}"
            np.savetxt(out / (name + ".csv"), log[:, :6], fmt="%.3f", delimiter=",")
            n = lambda k: int((ev[:, 0] == k).sum())
            big = max([tuple(e) for e in ev if e[0] == 1], key=lambda e: e[5], default=None)
            rows.append(dict(name=name, end=int(end), time=round(float(t), 1), top=round(float(log[:, 4].max() * 3.6)), walls=n(2), stops=n(5), crack=n(6), jumps=n(1), rails=n(4), air=round(big[5], 1) if big else 0, off=round(big[1]) if big else 0, to=round(big[3]) if big else 0, hard=round(max([e[6] for e in ev if e[0] == 1], default=0), 1)))
            print(*rows[-1].values())
json.dump(rows, open(out / "rides.json", "w"))
