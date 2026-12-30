"""What The Frozen Wave shows from far away, made from the finished build. Blender: -b output/long_wave/build/frozen_wave.blend --python tools/slopes/frozen_wave_far.py
WaveFar.fbx: every 100 m section in few triangles (snow with a skirt, waves without their claws, the bigger built things as one mesh).
WaveSea.fbx: the flanks of the mountain, the frozen sea round it with great breakers far out, and the dome that carries the sky."""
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
import frozen_wave as c  # noqa: E402
S = c.S
OUT = Path(os.environ.get("WAVE_OUT") or ROOT / "Assets/Alpspace/Wave")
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
SPOUT = (39, 40)  # the sections the waterspout stands in: it is seen from far off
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
    big = bpy.data.objects.get("BigIce_" + id_)
    if big:
        k = copy(big, "FarBasalt_" + id_)
        n = tris(k)
        cut(k, min(1, max(700, min(2200, n * .17)) / n))
        k2 = copy(big, "LowBasalt_" + id_)  # from 400 m on
        cut(k2, min(1, max(500, min(2400 if i in SPOUT else 1000, n * .07 * (2 if i in SPOUT else 1))) / n))
        row += [n, tris(k), tris(k2)]
        done += [k, k2]
    prop = bpy.data.objects.get("Props_" + id_)
    if prop:
        k = copy(prop, "FarStuff_" + id_)
        b = bmesh.new()
        b.from_mesh(k.data)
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
            if s[2] < 1.5 or s[1] < .40 and s[2] < 5:
                kill += part
        bmesh.ops.delete(b, geom=kill, context="VERTS")
        b.to_mesh(k.data)
        b.free()
        if len(k.data.polygons):
            n = tris(k)
            cut(k, min(.8, (5200 if i in (8, 9) else 2800) / n) if n > 500 else 1)
            row += [n, tris(k)]
            done.append(k)
        else:
            bpy.data.objects.remove(k)
    report.append(row)
# from 700 m on: three sections in one mesh, in the open sea's own material, which needs no light sheet. Colour as there: how thin, foam, sun, 1 for our own mountain. It lies a little lower, so nothing fights where both show
FEW = [int(o.name[-2:]) for o in bpy.data.objects if o.name.startswith("Terrain_")]
for k in range(0, max(FEW) + 1, 3):
    V_, F_, C_, k0 = [], [], [], 0
    for i in range(k, min(k + 3, max(FEW) + 1)):
        for kind, want in (("Terrain_", 300), ("BigIce_", 1200 if i in SPOUT else 380)):
            src = bpy.data.objects.get(f"{kind}{i:02d}")
            if not src:
                continue
            o = copy(src, "tmp")
            cut(o, min(1, want / max(tris(o), 1)))
            me = o.data
            v = np.array([q.co for q in me.vertices]) - [0, 0, 1.6]
            col = np.tile([.12, .12, 1.0, 1.0], (len(v), 1))
            if kind == "BigIce_":
                at = me.color_attributes[0]
                raw = np.array([q.color for q in at.data])
                li = np.array([q.vertex_index for q in me.loops])
                if at.domain == "POINT":
                    c_ = raw
                else:
                    c_ = np.zeros((len(v), 4))
                    c_[li] = raw
                col = np.stack([.85 * (1 - c_[:, 0]) ** 1.5, np.clip(c_[:, 1] * 1.1, 0, 1), c_[:, 2], np.ones(len(v))], 1)
            V_.append(v), C_.append(col)
            F_ += [tuple(int(e) + k0 for e in f.vertices) for f in me.polygons]
            k0 += len(v)
            bpy.data.objects.remove(o)
    me = bpy.data.meshes.new(f"Rest_{k // 3:02d}")
    me.from_pydata(np.concatenate(V_).tolist(), [], F_)
    me.update()
    me.uv_layers.new(name="UVMap")
    me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.concatenate(C_).astype(np.float32).reshape(-1))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    o = bpy.data.objects.new(me.name, me)
    scene.collection.objects.link(o)
    done.append(o)
print("[far] rest", [tris(o) for o in done if o.name.startswith("Rest")])
export(OUT / "WaveFar.fbx", done)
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


SEA, objs = -573.0 + float(S.base(c.FINISH)) + 562.5, []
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
rim += [(cx(z) - W + 4, z, (-1, 0)) for z in np.arange(Z1 - 4, Z0 + 3, -34)] + corner(cx(Z0) - W + 4, Z0 + 4, (-1, 0), (0, -1))
rim += [(cx(Z0) + u, Z0 + 3, (0, -1)) for u in np.linspace(-W + 4, W - 4, 15)] + corner(cx(Z0) + W - 4, Z0 + 4, (0, -1), (1, 0))
rim += [(cx(z) + W - 4, z, (1, 0)) for z in np.arange(Z0 + 4, Z1 - 3, 34)] + corner(cx(Z1) + W - 4, Z1 - 4, (1, 0), (0, 1))
rim += [(cx(Z1) + u, Z1 - 3, (0, 1)) for u in np.linspace(W - 4, -W + 4, 15)] + corner(cx(Z1) - W + 4, Z1 - 4, (0, 1), (-1, 0))
steps = np.array([-3, 0, 45, 140, 330, 680, 1150, 1700.0])
P, C = np.zeros((len(rim), len(steps), 3)), np.zeros((len(rim), len(steps), 4)) + [.12, .12, 1, 1]
for i, (x, z, d) in enumerate(rim):
    y0 = height(x, z) - .7
    for j, s in enumerate(steps):
        X, Z = x + d[0] * s, z + d[1] * s
        y = y0 - (.86 * s + .0004 * s * s if s > 0 else 1.5 * (s < 0)) + 26 * smooth(30, 220, s) * float(noise(X, Z, 150, 5)) + 9 * smooth(10, 60, s) * float(noise(X, Z, 47, 6))
        P[i, j] = X, max(y, SEA - 12), Z
objs.append(sheet("Flank", P, C, (10, 3, (0, 1, 0)), True))
R0 = np.concatenate([[0], 70 * 1.21 ** np.arange(0, 28)])  # the sea: rings round the harbour, finer near it
MID = np.array([cx(Z1), 0, c.FINISH - 40])


def swell(x, z):
    """Long waves that run to the shore, sharp at their crests."""
    far = np.hypot(x - MID[0], z - MID[2])
    y = 0
    for k, (a, L, w) in enumerate(((-.12, 210, 1.0), (.35, 131, .55), (-.62, 83, .30))):
        ph = (z * math.cos(a) + x * math.sin(a)) / L + 1.3 * noise(x, z, 400, 20 + k)
        t = 1 - np.abs((ph % 1) * 2 - 1)
        y = y + w * (t ** 2.2 * 1.6 - .5) * (1 + .7 * noise(x, z, 260, 30 + k)) * np.clip(L / np.maximum(far * .09, 1), 0, 1)
    return (3 + 13 * smooth(250, 900, far)) * y


for q in range(6):  # six sectors, so that what is behind is not drawn
    A = np.linspace(q, q + 1, 12) * math.pi / 3
    X, Z = MID[0] + np.sin(A)[None, :] * R0[:, None], MID[2] + np.cos(A)[None, :] * R0[:, None]
    Y = SEA + swell(X, Z)
    Y = np.where((np.abs(X - MID[0]) < 214) & (Z < Z1 + 18) & (Z > Z0), SEA - 14, Y)
    crest = np.clip((Y - SEA) / 16, 0, 1)
    objs.append(sheet(f"Sea_{q}", np.stack([X, Y, Z], -1), np.stack([.10 + .75 * crest ** 1.5, .10 + .55 * crest ** 2, np.ones_like(crest), np.zeros_like(crest)], -1), (12, 6, (0, 1, 0))))


def breaker(name, x, z, yaw, L, H, seed):
    """One of the storm's great waves, far out: back, crest, thrown lip and hollow face, highest in the middle."""
    n, a = 22, math.radians(yaw)
    s = np.linspace(-1, 1, n)
    env = np.clip(1 - np.abs(s) ** 2.4, 0, 1) ** .8 * (1 + .16 * noise(s * 9, 0 * s, 1, seed)) + .02
    curl = smooth(.35, .8, env)[:, None, None]
    flat = np.array([(-3.4, 0), (-2.3, .12), (-1.4, .36), (-.75, .68), (-.30, .90), (.0, 1.0), (.18, 1.0), (.26, .93), (.10, .84), (-.10, .66), (-.16, .42), (-.05, .2), (.22, .05), (.7, .0)])
    pipe = np.array([(-3.4, 0), (-2.3, .12), (-1.4, .36), (-.75, .70), (-.25, .94), (.25, 1.04), (.72, .92), (.98, .62), (.80, .80), (.42, .88), (.05, .74), (-.14, .44), (.12, .12), (.8, .0)])
    pr = flat[None] * (1 - curl) + pipe[None] * curl  # across, for one metre of height
    h, m = (env * H)[:, None], pr.shape[1]
    u = pr[..., 0] * h + 10 * noise(s * 6, s * 0, 1, seed + 1)[:, None] + 26 * (s ** 2)[:, None]
    y = pr[..., 1] * h - 9 + 1.5 * noise(s[:, None] * 24, pr[..., 0] * 3, 1, seed + 2)
    v = (s * L / 2)[:, None] + 0 * u
    thin = np.array([.05, .06, .1, .2, .45, .8, 1, 1, .95, .75, .45, .2, .1, .05])[None] * (.4 + .6 * env[:, None])
    foam = np.array([.1, .1, .15, .3, .55, .85, 1, 1, .8, .45, .3, .3, .6, .9])[None] * np.ones((n, 1))
    shade = np.array([1, 1, 1, 1, 1, 1, 1, .9, .6, .5, .45, .5, .8, 1.0])[None] * np.ones((n, 1))
    return sheet(name, np.stack([x + u * math.sin(a) + v * math.cos(a), SEA + y, z + u * math.cos(a) - v * math.sin(a)], -1), np.stack([thin, foam, shade, 0 * thin], -1), (n // 2, 1, (0, 1, 0)))


# they come from beyond the harbour, towards it
for k, q in enumerate(((-330, 2330, 168, 420, 74), (420, 2520, 196, 520, 92), (-900, 2900, 160, 640, 104), (90, 3150, 182, 720, 118), (1150, 2650, 212, 560, 84), (-1250, 1900, 118, 520, 78), (1350, 1500, 250, 560, 82), (-1000, 500, 80, 560, 86), (1250, 300, 285, 560, 80))):
    objs.append(breaker(f"Breaker_{k}", q[0], q[1] + c.K, *q[2:], 40 + k * 7))
E_, A_ = np.meshgrid(np.radians([-12, -5, -1.5, 0, 2, 5, 9, 14, 20, 28, 38, 50, 65, 80, 90]), np.linspace(0, 2 * np.pi, 37), indexing="ij")  # the dome: unit directions, finer at the horizon
objs.append(sheet("Dome", np.stack([np.sin(A_) * np.cos(E_), np.sin(E_), np.cos(A_) * np.cos(E_)], -1), np.ones((*E_.shape, 4))))
export(OUT / "WaveSea.fbx", objs)
print("[sea]", {o.name: tris(o) for o in objs})
