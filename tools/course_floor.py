"""How far the floor of each run really reaches: from the usual line outwards until the snow has risen five metres, dropped six, or ends. Written into course.json as "floor", one [left, right] per point of the line, never more than 20 m past what counted as course before.
The page takes it together with halfWidth and the ways (sidesOf in page/src/run.ts), so nobody who still rides on the floor of the run hears OFF THE TRACK. Free rides have no sides and no floor.
python tools/course_floor.py City Rails ...   needs output/acts/<map>.npz (tools/act_scan.py) and output/tracks/raw_<map>.json (the sides without the floor: node output/tracks/sides.mts <map>)"""
import json
import sys
from pathlib import Path

import numpy as np

R = Path(__file__).resolve().parents[1]
UP, DOWN, CAP = 5.0, 6.0, 20.0
for m in sys.argv[1:]:
    f = R / f"Assets/Alpspace/{m}/course.json"
    c = json.loads(f.read_text(encoding="utf-8"))
    d, sides = np.load(R / f"output/acts/{m}.npz"), json.loads((R / f"output/tracks/raw_{m}.json").read_text())
    X, out = d["x"], []
    for (x, y, z), (lo, hi) in zip(c["line"], sides):
        g = d["ground"][int(np.argmin(abs(d["z"] - z)))]
        j0, ends = int(np.argmin(abs(X - x))), []
        base = g[j0] if np.isfinite(g[j0]) else y
        for s in (-1, 1):
            j = j0
            while 0 <= j + s < len(X) and np.isfinite(g[j + s]) and -DOWN < g[j + s] - base < UP:
                j += s
            ends.append(float(X[j]))
        out.append([round(max(min(lo, ends[0]), lo - CAP), 1), round(min(max(hi, ends[1]), hi + CAP), 1)])
    c["floor"] = out
    f.write_text(json.dumps(c), encoding="utf-8", newline="")
    print(m, "sides wider by", round(float(np.mean([b - a - (h - l) for (a, b), (l, h) in zip(out, sides)])), 1), "m on average")
