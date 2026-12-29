"""Black Abyss, second step: the surface of abyss_ice.py's field as meshes. Snow ground is left out (the terrain has it), the rest is thinned by how near a rider comes, cut into the sections of 100 m, and every
corner gets its normal from the field, how open it stands, how much daylight soaks through the ice behind it, and how deep down a crack it lies. python tools/slopes/abyss_mesh.py a|b|c [triangles in thousands]"""
import sys
import time
from pathlib import Path

import numpy as np
import pymeshlab
from numba import njit, prange
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import abyss_parts as parts

BLOCK, (FRONT, BACK) = parts.BLOCK, parts.GLACIER[parts.BLOCK]
WANT = float(next((a for a in sys.argv[1:] if a[0].isdigit()), parts.WANT[BLOCK])) * 1000
T0 = time.time()
say = lambda *a: print("[mesh %4.0fs]" % (time.time() - T0), *a, flush=True)
q = np.load(parts.field())
F, K, zz, uu, hh, cx, by, gnd, G, CR = (q[k] for k in "F K zz uu hh cx by gnd G CR".split())
F = F.astype(np.float32)
STEP = zz[1] - zz[0]
SUN = np.array([.5505, -.4204, -.7206])


@njit(cache=True)
def nets(F, K):
    """Surface nets: one corner in every cell the surface runs through, one square for every edge it cuts."""
    a, b, c = F.shape
    idx = np.full((a - 1, b - 1, c - 1), -1, np.int32)
    n = 0
    for i in range(a - 1):
        for j in range(b - 1):
            for k in range(c - 1):
                s = 0
                for e in range(8):
                    s += F[i + (e & 1), j + (e >> 1 & 1), k + (e >> 2)] > 0
                if 0 < s < 8:
                    idx[i, j, k] = n
                    n += 1
    P = np.zeros((n, 3), np.float32)
    kind = np.zeros(n, np.uint8)
    for i in range(a - 1):
        for j in range(b - 1):
            for k in range(c - 1):
                m = idx[i, j, k]
                if m < 0:
                    continue
                w = 0
                x = y = z = 0.0
                cnt = np.zeros(6, np.int32)
                for e in range(8):
                    p = (i + (e & 1), j + (e >> 1 & 1), k + (e >> 2))
                    f0 = F[p]
                    if f0 > 0:
                        cnt[K[p]] += 1
                    for ax in range(3):
                        if e >> ax & 1:
                            continue
                        r = (p[0] + (ax == 0), p[1] + (ax == 1), p[2] + (ax == 2))
                        f1 = F[r]
                        if (f0 > 0) != (f1 > 0):
                            t = f0 / (f0 - f1)
                            x += p[0] + t * (ax == 0)
                            y += p[1] + t * (ax == 1)
                            z += p[2] + t * (ax == 2)
                            w += 1
                P[m, 0], P[m, 1], P[m, 2] = x / w, y / w, z / w
                kind[m] = np.argmax(cnt)
    Q = np.zeros((n * 3, 4), np.int32)
    f = 0
    for i in range(1, a - 1):
        for j in range(1, b - 1):
            for k in range(1, c - 1):
                s = F[i, j, k] > 0
                if s != (F[i + 1, j, k] > 0):
                    v = (idx[i, j - 1, k - 1], idx[i, j, k - 1], idx[i, j, k], idx[i, j - 1, k])
                    Q[f] = v if s else v[::-1]
                    f += 1
                if s != (F[i, j + 1, k] > 0):
                    v = (idx[i - 1, j, k - 1], idx[i - 1, j, k], idx[i, j, k], idx[i, j, k - 1])
                    Q[f] = v if s else v[::-1]
                    f += 1
                if s != (F[i, j, k + 1] > 0):
                    v = (idx[i - 1, j - 1, k], idx[i, j - 1, k], idx[i, j, k], idx[i - 1, j, k])
                    Q[f] = v if s else v[::-1]
                    f += 1
    return P, kind, Q[:f]


P, kind, Q = nets(F, K)
say("surface", len(P), len(Q), "kinds", np.bincount(kind))


def world(p):
    z, u, h = zz[0] + p[:, 0] * STEP, uu[0] + p[:, 1] * STEP, hh[0] + p[:, 2] * STEP
    return np.stack([np.interp(z, zz, cx) + u, np.interp(z, zz, by) + h, z], 1)


def grid(v):
    z = v[:, 2]
    return np.stack([(z - zz[0]) / STEP, (v[:, 0] - np.interp(z, zz, cx) - uu[0]) / STEP, (v[:, 1] - np.interp(z, zz, by) - hh[0]) / STEP], 1)


@njit(parallel=True, cache=True, fastmath=True)
def look(F, g):
    """The field between its points; outside the grid: air above, ice elsewhere."""
    n = len(g)
    o = np.empty(n, np.float32)
    a, b, c = F.shape
    for m in prange(n):
        x, y, z = g[m, 0], g[m, 1], g[m, 2]
        x, y, z = min(max(x, 0), a - 1.001), min(max(y, 0), b - 1.001), min(max(z, 0), c - 1.001)
        i, j, k = int(x), int(y), int(z)
        f, e, d = x - i, y - j, z - k
        o[m] = (((F[i, j, k] * (1 - f) + F[i + 1, j, k] * f) * (1 - e) + (F[i, j + 1, k] * (1 - f) + F[i + 1, j + 1, k] * f) * e) * (1 - d)
                + ((F[i, j, k + 1] * (1 - f) + F[i + 1, j, k + 1] * f) * (1 - e) + (F[i, j + 1, k + 1] * (1 - f) + F[i + 1, j + 1, k + 1] * f) * e) * d)
    return o


V = world(P)
# the snow ground is the terrain's own; its surface here lies .9 m under it, so ice meets snow without a gap. Beside a crack a strip of it stays: the ledge under the lip
near_crack = np.min([look(np.repeat(c[:, :, None], 2, 2).astype(np.float32), np.stack([P[:, 0], P[:, 1], P[:, 0] * 0], 1)) for c in CR], 0)
drop = (kind == 1) & (near_crack > 2.2)
edge = (P[:, 1] < 2) | (P[:, 1] > len(uu) - 4) | (P[:, 0] < 2) | (P[:, 0] > len(zz) - 4)
tri = np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]])
tri = tri[~(drop[tri].all(1) | edge[tri].any(1) | (kind[tri] == 5).all(1))]  # 5: the mammoth is a mesh of its own
# only what can be reached by the eye: not the hollows nobody can look into
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
_, lab = connected_components(sp.coo_matrix((np.ones(len(tri) * 2), (np.r_[tri[:, 0], tri[:, 1]], np.r_[tri[:, 1], tri[:, 2]])), shape=(len(V), len(V))), False)
size = np.bincount(lab[tri[:, 0]], minlength=lab.max() + 1)
rests = np.full(lab.max() + 1, 1e9)  # how near its lowest part comes to the snow
gi, gj = np.clip(np.round(P[:, 0]).astype(int), 0, len(zz) - 1), np.clip(np.round(P[:, 1]).astype(int), 0, len(uu) - 1)
np.minimum.at(rests, lab, hh[0] + P[:, 2] * (hh[1] - hh[0]) - gnd[gi, gj])
floats = (rests > 2.5) & (size < 60000)
say("pieces that hang in the air", int((floats & (size > 260)).sum()), size[floats & (size > 260)][:12])
keep = (size[lab[tri[:, 0]]] > 260) & ~floats[lab[tri[:, 0]]]
say("loose bits dropped", int((~keep).sum()), "triangles in", int(((size > 0) & (size <= 260)).sum()), "pieces; left in", int((size > 260).sum()))
tri = tri[keep]
import black_abyss as ab
ways = np.concatenate([np.stack([ab.S.centre(z_) + ab.way(k)(z_), ab.S.surface(ab.S.centre(z_) + ab.way(k)(z_), z_) + 1.6, z_], 1) for k in ab.WAYS for z_ in [np.arange(max(30, zz[0] - 60), zz[-1] + 60, 3.0)]])
far = cKDTree(ways).query(V)[0]
fine = np.clip(1.25 - far / 48, .10, 1)  # how much a corner is worth
fine[(kind == 2)] *= .35
h_ = V[:, 1] - np.interp(V[:, 2], zz, by)
fine[(kind == 2) & (V[:, 2] < FRONT + 24) & (h_ < 48)] = .55  # the wall in front is seen from the start on
used = np.unique(tri)
new = np.full(len(V), -1)
new[used] = np.arange(len(used))
ms = pymeshlab.MeshSet()
ms.add_mesh(pymeshlab.Mesh(vertex_matrix=V[used].astype(np.float64), face_matrix=new[tri], v_scalar_array=fine[used].astype(np.float64)))
say("to thin", len(tri))
ms.meshing_decimation_quadric_edge_collapse(targetfacenum=int(WANT), qualitythr=.35, preserveboundary=True, boundaryweight=.6, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=.0015, qualityweight=True)
m = ms.current_mesh()
V, T = m.vertex_matrix(), m.face_matrix()
say("thinned to", len(T), len(V))


@njit(parallel=True, cache=True, fastmath=True)
def soak(F, G, gnd, g, n, dirs, w, st):
    """Daylight that comes through the ice behind each corner: along each direction the ice it has to pass, 1 none, towards 0 for a lot."""
    N = len(g)
    o = np.zeros(N, np.float32)
    a, b, c = F.shape
    for m in prange(N):
        t = 0.0
        for d in range(len(dirs)):
            x, y, z = g[m, 0] - n[m, 0] * .7, g[m, 1] - n[m, 1] * .7, g[m, 2] - n[m, 2] * .7
            ice, out = 0.0, False
            for s in range(90):
                x += dirs[d, 0] * 1.5
                y += dirs[d, 1] * 1.5
                z += dirs[d, 2] * 1.5
                i, j, k = int(x + .5), int(y + .5), int(z + .5)
                if k >= c - 1:
                    out = True
                    break
                if i < 0 or j < 0 or i >= a or j >= b or k < 0:
                    out = j >= 0 and j < b and k >= 0
                    break
                if F[i, j, k] > 0:
                    ice += 1.5 * st
                    if ice > 60 or k * st < gnd[i, j]:
                        break
            if out:
                t += w[d] * np.exp(-ice / 10.5)
        o[m] = t
    return o


@njit(parallel=True, cache=True, fastmath=True)
def open_(F, g, n, dirs, st, reach):
    """How open a corner stands: share of the half sphere over it that is free for `reach` metres, near blockers counting most."""
    N = len(g)
    o = np.zeros(N, np.float32)
    a, b, c = F.shape
    for m in prange(N):
        t = wsum = 0.0
        for d in range(len(dirs)):
            co = dirs[d, 0] * n[m, 0] + dirs[d, 1] * n[m, 1] + dirs[d, 2] * n[m, 2]
            if co < .12:
                continue
            free = 1.0
            for s in range(1, int(reach / st) + 1):
                i, j, k = int(g[m, 0] + n[m, 0] * .9 + dirs[d, 0] * s + .5), int(g[m, 1] + n[m, 1] * .9 + dirs[d, 1] * s + .5), int(g[m, 2] + n[m, 2] * .9 + dirs[d, 2] * s + .5)
                if k >= c or i < 0 or j < 0 or k < 0 or i >= a or j >= b:
                    break
                if F[i, j, k] > 0:
                    free = s * st / reach
                    break
            t += co * free
            wsum += co
        o[m] = t / max(wsum, 1e-6)
    return o


g = grid(V)
e = .9
N = np.stack([look(F, g - np.eye(3)[k] * e) - look(F, g + np.eye(3)[k] * e) for k in range(3)], 1).astype(np.float64)
slope = np.interp(V[:, 2], zz, np.gradient(by, zz)), np.interp(V[:, 2], zz, np.gradient(cx, zz))
Ng = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-9)
# from the slanted grid to the world: h = y - base(z), u = x - centre(z)
Nw = np.stack([N[:, 1], N[:, 2], N[:, 0] - N[:, 1] * slope[1] - N[:, 2] * slope[0]], 1)
Nw /= np.linalg.norm(Nw, axis=1, keepdims=True) + 1e-9
fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
flip = (fn * Nw[T].mean(1)).sum()
say("faces look", "out" if flip > 0 else "in")
if flip < 0:
    T = T[:, ::-1]
    fn = -fn
# where the field's own slope is no use (thin edges) take the faces'
Vn = np.zeros_like(V)
for k in range(3):
    np.add.at(Vn, T[:, k], fn)
Vn /= np.linalg.norm(Vn, axis=1, keepdims=True) + 1e-9
Nw = np.where(((Nw * Vn).sum(1) < .35)[:, None], Vn, Nw)
rng = np.random.default_rng(1)
D = rng.normal(size=(40, 3))
D /= np.linalg.norm(D, axis=1, keepdims=True)
ao = open_(F, g, Ng, D, STEP, 9.0) * .6 + open_(F, g, Ng, D, STEP, 26.0) * .4
up = [np.array([.72, .55, .42])]  # grid axes (z, u, h): the sun first, then the sky round it
up = [np.array([-SUN[2], -SUN[0], -SUN[1]])]
for el, n in ((90, 1), (62, 5), (38, 6)):
    up += [np.array([np.cos(np.radians(el)) * np.cos(t), np.cos(np.radians(el)) * np.sin(t), np.sin(np.radians(el))]) for t in np.arange(n) * 6.283 / n]
w = np.array([.9] + [.14] * 12)
tr = np.zeros(len(g), np.float32)
slab = (V[:, 2] // 40).astype(int)
for s_ in np.unique(slab):  # the mountain turns under the sun
    on_, S_ = slab == s_, parts.to_sun(s_ * 40 + 20.0)
    tr[on_] = soak(F, G, gnd - hh[0], g[on_], Ng[on_], np.array([[S_[2], S_[0], S_[1]]] + up[1:]), w / 1.6, STEP)
z = V[:, 2]
gr = look(np.repeat(gnd[:, :, None], 2, 2).astype(np.float32), np.stack([g[:, 0], g[:, 1], g[:, 0] * 0], 1))
above = V[:, 1] - np.interp(z, zz, by) - gr
nc = np.min([look(np.repeat(c[:, :, None], 2, 2).astype(np.float32), np.stack([g[:, 0], g[:, 1], g[:, 0] * 0], 1)) for c in CR], 0)
deep = np.where(nc < 4.0, np.clip(-above, 0, None), 0)
kd = kind[used][cKDTree(P[used].astype(np.float32)).query(g)[1]]
noisy = np.sin(V[:, 0] * .9 + np.sin(V[:, 2] * .7) * 2) * .35 + np.sin(V[:, 2] * 1.7 + V[:, 0] * .4) * .2
foot = 1 - np.clip((above + noisy * 1.2 - .15) / 1.5, 0, 1)  # snow has drifted against every wall
top = np.clip((Nw[:, 1] - .42) / .35 + noisy * .3, 0, 1)
rime = np.where(deep > 1.6, top * np.clip(1.4 - deep / 9, 0, 1), np.maximum(foot, top))
# rings of thin ice round the tunnels, light comes through them: they pass by, and speed shows. And the arch of every mouth, and the lips of the cracks
u_ = V[:, 0] - np.interp(z, zz, cx)
wob = z + 2.2 * np.sin(u_ * .16 + z * .05) + 1.3 * np.sin(V[:, 1] * .31)
band = lambda q, wide: np.exp(-(q / wide) ** 2)
road = {r["id"]: r for r in ab.S.roads}
if BLOCK == "a":
    ring = band((wob - 338) % 25.0 - 12.5, 3.0) * (((z > 334) & (z < 590)) | ((z > 1062) & (z < 1282)))
    tr = tr + .85 * ring * np.clip((above - 1.5) / 3, 0, 1) * (kd != 2) * (nc > 4)
if BLOCK == "c":  # the river's bed remembers how high the water stood; the throat has the rings of a drill, close together
    level = above + 1.0 * np.sin(z * .021) + .35 * np.sin(z * .11)
    u0_ = np.interp(z, zz, road["pipe"]["u"](zz))
    tr = tr + (.75 * band(level - 6.2, .5) + .5 * band(level - 9.0, .35) + .9 * band(level - 12.4, .7)) * ((z > FRONT) & (z < 3094)) * (np.abs(u_ - u0_) < 30) * (kd != 2)
    tr = tr + .55 * band((wob - 4126) % 11.0 - 5.5, 1.5) * ((z > 4128) & (z < 4372)) * np.clip((above - 1.5) / 3, 0, 1) * (kd != 2)
arch = np.zeros(len(V))
for k in dict(a=("west", "deep", "east"), b=(), c=("pipe", "gallery"))[BLOCK]:
    arch = np.maximum(arch, band(np.hypot(u_ - np.interp(z, zz, road[k]["u"](zz)), np.maximum(above - 5, 0) * .60) - (17.5 if k == "pipe" else 11.5), 2.6))
if BACK > FRONT:
    tr = tr + .55 * arch * band(z - FRONT, 9)
tr = tr + .45 * band((above - 13) % 11 - 5.5, 2.6) * (z > 4470)  # old layers show in the arches
if BLOCK == "b":
    tr = tr + .30 * band((V[:, 1] + .12 * V[:, 0]) % 7.0 - 3.5, .8) * (kd == 4) * np.clip(above / 4 - .5, 0, 1)  # and in the towers and the bergs, each year a line
tr = tr + 1.0 * np.exp(-((deep - 3.5) / 4.0) ** 2) * (deep > .3)
say("soak", np.percentile(tr, (5, 25, 50, 75, 95)).round(2), "open", np.percentile(ao, (5, 50, 95)).round(2))
sec = np.clip((V[T][:, :, 2].mean(1) + 80) // 100, 0, parts.N - 1).astype(int)
say("by section", np.bincount(sec, minlength=parts.N).tolist())
np.savez(parts.of("ice"), V=V.astype(np.float32), T=T.astype(np.int32), N=Nw.astype(np.float32), ao=ao, soak=tr, above=above.astype(np.float32), deep=deep.astype(np.float32), kind=kd, sec=sec, rime=rime.astype(np.float32), Ng=Ng.astype(np.float32), g=g.astype(np.float32))
say("saved")

