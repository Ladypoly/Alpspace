"""The test riders and checks of tools/slopes/slopelib.py on the Village Run, whose snow is made by tools/village_course.py.
python tools/village_ride.py [--old <file>] [--from z] [--to z]      only faults between those two are listed; --old: another course file, to compare"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/slopes"))
sys.path.insert(0, str(ROOT / "tools"))
import slopelib as sl  # noqa: E402

ARG = sys.argv[1:]
opt = lambda k, d: type(d)(ARG[ARG.index(k) + 1]) if k in ARG else d


def load(path):
    spec = importlib.util.spec_from_file_location("vc_ride", path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


class Village(sl.Slope):
    def __init__(self, vc):
        self.vc, self.id, self.GRAVITY, self.HAZE = vc, "village", 9.8, 420.0
        self.Z0, self.Z1, self.START, self.FINISH = vc.Z0, vc.Z1, vc.START, vc.FINISH
        self.WAYS, self.STEPS, self.TOWERS, self.GATES, self.floor_w = vc.WAYS, vc.STEPS, vc.TOWERS, vc.GATES, vc.floor_w
        self.CRACKS, self.CEILINGS, self.roads = [], [], vc.CUTS
        self.FORKS = [dict(name=i["id"], z=i["a"] + 26, marks=[(i["a"] + 62, i["hi"] * 28.0, 9.0 if i["a"] > 2000 else 6.6), (i["a"] + 62, -i["hi"] * 24.0, 8.0 if i["a"] > 2000 else 3.0)]) for i in vc.ISLANDS] + [dict(name=c["id"], z=c["z0"] + 6, marks=[(c["z0"] + 26, float(c["u"](c["z0"] + 26)), 6.0)]) for c in vc.CUTS]
        self.DECKS = getattr(vc, "DECKS", [])
        for d in self.DECKS:
            (za, ua, a), (zb, ub, b) = d["path"][0], d["path"][-1]
            ya, yb = (float(vc.terrain(vc.centre(z) + u, z)) + e for z, u, e in ((za, ua, a), (zb, ub, b)))
            d["y"] = lambda z, ya=ya, yb=yb, za=za, zb=zb: ya + (yb - ya) * (np.asarray(z, float) - za) / (zb - za)
            d["under"] = [k for k in vc.WAYS if abs(float(vc.way(k)((za * .75 + zb * .25))) - float(d["u"](za * .75 + zb * .25))) > d["w"] + 3]
        self._grid = None

    def centre(self, z): return self.vc.centre(z)
    def base(self, z): return self.vc.base(z)
    def rim(self, x, z): return self.vc.terrain(x, z)
    def terrain(self, x, z): return self.vc.terrain(x, z)
    def ice(self, x, z): return self.vc.ice(x, z)
    def rails(self): return self.vc.rails()
    def way(self, k): return self.vc.way(k)
    def lip(self, s, u): return self.vc.step_lip(s, u)

    def lips(self):
        return [(float(self.lip(s, v)) - .4, v, s) for s in self.STEPS for v in (s["a"] + 2.0, (s["a"] + s["b"]) / 2, s["b"] - 2.0)]


if __name__ == "__main__":
    vc = load(opt("--old", str(ROOT / "tools/village_course.py")))
    lo, hi = opt("--from", 0.0), opt("--to", 1e9)
    s = Village(vc)
    r = sl.check(s)
    import re
    place = lambda t: [float(q) for q in re.findall(r"z ?(-?\d+)", t)]
    n = 0
    for b in r["bad"]:
        z = place(b)
        if z and not any(lo <= q <= hi for q in z):
            continue
        n += 1
        print("FAIL", b[:400])
    print(n, "FAILS")
    for k in ("drop", "length", "medals", "splits", "apart", "height_between", "stuck", "seen", "blind", "rails", "view"):
        print(k, r.get(k))
    for w, row in r["ways"].items():
        print(w, json.dumps(row, default=float))
