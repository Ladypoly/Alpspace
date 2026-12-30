"""python tools/slopes/dragon_skin.py: gives the thinned bones what a picture needs -> output/dragon/bones.npz, one near and one far mesh for every 100 m of the run.
Picture coordinates run along each stroke of the sculpture (grain follows the bone) and round it; colours: r ridge 1 / hollow 0, g moss and stain, b open to the sky (snow may lie), a how far from the heart (light runs along it);
light coordinates come from xatlas."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import numpy as np
import xatlas
from scipy.spatial import cKDTree
from scipy import ndimage as nd
from slopelib import noise
import dragon_rest as vc
S = vc.S
W = ROOT / "output/dragon"
TILE, ZB, CH, N = 7.0, -80.0, 100.0, 53
low = np.load(W / "low.npz")
names = sorted({k.split("/")[0] for k in low.files if not k.startswith("loose_")})
smooth = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
# the highest bone over every half metre: what lies under another one stays bare
CELL = .5
top = {}
allv = []
for n in names:
    z = np.load(W / f"hi/{n}.npz")
    allv.append(z["v"])
allv = np.concatenate(allv)
lo = allv.min(0) - 2
sz = np.ceil((allv.max(0) + 2 - lo) / CELL).astype(int)
top = np.full((sz[0], sz[2]), -9e9, np.float32)
i = ((allv - lo) / CELL).astype(int)
np.maximum.at(top, (i[:, 0], i[:, 2]), allv[:, 1])
top = nd.maximum_filter(top, 3)
d = next(q for q in S.DECKS if q["id"] == "back")
gx, gz = lo[0] + np.arange(sz[0]) * CELL, lo[2] + np.arange(sz[2]) * CELL
Zg, Xg = np.meshgrid(gz, gx)
dy = S.deck_y(d, Xg - S.centre(Zg), Zg)
top = np.fmax(top, np.where(np.isfinite(dy), dy, -9e9))
np.savez(W / "top.npz", top=top, lo=lo, cell=CELL)


def open_(v):
    i = np.clip(((v - lo) / CELL).astype(int), 0, sz - 1)
    return 1 - smooth(1.0, 3.0, top[i[:, 0], i[:, 2]] - v[:, 1])


def attributes(n, v, f, hi, tree):
    dst, k = tree.query(v, 3)
    w = 1 / (dst + .02)
    w /= w.sum(1, keepdims=True)
    nr = (hi["n"][k] * w[..., None]).sum(1)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
    cav = (hi["cav"][k] * w).sum(1)
    ridge = smooth(-.22, .26, cav)
    gr = S.terrain(v[:, 0], v[:, 2])
    up = v[:, 1] - gr
    m = noise(v[:, 0] + v[:, 1] * .7, v[:, 2], 9, 71) * .5 + noise(v[:, 0], v[:, 2] + v[:, 1], 3.1, 72) * .5
    shade = .5 - .5 * (nr @ np.array([-.68, 0, .73]))
    moss = smooth(.30, .95, .42 * shade + .35 * (1 - ridge) + .34 * m + .30 * smooth(7, 0, up) + .12 * nr[:, 1])
    far_ = np.interp(v[:, 2], [58, 850, 1400], [1, 0, 1]) if not n.startswith(("wing_", "finger_")) else np.interp(v[:, 2], [400, 950], [1, .25])
    col = np.stack([ridge, moss, open_(v), far_], 1)
    # picture coordinates, face by face
    q = hi["S"][hi["id"][tree.query(v[f].mean(1))[1]]]
    a, b, sd, nn = q[:, 0:3], q[:, 3:6], q[:, 6:9], q[:, 9:12]
    ax = (b - a) / (np.linalg.norm(b - a, axis=1, keepdims=True) + 1e-9)
    p = v[f] - a[:, None]
    along = (p * ax[:, None]).sum(-1) + q[:, 19][:, None]
    x, y = (p * sd[:, None]).sum(-1), (p * nn[:, None]).sum(-1)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-9
    ang = np.arctan2(y, x)
    ang = ang[:, :1] + (ang - ang[:, :1] + np.pi) % (2 * np.pi) - np.pi
    turns = np.maximum(1, np.round(2 * np.pi * q[:, 20] / TILE))
    side = np.stack([along / TILE, ang / (2 * np.pi) * turns[:, None]], -1)
    flat = np.stack([x / TILE + .37, y / TILE + .21], -1)
    uv = np.where((np.abs((fn * ax).sum(1)) > .80)[:, None, None], flat, side)
    uv += (np.array([hash(n) % 97, hash(n) % 89]) / 97)[None, None] * 0 + q[:, 21][:, None, None] * np.array([.31, .17])
    return nr, col, uv


out, tot = {}, [0, 0]
parts = {k: {i: [] for i in range(N)} for k in ("", "f")}
hard = []
for n in names:
    hi = dict(np.load(W / f"hi/{n}.npz"))
    tree = cKDTree(hi["v"])
    c = hi["v"][:, 2].mean()
    i = int(np.clip((c - ZB) // CH, 0, N - 1))
    for kind in ("", "f"):
        v, f = low[f"{n}/{kind}v"], low[f"{n}/{kind}f"]
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        ok = np.linalg.norm(fn, axis=1) > 1e-6
        f = f[ok]
        # nothing of what lies deep under the snow
        g = S.terrain(v[:, 0], v[:, 2]) - v[:, 1]
        f = f[(g[f] < .9).any(1)]
        if not len(f):
            continue
        used, f = np.unique(f, return_inverse=True)
        v, f = v[used], f.reshape(-1, 3)
        nr, col, uv = attributes(n, v, f, hi, tree)
        fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
        if (fn * nr[f].mean(1)).sum() < 0:
            f, uv = f[:, ::-1], uv[:, ::-1]
        parts[kind][i].append((v, f, nr, col, uv))
        if kind == "f" and str(hi["group"]) not in ("Neck", "Teeth", "Rail"):
            hard.append((c, v, f))


def cap(z0, z1, dz, nu, rows, d=d):
    """The snow that lies between the dragon's spines, one body with its lips and the ice that hangs under it. Colour b 1 looking up is snow, looking down is ice."""
    zz = np.linspace(z0, z1, max(2, int(round((z1 - z0) / dz)) + 1))
    q = np.linspace(-1, 1, nu)
    top_ = np.stack([np.stack([S.centre(z) + float(d["u"](z)) + q * d["w"], S.deck_y(d, float(d["u"](z)) + q * d["w"] * .999, np.full(nu, z)), np.full(nu, z)], 1) for z in zz])
    a = np.linspace(1, 0, rows + 2)[:, None] * 2 - 1  # back from the right lip to the left one, underneath
    x = np.concatenate([[1.05], a[1:-1, 0] * .97, [-1.05]])
    e0, e1 = top_[:, -1], top_[:, 0]
    under = []
    for k, x_ in enumerate(x):
        t = (x_ + 1.05) / 2.1
        m = e1 * (1 - t) + e0 * t
        deep = .55 + (1 - abs(x_) ** 3) * (1.5 + .9 * noise(m[:, 2], m[:, 0] * 1.2, 7, 31) + 1.0 * np.maximum(0, noise(m[:, 2] * 1.6, m[:, 0], 4, 32))) + d["bank"] * (1 - x_ * x_) * .9
        if k in (0, len(x) - 1):
            deep = .35 + .25 * noise(zz, zz * 0 + k, 3, 33)
        mid = (e0 + e1) / 2
        m = np.stack([mid[:, 0] + x_ * d["w"], m[:, 1] - deep, zz], 1)
        under.append(m)
    ring = np.concatenate([top_, np.stack(under, 1)], 1)
    n, m = ring.shape[:2]
    K = np.arange(n * m).reshape(n, m)
    K = np.concatenate([K, K[:, :1]], 1)
    f = np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1).reshape(-1, 4)
    f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]])
    v = ring.reshape(-1, 3)
    c = ring.mean(1)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    out_ = v[f].mean(1) - c[np.clip(np.searchsorted(zz, v[f].mean(1)[:, 2]), 0, n - 1)]
    if (fn * out_).sum() < 0:
        f, fn = f[:, ::-1], -fn
    nr = np.zeros_like(v)
    for k in range(3):
        np.add.at(nr, f[:, k], fn)
    nr /= np.linalg.norm(nr, axis=1, keepdims=True) + 1e-9
    col = np.stack([np.full(len(v), .6), np.zeros(len(v)), np.ones(len(v)), np.interp(v[:, 2], [58, 850, 1400], [1, 0, 1])], 1)
    uv = v[:, [2, 0]] / TILE
    return v, f, nr, col, uv[f]


for i in range(N):
    for d_, z0_, z1_ in ((d, 646.0, 959.0), (next(q for q in S.DECKS if q["id"] == "rim"), 1586.0, 1878.0)):
        a_, b_ = max(z0_, ZB + i * CH), min(z1_, ZB + (i + 1) * CH)
        if b_ - a_ > 2:
            parts[""][i].append(cap(a_, b_, 2.6, 11, 5, d_)), parts["f"][i].append(cap(a_, b_, 10, 5, 1, d_))
for kind, tag in (("", "near"), ("f", "far")):
    for i in range(N):
        P = parts[kind][i]
        if not P:
            continue
        o, F = 0, []
        for p in P:
            F.append(p[1] + o)
            o += len(p[0])
        v, F, nr, col, uv = np.concatenate([p[0] for p in P]), np.concatenate(F), np.concatenate([p[2] for p in P]), np.concatenate([p[3] for p in P]), np.concatenate([p[4] for p in P])
        at = xatlas.Atlas()
        at.add_mesh(v.astype(np.float32), F.astype(np.uint32), nr.astype(np.float32))
        co, po = xatlas.ChartOptions(), xatlas.PackOptions()
        co.max_iterations, co.normal_deviation_weight, co.max_cost = 1, 1.2, 4.0
        po.resolution, po.padding, po.bilinear = 512, 2, True
        po.texels_per_unit = 0
        at.generate(co, po)
        vm, idx, luv = at[0]
        if at.atlas_count > 1:
            print("[skin] more than one sheet", tag, i, at.atlas_count)
        assert (vm[idx] == F).all() or (np.sort(vm[idx], 1) == np.sort(F, 1)).all()
        l_ = luv[idx] if (vm[idx] == F).all() else None
        assert l_ is not None
        key = np.concatenate([F.reshape(-1, 1).astype(np.int64), np.round(uv.reshape(-1, 2) * 4096).astype(np.int64), idx.reshape(-1, 1).astype(np.int64)], 1)
        _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        vi = F.reshape(-1)[first]
        for k, q in (("v", v[vi]), ("n", nr[vi]), ("c", col[vi]), ("uv", uv.reshape(-1, 2)[first]), ("l", l_.reshape(-1, 2)[first]), ("f", inv.reshape(-1, 3))):
            out[f"{tag}/{i:02d}/{k}"] = q
        tot[tag == "far"] += len(F)
        print(f"[skin] {tag} {i:02d} tris {len(F)} verts {len(vi)} sheet {at.width}x{at.height} charts {at.chart_count} full {at.utilization:.0%}", flush=True)
o = 0
hv, hf, hz = [], [], []
for c, v, f in hard:
    hv.append(v); hf.append(f + o); hz.append(np.full(len(f), c)); o += len(v)
out["hard/v"], out["hard/f"], out["hard/z"] = np.concatenate(hv), np.concatenate(hf), np.concatenate(hz)
np.savez(W / "bones.npz", **out)
import dragon_bones as DB
np.savez(W / "lines.npz", **{f"finger{i}": DB.finger(i) for i in range(4)}, **{f"left{i}": DB.left(i) for i in range(3)})  # for the skin between them
print("[skin] total", tot)
