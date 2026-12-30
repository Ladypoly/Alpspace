"""The land round Moon Drop, out to 9 km, in the bent world: the run goes down the inner wall of a crater 9.5 km wide and nearly 2 km deep. Its floor with central peaks lies ahead, its jagged far rim behind them, hundreds of craters everywhere.
Heights on a grid, sun and cast shadows and planet-shine painted into one picture (FarLand.png), the ground itself in few triangles, dense near the run and along the big rims (FarLand.bytes, read by tools/MoonBuild.cs).
python tools/slopes/moon_drop_far.py        (through output/heavy.sh; needs bend.json first)"""
import math
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.spatial import Delaunay, cKDTree

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/slopes"), str(ROOT / "tools")]
import bend  # noqa: E402
import moon_drop as c  # noqa: E402

BACK = c.BUILD["back"]
DRAFT = os.environ.get("MOON_OUT")  # a trial that leaves Assets alone
S, BEND = c.S, bend.load(str(ROOT / ("output/long_moon" if DRAFT else "Assets/Alpspace/Moon")))
OUT = Path(DRAFT) if DRAFT else ROOT / "Assets/Alpspace/Moon"
SIZE, CX, CZ, HALF = 4096, 900.0, 3000.0, 9000.0  # the grid: its middle and half its width in metres
SUN, SHINE = np.array([-.5505, .4204, .7206]), np.array([.6556, .3746, .6556])
MID, FLOOR_, RIM, FOOT, LOW = np.array([1588.0, 4556.0]), -1950.0, 4725.0, 1050.0, 900.0  # the crater: middle, depth, how far out its wall ends and begins; its far side is this much lower, or its shadow would lie over the whole floor
MOON = 52000.0  # its ground bends away: metres
smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))


def fbm(n, cells, seed, octaves=7, gain=.5, ridged=False):
    """Noise on an n by n sheet, 0 to 1 (about)."""
    g, out, amp, tot = np.random.default_rng(seed), np.zeros((n, n), np.float32), 1.0, 0.0
    for o in range(octaves):
        k = int(cells * 2 ** o)
        if k > n // 2:
            break
        a = g.random((k + 3, k + 3)).astype(np.float32)
        q = np.linspace(1, k + 1, n, dtype=np.float32)
        s = nd.map_coordinates(a, np.meshgrid(q, q, indexing="ij"), order=3 if k < 300 else 1, mode="nearest").astype(np.float32)
        if ridged:
            s = 1 - np.abs(s * 2 - 1)
            s = s * s
        out += s * amp
        tot += amp
        amp *= gain
    return out / tot


step = 2 * HALF / SIZE
ax = (np.arange(SIZE) + .5) * step - HALF
X, Z = np.meshgrid(ax + CX, ax + CZ)  # row: z, column: x
X, Z = X.astype(np.float32), Z.astype(np.float32)
dx, dz = X - MID[0], Z - MID[1]
r0 = np.hypot(dx, dz)
wob = fbm(SIZE, 5, 1, 4)
r = r0 * (1 + .16 * (wob - .5)) * (1 - .0 * r0)
away = r0 - RIM
f1, f2, rg = fbm(SIZE, 18, 2, 8, .52), fbm(SIZE, 60, 3, 7, .55), fbm(SIZE, 14, 4, 8, .50, True)
# wall: from the rim (0) down in terraces to the floor
opposite = smooth(-.2, .9, (dz / np.maximum(r0, 1)))  # high and jagged on the far side, low behind the start
edge = -LOW * smooth(-.35, .75, dz / np.maximum(r0, 1))
t = np.clip((r - FOOT) / (RIM - FOOT), 0, 1)
terr = t + .030 * np.sin(t * 2 * np.pi * 4 + wob * 9) * np.minimum(1, 8 * t * (1 - t))
H = FLOOR_ + (edge - FLOOR_) * np.clip(terr, 0, 1.05) ** 1.05
H = np.where(r > RIM, edge - (r - RIM) * .10 * smooth(RIM, RIM + 950, r) - 300 * smooth(RIM + 350, RIM + 3250, r), H)
crest = np.exp(-((r - RIM - 80) / 420) ** 2)
ang = np.arctan2(dx, -(-dz))
H += crest * (60 + (460 * opposite + 170) * rg * (.4 + 1.2 * wob))
H += (f1 - .5) * (60 + 260 * smooth(FOOT, FOOT + 1800, r)) + (f2 - .5) * (14 + 70 * smooth(FOOT, FOOT + 2200, r)) + (rg - .35) * 210 * smooth(FOOT + 300, FOOT + 2000, r) * (1 - crest)
for px, pz, h, w in ((1790, 4600, 820, 400), (1300, 4860, 560, 300), (2210, 4930, 470, 290), (1600, 5230, 390, 310)):  # central peaks
    q = np.hypot(X - px, Z - pz) / w
    H += h * np.exp(-q ** 1.45) * (.62 + .75 * rg)


def dent(x, z, R, deep, high, seed):
    """One crater onto the sheet."""
    i0, i1 = np.clip([(z - CZ + HALF - 2.4 * R) / step, (z - CZ + HALF + 2.4 * R) / step], 0, SIZE).astype(int)
    j0, j1 = np.clip([(x - CX + HALF - 2.4 * R) / step, (x - CX + HALF + 2.4 * R) / step], 0, SIZE).astype(int)
    if i1 - i0 < 3 or j1 - j0 < 3:
        return
    a, b = X[i0:i1, j0:j1] - x, Z[i0:i1, j0:j1] - z
    q = np.hypot(a, b) / R
    q = q * (1 + .22 * (f2[i0:i1, j0:j1] - .5) + .04 * np.sin(np.arctan2(b, a) * 5 + seed))
    flat = np.clip(q, 0, 1)
    h = np.where(q < 1, -deep * (1 - flat ** 2.6) + high * smooth(.72, 1, q), high * np.exp(-(np.maximum(q, 1) - 1) / .30)) * (1 - smooth(1.7, 2.35, q))
    if R > 210:
        h += deep * .42 * np.exp(-(q / .17) ** 2)  # a little peak in the middle
    base = nd.gaussian_filter(H[i0:i1, j0:j1], R / step * .35) - H[i0:i1, j0:j1]
    H[i0:i1, j0:j1] += h + base * smooth(1.15, .7, q) * .85


g = np.random.default_rng(31)
big = []
for k in range(5200):
    R = min(16 * g.random() ** -.62, 520)
    x, z = CX + g.uniform(-HALF, HALF) * .97, CZ + g.uniform(-HALF, HALF) * .97
    if R > 60:
        big.append((x, z, R))
    dent(x, z, R, R * g.uniform(.17, .27), R * g.uniform(.05, .08), k)
for x, z, R in ((-980, 1900, 330), (-1500, 900, 420), (1700, 900, 360), (2650, 2600, 380), (300, 3350, 300), (2350, 3900, 230), (640, 4300, 260)):
    big.append((x, z, R))
    dent(x, z, R, R * .24, R * .07, 7)

# the run itself: its edge gives the height, and the land takes 260 m to find its own way again
zz = np.linspace(BACK + 3.0, c.Z1 - 3.0, 620)  # the hole for the run is a little smaller than the run
E = []
for u in (-196.0, 196.0):
    E += [(float(S.centre(z)) + u, z) for z in zz]
for u in np.arange(-190.0, 191, 10):
    E += [(float(S.centre(zz[0])) + u, zz[0]), (float(S.centre(zz[-1])) + u, zz[-1])]
E = np.array(E)
yE = np.array([float(S.rim(np.array([a]), np.array([b]))[0]) for a, b in E])
ex, ey, ez = BEND(E[:, 0], yE, E[:, 1])
P = np.stack([ex, ez], 1)
tree = cKDTree(P)
at = lambda f, x, z: nd.map_coordinates(f, [(np.asarray(z) - CZ + HALF) / step - .5, (np.asarray(x) - CX + HALF) / step - .5], order=1, mode="nearest")
near = (X > P[:, 0].min() - 1200) & (X < P[:, 0].max() + 1200) & (Z > P[:, 1].min() - 1200) & (Z < P[:, 1].max() + 1200)
dl = ey - at(H, ex, ez)
q = np.stack([X[near], Z[near]], 1)
d0 = tree.query(q, workers=4)[0]
ii, jj = np.clip(((ez - CZ + HALF) / step).astype(int), 0, SIZE - 1), np.clip(((ex - CX + HALF) / step).astype(int), 0, SIZE - 1)
lev, fields = np.array([5.0, 14, 34, 80, 180, 400]), []
for s_ in lev:  # what the edge says, spread softer the further out
    row = []
    for val in (dl, ey):
        a, m = np.zeros((SIZE, SIZE), np.float32), np.zeros((SIZE, SIZE), np.float32)
        np.add.at(a, (ii, jj), val.astype(np.float32))
        np.add.at(m, (ii, jj), 1)
        row.append((nd.gaussian_filter(a, s_ / step, truncate=7) / np.maximum(nd.gaussian_filter(m, s_ / step, truncate=7), 1e-12))[near])
    fields.append(row)
e = np.clip(np.interp(d0 * .42, lev, np.arange(len(lev))), 0, len(lev) - 1.001)
i0, fr = e.astype(int), e % 1
corr, base = (np.take_along_axis(np.stack([f[k] for f in fields]), i0[None], 0)[0] * (1 - fr) + np.take_along_axis(np.stack([f[k] for f in fields]), i0[None] + 1, 0)[0] * fr for k in (0, 1))
hn = H[near]
hn = hn + corr * np.exp(-(d0 / 420) ** 2)
soft = np.exp(-(d0 / 60) ** 2)
hn = hn * (1 - soft) + (base + (hn - base) * .45) * soft
H[near] = hn
# which places lie under the run
zz = np.linspace(BACK + 3.0, c.Z1 - 3.0, 370)
_row = np.arange(-184.0, 185, 16)  # round the hole: up its left side, across the end, down the right side, across the start
loop_u = np.concatenate([np.full(len(zz), -192.0), _row, np.full(len(zz), 192.0), _row[::-1]])
loop_z = np.concatenate([zz, np.full(len(_row), zz[-1]), zz[::-1], np.full(len(_row), zz[0])])
loop_x = np.array([float(S.centre(a)) for a in loop_z]) + loop_u
bx, _, bz = BEND(loop_x, np.zeros(len(loop_z)), loop_z)
from matplotlib.path import Path as Poly  # noqa: E402
run = Poly(np.stack([bx, bz], 1))
lost = np.zeros((SIZE, SIZE), bool)
lost[near] = run.contains_points(q)
inside_h = nd.distance_transform_edt(lost, return_distances=False, return_indices=True)
Hs = H[inside_h[0], inside_h[1]]
_i, _j = np.nonzero(lost)  # in the picture the run's own ground lies too, seen from afar it is this floor
_x, _, _z = BEND.back(X[_i, _j], np.zeros(len(_i)), Z[_i, _j])
_z = np.clip(_z, BACK + 3.0, c.Z1 - 3.0)
Hs[_i, _j] = np.concatenate([BEND(a, np.asarray(S.rim(a, b), float), b)[1] for a, b in zip(np.array_split(_x, 40), np.array_split(_z, 40))])
few = np.stack([X[::16, ::16], Z[::16, ::16]], -1)  # from the run, not from the middle of the sheet: right beside it nothing may sink
d_run = nd.zoom(tree.query(few.reshape(-1, 2), workers=4)[0].reshape(few.shape[:2]).astype(np.float32), 16, order=1, mode="nearest", grid_mode=True)
drop = d_run ** 2 / (2 * MOON) * smooth(300, 1600, d_run)

# ---- light: painted once and for all --------------------------------------------------------------------------------
gz, gx = np.gradient(Hs, step)
nrm = 1 / np.sqrt(gx * gx + gz * gz + 1)
nl = lambda s: np.clip((-gx * s[0] + s[1] - gz * s[2]) * nrm, 0, 1)
az = np.array([SUN[0], SUN[2]]) / math.hypot(SUN[0], SUN[2])
rise = SUN[1] / math.hypot(SUN[0], SUN[2])
over = np.full((SIZE, SIZE), -1e9, np.float32)
small = Hs.astype(np.float32)
s = 1.0
while s * step < 4600:  # how high the land towards the sun stands over the ray
    sh = nd.shift(small, (-az[1] * s, -az[0] * s), order=1, mode="nearest")
    over = np.maximum(over, sh - small - s * step * rise)
    s = s * 1.035 + .8
lit = smooth(7, -7, over) * nl(SUN)
ao = np.clip(1 + (Hs - nd.gaussian_filter(Hs, 14)) / 55, .45, 1.15) * np.clip(1 + (Hs - nd.gaussian_filter(Hs, 50)) / 240, .5, 1.1)
sl = np.sqrt(gx * gx + gz * gz)
bare = smooth(.50, .86, sl + .5 * (f2 - .5) + .3 * (fbm(SIZE, 300, 9, 4) - .5))
dust = smooth(.48, .66, f1 * .6 + f2 * .4) * .75
alb = np.array([.93, .945, .985])[None, None] * np.ones((SIZE, SIZE, 1), np.float32)
for x, z, R in sorted(big, key=lambda b: -b[2])[:70:3]:  # young craters throw bright rays
    pass
grey = np.array([.44, .41, .395])[None, None] * (.75 + .5 * f2[..., None])
kk = np.clip(np.maximum(bare, dust), 0, 1)[..., None]
alb = alb * (1 - kk) + grey * kk
col = alb * (lit[..., None] * np.array([1.12, 1.06, .98]) * .92 + (nl(SHINE) * ao)[..., None] * np.array([.62, .50, 1.0]) * .27 + ao[..., None] * np.array([.05, .052, .085]))
col = np.where(col > .62, .62 + .34 * (1 - np.exp(-(np.maximum(col - .62, 0)) / .34)), col)

WARP = .55
SZ = 4096
ij = (np.arange(SZ) + .5) / SZ * 2 - 1
U, V = np.meshgrid(ij, ij)
rr = np.hypot(U, V)
k = np.maximum(rr, 1e-6) ** (1 / WARP - 1) * HALF
px, pz = CX + U * k, CZ + V * k
o = np.stack([at(col[..., i], px, pz) for i in range(3)], -1)
srgb = np.where(o < .0031308, o * 12.92, 1.055 * np.maximum(o, 1e-6) ** (1 / 2.4) - .055)
im = Image.fromarray((np.clip(srgb, 0, 1)[::-1] * 255 + .5).astype(np.uint8))  # row 0 of a picture is its top, v runs up
im.save(OUT / "FarLand.png")
im.resize((1400, 1400), Image.LANCZOS).save(ROOT / ("output/long_moon/farland.jpg" if DRAFT else "output/moon/farland.jpg"), quality=90)

# ---- few triangles ------------------------------------------------------------------------------------------------------
pts = [np.stack([bx, bz], 1)]
dist = lambda p: tree.query(p, workers=4)[0]
for cell, lo, hi in ((34, 13, 130), (56, 120, 380), (100, 360, 1000), (165, 960, 2600), (250, 2450, 5600), (520, 5300, 12500)):
    n = int(2 * HALF / cell)
    a = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + .5 + g.uniform(-.36, .36, (n * n, 2))) * cell - HALF + [CX, CZ]
    dd = dist(a)
    a = a[(dd >= lo) & (dd < hi) & ~run.contains_points(a)]
    pts.append(a)
for x, z, R in big:  # rims stay sharp
    dd = float(dist(np.array([[x, z]]))[0])
    if R < max(60, dd * .035) or dd > 4200:
        continue
    m = int(np.clip(2 * np.pi * R / max(38, dd * .06), 8, 24))
    a = np.arange(m) / m * 2 * np.pi
    for q in (.55, .97, 1.25):
        p = np.stack([x + np.cos(a) * R * q, z + np.sin(a) * R * q], 1)
        pts.append(p[(dist(p) > 14) & ~run.contains_points(p)])
fz, fu = [q.ravel() for q in np.meshgrid(np.arange(zz[0] + 24, zz[-1] - 20, 38.0), np.arange(-153.0, 154, 34), indexing="ij")]
fu = fu + g.uniform(-5, 5, len(fu))
fx = np.array([float(S.centre(a)) for a in fz]) + fu
bfx, _, bfz = BEND(fx, np.zeros(len(fz)), fz)
nf = len(fx)
pts.insert(1, np.stack([bfx, bfz], 1))
pts = np.concatenate(pts)
pts = pts[(np.abs(pts[:, 0] - CX) < HALF - 9) & (np.abs(pts[:, 1] - CZ) < HALF - 9)]
hp = nd.gaussian_filter(Hs, .8)
y = at(hp - drop, pts[:, 0], pts[:, 1])
nb = len(bx)
xb, zb = loop_x, loop_z
yb = np.array([float(S.rim(np.array([a]), np.array([b]))[0]) for a, b in zip(xb, zb)])
y[:nb] = BEND(xb, yb, zb)[1] - 2.0  # a little below the run's own edge
f = Delaunay(pts).simplices
y[nb:nb + nf] = BEND(fx, np.asarray(S.rim(fx, fz), float), fz)[1] - 2.5
under = f[run.contains_points(pts[f].mean(1))]
w_ = np.array([(a, b, 1 - a - b) for a in np.linspace(0, 1, 9) for b in np.linspace(0, 1, 9) if a + b <= 1.0001])
sx, sz = (np.einsum("kv,fv->fk", w_, pts[under][..., q]) for q in (0, 1))
gx_, _, gz_ = BEND.back(sx.ravel(), np.zeros(sx.size), sz.ravel())
gz_ = np.clip(gz_, BACK + 3.0, c.Z1 - 3.0)
true = BEND(gx_, np.asarray(S.rim(gx_, gz_), float), gz_)[1].reshape(sx.shape)
for _ in range(12):  # nowhere may it come through the snow
    over_ = (np.einsum("kv,fv->fk", w_, y[under]) - true + 1.5).max(1)
    sink = np.zeros(len(y))
    np.maximum.at(sink, under.ravel(), np.repeat(np.maximum(over_, 0), 3))
    sink[:nb] = np.minimum(sink[:nb], 0)  # its edge is held by the land beside it
    y -= sink * .7
    if over_.max() < 1.0:
        break
for q in getattr(c, "CRACKS", []):  # who looks into a hole near by sees nothing of it
    z_ = float(next((e["z"] for e in c.STEPS if e["z"] == q["lip"]), q["lip"]))
    y[nb:nb + nf][(fz > z_ - 45) & (fz < z_ + q["w"] + 60)] -= 45
print("floor under the run:", len(under), "triangles, still over the snow by", round(float(over_.max() - 1.5), 2), "deepest", round(float((true.mean(1) - y[under].mean(1)).max()), 1), "in the middle", round(float(np.median(true.mean(1) - y[under].mean(1))), 1))
v = np.stack([pts[:, 0], y, pts[:, 1]], 1)
n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
f = np.where((n[:, 1] < 0)[:, None], f[:, ::-1], f)  # Unity: seen from above clockwise is the front, that is a normal up in its left hand
d_ = np.stack([v[:, 0] - CX, v[:, 2] - CZ], 1) / HALF
q = np.maximum(np.hypot(d_[:, 0], d_[:, 1]), 1e-9)
uv = .5 + .5 * d_ * (q ** (WARP - 1))[:, None]
m_ = v[f].mean(1)
way = np.hypot(m_[:, 0] - CX, m_[:, 2] - CZ)
sector = ((np.degrees(np.arctan2(m_[:, 0] - CX, m_[:, 2] - CZ)) + 22.5) % 360 // 45).astype(int)
near_ = tree.query(m_[:, [0, 2]], workers=4)[0] < 900
sector = np.where(near_, 8 + np.clip((m_[:, 2] + 300) // 1100, 0, 3).astype(int), sector)  # what lies near the run in four, one below the other, the far ring in eight: a view then leaves half of it out
with open(OUT / "FarLand.bytes", "wb") as h:
    for k in range(12):
        part = f[sector == k]
        used, inv = np.unique(part, return_inverse=True)
        np.array([len(used), part.size], np.int32).tofile(h)
        np.concatenate([v[used], uv[used]], 1).astype(np.float32).tofile(h)
        inv.reshape(-1).astype(np.int32).tofile(h)
print("far land", len(f), "triangles, by sector", np.bincount(sector).tolist(), "edge gap before", np.abs(dl).max().round(1))
