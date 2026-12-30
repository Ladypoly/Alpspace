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
try:
    import scipy.spatial  # noqa: F401
except ImportError:  # Blender has none, and only bend.py's way back needs it
    import types
    sys.modules["scipy"], sys.modules["scipy.spatial"] = types.ModuleType("scipy"), types.ModuleType("scipy.spatial")
    sys.modules["scipy.spatial"].cKDTree = None
import bend  # noqa: E402
import json  # noqa: E402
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


def stray(k, src, lim):
    """Faces of a thinned copy that lie where nothing was: their numbers and how much they cover."""
    src.data.calc_loop_triangles()
    tree = BVHTree.FromPolygons([v.co for v in src.data.vertices], [t.vertices for t in src.data.loop_triangles])
    bad, area = [], 0
    for p in k.data.polygons:
        q = [k.data.vertices[v].co for v in p.vertices]
        n = min(12, 2 + int(math.sqrt(p.area)))
        if any((tree.find_nearest(q[0] * (1 - (a + b_) / n) + q[1] * (a / n) + q[-1] * (b_ / n))[3] or 0) > lim for a in range(n + 1) for b_ in range(n + 1 - a)):
            bad.append(p.index)
            area += p.area
    return bad, area


def far_stuff(prop, i, id_, more, melt):
    """The props of a section in few triangles."""
    if True:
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
        melt and bmesh.ops.dissolve_limit(b, angle_limit=math.radians(9), use_dissolve_boundaries=False, verts=list(plain), edges=[e for e in b.edges if e.verts[0] in plain], delimit={"NORMAL"})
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
            m.ratio, m.use_collapse_triangulate, m.vertex_group = min(.8, more * (4200 if i >= 50 or i in (35, 36) else 2600 if 31 <= i <= 34 else 1500) / n) if n > 500 else 1, True, "melt"
            only(k)
            bpy.ops.object.modifier_apply(modifier="d")
            return k, n
        bpy.data.objects.remove(k)
    return None, 0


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
        best = None
        for more, melt in ((1, True), (1, False), (1.5, False)):
            k, n = far_stuff(prop, i, id_, more, melt)
            if not k:
                break
            bad, area = stray(k, prop, 1.3)
            if best is None or area < best[3] * .6:
                best and bpy.data.objects.remove(best[0])
                best = (k, n, bad, area, more, melt)
            else:
                bpy.data.objects.remove(k)
            if best[3] < 12:
                break
        if best:
            k, n, bad, area, more, melt = best
            if bad and not 31 <= i <= 36:  # what is still wrong is a sheet between twigs: away with it
                b = bmesh.new()
                b.from_mesh(k.data)
                b.faces.ensure_lookup_table()
                bmesh.ops.delete(b, geom=[b.faces[j] for j in bad], context="FACES")
                b.to_mesh(k.data)
                b.free()
            print("[stray]", id_, "tris", tris(k), "thinning", more, melt, "wrong faces", len(bad), "area %.0f" % area)
            row += [n, tris(k)]
            done.append(k)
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


SEA, objs = float(S.base(c.FINISH)) - 62.0, []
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
rim += [(cx(z) - W + 4, z, (-1, 0)) for z in np.arange(Z1 - 4, Z0 + 3, -36)] + corner(cx(Z0) - W + 4, Z0 + 4, (-1, 0), (0, -1))
rim += [(cx(Z0) + u, Z0 + 3, (0, -1)) for u in np.linspace(-W + 4, W - 4, 15)] + corner(cx(Z0) + W - 4, Z0 + 4, (0, -1), (1, 0))
rim += [(cx(z) + W - 4, z, (1, 0)) for z in np.arange(Z0 + 4, Z1 - 3, 36)] + corner(cx(Z1) + W - 4, Z1 - 4, (1, 0), (0, 1))
rim += [(cx(Z1) + u, Z1 - 3, (0, 1)) for u in np.linspace(W - 4, -W + 4, 15)] + corner(cx(Z1) - W + 4, Z1 - 4, (0, 1), (-1, 0))
MZ = np.arange(Z0, Z1, 20.0)
WAY = bend.Bend(json.loads(Path(os.environ.get("DRAGON_BEND") or OUT / "bend.json").read_text())["turns"])
MIDS = WAY(np.array([cx(z) for z in MZ]), 0 * MZ, MZ)
LOW = np.array([np.asarray(S.rim(cx(z) + np.linspace(-W, W, 29), np.full(29, z))).min() for z in MZ])
steps = np.array([-3, 0, 20, 48, 90, 150, 240, 370, 560, 840, 1250, 1800, 2500.0])
P, C = np.zeros((len(rim), len(steps), 3)), np.zeros((len(rim), len(steps), 4)) + [0, 0, 0, 1]
for i, (x, z, d) in enumerate(rim):
    y0 = height(x, z) - .7
    for j, s in enumerate(steps):
        X, Z = x + d[0] * s, z + d[1] * s
        y = y0 - (.80 * s if s > 0 else 1.5 * (s < 0))
        y += 46 * smooth(30, 240, s) * (1 - 2.2 * abs(float(noise(X, Z, 230, 5)))) + 20 * smooth(14, 90, s) * (1 - 2.2 * abs(float(noise(X, Z, 92, 6)))) + 8 * smooth(6, 40, s) * float(noise(X, Z, 38, 7))
        P[i, j] = X, max(y, SEA - 40), Z
        if s > 0:  # the mountain winds: a flank never lies over another stretch of the run, it ends in the valley between them
            a_, _, b_ = WAY(X, 0.0, Z)
            far_ = np.hypot(MIDS[0] - a_, MIDS[2] - b_) + 9e9 * (np.abs(MZ - z) < 420)
            q = int(far_.argmin())
            if far_[q] < 1400:
                P[i, j, 1] = max(min(P[i, j, 1], LOW[q] - 9 + .75 * max(far_[q] - W - 20, 0)), SEA - 40)
objs.append(sheet("Flank", P, C, (10, 3, (0, 1, 0)), True))
R0 = np.concatenate([[0], 90 * 1.22 ** np.arange(0, 26)])  # the mist: rings round the foot of the run, finer near it
# the mountain itself in big faces, a few metres under the real one: from a kilometre off it stands in for the sections, which are not drawn that far
gz, gu = np.arange(Z0, Z1 + 1, (Z1 - Z0) / 130), np.array([-192, -140, -96, -62, -34, 0, 34, 62, 96, 140, 192.0])
Q, C2 = np.zeros((len(gz), len(gu), 3)), np.zeros((len(gz), len(gu), 4)) + [0, 0, 0, 1]
for i, z in enumerate(gz):
    for j, u in enumerate(gu):
        a, b_ = np.meshgrid(np.linspace(-22, 22, 5) + u, np.linspace(-22, 22, 5) + z)
        y = np.asarray(S.rim(np.vectorize(cx)(b_) + np.clip(a, -194, 194), np.clip(b_, Z0, Z1)))
        Q[i, j] = cx(z) + u, .5 * y.min() + .5 * y.mean() - 7, z
for q in range(4):
    a = slice(len(gz) * q // 4, min(len(gz) * (q + 1) // 4 + 1, len(gz)))
    objs.append(sheet(f"Ridge_{q}", Q[a], C2[a], (5, 5, (0, 1, 0))))
MID = np.array([cx(Z1 - 500), 0, Z1 - 500])
for q in range(4):  # four sectors, so that what is behind is not drawn
    A = np.linspace(q, q + 1, 13) * math.pi / 2
    X, Z = MID[0] + np.sin(A)[None, :] * R0[:, None], MID[2] + np.cos(A)[None, :] * R0[:, None]
    objs.append(sheet(f"Mist_{q}", np.stack([X, np.full_like(X, SEA), Z], -1), np.ones((*X.shape, 4)), (12, 6, (0, 1, 0))))
E_, A_ = np.meshgrid(np.radians([-12, -5, -1.5, 0, 2, 5, 9, 14, 20, 28, 38, 50, 65, 80, 90]), np.linspace(0, 2 * np.pi, 37), indexing="ij")  # the dome: unit directions, finer at the horizon
objs.append(sheet("Dome", np.stack([np.sin(A_) * np.cos(E_), np.sin(E_), np.cos(A_) * np.cos(E_)], -1), np.ones((*E_.shape, 4))))
export(OUT / "DragonSea.fbx", objs)
print("[sea]", {o.name: tris(o) for o in objs})
bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "output/dragon/sea.blend"), copy=True)
