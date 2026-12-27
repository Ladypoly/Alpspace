"""Tucks the ground and the hill under a built way where they stood through it, in place: only points move, down, and only under the way. Nothing else in the files changes, so nothing has to be placed
or baked again. Works on the files as they were before the first time (output/tuck/<map>/), so it can be run again.       python tools/slopes/tuck_under.py Moon"""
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

# box: where the way lies (x0, x1, z0, z1); way: the file and names of its boards; under: what is tucked away beneath; depth: metres under its face, reached soft metres after its beginning
WAY = {"Moon": dict(box=(-40, 0, 1179.5, 1283.5), way=("MoonProps", "Props_1"), under=(("MoonTerrain", "Terrain_1"), ("MoonBasalt", "Basalt_1"), ("MoonSolid", "Terrain_1")), depth=.75, soft=7, big=6., snow=(.8755, .937), rim=1.6 / 512),
       "Abyss": dict(box=(-26, 24, 1092, 1206), way=("AbyssSolid", "Solid_1"), piece=(672,), under=(("AbyssTerrain", "Terrain_1"), ("AbyssSolid", "Terrain_1")), depth=.6, soft=4, big=.5)}


def copy(e, new):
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


def meshes(root, start):
    for g in (g for o in root.elems if o.id == b"Objects" for g in o.elems if g.id == b"Geometry"):
        name = g.props[1].split(b"\0")[0].decode()
        if name.startswith(start):
            sub = {e.id: e for e in g.elems}
            p = np.array(sub[b"Vertices"].props[0], float).reshape(-1, 3)
            yield name, sub, np.stack([-p[:, 0], p[:, 1], p[:, 2]], 1)  # the file's x runs the other way


def corners(sub):
    fan, face = [], []
    for i in sub[b"PolygonVertexIndex"].props[0]:
        face.append(i if i >= 0 else -i - 1)
        if i < 0:
            fan += [(face[0], face[j], face[j + 1]) for j in range(1, len(face) - 1)]
            face = []
    return np.array(fan)


name = sys.argv[1]
k, folder, first = WAY[name], ROOT / f"Assets/Alpspace/{name}", ROOT / f"output/tuck/{name}"
first.mkdir(parents=True, exist_ok=True)
x0, x1, z0, z1 = k["box"]
boards = []
for n, sub, p in meshes(fbx_in.parse(str(folder / f"{k['way'][0]}.fbx"))[0], k["way"][1]):
    t = p[corners(sub)]
    c, h = t.mean(1), np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
    if "piece" in k:  # only the one loose piece with so many points
        up = np.arange(len(p))
        _, w = np.unique(p.round(2), axis=0, return_inverse=True)
        w = w.ravel()
        e = w[corners(sub)]
        while True:
            low, old = up[e].min(1), up.copy()
            for j in range(3):
                np.minimum.at(up, e[:, j], low)
            up = up[up]
            if (old == up).all():
                break
        own = up[w]
        ids, many = np.unique(own, return_counts=True)
        keep = np.isin(own[corners(sub)[:, 0]], ids[np.isin(many, k["piece"])])
        t, c, h = t[keep], c[keep], h[keep]
    boards.append(t[(c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 2] > z0) & (c[:, 2] < z1) & (np.abs(h[:, 1]) > .8 * np.linalg.norm(h, axis=1)) & (np.linalg.norm(h, axis=1) > k["big"])])
T = np.concatenate(boards)
print("[tuck] boards", len(T), "x", T[..., 0].min().round(1), T[..., 0].max().round(1), "z", T[..., 2].min().round(1), T[..., 2].max().round(1))


def face(p, T=T):
    """Height of the way's (or another) upper face over each point, nan beside it."""
    y = np.full(len(p), np.nan)
    for a, b, c in T:
        d = (b[0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (b[2] - a[2])
        u = ((p[:, 0] - a[0]) * (c[2] - a[2]) - (c[0] - a[0]) * (p[:, 2] - a[2])) / d
        v = ((b[0] - a[0]) * (p[:, 2] - a[2]) - (p[:, 0] - a[0]) * (b[2] - a[2])) / d
        s = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        y[s] = np.fmax(y[s], (a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))[s])
    return y


start = T[..., 2].min()
if "snow" in k:  # the way's own sheet: every quad reads its light a little inside its patch of the lightmap (its rim holds the dark between the patches, a line across the way every four metres),
    f = folder / f"{k['way'][0]}.fbx"  # and the wall at its beginning lies down as a ramp of snow, or it would stand on the ground as a step
    if not (first / f.name).exists():
        shutil.copy2(f, first / f.name)
    land = []
    for n, sub, p in meshes(fbx_in.parse(str(folder / f"{k['under'][0][0]}.fbx"))[0], ""):
        t = p[corners(sub)]
        land.append(t[(t[..., 2].min(1) < start + 1) & (t[..., 2].max(1) > start - 6) & (t[..., 0].min(1) < x1 + 4) & (t[..., 0].max(1) > x0 - 4)])
    land = np.concatenate(land)
    root, version = fbx_in.parse(str(first / f.name))
    new = {}
    for g in (g for o in root.elems if o.id == b"Objects" for g in o.elems if g.id == b"Geometry" and g.props[1].startswith(k["way"][1].encode())):
        sub = {e.id: e for e in g.elems}
        p = np.array(sub[b"Vertices"].props[0], float).reshape(-1, 3)
        p[:, 0] *= -1
        uv = [{q.id: q for q in e.elems} for e in g.elems if e.id == b"LayerElementUV"]
        tex, light = (np.array(u[b"UV"].props[0], float).reshape(-1, 2) for u in uv[:2])
        ti, li = (np.array(u[b"UVIndex"].props[0]) for u in uv[:2])
        order, a, moved = np.array(sub[b"PolygonVertexIndex"].props[0]), 0, 0
        v, shifted = np.where(order < 0, -order - 1, order), light.copy()
        for b in np.flatnonzero(order < 0):
            c = slice(a, b + 1)
            a = b + 1
            q = p[v[c]]
            if q[:, 2].min() > z0 and q[:, 2].max() < z1 and q[:, 0].min() > x0 and q[:, 0].max() < x1 + 4 and k["snow"][0] < tex[ti[c], 1].mean() < k["snow"][1]:
                o = light[li[c]]
                mid = (o.max(0) + o.min(0)) / 2
                shifted[li[c]] = o + np.sign(mid - o) * np.minimum(k["rim"], np.abs(mid - o) * .4)
                moved += 1
        ends = np.flatnonzero(order < 0)
        faces = [slice(i, j + 1) for i, j in zip(np.r_[0, ends[:-1] + 1], ends)]
        wall = [c for c in faces if (np.abs(p[v[c], 2] - start) < .01).all() and p[v[c], 0].min() > x0 and p[v[c], 0].max() < x1 + 4]
        if wall:
            c, wide = wall[0], max((c for c in faces if (np.abs(p[v[c], 2] - start) < .01).sum() == 2 and k["snow"][0] < tex[ti[c], 1].mean() < k["snow"][1]), key=lambda c: np.ptp(p[v[c], 0]))
            of = np.arange(c.start, c.stop)
            edge = [i for i in range(wide.start, wide.stop) if abs(p[v[i], 2] - start) < .01]
            twin = np.array([min(edge, key=lambda i: abs(p[v[i], 0] - p[v[o], 0])) for o in of])  # light, colour, picture and normal are those of the snow it leads to
            for e in g.elems:
                for q in e.elems:
                    if q.id in (b"NormalsIndex", b"ColorIndex", b"UVIndex"):
                        w = np.array(q.props[0])
                        w[of] = w[twin]
                        new[id(q)] = w
            far = [i for i in range(wide.start, wide.stop) if i not in edge]
            w = li.copy()  # the light from the quad's other end: its first row still holds the shade of the wall
            w[of] = li[[min(far, key=lambda i: abs(p[v[i], 0] - p[v[o], 0])) for o in of]]
            new[id(uv[1][b"UVIndex"])] = w
            foot = v[of][p[v[of], 1] < p[v[of], 1].max() - .5]
            p[foot, 0] += np.sign(p[foot, 0] - p[foot, 0].mean()) * 1.5
            p[foot, 2] -= 5
            p[foot, 1] = face(p[foot], land) - .3
            print("[tuck] ramp from", np.round(p[foot], 2).tolist())
            p[:, 0] *= -1
            new[id(sub[b"Vertices"])] = p.ravel()
        if moved:
            new[id(uv[1][b"UV"])] = shifted.ravel()
            print("[tuck]", f.name, g.props[1].split(b"\0")[0].decode(), "patches of light drawn in", moved)
    fbx_out.write(str(f), copy(root, new), version)
for file, names in k["under"]:
    f = folder / f"{file}.fbx"
    if not (first / f.name).exists():
        shutil.copy2(f, first / f.name)
    root, version = fbx_in.parse(str(first / f.name))
    new = {}
    for n, sub, p in meshes(root, names):
        near = np.flatnonzero((p[:, 0] > x0) & (p[:, 0] < x1) & (p[:, 2] > z0) & (p[:, 2] < z1))
        if not len(near):
            continue
        most = face(p[near]) - np.clip((p[near, 2] - start - 1.5) / k["soft"], 0, 1) * k["depth"]
        s = p[near, 1] > most  # nan: beside the way, stays
        if s.any():
            q = np.array(sub[b"Vertices"].props[0], float).reshape(-1, 3)
            q[near[s], 1] = most[s]
            new[id(sub[b"Vertices"])] = q.ravel()
            print("[tuck]", file, n, "points", int(s.sum()), "of", len(near), "under it, most", round(float((p[near[s], 1] - most[s]).max()), 2))
    if new:
        fbx_out.write(str(f), copy(root, new), version)
