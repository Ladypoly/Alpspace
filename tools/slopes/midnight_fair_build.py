"""Builds Midnight Fair: tools/slope_build.py with what this mountain does its own way put in its place. No teeth on the skyline and no village at the finish (a big top), rails and lips of its own (lamps), red paint.
Every change names the line it stands for and stops the build if that line is gone.
blender -b --factory-startup --threads 4 --python tools/slopes/midnight_fair_build.py -- midnight_fair [--quick]"""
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


swap("    while z < END + 20:  # the skyline", "    while z < 0:  # the skyline")
swap('    if r["kind"] in ("cable", "steel") and not r["id"].startswith("flume"):', "    if False:")
swap("for s in (-1, 1):\n    for k in range(11):  # boards", "", 'say("props", sum(')
swap("ICE_TINT, PAINT = np.array([.24, .47, .62]), np.array([1.0, .16, .46])", "ICE_TINT, PAINT = np.array([.20, .42, .62]), np.array([.95, .09, .10])")
swap("ic, pa = vc.ice(x, z), vc.paint(x, z)", "ic, pa = vc.ice(x, z), vc.paint(x, z) * .85")
swap("def srgb(c):", "THUMB = None\n\n\ndef srgb(c):")
swap('export(f"{PRE}Props", [o for _, o in P_OBJ], "FACE")', 'P_OBJ and export(f"{PRE}Props", [o for _, o in P_OBJ], "FACE")')
swap('export(f"{PRE}Rocks", [o for _, o in R_OBJ])', 'R_OBJ and export(f"{PRE}Rocks", [o for _, o in R_OBJ])')
swap('export(f"{PRE}RocksFar", [o for _, o in RF_OBJ])', 'RF_OBJ and export(f"{PRE}RocksFar", [o for _, o in RF_OBJ])')
swap('say("trees", count, "of tries", tries)', 'for z, u, h in LANE_FIRS:\n    x = cx(z) + u; trees[chunk(z)].append((x, gy(x, z) - .30, z, h, int(rng.integers(0, 4)), rng.uniform(0, 180), 1.0, rng.uniform(.95, 1.1), True))\nsay("trees", count, "of tries", tries)')
swap("rng.uniform(.88, 1.08), abs(u) < wide + 14))", "rng.uniform(.88, 1.08), abs(u) < wide + 1))")  # the third plane of a fir only beside the run
if os.environ.get("FAIR_OUT"):  # a trial that leaves Assets alone; its .blend goes to FAIR_WORK
    swap('OUT, WORK = ROOT / next((a[6:] for a in ARGS if a.startswith("--out=")), "Assets/Alpspace/" + PRE), ROOT / CFG.get("work", "output/" + NAME)', 'OUT, WORK = [Path(__import__("os").environ[k]) for k in ("FAIR_OUT", "FAIR_WORK")]')
exec(compile(T, str(TOOLS / "slope_build.py"), "exec"), dict(__name__="__main__", __file__=str(TOOLS / "slope_build.py")))
