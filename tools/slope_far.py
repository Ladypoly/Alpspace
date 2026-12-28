"""Light far versions of every 100 m section, made from the finished slope. Blender: -b output/ember/ember.blend --python tools/slope_far.py -- Ember
Snow is decimated and gets a skirt against cracks; the bigger props become one light mesh; rocks bring their own light version."""
import json
import sys
from pathlib import Path
import bmesh
import bpy
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
PRE = sys.argv[-1] if "--" in sys.argv else "Village"
OUT = ROOT / "Assets/Alpspace" / PRE
scene = bpy.context.scene
SNOW_UV = (.5, 6.5 / 8)  # a plain spot on the trim sheet
srgb_lin = lambda c: ((c + .055) / 1.055) ** 2.4
SNOW = srgb_lin(np.array([.939, .957, .979])) * 1.15  # what that spot times the prop shader's brightness gives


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


def weld(o, dist=.002):
    b = bmesh.new()
    b.from_mesh(o.data)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=dist)
    return b


def cut(o, ratio):
    only(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = ratio, True
    bpy.ops.object.modifier_apply(modifier="d")


tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
done, report = [], []
for i in range(99):
    if f"Terrain_{i:02d}" not in bpy.data.objects:
        break
    t = copy(bpy.data.objects[f"Terrain_{i:02d}"], f"FarTerrain_{i:02d}")
    cut(t, .28)
    b = bmesh.new()
    b.from_mesh(t.data)
    edge = [e for e in b.edges if e.is_boundary]
    r = bmesh.ops.extrude_edge_only(b, edges=edge)
    for v in r["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z -= 7
    b.to_mesh(t.data)
    b.free()
    done.append(t)

    stone = bpy.data.objects.get(f"Basalt_{i:02d}")
    if stone:
        k = copy(stone, f"FarBasalt_{i:02d}")
        cut(k, min(1, max(700, min(2600, tris(k) * .16)) / max(1, tris(k))))  # a section under a cave roof needs more
        done.append(k)
    parts = []
    prop = bpy.data.objects.get(f"Props_{i:02d}")
    if prop:
        k = copy(prop, f"FarB_{i:02d}")
        b = weld(k)
        seen = set()
        kill = []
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
            if s[2] < 1.1 or s[1] < .45 and s[2] < 14:
                kill += part
        bmesh.ops.delete(b, geom=kill, context="VERTS")
        bmesh.ops.dissolve_degenerate(b, dist=.004, edges=b.edges)  # flat slivers can keep the decimate below busy for ever (Whiteout City, section 8)
        bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context="VERTS")
        b.to_mesh(k.data)
        k.data.validate()
        b.free()
        if len(k.data.polygons):
            cut(k, min(.5, 1900 / max(1, tris(k))))
            parts.append(k)
        else:
            bpy.data.objects.remove(k)
    if parts:
        for q in bpy.context.selected_objects:
            q.select_set(False)
        for k in parts:
            k.data.materials.clear()
            k.select_set(True)
        bpy.context.view_layer.objects.active = parts[0]
        if len(parts) > 1:
            bpy.ops.object.join()
        f = parts[0]
        f.name = f.data.name = f"FarStuff_{i:02d}"
        done.append(f)
        report.append((i, tris(t), tris(f)))
for q in bpy.context.selected_objects:
    q.select_set(False)
for o in done:
    o.select_set(True)
bpy.context.view_layer.objects.active = done[0]
bpy.ops.export_scene.fbx(filepath=str(OUT / f"{PRE}Far.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y",
                         bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
print("[far]", json.dumps(report), sum(r[1] + r[2] for r in report))
