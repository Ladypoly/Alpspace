"""Black Abyss is grown in three blocks, each a field of its own, with their seams in open country where only snow lies. Which block a script works on is its first word: a, b or c.
a: the first glacier; b: ice towers, stranded bergs and the round well, under the open sky; c: the second glacier and the last leap."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/abyss"
FIELDS = Path(os.environ.get("ABYSS_FIELDS", OUT))  # the fields are big: they may lie on another disk
NAMES = "abc"
SPAN = dict(a=(44.0, 1352.0), b=(1352.0, 2672.0), c=(2672.0, 4656.0))  # from, to
GLACIER = dict(a=(322.0, 1292.0), b=(9e9, -9e9), c=(2708.0, 4392.0))  # where a wall of ice stands, and where that glacier ends
BLOCK = next((a for a in sys.argv[1:] if a in NAMES and len(a) == 1), "a")
WANT = dict(a=112, b=52, c=150)  # thousand triangles
ZB, CH, N = -80, 100, 49
of = lambda name: OUT / f"{name}_{BLOCK}.npz"
field = lambda b=BLOCK: FIELDS / f"field_{b}.npz"
in_glacier = lambda z, room=0.0: any(f - room < z < b + room for f, b in GLACIER.values())



def to_sun(z):
    """The way to the sun as the straight mountain has it at z: the turns (bend.json) come last and turn everything round, the real sun stays where it is."""
    import json
    import numpy as np
    global _YAW
    if "_YAW" not in globals():
        sys.path.insert(0, str(ROOT / "tools"))
        import bend
        import black_abyss as ab
        f = ROOT / "output/long_abyss/bend.json"
        b = bend.Bend(json.loads(f.read_text())["turns"], ()) if f.exists() else bend.load(str(ROOT / "Assets/Alpspace/Abyss"))
        q = np.arange(0.0, ab.S.Z1 if hasattr(ab.S, "Z1") else 4820.0, 5.0)
        _YAW = q, np.radians(np.ravel(b.yaw(np.ravel(ab.S.centre(q)), q)))
    y = np.interp(z, *_YAW)
    return np.stack([-.5505 * np.cos(y) - .7206 * np.sin(y), .4204 + 0 * y, -.5505 * np.sin(y) + .7206 * np.cos(y)], -1)


def whole(*names):
    """The three fields end to end, for whoever needs to look things up along the whole mountain."""
    import numpy as np
    rows = {k: [] for k in names}
    for b in NAMES:
        with np.load(field(b)) as f:
            for k in names:
                a = f[k]
                rows[k].append(a if k in ("uu", "hh") or b == NAMES[-1] else a[:-1])  # the row on a seam belongs to the lower block
    return {k: r[0] if k in ("uu", "hh") else np.concatenate(r) for k, r in rows.items()}
