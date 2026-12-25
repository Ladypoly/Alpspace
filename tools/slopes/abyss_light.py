"""Black Abyss, third step: light inside the ice. Sun and sky as they fall through every hole, the glow of the ice where daylight soaks through, and how both are thrown on from wall to wall and down onto the snow.
Every corner of the ice keeps its own light; the snow gets a picture from above of the ice's glow alone (the sun and sky on it are Bakery's). python tools/slopes/abyss_light.py"""
import json
import time
from pathlib import Path

import numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/abyss"
T0 = time.time()
say = lambda *a: print("[light %4.0fs]" % (time.time() - T0), *a, flush=True)
q = np.load(OUT / "field.npz")
F, zz, uu, hh, cx, by, gnd, CR = (q[k] for k in "F zz uu hh cx by gnd CR".split())
F = F.astype(np.float32)
STEP = zz[1] - zz[0]
m = np.load(OUT / "ice.npz")
S = np.array([-.5505, .4204, .7206])  # to the sun, world
SUN, NDIR, GAP = np.array([.96, .77, .53]) * 1.55, 96, 2
C3 = lambda *a: np.array(a, float)
sst = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))[..., None]
mix = lambda a, b, t: a + (b - a) * t


def glow(t):
    """AbyssGlow of AbyssKit.hlsl."""
    c = mix(C3(.0035, .018, .050), C3(.008, .105, .290), sst(0, .22, t))
    c = mix(c, C3(.030, .360, .640), sst(.16, .50, t))
    c = mix(c, C3(.230, .760, .900), sst(.42, .95, t))
    return mix(c, C3(.86, 1.02, 1.04), sst(.85, 1.8, t))


def sky(d):
    s = np.clip(d @ S, 0, 1) ** 8
    c = mix(C3(.74, .72, .78), C3(.30, .50, .86), sst(-.02, .24, d[:, 1]))
    c = mix(c, C3(.035, .125, .43), sst(.10, .75, np.clip(d[:, 1], 0, 1)))
    return c + C3(.55, .3025, .132) * s[:, None]


@njit(parallel=True, cache=True, fastmath=True)
def cast(F, g, n, dirs, off):
    """For every place and direction: the cell of ice it looks at, -1 the sky, -2 behind the place."""
    a, b, c = F.shape
    o = np.empty((len(g), len(dirs)), np.int32)
    for m in prange(len(g)):
        for d in range(len(dirs)):
            dx, dy, dz = dirs[d, 0], dirs[d, 1], dirs[d, 2]
            if dx * n[m, 0] + dy * n[m, 1] + dz * n[m, 2] < .03:
                o[m, d] = -2
                continue
            x, y, z = g[m, 0] + n[m, 0] * off, g[m, 1] + n[m, 1] * off, g[m, 2] + n[m, 2] * off
            r = -1
            for s in range(700):
                i, j, k = int(x + .5), int(y + .5), int(z + .5)
                if k >= c or i < 0 or j < 0 or i >= a or j >= b:
                    break
                if k < 0:
                    r = i * b * c + j * c
                    break
                f = F[i, j, k]
                if f > 0:
                    r = (i * b + j) * c + k
                    break
                t = max(1.0, -f * .55 / .8)
                x += dx * t
                y += dy * t
                z += dz * t
            o[m, d] = r
    return o


def ax(d):
    """World directions in steps of the grid (z, u, h); the grid leans with the slope, close enough for light."""
    return np.stack([d[..., 2], d[..., 0], d[..., 1]], -1)


# ---- who gets light: the ice's corners, and the snow every GAP cells
g, Ng, soak = m["g"].astype(np.float64), m["Ng"].astype(np.float64), m["soak"]
iz, iu = np.arange(0, len(zz), GAP), np.arange(0, len(uu), GAP)
IZ, IU = np.meshgrid(iz, iu, indexing="ij")
sm = gaussian_filter(gnd, 1.2)
hz, hu = np.gradient(sm, STEP)
gn = np.stack([-hz[IZ, IU], -hu[IZ, IU], np.ones(IZ.shape)], -1).reshape(-1, 3)
gn /= np.linalg.norm(gn, axis=1, keepdims=True)
gp = np.stack([IZ, IU, (gnd[IZ, IU] - hh[0]) / STEP], -1).reshape(-1, 3).astype(np.float64)
nM = len(g)
if (OUT / "extras.npz").exists():  # what stands and hangs in there is lit too
    x = np.load(OUT / "extras.npz")
    v, n = x["V"].astype(float), x["N"].astype(float)
    g = np.r_[g, np.stack([(v[:, 2] - zz[0]), v[:, 0] - np.interp(v[:, 2], zz, cx) - uu[0], v[:, 1] - np.interp(v[:, 2], zz, by) - hh[0]], 1) / STEP]
    Ng, soak = np.r_[Ng, n[:, [2, 0, 1]]], np.r_[soak, np.where(x["kind"] == 5, 0, x["A"][:, 0] * .3)]
nI = len(g)
P, N = np.r_[g, gp], np.r_[Ng, gn]
hole = np.min(CR, 0)[IZ, IU].ravel() < 0
i = np.arange(NDIR) + .5
el, az = np.arccos(1 - 2 * i / NDIR), np.pi * (1 + 5 ** .5) * i
D = np.stack([np.cos(az) * np.sin(el), np.cos(el), np.sin(az) * np.sin(el)], 1)
hit = np.concatenate([cast(F, P[:nI], N[:nI], ax(D), 1.8), cast(F, P[nI:], N[nI:], ax(D), 1.6)])
say("looked round from", len(P), "places; sky seen", round(float((hit == -1).mean()), 3))
rng = np.random.default_rng(2)
sun = np.zeros(len(P))
for _ in range(10):  # a sun with a little width: soft rims on its patches
    d = S + rng.normal(size=3) * .018
    d /= np.linalg.norm(d)
    sun += np.concatenate([cast(F, P[:nI], N[:nI], ax(d[None]), 1.8), cast(F, P[nI:], N[nI:], ax(d[None]), 1.6)])[:, 0] == -1
sun = sun / 10 * np.clip(N @ ax(S), 0, 1)
# ---- every cell of ice that was looked at takes the light of the nearest place
cells, back = np.unique(hit[hit >= 0], return_inverse=True)
b, c = F.shape[1:]
at = np.stack([cells // (b * c), cells // c % b, cells % c], 1)
ok = np.r_[np.arange(nI) < nM, ~hole]
who = np.flatnonzero(ok)
near = who[cKDTree(P[ok].astype(np.float32)).query(at.astype(np.float32), workers=-1)[1]]
to = np.full(hit.shape, -1, np.int32)
to[hit >= 0] = near[back]
say("cells", len(cells))
W = np.clip(N @ ax(D).T, 0, None) * (hit != -2)
W /= W.sum(1, keepdims=True) + 1e-9
W = W.astype(np.float32)
sk = sky(D) * 1.15
seen = hit == -1
albedo = np.r_[np.full((nI, 3), [.26, .44, .58]), np.full((len(gp), 3), [.86, .90, .95])]
emit = np.zeros((len(P), 3))
emit[:nI] = glow(soak * 1.0) * 1.0


@njit(parallel=True, cache=True)
def gather(to, W, R):
    o = np.zeros((len(to), 3), np.float32)
    for m in prange(len(to)):
        for d in range(to.shape[1]):
            if to[m, d] >= 0:
                for k in range(3):
                    o[m, k] += W[m, d] * R[to[m, d], k]
    return o


def solve(direct, emit, n=5):
    E = direct.copy()
    for _ in range(n):
        E = direct + gather(to, W, (emit + albedo * E).astype(np.float32))
    return E


skylight = (W * seen) @ sk
extra = np.zeros((len(P), 3))
if (OUT / "lamps.npz").exists():  # crystals and what else glows by itself
    L = np.load(OUT / "lamps.npz")
    for p, col, r in zip(L["at"], L["color"], L["reach"]):
        d = p - P * STEP
        l = np.linalg.norm(d, axis=1)
        extra += (np.clip((d * N).sum(1) / (l + 1e-6), 0, 1) * np.clip(1 - l / r, 0, 1) ** 2 / (1 + (l / (r * .22)) ** 2))[:, None] * col
total = solve(skylight + sun[:, None] * SUN + extra, emit)
only = solve(extra, emit)  # the glow and what it does, for the snow
say("light on the ice", np.percentile(total[:nI].mean(1), (5, 50, 95)).round(3), "on snow", np.percentile(total[nI:].mean(1), (5, 50, 95)).round(3), "of it glow", np.percentile(only[nI:].mean(1), (5, 50, 95)).round(3))
pic = lambda a: gaussian_filter(a.reshape(len(iz), len(iu), -1), (.9, .9, 0))
np.savez(OUT / "light.npz", ice=total[:nM].astype(np.float32), sun=sun[:nM].astype(np.float32), extra=total[nM:nI].astype(np.float32), extra_sun=sun[nM:nI].astype(np.float32), snow=pic(total[nI:]).astype(np.float32), glow=pic(only[nI:]).astype(np.float32), gn=gn.astype(np.float32), hole=hole, iz=iz, iu=iu)
say("saved")
