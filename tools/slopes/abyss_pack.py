"""Black Abyss, last step before Unity: every section of ice as ready vertex buffers, near and far, the inside apart from the back of the glacier (nobody inside sees that); a light body to ride against;
the glow on the snow as a picture; the shafts of light. After abyss_light.py. python tools/slopes/abyss_pack.py"""
import struct
import sys
from pathlib import Path

import numpy as np
import pymeshlab
from PIL import Image
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import black_abyss as ab

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/abyss"
(OUT / "bin").mkdir(exist_ok=True)
m, x, l, q = np.load(OUT / "ice.npz"), np.load(OUT / "extras.npz"), np.load(OUT / "light.npz"), np.load(OUT / "field.npz")
ZB, CH, N = -80, 100, 18
LAY = np.dtype([("p", "<f4", 3), ("n", "i1", 4), ("c", "u1", 4), ("l", "u1", 4)])
root = lambda a, top: (np.sqrt(np.clip(a / top, 0, 1)) * 255 + .5).astype(np.uint8)
unit = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)


def corners(V, Nw, soak, ao, rime, down, light, sun):
    o = np.zeros(len(V), LAY)
    o["p"], o["n"][:, :3] = V, np.round(np.clip(Nw, -1, 1) * 127)
    o["c"] = np.stack([root(soak, 2), unit(ao), unit(rime), unit(down / 62)], 1)
    o["l"] = np.c_[root(light, 3), unit(sun)]
    return o


def mended(V, Nw, T):
    """No corner without a direction: it would come out black."""
    fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    s = np.zeros((len(V), 3))
    for k in range(3):
        np.add.at(s, T[:, k], fn)
    bad = np.linalg.norm(Nw, axis=1) < .5
    s[np.linalg.norm(s, axis=1) < 1e-6] = [0, 1, 0]
    return np.where(bad[:, None], s / np.linalg.norm(s, axis=1, keepdims=True), Nw)


ice = corners(m["V"], mended(m["V"], m["N"], m["T"]), m["soak"], m["ao"], m["rime"], m["deep"], l["ice"], l["sun"])
el, zq_, uq_ = l["extra"].copy(), x["V"][:, 2], x["V"][:, 0] - np.interp(x["V"][:, 2], q["zz"], q["cx"])
for d in ab.S.DECKS:  # where a bridge begins and ends its snow is as light as the ground's
    on = (x["kind"][:] == 7) if len(x["kind"]) == len(x["V"]) else np.zeros(len(x["V"]), bool)
    edge = np.clip(1 - np.minimum(zq_ - d["z0"], d["z1"] - zq_) / 16, 0, 1) * on * (zq_ > d["z0"] - 1) * (zq_ < d["z1"] + 1)
    a_ = np.clip(np.round((zq_ - q["zz"][l["iz"][0]]) / (q["zz"][l["iz"][1]] - q["zz"][l["iz"][0]])).astype(int), 0, len(l["iz"]) - 1)
    b_ = np.clip(np.round((uq_ - q["uu"][l["iu"][0]]) / (q["uu"][l["iu"][1]] - q["uu"][l["iu"][0]])).astype(int), 0, len(l["iu"]) - 1)
    el = el * (1 - edge[:, None]) + l["snow"][a_, b_] * edge[:, None]
more = corners(x["V"], x["N"], *x["A"].T, el, l["extra_sun"])
T, X = m["T"], x["T"]
outer = (m["kind"][T] == 2).sum(1) >= 2
zz, by, gnd = q["zz"], q["by"], q["gnd"]
outer &= (m["V"][T][:, :, 2].mean(1) > 346) | (m["above"][T].mean(1) > 40)  # the wall in front belongs to the inside: both are seen from the mouths


def thin(V, T, n, weight=None):
    s = pymeshlab.MeshSet()
    s.add_mesh(pymeshlab.Mesh(vertex_matrix=V.astype(np.float64), face_matrix=T, **({} if weight is None else dict(v_scalar_array=weight.astype(np.float64)))))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=int(n), qualitythr=.3, preserveboundary=True, boundaryweight=.5, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=.002, qualityweight=weight is not None)
    k = s.current_mesh()
    return k.vertex_matrix(), k.face_matrix()


used = np.unique(T)
fv, ft = thin(m["V"], T, 27000)
near = cKDTree(m["V"]).query(fv)[1]
far = ice[near].copy()
far["p"] = fv
def lumps(V, T, size):
    """Far away: all corners in one box of this size become one."""
    key, inv = np.unique(np.floor(V / size).astype(int), axis=0, return_inverse=True)
    inv = inv.ravel()
    c = np.stack([np.bincount(inv, V[:, k]) for k in range(3)], 1) / np.bincount(inv)[:, None]
    t = inv[T]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    return c, t[np.unique(np.sort(t, 1), axis=0, return_index=True)[1]]


vv_, vt = lumps(fv, ft, 8.5)
vnear = cKDTree(m["V"]).query(vv_)[1]
very = ice[vnear].copy()
very["p"] = vv_
vout = (m["kind"][vnear][vt] == 2).sum(1) >= 2
vout &= (vv_[vt][:, :, 2].mean(1) > 346) | (m["above"][vnear][vt].mean(1) > 40)
fout = (m["kind"][near][ft] == 2).sum(1) >= 2
fout &= (fv[ft][:, :, 2].mean(1) > 346) | (m["above"][near][ft].mean(1) > 40)
meshes = []


def cut(name, data, tri, keep, lap=0.0):
    z = data["p"][tri][:, :, 2]
    for i in range(N):
        a, b = ZB + i * CH, ZB + (i + 1) * CH
        c = z.mean(1)
        t = tri[keep & ((c >= a) & (c < b) if not lap else (z.max(1) > a - lap) & (z.min(1) < b + lap))]
        if len(t):
            u, inv = np.unique(t, return_inverse=True)
            yield i, name, data[u], inv.reshape(-1, 3)


def join(a, b):
    return np.concatenate([a[0], b[0]]), np.concatenate([a[1], b[1] + len(a[0])])


parts = {}
kx = x["kind"][X[:, 0]]
road_ = (kx == 7) & (x["A"][:, 2][X] > .9).all(1)  # the snow on the bridges wears the ground's own snow
for name, data, tri, keep, lap in (("Ice", ice, T, ~outer, 0), ("Ice", more, X, ~road_, 0), ("Bridge", more, X, road_, 0), ("IceFar", far, ft, ~fout, 3.0), ("IceFar", more, X, (kx != 6) & ~road_, 0), ("IceVery", very, vt, ~vout, 5.0), ("IceVery", more, X, np.isin(kx, (7, 8)) & ~road_, 0), ("Back", ice, T, outer, 0), ("BackFar", far, ft, fout, 3.0)):
    for i, n, v, t in cut(name, data, tri, keep, lap):
        parts[n, i] = join(parts[n, i], (v, t)) if (n, i) in parts else (v, t)
report = {}
with open(OUT / "bin/ice.bin", "wb") as f:
    f.write(struct.pack("<i", len(parts)))
    for (n, i), (v, t) in sorted(parts.items()):
        s = f"{n}_{i:02d}".encode()
        f.write(bytes([len(s)]) + s + struct.pack("<ii", len(v), t.size) + v.tobytes() + t.astype("<i4").tobytes())
        report.setdefault(n, []).append(len(t))
print("[pack] triangles by section", {k: v for k, v in report.items()}, "MB", round((OUT / "bin/ice.bin").stat().st_size / 1e6, 1))

# ---- what a rider runs into: near the ways, and not the floor of the cracks
near_way = np.min([np.abs(m["V"][:, 0] - np.interp(m["V"][:, 2], zz, q["cx"]) - ab.way(k)(m["V"][:, 2])) for k in ab.WAYS], 0)
want = ((near_way < 46) & (m["deep"] < 14) & (m["above"] < 45))[T].any(1) & ~outer
sv, st = thin(m["V"], T[want], 46000)
stand = np.isin(kx, (5,))
u, inv = np.unique(X[stand], return_inverse=True)
sv, st = np.concatenate([sv, x["V"][u]]), np.concatenate([st, inv.reshape(-1, 3) + len(sv)])
np.savez(OUT / "solid.npz", V=sv.astype(np.float32), T=st.astype(np.int32))
print("[pack] body to ride against", len(st))

# ---- the ice's glow on the snow, seen from above: across is the way across the canyon, up is down the mountain
g = np.clip(l["glow"], 0, 2)
Image.fromarray(root(g, 2)).save(ROOT / "output/abyss/AbyssGlow.png")
print("[pack] glow picture", g.shape, "z", zz[l["iz"][0]], zz[l["iz"][-1]], "u", q["uu"][l["iu"][0]], q["uu"][l["iu"][-1]])

# ---- light that falls through the wells
v, t = [], []
for w in q["wells"][q["sun_wells"]]:
    p, d, r, lo = w[:3], w[3:6], w[6], w[7]
    s = np.cross(d, [0, 0, 1.0])
    s /= np.linalg.norm(s)
    e = np.cross(d, s)
    k0, K = len(v), 12
    for y, a, big in ((-1, 0, 1.15), (lo * .35, .55, 1.08), (lo * .9, 1.0, 1.0), (lo * 1.5, .8, .95), (lo * 2.2, 0, .9)):
        for b in np.arange(K) * 2 * np.pi / K:
            o = s * np.cos(b) + e * np.sin(b)
            v.append((*(p + d * y + o * r * big * .92), *o, a, 0))
    for i in range(4):
        for b in range(K):
            a0, a1 = k0 + i * K + b, k0 + i * K + (b + 1) % K
            t += [(a0, a1, a1 + K), (a0, a1 + K, a0 + K)]
np.array(v, "<f4").tofile(OUT / "bin/shafts_v.bin")
np.array(t, "<i4").tofile(OUT / "bin/shafts_t.bin")
print("[pack] shafts", int(q["sun_wells"].sum()))

# ---- mist that rises out of the cracks, lit from below: seen over the lip long before the crack itself is -----------------
MV, MT = [], []


def sheet(xz, y0, seed, tall=1.0):
    """An upright sheet along a line, hanging into the crack and standing over it."""
    prof = [(-8, 0), (-3, .04), (-.5, .35), (2.5, 1.0), (7, .62), (14, 0)]
    n = len(xz)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(xz, axis=0).T))]
    k0 = sum(map(len, MV))
    v = np.zeros((n, len(prof), 8), np.float32)
    for j, (h, a) in enumerate(prof):
        v[:, j, 0], v[:, j, 2] = xz[:, 0], xz[:, 1]
        v[:, j, 1] = y0 + h * (tall if h > 0 else 1) * (1 + .3 * np.sin(s * .13 + seed) * (h > 0))
        v[:, j, 6] = a * np.clip(np.minimum(s, s[-1] - s) / 12, 0, 1)
        v[:, j, 7] = s
    i = np.arange(n * len(prof)).reshape(n, -1) + k0
    MV.append(v.reshape(-1, 8))
    MT.append(np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)]))


high = lambda x, z: np.ravel(ab.rim(np.asarray(x), np.asarray(z))) if True else 0
for c in ab.S.CRACKS:
    if "path" in c:
        z = np.arange(c["z0"] + 6, c["z1"] - 6, 6.0)
        for off, sd in ((-4.5, 1.0), (4.5, 4.0)):
            u = c["u"](z) + off
            sheet(np.stack([np.interp(z, zz, q["cx"]) + u, z], 1), np.interp(z, zz, by) + np.array([np.interp(a, q["uu"], gnd[int((b - zz[0]) / (zz[1] - zz[0]))]) for a, b in zip(u, z)]) - 1.0, sd)
    else:
        u = np.arange(c["a"] + 6, c["b"] - 5, 6.0)
        for t_, sd in ((.32, 0.0), (.72, 3.0)):
            z = np.ravel(ab.S.lip(c["step"], u)) + .9 + c["w"] * t_
            x = np.interp(z, zz, q["cx"]) + u
            land = np.ravel(ab.rim(np.interp(z + c["w"], zz, q["cx"]) + u, z + c["w"]))  # as high as the far side
            sheet(np.stack([x, z], 1), np.maximum(land + 1.2, np.ravel(ab.rim(np.interp(z - c["w"] * t_ - 2.5, zz, q["cx"]) + u, z - c["w"] * t_ - 2.5)) - 1.5), sd, .32 if 340 < float(z.mean()) < 1270 else 1.0)  # in the hall a thin veil only: what lies behind it is the sight of the mountain
             # it stands over the lip: seen before the gap is
np.concatenate(MV).astype("<f4").tofile(OUT / "bin/mist_v.bin")
np.concatenate(MT).astype("<i4").tofile(OUT / "bin/mist_t.bin")
print("[pack] mist triangles", sum(map(len, MT)))
