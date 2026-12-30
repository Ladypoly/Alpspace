"""Builds Dragon's Rest: tools/slope_build.py with what this mountain does its own way put in its place: no chalets, boards or lamp strings at the finish (its own village stands there), ice as dark as the evening,
red flags. Every change names the line it stands for and stops the build if that line is gone.
blender -b --factory-startup --python tools/slopes/dragon_rest_build.py -- dragon_rest [--quick]"""
import os
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
T = (TOOLS / "slope_build.py").read_text(encoding="utf-8")


def swap(a, b, until=None):
    global T
    if T.count(a) != 1:
        raise SystemExit(f"slope_build.py has changed, look at: {a!r} ({T.count(a)} times)")
    i = T.index(a)
    j = T.index(until, i) if until else i + len(a)
    T = T[:i] + b + T[j:]


swap("# the finish: chalets round a snow arena", "", 'for q in COURSE["lips"]:')
swap("ICE_TINT, PAINT = np.array([.24, .47, .62]), np.array([1.0, .16, .46])", "ICE_TINT, PAINT = np.array([.055, .150, .200]), np.array([1.0, .42, .05])")
swap("ic, pa = vc.ice(x, z), vc.paint(x, z)", "ic, pa = vc.ice(x, z), vc.paint(x, z) * .60")
swap("np.all(np.abs(t - ICICLE) < .004, 1) * ICY", "np.all(np.abs(t - ICICLE) < .004, 1) * ICY + sum(np.all(np.abs(t - q) < .002, 1) * 1.0 for q in FLAGS)")
swap("RED, YEL, BLU, PNK, DRK, WHT = (.92, .16, .10), (1.0, .72, .10), (.10, .58, .95), (1.0, .22, .55),", "FLAGS = []\nRED, YEL, BLU, PNK, DRK, WHT = (.92, .16, .10), (1.0, .72, .10), (.10, .58, .95), (.66, .05, .045),")
swap('g.poly(w4, "steel", PNK, (0, 1, 0))', 'g.poly(w4, "snow", PNK, (0, 1, 0))')
swap('[.07, .06, .045], 6, "steel", WHT)', '[.09, .07, .05], 6, "beam", (.9, .8, .7))')
# rocks on the rim: no two alike in a row, each stretched and turned its own way (dice of their own, so nothing else moves)
swap('for sgn in (-1, 1):\n    z = 60.0\n', 'OWN = np.random.default_rng(29)\nSIDE_ = -1  # which way they turn: their flat back never looks up the run\nKINDS = ["cliff_a", "cliff_b", "cliff_c", "spire", "tower"]\ndef another(skip=()):\n    n = [q for q in KINDS[:] if q not in skip and q != another.last][OWN.integers(0, 4 - len(skip))]\n    another.last = n\n    return n\nanother.last = ""\nfor sgn in (-1, 1):\n    z = 60.0\n')
swap('put_rock(("cliff_a", "cliff_b", "cliff_c")[rng.integers(0, 3)], x, ground(x - sgn * 5, last(z)) - .8, last(z), float(vc.yaw(z)) - sgn * 90 + rng.uniform(-20, 20), (k * 1.15, k, k), hard=False, plain=True)',
     'rng.integers(0, 3), put_rock(another(("tower",)), x, ground(x - sgn * 5, last(z)) - 2.5, last(z), float(vc.yaw(z)) - sgn * 90 + SIDE_ * sgn * (abs(rng.uniform(-20, 20)) * 1.9 - 6), (k * OWN.uniform(.75, 1.55), k * OWN.uniform(.62, 1.3), k * OWN.uniform(.8, 1.3)), hard=False, plain=True)')
swap('put_rock(("cliff_b", "cliff_a", "spire", "cliff_b")[rng.integers(0, 4)], x, ground(x, last(z)) - 6, last(z), float(vc.yaw(z)) - sgn * 90 + rng.uniform(-35, 35), (k, k * rng.uniform(.9, 1.35), k), hard=False, plain=True)',
     'rng.integers(0, 4), put_rock(another(), x, ground(x, last(z)) - 9, last(z), float(vc.yaw(z)) - sgn * 90 + SIDE_ * sgn * (abs(rng.uniform(-35, 35)) * 1.5 - 8), (k * OWN.uniform(.7, 1.5), k * rng.uniform(.9, 1.35) * OWN.uniform(.6, 1.35), k * OWN.uniform(.8, 1.25)), hard=False, plain=True)')
swap('export(f"{PRE}Props", [o for _, o in P_OBJ], "FACE")', '''for i_, o_ in P_OBJ:  # the ground has taken over the snow against the piers; the light of all other faces stays where it was
    out_ = {k for c_, a_, b_, *_ in globals().get("PIER_SNOW", []) if c_ == i_ for k in range(a_, b_)}
    if out_:
        bm = bmesh.new()
        bm.from_mesh(o_.data)
        bm.faces.ensure_lookup_table()
        bmesh.ops.delete(bm, geom=[bm.faces[k] for k in out_], context="FACES")
        bm.to_mesh(o_.data)
        bm.free()
        say(o_.name, "without the snow against its piers:", len(out_), "faces")
export(f"{PRE}Props", [o for _, o in P_OBJ], "FACE")''')
if os.environ.get("DRAGON_OUT"):  # a trial that leaves Assets alone
    sys.argv.append("--out=" + os.environ["DRAGON_OUT"])
exec(compile(T, str(TOOLS / "slope_build.py"), "exec"), dict(__name__="__main__", __file__=str(TOOLS / "slope_build.py")))
