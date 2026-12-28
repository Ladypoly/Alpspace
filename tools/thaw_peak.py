"""First Thaw: the great peak behind the hut as a piece of its own. The rings of the ground are 8 to 16 m coarse where it stands; this is worked out at half a metre: a horn with sharp
ridges, buttresses, leaning beds of rock with snow on them, gullies full of snow, a hanging glacier and a frozen fall under it. Light, shade and snow go into one picture.
A sheet round the hut: across = direction from the hut, up = the way along the ground, more of it where the hut looks at it squarely. Where trees stand it is the ground itself.
python tools/thaw_peak.py [quick]  ->  output/first_thaw/peak.npz, ThawPeak.png; then bash tools/hub_run.sh thaw_peak_mesh.py  ->  bin/peak.bin"""
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_thaw as ft
from first_thaw import OUT, ROOT, noise, smooth
from numba import njit, prange
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates

QUICK = "quick" in sys.argv
W, H = (1024, 1024) if QUICK else (2048, 2048)
TURN = math.radians(84)  # to either side of straight back
R0, R1 = 47.0, 690.0
SUN = ft.SUN
TOP = np.array([-58.0, -452.0])
t0 = time.time()
say = lambda *a: print("%.0fs" % (time.time() - t0), *a, flush=True)


# ---- noise in three directions ---------------------------------------------
@njit(cache=True)
def _n3(x, y, z, seed):
    ix, iy, iz = math.floor(x), math.floor(y), math.floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    ix, iy, iz = int(ix), int(iy), int(iz)
    u, v, w = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    s = 0.0
    for a in range(2):
        for b in range(2):
            for c in range(2):
                h = ((ix + a) * 374761393 + (iy + b) * 668265263 + (iz + c) * 1440662683 + seed * 1274126177) & 0xFFFFFFFF
                h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
                h ^= h >> 16
                g = ((h & 1023) / 511.5 - 1) * (fx - a) + (((h >> 10) & 1023) / 511.5 - 1) * (fy - b) + (((h >> 20) & 1023) / 511.5 - 1) * (fz - c)
                s += g * (u if a else 1 - u) * (v if b else 1 - v) * (w if c else 1 - w)
    return s * 1.6


@njit(cache=True, parallel=True)
def _f3(p, seed, octaves, ridged):
    out = np.empty(len(p), np.float32)
    for i in prange(len(p)):
        a, f, s, t, w = 1.0, 1.0, 0.0, 0.0, 1.0
        for o in range(octaves):
            n = _n3(p[i, 0] * f + o * 7.7, p[i, 1] * f, p[i, 2] * f - o * 3.1, seed + o * 13)
            if ridged:
                n = max(0.0, 1 - abs(n) * 1.5)
                n = n * n * w
                w = min(1.0, n * 1.8)
            s += a * n
            t += a
            a *= .5
            f *= 2.07
        out[i] = s / t
    return out


@njit(cache=True, parallel=True)
def _blocks(p, seed):
    """Broken rock in three directions: how far each block stands out, and how near its edge is."""
    out = np.empty((len(p), 2), np.float32)
    for i in prange(len(p)):
        a, b, c = math.floor(p[i, 0]), math.floor(p[i, 1]), math.floor(p[i, 2])
        d1, d2, val = 1e9, 1e9, 0.0
        for x in range(int(a) - 1, int(a) + 2):
            for y in range(int(b) - 1, int(b) + 2):
                for z in range(int(c) - 1, int(c) + 2):
                    h = (x * 374761393 + y * 668265263 + z * 1440662683 + seed * 1274126177) & 0xFFFFFFFF
                    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
                    h ^= h >> 16
                    dx, dy, dz = p[i, 0] - x - (h & 255) / 255, p[i, 1] - y - ((h >> 8) & 255) / 255, p[i, 2] - z - ((h >> 16) & 255) / 255
                    d = dx * dx + dy * dy + dz * dz
                    if d < d1:
                        d2, d1, val = d1, d, ((h >> 24) & 255) / 127.5 - 1 + .9 * dx - .7 * dz
                    elif d < d2:
                        d2 = d
        out[i, 0], out[i, 1] = val, math.sqrt(d2) - math.sqrt(d1)
    return out


def n3(P, size, seed, octaves=1, ridged=False):
    return _f3((P.reshape(-1, 3) / np.asarray(size, float)).astype(np.float64), seed, octaves, ridged).reshape(P.shape[:2])


# ---- the shape in the large ---------------------------------------------------
def horn(X, Z):
    """A pyramid with four faces that hollow towards the top, one ridge towards the hut and a little to its left, and two rows of needles beside it."""
    wx, wz = X + 16 * noise(X, Z, 150, 801, 2), Z + 16 * noise(X, Z, 150, 802, 2)
    x, z = wx - TOP[0], wz - TOP[1]
    face = np.full(X.shape, -1e9)
    for deg, wide in ((24, 330), (-66, 300), (112, 300), (200, 250)):  # where each face looks: 0 = to the hut (+z), 90 = +x
        a = math.radians(deg)
        face = np.maximum(face, (x * math.sin(a) + z * math.cos(a)) / wide)
    r = np.hypot(x, z)
    t = np.clip(face * .86 + r / 330 * .14, 0, 1.6)
    y = 705 * (1 - np.clip(t, 0, 1)) ** 1.22 - 260 * np.clip(t - 1, 0, None)
    y += 26 * np.exp(-(r / 26) ** 2)  # the last tooth
    # needles: along a crest that runs off to either side, high and low by turns
    for x0, z0, x1, z1, high, seed in ((60, -470, 330, -452, 455, 811), (-190, -490, -420, -470, 430, 812)):
        ux, uz = x1 - x0, z1 - z0
        l = math.hypot(ux, uz)
        k = np.clip(((wx - x0) * ux + (wz - z0) * uz) / l / l, 0, 1)
        d = np.hypot(wx - x0 - k * ux, wz - z0 - k * uz)
        tooth = np.abs(((k * l / 62 + .3 * np.sin(k * 9 + seed)) % 1) * 2 - 1)
        crest = high * (1 - .34 * k) - 78 * tooth ** .8 - 34 * noise(k * l, 0 * k, 38, seed, 2)
        y = np.maximum(y, crest - d * 1.55 - 40 * (1 - np.exp(-d / 26)))
    return y


def main():
    g = ft.load()
    h0 = g["h"].astype(float)
    trees = np.fromfile(OUT / "bin/hutlist.bin", np.float32, offset=8).reshape(-1, np.fromfile(OUT / "bin/hutlist.bin", np.int32, 2)[1])
    ti = np.zeros_like(h0)
    np.add.at(ti, (np.clip(((trees[:, 2] - ft.Z0) / 4).round().astype(int), 0, h0.shape[0] - 1), np.clip(((trees[:, 0] - ft.X0) / 4).round().astype(int), 0, h0.shape[1] - 1)), 1)
    wood = np.clip(gaussian_filter(ti, 1.6) * 34, 0, 1)
    woods = np.clip(gaussian_filter(ti, 4) * 60, 0, 1)
    look = lambda a, x, z, order=1: map_coordinates(a, [(z - ft.Z0) / 4, (x - ft.X0) / 4], order=order, mode="nearest")
    X, Z = g["X"], g["Z"]
    # the horn takes over above the trees
    hr = horn(X, Z)
    k = smooth(120, 235, np.maximum(hr, h0)) * (1 - woods) * smooth(110, 190, np.hypot(X, Z))
    k = gaussian_filter(k, 2.5) * (1 - wood)
    low = np.minimum(h0, 215 + .25 * np.clip(h0 - 215, 0, None))  # the old round top goes
    big = h0 * (1 - k) + np.maximum(hr, low) * k
    say("large shape, top", big.max().round())

    # ---- the sheet: for every direction the way along the ground
    th = np.linspace(-TURN, TURN, W)
    r = np.arange(R0, R1, .75)
    T, R = np.meshgrid(th, r)
    y = look(big, R * np.sin(T), -R * np.cos(T), 3)
    y = gaussian_filter1d(y, 3, axis=0)
    dy = np.gradient(y, .75, axis=0)
    up = (y - 3) / R
    facing = (dy - up) / np.sqrt(1 + dy ** 2) / np.sqrt(1 + up ** 2)
    ds = np.sqrt(1 + dy ** 2) * np.clip(facing * 1.25 + .16, .13, 1) * (1 + 60 / R)
    ds = gaussian_filter(ds, (10, W / 40))
    s = np.cumsum(ds, 0)
    s = (s - s[0]) / (s[-1] - s[0])
    RR = np.empty((H, W))
    q = np.linspace(0, 1, H)
    for j in range(W):
        RR[:, j] = np.interp(q, s[:, j], r)
    T = np.broadcast_to(th, (H, W))
    x, z = RR * np.sin(T), -RR * np.cos(T)
    P = np.dstack([x, look(big, x, z, 3), z])
    P[..., 1] = gaussian_filter(P[..., 1], H / 700)

    def normals(P):
        a, b = np.gradient(P, axis=1), np.gradient(P, axis=0)
        n = np.cross(a, b)
        n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-9
        return n * np.sign(n[..., 1:2].mean())

    N = normals(np.dstack([gaussian_filter(P[..., c], H / 170) for c in range(3)]))
    slope = np.degrees(np.arccos(np.clip(N[..., 1], -1, 1)))
    edge = smooth(R0, R0 + 26, RR) * smooth(0, .07, 1 - np.abs(T) / TURN)
    free = 1 - np.clip(look(wood, x, z) * 1.2, 0, 1)
    stone = smooth(36, 48, slope + 7 * n3(P, 60, 5, 2))  # where rock shows; between trees it is only drawn, not pushed out
    rocky = stone * edge * (.10 + .90 * free)
    rocky = gaussian_filter(rocky, H / 500)
    high = smooth(150, 330, P[..., 1])
    say("sheet")

    # ---- buttresses and gullies, beds, blocks, cracks: pushed out along the face
    tall = P * np.array([1, .13, 1])  # ribs stand upright
    rib = n3(tall, 74, 21, 2, True)
    rib2 = n3(tall, 25, 22, 2, True)
    lean = P[..., 1] + .34 * P[..., 0] - .10 * P[..., 2] + 9 * n3(P, 90, 23, 2)
    bed = (lean / 19) % 1
    bed = np.where(bed < .72, bed / .72, (1 - bed) / .28)  # each bed leans out over a ledge
    bed2 = (lean / 5.3 + .4 * n3(P, 30, 24)) % 1
    bl, bl2 = _blocks((P.reshape(-1, 3) / np.array([13, 17, 13])), 31).reshape(H, W, 2), _blocks((P.reshape(-1, 3) / np.array([4.2, 5.5, 4.2])), 32).reshape(H, W, 2)
    beds = smooth(-.15, .25, n3(P, 70, 25, 2))
    push = (rib - .40) * (30 + 18 * high) + (rib2 - .4) * 9 + (bed - .5) * 5.5 * beds + (bed2 - .5) * .9 * beds + bl[..., 0] * 1.7 + bl2[..., 0] * .5
    push -= 1.1 * np.exp(-bl[..., 1] * 11) + .4 * np.exp(-bl2[..., 1] * 9)
    push = gaussian_filter(push, H / 1400)
    gully = np.clip(1.15 - rib * 2.1, 0, 1) * smooth(.1, .5, rocky)

    # ---- the hanging glacier and the fall that has frozen under it
    fall_at = lambda yy: math.radians(17.5) + .012 * np.sin(yy / 41)
    yy = P[..., 1]
    off = (T - fall_at(yy)) * RR
    lip, foot = 262, 92
    wide = 9 + 9 * np.clip((lip - yy) / (lip - foot), 0, 1) + 4 * n3(P * np.array([.1, 1, .1]), 14, 41)
    ice = (1 - smooth(.72, 1.08, np.abs(off) / wide)) * smooth(foot - 14, foot + 4, yy) * (1 - smooth(lip - 2, lip + 8, yy))
    pipe = np.abs(np.sin(off * .80 + 1.3 * n3(tall, 20, 42))) * .6 + np.abs(np.sin(off * 2.7 + 2 * n3(tall, 11, 43))) * .4
    curtain = .5 + .5 * np.sin(yy / 11 + 2.5 * n3(P, 17, 44))
    gl_d = np.hypot((T - math.radians(15.5)) * RR / (84 + 40 * n3(P, 40, 49, 2)), (yy - (lip + 30)) / 44 + .34 * n3(P, 44, 45, 2))
    glac = 1 - smooth(.80, 1.02, gl_d)
    front = glac * (1 - smooth(lip + 4, lip + 24, yy + 7 * n3(P, 22, 46, 2)))
    crev = np.exp(-np.abs(((yy + 5 * n3(P, 26, 47, 2)) / 10.5) % 1 - .5) * 13) * glac
    say("blocks and ice")

    push = push * (1 - np.maximum(ice, glac)) + ice * (4 + pipe * 3.4 + curtain * 2.2) + glac * (7 + 4 * n3(P, 16, 48, 2) - 4 * crev)
    amount = np.maximum(rocky, np.maximum(ice, glac) * edge)
    push = push * amount
    D = N * np.array([1, .55, 1])
    Q = P + D * push[..., None]
    V = P + D * (push * np.maximum(amount, stone * edge * .85))[..., None]  # as it would stand without the wood: this is what is drawn
    n1 = normals(V)
    # snow lies wherever the broken rock is flat enough, fills the gullies, and rounds off what it covers
    ny = gaussian_filter(n1[..., 1], 1.2)
    below = 1 - smooth(140, 240, P[..., 1])  # the bands in the wood stay bare: they are what tells one step from the next
    lay = smooth(.42 + .20 * below, .60 + .16 * below, ny + .16 * n3(P, 26, 51, 2) + .05 * n3(P, 5, 52) + .05 * high + .20 * smooth(.45, .9, gully))
    lay = np.maximum(lay, smooth(.50, .80, gully + .3 * n3(P, 40, 53, 2)) * smooth(66, 52, slope))
    lay = np.maximum(lay, 1 - smooth(.10, .55, np.maximum(stone, amount)))
    lay = np.maximum(lay * (1 - ice), glac * (1 - front) * (1 - .8 * crev))
    lay = gaussian_filter(lay, .8)
    soft = np.dstack([gaussian_filter(Q[..., c], H / 380) for c in range(3)])
    V = V * (1 - .8 * lay[..., None]) + np.dstack([gaussian_filter(V[..., c], H / 380) for c in range(3)]) * .8 * lay[..., None]
    Q = Q * (1 - .75 * lay[..., None]) + soft * .75 * lay[..., None] + N * (lay * 1.0 * (amount > .02) + .30 * (1 - smooth(R0, R0 + 9, RR)) * 0 + .22)[..., None]
    n = normals(V)
    say("snow")

    # ---- light: is the sun hidden, how much sky is free
    C = 1.5
    GX0, GZ0 = -R1, -R1
    G = np.full((int(R1 / C) + 60, int(2 * R1 / C) + 1), -500.0)
    ix, iz = np.clip(((Q[..., 0] - GX0) / C).astype(int), 0, G.shape[1] - 1), np.clip(((Q[..., 2] - GZ0) / C).astype(int), 0, G.shape[0] - 1)
    np.maximum.at(G, (iz.ravel(), ix.ravel()), Q[..., 1].ravel())
    from scipy.ndimage import grey_closing
    G = np.where(G < -400, grey_closing(G, 5), G)
    sun, sky = shade(G, Q.reshape(-1, 3), n.reshape(-1, 3), C, GX0, GZ0, SUN)
    sun, sky = sun.reshape(H, W), .26 + .74 * sky.reshape(H, W)
    sun = gaussian_filter(sun, .8)
    cave = .92 + .30 * np.tanh((push - gaussian_filter(push, H / 200)) * .30)  # cracks and undersides are darker
    ndl = np.clip((n * SUN).sum(2), 0, 1)
    SUNL, SKYL = np.array([.86, .775, .64]), np.array([.175, .245, .40])
    lit = SUNL * (ndl * sun)[..., None] * 1.75 + SKYL * (sky * (.62 + .38 * n[..., 1]))[..., None] * 1.45 + np.array([.13, .13, .125]) * (np.clip(.75 - n[..., 1], 0, 1) * sky)[..., None]
    say("light")

    # ---- colour
    grain = n3(P, 1.7, 61, 2)
    big_ = n3(P, 85, 62, 3)
    v = np.clip(.42 + .30 * bl2[..., 0] * .6 + .18 * bl[..., 0] + .55 * grain + .25 * big_, 0, 1)[..., None]
    rock = np.array([.20, .205, .225]) * (1 - v) + np.array([.60, .585, .575]) * v
    layer = smooth(.18, .34, n3(np.dstack([lean, lean * 0, lean * 0]), 27, 63, 2) + .12 * big_)[..., None]
    rock = rock * (1 - layer * .62) + np.array([.62, .46, .32]) * (.55 + .8 * v) * layer * .62  # warm beds in cold grey rock
    dark = smooth(.20, .5, n3(tall * np.array([1, .35, 1]), 9, 64, 2))[..., None]
    rock *= 1 - .30 * dark  # where water runs down in summer
    rock *= cave[..., None]
    frost = np.clip(.5 + grain * 1.4, 0, 1)[..., None] * smooth(.25, .6, ny)[..., None] * (.26 - .20 * below)[..., None]
    rock = rock * (1 - frost) + .82 * frost
    knee = lambda c, a, b: np.minimum(c, a + b * (1 - np.exp(-np.clip(c - a, 0, None) / b)))
    crack = np.exp(-bl2[..., 1] * 14) * .35 + np.exp(-bl[..., 1] * 16) * .35 + np.clip(-n3(tall * np.array([1, .4, 1]), 6, 68, 2) * 1.6 - .1, 0, .6)
    rock *= (1 - crack * (.75 + .25 * below))[..., None] * (1 - .26 * below)[..., None]
    c_rock = rock * lit * 1.12
    snow = knee(lit * (1 + .10 * grain[..., None] + .10 * n3(P, 7, 65, 2)[..., None]) * np.array([.98, 1.0, 1.03]), .52, .42)
    deep = np.clip(pipe * .55 + curtain * .25 + .35 * n3(tall, 5, 66, 2) + .1, 0, 1)[..., None]
    c_ice = (np.array([.10, .38, .58]) * (1 - deep) + np.array([.74, .93, 1.0]) * deep) * (lit * .85 + np.array([.10, .16, .20]))
    cr = np.clip(crev * 1.2 + front * (.55 + .5 * n3(P * np.array([1, 2.2, 1]), 9, 67, 2)), 0, 1)[..., None]
    c_gl = np.array([.22, .60, .80]) * (lit * .9 + np.array([.08, .14, .18]))
    c = c_rock * (1 - lay[..., None]) + snow * lay[..., None]
    c = c * (1 - (glac[..., None] * cr)) + c_gl * glac[..., None] * cr
    k = (ice * edge * (1 - .5 * smooth(.62, .8, ny) * lay))[..., None]
    c = c * (1 - k) + knee(c_ice, .6, .38) * k
    c = np.clip(c + (c - np.dstack([gaussian_filter(c[..., q], 1.6) for q in range(3)])) * .8, 0, 1)
    say("colour")
    from PIL import Image
    enc = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, 1) ** (1 / 2.4) - .055)
    a = np.clip((1 - lay) * (1 - np.maximum(ice, glac)), 0, 1)
    img = (np.dstack([enc, a])[::-1] * 255 + .5).astype(np.uint8)  # v 1 far
    Image.fromarray(img if not QUICK else np.asarray(Image.fromarray(img).resize((2048, 2048)))).save(ROOT / "Assets/Alpspace/Thaw/ThawPeak.png")
    np.savez(OUT / "peak.npz", P=Q.astype(np.float32), n=n.astype(np.float32), wood=(look(wood, x, z)).astype(np.float32), c=c.astype(np.float32))
    say("done, top", Q[..., 1].max().round(), "at", Q.reshape(-1, 3)[Q[..., 1].argmax()].round())


@njit(cache=True, parallel=True)
def shade(G, P, N, C, x0, z0, S):
    H, W = G.shape
    sun, sky = np.ones(len(P), np.float32), np.ones(len(P), np.float32)
    l = math.hypot(S[0], S[2])
    sx, sz, up = S[0] / l, S[2] / l, S[1] / l
    for i in prange(len(P)):
        x, y, z = P[i, 0] + N[i, 0] * 1.2, P[i, 1] + N[i, 1] * 1.2, P[i, 2] + N[i, 2] * 1.2
        worst, d = -1e9, 2.5
        while d < 420:
            a, b = int((x + sx * d - x0) / C), int((z + sz * d - z0) / C)
            if a < 0 or b < 0 or a >= W or b >= H:
                break
            worst = max(worst, (G[b, a] - y - up * d - .6) / d)
            d *= 1.09
            d += .8
        sun[i] = 1 - min(1.0, max(0.0, worst / .05 + .6))
        s = 0.0
        for k in range(10):
            t = k * .6283185
            cx, cz = math.cos(t), math.sin(t)
            top, d = 0.0, 2.0
            while d < 90:
                a, b = int((x + cx * d - x0) / C), int((z + cz * d - z0) / C)
                if a < 0 or b < 0 or a >= W or b >= H:
                    break
                top = max(top, (G[b, a] - y) / d)
                d = d * 1.35 + .5
            s += 1 - top / math.sqrt(1 + top * top)
        sky[i] = s / 10
    return sun, sky


if __name__ == "__main__":
    main()
