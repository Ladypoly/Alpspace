"""Sculpts the mountain's rock and ice as solid volumes: layered cliffs, towers, boulders and ice arches, with snow lying on every ledge.

python tools/crag_sculpt.py [name ...]   writes output/crag/<name>.npz: verts, faces, snow (0 rock or ice, 1 snow)
Axes: x along the cliff, y up, z out towards the slope. y = 0 is where the snow meets it; everything reaches deeper.
"""
import sys
from pathlib import Path

import numpy as np
from numba import njit, prange
from scipy import ndimage as nd
from skimage.measure import marching_cubes

OUT = Path(__file__).resolve().parent.parent / "output/crag"
OUT.mkdir(parents=True, exist_ok=True)


@njit(cache=True)
def h3(a, b, c, s):
    n = (a * 374761393 + b * 668265263 + c * 1274126177 + s * 974634777) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1103515245) & 0xFFFFFFFF
    n = ((n ^ (n >> 16)) * 2654435761) & 0xFFFFFFFF
    return ((n ^ (n >> 15)) & 0xFFFFFF) / 16777215.0


@njit(cache=True)
def vn(x, y, z, s):
    a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    u, v, w = x - a, y - b, z - c
    u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w)
    r = 0.0
    for i in range(2):
        for j in range(2):
            for k in range(2):
                r += h3(a + i, b + j, c + k, s) * (u if i else 1 - u) * (v if j else 1 - v) * (w if k else 1 - w)
    return r * 2 - 1


@njit(cache=True)
def fbm(x, y, z, s, o):
    r, a = 0.0, .5
    for i in range(o):
        r += a * vn(x, y, z, s + i * 17)
        x, y, z, a = x * 2.03, y * 2.03, z * 2.03, a * .5
    return r


@njit(cache=True)
def blocks(x, y, z, sx, sy, sz, seed):
    """Rock split into uneven blocks: how far this one stands back, and how near its closest crack is."""
    x, y, z = x / sx, y / sy, z / sz
    a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z))
    d1, d2, w = 9.0, 9.0, 0.0
    for i in range(-1, 2):
        for j in range(-1, 2):
            for k in range(-1, 2):
                p, q, r = a + i, b + j, c + k
                ux = p + .1 + .8 * h3(p, q, r, seed) - x
                uy = q + .1 + .8 * h3(p, q, r, seed + 1) - y
                uz = r + .1 + .8 * h3(p, q, r, seed + 2) - z
                d = abs(ux) * .45 + abs(uy) * .45 + abs(uz) * .45 + .55 * np.sqrt(ux * ux + uy * uy + uz * uz)  # half square, half round: broken stone, not cells
                if d < d1:
                    d1, d2, w = d, d1, h3(p, q, r, seed + 3)
                elif d < d2:
                    d2 = d
    return w, (d2 - d1) * .5 * min(sx, sy, sz)


@njit(parallel=True, cache=True)
def cliff(xs, ys, zs, L, H, D, seed, dip, top):
    out = np.empty((len(xs), len(ys), len(zs)), np.float32)
    for i in prange(len(xs)):
        x = xs[i]
        e = abs(x) / (L / 2)
        prof = max(0.0, 1 - e ** 3.2)
        sky = H * (.30 + .70 * prof ** .7) * (1 + .30 * vn(x * .16, 3.3, 0, seed)) + 1.1 * (h3(int(np.floor(x / 2.7 + 50)), 1, 1, seed) - .5) * 2
        for j in range(len(ys)):
            y = ys[j]
            for k in range(len(zs)):
                z = zs[k]
                wx = x + 1.1 * fbm(x * .22, y * .22, z * .22, seed + 5, 3)
                wy = y + x * dip + 1.0 * fbm(x * .2, y * .2, z * .2, seed + 6, 3)
                b1, j1 = blocks(wx + .25 * wy, wy, z, 2.9, 6.8, 4.6, seed)
                b2, j2 = blocks(wx + .2 * wy, wy, z, 1.25, 2.1, 1.5, seed + 40)
                bed = wy / 4.6 + .9 * vn(x * .09, wy * .08, 1, seed + 8)
                fl = np.floor(bed)
                keep = min(max(.10 + 1.5 * vn(x * .15, fl * 3.1, 2, seed + 12), 0.0), 1.0)  # a ledge runs a few metres, then dies out
                step = (h3(int(fl), 2, 2, seed) * 1.6 + 2.1 * (bed - fl) * (bed - fl)) * keep  # each bed hangs out over the one below
                rib = abs(vn(wx * .24, y * .03, 0, seed + 2))
                front = D * .42 * prof ** .5 - 2.2 + 3.4 * rib - 3.6 * max(y, 0) / H - 3.0 * e ** 4 + step
                front -= b1 * 2.0 + b2 * .5
                front -= .50 * np.exp(-j1 * j1 / .02) + .22 * np.exp(-j2 * j2 / .006)
                front += .42 * fbm(wx * .7, y * .9, z * .7, seed + 21, 5)
                a = z - front
                t = y - sky - max(-z, 0) * top + .35 * b1 + .25 * fbm(x * .5, 0, z * .5, seed + 31, 3)
                d = max(a * .8, t * .8)
                out[i, j, k] = max(d, abs(x) - L / 2, -z - D)
    return out


@njit(parallel=True, cache=True)
def tower(xs, ys, zs, R, H, seed, taper, split):
    out = np.empty((len(xs), len(ys), len(zs)), np.float32)
    cx = np.array([(h3(q, 1, 2, seed) - .5) * R * split for q in range(5)])
    cz = np.array([(h3(q, 5, 3, seed) - .5) * R * split for q in range(5)])
    ch = np.array([1.0 if q == 0 else .42 + .5 * h3(q, 8, 3, seed) for q in range(5)])
    cr = np.array([.74 if q == 0 else .42 + .3 * h3(q, 9, 6, seed) for q in range(5)])
    cx[0], cz[0] = 0, 0
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):
                x, y, z = xs[i], ys[j], zs[k]
                best = 1e3
                wx, wz = x + .7 * vn(x * .25, y * .2, z * .25, seed + 3), z + .7 * vn(x * .25, y * .2, z * .25, seed + 4)
                for q in range(5):
                    ax, az = wx - cx[q], wz - cz[q]
                    r = np.sqrt(ax * ax + az * az)
                    th = np.arctan2(az, ax)
                    hq = H * ch[q]
                    rr = R * cr[q] * (1 - taper * max(y, 0) / hq)
                    yy = y + .10 * x + .8 * fbm(x * .2, y * .2, z * .2, seed + 5, 2)
                    b1, j1 = blocks(wx + .25 * yy, yy, wz, 2.5, 6.2, 2.5, seed)
                    b2, j2 = blocks(wx, yy, wz, 1.15, 1.9, 1.15, seed + 3)
                    bed = yy / 4.0
                    bed += .5 * vn(x * .2, yy * .1, z * .2, seed + 8)
                    rr += 1.1 * (bed - np.floor(bed)) ** 2 * min(max(.12 + 1.6 * vn(x * .2, bed, z * .2, seed + 12), 0.0), 1.0) + .5 * h3(int(np.floor(bed)), 2, 2, seed)
                    rr -= b1 * 1.2 + b2 * .45 + .45 * np.exp(-j1 * j1 / .02) + .20 * np.exp(-j2 * j2 / .006)
                    d = max((r - rr) * .8, (y - hq + .9 * h3(int(np.floor(x / 1.7 + 30)), q, int(np.floor(z / 1.7 + 30)), seed) + (ax * .35 + az * .2)) * .8)
                    best = min(best, d)
                out[i, j, k] = best + .26 * fbm(x * .9, y * .9, z * .9, seed + 21, 4)
    return out


@njit(parallel=True, cache=True)
def boulder(xs, ys, zs, n, off, seed):
    out = np.empty((len(xs), len(ys), len(zs)), np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):
                x, y, z = xs[i], ys[j], zs[k]
                d = -1e3
                for q in range(len(off)):
                    d = max(d, n[q, 0] * x + n[q, 1] * y + n[q, 2] * z - off[q])
                yy = y + .2 * x + .3 * vn(x * .5, y * .5, z * .5, seed)
                b, jn = blocks(x, yy, z, 1.3, .9, 1.3, seed)
                out[i, j, k] = d + .22 * b + .13 * np.exp(-jn * jn / .005) + .16 * fbm(x * 1.2, y * 1.2, z * 1.2, seed + 2, 4)
    return out


@njit(parallel=True, cache=True)
def arch(xs, ys, zs, P, rad, seed, rocky, wide):
    """A thick bow along the points P. Ice: flowing ridges run down it. Rock: beds and joints."""
    out = np.empty((len(xs), len(ys), len(zs)), np.float32)
    for i in prange(len(xs)):
        for j in range(len(ys)):
            for k in range(len(zs)):
                x, y, z = xs[i], ys[j], zs[k]
                best = 1e9
                for q in range(len(P) - 1):
                    ax, ay, az = P[q]
                    bx, by, bz = P[q + 1, 0] - ax, P[q + 1, 1] - ay, P[q + 1, 2] - az
                    t = ((x - ax) * bx + (y - ay) * by + (z - az) * bz) / (bx * bx + by * by + bz * bz)
                    t = min(max(t, 0.0), 1.0)
                    dx, dy, dz = x - ax - bx * t, y - ay - by * t, z - az - bz * t
                    r = rad[q] + (rad[q + 1] - rad[q]) * t
                    dd = np.sqrt(dx * dx + dy * dy + (dz * wide) ** 2) - r
                    if dd < best:
                        best = dd
                if rocky:
                    yy = y + .12 * x + .7 * fbm(x * .2, y * .2, z * .2, seed + 5, 2)
                    b1, j1 = blocks(x, yy, z, 3.0, 3.4, 3.0, seed)
                    b2, j2 = blocks(x, yy, z, 1.4, 1.0, 1.4, seed + 3)
                    best = best * .85 + b1 * 1.1 + b2 * .4 - .5 + .42 * np.exp(-j1 * j1 / .02) + .16 * np.exp(-j2 * j2 / .006) + .28 * fbm(x * .8, y * .8, z * .8, seed + 21, 4)
                else:
                    flow = 1 - abs(vn(x * .42 + .25 * y, y * .10, z * .55, seed + 4))  # frozen runs of water, smooth as glass
                    best = best * .85 - .42 * (flow * flow - .4) + .55 * vn(x * .15, y * .15, z * .15, seed + 11) + .05 * fbm(x * 1.1, y * .5, z * 1.1, seed + 13, 2)
                out[i, j, k] = best
    return out


def grid(x, y, z, h):
    return tuple(np.arange(a, b + h, h) for a, b in (x, y, z))


def finish(name, d, ax, h, deep, soft, bank=None, hold=.34):
    """Lays snow on everything that faces up, rounds it off, and meshes the lot."""
    d = d.astype(np.float32)
    core = d < -hold  # narrow steps are too small to hold snow
    n = max(1, int(round((deep + hold) / h / 2))) * 2
    pile = nd.maximum_filter1d(core.astype(np.float32), n + 1, axis=1, origin=n // 2)
    up = int(3.5 / h)  # snow falls from above: under an overhang or down in a crack there is none
    roof = nd.maximum_filter1d((d < -.05).astype(np.float32), 2 * (up // 2) + 1, axis=1, origin=-(up // 2))
    roof = np.roll(roof, -(n + 2), 1)
    pile = np.maximum(nd.gaussian_filter(np.where(roof > 0, core, pile).astype(np.float32), soft / h) - 0, 0)
    snow = (.47 - pile) * soft * 2.4
    if bank is not None:
        snow = np.minimum(snow, bank)
    f = np.minimum(d, snow)
    f[0], f[-1] = np.maximum(f[0], .05), np.maximum(f[-1], .05)
    f[:, :, 0], f[:, :, -1] = np.maximum(f[:, :, 0], .05), np.maximum(f[:, :, -1], .05)
    f[:, 0], f[:, -1] = np.maximum(f[:, 0], .05), np.maximum(f[:, -1], .05)
    lab, m = nd.label(f < 0)
    if m > 1:  # crumbs floating in the air go
        big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
        f = np.where((lab > 0) & (lab != big), .05, f)
    lab, m = nd.label(f > 0)
    if m > 1:  # and no hollows inside
        big = np.argmax(np.bincount(lab.ravel())[1:]) + 1
        f = np.where((lab > 0) & (lab != big), -.05, f)
    v, t, _, _ = marching_cubes(f, 0)
    c = v.T
    is_snow = nd.map_coordinates(d - snow, c, order=1, mode="nearest")
    pos = np.stack([ax[i][0] + v[:, i] * h for i in range(3)], 1)
    g = np.stack(np.gradient(f, h), 0)
    no = np.stack([nd.map_coordinates(g[i], c, order=1, mode="nearest") for i in range(3)], 1)
    fn = np.cross(pos[t[:, 1]] - pos[t[:, 0]], pos[t[:, 2]] - pos[t[:, 0]])
    if np.mean(np.einsum("ij,ij->i", fn, no[t[:, 0]])) < 0:
        t = t[:, ::-1]
    # the plain shape the game mesh is cut from: cracks closed, so nothing tunnels through it
    q = max(1, int(round(.22 / h)))
    calm = nd.gaussian_filter(np.pad(f, 2, constant_values=.4), .30 / h)[::q, ::q, ::q]
    lv, lf, _, _ = marching_cubes(calm, -.03)
    lpos = np.stack([ax[i][0] + (lv[:, i] * q - 2) * h for i in range(3)], 1).astype(np.float32)
    ln = np.cross(lpos[lf[:, 1]] - lpos[lf[:, 0]], lpos[lf[:, 2]] - lpos[lf[:, 0]])
    if np.einsum("ij,ij->i", ln, lpos[lf[:, 0]] - lpos.mean(0)).sum() * np.einsum("ij,ij->i", np.cross(pos[t[:, 1]] - pos[t[:, 0]], pos[t[:, 2]] - pos[t[:, 0]]), pos[t[:, 0]] - pos.mean(0)).sum() < 0:
        lf = lf[:, ::-1]
    np.savez(OUT / f"{name}.npz", lv=lpos, lf=lf.astype(np.int32), v=pos.astype(np.float32), f=t.astype(np.int32), snow=np.clip(is_snow / .10 + .5, 0, 1).astype(np.float32))
    print(name, len(t), "faces", pos.min(0).round(1), pos.max(0).round(1), "snow", round(float((is_snow > 0).mean()), 2), flush=True)


def bow(S, H, feet, thin, seed, lean):
    t = np.linspace(-.10, 1.10, 41)
    r = np.random.default_rng(seed)
    a = np.clip(t, -.1, 1.1) * np.pi
    P = np.stack([-np.cos(a) * S * (1 + .04 * np.sin(t * 7)), np.sin(a) * H - (np.abs(t - .5) > .5) * 1.0, lean * np.sin(t * np.pi) + 1.2 * np.sin(t * 6 + seed)], 1)
    foot = np.clip(1 - np.minimum(t, 1 - t) / .24, 0, 1.4)
    rad = thin + feet * foot ** 1.6 + .35 * np.sin(t * 17 + seed) + .25 * r.normal(size=len(t))
    return P, np.convolve(np.pad(rad, 2, "edge"), np.ones(5) / 5, "valid")


def banks(ax, feet, h0):
    """Snow drifted up round the feet, so ice and slope are one form."""
    X, Y, Z = np.meshgrid(*ax, indexing="ij", sparse=True)
    d = 1e3
    for x, z, r, hh in feet:
        q = np.sqrt((X - x) ** 2 + ((Z - z) * .85) ** 2) / r
        d = np.minimum(d, (Y - (hh + 5) * np.exp(-q * q * 1.1) + 5 + h0) * .5)
    return d.astype(np.float32)


def make(name):
    if name.startswith("cliff"):
        L, H, D, seed, dip, top = dict(cliff_a=(30, 13, 9, 4, .10, .30), cliff_b=(22, 18, 9, 23, -.13, .35), cliff_c=(26, 7, 7, 37, .06, .30))[name]
        h = .10
        ax = grid((-L / 2 - .3, L / 2 + .3), (-4, H * 1.5 + 3), (-D - .3, D * .42 + 3), h)
        finish(name, cliff(*ax, L, H, D, seed, dip, top), ax, h, .62, .20)
    elif name in ("tower", "spire"):
        R, H, seed, taper, split = dict(tower=(6.0, 16, 3, .30, 1.25), spire=(4.4, 21, 9, .55, 1.3))[name]
        h = .10
        ax = grid((-R * 1.7, R * 1.7), (-4, H + 2.5), (-R * 1.7, R * 1.7), h)
        finish(name, tower(*ax, R, H, seed, taper, split), ax, h, .60, .20)
    elif name.startswith("boulder"):
        seed = dict(boulder_a=5, boulder_b=12)[name]
        r = np.random.default_rng(seed)
        n = r.normal(size=(15, 3)) * [1, .8, 1]
        n /= np.linalg.norm(n, axis=1, keepdims=True)
        h = .05
        ax = grid((-3.4, 3.4), (-1.6, 3.4), (-3.4, 3.4), h)
        finish(name, boulder(*ax, n, r.uniform(1.7, 2.5, 15) * (1 - .25 * np.abs(n[:, 1])), seed), ax, h, .42, .16)
    else:
        S, H, feet, thin, seed, lean, rocky = dict(ice_a=(21, 16, 2.8, 1.9, 3, 2.0, False), ice_b=(21, 18, 3.2, 1.7, 8, -2.0, False), rock_arch=(18.5, 15, 3.0, 2.9, 6, 1.5, True))[name]
        h = .12
        w = 8.5 if rocky else 10.5
        ax = grid((-S - 8.5, S + 8.5), (-4, H + 5.5), (-w, w), h)
        P, rad = bow(S, H, feet, thin, seed, lean)
        d = arch(*ax, P, rad, seed, rocky, .8 if rocky else .42)
        finish(name, d, ax, h, 1.0, .30, banks(ax, [(-S - 1, P[4, 2], 5.6, 4.2), (S + 1, P[-5, 2], 5.6, 4.6)], .5))


NAMES = ["cliff_a", "cliff_b", "cliff_c", "tower", "spire", "boulder_a", "boulder_b", "ice_a", "ice_b", "rock_arch"]
if __name__ == "__main__":
    for q in sys.argv[1:] or NAMES:
        make(q)
