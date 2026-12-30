"""Runaway Express from afar: two lighter versions of every 100 m. blender -b output/runaway_express/runaway_express.blend --python tools/slopes/rails_lods.py -> Assets/Alpspace/Rails/RailsFar.fbx
FarTerrain, FarStuff, FarBasalt: from about 150 m on, as the other mountains have them. DeepTerrain, DeepStuff: from about 550 m on; DeepStuff is everything that stands there in one piece, rock and settled snow drawn from plain spots of the trim sheet.
Miles: from about 700 m on, five sections in one piece, sunk a little so that a nearer step always covers it. Rock takes its colours from the picture the near rock wears, face by face: stone stays dark, its caps stay white. With "-- <folder>" the file goes there instead."""
import json
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / (sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "Assets/Alpspace/Rails")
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


def cut(o, want, keep=0, least=3.0):
    """Fewer triangles. A big panel of two triangles costs the simplifier nothing and is the first thing it eats, and a house stands there without its front: up to keep triangles of such panels stay as they are."""
    if tris(o) <= want:
        return
    big = None
    if keep:
        b = bmesh.new()
        b.from_mesh(o.data)
        b.faces.ensure_lookup_table()
        size, seen = [], set()
        for f0 in b.faces:
            if f0 in seen:
                continue
            seen.add(f0)
            stack, part = [f0], []
            while stack:
                f = stack.pop()
                part.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g not in seen:
                            seen.add(g)
                            stack.append(g)
            n = sum(len(f.verts) - 2 for f in part)
            size.append((sum(f.calc_area() for f in part) / n, n, [f.index for f in part]))
        hold, left = set(), keep
        for a, n, part in sorted(size, key=lambda q: -q[0]):
            if a >= least and n <= left:
                hold.update(part)
                left -= n
        b.free()
        if hold:
            big = copy(o, "big")
            for q, out in ((big, lambda k: k not in hold), (o, lambda k: k in hold)):
                b = bmesh.new()
                b.from_mesh(q.data)
                b.faces.ensure_lookup_table()
                bmesh.ops.delete(b, geom=[f for f in b.faces if out(f.index)], context="FACES")
                b.to_mesh(q.data)
                b.free()
            want = max(60, want - (keep - left))
    if tris(o) > want:
        shrink(o, want)
    if big:
        only(o)
        big.select_set(True)
        bpy.ops.object.join()


def shrink(o, want):
    only(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = want / tris(o), True
    bpy.ops.object.modifier_apply(modifier="d")


def skirt(o, deep, ends=False):
    """ends: only where one piece follows another down the hill, not along its sides."""
    b = bmesh.new()
    b.from_mesh(o.data)
    r = bmesh.ops.extrude_edge_only(b, edges=[e for e in b.edges if e.is_boundary and (not ends or abs(e.verts[0].co.x - e.verts[1].co.x) > 2 * abs(e.verts[0].co.y - e.verts[1].co.y))])
    for v in r["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z -= deep
    b.to_mesh(o.data)
    b.free()


def biggest(o, want):
    """Of loose parts that no simplifier can thin further, the ones that show most for their triangles, until the budget is spent."""
    b = bmesh.new()
    b.from_mesh(o.data)
    seen, all_ = set(), []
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
        all_.append((s[1] * s[2], sum(len(f.verts) - 2 for f in {f for v in part for f in v.link_faces}), part))
    left, kill = want, []
    for area, t, part in sorted(all_, key=lambda q: -q[0]):
        if t <= left:
            left -= t
        else:
            kill += part
    bmesh.ops.delete(b, geom=kill, context="VERTS")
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

    def __init__(self, o, lift=.30):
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
        self.col[:, :3] *= np.maximum(1, lift / np.maximum(lum, .05))[:, None]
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


class Stone:
    """The rock of the step before with its picture: what a coarse face over it should look like, corner by corner, a little drawn in so that neighbours stay apart."""
    pic = None

    def __init__(self, o):
        if Stone.pic is None:
            im = bpy.data.images.load(str(ROOT / "Assets/Alpspace/Village/Crag.png"))
            w, h = im.size
            q = np.empty(w * h * 4, np.float32)
            im.pixels.foreach_get(q)
            q = q.reshape(h, w, 4)
            q[..., :3] = np.where(q[..., :3] <= .04045, q[..., :3] / 12.92, ((q[..., :3] + .055) / 1.055) ** 2.4)
            k = max(1, w // 256)
            # stone and the picture's own snow kept apart: mixed over a patch they make a pale grey that is neither
            q = q.reshape(h // k, k, w // k, k, 4)
            white = np.clip((q[..., :3].mean(-1) - .42) / .2, 0, 1)
            dark = (1 - white + 1e-3)[..., None]
            Stone.pic = np.concatenate([(q[..., :3] * dark).sum((1, 3)) / dark.sum((1, 3)), q[..., 3:].mean((1, 3)), white.mean((1, 3))[..., None]], -1)
        me = o.data
        me.calc_loop_triangles()
        n = len(me.loop_triangles)
        vi, li = np.empty(n * 3, int), np.empty(n * 3, int)
        me.loop_triangles.foreach_get("vertices", vi), me.loop_triangles.foreach_get("loops", li)
        co, uv = np.empty(len(me.vertices) * 3, np.float32), np.empty(len(me.loops) * 2, np.float32)
        me.vertices.foreach_get("co", co), me.uv_layers[0].data.foreach_get("uv", uv)
        self.p, self.uv, self.foot = co.reshape(-1, 3)[vi].reshape(-1, 3, 3).astype(float), uv.reshape(-1, 2)[li].reshape(-1, 3, 2).astype(float), corner(me)[li].reshape(-1, 3, 4)[..., 1]  # green: the snow drifted over its foot
        nn = np.cross(self.p[:, 1] - self.p[:, 0], self.p[:, 2] - self.p[:, 0])
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        self.trees = []
        for a in AXES:
            k = np.flatnonzero(nn @ a > .3)
            self.trees.append((BVHTree.FromPolygons(self.p[k].reshape(-1, 3).tolist(), np.arange(len(k) * 3).reshape(-1, 3).tolist()), k) if len(k) else None)

    def at(self, p, n):
        t = self.trees[int(np.argmax(AXES @ n))]
        hit = t[0].find_nearest(Vector(p)) if t else (None,) * 4
        if hit[0] is None:
            return None
        k = t[1][hit[2]]
        q = self.p[k]
        w = np.linalg.lstsq(np.stack([q[1] - q[0], q[2] - q[0]], 1), np.array(hit[0]) - q[0], rcond=None)[0]
        w = np.array([1 - w.sum(), *w])
        u, foot, m = w @ self.uv[k], float(w @ self.foot[k]), Stone.pic.shape[0]
        c = Stone.pic[int(u[1] * m) % m, int(u[0] * m) % m]
        d = np.clip((foot + (c[3] - .7) * .5 - .25) / .5, 0, 1)
        d = d * d * (3 - 2 * d)
        cap = np.clip((c[4] * .55 + max(n[2], 0) * .75 - .52) / .22, 0, 1)  # what lies flat wears a cap, what stands is bare
        d = max(d * np.clip((n[2] + .1) / .45, 0, 1), cap)
        return (c[:3] * (1 - d) + np.array([.92, .94, .97]) * d) * min(1, .35 + .75 * c[3])

    def give(self, o):
        """Colours for all corners, faces flat."""
        me = o.data
        col = np.tile(np.array([.2, .18, .18]), (len(me.loops), 1))
        for f in me.polygons:
            c, nf = np.array(f.center), np.array(f.normal)
            for i in f.loop_indices:
                q = self.at(np.array(me.vertices[me.loops[i].vertex_index].co) * .6 + c * .4, nf)
                if q is not None:
                    col[i] = q
        paint(o, col)
        me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
        me.normals_split_custom_set([tuple(f.normal) for f in me.polygons for _ in f.loop_indices])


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


done, report, miles = [], [], {}
for i in range(99):
    if f"Terrain_{i:02d}" not in bpy.data.objects:
        break
    get = lambda k: bpy.data.objects.get(f"{k}_{i:02d}")
    for name, want, deep in (("FarTerrain", 640, 7), ("DeepTerrain", 200, 16)):
        t = copy(get("Terrain"), f"{name}_{i:02d}")
        cut(t, want)
        if name == "DeepTerrain":
            miles.setdefault(i // 5, ([], []))[0].append(copy(get("Terrain"), "part"))
        skirt(t, deep)
        done.append(t)
    row, parts = [i], []
    if get("Basalt"):
        k = copy(get("Basalt"), f"FarBasalt_{i:02d}")
        sift(k, 1.4, .5)
        cut(k, 380)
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
            cut(k, 1120, 420)
            src.give(k)
            done.append(k)
            row.append(tris(k))
            d = copy(k, "part")
            sift(d, 2.4, .45)
            cut(d, 265, 110, 8.0)
            biggest(d, 320)
            src.give(d)
            parts.append(d)
    if get("FarRocks"):
        d = copy(get("FarRocks"), "part")
        look = Stone(d)
        cut(d, 220)
        look.give(d)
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
        miles[i // 5][1].append(copy(o, "part"))
        row.append(tris(o))
    report.append(row)


def joined(parts):
    for q in bpy.context.selected_objects:
        q.select_set(False)
    for m in parts:
        m.data.materials.clear()
        while len(m.data.uv_layers) > 1:
            m.data.uv_layers.remove(m.data.uv_layers[-1])
        m.data.uv_layers[0].name = "UVMap"
        if m.data.color_attributes:
            m.data.color_attributes[0].name = "Col"
        m.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


for k, (ground, stuff) in miles.items():
    g = joined(ground)  # welded before it is thinned: no slit of sky between two sections
    b = bmesh.new()
    b.from_mesh(g.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.02)
    b.to_mesh(g.data)
    b.free()
    cut(g, 44 * len(ground))
    skirt(g, 14, True)
    paint(g, np.tile(SNOW, (len(g.data.loops), 1)))
    parts = [g]
    if stuff:
        m = joined(stuff)
        look = Source(m, 0)
        want = 60 * len(stuff)
        for least in (4, 5.5, 8, 12, 18, 26):  # from 700 m on: the big things, as many as there is room for
            if tris(m) > want * 1.15:
                sift(m, least, .5)
                cut(m, want)
        biggest(m, int(want * 1.15))
        look.give(m)
        parts.append(m)
    sizes = [tris(q) for q in parts]
    o = joined(parts)
    o.name = o.data.name = f"Miles_{k:02d}"
    for v in o.data.vertices:
        v.co.z -= 5
    done.append(o)
    print("[mile]", k, "ground and stuff", sizes)
for q in bpy.context.selected_objects:
    q.select_set(False)
for o in done:
    o.select_set(True)
bpy.context.view_layer.objects.active = done[0]
bpy.ops.export_scene.fbx(filepath=str(OUT / "RailsFar.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                         bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
print("[far]", json.dumps(report), {k: sum(tris(o) for o in done if o.name.startswith(k)) for k in ("FarTerrain", "FarStuff", "FarBasalt", "DeepTerrain", "DeepStuff", "Miles")})
