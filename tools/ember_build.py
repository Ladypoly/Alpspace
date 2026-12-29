"""Builds the long Ember Bowl with slope_build.py's own code, into a folder of its own until it is taken over.
blender -b --factory-startup --python tools/ember_build.py -- ember [--draft] : --draft writes to output/long_ember/root/Assets/Alpspace/Ember and takes the draft course and dress."""
import importlib
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
DRAFT = "--draft" in sys.argv
sys.path[:0] = [str(TOOLS), str(TOOLS / "slopes")]
if DRAFT:
    sys.modules["ember_bowl"] = importlib.import_module("ember_long")
code = (TOOLS / "slope_build.py").read_text(encoding="utf-8")


def swap(old, new, n=1):
    global code
    assert code.count(old) == n, (old, code.count(old))
    code = code.replace(old, new)


swap('dress="ember_dress.py", back=-80.0, pieces=24, trees=420', f'dress="{"ember_long_dress.py" if DRAFT else "ember_dress.py"}", back=-80.0, pieces=47, trees=700')
swap("clear=1900, sunny=(.60, .33, .27)", "clear=4260, sunny=(.60, .33, .27)")
# rocks nobody comes near are the light version made for far away; the bigger one is, the further off
swap('((rocks, "_far" if plain else ""), (farrocks, "_dist"))', '((rocks, "_far" if plain or beside(x, z) > 44 + 24 * float(np.mean(k)) else ""), (farrocks, "_dist"))')
swap(".15, 0, .45 * k[1]", ".15, 0, .85 * k[1]")  # a flat stone on steep ground may sink further: its open foot must not show
swap("def put_rock(name,", '''from slopelib import np as _np
beside = lambda x, z: min(abs(x - float(vc.centre(z)) - float(f(z))) for f in LINES)
LINES = [(lambda a: lambda z: _np.interp(z, a[:, 2], a[:, 0] - vc.centre(a[:, 2])))(_np.array(p, float)) for p in vc.course()["ways"].values()]


def put_rock(name,''')
if DRAFT:
    code, n = re.subn(r"\nOUT, WORK = .*", '\nOUT, WORK = ROOT / "output/long_ember/root/Assets/Alpspace/Ember", ROOT / "output/long_ember"', code)
    assert n == 1
swap("mod.ratio = .28 if QUICK else .135", "mod.ratio = .28 if QUICK else .112")  # twice as long, so a little coarser: the ridden middle keeps its share through the weights
swap("ThreadPoolExecutor(8)", "ThreadPoolExecutor(3)")
# pictures of the snow: fine where there is ice, paint or a stage, half as fine elsewhere
swap("def terrain_colour(i):\n    n = SIZE\n", "def terrain_colour(i):\n    n = SIZE if i in FINE else SIZE // 2\n")
swap("ICE_TINT, PAINT =", "FINE = {chunk(z) for a, b in ((-60, 420), (640, 860), (1330, 1610), (2130, 2270), (2560, 2660), (2850, 3080), (3240, 3690), (4080, 4180), (4400, 4620)) for z in range(a, b, 50)}\nICE_TINT, PAINT =")
# the rocks as they stand far off: a sixth fewer faces, as the bends show nine sections of them at once from the Glacier
swap('export(f"{PRE}RocksFar", [o for _, o in RF_OBJ])\n', '''for _, o in RF_OBJ:
    if len(o.data.polygons) > 900:
        only(o)
        mod = o.modifiers.new("d", "DECIMATE")
        mod.ratio, mod.use_collapse_triangulate = .83, True
        bpy.ops.object.modifier_apply(modifier="d")
export(f"{PRE}RocksFar", [o for _, o in RF_OBJ])
''')
swap('EXTRA = extra() if "extra" in globals() else {}\n', 'EXTRA = extra() if "extra" in globals() else {}\nrims(EXTRA)\n')
swap("# ---- light -----------------------------------------------------------------\n", '''if RENDER:
    exec(compile((ROOT / "output/long_ember/look.py").read_text(encoding="utf-8"), "look.py", "exec"))
# ---- light -----------------------------------------------------------------
''')
code = re.sub(r"\nbpy\.ops\.wm\.save_as_mainfile\(.*\)\n", "\n", code)
exec(compile(code, str(TOOLS / "slope_build.py"), "exec"))
if "--quick" not in sys.argv:  # the coarse copies of every section, from the scene as it stands: no .blend is kept
    far = (TOOLS / "slope_far.py").read_text(encoding="utf-8")
    for old, new in (('PRE = sys.argv[-1] if "--" in sys.argv else "Village"', 'PRE = "Ember"'), ('OUT = ROOT / "Assets/Alpspace" / PRE', f'OUT = Path(r"{OUT}")'),
                     ("cut(t, .28)", "cut(t, .16)"), ("min(.5, 1900 / max(1, tris(k)))", "min(.5, 950 / max(1, tris(k)))"), ("min(2600, tris(k) * .16)", "min(3400 if tris(k) > 11000 else 1250, tris(k) * .2)")):  # the bends show many sections at once
        assert far.count(old) == 1, old
        far = far.replace(old, new)
    exec(compile(far, str(TOOLS / "slope_far.py"), "exec"), dict(__name__="far", __file__=str(TOOLS / "slope_far.py")))
