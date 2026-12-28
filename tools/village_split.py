"""Village Run: heavy rocks and props of every 100 m cut into a few pieces by place, whole stones and houses only, so each piece can be drawn simpler (MeshLods) or not at all by its own distance.
Blender: -b output/long_village/build/village.blend --python tools/village_split.py -- <folder to write into>. Rocks_12 keeps its name, its other pieces are Rocks2_12, Rocks3_12 ..."""
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np

OUT = Path(sys.argv[-1])
SPLIT = {"Props": (4200, 6, 13.0, "FACE"), "Rocks": (3600, 3, 24.0, "OFF")}  # triangles a piece may have, how many pieces, metres below which it stays whole


def parts(me):
    """A number for every face: the loose part it belongs to."""
    e = np.empty(len(me.edges) * 2, int)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    lab = np.arange(len(me.vertices))
    while True:
        low = np.minimum(lab[e[:, 0]], lab[e[:, 1]])
        new = lab.copy()
        np.minimum.at(new, e[:, 0], low)
        np.minimum.at(new, e[:, 1], low)
        new = new[new]
        if (new == lab).all():
            break
        lab = new
    s = np.empty(len(me.polygons), int)
    me.polygons.foreach_get("loop_start", s)
    v = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", v)
    return lab[v[s]]


def cells(mid, tri, want, most, least):
    """Halves the heaviest cell across its longer side until every one is light enough."""
    out = [np.arange(len(mid))]
    while len(out) < most:
        heavy = [(tri[c].sum(), k) for k, c in enumerate(out) if len(c) > 1 and tri[c].sum() > want and np.ptp(mid[c][:, :2], axis=0).max() > least]
        if not heavy:
            break
        c = out.pop(max(heavy)[1])
        p = mid[c][:, :2]
        ax = int(np.argmax(np.ptp(p, axis=0)))
        o = np.argsort(p[:, ax], kind="stable")
        w = np.cumsum(tri[c][o])
        k = int(np.clip(np.searchsorted(w, w[-1] / 2), 1, len(c) - 1))
        out += [c[o[:k]], c[o[k:]]]
    return out


for kind, (want, most, least, smooth) in SPLIT.items():
    done, say = [], []
    for o in sorted((q for q in bpy.data.objects if q.type == "MESH" and q.name.startswith(kind + "_")), key=lambda q: q.name):
        me, i = o.data, o.name[-2:]
        lab = parts(me)
        n = np.empty(len(me.polygons), int)
        me.polygons.foreach_get("loop_total", n)
        c = np.empty(len(me.polygons) * 3)
        me.polygons.foreach_get("center", c)
        c = c.reshape(-1, 3)
        _, at = np.unique(lab, return_inverse=True)
        tri = np.bincount(at, n - 2)
        mid = np.stack([np.bincount(at, c[:, k] * (n - 2)) / tri for k in range(3)], 1)
        sets = cells(mid, tri, want, most, least) if tri.sum() > want * 1.4 else [np.arange(len(tri))]
        say.append(len(sets))
        if len(sets) == 1:
            done.append(o)
            continue
        whole, name = me, o.name
        o.name = o.data.name = "was_" + name
        for k, s in enumerate(sets):
            q = o.copy()
            q.data = whole.copy()
            bpy.context.scene.collection.objects.link(q)
            keep = np.zeros(len(tri), bool)
            keep[s] = True
            b = bmesh.new()
            b.from_mesh(q.data)
            b.faces.ensure_lookup_table()
            bmesh.ops.delete(b, geom=[f for f, on in zip(b.faces, keep[at]) if not on], context="FACES")
            b.to_mesh(q.data)
            b.free()
            q.name = q.data.name = name if k == 0 else f"{kind}{k + 1}_{i}"
            done.append(q)
    for q in bpy.context.selected_objects:
        q.select_set(False)
    for q in done:
        q.hide_set(False)
        q.select_set(True)
    bpy.context.view_layer.objects.active = done[0]
    bpy.ops.export_scene.fbx(filepath=str(OUT / f"Village{kind}.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True,
                             use_mesh_modifiers=False, mesh_smooth_type=smooth, add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
    print("[split]", kind, len(done), "pieces", sum(sum(len(p.vertices) - 2 for p in q.data.polygons) for q in done), "triangles", say)
