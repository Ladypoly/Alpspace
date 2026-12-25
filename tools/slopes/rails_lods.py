"""Runaway Express from afar: two lighter versions of every 100 m. blender -b output/runaway_express/runaway_express.blend --python tools/slopes/rails_lods.py -> Assets/Alpspace/Rails/RailsFar.fbx
FarTerrain, FarStuff, FarBasalt: from about 150 m on, as the other mountains have them. DeepTerrain, DeepStuff: from about 550 m on; DeepStuff is everything that stands there in one piece, rock and settled snow drawn from plain spots of the trim sheet."""
import json
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "Assets/Alpspace/Rails"
scene = bpy.context.scene
SNOW_UV = (.5, 6.5 / 8)
SNOW = ((np.array([.939, .957, .979]) + .055) / 1.055) ** 2.4


def only(o):
    for q in bpy.context.selected_objects:
        q.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def copy(o, name):
    c = o.copy()
    c.data = o.data.copy()
    c.name = c.data.name = name
    scene.collection.objects.link(c)
    return c


tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)


def cut(o, want):
    if tris(o) <= want:
        return
    only(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = want / tris(o), True
    bpy.ops.object.modifier_apply(modifier="d")


def skirt(o, deep):
    b = bmesh.new()
    b.from_mesh(o.data)
    r = bmesh.ops.extrude_edge_only(b, edges=[e for e in b.edges if e.is_boundary])
    for v in r["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z -= deep
    b.to_mesh(o.data)
    b.free()


def sift(o, least, thin):
    """Leaves out loose parts nobody can make out from there."""
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.002)
    seen, kill = set(), []
    for v0 in b.verts:
        if v0 in seen:
            continue
        seen.add(v0)
        stack, part = [v0], []
        while stack:
            v = stack.pop()
            part.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        s = np.sort(np.ptp(np.array([v.co for v in part]), 0))
        if s[2] < least or s[1] < thin and s[2] < 14:
            kill += part
    bmesh.ops.delete(b, geom=kill, context="VERTS")
    b.to_mesh(o.data)
    b.free()


AXES = np.array([[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]], float)


class Source:
    """The full mesh, asked face by face what a coarse face over it should show. Decimation drags colours and pictures far outside their faces: black walls."""

    def __init__(self, o):
        me = o.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        vi, li = np.empty(n * 3, int), np.empty(n * 3, int)
        me.loop_triangles.foreach_get("vertices", vi), me.loop_triangles.foreach_get("loops", li)
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        uv = np.empty(len(me.loops) * 2, np.float32)
        me.uv_layers[0].data.foreach_get("uv", uv)
        self.p, self.uv, self.col = co.reshape(-1, 3)[vi].reshape(-1, 3, 3).astype(float), uv.reshape(-1, 2)[li].reshape(-1, 3, 2).astype(float), corner(me)[li].reshape(-1, 3, 4).mean(1)
        nn = np.cross(self.p[:, 1] - self.p[:, 0], self.p[:, 2] - self.p[:, 0])
        self.n = nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        lum = self.col[:, :3].mean(1)  # near by, dark iron lives from its glints and rivets; from afar it would only be a black hole
        self.col[:, :3] *= np.maximum(1, .30 / np.maximum(lum, .05))[:, None]
        big = np.linalg.norm(nn, axis=1) > .05
        self.trees = []
        for a in AXES:
            k = np.flatnonzero((self.n @ a > .35) & big)
            self.trees.append((BVHTree.FromPolygons(self.p[k].reshape(-1, 3).tolist(), np.arange(len(k) * 3).reshape(-1, 3).tolist()), k) if len(k) else None)

    def give(self, o):
        me = o.data
        uv, a = me.uv_layers[0].data, me.color_attributes[0].data
        assert len(a) == len(me.loops)
        for f in me.polygons:
            t = self.trees[int(np.argmax(AXES @ np.array(f.normal)))]
            hit = t[0].find_nearest(f.center) if t else (None,) * 4
            if hit[0] is None:
                continue
            k = t[1][hit[2]]
            p, q = self.p[k], self.uv[k]
            e = np.stack([p[1] - p[0], p[2] - p[0]], 1)
            lo, hi = q.min(0), q.max(0)
            m = (hi + lo) / 2
            for i in f.loop_indices:
                w = np.linalg.lstsq(e, np.array(me.vertices[me.loops[i].vertex_index].co) - p[0], rcond=None)[0]
                u = q[0] + w[0] * (q[1] - q[0]) + w[1] * (q[2] - q[0])
                # along the strip it may run on, across it stays within its band
                uv[i].uv = (float(np.clip(u[0], m[0] - 4, m[0] + 4)), float(np.clip(u[1], lo[1], hi[1])))
                a[i].color = self.col[k]


def paint(o, col):
    """One plain colour out of the trim sheet's snow; col per corner."""
    me = o.data
    uv = me.uv_layers[0]
    uv.data.foreach_set("uv", np.tile(np.float32(SNOW_UV), len(me.loops)))
    while len(me.color_attributes):
        me.color_attributes.remove(me.color_attributes[0])
    a = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    a.data.foreach_set("color", np.float32(np.concatenate([np.clip(col / SNOW, 0, 1), np.zeros((len(col), 1))], 1)).ravel())
    me.color_attributes.active_color = a


def corner(me, name=None):
    a = me.color_attributes[name] if name else me.color_attributes[0]
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    q = np.empty(len(a.data) * 4, np.float32)
    a.data.foreach_get("color", q)
    q = q.reshape(-1, 4)
    return q if len(q) == len(li) and a.domain == "CORNER" else q[li]


done, report = [], []
for i in range(99):
    if f"Terrain_{i:02d}" not in bpy.data.objects:
        break
    get = lambda k: bpy.data.objects.get(f"{k}_{i:02d}")
    for name, want, deep in (("FarTerrain", 640, 7), ("DeepTerrain", 200, 16)):
        t = copy(get("Terrain"), f"{name}_{i:02d}")
        cut(t, want)
        skirt(t, deep)
        done.append(t)
    row, parts = [i], []
    if get("Basalt"):
        k = copy(get("Basalt"), f"FarBasalt_{i:02d}")
        sift(k, 1.4, .5)
        cut(k, 450)
        if len(k.data.polygons):
            done.append(k)
            row.append(tris(k))
            d = copy(k, "part")
            cut(d, 160)
            c = corner(d.data)
            ice = c[:, 2:3]
            paint(d, np.where(ice > .3, SNOW, np.array([.14, .12, .12])))
            parts.append(d)
    if get("Props"):
        src = Source(get("Props"))
        k = copy(get("Props"), f"FarStuff_{i:02d}")
        sift(k, 1.1, .45)
        if len(k.data.polygons):
            cut(k, 1300)
            src.give(k)
            done.append(k)
            row.append(tris(k))
            d = copy(k, "part")
            cut(d, 290)
            src.give(d)
            parts.append(d)
    if get("FarRocks"):
        d = copy(get("FarRocks"), "part")
        cut(d, 180)
        n = np.empty(len(d.data.loops) * 3, np.float32)
        d.data.corner_normals.foreach_get("vector", n)
        w = np.clip((n.reshape(-1, 3)[:, 2:3] - .45) * 3, 0, 1)
        paint(d, SNOW * w + np.array([.17, .145, .14]) * (1 - w))
        parts.append(d)
    if parts:
        for q in bpy.context.selected_objects:
            q.select_set(False)
        for k in parts:
            k.data.materials.clear()
            while len(k.data.uv_layers) > 1:
                k.data.uv_layers.remove(k.data.uv_layers[-1])
            k.data.uv_layers[0].name = "UVMap"
            k.data.color_attributes[0].name = "Col"
            k.select_set(True)
        bpy.context.view_layer.objects.active = parts[-1]
        if len(parts) > 1:
            bpy.ops.object.join()
        o = bpy.context.view_layer.objects.active
        o.name = o.data.name = f"DeepStuff_{i:02d}"
        done.append(o)
        row.append(tris(o))
    report.append(row)
for q in bpy.context.selected_objects:
    q.select_set(False)
for o in done:
    o.select_set(True)
bpy.context.view_layer.objects.active = done[0]
bpy.ops.export_scene.fbx(filepath=str(OUT / "RailsFar.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                         bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
print("[far]", json.dumps(report), {k: sum(tris(o) for o in done if o.name.startswith(k)) for k in ("FarTerrain", "FarStuff", "FarBasalt", "DeepTerrain", "DeepStuff")})
