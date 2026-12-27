"""Unseen things riders feel, added to a mountain's <map>Solid.fbx where they would wedge in or come up through the snow. Nothing that is seen changes.
FILL: the hollow under something low, filled from the snow up, with a bow uphill that turns riders aside: (z, left, right, how high) from top to bottom, straight metres.
HANG: walls that hang from the edge of the snow round a gorge, so whoever is carried up out of it meets the edge and not the underside: (z from, z to, x from, x to, how far down).
Works on the file as it was before the first time (output/solid/<map>Solid.fbx), so it can be run again and again.
Blender: -b --factory-startup --python tools/slopes/solid_extra.py -- Dragon Rails ..."""
import shutil
import sys
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[2]
FILL = {"Dragon": [[(927, 1, 3, 2.6), (944, -12, 11, 2.6), (950, -12, 11, 1.4), (957, -11, 10, .3)]],
        "Rails": [[(1142, -58, -53, .05), (1150, -57.5, -53.5, 1), (1156, -57.2, -55, 3.6)]],  # up to the side lip of the trough
        "Abyss": [[(1106, -53, -50, 3), (1114, -52.5, -46, 4), (1124, -53, -41, 6), (1127, -53, -41, 6)]],  # past the blind corner on the left
        "Moon": [[(1290, 1, 6, 7), (1298, 4, 8, 11), (1308, 4, 8, 9)]]}  # the thin leg of the wreck, whose two skins cross
HANG = {"Rails": [(846, 1040, -75, 45, 26)]}
E = lambda p: (-p[0], -p[2], p[1])  # the game's x, y, z -> Blender


def load(path):
    was = set(bpy.data.objects)
    bpy.ops.import_scene.fbx(filepath=str(path))
    return sorted((o for o in bpy.data.objects if o not in was and o.type == "MESH"), key=lambda o: o.name)


def points(o):
    return np.array([o.matrix_world @ v.co for v in o.data.vertices])


for name in sys.argv[sys.argv.index("--") + 1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    folder = ROOT / f"Assets/Alpspace/{name}"
    solid, first = folder / f"{name}Solid.fbx", ROOT / f"output/solid/{name}Solid.fbx"
    if not first.exists():
        first.parent.mkdir(exist_ok=True)
        shutil.copy2(solid, first)
    snow = load(folder / f"{name}Terrain.fbx")
    V, F, k = [], [], 0
    for o in snow:
        p = points(o)
        V.append(p)
        F += [[k + i for i in f.vertices] for f in o.data.polygons]
        k += len(p)
    V = np.concatenate(V)
    tree = BVHTree.FromPolygons([Vector(v) for v in V], F)
    def ground(x, z):  # where the snow has a hole under a rock: the height of the nearest snow
        hit = tree.ray_cast(Vector((-x, -z, 900)), Vector((0, 0, -1)))[0]
        return (hit or min((tree.ray_cast(Vector((-x - d, -z, 900)), Vector((0, 0, -1)))[0] or Vector((1e9, 0, 0)) for d in np.linspace(-8, 8, 33)), key=lambda q: abs(q.x + x))).z

    new = []  # points, faces, z in the game
    for shape in FILL.get(name, ()):
        t = np.array(shape, float)
        zs = np.linspace(t[0, 0], t[-1, 0], max(2, round((t[-1, 0] - t[0, 0]) / 2.5) + 1))
        for a, b in zip(zs[:-1], zs[1:]):
            q = []
            for z in (a, b):
                l, r, h = (np.interp(z, t[:, 0], t[:, i]) for i in (1, 2, 3))
                for x in np.linspace(l, r, 5):
                    g = ground(x, z)
                    q += [(-x, -z, g - 1.5), (-x, -z, g + h)]
            bm = bmesh.new()
            for v in q:
                bm.verts.new(v)
            got = bmesh.ops.convex_hull(bm, input=bm.verts)
            bmesh.ops.delete(bm, geom=[v for v in set(got["geom_interior"] + got["geom_unused"]) if isinstance(v, bmesh.types.BMVert)], context="VERTS")
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            bm.verts.index_update()
            new.append(([tuple(v.co) for v in bm.verts], [tuple(v.index for v in f.verts) for f in bm.faces], (a + b) / 2))
            bm.free()
    for z0, z1, x0, x1, down in HANG.get(name, ()):
        key = {}
        at = np.array([key.setdefault(tuple(np.round(v, 2)), len(key)) for v in V])
        edge = {}
        for f in F:
            for i in range(len(f)):
                a, b = f[i], f[(i + 1) % len(f)]
                edge.setdefault(tuple(sorted((at[a], at[b]))), []).append((a, b))
        n = 0
        for (a, b), in (e for e in edge.values() if len(e) == 1):
            m = (V[a] + V[b]) / 2
            if not (z0 < -m[1] < z1 and x0 < -m[0] < x1):
                continue
            low = np.array([0, 0, -float(down)])
            new.append(([tuple(V[b]), tuple(V[a]), tuple(V[a] + low), tuple(V[b] + low)], [(0, 1, 2, 3)], -m[1]))  # looks away from the snow it hangs on
            n += 1
        print("[extra]", name, "walls", n)
    objs = load(first)
    for o in objs:  # the game reads the points of the mesh alone: nothing may be left in the object's own turn and scale
        w = o.matrix_world.copy()
        o.data.transform(w)
        if w.determinant() < 0:
            o.data.flip_normals()
        o.parent = None
        o.matrix_world.identity()
    bpy.context.view_layer.update()
    span = [(-points(o)[:, 1].max(), -points(o)[:, 1].min(), o) for o in objs]
    for pts, faces, z in new:
        o = min(span, key=lambda s: max(s[0] - z, z - s[1], 0) + abs((s[0] + s[1]) / 2 - z) * .001)[2]
        m, w = o.data, o.matrix_world.inverted()
        bm = bmesh.new()
        bm.from_mesh(m)
        vs = [bm.verts.new(w @ Vector(p)) for p in pts]
        for f in faces:
            bm.faces.new([vs[i] for i in f])
        bm.to_mesh(m)
        bm.free()
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=str(solid), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
    print("[extra]", name, "pieces added", len(new), "->", solid.name)
