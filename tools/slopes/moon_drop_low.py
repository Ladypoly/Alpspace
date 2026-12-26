"""What Moon Drop's snow looks like from far away, made from the finished build. Blender: -b output/moon_drop/moon_drop.blend --python tools/slopes/moon_drop_low.py
MoonFar.fbx: every section's snow in a fifth and in a fourteenth of its triangles, with a skirt; Unity thins out what stands on it by itself."""
import math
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
import moon_drop as c  # noqa: E402
S = c.S
OUT = Path(os.environ.get("MOON_OUT") or ROOT / "Assets/Alpspace/Moon")
scene = bpy.context.scene
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
B = lambda p: np.stack([-p[..., 0], -p[..., 2], p[..., 1]], -1)  # Unity to Blender axes


def only(*os):
    for q in bpy.context.selected_objects:
        q.select_set(False)
    for o in os:
        o.hide_set(False)
        o.select_set(True)
    bpy.context.view_layer.objects.active = os[0]


def copy(o, name):
    k = o.copy()
    k.data = o.data.copy()
    k.name = k.data.name = name
    scene.collection.objects.link(k)
    return k


def cut(o, ratio):
    if ratio >= 1:
        return
    only(o)
    m = o.modifiers.new("d", "DECIMATE")
    m.ratio, m.use_collapse_triangulate = ratio, True
    bpy.ops.object.modifier_apply(modifier="d")


def export(path, objs):
    only(*objs)
    bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=False,
                             mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")


done = []
def skirted(id_, name, ratio, deep):
    """The snow of a section in few triangles, its edges pulled down so that no gap shows beside a finer neighbour."""
    t = copy(bpy.data.objects["Terrain_" + id_], name + id_)
    cut(t, ratio)
    b = bmesh.new()
    b.from_mesh(t.data)
    r = bmesh.ops.extrude_edge_only(b, edges=[e for e in b.edges if e.is_boundary])
    for v in r["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z -= deep
    b.to_mesh(t.data)
    b.free()
    return t


for i in range(99):
    id_ = f"{i:02d}"
    if "Terrain_" + id_ not in bpy.data.objects:
        break
    done += [skirted(id_, "FarTerrain_", .20, 5), skirted(id_, "LowTerrain_", .07, 9)]
export(OUT / "MoonFar.fbx", done)
print("[low]", len(done), "meshes", sum(tris(o) for o in done), "triangles")
