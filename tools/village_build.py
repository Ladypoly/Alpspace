"""Builds the Village Run in headless Blender: terrain, rock, forest, village, chute, cables, FBX.
No light in here: colours only, and a second UV set for the lightmap Bakery makes in Unity (tools/AlpLight.cs).

blender -b --factory-startup --python tools/village_build.py -- [--quick] [--render]
"""
import json
import math
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import village_course as vc
from arch_build import arch, banner
from meshkit import Geo, frame, rock, rot_y

ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
QUICK, RENDER = "--quick" in ARGS, "--render" in ARGS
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
side = np.concatenate([np.arange(0, 52, du), np.arange(52, 80, du * 1.5), np.arange(80, 110, 5), np.arange(110, 196, 12)])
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
w = np.clip(.3 + np.maximum(np.abs(U) - 52, 0) / 60, .3, 1).ravel()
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
mod.ratio = .28 if QUICK else .135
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
    t = np.where(a < 74, a / 74 * .42, .42 + (np.minimum(a, 196) - 74) / 122 * .078)
    return .5 + np.sign(u) * t


def unwarp(q):
    s = q - .5
    a = np.abs(s)
    return np.sign(s) * np.where(a < .42, a / .42 * 74, 74 + (a - .42) / .078 * 122)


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
    me.uv_layers.new(name="Light").data.foreach_set("uv", q.ravel())
    me.materials.append(MAT["Snow"])

# ---- rocks -----------------------------------------------------------------
rng = np.random.default_rng(12)
PIECE = dict(np.load(ROOT / "output/crag/pieces.npz"))  # sculpted by crag_sculpt.py, baked by crag_bake.py; faces wind as Blender wants them
rocks, farrocks = ({i: [] for i in range(N)} for _ in range(2))
solid = {i: [[], [], 0] for i in range(N)}


def pack_light(name):
    """The lightmap layout of one sculpted piece: its unwrapped parts, sized by their real area, packed into one square."""
    me = bpy.data.meshes.new("pack")
    v, f = PIECE[name + "_v"], PIECE[name + "_f"]
    me.from_pydata(v.tolist(), [], f.tolist())
    me.uv_layers.new(name="u").data.foreach_set("uv", PIECE[name + "_uv"].astype(np.float32).ravel())
    o = bpy.data.objects.new("pack", me)
    scene.collection.objects.link(o)
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=.012, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    q = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers[0].data.foreach_get("uv", q)
    bpy.data.objects.remove(o)
    area = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2
    return np.clip(q.reshape(-1, 2), 0, 1), math.sqrt(area)


LIGHT_UV = {k[:-2]: pack_light(k[:-2]) for k in PIECE if k.endswith("_v") and k[:-2] + "_uv" in PIECE}


def shelves(sizes):
    """Squares of these sizes laid out in rows inside the unit square: scale, and the corner of each."""
    order = np.argsort(-np.asarray(sizes))
    lo, hi = 0.0, 1 / max(sizes)
    best = None
    for _ in range(30):
        k = (lo + hi) / 2
        at, x, y, row = [None] * len(sizes), 0.0, 0.0, 0.0
        for i in order:
            s = sizes[i] * k
            if x + s > 1:
                x, y, row = 0.0, y + row, 0.0
            row = max(row, s)
            at[i] = (x, y)
            x += s
        if y + row <= 1:
            lo, best = k, (k, at)
        else:
            hi = k
    return best


def add(store, z, v, f):
    s = store[chunk(z)]
    s[0].append(v)
    s[1].append(np.asarray(f) + s[2])
    s[2] += len(v)


ICICLE = (.561, .841, .961)


def last(z): return min(z, vc.Z1 - 42)  # no big rock may hang over the end of the snow behind the finish


def open_rim(name):
    """The points round the open foot of a piece."""
    v, f = np.round(PIECE[name + "_v"], 3), PIECE[name + "_f"]
    u, at = np.unique(v, axis=0, return_inverse=True)
    e = np.sort(at.ravel()[np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])], 1)
    q, n = np.unique(e, axis=0, return_counts=True)
    return u[np.unique(q[n == 1])]


RIM = {n: open_rim(n) for n in ("cliff_a", "cliff_b", "cliff_c", "tower", "spire", "boulder_a", "boulder_b", "ice_a", "ice_b", "rock_arch")}


def put_rock(name, x, y, z, yaw, s, hard=True, plain=False):
    """One sculpted piece, turned about the upright axis. s: size, or (along, up, out). plain: only the light version, for far away."""
    k = np.broadcast_to(np.asarray(s, float), 3)
    rim = RIM.get(name)
    if rim is not None:  # on steep ground it sinks until the open foot is under the snow all round
        w = rim * k @ rot_y(yaw).T + [x, y, z]
        y -= float(np.clip((w[:, 1] - vc.terrain(w[:, 0], np.minimum(w[:, 2], vc.Z1 - 1))).max() + .15, 0, .45 * k[1] * np.ptp(PIECE[name + "_v"][:, 1])))
    place = lambda v: v * k @ rot_y(yaw).T + [x, y, z]
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    hue = rng.uniform(0, 1)
    for store, tag in ((rocks, "_far" if plain else ""), (farrocks, "_dist")):
        store[chunk(z)].append((place(PIECE[name + tag + "_v"]), PIECE[name + tag + "_f"], PIECE[name + tag + "_uv"], c, sn, hue, LIGHT_UV[name + tag][0], LIGHT_UV[name + tag][1] * float(np.prod(k)) ** (1 / 3)))
    v = place(PIECE[name + "_touch_v"])
    f = PIECE[name + "_touch_f"][:, ::-1]
    add(solid if hard else shade_only, z, v, f)
    return place


shade_only = {i: [[], [], 0] for i in range(N)}  # out of reach, but it still throws a shadow
busy = []  # discs nothing else may stand in: x, z, radius
ground = lambda x, z: float(vc.terrain(x, z))
for q, (z, u, r, h) in enumerate(vc.TOWERS):
    x = float(vc.centre(z)) + u
    k = r / 4.9
    put_rock(("tower", "spire")[q % 2], x, ground(x, z) - .8, z, q * 71, (k, np.clip((h + .8) / (15, 20)[q % 2], k * .8, k * 1.5), k))
    for e, (dx, dz, big) in enumerate(((.95, -.6, .24), (-.9, .7, .2), (.3, 1.1, .15))):
        put_rock(("boulder_a", "boulder_b")[(q + e) % 2], x + r * dx, ground(x + r * dx, z + r * dz) - .1, z + r * dz, q * 33 + e * 100, r * big)
    busy.append((x, z, r + 5))
for sgn in (-1, 1):
    z = 60.0
    while z < 2470:
        wide = float(vc.floor_w(z))
        u = sgn * (wide + rng.uniform(27, 42))
        on_shelf = any(s["a"] - 14 < z < s["b"] + 18 and s["off"] * sgn > 0 for s in vc.SHELVES)
        if on_shelf:
            u = sgn * (76 + rng.uniform(4, 12))
        x = float(vc.centre(z)) + u
        k = rng.uniform(.62, 1.12)
        name = ("cliff_a", "cliff_b", "cliff_c", "cliff_a", "cliff_c")[rng.integers(0, 5)]
        if (z < 2100 or rng.random() < .5) and not vc.in_cut(z, u, 14):
            yw = float(vc.yaw(z)) - sgn * 90 + rng.uniform(-16, 16)
            out = np.array([math.sin(math.radians(yw)), math.cos(math.radians(yw))]) * 3.4 * k
            along = np.array([out[1], -out[0]]) / 3.4 * 9
            y = min(ground(x + out[0] + e * along[0], z + out[1] + e * along[1]) for e in (-1, 0, 1)) - .3
            put_rock(name, x, y, z, yw, (k * rng.uniform(.9, 1.2), k * rng.uniform(.85, 1.15), k), hard=not on_shelf)
            busy.append((x, z, 8 * k))
            for e in range(rng.integers(1, 4)):  # what broke off lies at the foot
                q = rng.uniform(-13, 13) * k
                bx, bz = x + out[0] * rng.uniform(1.5, 3.2) + along[0] / 9 * q, z + out[1] * rng.uniform(1.5, 3.2) + along[1] / 9 * q
                put_rock(("boulder_a", "boulder_b")[e % 2], bx, ground(bx, bz) - .1, bz, rng.uniform(0, 360), rng.uniform(.35, 1.1) * k)
        z += rng.uniform(21, 36)
    z = 45.0
    while z < 2500:  # a second band higher up the wall
        u = sgn * (float(vc.floor_w(z)) + rng.uniform(62, 84))
        x = float(vc.centre(z)) + u
        if abs(u) < 118:
            k = rng.uniform(1.05, 1.6)
            put_rock(("cliff_a", "cliff_b", "cliff_c")[rng.integers(0, 3)], x, ground(x - sgn * 5, last(z)) - .8, last(z), float(vc.yaw(z)) - sgn * 90 + rng.uniform(-20, 20), (k * 1.15, k, k), hard=False, plain=True)
        z += rng.uniform(34, 58)
    z = 40.0
    while z < 2520:  # the skyline: broken teeth along both rims
        u = sgn * rng.uniform(118, 160)
        x = float(vc.centre(z)) + u
        k = rng.uniform(1.7, 2.7)
        put_rock(("cliff_b", "cliff_a", "spire", "cliff_b")[rng.integers(0, 4)], x, ground(x, last(z)) - 6, last(z), float(vc.yaw(z)) - sgn * 90 + rng.uniform(-35, 35), (k, k * rng.uniform(.9, 1.35), k), hard=False, plain=True)
        z += rng.uniform(34, 58)
ARCH_TIPS = []
for q, (z, icy) in enumerate(vc.ARCHES):  # they stand on the banks, square to the way down
    x = float(vc.centre(z)) + vc.best_u(z)
    yw = float(vc.yaw(z))
    side = np.array([math.cos(math.radians(yw)), -math.sin(math.radians(yw))]) * (22 if icy else 19.5)
    y0 = ground(x, z)
    y = float(np.clip(min(ground(x + s * side[0], z + s * side[1]) for s in (-1, 1)) - .4, y0 + (.5 if icy else -1.0), y0 + 5.5))
    name = ("ice_a", "ice_b")[q % 2] if icy else "rock_arch"
    place = put_rock(name, x, y, z, yw + 180 * (q // 2 % 2), 1.0)
    v, f = PIECE[name + "_v"], PIECE[name + "_f"]
    n = -np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    c = v[f].mean(1)
    ARCH_TIPS.append((z, place(c[(n[:, 1] < -.45) & (c[:, 1] > 6.5)])))
say("rocks", sum(len(p[1]) for s in rocks.values() for p in s), "far", sum(len(p[1]) for s in farrocks.values() for p in s))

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
    y = float(vc.level(z, u)) if fall else gy(x, z)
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
            g.lathe([(.0, -ln), (.05, -.02)], e, 3, "snow", ICICLE)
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
    fall = float(vc.level(q["z"] - 12, q["u"]) - vc.level(q["z"] + 12, q["u"])) / 24 * .8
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

# icicles under the arches
for z, tips in ARCH_TIPS:
    r = np.random.default_rng(int(z))
    for q in tips[r.permutation(len(tips))[:46]]:
        ln = r.uniform(.5, 1.6) * (2.1 if r.random() < .3 else 1)
        props[chunk(z)].lathe([(0, -ln), (.05 + ln * .025, -ln * .45), (.09 + ln * .06, .35)], q + [r.uniform(-.3, .3), 0, r.uniform(-.3, .3)], 5, "snow", ICICLE)

# start gate, finish arch, flags on every lip, race pylons
def banner_arch(z, half, h, cell, tint, u=0.0, **more):
    x = float(vc.centre(z)) + u
    arch(props[chunk(z)], x, z, half, h, gy, cell, tint, bpy=bpy, seed=int(z), **more)
    busy.extend((x + s * half, z, 4) for s in (-1, 1))


banner_arch(vc.START + 6, 11, 6.2, 3, RED, title="VILLAGE RUN", back="ALPSPACE")
banner_arch(vc.FINISH, 24, 8.5, 2, YEL, title="FINISH", ink=(1, .72, .10), plate=(.035, .035, .05))
# every other way down is announced: yellow arrows over a cut, pink over a high road
for c in vc.CUTS:
    banner_arch(c["z0"] + 26, 8.5, 6.0, 4, YEL, title="SHORTCUT", u=float(c["u"](c["z0"] + 26)))
for q in vc.ISLANDS:
    banner_arch(q["a"] + 62, 9.0, 6.6, 4, (1.0, .27, .60), title="HIGH LINE", u=q["hi"] * 31.0)
WAYS = [vc.way(k) for k in vc.WAYS]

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
        wall = [[xa, ya + .12, za], [xb, yb + .12, zb], [xb, yb + 2.6, zb], [xa, ya + 2.6, za]]
        walls[chunk(za)].poly(wall if s > 0 else [wall[1], wall[0], wall[3], wall[2]], "stone")  # solid, taller than it looks
        foot = np.array([[xa + (xb - xa) * t, 0, za + (zb - za) * t] for t in np.linspace(0, 1, 9)])
        foot[:, 1] = [gy(q[0], q[2]) + .16 for q in foot]
        facing = np.tile(np.array([-s, 0, .02]) / math.hypot(1, .02), (9, 1))
        banner(g, foot, np.tile([0, 1.0, 0], (9, 1)), facing, .92, 3 if k % 2 else 2, RED if k % 2 else YEL, depth=.16, lip=.07, snow=.13, seed=k + 40)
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
want = 1550
tries = 0
count = 0
while count < want and tries < 60000:
    tries += 1
    z = rng.uniform(70, 2490)
    a = rng.uniform(0, 1)
    wide = float(vc.floor_w(z))
    u = rng.choice((-1, 1)) * (wide + 2 + (a ** 1.4) * 62)
    inner = 590 < z < 790 or 380 < z < 560 or 1640 < z < 1930 or 1000 < z < 1340
    if inner and rng.random() < .16:
        u = rng.uniform(-wide, wide)
    x = float(vc.centre(z)) + u
    if vc.noise(x, z, 42, 21) + .45 * vc.noise(x, z, 15, 22) < (-.32 if 380 < z < 1000 else -.08):
        continue
    if any((x - bx) ** 2 + (z - bz) ** 2 < br * br for bx, bz, br in busy):
        continue
    if vc.in_cut(z, u) or any(abs(u - float(f(z))) < 5.5 for f in WAYS):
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
    h = (rng.uniform(9, 18) if rng.random() < .68 else rng.uniform(4, 8)) * (1 if abs(u) > wide else .8)
    trees[chunk(z)].append((x, y - .35, z, h, int(rng.integers(0, 4)), rng.uniform(0, 180), lit((x, y + h * .6, z)), rng.uniform(.88, 1.08), abs(u) < wide + 14))
    busy.append((x, z, 1.4 + h * .08))
    if abs(u) < wide + 14:
        trunks[chunk(z)].tube([[x, y - 1, z], [x, y + 5, z]], .34, 5, "beam", cap=False)
    count += 1
say("trees", count, "of tries", tries)

proxy = Geo()
for i in range(N):
    for x, y, z, h, k, yw, *_ in trees[i]:
        proxy.lathe([(.18 * h, h * .14), (.13 * h, h * .36), (.10 * h, h * .37), (.055 * h, h * .68), (0, h * .98)], (x, y, z), 7, "beam")


LIGHT = {}


def own_sheets(o, light):
    """Puts the sheets that came with the arches on top of the unwrapped rest of the lightmap."""
    me = o.data
    me.calc_loop_triangles()
    q = np.empty(len(me.loops) * 2, np.float32)
    me.uv_layers["Light"].data.foreach_get("uv", q)
    q = q.reshape(-1, 2)
    rest = [t for t in me.loop_triangles if t.polygon_index not in light]
    flat = sum(abs(np.cross(q[t.loops[1]] - q[t.loops[0]], q[t.loops[2]] - q[t.loops[0]])) / 2 for t in rest)
    fine = 1.4 * math.sqrt(flat / max(sum(t.area for t in rest), 1e-6))  # share of the map per metre: a little sharper than the rest
    sheets = {}
    for k, (s, c) in light.items():
        sheets.setdefault(s, []).append((me.polygons[k].loop_indices, c[::-1]))
    gap, box = .006, {}
    for s, fs in sheets.items():
        a = np.array([p for _, c in fs for p in c])
        lo, size = a.min(0), np.maximum(np.ptp(a, axis=0), .02)
        turn = size[1] > size[0]
        box[s] = (lo, size[::-1] if turn else size, turn)

    def pack(k):
        x, y, row, put = 0.0, 0.0, 0.0, {}
        for s in sorted(box, key=lambda s: -box[s][1][1]):
            w, h = box[s][1] * k
            if w + 2 * gap > 1:
                return 9, put
            if x + w + 2 * gap > 1:
                x, y, row = 0.0, y + row, 0.0
            put[s] = (x + gap, y + gap)
            x, row = x + w + 2 * gap, max(row, h + 2 * gap)
        return y + row, put
    # a board is read from afar and only 1.7 m high: the sheets always get a good part of the map, however much else stands in this section
    top = min(max(pack(fine)[0] / (1 + pack(fine)[0]), .42), .68)
    a, b = 0.0, 4.0
    for _ in range(40):
        a, b = ((a + b) / 2, b) if pack((a + b) / 2)[0] <= top else (a, (a + b) / 2)
    k, put = a, pack(a)[1]
    q[:, 1] *= 1 - top
    for s, fs in sheets.items():
        (lo, size, turn), (px, py) = box[s], put[s]
        for loops, c in fs:
            for li, p in zip(loops, c):
                d = np.array(p) - lo
                d = d[::-1] if turn else d
                q[li] = px + d[0] * k, 1 - top + py + d[1] * k
    me.uv_layers["Light"].data.foreach_set("uv", q.astype(np.float32).ravel())
    say(f"{o.name}: {len(sheets)} own sheets take {top:.0%} of the lightmap, a board is {1.7 * k * 512:.1f} pixels high at 512")


def geo_object(name, g, mat):
    if not g.f:
        return None
    F = g.f
    if g.light:  # faces of one sheet share their corners, so that they are shaded as one surface
        at, F = {}, list(g.f)
        for k, (sheet, _) in g.light.items():
            F[k] = tuple(at.setdefault((sheet, *np.round(g.v[i], 4)), i) for i in g.f[k])
    o = new_object(name, np.array(g.v), F)
    if g.light:
        o.data.polygons.foreach_set("use_smooth", [k in g.light for k in range(len(F))])
        o.data.set_sharp_from_angle(angle=math.radians(38))
        LIGHT[name] = g.light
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
WHOLE = [np.concatenate([np.array([v.co for v in o.data.vertices]) for _, o in tiles])]
n, FACES = 0, []
for _, o in tiles:
    FACES.append(np.array([p.vertices for p in o.data.polygons]) + n)
    n += len(o.data.vertices)
for st in (solid, shade_only):
    for i in range(N):
        if st[i][1]:
            WHOLE.append(B(np.concatenate(st[i][0])))
            FACES.append(np.concatenate(st[i][1])[:, ::-1] + n)
            n += len(WHOLE[-1])
CAST = BVHTree.FromPolygons(np.concatenate(WHOLE).tolist(), np.concatenate(FACES).tolist())
_r = np.random.default_rng(5)
RAYS = _r.normal(size=(14, 3))
RAYS /= np.linalg.norm(RAYS, axis=1, keepdims=True)
SUNS = [(TO_SUN + Vector(_r.normal(size=3) * .022)).normalized() for _ in range(5)]


def rock_object(name, pieces):
    """Joins the pieces of one section. Colour: g snow drifted over the foot, b this piece's tone. Second UV: lightmap, third: how it is turned."""
    v = np.concatenate([p[0] for p in pieces])
    o_, F = 0, []
    for p in pieces:
        F.append(p[1] + o_)
        o_ += len(p[0])
    o = new_object(name, v, [tuple(q) for q in np.concatenate(F).tolist()], flip=False)
    me = o.data
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    vi = np.concatenate(F).ravel()
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([p[2].reshape(-1, 2) for p in pieces]).ravel())
    size, at = shelves([p[7] for p in pieces])
    me.uv_layers.new(name="Light").data.foreach_set("uv", np.concatenate([p[6] * (p[7] * size) + at[q] for q, p in enumerate(pieces)]).astype(np.float32).ravel())
    me.uv_layers.new(name="Turn").data.foreach_set("uv", np.concatenate([np.tile([p[3], p[4]], len(p[1]) * 3) for p in pieces]))
    hue = np.concatenate([np.full(len(p[0]), p[5]) for p in pieces])
    above = v[:, 1] - vc.terrain(v[:, 0], v[:, 2])
    col = np.ones((len(v), 4))
    col[:, 1] = np.clip(1 - above / .9, 0, 1)
    col[:, 2] = hue
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    # stored through the byte colour's curve, read back linear like the other sections' colours
    ca.data.foreach_set("color", col[vi].astype(np.float32).ravel())
    me.color_attributes.active_color = ca
    me.materials.append(MAT["Rock"])
    return o


R_OBJ = [(i, rock_object(f"Rocks_{i:02d}", rocks[i])) for i in range(N) if rocks[i]]
RF_OBJ = [(i, rock_object(f"FarRocks_{i:02d}", farrocks[i])) for i in range(N) if farrocks[i]]
for _, o in RF_OBJ:
    o.hide_render = True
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
# terrain colour: ice and paint on white, ice mask in alpha
def terrain_colour(i):
    n = SIZE
    j, q = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n)
    u, z = unwarp(j), 20 + i * CH - 1.5 + (q - .01) / .98 * (CH + 3)
    x = vc.centre(z) + u
    ic, pa = vc.ice(x, z), vc.paint(x, z)
    col = np.ones((n, n, 3))
    col = col * (1 - ic[..., None]) + ICE_TINT * ic[..., None]
    pa = box_blur((pa * np.clip(.62 + .42 * vc.noise(x, z, .9, 30) + .25 * vc.noise(x, z, 3.1, 31), 0, 1))[..., None], 2)
    col = col * (1 - pa) + PAINT * pa
    return np.dstack([srgb(col), ic])


with ThreadPoolExecutor(8) as pool:
    for i, px in enumerate(pool.map(terrain_colour, range(N))):
        write_png(OUT / f"Terrain_{i:02d}.png", px)
say("terrain colours written")


ICY = .3  # alpha of ice hanging in the air: light comes through it, so AlpProp gives it some of its own


def final_colours(o):
    """Exported colour of a prop: its tint; alpha is how far a flag swings. And a second UV set for the lightmap."""
    me = o.data
    q = np.empty(len(me.loops) * 4, np.float32)
    me.color_attributes["Tint"].data.foreach_get("color", q)
    t = q.reshape(-1, 4)[:, :3].astype(float)
    flag = np.all(np.abs(t - PNK) < .02, 1) * 1.0 + np.all(np.abs(t - ICICLE) < .004, 1) * ICY
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.concatenate([np.clip(t, 0, 1), flag[:, None]], 1).astype(np.float32).ravel())
    me.color_attributes.active_color = ca
    me.color_attributes.render_color_index = 0
    me.uv_layers.new(name="Light")
    me.uv_layers.active = me.uv_layers["Light"]
    only(o)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="DESELECT" if o.name in LIGHT else "SELECT")
    if o.name in LIGHT:
        bpy.ops.object.mode_set(mode="OBJECT")
        me.polygons.foreach_set("select", [k not in LIGHT[o.name] for k in range(len(me.polygons))])
        bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=0, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if o.name in LIGHT:
        own_sheets(o, LIGHT[o.name])
    me.uv_layers.active = me.uv_layers["UVMap"]


for i, o in P_OBJ:
    final_colours(o)
(OUT / "signs.json").write_text(json.dumps(sorted(k[-2:] for k in LIGHT)), encoding="utf-8")  # these sections' props get a lightmap of their own

F_OBJ = []
for i in range(N):
    if not trees[i]:
        continue
    g = Geo()
    cols = []
    for x, y, z, h, k, yw, sunlit, tone, near in trees[i]:
        wd = h * .57
        warm, cool = np.array([1.20, 1.0, .78]), np.array([.40, .52, .84])
        for c in range(3 if near else 2):
            a = math.radians(yw + c * (60 if near else 90))
            dx, dz = math.cos(a) * wd / 2, math.sin(a) * wd / 2
            u0 = k / 4
            # cut to the tree's outline: foot, skirt, tip
            rows = [(0, .12), (.115, .16), (.125, 1.0), (.42, .80), (.74, .40), (1, .07)]
            for (t0, w0), (t1, w1) in zip(rows[:-1], rows[1:]):
                q = [[x - dx * w0, y + h * t0, z - dz * w0], [x + dx * w0, y + h * t0, z + dz * w0], [x + dx * w1, y + h * t1, z + dz * w1], [x - dx * w1, y + h * t1, z - dz * w1]]
                m = lambda w, t, s: (u0 + (.5 + s * w * .5 * .953) / 4, .012 + t * .976)
                g.face(q, [m(w0, t0, -1), m(w0, t0, 1), m(w1, t1, 1), m(w1, t1, -1)])
                # the side turned to the sun is warm, the other falls into blue shade; both darken towards the foot
                tint = lambda w, t, s: (*(tone * (.52 + .48 * t ** .6) * (cool + (warm - cool) * (np.clip(.5 + .62 * s * w ** .5 * (dx * -SUN[0] + dz * -SUN[2]) / (wd / 2), 0, 1) if sunlit else .0))), t ** 2)
                cols += [tint(w1, t1, -1), tint(w1, t1, 1), tint(w0, t0, 1), tint(w0, t0, -1)]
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
export("VillageRocks", [o for _, o in R_OBJ])
for _, o in RF_OBJ:
    o.hide_render = False
export("VillageRocksFar", [o for _, o in RF_OBJ])
export("VillageProps", [o for _, o in P_OBJ], "FACE")
export("VillageTrees", [o for _, o in F_OBJ])
export("VillageSolid", [o for _, o in C_OBJ])
count = lambda s: sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for _, o in s)
stats = dict(terrain=count(tiles), rocks=count(R_OBJ), far_rocks=count(RF_OBJ), props=count(P_OBJ), trees=count(F_OBJ), solid=count(C_OBJ),
             worst_three=max(sum(count([q for q in s if q[0] in (i, i + 1, i + 2)]) for s in (tiles, R_OBJ, P_OBJ, F_OBJ)) for i in range(N)))
(WORK / "stats.json").write_text(json.dumps(stats))
say("exported", stats)
bpy.ops.wm.save_as_mainfile(filepath=str(WORK / "village.blend"), compress=True)
say("saved")
