"""Takes away what no rider of The Frozen Wave can ever see: backs of far swells, undersides, insides. Every face is looked at from some 1500 places on and over the slope.
Blender: -b output/long_wave/build/frozen_wave.blend --python tools/slopes/frozen_wave_cull.py   Writes WaveBasalt.fbx and WaveProps.fbx again and saves the .blend."""
import os
import sys
from pathlib import Path
import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import frozen_wave as c  # noqa: E402
S = c.S
OUT = Path(os.environ.get("WAVE_OUT") or ROOT / "Assets/Alpspace/Wave")
g = np.random.default_rng(1)
views = []
for z in np.arange(-70, c.Z1 - 8, 13.0):
    for u in (-46, -30, -15, 0, 15, 30, 46):
        x = float(S.centre(z)) + u + g.uniform(-6, 6)
        y = float(S.surface(x, z))
        views += [(x, y + h, z) for h in ((1.7, 9.0) if abs(u) < 40 else (2.0,))]
for w in ("barrel", "wreck", "spray"):
    for z in np.arange(4, c.Z1 - 20, 9.0):
        x = float(S.centre(z)) + float(S.way(w)(z))
        views.append((x, float(S.surface(x, z, w)) + 1.7, z))
V = np.array(views)
V = np.stack([-V[:, 0], -V[:, 2], V[:, 1]], -1)
pv, pf, k0 = [], [], 0  # everything that hides something, as one body
for o in bpy.data.objects:
    if o.name.split("_")[0] in ("Basalt", "Terrain", "Rocks", "Props") and o.name[-2:].isdigit():
        pv += [v.co.copy() for v in o.data.vertices]
        pf += [[v + k0 for v in f.vertices] for f in o.data.polygons]
        k0 = len(pv)
WALL = BVHTree.FromPolygons(pv, pf)


def free(a, b, slack):
    """Is the way from a to b open? slack: a bent face stands in front of its own middle, that does not count."""
    d = Vector(b) - Vector(a)
    L = d.length
    return WALL.ray_cast(Vector(a), d / L, max(L - slack, .1))[0] is None


def cull(o, reach):
    me = o.data
    n = len(me.polygons)
    C, NR = np.empty(n * 3, np.float32), np.empty(n * 3, np.float32)
    me.polygons.foreach_get("center", C), me.polygons.foreach_get("normal", NR)
    C, NR = C.reshape(-1, 3).astype(float), NR.reshape(-1, 3).astype(float)
    at = V[(V[:, 1] > C[:, 1].min() - reach) & (V[:, 1] < C[:, 1].max() + reach)]
    seen = np.zeros(n, bool)
    co = np.array([v.co for v in me.vertices])
    for i in range(n):
        d = at - C[i]
        L = np.linalg.norm(d, axis=1)
        k = np.flatnonzero((d @ NR[i] > .015 * L) & (L < reach))
        if not len(k):
            continue
        near = k[np.argsort(L[k])[:7]]
        pick = np.concatenate([near, g.choice(k, min(len(k), 26), replace=False)])
        p = C[i] + NR[i] * .04
        slack = .15 + .45 * me.polygons[i].area ** .5
        if any(free(at[j], p, slack) for j in pick):
            seen[i] = True
            continue
        f = me.polygons[i]
        if f.area > .5:
            seen[i] = any(free(at[j], co[v] * .85 + C[i] * .15 + NR[i] * .04, slack) for v in f.vertices for j in near[:4])
    # a ring of neighbours stays, by place, for seams between pieces
    key = {}
    for f in me.polygons:
        if seen[f.index]:
            for v in f.vertices:
                key[tuple(np.round(co[v], 2))] = 1
    keep = np.array([seen[f.index] or any(tuple(np.round(co[v], 2)) in key for v in f.vertices) for f in me.polygons])
    nn = np.array([q.vector for q in me.corner_normals], np.float32)
    a = me.attributes.new("nn", "FLOAT_VECTOR", "CORNER")
    a.data.foreach_set("vector", nn.ravel())
    b = bmesh.new()
    b.from_mesh(me)
    b.faces.ensure_lookup_table()
    bmesh.ops.delete(b, geom=[b.faces[i] for i in np.flatnonzero(~keep)], context="FACES")
    b.to_mesh(me)
    b.free()
    a = me.attributes["nn"]
    nn = np.empty(len(me.loops) * 3, np.float32)
    a.data.foreach_get("vector", nn)
    me.attributes.remove(a)
    me.normals_split_custom_set(nn.reshape(-1, 3).tolist())
    return n, int(keep.sum())


def export(path, objs, normals):
    for q in bpy.context.selected_objects:
        q.select_set(False)
    for o in objs:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type=normals,
                             add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")


tris = lambda q: sum(len(p.vertices) - 2 for o in q for p in o.data.polygons)
for kind, reach, normals in (("Basalt", 330, "OFF"), ("BigIce", 1500, None), ("Props", 300, "FACE")):
    q = [bpy.data.objects[f"{kind}_{i:02d}"] for i in range(99) if f"{kind}_{i:02d}" in bpy.data.objects]
    was = tris(q)
    for o in q:
        cull(o, reach)
    if kind == "Basalt":
        for o in q:  # no piece of the mountain may eat what the whole view has to live on
            if tris([o]) > 13500:
                m = o.modifiers.new("d", "DECIMATE")
                m.ratio = 13500 / tris([o])
                bpy.context.view_layer.objects.active = o
                with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
                    bpy.ops.object.modifier_apply(modifier="d")
    print(f"[cull] {kind} {was} -> {tris(q)}", [tris([o]) for o in q], flush=True)
    if kind == "Props":  # the ship and the harbour: joints no eye finds are taken out, the cheapest first
        for o in q:
            r = {"07": .80, "08": .64, "09": .60, "52": .8, "53": .66}.get(o.name[-2:])
            if r:
                m = o.modifiers.new("d", "DECIMATE")
                m.ratio = r
                bpy.context.view_layer.objects.active = o
                with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
                    bpy.ops.object.modifier_apply(modifier="d")
        flat = 0
        for o in q:  # the same face twice, looking the same way: one goes. Two that look opposite ways both stay, only fronts are drawn
            b, had = bmesh.new(), set()
            b.from_mesh(o.data)
            gone = []
            for f in b.faces:
                k_ = tuple(sorted(tuple(round(x / .03) for x in v.co) for v in f.verts))
                k_ += tuple(round(x) for x in f.normal)
                (gone if k_ in had else []).append(f), had.add(k_)
            flat += len(gone)
            bmesh.ops.delete(b, geom=gone, context="FACES_ONLY")
            if gone:
                b.to_mesh(o.data)
            b.free()
        print("[cull] boards without thickness", flat, "ship and harbour thinned", tris(q), flush=True)
    if normals:
        export(OUT / f"Wave{kind}.fbx", q, normals)
bpy.ops.wm.save_mainfile(compress=True)
