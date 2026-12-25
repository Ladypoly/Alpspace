"""First Thaw: test riders over the height field with the forces of tools/RideGraph.cs (snow and air only; there are no rails). They look a little ahead for the way
that carries on down and otherwise wander. python tools/thaw_ride.py [riders]"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
import first_thaw as ft
from first_thaw import CELL, X0, Z0, OUT
from numba import njit, prange


@njit(cache=True)
def G(h, x, z):
    u, v = min(max((x + 1536) / 4, 0.0), h.shape[1] - 1.001), min(max((z + 768) / 4, 0.0), h.shape[0] - 1.001)
    a, b = int(v), int(u)
    fz, fx = v - a, u - b
    # the two triangles of every square, as the collider has them
    p, q, r, s = h[a, b], h[a, b + 1], h[a + 1, b], h[a + 1, b + 1]
    return p + (q - p) * fx + (s - q) * fz if fx > fz else p + (s - r) * fx + (r - p) * fz


@njit(cache=True)
def nrm(a):
    return a / (math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2]) + 1e-9)


@njit(cache=True)
def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


@njit(cache=True)
def cross(a, b):
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


@njit(cache=True)
def turn(a, b, most):
    c = min(1.0, max(-1.0, dot(a, b)))
    g = math.acos(c)
    if g <= most or g < 1e-5:
        return b.copy()
    if g > 3.1:
        return a.copy()
    t = most / g
    return nrm((math.sin((1 - t) * g) * a + math.sin(t * g) * b) / math.sin(g))


@njit(cache=True)
def one(h, seed, kind, yaw0, finish, tmax, trees, log):
    """kind 0: hands off, 1: wanders, 2: looks for lips and couloirs at speed (tuck, boost, jump), 3: keeps to line `yaw0` (metres to the side). Returns time, state, air, longest, hardest landing, hits, trees touched, end x, z"""
    np.random.seed(seed)
    dt, hip, up = .02, .9, np.array([0.0, 1.0, 0.0])
    x0 = (np.random.random() - .5) * 26
    p = np.array([x0, G(h, x0, 27.0) + hip, 27.0])
    F = np.array([math.sin(yaw0), 0.0, math.cos(yaw0)]) if kind != 3 else np.array([0.0, 0.0, 1.0])
    V = F * 5.0
    st, air, nv, stick, down, stuck, t = 0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    total = longest = hard = 0.0
    hits = touched = n = 0
    want, nxt, hop, steer, meter, slowest = yaw0, 0.0, -1.0, 0.0, .15, 99.0
    bz, bt, charge = p[2], 0.0, 0.0
    while t < tmax:
        t += dt
        sp = math.sqrt(dot(V, V))
        if t > nxt:  # choose a way: the best of a fan ahead, by how it falls and how smooth it is, with a will of one's own
            nxt = t + .45
            if kind == 1 or kind == 2:
                if np.random.random() < .10:
                    want = (np.random.random() - .5) * 2.2
                best, pick = -1e9, 0.0
                here = G(h, p[0], p[2])
                for k in range(-6, 7):
                    a = math.atan2(F[0], F[2]) + k * .16
                    ok, prev = 0.0, here
                    for q in range(1, 7):
                        d = q * (5 + sp * .45)
                        g = G(h, p[0] + math.sin(a) * d, p[2] + math.cos(a) * d)
                        sl = (prev - g) / (5 + sp * .45)
                        ok += min(sl, .7) * 1.2 - max(0.0, -sl) * 6 - max(0.0, sl - 1.2) * (1.0 if kind == 2 else 3.0)
                        prev = g
                    e = abs(a) - 1.35
                    ok -= abs(a - want) * 1.1 + max(0.0, e) * 9
                    if ok > best:
                        best, pick = ok, a
                steer = pick
            elif kind == 3:
                steer = math.atan2(yaw0 - p[0], 60.0)
        now = math.atan2(F[0], F[2])
        s = 0.0 if kind == 0 else min(1.0, max(-1.0, (steer - now) / .3))
        s *= .45 + .55 * abs(s)
        r = dt * (7.0 if abs(s) < .1 else 4.5)
        stick += min(r, max(-r, s - stick))
        si = 0.0 if down > 0 else stick
        down -= dt
        fh = nrm(np.array([F[0], 0.0, F[2]])) * 1.1
        rt = np.array([fh[2], 0.0, -fh[0]]) * .5
        a_, b_, c_, d_ = G(h, p[0] + fh[0], p[2] + fh[2]), G(h, p[0] - fh[0], p[2] - fh[2]), G(h, p[0] + rt[0], p[2] + rt[2]), G(h, p[0] - rt[0], p[2] - rt[2])
        hn = nrm(cross(np.array([2 * fh[0], a_ - b_, 2 * fh[2]]), np.array([2 * rt[0], c_ - d_, 2 * rt[2]])))
        hh = (p[1] - (a_ + b_ + c_ + d_) / 4) * hn[1] - hip
        vn = dot(V, hn)
        corr = np.zeros(3)
        hop -= dt
        held = hop < 0 and ((hh < .2 and vn < 3.5) if st == 0 else (hh < .05 - vn * dt and vn < .6))
        if held:
            if st == 1:
                if air > .3:
                    hard = max(hard, -vn)
                    longest = max(longest, air)
                    if air > .8:
                        meter = min(1.0, meter + .1)
                st = 0
                nv = min(0.0, max(-6.0, vn))
            air = 0.0
            flat = V - hn * vn
            s0 = math.sqrt(dot(flat, flat))
            keep = s0 + (sp - s0) * .55 if vn < -1 and down < 0 else s0
            F = nrm(F + cross(hn, F) * (si * (1.9 - .9 * min(1.0, s0 / 42)) * dt))
            if s0 > 2.5:
                F = turn(F, nrm(flat), (1 - abs(si)) * 1.8 * dt)
            F = turn(F, np.array([0.0, 0.0, 1.0]), min(1.0, max(0.0, (.45 - F[2]) * 2.2)) * 2.6 * dt)
            stall = min(1.0, max(0.0, (9 - s0) * .25)) * min(1.0, max(0.0, F[1] * 6)) * 3.4
            dn = np.array([0.0, -1.0, 0.0])
            F = turn(F, nrm((dn - hn * dot(dn, hn)) * 2 + np.array([0.0, 0.0, .5])), stall * dt)
            F = nrm(F - hn * dot(F, hn))
            d0 = nrm(flat)
            slip = math.degrees(math.acos(min(1.0, max(-1.0, dot(d0, F)))))
            gr = np.array([0.0, -9.8, 0.0])
            v2 = turn(d0, F, 3.2 * dt) * keep + (gr - hn * dot(gr, hn)) * dt
            s1 = math.sqrt(dot(v2, v2))
            drag = .35 + s1 * s1 * (.005 - (.0014 if kind == 2 else 0.0)) + min(1.0, slip / 90) * 6
            push = min(5.0, max(0.0, (15 - s1) * .7)) * min(1.0, max(0.0, 1.1 - F[1] * 4))
            s2 = max(0.0, s1 - (drag - push) * dt)
            if kind == 2 and meter > .01 and s1 < 30:
                s2 += dt * 6.5 * min(1.0, max(0.0, (37 - s2) * .12))
                meter = max(0.0, meter - dt * .3)
            V = (nrm(v2) if s1 > .2 else F) * s2
            nv = min(9.0, max(-7.0, nv + min(160.0, max(-14.0, hh * -170 - nv * 25)) * dt))
            corr = hn * nv
            if kind == 2:  # a jump off every edge
                g1, g2 = G(h, p[0] + F[0] * sp * .12, p[2] + F[2] * sp * .12), G(h, p[0] + F[0] * (sp * .12 + 8), p[2] + F[2] * (sp * .12 + 8))
                charge = min(1.0, charge + dt * 1.6)
                if g1 - g2 > 6.5 and charge > .6:
                    V = V + nrm(hn + up) * 7.0
                    st, hop, charge, air = 1, .16, 0.0, 0.0
        else:
            st = 1
            air += dt
            total += dt
            V = V - up * 8.9 * dt + np.array([0.0, 0.0, min(12.0, max(0.0, (3 - V[2]) * 3))]) * dt
            F = turn(F, nrm(np.array([V[0], 0.0, V[2]])), dt * 1.2)
        m = math.sqrt(dot(V, V))
        if m > 64:
            V *= 64 / m
        p = p + (V + corr) * dt
        g = G(h, p[0], p[2])
        if p[1] - g < .43:
            e = .6
            q = nrm(np.array([G(h, p[0] - e, p[2]) - G(h, p[0] + e, p[2]), 2 * e, G(h, p[0], p[2] - e) - G(h, p[0], p[2] + e)]))
            into = dot(V, q)
            p[1] = g + .43
            if into < 0:
                V = V - q * into
                if -into > 12 and q[1] < .6 and down < 0:
                    hits += 1
                    down = .45
                    V = nrm(np.array([V[0], 0.0, max(V[2], .3)])) * min(20.0, max(8.0, sp * .5))
        if len(trees):
            a, b = int((p[2] + 768) / 16), int((p[0] + 1536) / 16)
            if 0 <= a < trees.shape[0] and 0 <= b < trees.shape[1]:
                for q in range(trees.shape[2]):
                    if trees[a, b, q, 0] > 0:
                        dx, dz = p[0] - trees[a, b, q, 1], p[2] - trees[a, b, q, 2]
                        if dx * dx + dz * dz < (trees[a, b, q, 0] + .35) ** 2 and p[1] - trees[a, b, q, 3] < 9:
                            touched += 1
                            l = math.sqrt(dx * dx + dz * dz) + 1e-6
                            V = V - np.array([dx / l, 0.0, dz / l]) * min(0.0, (V[0] * dx + V[2] * dz) / l) * 1.3
                            p[0] += dx / l * .4
                            p[2] += dz / l * .4
        sp = math.sqrt(dot(V, V))
        stuck = stuck + dt if sp < 3 else 0.0
        if n % 10 == 0 and n // 10 < len(log):
            log[n // 10] = np.array([t, p[0], p[1] - hip, p[2], sp, float(st)])
        n += 1
        if p[2] > bz + 12:
            bz, bt = p[2], t
        if p[2] >= finish:
            return np.array([t, 1.0, total, longest, hard, hits, touched, p[0], p[2]])
        if stuck > 1.8 or t - bt > 6 or p[2] < -60 or abs(p[0]) > 1400:
            return np.array([t, -1.0 if stuck > 1.8 else -2.0, total, longest, hard, hits, touched, p[0], p[2]])
    return np.array([t, 0.0, total, longest, hard, hits, touched, p[0], p[2]])


@njit(cache=True, parallel=True)
def many(h, seeds, kinds, yaws, finish, trees):
    out, logs = np.zeros((len(seeds), 9)), np.full((len(seeds), 2200, 6), np.nan)
    for i in prange(len(seeds)):
        out[i] = one(h, seeds[i], kinds[i], yaws[i], finish, 420.0, trees, logs[i])
    return out, logs


def tree_grid():
    f = OUT / "trunks.npy"
    if not f.exists():
        return np.zeros((0, 0, 0, 4))
    t = np.load(f)  # radius, x, z, y
    a, b = ((t[:, 2] - Z0) / 16).astype(int), ((t[:, 1] - X0) / 16).astype(int)
    out, fill = np.zeros((int(CELL * ft.NZ / 16) + 1, int(CELL * ft.NX / 16) + 1, 8, 4)), {}
    for i, k in enumerate(zip(a, b)):
        j = fill.get(k, 0)
        if j < 8:
            out[k[0], k[1], j], fill[k] = t[i], j + 1
    return out


def report(o, kinds):
    for k, name in enumerate(("hands off", "wanderer", "quick")):
        q = o[kinds == k]
        if len(q):
            d = q[q[:, 1] == 1]
            print(f"{name}: {len(q)} riders, {len(d)} reach the lake; stuck {int((q[:, 1] == -1).sum())}, no way on {int((q[:, 1] == -2).sum())}; time {np.percentile(d[:, 0], 5):.0f} / {np.median(d[:, 0]):.0f} / {np.percentile(d[:, 0], 95):.0f} s; in the air {np.median(d[:, 2]):.0f} s, "
                  f"longest flight median {np.median(d[:, 3]):.1f} s, best {d[:, 3].max():.1f} s; hardest landing median {np.median(d[:, 4]):.0f}, p95 {np.percentile(d[:, 4], 95):.0f} m/s; walls hit {q[:, 5].mean():.2f}, trees brushed {q[:, 6].mean():.2f} each")
    bad = o[o[:, 1] < 1]
    if len(bad):
        print("where they stop (x, z):", ", ".join(f"{int(a)},{int(b)}" for a, b in bad[:24, 7:9]))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1500
    h = ft.load()["h"].astype(np.float64)
    rng = np.random.default_rng(3)
    kinds = np.array([0 if i % 10 == 0 else 1 if i % 10 < 6 else 2 for i in range(n)])
    yaws = rng.uniform(-1.25, 1.25, n)
    o, logs = many(h, np.arange(n), kinds, yaws, ft.FINISH, tree_grid())
    report(o, kinds)
    np.savez(OUT / "riders.npz", o=o, logs=logs.astype(np.float32), kinds=kinds)
    x = np.concatenate([l[(l[:, 3] > z) & (l[:, 3] < z + 40)][:, 1] for z in (400, 1000, 2200, 2900, 3600) for l in logs[:0]]) if False else None
    for z in (300, 700, 1080, 1400, 1900, 2500, 3100, 3700, 4100):
        q = np.array([l[np.nanargmin(np.abs(l[:, 3] - z)), 1] for l, e in zip(logs, o) if e[8] > z])
        print(f"z {z}: riders spread x {np.percentile(q, 2):.0f} to {np.percentile(q, 98):.0f}, middle half {np.percentile(q, 25):.0f} to {np.percentile(q, 75):.0f}")
