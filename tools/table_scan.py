"""What a mountain looks like from straight above, for its model on the hut's table: height and colour of the snow, and the tops of what is built on it.
blender -b --factory-startup --python tools/table_scan.py -- City        writes output/hub/map/scan_City.npz (rows z, columns x, both in the course's metres)
... -- City folder file.npz        the same from models that are not in Assets yet"""
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parent.parent
name, *other = [q for q in " ".join(sys.argv[sys.argv.index("--") + 1:]).split(" --look")[0].split()]
D = ROOT / (other[0] if other else f"Assets/Alpspace/{name}")
TO = ROOT / (other[1] if other[1:] else f"output/hub/map/scan_{name}.npz")
STEP = 2.0


def load(file):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if not (D / file).exists():
        return []
    bpy.ops.import_scene.fbx(filepath=str(D / file))
    return [o for o in bpy.data.objects if o.type == "MESH"]


def soup(obs):
    V, F, U, M, n = [], [], [], [], 0
    for k, o in enumerate(obs):
        me = o.data
        me.calc_loop_triangles()
        v = np.empty(len(me.vertices) * 3)
        me.vertices.foreach_get("co", v)
        v = v.reshape(-1, 3)
        w = np.array(o.matrix_world)
        v = v @ w[:3, :3].T + w[:3, 3]
        t = np.empty(len(me.loop_triangles) * 3, int)
        me.loop_triangles.foreach_get("vertices", t)
        q = np.empty(len(me.loop_triangles) * 3, int)
        me.loop_triangles.foreach_get("loops", q)
        uv = np.zeros((len(me.loops), 2))
        if me.uv_layers:
            a = np.empty(len(me.loops) * 2)
            me.uv_layers[0].data.foreach_get("uv", a)
            uv = a.reshape(-1, 2)
        V.append(v), F.append(t.reshape(-1, 3) + n), U.append(uv[q].reshape(-1, 3, 2)), M.append(np.full(len(t) // 3, k))
        n += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(U), np.concatenate(M), [o.name for o in obs]


obs = load(f"{name}Terrain.fbx")
V, F, U, M, names = soup(obs)
print("terrain", V.min(0), V.max(0), names[:4])
G = {}
if "--look" in sys.argv:
    for f in sys.argv[sys.argv.index("--look") + 1:]:
        o = load(f)
        if o:
            a = soup(o)
            print(f, a[0].min(0).round(1), a[0].max(0).round(1), len(a[1]), a[4][:12])
    sys.exit(0)

import json  # noqa: E402

zs = np.arange(-60, -V[:, 1].min(), STEP) + STEP / 2
line = np.array(json.loads((D / "course.json").read_text(encoding="utf-8"))["line"])
half = min(max(230.0, np.abs(line[:, 0]).max() + 170), max(abs(V[:, 0].min()), V[:, 0].max()))  # the way itself wanders beside the middle
xs = np.arange(-half, half, STEP) + STEP / 2
tree = BVHTree.FromPolygons(V.tolist(), F.tolist(), all_triangles=True)
MISS = {s: float(np.mean([abs((tree.ray_cast(Vector((s * p[0], -p[2], p[1] + 12)), Vector((0, 0, -1)))[0] or Vector((0, 0, p[1] - 30))).z - p[1]) for p in line[::5]])) for s in (1, -1)}
print("miss", MISS)
SIDE = -1  # Blender has these files mirrored; the way on the ground says so


def shine(tree):
    H, K = np.full((len(zs), len(xs)), np.nan, np.float32), np.full((len(zs), len(xs)), -1, int)
    P = np.zeros((len(zs), len(xs), 3), np.float32)
    down = Vector((0, 0, -1))
    for i, z in enumerate(zs):
        for j, x in enumerate(xs):
            p, _, k, _ = tree.ray_cast(Vector((SIDE * x, -z, 900)), down)
            if p:
                H[i, j], K[i, j], P[i, j] = p.z, k, p
    return H, K, P


H, K, P = shine(tree)
C = np.zeros((*H.shape, 3), np.float32)
for m, n in enumerate(names):
    f = D / f"{n.split('.')[0]}.png"
    on = (K >= 0) & (M[np.maximum(K, 0)] == m)
    if not f.exists() or not on.any():
        continue
    im = bpy.data.images.load(str(f))
    im.scale(256, 256)
    px = np.empty(256 * 256 * 4, np.float32)
    im.pixels.foreach_get(px)
    px = px.reshape(256, 256, 4)
    k, p = K[on], P[on]
    a, b, c = (V[F[k, q]] for q in range(3))
    e0, e1, e2 = b - a, c - a, p - a
    d00, d01, d11, d20, d21 = ((q * r).sum(1) for q, r in ((e0, e0), (e0, e1), (e1, e1), (e2, e0), (e2, e1)))
    den = d00 * d11 - d01 * d01 + 1e-12
    s, t = (d11 * d20 - d01 * d21) / den, (d00 * d21 - d01 * d20) / den
    uv = U[k, 0] * (1 - s - t)[:, None] + U[k, 1] * s[:, None] + U[k, 2] * t[:, None]
    ij = np.clip((uv % 1 * 256).astype(int), 0, 255)
    C[on] = px[ij[:, 1], ij[:, 0], :3]
out = dict(xs=xs, zs=zs, h=H, c=C, side=SIDE)
for key, file in (("built", f"{name}Mass.fbx"), ("solid", f"{name}Solid.fbx")):
    o = load(file)
    if o:
        v, f, *_ = soup(o)
        out[key] = shine(BVHTree.FromPolygons(v.tolist(), f.tolist(), all_triangles=True))[0]
TO.parent.mkdir(parents=True, exist_ok=True)
np.savez(TO, **out)
print("side", SIDE, "seen", np.isfinite(H).mean().round(3), {k: float(np.isfinite(v).mean().round(3)) for k, v in out.items() if k in ("built", "solid")})
