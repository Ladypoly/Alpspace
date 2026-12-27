"""Pulls a wall that stands across the flight behind a jump aside, in place: points and directions of the faces, nothing else in the files changes (light, colours, names, order). The line stays
where it is. Works on the files as they were before the first time (output/ease/<map>/), so it can be run again.       python tools/slopes/ease_wall.py Village"""
import importlib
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

# foot: where the wall meets the snow (z, x); back: metres it steps back there (z, metres, to the left); soft: metres of snow before it that are drawn out; behind: metres of hill it is pressed into
WALL = {"Village": dict(foot=((1822, -88), (1830, -85), (1840, -81), (1850, -76), (1860, -69), (1875, -61), (1898, -61)), back=((1822, 0), (1875, 22), (1898, 0)), soft=9, behind=42)}


def aside(k, x, z):
    foot, back = np.interp(z, *zip(*k["foot"])), np.interp(z, *zip(*k["back"]))
    before, after = np.clip((foot + k["soft"] - 2 - x) / k["soft"], 0, 1), np.clip((x - (foot - 4 - k["behind"])) / k["behind"], 0, 1)
    return -back * np.minimum(before * before * (3 - 2 * before), after)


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


def pieces(p, sub):
    """The loose piece each point belongs to; points in one place are one."""
    _, w = np.unique(p.round(3), axis=0, return_inverse=True)
    w, order = w.ravel(), np.array(sub[b"PolygonVertexIndex"].props[0])
    v, end = np.where(order < 0, -order - 1, order), order < 0
    a, b, up = w[v[:-1]][~end[:-1]], w[v[1:]][~end[:-1]], np.arange(w.max() + 1)
    while True:
        old, low = up.copy(), np.minimum(up[a], up[b])
        np.minimum.at(up, a, low)
        np.minimum.at(up, b, low)
        up = up[up]
        if (old == up).all():
            return up[w]


name = sys.argv[1]
k, folder, first = WALL[name], ROOT / f"Assets/Alpspace/{name}", ROOT / f"output/ease/{name}"
first.mkdir(parents=True, exist_ok=True)
for f in [folder / f"{name}{q}.fbx" for q in ("Terrain", "Far", "Props", "Solid", "Trees", "Rocks", "RocksFar", "Basalt") if (folder / f"{name}{q}.fbx").exists()]:
    if not (first / f.name).exists():
        shutil.copy2(f, first / f.name)
    root, version = fbx_in.parse(str(first / f.name))
    new = {}
    for g in (g for o in root.elems if o.id == b"Objects" for g in o.elems if g.id == b"Geometry"):
        sub = {e.id: e for e in g.elems}
        p = np.array(sub[b"Vertices"].props[0], float).reshape(-1, 3)
        x, z = -p[:, 0], p[:, 2]  # the file's x runs the other way
        d = aside(k, x, z)
        if not d.any():
            continue
        whole = "Terrain" not in g.props[1].split(b"\0")[0].decode()
        if whole:  # what stands on the ground goes with it as a whole, as its foot does
            of = pieces(p, sub)
            for i in np.unique(of[d < -.01]):
                s = np.flatnonzero(of == i)
                foot = s[p[s, 1] < p[s, 1].min() + .25 * np.ptp(p[s, 1]) + .01]
                d[s] = aside(k, x[foot].mean(), z[foot].mean())
        q = p.copy()
        q[:, 0] -= d
        new[id(sub[b"Vertices"])] = q.ravel()
        print("[ease]", f.name, g.props[1].split(b"\0")[0].decode(), "points moved", int((d < -.01).sum()), "of", len(p), "most", round(float(d.min()), 2))
        if whole:
            continue
        layer = {e.id: e for e in sub[b"LayerElementNormal"].elems}
        at = np.array(sub[b"PolygonVertexIndex"].props[0])
        at = np.where(at < 0, -at - 1, at)
        n = np.array(layer[b"Normals"].props[0], float).reshape(-1, 3)
        if b"NormalsIndex" in layer:
            n = n[np.array(layer[b"NormalsIndex"].props[0])]
        x, z, s = x[at], z[at], .05
        n[:, 0] /= np.maximum(1 + (aside(k, x + s, z) - aside(k, x - s, z)) / (2 * s), .2)
        n[:, 2] += n[:, 0] * (aside(k, x, z + s) - aside(k, x, z - s)) / (2 * s)
        new[id(layer[b"Normals"])] = (n / np.linalg.norm(n, axis=1, keepdims=True)).ravel()  # one for each corner: two places may have shared one before
        if b"NormalsIndex" in layer:
            new[id(layer[b"NormalsIndex"])] = np.arange(len(n))
    if new:
        fbx_out.write(str(f), copy(root, new), version)
