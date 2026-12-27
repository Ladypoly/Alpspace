"""Lowers the lip of a jump in the finished models of a mountain, in place: points, directions of the faces, and the heights in course.json. Nothing else in the files changes
(light, colours, names, order), so nothing has to be placed or baked again. Works on the files as they were before the first time (output/lip/<map>/), so it can be run again.
python tools/slopes/lower_lip.py Village"""
import importlib
import json
import shutil
import sys
import types
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FBX = Path(sys.argv[2] if len(sys.argv) > 2 else r"C:\Program Files\Blender Foundation\Blender 5.2\5.2\scripts\addons_core\io_scene_fbx")
pack = types.ModuleType("fbxio")
pack.__path__ = [str(FBX)]
sys.modules["fbxio"] = pack


fbx_in, fbx_out = importlib.import_module("fbxio.parse_fbx"), importlib.import_module("fbxio.encode_bin")

# first: where the run-up begins to sink; lip: its edge; foot: where the face below ends; left, right: the full width, soft: how far it runs out beside that; down: metres at the edge
LIP = {"Village": dict(first=2058, lip=2084.8, foot=2091, left=-32, right=4, soft=10, down=2.6)}


def sink(k, x, z):
    side = np.clip(np.minimum(x - (k["left"] - k["soft"]), k["right"] + k["soft"] - x) / k["soft"], 0, 1)
    along = np.where(z <= k["lip"], np.clip((z - k["first"]) / (k["lip"] - k["first"]), 0, 1) ** 2, np.clip((k["foot"] - z) / (k["foot"] - k["lip"]), 0, 1))
    return -k["down"] * side * side * (3 - 2 * side) * along


def copy(e, new):
    """One element of the file written back as it was read, with other points or directions where new has them."""
    out = fbx_out.FBXElem(e.id)
    add = dict(B="add_bool", C="add_char", Z="add_int8", Y="add_int16", I="add_int32", L="add_int64", F="add_float32", D="add_float64", R="add_bytes", S="add_string")
    many = dict(f="add_float32_array", d="add_float64_array", i="add_int32_array", l="add_int64_array", b="add_bool_array", c="add_byte_array")
    data = new.get(id(e))
    for v, t in zip(e.props, e.props_type):
        t = chr(t)
        if t in many:
            getattr(out, many[t])(v if data is None else data.astype(dict(d=np.float64, f=np.float32, i=np.int32)[t]))
        else:
            getattr(out, add[t])(v)
    out.elems = [copy(q, new) for q in e.elems]
    return out


name = sys.argv[1]
k, folder, first = LIP[name], ROOT / f"Assets/Alpspace/{name}", ROOT / f"output/lip/{name}"
first.mkdir(parents=True, exist_ok=True)
low = lambda x, z: sink(k, x, z)
for f in [folder / f"{name}{q}.fbx" for q in ("Terrain", "Far", "Props", "Solid", "Trees")]:
    if not (first / f.name).exists():
        shutil.copy2(f, first / f.name)
    root, version = fbx_in.parse(str(first / f.name))
    new = {}
    for g in (g for o in root.elems if o.id == b"Objects" for g in o.elems if g.id == b"Geometry"):
        sub = {e.id: e for e in g.elems}
        p = np.array(sub[b"Vertices"].props[0], float).reshape(-1, 3)
        d = sink(k, -p[:, 0], p[:, 2])  # the file's x runs the other way
        if not d.any():
            continue
        q = p.copy()
        q[:, 1] += d
        new[id(sub[b"Vertices"])] = q.ravel()
        layer = {e.id: e for e in sub[b"LayerElementNormal"].elems}
        at = np.array(sub[b"PolygonVertexIndex"].props[0])
        at = np.where(at < 0, -at - 1, at)
        n = np.array(layer[b"Normals"].props[0], float).reshape(-1, 3)
        if b"NormalsIndex" in layer:
            n = n[np.array(layer[b"NormalsIndex"].props[0])]
        x, z, s = -p[at, 0], p[at, 2], .05
        n[:, 0] += n[:, 1] * (sink(k, x + s, z) - sink(k, x - s, z)) / (2 * s)
        n[:, 2] -= n[:, 1] * (sink(k, x, z + s) - sink(k, x, z - s)) / (2 * s)
        new[id(layer[b"Normals"])] = (n / np.linalg.norm(n, axis=1, keepdims=True)).ravel()  # one for each corner: two places may have shared one before
        if b"NormalsIndex" in layer:
            new[id(layer[b"NormalsIndex"])] = np.arange(len(n))
        print("[lip]", f.name, g.props[1].split(b"\0")[0].decode(), "points moved", int((d < 0).sum()), "of", len(p), "most", round(float(d.min()), 2))
    if new:
        fbx_out.write(str(f), copy(root, new), version)
c = folder / "course.json"
if not (first / c.name).exists():
    shutil.copy2(c, first / c.name)
text = json.loads((first / c.name).read_text(encoding="utf-8"))
now = json.loads(c.read_text(encoding="utf-8"))
now["line"], now["ways"], now["lips"] = text["line"], text["ways"], text["lips"]  # the heights: the rest of the file may have moved on since
for p in now["line"] + [p for w in now["ways"].values() for p in w] + [l["position"] for l in now["lips"]]:
    p[1] = round(p[1] + float(sink(k, p[0], p[2])), 3)
c.write_text(json.dumps(now), encoding="utf-8", newline="")
