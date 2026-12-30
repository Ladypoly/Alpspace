"""What Midnight Fair shows from far away, made from the finished build. blender -b output/midnight_fair/midnight_fair.blend --threads 4 --python tools/slopes/midnight_fair_far.py
FairFar.fbx: every 100 m of snow in few triangles, with a skirt. FairLand.fbx: the flanks of the mountain, which sink into the sea of clouds, and the dome that carries the night."""
import math, os, sys
from pathlib import Path
import bmesh, bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
ROOT = Path(__file__).resolve().parents[2]; sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import midnight_fair as c  # noqa: E402
try: import scipy.spatial
except ImportError: import types; sys.modules["scipy"] = types.ModuleType("scipy"); sys.modules["scipy.spatial"] = m_ = types.ModuleType("scipy.spatial"); m_.cKDTree = None  # Blender has none; only the way back needs it
import bend as bending  # noqa: E402
S = c.S; OUT = Path(os.environ.get("FAIR_OUT", ROOT / "Assets/Alpspace/Fair")); scene = bpy.context.scene
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); tris = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); B = lambda p: np.stack([-p[..., 0], -p[..., 2], p[..., 1]], -1)


def only(*os_):
    for q in bpy.context.selected_objects: q.select_set(False)
    for o in os_: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = os_[0]


def skirted(id_, name, ratio, deep):
    o = bpy.data.objects["Terrain_" + id_]; t = o.copy(); t.data = o.data.copy(); t.name = t.data.name = name + id_; scene.collection.objects.link(t); only(t); m = t.modifiers.new("d", "DECIMATE"); m.ratio, m.use_collapse_triangulate = ratio, True; bpy.ops.object.modifier_apply(modifier="d")
    b = bmesh.new(); b.from_mesh(t.data); r = bmesh.ops.extrude_edge_only(b, edges=[e for e in b.edges if e.is_boundary])
    for v in r["geom"]:
        if isinstance(v, bmesh.types.BMVert): v.co.z -= deep
    b.to_mesh(t.data); b.free(); return t


def export(path, objs):
    only(*objs); bpy.ops.export_scene.fbx(filepath=str(path), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")


def noise(x, y, size, seed=0):
    x, y = np.broadcast_arrays(np.asarray(x, float) / size, np.asarray(y, float) / size); g = np.random.default_rng(seed).uniform(-1, 1, (64, 64)); i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; u, v = u * u * (3 - 2 * u), v * v * (3 - 2 * v); f = lambda a, b: g[a % 64, b % 64]
    return (f(i, j) * (1 - u) + f(i + 1, j) * u) * (1 - v) + (f(i, j + 1) * (1 - u) + f(i + 1, j + 1) * u) * v


def sheet(name, P, col, look, closed=False):
    n, m = P.shape[:2]; K = np.arange(n * m).reshape(n, m); K = np.concatenate([K, K[:1]]) if closed else K; q = np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1).reshape(-1, 4); p = P.reshape(-1, 3)
    if look: f = q[look[0] * (m - 1) + look[1]]; q = q[:, ::-1] if np.cross(p[f[2]] - p[f[0]], p[f[3]] - p[f[1]]) @ np.array(look[2], float) > 0 else q
    me = bpy.data.meshes.new(name); me.from_pydata(B(p).tolist(), [], q.tolist()); me.update(); me.uv_layers.new(name="UVMap"); a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.asarray(col, np.float32).reshape(-1)); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); return o


done = [skirted(f"{i:02d}", n, r, d) for i in range(99) if f"Terrain_{i:02d}" in bpy.data.objects for n, r, d in (("FarTerrain_", .20, 6), ("LowTerrain_", .06, 10))]
export(OUT / "FairFar.fbx", done); print("[far]", {o.name: tris(o) for o in done})
dg = bpy.context.evaluated_depsgraph_get(); bvh = [BVHTree.FromObject(o, dg) for o in bpy.data.objects if o.name.startswith("Terrain_")]
def height(x, z):
    ys = [h.z for b in bvh for h in [b.ray_cast(Vector(B(np.array([x, 900.0, z]))), Vector((0, 0, -1)))[0]] if h is not None]; return max(ys) if ys else float(S.rim(x, z))
Z0, Z1, W = -80.0, c.Z1, 196; cx = lambda z: float(S.centre(z)); turn = np.linspace(0, math.pi / 2, 6)[1:-1]; corner = lambda x, z, a, b: [(x, z, (a[0] * math.cos(t) + b[0] * math.sin(t), a[1] * math.cos(t) + b[1] * math.sin(t))) for t in turn]
rim = [(cx(z) - W + 4, z, (-1, 0)) for z in np.arange(Z1 - 4, Z0 + 3, -48)] + corner(cx(Z0) - W + 4, Z0 + 4, (-1, 0), (0, -1)) + [(cx(Z0) + u, Z0 + 3, (0, -1)) for u in np.linspace(-W + 4, W - 4, 15)] + corner(cx(Z0) + W - 4, Z0 + 4, (0, -1), (1, 0)) + [(cx(z) + W - 4, z, (1, 0)) for z in np.arange(Z0 + 4, Z1 - 3, 48)] + corner(cx(Z1) + W - 4, Z1 - 4, (1, 0), (0, 1)) + [(cx(Z1) + u, Z1 - 3, (0, 1)) for u in np.linspace(W - 4, -W + 4, 15)] + corner(cx(Z1) - W + 4, Z1 - 4, (0, 1), (-1, 0))
steps = np.array([-3, 0, 18, 45, 85, 140, 210, 300.0]); P, C = np.zeros((len(rim), len(steps), 3)), np.ones((len(rim), len(steps), 4))
BD = bending.load(str(OUT)); lz = np.arange(Z0, Z1, 20.0); lx, lzz = BD(np.array([cx(a) for a in lz]), 0 * lz, lz)[0::2]; cut = 0
for i, (x, z, d) in enumerate(rim):
    y0 = height(x, z) - .7
    far = 1.0  # the mountain winds: a flank never lies over another stretch of the run, it ends in the valley between them
    for s in steps[2:]:
        bx, _, bz = BD(np.array([x + d[0] * s]), np.zeros(1), np.array([z + d[1] * s])); near = np.hypot(lx - bx, lzz - bz)[np.abs(lz - z) > W + 80 + s]
        if len(near) and near.min() < W + 40: far = max(.12, (s - 40) / 300); cut += 1; break
    for j, s in enumerate(steps * np.where(steps > 0, far, 1)):
        X, Z = x + d[0] * s, z + d[1] * s; P[i, j] = X, y0 - (.75 * s + .0011 * s * s if s > 0 else 1.5 * (s < 0)) + 16 * smooth(20, 120, s) * float(noise(X, Z, 90, 5)) + 6 * smooth(8, 40, s) * float(noise(X, Z, 33, 6)), Z; C[i, j, :2] = .92 + .1 * float(noise(X, Z, 60, 9)), float(smooth(60, 260, s + 30 * float(noise(X, Z, 70, 11))))
flank = sheet("Flank", P, C, (10, 3, (0, 1, 0)), True); E_, A_ = np.meshgrid(np.radians([-90, -60, -35, -20, -10, -4, 0, 3, 7, 12, 19, 28, 38, 50, 65, 80, 90]), np.linspace(0, 2 * np.pi, 41), indexing="ij")
dome = sheet("Dome", np.stack([np.sin(A_) * np.cos(E_), np.sin(E_), np.cos(A_) * np.cos(E_)], -1), np.ones((*E_.shape, 4)), None); export(OUT / "FairLand.fbx", [flank, dome]); print("[land] short flanks", cut, tris(flank), tris(dome))
