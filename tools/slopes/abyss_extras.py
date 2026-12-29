"""Black Abyss: what stands and hangs in the caves: crystals that glow along every way, icicles, the snow on the two bridges of ice, shafts of light under the holes. After abyss_mesh.py, before abyss_light.py:
the crystals light the ice round them. Block c also holds the mammoth in its wall (kind 9), block a its shadow in the wall of the cathedral. python tools/slopes/abyss_extras.py a|b|c"""
import math
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import abyss_parts as parts
import black_abyss as ab
from slopelib import noise

BLOCK, (FRONT, BACK) = parts.BLOCK, parts.GLACIER[parts.BLOCK]
S = ab.S
q = np.load(parts.field())
F, zz, uu, hh, cx, by, gnd, CR = (q[k] for k in "F zz uu hh cx by gnd CR".split())
m = np.load(parts.of("ice"))
STEP = zz[1] - zz[0]
rng = np.random.default_rng(12)
WAY = [ab.way(k) for k in ab.WAYS]
free = lambda z, u: min(abs(u - float(w(z))) for w in WAY)
cell = lambda z, u: (int(np.clip(round((z - zz[0]) / STEP), 0, len(zz) - 1)), int(np.clip(round((u - uu[0]) / STEP), 0, len(uu) - 1)))
ground = lambda z, u: float(gnd[cell(z, u)])
world = lambda z, u, h: np.array([np.interp(z, zz, cx) + u, np.interp(z, zz, by) + h, z])


def field(z, u, h):
    i, j = cell(z, u)
    return float(F[i, j, int(np.clip(round((h - hh[0]) / STEP), 0, len(hh) - 1))])


crack = lambda z, u: float(CR[(slice(None), *cell(z, u))].min())
COUNT, V, N, A, T, KIND = 0, [], [], [], [], []  # A: soak, open, rime, down


def put(v, n, a, t, kind):
    global COUNT
    k, COUNT = COUNT, COUNT + len(v)
    V.append(np.asarray(v, float)), N.append(np.asarray(n, float)), A.append(np.asarray(a, float)), T.append(np.asarray(t, int) + k), KIND.append(np.full(len(v), kind))


def frame(d):
    d = d / np.linalg.norm(d)
    s = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .8 else [1.0, 0, 0])
    s /= np.linalg.norm(s)
    return s, np.cross(d, s), d


def crystal(root, d, L, r, glow):
    """One prism the way quartz and ice grow: six sides of different widths, a slim waist, a point that is never in the middle."""
    s, t, d = frame(np.asarray(d, float))
    a = np.arange(6) * math.pi / 3 + rng.uniform(-.24, .24, 6) + rng.uniform(0, 1)
    w = r * rng.uniform(.78, 1.12, 6)
    ring = lambda y, k: np.array([root + d * (y + tilt[i]) + (s * math.cos(a[i]) + t * math.sin(a[i])) * w[i] * k for i in range(6)])
    tilt = np.zeros(6)
    r0 = ring(0, 1.12)
    tilt = rng.uniform(-.10, .10, 6) * L
    r1 = ring(L * .72, 1.0)
    e = rng.uniform(-.45, .45, 2) * r
    tip = root + d * L + s * e[0] + t * e[1]
    v, n, at, f = [], [], [], []
    for i in range(6):
        j = (i + 1) % 6
        for q, g in (((r0[i], r0[j], r1[j], r1[i]), (1.7, 1.7, 1.05, 1.05)), ((r1[i], r1[j], tip), (1.05, 1.05, 1.7))):
            q = np.array(q)
            nn = np.cross(q[1] - q[0], q[2] - q[0])
            nn /= np.linalg.norm(nn) + 1e-9
            if nn @ (q.mean(0) - root - d * ((q.mean(0) - root) @ d)) < 0 and len(q) == 4 or len(q) == 3 and nn @ d < 0:
                q, nn, g = q[::-1], -nn, g[::-1]
            k = len(v)
            v += list(q)
            n += [nn] * len(q)
            at += [(glow * x, 1.0, 0, 0) for x in g]
            f += [(k, k + 1, k + 2)] + ([(k, k + 2, k + 3)] if len(q) == 4 else [])
    put(v, n, at, f, 5)


LAMPS = []  # place, colour, reach
taken = []


def burst(z, u, size, glow=1.0, lean=0.0):
    h = ground(z, u)
    root = world(z, u, h) - [0, size * .24, 0]
    n = int(rng.integers(6, 12))
    for k in range(n):
        a, tilt = rng.uniform(0, 6.28), 0.12 if k == 0 else rng.uniform(.25, 1.05)
        d = np.array([math.cos(a) * tilt + lean, 1.0, math.sin(a) * tilt])
        L = 1.12 * size * (1 if k == 0 else rng.uniform(.28, .8)) / (1 + .25 * tilt)
        crystal(root + np.array([math.cos(a), 0, math.sin(a)]) * tilt * size * .17, d, L, L * rng.uniform(.10, .15), glow * rng.uniform(.8, 1.15))
    LAMPS.append((*(np.array([z - zz[0], u - uu[0], h + size * .55 - hh[0]])), .30 * glow * size, 1.50 * glow * size, 2.1 * glow * size, 9 + size * 4.5))
    taken.append((z, u))


def wall_from(z, u, sg):
    """Out from a way over the snow until the ice stands in the way."""
    for d in np.arange(4, 40, .5):
        uq = u + sg * d
        if abs(uq) > 108 or crack(z, uq) < 2.5:
            return None
        if field(z, uq, ground(z, uq) + 1.6) > -.2:
            return uq, d
    return None


bridge = lambda z, u: any(d["z0"] - 4 < z < d["z1"] + 4 and abs(u - float(d["u"](z))) < d["w"] + 3 for d in S.DECKS)
for k, name in enumerate(ab.WAYS):  # they mark the way in the dark: every bend shows the next ones
    z, sg = dict(a=312.0, b=9e9, c=2700.0)[BLOCK], 1 if k % 2 else -1  # out in the sun none glow
    while z < BACK - 8:
        u = float(ab.way(name)(z))
        w = wall_from(z, u, sg)
        if w and w[1] > 6:
            uq = w[0] - sg * .6
            size = rng.uniform(1.7, 3.0) if w[1] < 14 else rng.uniform(3.0, 5.4)
            if 3790 < z < 4124:  # the crystal steps: high as trees
                size *= rng.uniform(1.3, 2.1)
            elif 3420 < z < 3500 or 4124 < z:  # it is dark before the mammoth, and daylight comes into the throat
                size *= .55
            if free(z, uq) > 4.6 + size * .45 and not bridge(z, uq) and all(math.hypot(z - a, uq - b) > 11 for a, b in taken):
                burst(z, uq, size, rng.uniform(.8, 1.15), -sg * .28)
                sg = -sg
        z += rng.uniform(7, 13)
SET = dict(a=((312, -44, 5.5), (311, 44, 5.5), (314, -14, 4.6), (314, 14, 4.6), (1040, 6, 4.4), (1046, -6, 3.6), (1290, 26, 4), (1286, -27, 4.6), (92, -24, 3.4), (128, 25, 4), (214, -30, 4.2), (222, 29, 3.4)),
           b=((2352, -46, 3.4), (2366, 47, 3.4), (2520, -44, 3.0)),
           c=((2696, -30, 4.6), (2698, 34, 5.0), (2704, -6, 3.6), (1410 + ab.D, -34, 4), (1452 + ab.D, 36, 4.4), (1500 + ab.D, -30, 3.4)))[BLOCK]
if BLOCK == "c":  # out of the lips of the long cracks: whole ones on the far side, and in the middle what it broke
    for c in S.CRACKS:
        if c.get("crystals"):
            for z in np.arange(c["z0"] + 6, c["z1"] - 4, 9.0):
                out = 1 if float(c["u"](z)) > 0 else -1
                SET += ((z, float(c["u"](z)) + out * (c["half"] + 2.6) * (1 if rng.random() < .7 else -1), rng.uniform(2.2, 4.6)),)
    SET += ((3800, 7, 5.5), (3802, -8, 5.0))
for z, u, size in SET:
    if free(z, u) < 5 + size * .4 or crack(z, u) < (1.6 if 3800 < z < 4124 else 3):
        continue
    burst(z, u, size, .9)
bursts = len(taken)

# ---- icicles: in rows where water ran along a rib of the roof --------------------------------
P, Nw, ab_, kd = m["V"], m["N"], m["above"], m["kind"]
z, u = P[:, 2], P[:, 0] - np.interp(P[:, 2], zz, cx)
near = np.min([np.abs(u - w(z)) for w in WAY], 0)
cand = np.flatnonzero((Nw[:, 1] < -.62) & (ab_ > 7.5) & (ab_ < 34) & (kd != 3) & (near < 34) & (z > FRONT - 30) & (z < BACK + 8) & ~((z > 3180) & (z < 3320) & (ab_ > 26)))
rng.shuffle(cand)
live, rows, at_ = np.ones(len(cand), bool), 0, P[cand]
room_ = np.where(near[cand] < 14, 15, 26)
for nr_, c in enumerate(cand):
    if not live[nr_]:
        continue
    live &= np.linalg.norm(at_ - P[c], axis=1) > room_
    rows += 1
    big = np.clip((ab_[c] - 6) / 16, .3, 1.0) * rng.uniform(.6, 1.3) * (1.35 if z[c] < FRONT + 24 else 1)
    t_ = np.cross(Nw[c], [rng.uniform(-.4, .4), 0, 1.0 if rng.random() < .5 else rng.uniform(-1, 1)])
    along = np.array([t_[0], 0, t_[2]]) / (math.hypot(t_[0], t_[2]) + 1e-6)
    s, end = -rng.uniform(1.5, 5), rng.uniform(1.5, 5)
    while s < end:
        s += rng.uniform(.28, .85)
        for _ in range(1 if rng.random() < .7 else 2):
            at = P[c] + along * s + rng.uniform(-.35, .35, 3) * [1, 0, 1]
            uq = at[0] - float(np.interp(at[2], zz, cx))
            i, jj = cell(at[2], uq)
            h0 = at[1] - float(np.interp(at[2], zz, by))
            col = F[i, jj]
            k = int(np.clip((h0 - 2.5 - hh[0]) / STEP, 1, len(hh) - 9))
            while k < min(len(hh) - 2, int((h0 + 5 - hh[0]) / STEP)) and col[k + 1] <= 0:
                k += 1
            if col[k] > 0 or col[k + 1] <= 0:
                continue
            at[1] = float(np.interp(at[2], zz, by)) + hh[0] + (k + float(-col[k] / (col[k + 1] - col[k]))) * STEP
            room = at[1] - (float(np.interp(at[2], zz, by)) + ground(at[2], uq)) - 6.2
            L = min(big * rng.uniform(.5, 1) ** 1.5 * rng.uniform(1.0, 5.6), room)
            if L < 1.2:
                continue
            r = .05 + L * rng.uniform(.028, .048)
            prof = [(-.5, 1.4), (0, 1.1), (.46, .50 * rng.uniform(.85, 1.2))]
            a = np.arange(4) * 6.2832 / 4 + rng.uniform(0, 6)
            sway = rng.uniform(-.05, .05, 2) * L
            vv, nn, aa, ff = [], [], [], []
            for y, fat in prof:
                bend = np.array([sway[0], 0, sway[1]]) * max(y, 0) ** 2
                vv += [at + bend + [math.cos(b) * r * fat, -y * L if y > 0 else .7, math.sin(b) * r * fat] for b in a]
                nn += [(math.cos(b), -.08, math.sin(b)) for b in a]
                aa += [(.42 + .55 * max(y, 0), .95, .05, 0)] * 4
            vv.append(at + [sway[0], -L, sway[1]]), nn.append((0, -1, 0)), aa.append((1.1, 1, 0, 0))
            for i in range(2):
                for b in range(4):
                    p0, p1 = i * 4 + b, i * 4 + (b + 1) % 4
                    ff += [(p0, p1, p1 + 4), (p0, p1 + 4, p0 + 4)]
            ff += [(8 + b, 8 + (b + 1) % 4, 12) for b in range(4)]
            put(vv, nn, aa, ff, 6)

# ---- the snow on the bridges: ridden, so it follows the numbers exactly; its rims hang over the ice ----
for d in S.DECKS:
    if not zz[0] < d["z0"] < zz[-1]:
        continue
    zq = np.arange(d["z0"], d["z1"] + .01, 1.5)
    k = 2.2 / d["w"]
    cols = np.r_[-1, -1 + k * np.array([.25, .5, .75, 1]), np.linspace(-1 + k, 1 - k, 5)[1:-1], 1 - k * np.array([1, .75, .5, .25]), 1]
    row = []
    for zv in zq:
        x0, y0 = float(S.centre(zv)) + float(d["u"](zv)), float(d["y"](zv))
        top = [(x0 + c * d["w"], y0 - d.get("crown", 0) * c * c + float(S.deck_bank(d, c, zv)), zv) for c in cols]
        rim = [[(x0 + sg * (d["w"] + o + .3 * float(noise(zv, o, 5, 3 + sg))), top[0 if sg < 0 else -1][1] - down * (1 + .3 * float(noise(zv, 9.0, 4, 5 + sg))), zv) for o, down in ((.35, .35), (.45, 1.1), (-.1, 2.2), (-1.3, 5.6 if d["bank"] > 3 else 4.6))] for sg in (-1, 1)]
        row.append(rim[0][::-1] + top + rim[1])
    R = np.array(row)
    nr, nc = R.shape[:2]
    dz, dx = np.gradient(R, axis=0), np.gradient(R, axis=1)
    nn = np.cross(dz, dx)
    nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
    i = np.arange(nr * nc).reshape(nr, nc)
    f = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
    rime = np.ones(nc)
    rime[[0, -1]], rime[[1, -2]] = 0, .5
    put(R.reshape(-1, 3), nn.reshape(-1, 3), np.stack([np.full(nr * nc, .25), np.full(nr * nc, 1.0), np.tile(rime, nr), np.zeros(nr * nc)], 1), f, 7)

# ---- rails: a sharp crest of clear ice on a drift, the edge itself full of light ----
for r in S.rails():
    p = np.asarray(r["points"], float)
    if not zz[0] < p[0, 2] < zz[-1]:
        continue
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = np.arange(0, s[-1], 1.2)
    p = np.stack([np.interp(at, s, p[:, k]) for k in range(3)], 1)
    d = np.gradient(p, axis=0) * [1, 0, 1]
    side = np.stack([d[:, 2], d[:, 0] * 0, -d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    prof = [(-1.25, 1.0), (-.80, .62), (-.42, .22), (-.16, .03), (0, 0), (.16, .03), (.42, .22), (.80, .62), (1.25, 1.0)]
    R = np.zeros((len(p), 9, 3))
    for i, q_ in enumerate(p):
        up = max(.5, q_[1] - float(ab.rim(q_[0], q_[2])))
        end = .25 + .75 * min(1, min(i, len(p) - 1 - i) / 3)
        for j, (a, b) in enumerate(prof):
            R[i, j] = q_ + side[i] * a * (.45 + up * .5 * end) * (1 + .22 * float(noise(q_[2], a * 9.0, 3.4, 7)) * (abs(a) > .3)) - [0, b * (up + .7), 0]
    dz, dx = np.gradient(R, axis=0), np.gradient(R, axis=1)
    nn = np.cross(dz, dx)
    nn *= np.sign(nn[:, 4:5, 1:2] + 1e-9)
    nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
    i = np.arange(len(p) * 9).reshape(len(p), 9)
    f = np.concatenate([np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:]], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 3)])
    put(R.reshape(-1, 3), nn.reshape(-1, 3), np.stack([np.tile([.05, .15, .3, .5, .8, .5, .3, .15, .05], len(p)), np.ones(len(p) * 9), np.tile([1, .85, .6, .35, .15, .35, .6, .85, 1], len(p)), np.zeros(len(p) * 9)], 1), f, 8)

# ---- the one that sleeps in the wall ----
mam = np.load(parts.OUT / "mammoth.npz")


def beast(lod, z, u, up, turn, big, kind):
    v, n = mam[lod + "_V"].astype(float), mam[lod + "_N"].astype(float)
    c, s = math.cos(turn), math.sin(turn)
    spin = lambda a: np.stack([a[:, 0] * c - a[:, 2] * s, a[:, 1], a[:, 0] * s + a[:, 2] * c], 1)
    # soak carries what it is made of (0 hair, 1 tusk, 2 eye), rime the frost on it, down how far up its trunk
    frost = np.clip((n[:, 1] - .25) * 1.6, 0, 1)
    put(spin(v) * big + world(z, u, ground(z, u) + up), spin(n), np.stack([mam[lod + "_kind"].astype(float), mam[lod + "_dark"], frost, mam[lod + "_lift"] * 62], 1), mam[lod + "_T"], kind)


if BLOCK == "c":
    x_, y_, z_, turn, big = np.load(parts.OUT / "beast_at.npz")["at"]
    beast("near", z_, x_ - float(np.interp(z_, zz, cx)), -.4, turn, big, 9)
    beast("far", z_, x_ - float(np.interp(z_, zz, cx)), -.4, turn, big, 10)
    for lod, kind in (("near", 11), ("far", 12)):  # and out in the sun beside the finish
        beast(lod, 1544 + ab.D, 33.0, -.4, math.radians(-152), 4.2, kind)
if BLOCK == "a":
    pass  # the shape in the cathedral's wall is painted into the ice itself: abyss_pack.py
V, N, A, T, KIND = np.concatenate(V), np.concatenate(N), np.concatenate(A), np.concatenate(T), np.concatenate(KIND)
fn = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])  # every face looks the way its corners say, as the ice's faces do
back = (fn * N[T].mean(1)).sum(1) < 0
T[back] = T[back][:, ::-1]
np.savez(parts.of("extras"), V=V.astype(np.float32), N=N.astype(np.float32), A=A.astype(np.float32), T=T.astype(np.int32), kind=KIND)
L = np.array(LAMPS, float).reshape(-1, 7)
np.savez(parts.of("lamps"), at=L[:, :3], color=L[:, 3:6] * .32, reach=L[:, 6])
print("[extras] bursts", bursts, "rows of icicles", rows, "triangles", {k: int((KIND[T[:, 0]] == n).sum()) for k, n in (("crystals", 5), ("icicles", 6), ("bridges", 7), ("rails", 8), ("mammoth", 9))})
