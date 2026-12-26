"""What Dragon's Rest shows from far away, made from the finished build. Blender: -b output/dragon_rest/dragon_rest.blend --python tools/slopes/dragon_rest_far.py
DragonFar.fbx: every 100 m section in few triangles (snow with a skirt, the bones once more thinned, the bigger built things as one mesh).
DragonSea.fbx: the flanks of the mountain, the sea of mist round it, and the dome that carries the sky."""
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
import dragon_rest as c  # noqa: E402
S = c.S
OUT = Path(os.environ.get("DRAGON_OUT") or ROOT / "Assets/Alpspace/Dragon")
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


done, report = [], []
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
    t, t2 = skirted(id_, "FarTerrain_", .20, 7), skirted(id_, "LowTerrain_", .07, 12)
    row = [i, tris(t), tris(t2)]
    done += [t, t2]
    far = bpy.data.objects.get("FarBones_" + id_)
    if far:  # from 400 m on
        k = copy(far, "LowBones_" + id_)
        n = tris(k)
        cut(k, min(1, max(260, n * .42) / n))
        row += [n, tris(k)]
        done.append(k)
    prop = bpy.data.objects.get("Props_" + id_)
    if prop:
        k = copy(prop, "FarStuff_" + id_)
        b = bmesh.new()
        b.from_mesh(k.data)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=.002)
        seen, kill, plain = set(), [], set()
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
            if s[2] < 1.5 or s[1] < .40 and s[2] < 5:
                kill += part
            elif s[1] > 1.2 and len(part) < 260:  # roofs and walls: flat faces melt together, no edge moves
                plain.update(part)
        bmesh.ops.dissolve_limit(b, angle_limit=math.radians(9), use_dissolve_boundaries=False, verts=list(plain), edges=[e for e in b.edges if e.verts[0] in plain], delimit={"NORMAL"})
        g_ = k.vertex_groups.new(name="melt")
        lay = b.verts.layers.deform.verify()
        for v in b.verts:
            v[lay][g_.index] = 0.0 if v in plain else 1.0
        bmesh.ops.delete(b, geom=[v for v in kill if v.is_valid], context="VERTS")
        b.to_mesh(k.data)
        b.free()
        if len(k.data.polygons):
            n = tris(k)
            m = k.modifiers.new("d", "DECIMATE")
            m.ratio, m.use_collapse_triangulate, m.vertex_group = min(.8, (4200 if i in (16, 17, 18) else 1900) / n) if n > 500 else 1, True, "melt"
            only(k)
            bpy.ops.object.modifier_apply(modifier="d")
            row += [n, tris(k)]
            done.append(k)
        else:
            bpy.data.objects.remove(k)
    report.append(row)
export(OUT / "DragonFar.fbx", done)
print("[far]", report, sum(tris(o) for o in done))


# ---- the sea ------------------------------------------------------------------------------------------
def noise(x, y, size, seed=0):
    """Soft bumps, -1 to 1."""
    x, y = np.broadcast_arrays(np.asarray(x, float) / size, np.asarray(y, float) / size)
    g = np.random.default_rng(seed).uniform(-1, 1, (64, 64))
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    u, v = x - i, y - j
    u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v)
    f = lambda a, b: g[a % 64, b % 64]
    return (f(i, j) * (1 - u) + f(i + 1, j) * u) * (1 - v) + (f(i, j + 1) * (1 - u) + f(i + 1, j + 1) * u) * v


def sheet(name, P, col, look=None, closed=False):
    """A grid of points as a mesh. look: (row, column, direction) of a face and where it must look."""
    n, m = P.shape[:2]
    K = np.arange(n * m).reshape(n, m)
    if closed:
        K = np.concatenate([K, K[:1]])
    q = np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1).reshape(-1, 4)
    p = P.reshape(-1, 3)
    if look:
        f = q[look[0] * (m - 1) + look[1]]
        if np.cross(p[f[2]] - p[f[0]], p[f[3]] - p[f[1]]) @ np.array(look[2], float) > 0:  # Unity's hand: clockwise is the front
            q = q[:, ::-1]
    me = bpy.data.meshes.new(name)
    me.from_pydata(B(p).tolist(), [], q.tolist())
    me.update()
    me.uv_layers.new(name="UVMap")
    a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    a.data.foreach_set("color", np.asarray(col, np.float32).reshape(-1))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


SEA, objs = -668.0, []
dg = bpy.context.evaluated_depsgraph_get()
bvh = [BVHTree.FromObject(o, dg) for o in bpy.data.objects if o.name.startswith("Terrain_")]


def height(x, z):
    p = Vector(B(np.array([x, 900.0, z])))
    ys = [h.z for b in bvh for h in [b.ray_cast(p, Vector((0, 0, -1)))[0]] if h is not None]
    return max(ys) if ys else float(S.rim(x, z))


Z0, Z1, W = c.Z0, c.Z1, 196
cx = lambda z: float(S.centre(z))
rim, turn = [], np.linspace(0, math.pi / 2, 6)[1:-1]  # the mountain's edge all the way round, and which way out is
corner = lambda x, z, a, b: [(x, z, (a[0] * math.cos(t) + b[0] * math.sin(t), a[1] * math.cos(t) + b[1] * math.sin(t))) for t in turn]
rim += [(cx(z) - W + 4, z, (-1, 0)) for z in np.arange(Z1 - 4, Z0 + 3, -24)] + corner(cx(Z0) - W + 4, Z0 + 4, (-1, 0), (0, -1))
rim += [(cx(Z0) + u, Z0 + 3, (0, -1)) for u in np.linspace(-W + 4, W - 4, 15)] + corner(cx(Z0) + W - 4, Z0 + 4, (0, -1), (1, 0))
rim += [(cx(z) + W - 4, z, (1, 0)) for z in np.arange(Z0 + 4, Z1 - 3, 24)] + corner(cx(Z1) + W - 4, Z1 - 4, (1, 0), (0, 1))
rim += [(cx(Z1) + u, Z1 - 3, (0, 1)) for u in np.linspace(W - 4, -W + 4, 15)] + corner(cx(Z1) - W + 4, Z1 - 4, (0, 1), (-1, 0))
steps = np.array([-3, 0, 14, 34, 60, 95, 140, 200, 280, 390, 540, 760, 1000.0])
P, C = np.zeros((len(rim), len(steps), 3)), np.zeros((len(rim), len(steps), 4)) + [0, 0, 0, 1]
for i, (x, z, d) in enumerate(rim):
    y0 = height(x, z) - .7
    for j, s in enumerate(steps):
        X, Z = x + d[0] * s, z + d[1] * s
        y = y0 - (.80 * s if s > 0 else 1.5 * (s < 0))
        y += 46 * smooth(30, 240, s) * (1 - 2.2 * abs(float(noise(X, Z, 230, 5)))) + 20 * smooth(14, 90, s) * (1 - 2.2 * abs(float(noise(X, Z, 92, 6)))) + 8 * smooth(6, 40, s) * float(noise(X, Z, 38, 7))
        P[i, j] = X, max(y, SEA - 40), Z
objs.append(sheet("Flank", P, C, (10, 3, (0, 1, 0)), True))
R0 = np.concatenate([[0], 90 * 1.26 ** np.arange(0, 22)])  # the mist: rings round the foot of the run, finer near it
MID = np.array([cx(Z1), 0, 1300.0])
for q in range(4):  # four sectors, so that what is behind is not drawn
    A = np.linspace(q, q + 1, 13) * math.pi / 2
    X, Z = MID[0] + np.sin(A)[None, :] * R0[:, None], MID[2] + np.cos(A)[None, :] * R0[:, None]
    objs.append(sheet(f"Mist_{q}", np.stack([X, np.full_like(X, SEA), Z], -1), np.ones((*X.shape, 4)), (12, 6, (0, 1, 0))))
E_, A_ = np.meshgrid(np.radians([-12, -5, -1.5, 0, 2, 5, 9, 14, 20, 28, 38, 50, 65, 80, 90]), np.linspace(0, 2 * np.pi, 37), indexing="ij")  # the dome: unit directions, finer at the horizon
objs.append(sheet("Dome", np.stack([np.sin(A_) * np.cos(E_), np.sin(E_), np.cos(A_) * np.cos(E_)], -1), np.ones((*E_.shape, 4))))
export(OUT / "DragonSea.fbx", objs)
print("[sea]", {o.name: tris(o) for o in objs})
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "output/dragon/sea.blend"), copy=True)
