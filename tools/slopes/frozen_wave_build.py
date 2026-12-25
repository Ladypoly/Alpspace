"""Builds The Frozen Wave: tools/slope_build.py with what this mountain does its own way put in its place. No crags on the skyline (the waves are the skyline), no village at the finish (a harbour),
signal flags that flutter, sea ice for ice. Every change names the line it stands for and stops the build if that line is gone.
blender -b --factory-startup --python tools/slopes/frozen_wave_build.py -- frozen_wave [--quick]"""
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
swap("for s in (-1, 1):\n    for k in range(11):  # boards", "", 'for q in COURSE["lips"]:')
swap("ICE_TINT, PAINT = np.array([.24, .47, .62]), np.array([1.0, .16, .46])", "ICE_TINT, PAINT = np.array([.030, .125, .135]), np.array([.98, .27, .07])")
swap("ic, pa = vc.ice(x, z), vc.paint(x, z)", "ic, pa = vc.ice(x, z), vc.paint(x, z) * .72")
swap("np.all(np.abs(t - ICICLE) < .004, 1) * ICY", "np.all(np.abs(t - ICICLE) < .004, 1) * ICY + sum(np.all(np.abs(t - q) < .002, 1) * 1.0 for q in FLAGS)")
swap("RED, YEL, BLU, PNK, DRK, WHT =", "FLAGS = []\nRED, YEL, BLU, PNK, DRK, WHT =")
swap("        deep = vc.pit(x, z)\n", "        deep = vc.pit(x, z) * 0  # the holes are cut out clean: what is left at their edge is snow, not the dark of the hole\n")
swap("def srgb(c):", "THUMB = None\n\n\ndef srgb(c):")
if os.environ.get("WAVE_OUT"):  # a trial that leaves Assets alone
    swap('OUT, WORK = ROOT / "Assets/Alpspace" / PRE,', 'OUT, WORK = Path(__import__("os").environ["WAVE_OUT"]),')
sys.argv = [a for a in sys.argv]
exec(compile(T, str(TOOLS / "slope_build.py"), "exec"), dict(__name__="__main__", __file__=str(TOOLS / "slope_build.py")))
