"""Puts the grind rails of the mill chute into the finished models of the Village as closed bodies (tools/flume_rail.py), in place: only the old rail faces are taken out of the Props models and the new
ones written instead, with the old ones' places on the lightmap, so nothing has to be baked again. Everything else in the file stays as it is. Works on the file as it was before the first time
(output/flume/before/), so it can be run again.       python tools/slopes/weld_rails.py [folder of Blender's io_scene_fbx]"""
import importlib
import json
import sys
import types
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from flume_rail import rail  # noqa: E402
FBX = Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Program Files\Blender Foundation\Blender 5.2\5.2\scripts\addons_core\io_scene_fbx")
pack = types.ModuleType("fbxio")
pack.__path__ = [str(FBX)]
sys.modules["fbxio"] = pack
fbx_in, fbx_out = importlib.import_module("fbxio.parse_fbx"), importlib.import_module("fbxio.encode_bin")
FILE, BEFORE = ROOT / "Assets/Alpspace/Village/VillageProps.fbx", ROOT / "output/flume/before/VillageProps.fbx"
OUTER, INNER = (.95, .30, .12), (.75, .33, .18)
ZB, CH = 20.0, 100.0


def copy(e, new):
    """One element of the file written back as it was read, with other numbers where new has them."""
    out = fbx_out.FBXElem(e.id)
    add = dict(B="add_bool", C="add_char", Z="add_int8", Y="add_int16", I="add_int32", L="add_int64", F="add_float32", D="add_float64", R="add_bytes", S="add_string")
    many = dict(f="add_float32_array", d="add_float64_array", i="add_int32_array", l="add_int64_array", b="add_bool_array", c="add_byte_array")
    data = new.get(id(e))
    for v, t in zip(e.props, e.props_type):
        t = chr(t)
        if t in many:
            getattr(out, many[t])(v if data is None else np.ascontiguousarray(data, dict(d=np.float64, f=np.float32, i=np.int32)[t]))
        else:
            getattr(out, add[t])(v)
    out.elems = [copy(q, new) for q in e.elems]
    return out


def side(t):
    r = np.cross((0, 1, 0), t)
    return r / np.linalg.norm(r)


course = json.loads((ROOT / "Assets/Alpspace/Village/course.json").read_text(encoding="utf-8"))
RAILS = {r["id"]: np.array(r["points"], float) for r in course["rails"] if r["id"].startswith("flume")}
BODY = {k: rail(p, OUTER if k[-1] in "05" else INNER) for k, p in RAILS.items()}
chunk = lambda z: int((z - ZB) // CH)
root, version = fbx_in.parse(str(BEFORE))
new, report = {}, []
for g in (g for o in root.elems if o.id == b"Objects" for g in o.elems if g.id == b"Geometry"):
    name = g.props[1].split(b"\0")[0].decode()
    here = [(k, i) for k, p in RAILS.items() for i in range(len(p) - 1) if chunk(p[i][2]) == int(name[-2:])]
    if not here:
        continue
    sub = {e.id: e for e in g.elems}
    V = np.array(sub[b"Vertices"].props[0], float).reshape(-1, 3)
    raw = np.array(sub[b"PolygonVertexIndex"].props[0])
    end = np.flatnonzero(raw < 0) + 1
    start, idx = np.r_[0, end[:-1]], np.where(raw < 0, -raw - 1, raw)
    U = V * (-1, 1, 1)  # the file's x runs the other way
    mid = np.add.reduceat(U[idx], start) / (end - start)[:, None]
    layers = [({q.id: q for q in e.elems}, a, b, n) for e in g.elems for i, a, b, n in ((b"LayerElementNormal", b"Normals", b"NormalsIndex", 3), (b"LayerElementColor", b"Colors", b"ColorIndex", 4),
                                                                                       (b"LayerElementUV", b"UV", b"UVIndex", 2)) if e.id == i]
    light = next(q for q in layers if q[1] == b"UV" and q[0][b"Name"].props[0] == b"Light")
    luv = np.array(light[0][b"UV"].props[0]).reshape(-1, 2)[np.array(light[0][b"UVIndex"].props[0])]
    gone, place = np.zeros(len(start), bool), {}
    for k, i in here:  # the three old faces of this piece, and where each stands on the lightmap: corners at (along, across) 0 0, 1 0, 0 1, 1 1
        A, B = RAILS[k][i], RAILS[k][i + 1]
        r = side(B - A)
        for what, a, b in (("top", (-.17, 0), (.17, 0)), ("left", (-.17, 0), (-.5, .75)), ("right", (.17, 0), (.5, .75))):
            want = np.array([P + r * x - (0, y, 0) for x, y in (a, b) for P in (A, B)])
            f = np.flatnonzero(np.linalg.norm(mid - want.mean(0), axis=1) < .01)
            assert len(f) == 1, (name, k, i, what, len(f))
            c = np.arange(start[f[0]], end[f[0]])
            far = np.linalg.norm(U[idx[c]][None] - want[:, None], axis=2)
            assert far.min(1).max() < .002, (name, k, i, what, far)
            place[k, i, what], gone[f[0]] = luv[c[far.argmin(1)]], True
    loops = ~np.repeat(gone, end - start)
    used = np.zeros(len(V), bool)
    used[idx[loops]] = True
    assert not used[idx[~loops]].any(), "a point is shared with something else"
    to = np.cumsum(used) - 1
    points, corners, poly_end, normal, colour, uv0, uv1, base = [V[used]], [], [], [], [], [], [], int(used.sum())
    for k in RAILS:
        v, faces = BODY[k]
        faces = [f for f in faces if (k, f["seg"]) in set(here)]
        if not faces:
            continue
        ids = np.unique([q for f in faces for q in f["v"]])
        points.append(v[ids] * (-1, 1, 1))
        at = {q: base + n for n, q in enumerate(ids)}
        base += len(ids)
        for f in faces:
            P = place[k, f["seg"], f["side"] if f["side"] != "end" else "top"]
            n = len(f["v"])
            for j in range(n)[::-1]:  # wound the other way, as the whole file is
                s, t = f["light"][j]
                corners.append(at[f["v"][j]])
                normal.append(np.array(f["normal"][j]) * (-1, 1, 1))
                colour.append((*f["tint"][j], 0))
                uv0.append(f["uv"][j])
                uv1.append((P[0] * (1 - s) + P[1] * s) * (1 - t) + (P[2] * (1 - s) + P[3] * s) * t)
            poly_end.append(len(corners))
    kept = to[idx[loops]]
    ends = np.cumsum((end - start)[~gone])
    allv, stop = np.r_[kept, corners], np.r_[ends, np.array(poly_end) + len(kept)] - 1
    sign = allv.copy()
    sign[stop] = -sign[stop] - 1
    new[id(sub[b"Vertices"])] = np.concatenate(points).ravel()
    new[id(sub[b"PolygonVertexIndex"])] = sign
    # edges: by their first corner, each once
    e0 = np.array(sub[b"Edges"].props[0])
    e0 = (np.cumsum(loops) - 1)[e0[loops[e0]]]
    seen, extra, begin = set(), [], len(kept)
    for q in poly_end:
        q += len(kept)
        for c in range(begin, q):
            pair = frozenset((allv[c], allv[c + 1 if c + 1 < q else begin]))
            if pair not in seen:
                seen.add(pair)
                extra.append(c)
        begin = q
    new[id(sub[b"Edges"])] = np.r_[e0, extra]
    s = {q.id: q for q in sub[b"LayerElementSmoothing"].elems}[b"Smoothing"]
    new[id(s)] = np.r_[np.array(s.props[0])[~gone], np.ones(len(poly_end), int)]
    for q, a, b, n in layers:
        more = normal if a == b"Normals" else colour if a == b"Colors" else uv1 if q is light[0] else uv0
        have, index = np.array(q[a].props[0], float).reshape(-1, n), np.array(q[b].props[0])[loops]
        new[id(q[a])] = np.r_[have, np.array(more)].ravel()
        new[id(q[b])] = np.r_[index, np.arange(len(more)) + len(have)]
    n = lambda k: int((k - 2).sum())
    report.append((name, n(end - start), n(np.diff(np.r_[0, stop + 1])), int(gone.sum()), len(poly_end)))
fbx_out.write(str(FILE), copy(root, new), version)
for r in report:
    print("[weld] %s: triangles %d -> %d, %d old rail faces out, %d new in" % r)
print("[weld] rails:", {k: sum(len(f["v"]) - 2 for f in b[1]) for k, b in BODY.items()})
