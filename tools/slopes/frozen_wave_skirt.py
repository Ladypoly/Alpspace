"""Closes the pockets under The Frozen Wave's low lips, for riders only: where ice leans out over the snow lower than a rider, an unseen wall hangs from it down into the snow,
so whoever drifts against it slides along instead of wedging in underneath.
The sheets of ice in the .blend whose solid looks away from the side one sees (every wave on the left) are turned round first.
The small curling waves, which a rider could slip into from above, are filled up whole and get a bow uphill that turns riders aside.
Blender: -b output/long_wave/build/frozen_wave.blend --python tools/slopes/frozen_wave_skirt.py   Writes WaveSolid.fbx again; the .blend stays as it is, so it can be run again and again."""
import os
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import frozen_wave as c

S, TALL, DOWN = c.S, 2.4, 1.5  # as high as a rider; so far into the snow
OUT = Path(os.environ.get("WAVE_OUT") or HERE.parents[1] / "Assets/Alpspace/Wave") / "WaveSolid.fbx"
lines = [np.array([(float(S.centre(z)) * 0 + np.interp(z, [p[0] for p in w], [p[1] for p in w]), z) for z in np.arange(w[0][0], w[-1][0], 2.0)]) for w in c.WAYS.values()]
way = np.concatenate(lines)
objs = sorted((o for o in bpy.data.objects if o.type == "MESH" and o.name.startswith("Solid")), key=lambda o: o.name)
made = near = small = 0


def filled(q, own):
    """What riders feel of a small wave: hulls of three metre slices, down into the snow, so nothing of it is hollow."""
    ground = lambda x, y: float(S.rim(np.array(-x), np.array(-y))) - DOWN
    line = -q[:, 1]
    a, b = line.min(), line.max()
    n = max(1, round((b - a) / 3))
    out = []
    for k in range(n):
        lo, hi = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
        pts = [q[(line >= lo - .01) & (line <= hi + .01)]]
        for e in own:  # where its edges cross the ends of the slice
            for z in (lo, hi):
                za, zb = -q[e[:, 0], 1], -q[e[:, 1], 1]
                on = (za < z) != (zb < z)
                f = ((z - za[on]) / (zb[on] - za[on]))[:, None]
                pts.append(q[e[on, 0]] + (q[e[on, 1]] - q[e[on, 0]]) * f)
        p = np.concatenate(pts)
        if len(p) < 4:
            continue
        if k == 0:  # the bow
            first = p[-p[:, 1] < lo + 1]
            first = first if len(first) else p
            tip = np.array((first[:, 0].mean(), -(lo - 2.2), first[:, 2].max() - .6))
            p = np.concatenate([p, tip[None]])
        low = p.copy()
        low[:, 2] = [ground(x, y) for x, y in low[:, :2]]
        bm = bmesh.new()
        for v in np.concatenate([p, low]):
            bm.verts.new(v)
        got = bmesh.ops.convex_hull(bm, input=bm.verts)
        bmesh.ops.delete(bm, geom=[v for v in set(got["geom_interior"] + got["geom_unused"]) if isinstance(v, bmesh.types.BMVert)], context="VERTS")
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.verts.index_update()
        out.append(([tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces]))
        bm.free()
    return out


# which way the ice that is seen looks, at every one of its corners
spot = lambda q: tuple(np.round(q, 2) + 0.0)
face_at = {}
for o in bpy.data.objects:
    if o.type != "MESH" or not o.name.startswith("Basalt"):
        continue
    p_ = np.array([o.matrix_world @ q.co for q in o.data.vertices])
    for f in o.data.polygons:
        w_ = p_[list(f.vertices)]
        n_ = np.cross(w_[1] - w_[0], w_[-1] - w_[0])
        for q in w_:
            face_at.setdefault(spot(q), []).append(n_)


def seen_side(v, t):
    """-> triangles with those turned round that look away from the ice one sees, how many"""
    t, n = t.copy(), 0
    for i, tri in enumerate(t):
        w_ = v[tri]
        at_ = [face_at.get(spot(q)) for q in w_]
        if any(q is None for q in at_):
            continue
        own = np.cross(w_[1] - w_[0], w_[2] - w_[0])
        own /= np.linalg.norm(own) + 1e-9
        votes = np.concatenate([np.array(q) for q in at_])
        votes = votes / (np.linalg.norm(votes, axis=1)[:, None] + 1e-9) @ own
        if votes.sum() < 0:
            t[i], n = tri[::-1], n + 1
    return t, n


for o in objs:
    m = o.data
    m.calc_loop_triangles()
    v = np.array([o.matrix_world @ q.co for q in m.vertices])
    key = {}
    weld = np.array([key.setdefault(tuple(np.round(q, 3)), len(key)) for q in v])  # corners may be doubled along edges
    t = np.array([q.vertices for q in m.loop_triangles])
    t, turned = seen_side(v, t)
    known = sum(all(face_at.get(spot(q)) for q in v[tri]) for tri in t)
    p = v[t]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
    high = v[:, 2] - np.asarray(S.rim(-v[:, 0], -v[:, 1]))
    lean = (n[:, 2] < -.25) & (np.hypot(n[:, 0], n[:, 1]) > .2) & (high[t].min(1) < TALL) & (high[t].max(1) > 0)
    owner = {}
    for i, tri in enumerate(t):
        for a, b in ((0, 1), (1, 2), (2, 0)):
            owner.setdefault(tuple(sorted((weld[tri[a]], weld[tri[b]]))), []).append(i)
    # which pieces hang together
    up = np.arange(len(key))
    def root(i):
        while up[i] != i:
            up[i] = up[up[i]]
            i = up[i]
        return i
    for tri in weld[t]:
        up[root(tri[0])] = up[root(tri[1])] = root(tri[2])
    piece = np.array([root(i) for i in weld])
    gone, hulls = np.zeros(len(t), bool), []
    for k in np.unique(piece[t[lean][:, 0]]) if lean.any() else ():
        mine = piece == k
        q, of = v[mine], piece[t[:, 0]] == k
        size = np.ptp(q[:, :2], axis=0)
        if high[mine].max() > 6 or size.max() > 95 or size.max() < 3 or lean[of].sum() < 6:
            continue
        if min(np.hypot(way[:, 0] + x, way[:, 1] + y).min() for x, y in q[:, :2]) < .3:
            near += 1
            continue
        at = np.cumsum(mine) - 1
        e = np.unique(np.sort(np.concatenate([at[t[of]][:, [0, 1]], at[t[of]][:, [1, 2]], at[t[of]][:, [2, 0]]]), 1), axis=0)
        hulls += filled(q, [e])
        gone |= of
        small += 1
    lean &= ~gone
    segs = []
    for i in np.flatnonzero(lean):
        q, h, side = v[t[i]], high[t[i]], n[i, :2]
        cut = [q[a] + (q[b] - q[a]) * (TALL - h[a]) / (h[b] - h[a]) for a, b in ((0, 1), (1, 2), (2, 0)) if (h[a] < TALL) != (h[b] < TALL)]
        if len(cut) == 2:
            segs.append((cut[0], cut[1], side))
        for a, b in ((0, 1), (1, 2), (2, 0)):  # a lip that ends lower than that
            if h[a] < TALL and h[b] < TALL and max(h[a], h[b]) > .15 and not any(lean[k] for k in owner[tuple(sorted((weld[t[i][a]], weld[t[i][b]])))] if k != i):
                segs.append((q[a], q[b], side))
    nv, nf = [], []
    for a, b, side in segs:
        if np.hypot(*(b - a)[:2]) < .02:
            continue
        mid = (a + b) / 2
        if np.hypot(way[:, 0] + mid[0], way[:, 1] + mid[1]).min() < 4:  # never across a way down
            near += 1
            continue
        if np.dot(np.cross(b - a, (0, 0, -1))[:2], side) < 0:
            a, b = b, a
        low = [np.array((q[0], q[1], float(S.rim(np.array(-q[0]), np.array(-q[1]))) - DOWN)) for q in (a, b)]
        k = len(nv)
        nv += [a, b, low[1], low[0]]
        nf.append((k, k + 1, k + 2, k + 3))
    if nf or hulls or turned:  # a, b, down, down: its face is cross(b - a, down), turned to the open side above
        w = o.matrix_world.inverted()
        base = len(m.vertices)
        faces = [tuple(int(e) for e in q) for q in t[~gone]] + [tuple(base + e for e in f) for f in nf]
        verts = [tuple(q.co) for q in m.vertices] + [tuple(w @ Vector(q)) for q in nv]
        for hv, hf in hulls:
            faces += [tuple(len(verts) + e for e in f) for f in hf]
            verts += [tuple(w @ Vector(q)) for q in hv]
        used = sorted({e for f in faces for e in f})
        at = {e: k for k, e in enumerate(used)}
        new = bpy.data.meshes.new(o.name)
        new.from_pydata([verts[e] for e in used], [], [tuple(at[e] for e in f) for f in faces])
        o.data = new
    made += len(nf)
    print("[skirt]", o.name, len(m.polygons), "+", len(nf), "hulls", len(hulls), "turned", turned, "of", known, "of ice")
for q in bpy.context.selected_objects:
    q.select_set(False)
for o in objs:
    o.hide_set(False)
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.export_scene.fbx(filepath=str(OUT), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                         use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
print("[skirt] small waves filled", small, "walls", made, "left open near a way", near)
