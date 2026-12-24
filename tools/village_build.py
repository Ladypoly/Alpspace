"""Builds the Village Run in headless Blender: terrain, rock, forest, village, chute, cables, baked light, FBX.

blender -b --factory-startup --python tools/village_build.py -- [--quick] [--no-bake] [--render]
"""
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import village_course as vc
from meshkit import Geo, frame, rock, rot_y

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUICK, BAKE, RENDER = "--quick" in ARGS, "--no-bake" not in ARGS, "--render" in ARGS
OUT, WORK = ROOT / "Assets/Alpspace/Village", ROOT / "output/village"
WORK.mkdir(parents=True, exist_ok=True)
CH, N = 100.0, 25
SUN = np.array([.55, -.42, -.72]) / np.linalg.norm([.55, -.42, -.72])  # the way light travels, Unity axes
T0 = time.time()


def say(*a):
    print("[village %5.0fs]" % (time.time() - T0), *a, flush=True)


def B(p):
    """Unity to Blender axes."""
    p = np.asarray(p, float)
    return np.stack([-p[..., 0], -p[..., 2], p[..., 1]], -1)


def chunk(z):
    return int(np.clip((z - 20) // CH, 0, N - 1))


bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def new_object(name, verts, faces, flip=True):
    m = bpy.data.meshes.new(name)
    f = [tuple(reversed(q)) for q in faces] if flip else faces
    m.from_pydata([tuple(v) for v in B(verts)], [], f)
    o = bpy.data.objects.new(name, m)
    scene.collection.objects.link(o)
    return o


def only(o):
    for q in bpy.context.selected_objects:
        q.select_set(False)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o


def material(name, build):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    build(n, l, out)
    return m


def flat(col):
    def f(n, l, out):
        d = n.new("ShaderNodeBsdfDiffuse")
        d.inputs[0].default_value = (*col, 1)
        l.new(d.outputs[0], out.inputs[0])
    return f


MAT = {k: material(k, flat(c)) for k, c in dict(Snow=(.86, .88, .92), Rock=(.30, .28, .29), Props=(.45, .33, .25), Trees=(.13, .18, .12)).items()}

# ---- terrain ---------------------------------------------------------------
du = 2.2 if QUICK else 1.1
side = np.concatenate([np.arange(0, 48, du), np.arange(48, 74, du * 2), np.arange(74, 110, 5), np.arange(110, 196, 12)])
us = np.concatenate([-side[:0:-1], side])
zs = np.arange(vc.Z0, vc.Z1 + .01, 2.0 if QUICK else 1.0)
U, Z = np.meshgrid(us, zs)
X = vc.centre(Z) + U
Y = vc.terrain(X, Z)
V = np.stack([X, Y, Z], -1).reshape(-1, 3)
nu, nz = len(us), len(zs)
idx = np.arange(nu * nz).reshape(nz, nu)
a, b, c, d = idx[:-1, :-1].ravel(), idx[:-1, 1:].ravel(), idx[1:, 1:].ravel(), idx[1:, :-1].ravel()
Q = np.stack([a, d, c, b], 1)  # up-facing in Unity axes: (z step) x (x step) = +y
terrain = new_object("Terrain", V, [tuple(q) for q in Q.tolist()])
say("terrain grid", len(V))
only(terrain)
# weight 1 collapses freely, lower weights cost more, and 0 would freeze a vertex altogether
vg = terrain.vertex_groups.new(name="cut")
w = np.clip(.3 + np.maximum(np.abs(U) - 30, 0) / 60, .3, 1).ravel()
for lvl in np.unique(np.round(w, 1)):
    vg.add(np.where(np.round(w, 1) == lvl)[0].tolist(), float(lvl), "REPLACE")
if "--sweep" in ARGS:
    only(terrain)
    for ratio in (.13, .17):
        for factor in (.002, .02, .1):
            o = terrain.copy()
            o.data = terrain.data.copy()
            scene.collection.objects.link(o)
            only(o)
            m = o.modifiers.new("d", "DECIMATE")
            m.ratio, m.vertex_group, m.vertex_group_factor, m.use_collapse_triangulate = ratio, "cut", factor, True
            bpy.ops.object.modifier_apply(modifier="d")
            t = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get())
            r = np.random.default_rng(3)
            res = []
            for lo, hi in ((0, 30), (30, 70), (70, 170)):
                z = r.uniform(30, 2480, 6000)
                x = vc.centre(z) + r.uniform(lo, hi, 6000) * r.choice([-1, 1], 6000)
                y = vc.terrain(x, z)
                e = []
                for q in zip(x, y, z):
                    h = t.ray_cast(Vector(B((q[0], q[1] + 60, q[2]))), Vector((0, 0, -1)), 200)[0]
                    e.append(9 if h is None else abs(h.z - q[1]))
                res.append([round(float(v), 2) for v in np.percentile(e, (50, 95, 99.5))])
            say("sweep", ratio, factor, len(o.data.polygons), res)
            bpy.data.objects.remove(o)
    sys.exit()
mod = terrain.modifiers.new("d", "DECIMATE")
mod.ratio = .28 if QUICK else .125
mod.vertex_group = "cut"
mod.vertex_group_factor = .02
mod.use_collapse_triangulate = True
bpy.ops.object.modifier_apply(modifier="d")
say("decimated to", len(terrain.data.polygons))
bvh = BVHTree.FromObject(terrain, bpy.context.evaluated_depsgraph_get())
TO_SUN = Vector(B(-SUN))


def lit(p):
    """Does the sun reach this point past the terrain?"""
    return bvh.ray_cast(Vector(B(p)) + TO_SUN * .5, TO_SUN, 900)[0] is None


def split_by_chunk(o, name):
    """Cuts one mesh into chunk objects by face centre; normals stay as they were across the cuts."""
    m = o.data
    n = len(m.polygons)
    tri = np.empty(n * 3, int)
    m.polygons.foreach_get("vertices", tri)
    tri = tri.reshape(-1, 3)
    co = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    no = np.empty(len(m.vertices) * 3)
    m.vertices.foreach_get("normal", no)
    no = no.reshape(-1, 3)
    cz = -co[tri][:, :, 1].mean(1)
    ck = np.clip((cz - 20) // CH, 0, N - 1).astype(int)
    parts = []
    for i in range(N):
        t = tri[ck == i]
        if not len(t):
            continue
        used, inv = np.unique(t, return_inverse=True)
        me = bpy.data.meshes.new(f"{name}_{i:02d}")
        me.from_pydata(co[used].tolist(), [], inv.reshape(-1, 3).tolist())
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.normals_split_custom_set_from_vertices(no[used].tolist())
        p = bpy.data.objects.new(me.name, me)
        scene.collection.objects.link(p)
        parts.append((i, p))
    return parts


def warp(u):
    """Terrain UV across the canyon: three quarters of the texture for the ridden middle."""
    a = np.abs(u)
    t = np.where(a < 50, a / 50 * .39, .39 + (np.minimum(a, 196) - 50) / 146 * .108)
    return .5 + np.sign(u) * t


def unwarp(q):
    s = q - .5
    a = np.abs(s)
    return np.sign(s) * np.where(a < .39, a / .39 * 50, 50 + (a - .39) / .108 * 146)


bm = bmesh.new()
bm.from_mesh(terrain.data)
for i in range(1, N):  # cut straight along the chunk borders, so every chunk's texture covers its own faces
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=.02, plane_co=(0, -(20 + i * CH), 0), plane_no=(0, 1, 0))
bmesh.ops.triangulate(bm, faces=bm.faces)
bm.to_mesh(terrain.data)
bm.free()
tiles = split_by_chunk(terrain, "Terrain")
bpy.data.objects.remove(terrain)
for i, o in tiles:
    me = o.data
    uv = me.uv_layers.new(name="UVMap")
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    co = np.array([v.co for v in me.vertices])[li]
    x, z = -co[:, 0], -co[:, 1]
    q = np.stack([warp(x - vc.centre(z)), .01 + .98 * np.clip((z - 20 - i * CH + 1.5) / (CH + 3), 0, 1)], 1)
    uv.data.foreach_set("uv", q.ravel())
    me.materials.append(MAT["Snow"])

# ---- rocks -----------------------------------------------------------------
rng = np.random.default_rng(12)
shapes = {}


def hull(points):
    """Convex shard around some points, as triangles in Unity axes."""
    bm = bmesh.new()
    for q in points:
        bm.verts.new(q)
    r = bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[e for e in r["geom_interior"] if isinstance(e, bmesh.types.BMVert)], context="VERTS")
    bmesh.ops.triangulate(bm, faces=bm.faces)
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.verts.index_update()
    v, f = np.array([tuple(q.co) for q in bm.verts]), np.array([[q.index for q in t.verts] for t in bm.faces])
    bm.free()
    m = v.mean(0)
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    bad = np.einsum("ij,ij->i", n, v[f].mean(1) - m) < 0
    f[bad] = f[bad][:, ::-1]
    return v, f


def shard(r, h, rad, lean, sharp):
    """One leaning splinter of rock with a broken top."""
    k = 4 if sharp else 5
    a0 = r.uniform(0, 6.28)
    pts = []
    brk = r.uniform(.45, .8)  # the shoulder where a face broke away
    for y, w in ((0, 1.0), (brk, .92)):
        for i in range(k):
            a = a0 + i / k * 6.283 + r.uniform(-.42, .42)
            q = rad * w * r.uniform(.72, 1.15)
            pts.append((math.cos(a) * q + lean[0] * y * h, (y + r.uniform(-.2, .2) * (y > 0)) * h, math.sin(a) * q + lean[1] * y * h))
    t = r.uniform(0, 6.28)
    e = rad * (.30 if sharp else .72)
    for sg in (-1, 1):  # a broken ridge, never a round tip
        for sd in ((0,) if sharp else (-.5, .5)):
            pts.append((math.cos(t) * e * sg - math.sin(t) * e * sd + lean[0] * h, h * (1 - r.uniform(0, .26 if sg > 0 else .04)), math.sin(t) * e * sg + math.cos(t) * e * sd + lean[1] * h))
    return hull(pts)


def rock_shape(kind, seed):
    """Crags are bundles of splinters, not balls: spire, cliff (a broad buttress), peak (far and cheap), boulder."""
    k = (kind, seed)
    if k not in shapes:
        r = np.random.default_rng(seed * 101 + len(kind))
        parts = []
        if kind == "boulder":
            q = r.normal(size=(15, 3))
            q /= np.linalg.norm(q, axis=1, keepdims=True)
            q = q * r.uniform(.8, 1.05, (15, 1))
            q[:, 1] = q[:, 1] * .5 + .5
            parts.append(hull(q))
        else:
            n = dict(spire=7, cliff=8, peak=4)[kind]
            for i in range(n):
                if kind == "cliff":
                    t = (i + .5) / n * 2 - 1
                    at = np.array([t * 1.25, 0, r.uniform(-.28, .28)])
                    h, rad = r.uniform(.62, 1.0) * (1 - .25 * abs(t)), r.uniform(.34, .5)
                else:
                    a, d = i * 2.4 + r.uniform(-.3, .3), (0 if i == 0 else r.uniform(.42, .74))
                    at = np.array([math.cos(a) * d, 0, math.sin(a) * d])
                    h, rad = (1.0 if i == 0 else r.uniform(.34, .82)), (r.uniform(.46, .56) if i == 0 else r.uniform(.3, .46))
                ln = (r.uniform(-.16, .16) + at[0] * .1, r.uniform(-.16, .16))
                v, f = shard(r, h, rad, ln, kind != "cliff" or i % 3 == 0)
                parts.append((v + at, f))
        o, V2, F2 = 0, [], []
        for v, f in parts:
            V2.append(v)
            F2.append(f + o)
            o += len(v)
        v, f = np.concatenate(V2), np.concatenate(F2)
        if kind in ("cliff", "spire"):  # break the big flat faces with ledges and clefts
            bm = bmesh.new()
            vs = [bm.verts.new(q) for q in v]
            for t in f:
                bm.faces.new([vs[j] for j in t])
            long = [e for e in bm.edges if e.calc_length() > .36]
            bmesh.ops.subdivide_edges(bm, edges=long, cuts=1)
            bmesh.ops.triangulate(bm, faces=bm.faces)
            bm.normal_update()
            bm.verts.index_update()
            n0 = np.array([tuple(q.normal) for q in bm.verts])
            v = np.array([tuple(q.co) for q in bm.verts])
            f = np.array([[q.index for q in t.verts] for t in bm.faces])
            bm.free()
            amp = r.uniform(-.085, .075, len(v))
            amp[v[:, 1] < .02] = 0
            ledge = np.round(v[:, 1] * 5 + r.uniform(-.2, .2, len(v))) / 5
            v = v + n0 * [1, .15, 1] * amp[:, None]
            v[:, 1] = v[:, 1] * .55 + ledge * .45
        shapes[k] = (v, f)
    return shapes[k]


rocks = {i: [[], [], 0] for i in range(N)}
solid = {i: [[], [], 0] for i in range(N)}


def add(store, z, v, f):
    s = store[chunk(z)]
    s[0].append(v)
    s[1].append(np.asarray(f) + s[2])
    s[2] += len(v)


def put_rock(kind, seed, x, y, z, r, h, yaw, squash=1.0, hard=True):
    v, f = rock_shape(kind, seed)
    v = v * [r, h, r * squash] @ rot_y(yaw).T + [x, y, z]
    add(rocks, z, v, f)
    if hard:
        add(solid, z, v, f)


busy = []  # discs nothing else may stand in: x, z, radius
for q, (z, u, r, h) in enumerate(vc.TOWERS):
    x = float(vc.centre(z)) + u
    y = float(vc.terrain(x, z))
    put_rock("spire", 1 + q % 5, x, y - 3.5, z, r * 1.12, h + 3.5, q * 71)
    put_rock("boulder", 1 + q % 3, x + r * .9, float(vc.terrain(x + r * .9, z - r * .5)) - 1, z - r * .5, r * .42, r * .7, q * 33)
    put_rock("boulder", 2 + q % 3, x - r * .8, float(vc.terrain(x - r * .8, z + r * .7)) - 1, z + r * .7, r * .36, r * .55, q * 91)
    busy.append((x, z, r + 5))
for sgn in (-1, 1):
    z = 60.0
    while z < 2470:
        wide = float(vc.floor_w(z))
        k = rng.integers(1, 6)
        u = sgn * (wide + rng.uniform(27, 40))
        x = float(vc.centre(z)) + u
        on_shelf = any(s["a"] - 12 < z < s["b"] + 16 and s["off"] * sgn > 0 for s in vc.SHELVES)
        if on_shelf:
            u = sgn * (62 + rng.uniform(4, 10))
            x = float(vc.centre(z)) + u
        if z < 2100 or rng.random() < .5:
            r = rng.uniform(6, 11)
            put_rock("cliff", int(k), x, float(vc.terrain(x, z)) - r * .9, z, r * 1.25, r * rng.uniform(1.9, 2.9), vc.yaw(z) + 90 + rng.uniform(-22, 22), rng.uniform(.8, 1.2), hard=not on_shelf)
            busy.append((x, z, r))
        z += rng.uniform(17, 30)
    z = 40.0
    while z < 2520:  # the skyline: jagged teeth along both rims
        u = sgn * rng.uniform(112, 158)
        x = float(vc.centre(z)) + u
        r = rng.uniform(15, 27)
        put_rock("peak", int(rng.integers(1, 6)), x, float(vc.terrain(x, z)) - 14, z, r, r * rng.uniform(2.0, 3.6), rng.uniform(0, 360), rng.uniform(.7, 1.1), hard=False)
        z += rng.uniform(34, 62)
say("rocks", sum(len(np.concatenate(s[1])) for s in rocks.values() if s[1]))

# ---- props: everything that is built ---------------------------------------
props = {i: Geo() for i in range(N)}
walls = {i: Geo() for i in range(N)}  # simple solid shapes for collision
RED, YEL, BLU, PNK, DRK, WHT = (.92, .16, .10), (1.0, .72, .10), (.10, .58, .95), (1.0, .22, .55), (.20, .20, .23), (.95, .95, .95)


def gy(x, z):
    return float(vc.terrain(x, z))


def pylon(g, foot, top, tint=DRK, w=.16):
    """A splayed steel support with braces and a concrete shoe."""
    foot, top = np.array(foot, float), np.array(top, float)
    h = top[1] - foot[1]
    if h < 1.2:
        g.beam(foot - [0, .8, 0], top, w, w, "steel", tint)
        return
    s = min(1.5, .35 + h * .1)
    legs = []
    for dx, dz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        q = foot + [dx * s, -1.2, dz * s]
        legs.append(q)
        g.beam(q, top + [dx * .1, -.12, dz * .1], w, w, "steel", tint, (0, 0, 1))
        g.box(q + [0, 1.1, 0], (.55, .5, .55), "stone", (.9, .9, .95), bevel=.08)
    lv = max(1, int(h // 3))
    for k in range(lv):
        t = (k + .6) / (lv + .4)
        for i in range(4):
            p, q = legs[i] + (top - legs[i]) * t, legs[(i + 1) % 4] + (top - legs[(i + 1) % 4]) * min(1, t + .16)
            g.beam(p, q, w * .55, w * .55, "steel", tint, (0, 1, .1), .01)
    g.lathe([(.0, -.1), (.26, -.1), (.30, .02), (.22, .12), (0, .14)], top + [0, -.06, 0], 10, "steel", YEL)


def cable(r):
    p = np.array(r["points"])
    tint = {"cable": RED, "steel": YEL}.get(r["kind"], RED)
    if r["id"] in ("high_wire", "ledge_wire", "pipe_wire"):
        tint = YEL
    cz = [chunk(q[2]) for q in p]
    for i in sorted(set(cz)):
        k = [j for j in range(len(p)) if cz[j] == i]
        lo, hi = k[0], min(k[-1] + 2, len(p))
        if hi - lo > 1:
            props[i].tube(p[lo:hi], .13 if r["kind"] == "cable" else .1, 6, "steel", tint, cap=lo == 0 or hi == len(p))
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    n = max(1, int(L[-1] // 30))
    for k in range(n + 1):
        j = int(np.argmin(np.abs(L - L[-1] * k / n)))
        f = [p[j][0], gy(p[j][0], p[j][2]), p[j][2]]
        if p[j][1] - f[1] > 14:
            continue
        pylon(props[cz[j]], f, p[j] - [0, .1, 0])
    for e, s in ((0, -1), (-1, 1)):  # curled ends, so nobody meets a spike
        q, dr = p[e], p[e] - p[1 if e == 0 else -2]
        dr = dr / np.linalg.norm(dr)
        c = [q + dr * t + np.array([0, -1.0 * t * t * .9, 0]) for t in np.linspace(0, 1.3, 6)]
        props[cz[e]].tube(c, .13, 8, "steel", tint)


COURSE = json.loads((OUT / "course.json").read_text()) if (OUT / "course.json").exists() else vc.course()
COURSE = vc.course()
(OUT / "course.json").write_text(json.dumps(COURSE), encoding="utf-8")
for r in COURSE["rails"]:
    p = np.array(r["points"])
    if r["kind"] in ("cable", "steel") and not r["id"].startswith("flume"):
        cable(r)
    elif r["kind"] == "log":
        g = props[chunk(p[4][2])]
        rad = np.linspace(.48, .34, len(p)) * (1 + .06 * np.sin(np.arange(len(p)) * 2.1))
        g.tube(p - [0, .42, 0], rad, 10, "beam", (.8, .72, .66), wobble=.12, seed=int(p[0][2]))
        for k in range(1, len(p) - 1):  # broken branch stubs
            s = 1 if k % 2 else -1
            q = p[k] - [0, .5, 0]
            g.tube([q, q + [s * .55, .1 + .1 * (k % 3), .25], q + [s * .95, .32, .4]], [.09, .07, .02], 5, "beam", (.7, .62, .56))
        g.soft_slab(p[2] - [0, .1, 0], (.62, .13, 5), frame(p[4] - p[0]), (2, 4), .1, seed=3)


def chalet(z, u, L, W, up, pitch, yaw=0.0, fall=0.0, seed=0, balcony=True):
    """A log house: stone foot, timber walls, windows, purlins, bargeboards, chimney and a deep snow roof."""
    r = np.random.default_rng(seed)
    x = float(vc.centre(z)) + u
    y = float(vc.base(z)) if fall else gy(x, z)
    g, sol = props[chunk(z)], walls[chunk(z)]
    R = rot_y(yaw)
    O = np.array([x, y, z])
    P = lambda a, b, c: O + R @ np.array([a, b - c * fall, c], float)
    D = lambda a, b, c: O + R @ np.array([a, b, c], float)
    hw, hl = W / 2 - 1.0, L / 2 - 1.2
    foot = min(gy(*(D(a, 0, c)[[0, 2]])) for a in (-hw, hw) for c in (-hl, hl)) - y - .6
    low = lambda c: up - c * fall
    tone = r.uniform(.85, 1.12)
    # walls as one-storey bands with a beam at each floor
    for sx in (-1, 1):
        for lo, hi, st in ((foot, min(1.1, up - 1.2), "stone"), (1.1, up, "siding")):
            for c0 in np.linspace(-hl, hl, max(2, int(L // 5)) + 1)[:-1]:
                c1 = c0 + 2 * hl / max(2, int(L // 5))
                a = sx * hw
                q = [D(a, lo, c0), D(a, lo, c1), D(a, hi if st == "stone" else low(c1), c1), D(a, hi if st == "stone" else low(c0), c0)]
                if lo < 1.1 or low(c0) > lo + .3:
                    g.poly(q if sx > 0 else q[::-1], st, (tone,) * 3, R @ [0, 0, 1])
                if st == "siding" and low((c0 + c1) / 2) > 3.4:
                    m, e = (c0 + c1) / 2, sx * .06
                    cell = 0 if r.random() < .7 else 1
                    q = [D(a + e, 1.9, m + .62), D(a + e, 1.9, m - .62), D(a + e, 3.2, m - .62), D(a + e, 3.2, m + .62)]
                    g.picture(q if sx < 0 else [q[1], q[0], q[3], q[2]], cell)
                    for s in (-1, 1):
                        g.box(D(a + e, 2.55, m + s * .92), (.07, 1.35, .5), "planks", (.75, .28, .2) if seed % 2 else (.3, .5, .42), R, .015)
                    g.box(D(a + sx * .14, 1.82, m), (.3, .1, 1.6), "beam", R=R)
                    g.soft_slab(D(a + sx * .16, 1.86, m), (.3, .13, 1.5), R, (1, 3), .05, seed=seed)
    ridge = up + W * pitch
    for sz in (-1, 1):  # gables, higher than wide panels so the siding keeps its scale
        c = sz * hl
        for a0, a1 in ((-hw, -hw / 3), (-hw / 3, hw / 3), (hw / 3, hw)):
            for lo, hi, st in ((foot, 1.1, "stone"), (1.1, None, "siding")):
                h0, h1 = (hi, hi) if hi else tuple(low(c) + (hw - abs(a)) * pitch * 2 for a in (a0, a1))
                q = [D(a0, lo, c), D(a1, lo, c), D(a1, h1, c), D(a0, h0, c)]
                g.poly(q[::-1] if sz < 0 else q, st, (tone,) * 3, R @ [1, 0, 0])
        q = lambda a, b0, w2, h2: [D(a - w2, b0, c + sz * .06), D(a + w2, b0, c + sz * .06), D(a + w2, b0 + h2, c + sz * .06), D(a - w2, b0 + h2, c + sz * .06)]
        for a, b0 in ((-hw * .55, 1.8), (hw * .55, 1.8), (0, 4.4)):
            if b0 + 1.6 < low(c) + (hw - abs(a)) * pitch * 2:
                s = q(a, b0, .7, 1.4)
                g.picture(s if sz > 0 else [s[1], s[0], s[3], s[2]], 0 if r.random() < .8 else 1)
                g.box(D(a, b0 - .08, c + sz * .12), (1.8, .12, .3), "beam", R=R)
        if balcony and low(c) > 4:
            yb, dp = 3.55, 1.5
            g.box(D(0, yb, c + sz * dp / 2), (W - 2.4, .16, dp), "planks", R=R)
            for a in np.linspace(-hw, hw, 5):
                g.beam(D(a, yb - 1.0, c), D(a, yb - .1, c + sz * dp * .9), .16, .16, "beam", up=R @ np.array([1, 0, 0]))
                g.beam(D(a, yb, c + sz * (dp - .1)), D(a, yb + 1.05, c + sz * (dp - .1)), .12, .12, "beam", up=(0, 0, 1))
            g.box(D(0, yb + 1.05, c + sz * (dp - .1)), (W - 2.2, .1, .18), "beam", R=R)
            for k in range(int(W * 2.4)):
                a = -hw + .2 + k * (2 * hw - .4) / int(W * 2.4 - 1)
                g.box(D(a, yb + .55, c + sz * (dp - .1)), (.2, .8, .04), "planks", (.95, .8, .7), R, .01)
    # frame: corner posts, purlins under the eaves
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.beam(D(sx * hw, foot, sz * hl), D(sx * hw, low(sz * hl), sz * hl), .34, .34, "beam", up=(0, 0, 1), bevel=.05, seed=seed)
    for a in (-hw, -hw / 2, 0, hw / 2, hw):
        h = up + (hw - abs(a)) * pitch * 2 - .1
        g.beam(P(a, h, -L / 2 + .1), P(a, h, L / 2 - .1), .24, .3, "beam", (.9, .9, .9))
    # roof: two leaves, bargeboards and a thick quilt of snow that is ridden on
    over = W / 2 + .3
    edge = up - (over - hw) * pitch * 2
    for sx in (-1, 1):
        a0, a1 = (0, sx * over)
        t0 = [P(a0, ridge - .02, -L / 2), P(a0, ridge - .02, L / 2), P(a1, edge, L / 2), P(a1, edge, -L / 2)]
        low4 = [q - [0, .16, 0] for q in t0]
        g.poly(t0 if sx > 0 else t0[::-1], "roof", (1, 1, 1), t0[1] - t0[0])
        g.poly(low4[::-1] if sx > 0 else low4, "planks", (.7, .7, .7), t0[1] - t0[0])
        g.beam(t0[3] - [0, .08, 0], t0[2] - [0, .08, 0], .1, .3, "beam")
        for s in (0, 1):
            g.beam(t0[s] - [0, .06, 0], t0[3 - s] - [0, .06, 0], .1, .34, "beam", (1.1, 1, .9), up=R @ np.array([0, 0, 1]))
        slope = t0[3] - t0[0]
        mid = (t0[0] + t0[1] + t0[2] + t0[3]) / 4
        F = np.stack([slope / np.linalg.norm(slope) * sx, np.zeros(3), (t0[1] - t0[0]) / np.linalg.norm(t0[1] - t0[0])], 1)
        F[:, 1] = np.cross(F[:, 2], F[:, 0])
        g.soft_slab(mid, (np.linalg.norm(slope) + .1, .46, L + .1), F, (4, 6), .3, seed=seed + sx)
        sq = [q + [0, .42, 0] for q in t0]
        sol.poly(sq if sx > 0 else sq[::-1], "snow")
        for k in range(int(L * .7)):  # icicles
            t = r.random()
            e = t0[3] + (t0[2] - t0[3]) * t - [0, .2, 0]
            ln = r.uniform(.25, 1.1) * (1 if r.random() < .6 else .4)
            g.lathe([(.0, -ln), (.05, -.02)], e, 3, "snow", (.62, .84, .98))
    for sx in (-1, 1):
        for sz in (-1, 1):
            pass
    c8 = [D(sx * hw, h, sz * hl) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for h in (foot, up)]
    for k in range(4):
        i, j = k * 2, (k * 2 + 2) % 8
        sol.poly([c8[i + 1], c8[j + 1], c8[j], c8[i]], "stone")
    if not fall:
        ch = D(hw * .45, ridge - .3, -hl * .4)
        g.box(ch, (.9, 3.2, .9), "stone", R=R, bevel=.08)
        g.box(ch + [0, 1.7, 0], (1.2, .2, 1.2), "stone", (.8, .8, .8), R, .05)
        g.soft_slab(ch + [0, 1.8, 0], (1.1, .22, 1.1), R, (3, 3), .08)
    busy.append((x, z, max(L, W) * .62))


for k, q in enumerate(vc.ROOFS):
    fall = float(vc.base(q["z"] - 12) - vc.base(q["z"] + 12)) / 24 * .8
    chalet(q["z"], q["u"], q["length"], q["width"], q["up"], .22, 0, fall, seed=k, balcony=False)
for k, (z, u, yw) in enumerate(vc.HOUSES):
    chalet(z, u, 13 + k % 3 * 2, 9.5 + k % 2 * 1.5, 5.4 + k % 2, .30, yw + (90 if k % 3 == 1 else 0), 0, seed=20 + k)

# the mill chute: plank walls, frames over the top, six steel ridges
g0, g1 = vc.FLUME
zz = np.arange(g0 + 2, 1572, 6.0)
for i in range(len(zz)):
    za, zb = zz[i], min(zz[i] + 6, 1571)
    g, sol = props[chunk(za)], walls[chunk(za)]
    xa, xb = float(vc.centre(za)), float(vc.centre(zb))
    ya, yb = gy(xa, za), gy(xb, zb)
    for s in (-1, 1):
        A, Bq = np.array([xa + s * 17.4, ya, za]), np.array([xb + s * 17.4, yb, zb])
        for k in range(3):
            g.beam(A + [s * k * .12, .35 + k * .72, 0], Bq + [s * k * .12, .35 + k * .72, 0], .14, .66, "planks", (.9 - k * .06,) * 3, seed=i * 3 + k)
        g.beam(A + [s * .35, -1.5, 0], A + [s * .75, 2.7, 0], .3, .3, "beam", up=(0, 0, 1), seed=i)
        g.beam(A + [s * 1.9, -2.5, 0], A + [s * .7, 2.0, 0], .2, .2, "beam", up=(0, 0, 1), seed=i + 7)
        g.soft_slab(A + [s * .3, 2.45, 3], (.5, .2, 5.8), frame(Bq - A), (2, 4), .1, seed=i)
        q = [A + [0, -.5, 0], Bq + [0, -.5, 0], Bq + [s * .3, 2.5, 0], A + [s * .3, 2.5, 0]]
        sol.poly(q if s < 0 else q[::-1], "stone")
    if i % 5 == 2:  # portal frames with a red lamp bar
        top = 8.6
        for s in (-1, 1):
            g.beam([xa + s * 18.2, ya - 2, za], [xa + s * 15.5, ya + top, za], .5, .5, "beam", up=(0, 0, 1), bevel=.07, seed=i)
            g.beam([xa + s * 17, ya + 4.6, za], [xa + s * 9.5, ya + top, za], .3, .3, "beam", up=(0, 0, 1), seed=i)
        g.beam([xa - 17.4, ya + top + .2, za], [xa + 17.4, ya + top + .2, za], .6, .55, "beam", up=(0, 0, 1), bevel=.07, seed=i)
        g.soft_slab([xa, ya + top + .5, za], (35, .4, .8), None, (12, 2), .15, seed=i)
        for k in range(-3, 4):
            g.box([xa + k * 4.6, ya + top - .5, za - .1], (2.6, .8, .12), "steel", RED if k % 2 else YEL)
for r in COURSE["rails"]:
    if r["id"].startswith("flume"):
        p = np.array(r["points"])
        for i in range(len(p) - 1):
            g = props[chunk(p[i][2])]
            M = frame(p[i + 1] - p[i])
            w2, dn = .34, .75
            A, Bq = p[i], p[i + 1]
            top = [A - M[:, 0] * w2 / 2, Bq - M[:, 0] * w2 / 2, Bq + M[:, 0] * w2 / 2, A + M[:, 0] * w2 / 2]
            g.poly(top, "steel", (.95, .30, .12) if r["id"][-1] in "05" else (.75, .33, .18), Bq - A)
            for s in (-1, 1):
                q = [A + M[:, 0] * s * w2 / 2, Bq + M[:, 0] * s * w2 / 2, Bq + M[:, 0] * s * .5 - [0, dn, 0], A + M[:, 0] * s * .5 - [0, dn, 0]]
                g.poly(q if s > 0 else q[::-1], "steel", (.45, .2, .14), Bq - A)

# ice ribs over the pipe and rock-and-ice arches before The Launch
for z, icy in vc.ARCHES:
    x = float(vc.centre(z)) + vc.best_u(z)
    span, hgt = (21, 15) if icy else (18.5, 14)
    t = np.linspace(-.12, 1.12, 17)
    p = np.stack([x - np.cos(t * math.pi) * span, gy(x, z) - 2 + np.sin(np.clip(t, -.1, 1.1) * math.pi) * hgt + 4 * (icy == 1), z + np.sin(t * 9 + z) * 1.1], 1)
    if icy:
        rr = 1.5 + .55 * np.abs(np.cos(t * math.pi)) + .25 * np.sin(t * 23 + z)
        props[chunk(z)].tube(p, rr, 9, "snow", (.50, .86, .96), wobble=.35, seed=int(z))
        r = np.random.default_rng(int(z))
        for k in range(14):
            i = r.integers(4, 12)
            props[chunk(z)].lathe([(0, -r.uniform(1, 3.4)), (.1, -.5), (.24, 0)], p[i] + [r.uniform(-1, 1), -rr[i] * .7, r.uniform(-.8, .8)], 5, "snow", (.62, .92, 1.0))
    else:
        for e in (0, 16):  # two crags leaning together, a slab wedged across the top
            for k in range(3):
                put_rock("cliff", 1 + k, p[e][0] * (1 - k * .06) + p[8][0] * k * .06, p[e][1] - 3, z + (k - 1) * 2.5, 4.6, 15 + k * 2.5, 60 * k + e, 1.0)
        v, f = hull([(x + a * 19 + dx, p[8][1] - 3 + 2.4 * (1 - a * a) + dy, z + dz) for a in (-1, -.5, 0, .5, 1) for dx, dy, dz in ((0, 0, -2.6), (1, .3, 2.8), (0, 3.4 - abs(a), -1.8), (.6, 3.1 - abs(a), 2.0))])
        add(rocks, z, v, f)
        g = props[chunk(z)]
        for k in range(6):  # the snow follows the slab's bow
            top = lambda e: np.array([x + e * 19 + .3, p[8][1] - 3 + 2.4 * (1 - e * e) + 3.25 - abs(e), z + .1])
            e0, e1 = -.6 + k * .2, -.4 + k * .2
            d = top(e1) - top(e0)
            g.soft_slab((top(e0) + top(e1)) / 2 - [0, .12, 0], (float(np.linalg.norm(d)) + .15, .55, 3.7), np.stack([d / np.linalg.norm(d), np.cross([0, 0, 1], d / np.linalg.norm(d)), [0, 0, 1]], 1), (3, 3), .12, seed=int(z) + k)
        r = np.random.default_rng(int(z))
        for k in range(22):
            q = r.uniform(-.8, .8)
            g.lathe([(0, -r.uniform(1.2, 4.2)), (.12, -.7), (.3, .3)], [x + q * 17, p[8][1] - 2.6 + 2.4 * (1 - q * q), z + r.uniform(-1.8, 1.8)], 5, "snow", (.62, .92, 1.0))

# start gate, finish arch, flags on every lip, race pylons
def banner_arch(z, half, h, cell, tint, legs=True):
    x = float(vc.centre(z))
    g = props[chunk(z)]
    y = gy(x, z)
    for s in (-1, 1):
        f = np.array([x + s * half, gy(x + s * half, z), z])
        for dz in (-.7, .7):
            g.beam(f + [0, -1.5, dz], [f[0] - s * .3, y + h, z + dz * .5], .3, .3, "steel", tint, (0, 0, 1), .05)
        for k in range(int(h // 1.6)):
            g.beam(f + [-s * .05 * k, k * 1.6, -.7 + k * .03], f + [-s * .05 * k, k * 1.6 + 1.5, .7 - k * .03], .1, .1, "steel", DRK, (0, 1, .1), .01)
        g.box(f + [0, .15, 0], (1.3, .8, 2.4), "stone", bevel=.12)
        g.soft_slab(f + [0, .55, 0], (1.3, .25, 2.4), None, (3, 4), .15)
        busy.append((f[0], z, 4))
    n = int(half // 1.4)
    for k in range(n):
        a0, a1 = -half + .3 + (2 * half - .6) * k / n, -half + .3 + (2 * half - .6) * (k + 1) / n
        lift = lambda a: h - 1.0 + 1.1 * (1 - (a / half) ** 2)
        for dz in (-.45, .45):
            q = [[x + a0, y + lift(a0), z + dz], [x + a1, y + lift(a1), z + dz], [x + a1, y + lift(a1) + 1.7, z + dz], [x + a0, y + lift(a0) + 1.7, z + dz]]
            g.picture(q if dz > 0 else [q[1], q[0], q[3], q[2]], cell)
        for yy in (0, 1.7):
            g.beam([x + a0, y + lift(a0) + yy, z], [x + a1, y + lift(a1) + yy, z], 1.0, .16, "steel", tint)
        g.soft_slab([x + (a0 + a1) / 2, y + (lift(a0) + lift(a1)) / 2 + 1.78, z], (a1 - a0 + .1, .3, 1.0), None, (2, 2), .1, seed=k)


banner_arch(vc.START + 6, 11, 6.2, 3, RED)
banner_arch(vc.FINISH, 24, 8.5, 2, YEL)

# the finish: chalets round a snow arena, boards along the run-out, strings of lamps, and a crowd of snowmen
FX = float(vc.centre(vc.FINISH))
for k, (z, u, L, W, up, yw) in enumerate(((2444, -45, 15, 10.5, 6.2, 68), (2444, 45, 17, 11, 6.6, -68), (2478, -41, 14, 10, 5.6, 40), (2478, 41, 15, 10, 6.0, -40), (2506, 0, 26, 13, 8.2, 90))):
    chalet(z, u, L, W, up, .34, yw, 0, seed=60 + k)
for s in (-1, 1):
    for k in range(11):  # boards: chevrons and chequers, a dark back, a rail and snow on top
        za, zb = 2378 + k * 7.4, 2378 + k * 7.4 + 7.0
        xa, xb = FX + s * (27 + .02 * (za - 2378)), FX + s * (27 + .02 * (zb - 2378))
        ya, yb = gy(xa, za), gy(xb, zb)
        g = props[chunk(za)]
        face = [[xa, ya + .12, za], [xb, yb + .12, zb], [xb, yb + 1.15, zb], [xa, ya + 1.15, za]]
        wall = [face[0], face[1], [xb, yb + 2.6, zb], [xa, ya + 2.6, za]]
        walls[chunk(za)].poly(wall if s > 0 else [wall[1], wall[0], wall[3], wall[2]], "stone")  # solid, taller than it looks
        n = 4
        for j in range(n):
            f0, f1 = j / n, (j + 1) / n
            lerp = lambda a, b, t: [a[i] + (b[i] - a[i]) * t for i in range(3)]
            q = [lerp(face[0], face[1], f0), lerp(face[0], face[1], f1), lerp(face[3], face[2], f1), lerp(face[3], face[2], f0)]
            inward = q if s > 0 else [q[1], q[0], q[3], q[2]]
            g.picture(inward, 3 if k % 2 else 2)
            g.poly([[p[0] + s * .06, p[1], p[2]] for p in inward[::-1]], "steel", (.12, .14, .22))
        g.beam([xa + s * .03, ya + 1.18, za], [xb + s * .03, yb + 1.18, zb], .12, .09, "steel", RED if k % 2 else YEL)
        g.soft_slab([(xa + xb) / 2 + s * .03, (ya + yb) / 2 + 1.2, (za + zb) / 2], (.22, .12, 6.8), frame([xb - xa, yb - ya, zb - za]), (2, 5), .05, seed=k)
        for j in range(2):  # snowmen behind them, no two alike
            r = np.random.default_rng(900 + k * 2 + j + (50 if s > 0 else 0))
            z = za + 1.7 + j * 3.5 + r.uniform(-.7, .7)
            x = FX + s * (29.4 + .02 * (za - 2378) + r.uniform(0, 1.6))
            y, h = gy(x, z) - .12, r.uniform(.85, 1.25)
            tint = (RED, YEL, PNK, (.16, .45, .95), (.2, .75, .45))[r.integers(0, 5)]
            ball = lambda rad, cy, sides=9: [(rad * math.sin(math.pi * t / 6), cy - rad * math.cos(math.pi * t / 6)) for t in range(1, 6)]
            lean = r.uniform(-.09, .09)
            R = frame([-s, 0, r.uniform(-.5, .5)]) @ np.array([[math.cos(lean), -math.sin(lean), 0], [math.sin(lean), math.cos(lean), 0], [0, 0, 1]])
            g.lathe([(h * a, h * b) for a, b in ball(.56, .5) + ball(.41, 1.22)[1:] + ball(.29, 1.76)[1:]], (x, y, z), 9, "snow", R=R)
            c = np.array([x, y, z])
            g.lathe([(h * .27, h * 1.5), (h * .34, h * 1.55), (h * .27, h * 1.62)], c, 9, "planks", tint, R)  # scarf
            g.lathe([(h * .30, h * 1.92), (h * .31, h * 2.0), (h * .22, h * 2.16), (h * .02, h * 2.3)], c, 9, "planks", tint, R)  # woolly hat
            g.tube([c + R @ np.array([0, h * 1.76, h * .27]), c + R @ np.array([0, h * 1.74, h * .58])], [h * .05, h * .01], 5, "steel", (1.0, .45, .08))
            for e in (-1, 1):
                g.box(c + R @ np.array([e * h * .11, h * 1.86, h * .265]), (h * .05, h * .06, h * .04), "steel", (.03, .03, .05), R, 0)
                up = r.uniform(.25, .95)  # arms up: they are cheering
                a, b = np.array([e * h * .36, h * 1.3, 0]), np.array([e * h * (.95 - up * .2), h * (1.3 + up * .75), h * .1])
                g.tube([c + R @ a, c + R @ b], [h * .035, h * .02], 4, "beam", (.55, .45, .4))
for (za, ua), (zb, ub), n in (((2444, -36), (2444, 36), 26), ((2478, -34), (2478, 34), 24), ((2420, -24), (2478, -34), 20), ((2420, 24), (2478, 34), 20)):  # lamps on a sagging wire
    A, Bq = np.array([FX + ua, gy(FX + ua, za) + 8.8, za]), np.array([FX + ub, gy(FX + ub, zb) + 8.8, zb])
    pts = [A + (Bq - A) * t - np.array([0, 9.0 * t * (1 - t) * (.8 if n > 20 else .35), 0]) for t in np.linspace(0, 1, n + 1)]
    g = props[chunk(za)]
    g.tube(pts, .035, 3, "steel", (.06, .06, .09), cap=False)
    for k, q in enumerate(pts[1:-1]):
        for a in range(0, 360, 90):  # a lamp shows the lit-window picture, so it glows without a light
            c0, c1 = math.radians(a), math.radians(a + 90)
            lo = [[q[0] + .17 * math.cos(b), q[1] - .22, q[2] + .17 * math.sin(b)] for b in (c0, c1)]
            tri = [[q[0], q[1] - .5, q[2]], lo[1], [q[0], q[1] - .02, q[2]], lo[0]]
            g.picture(tri[::-1], 0, ((1, .9, .6), (1, .55, .5), (.7, .9, 1))[k % 3])
for q in COURSE["lips"]:
    x, y, z = q["position"]
    g = props[chunk(z)]
    s = q["side"]
    top = np.array([x + s * .5, y + 4.6, z])
    g.tube([[x, y - .8, z], [x + s * .15, y + 2.4, z], top], [.07, .06, .045], 6, "steel", WHT)
    n = 5
    for k in range(n):  # a tall feather flag; alpha tells the shader how far it swings
        a0, a1 = k / n, (k + 1) / n
        w0, w1 = .95 * math.sin(math.pi * (.16 + .84 * a0)) ** .6, .95 * math.sin(math.pi * (.16 + .84 * a1)) ** .6 if k < n - 1 else .1
        p0, p1 = np.array([x + s * .15 * (1 + a0), y + 1.4 + 3.1 * a0, z]), np.array([x + s * .15 * (1 + a1), y + 1.4 + 3.1 * a1, z])
        q4 = [p0, p0 + [s * w0, 0, 0], p1 + [s * w1, 0, 0], p1]
        for w4 in (q4, q4[::-1]):
            g.poly(w4, "steel", PNK, (0, 1, 0))
say("props", sum(len(g.f) for g in props.values()))

# ---- forest ----------------------------------------------------------------
trees, trunks = {i: [] for i in range(N)}, {i: Geo() for i in range(N)}
rail_xz = np.concatenate([np.array(r["points"])[:, [0, 2]] for r in COURSE["rails"]])
want = 1150
tries = 0
count = 0
while count < want and tries < 60000:
    tries += 1
    z = rng.uniform(70, 2490)
    a = rng.uniform(0, 1)
    wide = float(vc.floor_w(z))
    u = rng.choice((-1, 1)) * (wide + 2 + (a ** 1.4) * 62)
    inner = 590 < z < 790 or 380 < z < 560 or 1640 < z < 1930 or 1000 < z < 1340
    if inner and rng.random() < .10:
        u = rng.uniform(-wide, wide)
    x = float(vc.centre(z)) + u
    if vc.noise(x, z, 42, 21) + .45 * vc.noise(x, z, 15, 22) < (-.25 if 380 < z < 1000 else .02):
        continue
    if any((x - bx) ** 2 + (z - bz) ** 2 < br * br for bx, bz, br in busy):
        continue
    if abs(u) < wide + 1:
        if min(abs(u - float(g["u"](z))) / g["w"] for g in vc.GULLIES if g["z0"] - 20 < z < g["z1"] + 20 or g is vc.GULLIES[0]) < 1.5 or abs(u) < 7:
            continue
        if any(-14 < z - s["z"] < 62 and s["a"] - 3 < u < s["b"] + 3 for s in vc.STEPS):
            continue
    if any(s["a"] - 14 < z < s["b"] + 30 and abs(u - s["off"]) < s["half"] + 2.5 for s in vc.SHELVES):
        continue
    if ((rail_xz[:, 0] - x) ** 2 + (rail_xz[:, 1] - z) ** 2).min() < 16:
        continue
    y = gy(x, z)
    if abs(gy(x + 1, z) - y) > 1.5 or abs(gy(x, z + 1) - y) > 1.6 or z > 1950 and abs(u) < wide:
        continue
    h = rng.uniform(8, 17) * (1 if abs(u) > wide else .75)
    trees[chunk(z)].append((x, y - .35, z, h, int(rng.integers(0, 3)), rng.uniform(0, 180), lit((x, y + h * .6, z)), rng.uniform(.88, 1.08), abs(u) < wide + 14))
    busy.append((x, z, 2.6))
    if abs(u) < wide + 14:
        trunks[chunk(z)].tube([[x, y - 1, z], [x, y + 5, z]], .34, 5, "beam", cap=False)
    count += 1
say("trees", count, "of tries", tries)

proxy = Geo()
for i in range(N):
    for x, y, z, h, k, yw, *_ in trees[i]:
        proxy.lathe([(.18 * h, h * .14), (.13 * h, h * .36), (.10 * h, h * .37), (.055 * h, h * .68), (0, h * .98)], (x, y, z), 7, "beam")


def geo_object(name, g, mat):
    if not g.f:
        return None
    o = new_object(name, np.array(g.v), g.f)
    uv = o.data.uv_layers.new(name="UVMap")
    col = o.data.color_attributes.new("Tint", "FLOAT_COLOR", "CORNER")
    k = 0
    for poly, q, t in zip(o.data.polygons, g.uv, g.tint):
        for j, li in enumerate(poly.loop_indices):
            uv.data[li].uv = q[len(q) - 1 - j]
            col.data[li].color = (*t, 1)
    o.data.materials.append(MAT[mat])
    return o


forest_shadow = geo_object("ForestShadow", proxy, "Trees")
P_OBJ = [(i, geo_object(f"Props_{i:02d}", props[i], "Props")) for i in range(N)]
P_OBJ = [(i, o) for i, o in P_OBJ if o]
R_OBJ = []
for i in range(N):
    if not rocks[i][1]:
        continue
    v, f = np.concatenate(rocks[i][0]), np.concatenate(rocks[i][1])
    o = new_object(f"Rocks_{i:02d}", v, [tuple(q) for q in f.tolist()], flip=True)
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    pass
    bpy.ops.object.mode_set(mode="OBJECT")
    uv = o.data.uv_layers.new(name="UVMap")
    for p in o.data.polygons:
        n = p.normal
        ax = max(range(3), key=lambda q: abs(n[q]))
        for li in p.loop_indices:
            c = o.data.vertices[o.data.loops[li].vertex_index].co
            q = [c[j] for j in range(3) if j != ax]
            uv.data[li].uv = (q[0] / 7, q[1] / 7)
    o.data.materials.append(MAT["Rock"])
    R_OBJ.append((i, o))
say("objects ready")

# ---- light -----------------------------------------------------------------
sun = bpy.data.lights.new("Sun", "SUN")
sun.energy, sun.angle, sun.color = 4.3, math.radians(1.2), (1.0, .80, .55)
so = bpy.data.objects.new("Sun", sun)
so.rotation_euler = Vector(B(SUN)).to_track_quat("-Z", "Y").to_euler()
scene.collection.objects.link(so)
world = bpy.data.worlds.new("Sky")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes.get("Background") or world.node_tree.nodes.new("ShaderNodeBackground")
bg.inputs[0].default_value, bg.inputs[1].default_value = (.34, .50, .95, 1), .62
scene.render.engine = "CYCLES"
cy = scene.cycles
try:
    pr = bpy.context.preferences.addons["cycles"].preferences
    pr.compute_device_type = "OPTIX"
    pr.get_devices()
    for dv in pr.devices:
        dv.use = dv.type == "OPTIX"
    cy.device = "GPU"
except Exception as e:
    say("cpu", e)
cy.samples = 24 if QUICK else 96
cy.max_bounces = cy.diffuse_bounces = 3
SIZE = 512 if QUICK else 1024


def bake(o, target, samples):
    only(o)
    cy.samples = samples
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target=target, margin=6, use_clear=True)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def box_blur(a, k):
    p = np.pad(a, ((k, k), (k, k), (0, 0)), "edge")
    c = np.cumsum(np.cumsum(np.pad(p, ((1, 0), (1, 0), (0, 0))), 0), 1)
    n = 2 * k + 1
    return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n ** 2


def write_png(path, rgba):
    im = bpy.data.images.new("out", rgba.shape[1], rgba.shape[0], alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.alpha_mode = "CHANNEL_PACKED"
    im.pixels.foreach_set(rgba.astype(np.float32).ravel())
    im.filepath_raw, im.file_format = str(path), "PNG"
    im.save()
    bpy.data.images.remove(im)


ICE_TINT, PAINT = np.array([.26, .80, .86]), np.array([1.0, .16, .46])
if BAKE:
    nt = MAT["Snow"].node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    nt.nodes.active = tex
    for i, o in tiles:
        img = bpy.data.images.new(f"L{i}", SIZE, SIZE, float_buffer=True)
        img.colorspace_settings.name = "Non-Color"
        tex.image = img
        bake(o, "IMAGE_TEXTURES", cy.samples)
        px = np.empty(SIZE * SIZE * 4, np.float32)
        img.pixels.foreach_get(px)
        light = px.reshape(SIZE, SIZE, 4)[..., :3].astype(float)
        np.save(WORK / f"light_{i:02d}.npy", light.astype(np.float16))
        bpy.data.images.remove(img)
        if i % 5 == 0:
            say("terrain light", i, light.mean().round(3), np.percentile(light, 98).round(3))
    for group in (R_OBJ, P_OBJ):
        for i, o in group:
            ca = o.data.color_attributes.new("Light", "FLOAT_COLOR", "CORNER")
            o.data.color_attributes.active_color = ca
            bake(o, "VERTEX_COLORS", 48)
    say("rock and prop light done")

# compose terrain textures: light x colour, ice mask in alpha
for i, o in tiles:
    f = WORK / f"light_{i:02d}.npy"
    if not f.exists():
        continue
    light = np.load(f).astype(float)
    n = light.shape[0]
    k = max(1, n // 512)
    soft = box_blur(light, k)
    j, q = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)
    u, z = unwarp(j), 20 + i * CH - 1.5 + (q - .01) / .98 * (CH + 3)
    x = vc.centre(z) + u
    ic, pa = vc.ice(x, z), vc.paint(x, z)
    col = np.ones((n, n, 3))
    col = col * (1 - ic[..., None]) + ICE_TINT * ic[..., None]
    pa = box_blur((pa * (.72 + .2 * vc.noise(x, z, 1.3, 30)))[..., None], 1)
    col = col * (1 - pa) + PAINT * pa
    rgb = srgb(soft * col * .70)
    write_png(OUT / f"Terrain_{i:02d}.png", np.dstack([rgb, ic]))
say("terrain textures written")


def final_colours(o, kind):
    """One exported colour: light times tint; alpha is snow cover on rock and flag swing on props."""
    me = o.data
    n = len(me.loops)
    L = np.ones((n, 4))
    if "Light" in me.color_attributes:
        q = np.empty(n * 4, np.float32)
        me.color_attributes["Light"].data.foreach_get("color", q)
        L = q.reshape(-1, 4).astype(float)
    li = np.empty(n, int)
    me.loops.foreach_get("vertex_index", li)
    alpha = np.zeros(n)
    rgb = L[:, :3] * .66
    if kind == "rock":
        no = np.array([v.normal for v in me.vertices])[li][:, 2]
        alpha = np.clip((no - .42) / .25, 0, 1)
        # one light per facet keeps the edges hard; a little of the corner light keeps the shade at the foot
        face = rgb.reshape(-1, 3, 3).mean(1, keepdims=True)
        rgb = (face * .72 + rgb.reshape(-1, 3, 3) * .28).reshape(-1, 3)
        fn = np.empty(len(me.polygons) * 3)
        me.polygons.foreach_get("normal", fn)
        alpha = np.repeat(np.clip((fn.reshape(-1, 3)[:, 2] - .22) / .34, 0, 1), 3)
    else:
        q = np.empty(n * 4, np.float32)
        me.color_attributes["Tint"].data.foreach_get("color", q)
        t = q.reshape(-1, 4)[:, :3].astype(float)
        rgb = rgb * t
        flag = np.all(np.abs(t - PNK) < .02, 1)
        alpha = flag * 1.0
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    out = np.concatenate([np.clip(rgb, 0, 1), alpha[:, None]], 1).astype(np.float32)
    ca.data.foreach_set("color", out.ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0


for i, o in R_OBJ:
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    final_colours(o, "rock")
for i, o in P_OBJ:
    final_colours(o, "prop")

F_OBJ = []
for i in range(N):
    if not trees[i]:
        continue
    g = Geo()
    cols = []
    for x, y, z, h, k, yw, sunlit, tone, near in trees[i]:
        wd = h * .5
        shade = np.array([1.0, .93, .84]) if sunlit else np.array([.42, .52, .80])
        shade = shade * tone
        for c in range(3 if near else 2):
            a = math.radians(yw + c * (60 if near else 90))
            dx, dz = math.cos(a) * wd / 2, math.sin(a) * wd / 2
            u0 = k / 3
            # cut to the tree's outline: foot, skirt, tip
            rows = [(0, .12), (.115, .16), (.125, 1.0), (.42, .80), (.74, .40), (1, .07)]
            for (t0, w0), (t1, w1) in zip(rows[:-1], rows[1:]):
                q = [[x - dx * w0, y + h * t0, z - dz * w0], [x + dx * w0, y + h * t0, z + dz * w0], [x + dx * w1, y + h * t1, z + dz * w1], [x - dx * w1, y + h * t1, z - dz * w1]]
                m = lambda w, t, s: (u0 + (.5 + s * w * .5 * .953) / 3, .012 + t * .976)
                g.face(q, [m(w0, t0, -1), m(w0, t0, 1), m(w1, t1, 1), m(w1, t1, -1)])
                lo, hi = shade * (.55 + .45 * t0 ** .5), shade * (.55 + .45 * t1 ** .5)
                cols += [(*hi, t1 ** 2), (*hi, t1 ** 2), (*lo, t0 ** 2), (*lo, t0 ** 2)]
    o = geo_object(f"Trees_{i:02d}", g, "Trees")
    o.data.color_attributes.remove(o.data.color_attributes["Tint"])
    ca = o.data.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.clip(np.array(cols), 0, 1).astype(np.float32).ravel())
    F_OBJ.append((i, o))
C_OBJ = []
for i in range(N):
    g = walls[i]
    v, f = [np.array(g.v).reshape(-1, 3)], [np.array([(q[0], q[k], q[k + 1]) for q in g.f for k in range(1, len(q) - 1)]).reshape(-1, 3)]
    n = len(v[0])
    t = trunks[i]
    if t.f:
        v.append(np.array(t.v))
        f.append(np.array([(q[0], q[k], q[k + 1]) for q in t.f for k in range(1, len(q) - 1)]) + n)
        n += len(t.v)
    if solid[i][1]:
        v.append(np.concatenate(solid[i][0]))
        f.append(np.concatenate(solid[i][1]) + n)
    v, f = np.concatenate(v), np.concatenate(f).astype(int)
    if len(f):
        C_OBJ.append((i, new_object(f"Solid_{i:02d}", v, [tuple(q) for q in f.tolist()])))


def export(name, objs, normals="OFF"):
    for q in bpy.context.selected_objects:
        q.select_set(False)
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.fbx(filepath=str(OUT / f"{name}.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS",
                             axis_forward="-Z", axis_up="Y", bake_space_transform=True, use_mesh_modifiers=False, mesh_smooth_type=normals,
                             add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")


# the slope's back edge rolls down behind the hut's snow instead of ending in the air
bm = bmesh.new()
bm.from_mesh(tiles[0][1].data)
edge = [e for e in bm.edges if e.is_boundary and all(abs(v.co.y + 20) < .1 for v in e.verts)]
for back, down in ((1.2, .5), (1.6, 1.6), (1.6, 4), (1, 9)):
    r = bmesh.ops.extrude_edge_only(bm, edges=edge)["geom"]
    for v in r:
        if isinstance(v, bmesh.types.BMVert):
            v.co.y += back
            v.co.z -= down
    edge = [e for e in r if isinstance(e, bmesh.types.BMEdge) and e.is_boundary and all(v in r for v in e.verts)]
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
bm.to_mesh(tiles[0][1].data)
bm.free()
export("VillageTerrain", [o for _, o in tiles])
export("VillageRocks", [o for _, o in R_OBJ], "FACE")
export("VillageProps", [o for _, o in P_OBJ], "FACE")
export("VillageTrees", [o for _, o in F_OBJ])
export("VillageSolid", [o for _, o in C_OBJ])
count = lambda s: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for _, o in s)
stats = dict(terrain=count(tiles), rocks=count(R_OBJ), props=count(P_OBJ), trees=count(F_OBJ), solid=count(C_OBJ),
             worst_three=max(sum(count([q for q in s if q[0] in (i, i + 1, i + 2)]) for s in (tiles, R_OBJ, P_OBJ, F_OBJ)) for i in range(N)))
(WORK / "stats.json").write_text(json.dumps(stats))
say("exported", stats)
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "village.blend"), compress=True)
say("saved")
