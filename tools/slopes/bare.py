"""Ground without snow -> Assets/Alpspace/Ride/bare.json: it brakes a board and strikes sparks from it (page/src/bare.ts, tools/RideGraph.cs).
Race tracks: from the colours tools/BareScan.cs wrote to output/bare. First Thaw: from its own maps (output/first_thaw/maps.npz).
Each mountain: cell (m) and boxes [z, x, how many z, how many x, kind, height or nothing], in cells and straight metres. Kinds: 1 grass and earth, 2 stone, 3 planks, glass and bone."""
import glob, json, sys
from pathlib import Path
import numpy as np
from scipy import ndimage as ni
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/slopes")]
# what counts on which track: colour rule, the colliders it may lie on, the stretch of the track, kind
# On every mountain: whatever is built and not covered (planks, roofs, wagons, glass) and rock that shows through the snow
EVERY = [("dark", "Terrain", 60, 9999, 2), ("dark", "Solid", 60, 9999, 3), ("warm", "Solid", 60, 9999, 3)]
RULES = dict(village=("Village", EVERY), ember=("Ember", EVERY), city=("City", EVERY + [("blue", "Solid", 876, 946, 3), ("blue", "Solid", 1012, 1042, 3)]), rails=("Rails", EVERY),
             wave=("Wave", EVERY), abyss=("Abyss", EVERY), fair=("Fair", EVERY), dragon=("Dragon", EVERY), moon=("Moon", EVERY))

def boxes(kind, z0, x0, high=None):
    """runs of equal cells, grown over as many rows as they reach"""
    out, k = [], kind.copy()
    for z, x in zip(*np.nonzero(kind)):
        q = k[z, x]
        if not q: continue
        same = lambda zz, xx: k[zz, xx] == q and (high is None or abs(high[zz, xx] - high[z, x]) < 1.5)
        w = h = 1
        while x + w < k.shape[1] and same(z, x + w): w += 1
        while z + h < k.shape[0] and all(same(z + h, x + i) for i in range(w)): h += 1
        out.append([int(z + z0), int(x + x0), h, w, int(q)] + ([] if high is None else [round(float(high[z:z + h, x:x + w].mean()), 1)])); k[z:z + h, x:x + w] = 0
    return out

def track(name, rules):
    cells = {}
    for f in sorted(glob.glob(str(ROOT / f"output/bare/c_{name}_*.txt"))):
        for l in open(f):
            p = l.split(); cells.setdefault((round(float(p[1]) - .5) // 2, int(np.floor(float(p[0]) / 2))), []).append((float(p[2]), p[3], np.array([list(map(int, q.split(","))) for q in p[4:9]], float)))
    white = np.median([v[0][2][0] for v in cells.values()], 0); snow, tint = white.mean(), max(0, white[0] - white[2]); Z = max(k[0] for k in cells) + 1; X0 = min(k[1] for k in cells); X = max(k[1] for k in cells) - X0 + 1
    kind, high = np.zeros((Z, X), int), np.zeros((Z, X))
    for rule, on, z0, z1, what in rules:
        G = np.zeros((Z, X), bool)
        for (z, x), seen in cells.items():
            if not z0 <= z * 2 <= z1: continue
            for y, who, c in seen:
                r, _, b = c.T; l = c.mean(1)
                q = (l < snow * .60) & (abs(r - b) < 25) if rule == "dark" else (r - b > tint + 26) & (l < snow * (.85 + .2 * ((r - b) > tint + 45))) if rule == "warm" else (b - r > 12) & (l < snow * .82)
                if who.startswith(on) and q.sum() >= 3: G[z, x - X0] = True; high[z, x - X0] = y
        full = ni.binary_closing(np.pad(G, 2), np.ones((3, 3)))[2:-2, 2:-2]; lab, n = ni.label(full, np.ones((3, 3)))  # small gaps under masts and ropes close, crumbs go
        keep = np.isin(lab, [i for i in range(1, n + 1) if (lab == i).sum() >= 4]); near = ni.distance_transform_edt(~G, return_indices=True)[1]
        high = np.where(keep & ~G, high[near[0], near[1]], high); kind[keep] = what
    return dict(cell=2, boxes=boxes(kind, 0, X0, high)), kind

def thaw(cell=6):
    from first_thaw import CELL, LAKE, NX, NZ, OUT, X0, Z0, load, sample
    m, h = np.load(OUT / "maps.npz"), load()["h"]; snow, rock = m["snow"], m["rock"]; H, W = snow.shape; tx, tz = CELL * (NX - 1) / W, CELL * (NZ - 1) / H
    xs, zs = np.arange(-126, 126), np.arange(0, 800); size = (cell / tz, cell / tx)
    S, R = (ni.uniform_filter(a.astype(np.float32), size=[max(1, round(s)) for s in size]) for a in (snow, rock))
    X, Z = np.meshgrid((xs + .5) * cell, (zs + .5) * cell); at = lambda a: ni.map_coordinates(a, [(Z - Z0) / tz - .5, (X - X0) / tx - .5], order=1, mode="nearest")
    y = sample(h, X, Z); s, r = at(S), at(R); kind = np.where((s < .42) & (y > LAKE - .3), np.where(r > .5, 2, 1), 0)
    kind = np.where(ni.uniform_filter((kind > 0).astype(float), 3) > .34, kind, 0)  # lone cells go
    return dict(cell=cell, boxes=boxes(kind, 0, int(xs[0]))), kind

if __name__ == "__main__":
    out = {}
    for key, (name, rules) in RULES.items(): out[key], k = track(name, rules); print(key, len(out[key]["boxes"]), "boxes", int((k > 0).sum() * 4), "m2")
    out["thaw"], k = thaw(); print("thaw", len(out["thaw"]["boxes"]), "boxes; earth", round((k == 1).mean(), 3), "stone", round((k == 2).mean(), 3), "above 3000 m:", round((k[:500] > 0).mean(), 3), "below:", round((k[500:] > 0).mean(), 3))
    from PIL import Image; (ROOT / "output/bare").mkdir(exist_ok=True); Image.fromarray(np.array([[230, 235, 245], [90, 130, 60], [90, 85, 90], [150, 110, 70]], np.uint8)[np.flipud(k)]).save(ROOT / "output/bare/thaw.png")
    p = ROOT / "Assets/Alpspace/Ride/bare.json"; p.write_text(json.dumps(out, separators=(",", ":")) + "\n"); print(p.stat().st_size, "bytes")
