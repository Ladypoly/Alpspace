"""What the spectators' sleigh must keep clear of on a mountain, and what hides a rider from it. All in the mountain's own bent metres.
Seen meshes (output/solid/data, 31 Dec), the newest colliders (output/solid/final) and the whole way of everything that moves: trains along their rails, the helicopters' lanes."""
import json, sys, os
import numpy as np
from numba import njit, prange, set_num_threads
R = 'R:/UNITY/Altspace/Alpspace/'; sys.path[:0] = [R + 'output/solid', R + 'tools']
import geo
set_num_threads(4)
OUT = 'E:/ClaudeWork/alpspace_watch/'; MAPS = "Village Ember City Rails Wave Abyss Fair Dragon Moon".split()
FAR = {"Dome", "Backdrop", "Land", "Skyline", "Peak", "Glows", "Glow", "Air", "Dust", "Embers", "Steam", "Shafts", "Mist", "Bulbs", "Look"}
WIDE = 75.

def boxes(a, b, half, lo, hi):
    """a box along each stretch a-b: half wide, from lo to hi over it"""
    out = []
    for p, q in zip(a, b):
        d = q - p; d[1] = 0; n = np.linalg.norm(d); s = np.array([d[2], 0, -d[0]]) / max(n, 1e-6) * half; c = [p + s + [0, lo, 0], p - s + [0, lo, 0], p - s + [0, hi, 0], p + s + [0, hi, 0]]; e = [x + (q - p) for x in c]; e = [np.array([x[0], x[1] + 0, x[2]]) for x in e]
        for i in range(4): j = (i + 1) % 4; out += [[c[i], c[j], e[j]], [c[i], e[j], e[i]]]
    return np.array(out)
def moving(m):
    out = []
    if m.name == "Rails":
        for q in json.load(open(R + 'Assets/Alpspace/Rails/trains.json')):
            p = np.array(q["pts"], float); k = np.linalg.norm(np.diff(p, axis=0), axis=1); s = np.r_[0, np.cumsum(k)]; u = np.linspace(0, s[-1], int(s[-1] / 5) + 2); p = m.at(np.stack([np.interp(u, s, p[:, i]) for i in range(3)], 1)); out.append(boxes(p[:-1], p[1:], 1.8, *((-4.6, .8) if q["kind"] == "cars" else (-.2, 5.))))
    for o in m.rows:
        if o["as"] == "seen" and "v" in o and o.get("_Travel", 0) and o["path"].split("/")[0] == "Movers":
            v = m.tri(o)[0]; c = v.mean(0); w = v - c; ax = np.linalg.svd(w[:: max(1, len(w) // 2000)], full_matrices=False)[2][0]; ax[1] = 0; ax /= np.linalg.norm(ax); reach = 330. if "Heli" in o["path"] else 60.
            if "Heli" in o["path"]: ax = None
            if ax is None: continue  # flies a lane of its own, looked at apart (heli)
            h = abs(w[:, 1]).max(); side = abs(w @ np.array([ax[2], 0, -ax[0]])).max(); out.append(boxes(np.array([c - ax * reach]), np.array([c + ax * reach]), side, -h, h))
    return np.concatenate(out) if out else np.zeros((0, 3, 3))
def field(name):
    f = OUT + name + '_field.npz'; m = geo.Map(name)
    if os.path.exists(f): z = np.load(f); return m, z["block"], z["hide"], z["snow"]
    other, snow, ground, n = [], [], [], m.course["finish"]
    def keep(T):
        if not len(T): return T
        s = m.back(T.mean(1)); big = np.ptp(T, axis=1).max(1) > 60; x = np.interp(s[:, 2], m.line[:, 2], m.line[:, 0]); return T[big | ((abs(s[:, 0] - x) < WIDE) & (s[:, 2] > -60) & (s[:, 2] < n + 200))]
    for o in m.rows:
        top = o["path"].split("/")[0]
        if "v" not in o or not o["nt"] or not o["on"] or top in FAR: continue
        if o["as"] == "seen":
            if o.get("lod", 0) > 0 or o["queue"] > 2450 or top in ("Trains", "Movers") and o.get("_Travel", 0): continue
            v, t = m.tri(o); T = v[t]; (snow if top == "Terrain" else other).append(T)
        elif o["layer"] != 7 and not o["trigger"] and o["path"].split("/")[-1].startswith("Terrain"): v, t = m.tri(o); ground.append(v[t])
    join = lambda q: (lambda T: T[np.isfinite(T).all((1, 2))])(keep(np.concatenate(q))) if q else np.zeros((0, 3, 3)) # all at once: the way back from bent to straight is quick only for many
    other, seen_, ground = join(other), join(snow), join(ground); T = join([np.load(R + f'output/solid/final/{name}.npz')["T"].astype(float)])
    b, h, s = [np.concatenate(q).astype(np.float32) for q in ((other, seen_, ground, T, moving(m)), (other, seen_), (seen_, ground))]; np.savez(f, block=b, hide=h, snow=s); return m, b, h, s

@njit(parallel=True, cache=True)
def seen(A, B, T, cell, x0, z0, nx, nz, start, items):
    """is nothing between A and B"""
    out = np.ones(len(A), np.bool_)
    for i in prange(len(A)):
        ox, oy, oz = A[i]; dx, dy, dz = B[i, 0] - ox, B[i, 1] - oy, B[i, 2] - oz; n = int(max(abs(dx), abs(dz)) / (cell * .5)) + 1; last = -1; lo, hi = min(oy, oy + dy), max(oy, oy + dy)
        for k in range(n + 1):
            x, z = ox + dx * k / n, oz + dz * k / n
            if x < x0 or z < z0: continue
            a, b = int((x - x0) / cell), int((z - z0) / cell)
            if a >= nx or b >= nz: continue
            c = b * nx + a
            if c == last: continue
            last = c; hit = False
            for j in range(start[c], start[c + 1]):
                t = T[items[j]]
                if min(t[0, 1], t[1, 1], t[2, 1]) > hi or max(t[0, 1], t[1, 1], t[2, 1]) < lo: continue
                e0, e1, e2 = t[1, 0] - t[0, 0], t[1, 1] - t[0, 1], t[1, 2] - t[0, 2]; f0, f1, f2 = t[2, 0] - t[0, 0], t[2, 1] - t[0, 1], t[2, 2] - t[0, 2]
                p0, p1, p2 = dy * f2 - dz * f1, dz * f0 - dx * f2, dx * f1 - dy * f0; det = e0 * p0 + e1 * p1 + e2 * p2
                if abs(det) < 1e-12: continue
                s0, s1, s2 = ox - t[0, 0], oy - t[0, 1], oz - t[0, 2]; u = (s0 * p0 + s1 * p1 + s2 * p2) / det
                if u < 0 or u > 1: continue
                q0, q1, q2 = s1 * e2 - s2 * e1, s2 * e0 - s0 * e2, s0 * e1 - s1 * e0; v = (dx * q0 + dy * q1 + dz * q2) / det
                if v < 0 or u + v > 1: continue
                w = (f0 * q0 + f1 * q1 + f2 * q2) / det
                if 1e-4 < w < .995: hit = True; break
            if hit: out[i] = False; break
    return out
def rides(name):
    """every ride of the test riders on this mountain with the newest colliders: lane -> [t, x y z straight, speed, state, x y z bent]"""
    import glob; out = {}
    for f in sorted(glob.glob(R + f'output/solid/rides/after/{name}/*.csv')):
        a = np.array([[float(x) for x in l.split(',')] for l in open(f).read().split('\n') if l]); out[os.path.basename(f)[:-4]] = a[:, [0, 1, 2, 3, 4, 5, 9, 10, 11]]
    return out
if __name__ == "__main__":
    import time
    for n in sys.argv[1:] or MAPS:
        t = time.time(); m, b, h, s = field(n); r = rides(n); print(n, len(b), len(h), len(s), 'rides', {k: (round(v[-1, 0]), round(v[-1, 3])) for k, v in r.items()}, round(time.time() - t), 's', flush=True)
