"""Builds Moon Drop: tools/slope_build.py with what this mountain does its own way put in its place. Its sheet is twice as high: the alpine half above, what was made for the moon below (strips with numbers under 0).
Every change names the line it stands for and stops the build if that line is gone.
blender -b --factory-startup --python tools/slopes/moon_drop_build.py -- moon_drop [--quick]        MOON_OUT=<folder>: a trial that leaves Assets alone"""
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


sys.path.insert(0, str(TOOLS))
import meshkit  # noqa: E402
meshkit.STRIP.update(crate=-3, foil=-4, machine=-5, conc=-6, inner=-7, hull=-8)
swap("    while z < END + 20:  # the skyline", "    while z < 0:  # the skyline")
swap("for s in (-1, 1):\n    for k in range(11):  # boards", "", 'say("props", sum(')
swap("uv.data[li].uv = q[len(q) - 1 - j]", "uv.data[li].uv = (q[len(q) - 1 - j][0], .5 + .5 * q[len(q) - 1 - j][1])")
swap("ICE_TINT, PAINT = np.array([.24, .47, .62]), np.array([1.0, .16, .46])", "ICE_TINT, PAINT = np.array([.10, .30, .40]), np.array([.95, .20, .06])")
swap("ic, pa = vc.ice(x, z), vc.paint(x, z)", "ic, pa = vc.ice(x, z), vc.paint(x, z) * .75")
swap("        deep = vc.pit(x, z)\n", "        deep = vc.pit(x, z) * 0\n")
if os.environ.get("MOON_OUT"):
    swap('OUT, WORK = ROOT / "Assets/Alpspace" / PRE,', 'OUT, WORK = Path(__import__("os").environ["MOON_OUT"]),')
exec(compile(T, str(TOOLS / "slope_build.py"), "exec"), dict(__name__="__main__", __file__=str(TOOLS / "slope_build.py")))
