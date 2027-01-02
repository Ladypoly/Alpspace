"""The sleigh's rope: one smooth way down each mountain, and one more for every side way a rider can take out of its sight.
Works in straight metres (x across, z down the hill), measures in the mountain's own bent ones. First the best way through a net of places (clear of everything, the rider in view, a few
metres over the snow beside the line), then bent as softly as the free room allows. python rail.py [Map ...]"""
import json, sys, time
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.optimize import minimize
from field import *
DZ, DX, DH = 4., 1.5, 1.; NX, H0, NH = 41, -4., 24; BACK = 11.  # the net; how far the sleigh is behind its rider
ROOM, TIGHT = 2.3, 1.85  # metres from the sleigh's middle (floor + .7) to anything: wanted, and the least. The sleigh itself reaches 1.6 
MID, EYE = .7, 1.15 # the chair with the cat breathed out lies in a ball round MID; with the cat full there is a second ball round CAT
CAT, FULL = 3.35, 1.85
MAIN = ("line", "norm_line", "calm_line", "full_line", "pro1", "hands", "new1", "outs0")

def along(a, z):
    """where a ride is at those z: straight place, speed; nan outside it"""
    k = np.maximum.accumulate(a[:, 3]); i = np.r_[True, np.diff(k) > 1e-3]; k = k[i]; q = a[i]; o = np.stack([np.interp(z, k, q[:, c]) for c in (1, 2, 4)], 1); o[(z < k[0]) | (z > k[-1])] = np.nan; return o
@njit(cache=True)
def best(c, mx, mh, first, last):
    """cheapest way through c[station, x, h]; a step of k cells costs mx k², mh k²"""
    n, a, b = c.shape; f = np.full((n, a, b), 1e18); w = np.zeros((n, a, b), np.int32)
    for i in range(a):
        for j in range(b):
            if first[0] < 0 or (abs(first[0] - i) <= 0 and abs(first[1] - j) <= 0): f[0, i, j] = c[0, i, j]
    for k in range(1, n):
        for i in range(a):
            for j in range(b):
                for p in range(max(0, i - 1), min(a, i + 2)):
                    for q in range(max(0, j - 3), min(b, j + 4)):
                        v = f[k - 1, p, q] + mx * (p - i) ** 2 + mh * (q - j) ** 2
                        if v < f[k, i, j]: f[k, i, j] = v; w[k, i, j] = p * b + q
                f[k, i, j] += c[k, i, j]
    o = np.zeros((n, 2), np.int64); e = f[-1].argmin() if last[0] < 0 else last[0] * b + last[1]; o[-1] = (e // b, e % b)
    for k in range(n - 1, 0, -1): e = w[k, o[k, 0], o[k, 1]]; o[k - 1] = (e // b, e % b)
    return o

class Hill:
    def __init__(s, name):
        s.name = name; s.m, b, h, sn = field(name); s.solid, s.hide, s.snow = geo.Grid(b.astype(float), 2., 2.8), geo.Grid(h.astype(float), 2., .1), geo.Grid(sn.astype(float), 2., .1); s.rides = rides(name)
        s.main = [k for k in s.rides if any(k == q or k.startswith(q + "_") for q in MAIN)]; s.ways = [k for k in s.rides if k not in s.main]; s.few = [k for k in ('line', 'norm_line', 'calm_line', 'pro1') if k in s.rides]; s.end = s.m.course["finish"]
    def clear(s, p, most=2.8): return geo.near(s.m.at(p), *s.solid.a, most)[0].clip(0, most)
    def view(s, eye, rider): return seen(np.ascontiguousarray(s.m.at(eye)), np.ascontiguousarray(s.m.at(rider)), *s.hide.a)
    def over(s, p, up=.5): q = s.m.at(p); return q[:, 1] - geo.under(q, *s.snow.a, up, .2)
def net(hill, z, lanes):
    """what every place of the net is worth. Returns middle line x, height y0 and the fields clear, sight (share of riders seen), over the snow"""
    at = {k: along(hill.rides[k], z) for k in lanes}; x = np.nanmedian([a[:, 0] for a in at.values()], 0); y = np.nanmedian([a[:, 1] for a in at.values()], 0); ok = np.isfinite(x); x, y = [np.interp(z, z[ok], v[ok]) for v in (x, y)]
    x, y = gaussian_filter1d(x, 30 / DZ), gaussian_filter1d(y, 16 / DZ); gx, gh = (np.arange(NX) - NX // 2) * DX, H0 + np.arange(NH) * DH
    P = np.stack(np.broadcast_arrays((x[:, None] + gx)[:, :, None], (y[:, None] + gh)[:, None, :], z[:, None, None]), -1).reshape(-1, 3); n = len(z), NX, NH
    near = hill.clear(P + [0, MID, 0]).reshape(n); up = hill.over(P + [0, .1, 0], 0.).reshape(n)
    # who is seen from where: looked up on every second place of the net each way, in between it is blended
    Q = P.reshape(n + (3,))[::2, ::2, ::2]; q = Q.shape[:3]; Q = Q.reshape(-1, 3); good = (near[::2, ::2, ::2] > 1.2).ravel(); see, much = np.zeros(q), np.zeros(q); zq = z[::2]
    for k in lanes:
        for ahead in (9., 14.):
            r = along(hill.rides[k], zq + ahead); ok = np.isfinite(r[:, 0]); rr = np.stack([r[:, 0], r[:, 1] + .9, zq + ahead], 1); rr = np.broadcast_to(rr[:, None, None], q + (3,)).reshape(-1, 3); okk = np.broadcast_to(ok[:, None, None], q); g = good & okk.ravel()
            v = np.zeros(len(Q)); v[g] = hill.view(Q[g] + [0, EYE, 0], rr[g]); see += v.reshape(q); much += okk
    see = np.where(much > 0, see / np.maximum(much, 1), 1.); see = map_coordinates(see, np.meshgrid(*[np.arange(k) / 2 for k in n], indexing="ij"), order=1, mode="nearest")
    return x, y, gx, gh, near, see, up
def side(hill, z, lanes, x0):
    """where the riders are across the hill, 11 m on"""
    return np.nanmedian([along(hill.rides[k], z + BACK)[:, 0] for k in lanes], 0)
def speed(hill, z, lanes):
    """how fast the quick riders are there (m/s), evened out as the sleigh evens it out"""
    v = np.nanmax([along(hill.rides[k], z + BACK)[:, 2] for k in lanes], 0); return gaussian_filter1d(np.interp(z, z[np.isfinite(v)], v[np.isfinite(v)]), 12).clip(12, 38)
def kept(hill, z, lanes, tag):
    f = OUT + f"{hill.name}_{tag}_net.npz"
    if os.path.exists(f): q = np.load(f); return [q[k] for k in "x y gx gh near see up".split()]
    o = net(hill, z, lanes); np.savez(f, **dict(zip("x y gx gh near see up".split(), [a.astype(np.float32) if a.ndim > 1 else a for a in o]))); return o
def free(hill, z, lanes, tag):
    """how much room the full cat would have at every place of the net"""
    f = OUT + f"{hill.name}_{tag}_cat.npz"
    if os.path.exists(f): return np.load(f)["top"]
    x, y, gx, gh = kept(hill, z, lanes, tag)[:4]; P = np.stack(np.broadcast_arrays((x[:, None] + gx)[:, :, None], (y[:, None] + gh)[:, None, :], z[:, None, None]), -1).reshape(-1, 3); top = hill.clear(P + [0, CAT, 0]).reshape(len(z), NX, NH).astype(np.float32); np.savez(f, top=top); return top
def solve(hill, z, lanes, ends=None, soft=2., tag="main", push=None, fine=None):
    push = np.zeros(len(z)) if push is None else push # where it came too near last time: more room wanted there
    t = time.time(); x, y, gx, gh, near, see, up = kept(hill, z, lanes, tag); near = near.copy(); top = free(hill, z, lanes, tag).astype(float); gt = np.gradient(top, axis=(1, 2))
    for i, f in (fine or {}).items(): near[i] = np.minimum(near[i], f) # between the stations, too: thin roofs stand there
    up = np.where(np.isfinite(up), up, 30.); tn = time.time() - t
    rx = side(hill, z, lanes, x); rx = np.where(np.isfinite(rx), rx, x); off = abs((x[:, None] + gx) - rx[:, None])[:, :, None]
    cost = 9 * (top < FULL + .05) + 400 * (near < TIGHT) + 60 * np.clip(ROOM - near, 0, 1) + 30 * (1 - see) + np.clip(3.2 - up, 0, 9) ** 2 + .06 * (gh - 5) ** 2 + .05 * np.clip(off - 7, 0, 99) ** 2 + .4 * np.clip(3 - off, 0, 9)
    def cell(p, k): return int(np.clip(round((p[0] - x[k]) / DX) + NX // 2, 0, NX - 1)), int(np.clip(round(p[1] - y[k] - H0), 0, NH - 1))
    o = best(cost, 5., 3., cell(ends[0][0], 0) if ends else (-1, -1), cell(ends[1][-1], -1) if ends else (-1, -1)); u = np.stack([x + gx[o[:, 0]], y + gh[o[:, 1]]], 1)
    # softly: a spline with a knot every 20 m, moved until what one feels (sideways and up and down, in m/s² at the riders' own speed) weighs no more than room and sight
    from scipy.interpolate import BSpline
    kn = np.linspace(z[0], z[-1], max(4, int(round((z[-1] - z[0]) / 20))) + 1); T = np.r_[[kn[0]] * 3, kn, [kn[-1]] * 3]; B = BSpline.design_matrix(z, T, 3).toarray(); w = np.linalg.lstsq(B, gaussian_filter1d(u, 4, axis=0), rcond=None)[0]
    if ends: # joins the other rope without a kink: same place and direction at both ends
        m = len(ends[0]); A = np.r_[B[:m], B[-m:]]; on = np.abs(A).max(0) > 1e-9; w[on] += np.linalg.lstsq(A[:, on], np.r_[ends[0], ends[1]] - A @ w, rcond=None)[0]; hold = np.r_[0:m, len(z) - m:len(z)]; goal = np.r_[ends[0], ends[1]]
    gr = np.gradient(near, axis=(1, 2)); S = gaussian_filter1d(gaussian_filter1d(see, .7, axis=1), .7, axis=2); gs = np.gradient(S, axis=(1, 2)); U = up.clip(0, 9); gu = np.gradient(U, axis=(1, 2)); idx = np.arange(len(z), dtype=float); v2 = speed(hill, z, lanes)[1:-1, None] ** 2 / DZ ** 2
    d = np.gradient(hill.m.at(np.stack([x, y, z], 1)), axis=0); head = np.unwrap(np.arctan2(d[:, 0], d[:, 2])); turn = gaussian_filter1d(np.gradient(head), 2.) * DZ - np.gradient(np.gradient(x)); turn = np.stack([turn[1:-1], 0 * turn[1:-1]], 1) # the bend's own turning counts, too
    def err(c, soft):
        q = B @ c.reshape(-1, 2); a, b = (q[:, 0] - x) / DX + NX // 2, q[:, 1] - y - H0; c2 = (q[2:] - 2 * q[1:-1] + q[:-2] + turn) * v2; size = np.linalg.norm(c2, axis=1, keepdims=True); much = np.clip(size - 16, 0, None); e = soft * (c2 ** 2).sum() + 4 * (much ** 2).sum(); g = np.zeros_like(q); t = (2 * soft * c2 + 8 * much * c2 / (size + 1e-9)) * v2; g[2:] += t; g[1:-1] -= 2 * t; g[:-2] += t
        ix = np.stack([idx, a, b]); look = lambda f: map_coordinates(f, ix, order=1, mode="nearest")
        m = np.clip(ROOM + .3 - look(near), 0, None) * (1 + push); e += (400 * m ** 2).sum(); g[:, 0] -= 800 * m * (1 + push) * look(gr[0]) / DX; g[:, 1] -= 800 * m * (1 + push) * look(gr[1])
        m = FULL + .12 - look(top); m = np.where(m < .7, np.clip(m, 0, None), 0); e += (60 * m ** 2).sum(); g[:, 0] -= 120 * m * look(gt[0]) / DX; g[:, 1] -= 120 * m * look(gt[1]) # past a branch or an arch if it costs little; deep in a tunnel nothing pushes
        m = np.clip(2.9 - look(U), 0, None); e += (3 * m ** 2).sum(); g[:, 0] -= 6 * m * look(gu[0]) / DX; g[:, 1] -= 6 * m * look(gu[1])
        m = np.clip(.97 - look(S), 0, None); e += (40 * m ** 2).sum(); g[:, 0] -= 80 * m * look(gs[0]) / DX; g[:, 1] -= 80 * m * look(gs[1])
        m = q[:, 1] - y - 5; e += (.04 * m ** 2).sum(); g[:, 1] += .08 * m; m = q[:, 0] - rx; k = np.clip(abs(m) - 7, 0, None); e += (.05 * k ** 2).sum(); g[:, 0] += .1 * k * np.sign(m)
        m = np.clip(-a, 0, None) - np.clip(a - NX + 1, 0, None); e += (50 * m ** 2).sum(); g[:, 0] -= 100 * m / DX; m = np.clip(-b, 0, None) - np.clip(b - NH + 1, 0, None); e += (50 * m ** 2).sum(); g[:, 1] -= 100 * m
        if ends: m = q[hold] - goal; e += (3e3 * m ** 2).sum(); g[hold] += 6e3 * m # joins the other rope without a kink: same places at both ends
        return e, (B.T @ g).ravel()
    for k in (.05, .3, 1.): w = minimize(err, w.ravel(), (soft * k,), jac=True, method="L-BFGS-B", options=dict(maxiter=600, maxfun=900)).x.reshape(-1, 2)
    return B @ w
KEY = 20.
def rope(hill, z, u, main=None):
    """the finished way: smooth curves through a bent place every 20 m, kept by the straight metre s. What the scene gets and what is judged"""
    from scipy.interpolate import CubicSpline
    k = np.linspace(z[0], z[-1], max(4, int(round((z[-1] - z[0]) / KEY))) + 1); p = hill.m.at(np.column_stack([CubicSpline(z, u)(k), k]))
    if main is None: return k, CubicSpline(k, p)
    p[0], p[-1] = main(k[0]), main(k[-1]); return k, CubicSpline(k, p, bc_type=((1, main(k[0], 1)), (1, main(k[-1], 1)))) # leaves and meets the main rope in the same direction
def judge(hill, c, lanes, step=1.):
    """checked anew each metre with the real triangles, not the net. lanes: who is looked at, each only where it is"""
    s = np.arange(c.x[0], c.x[-1], step); p = c(s); near = geo.near(p + [0, MID, 0], *hill.solid.a, 2.8)[0].clip(0, 2.8); up = p[:, 1] - geo.under(p + [0, .1, 0], *hill.snow.a, 0., .2); seen_ = {}
    for k in lanes:
        r = along(hill.rides[k], s + BACK); g = np.isfinite(r[:, 0]); v = np.full(len(s), np.nan); v[g] = seen(p[g] + [0, EYE, 0], hill.m.at(np.column_stack([r[g, 0], r[g, 1] + .9, s[g] + BACK])), *hill.hide.a); seen_[k] = v
    d1, d2 = c(s, 1), c(s, 2); n = np.linalg.norm(d1, axis=1); return s, p, near, up, seen_, np.linalg.norm(np.cross(d1, d2), axis=1) / n ** 3
def runs(mask, s, least=1):
    e = np.flatnonzero(np.diff(np.r_[0, mask.astype(int), 0])); return [(round(s[a]), round(s[min(b, len(s) - 1)])) for a, b in zip(e[::2], e[1::2]) if b - a >= least]
def report(n, h, c, lanes, ways):
    s, p, near, up, sv, bow = judge(h, c, lanes + ways); vis = np.nanmean([sv[k] for k in lanes], 0); a = bow * speed(h, s, lanes) ** 2
    print(f"{n}: {c.x[0]:.0f}-{c.x[-1]:.0f} m, clear {100 * (near >= TIGHT).mean():.2f} % (wanted {100 * (near >= ROOM).mean():.1f}), least {near.min():.2f}; rider seen {100 * np.nanmean(vis):.1f} %; over snow {np.nanmedian(up):.1f} least {np.nanmin(up):.1f}; bends at speed: rms {np.sqrt(np.nanmean(a ** 2)):.2f} 99% {np.nanpercentile(a, 99):.1f} max {np.nanmax(a):.1f} at {s[np.nanargmax(a)]:.0f}", flush=True)
    top = geo.near(p + [0, CAT, 0], *h.solid.a, 2.8)[0]; print(f"   cat tight {100 * (top < FULL).mean():.1f} %", runs(top < FULL, s)); print("   tight", runs(near < TIGHT, s), "  hidden", runs(vis < .5, s, 8), "  hard", runs(a > 5, s), flush=True)
    d2 = c(s, 2); v2 = speed(h, s, lanes) ** 2; print(f"   up and down rms {np.sqrt(np.mean((d2[:, 1] * v2) ** 2)):.2f}, sideways {np.sqrt(np.mean((np.linalg.norm(d2[:, [0, 2]], axis=1) * v2) ** 2)):.2f}; speed {np.sqrt(v2).mean():.0f}, height over the riders {np.median(p[:, 1] - h.m.at(np.column_stack([along(h.rides[lanes[0]], s)[:, :2], s]))[:, 1]):.1f}", flush=True)
    for q in ways: print("   way", q, f"seen {100 * np.nanmean(sv[q]):.0f} %", runs(sv[q] == 0, s, 25), flush=True)
    return dict(s=s, near=near, up=up, bow=bow, a=a, **{"see_" + k: v for k, v in sv.items()})
def mended(h, z, lanes, ends=None, tag="main", main=None):
    """solved, judged with the real triangles, and solved again with more weight wherever it came too near, until it is clear"""
    push = np.zeros(len(z)); best_ = None
    fine = {}
    for turn in range(16):
        u = solve(h, z, lanes, ends, tag=tag, push=push, fine=fine, soft=2. if turn < 5 else .7 if turn < 10 else .4); k, c = rope(h, z, u, main); s, p, near, up, sv, bow = judge(h, c, []); bad = near < TIGHT
        if best_ is None or (bad.sum(), -near.min()) < best_[0]: best_ = (bad.sum(), -near.min()), u, k, c
        if not bad.any(): break
        x, y, gx, gh = kept(h, z, lanes, tag)[:4]
        for i in range(len(z)):
            if i in fine or not (bad & (abs(s - z[i]) < 14)).any(): continue
            f = np.full((NX, NH), 9.)
            for dz in (-2.6, -1.3, 1.3, 2.6):
                zz = np.clip(z[i] + dz, z[0], z[-1]); q = np.stack(np.broadcast_arrays((np.interp(zz, z, x) + gx)[:, None], (np.interp(zz, z, y) + gh)[None], zz), -1).reshape(-1, 3); f = np.minimum(f, h.clear(q + [0, MID, 0]).reshape(NX, NH))
            fine[i] = f
        hit = np.interp(z, s, gaussian_filter1d(bad.astype(float), 8)); push += (3 if turn < 6 else 12) * hit / hit.max()
    return best_[1:]
WAYS = dict(Village=["high", "cuts"], Ember=["ember", "tooth"], City=["office", "street"], Rails=["tunnel", "ledge"], Wave=["wreck", "spray"], Abyss=["east", "west"], Fair=["ghost", "midway"], Dragon=["back", "wing"], Moon=["ridge", "rings"])
def gone(h, s, see, way):
    """from where to where a rider on that way is lost from the rope, and where there the two ways part and meet"""
    r = along(h.rides[way], s); m = np.nanmedian([along(h.rides[q], s)[:, 0] for q in h.few], 0); off = abs(r[:, 0] - m) > 6; out = []
    for a, b in runs(see == 0, s, 20):
        i, j = int(a), min(int(b), len(s) - 1)
        while i > 20 and off[min(i + int(BACK), len(s) - 1)]: i -= 1
        while j < len(s) - 20 and off[min(j + int(BACK), len(s) - 1)]: j += 1
        i = max(i // 4 * 4 - 4, 0); j = min((j // 4 + 8) * 4, int(s[-1]) // 4 * 4 - 4)
        if out and i < out[-1][1] + 30: out[-1] = (out[-1][0], max(j, out[-1][1]))
        else: out.append((i, j))
    return out
if __name__ == "__main__":
    import pickle
    for n in sys.argv[1:] or MAPS:
        h = Hill(n); z = np.arange(0, h.end - 2, DZ); u, k, c = mended(h, z, h.few); r = report(n, h, c, h.main, WAYS[n]); ropes = [dict(name="main", x=c.x, c=c.c)]
        for w in WAYS[n]:
            see = r["see_" + w].copy()
            for a, b in gone(h, r["s"], r["see_" + w], w):
                zz = z[(z >= a) & (z <= b)]; i = np.searchsorted(z, zz[0]); j = np.searchsorted(z, zz[-1]) + 1
                if len(zz) < 14: continue
                u2, k2, c2 = mended(h, zz, [w], (u[i:i + 3], u[j - 3:j]), f"{w}_{zz[0]:.0f}_{zz[-1]:.0f}", c); s, p, near, up, sv, bow = judge(h, c2, [w]); acc = bow * speed(h, s, h.few) ** 2
                print(f"   side rope {w} {zz[0]:.0f}-{zz[-1]:.0f}: clear {100 * (near >= TIGHT).mean():.1f} % least {near.min():.2f} {runs(near < TIGHT, s)}, seen {100 * np.nanmean(sv[w]):.0f} % {runs(sv[w] == 0, s, 15)}, bends max {acc.max():.0f}", flush=True)
                on = (r["s"] >= zz[0]) & (r["s"] < zz[-1]); see[on] = np.interp(r["s"][on], s, np.nan_to_num(sv[w], nan=1)) > .5; zs = np.arange(zz[0], min(zz[-1] + 41, h.end), 12.); ln = lambda ks: h.m.at(np.column_stack([np.nanmedian([along(h.rides[k], zs)[:, :2] for k in ks], 0), zs])); ss = np.arange(c2.x[0], c2.x[-1], .5); apart = np.linalg.norm(c2(ss) - c(ss), axis=1) > .6; ropes.append(dict(name=w, x=c2.x, c=c2.c, zs=zs, way=ln([w]), line=ln(h.few), until=float(ss[apart.argmax()])))
            print(f"   {w} with its ropes: seen {100 * np.nanmean(see):.0f} %", runs(see == 0, r["s"], 20), flush=True)
        pickle.dump(dict(ropes=ropes, report=r, u=u, z=z), open(OUT + n + "_ropes.pkl", "wb"))
