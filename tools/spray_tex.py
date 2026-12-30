# The water a board throws up, as numbers for the Spray shader (Assets/Alpspace/Shaders/SprayWater.png, 1024 x 1024, no colours):
#   left half: a fan of water. Across: from the low edge of the fan to its high one; up: the moment it left the board, so it runs on without a seam
#   next quarter: foam lace on the water, runs on upwards and sideways
#   last quarter: four clusters, two tongues that shoot up from their foot, two clouds of drops
# red: how long it holds together (the shader lets a rising threshold eat it: film, then threads, then drops), green: light on it, blue: soft mist
import sys
import numpy as np
from pathlib import Path
from PIL import Image
from scipy import ndimage as ndi
ROOT = Path(__file__).resolve().parent.parent; N = 1024; rng = np.random.default_rng(7)

def soft_noise(h, w, sy, sx, seed):
    a = np.random.default_rng(seed).standard_normal((h, w)); a = ndi.gaussian_filter(a, (sy, sx), mode="wrap"); return a / a.std()

class Field:
    """splats of water: each one a rounded line that gets thinner, kept where it is the strongest; wraps where asked"""
    def __init__(s, h, w, wrapx=True, wrapy=True): s.h, s.w, s.wx, s.wy = h, w, wrapx, wrapy; s.a = np.zeros((h, w)); s.t = np.zeros((h, w))
    def blob(s, y, x, r, k, ry=None):
        ry = ry or r; m = 2.2; y0, y1, x0, x1 = int(y - ry * m) - 1, int(y + ry * m) + 2, int(x - r * m) - 1, int(x + r * m) + 2
        yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.sqrt(((yy - y) / ry) ** 2 + ((xx - x) / r) ** 2); f = np.clip(1.5 - d * .75, 0, 1); f = f * f * (3 - 2 * f); th = np.sqrt(np.clip(1 - d * d, 0, 1)) * r
        iy, ix = yy % s.h if s.wy else yy, xx % s.w if s.wx else xx; ok = (iy >= 0) & (iy < s.h) & (ix >= 0) & (ix < s.w); iy, ix = iy[ok], ix[ok]
        s.a[iy, ix] = np.maximum(s.a[iy, ix], (k * f)[ok]); s.t[iy, ix] = np.maximum(s.t[iy, ix], th[ok])
    def thread(s, P, R, K):
        for i in range(len(P) - 1):
            n = max(1, int(np.hypot(*(P[i + 1] - P[i])) / max(.7, .5 * min(R[i], R[i + 1]))))
            for q in np.arange(n) / n: s.blob(*(P[i] * (1 - q) + P[i + 1] * q), R[i] * (1 - q) + R[i + 1] * q, K[i] * (1 - q) + K[i + 1] * q)

def light(t, wrap):
    """a gleam on the side towards the light, from how thick the water is"""
    m = "wrap" if wrap else "constant"; h = ndi.gaussian_filter(t, .9, mode=m); gy, gx = np.gradient(h); return np.clip(.42 + (-gy * .75 + gx * .45) * .9 + h * .03, 0, 1)

def fan(h=1024, w=512):
    f = Field(h, w)
    # the film: a net with holes, drawn out along the flight
    yy, xx = np.mgrid[0:h, 0:w]; net = np.zeros((h, w))
    for cells, k in ((150, 1.0), (520, .75)):
        p = np.stack([rng.random(cells) * h, rng.random(cells) * w], 1); P = np.concatenate([p + (a * h, b * w) for a in (-1, 0, 1) for b in (-1, 0, 1)]); from scipy.spatial import cKDTree
        warp = soft_noise(h, w, 14, 9, cells) * 5; T = cKDTree(P * (.34, 1)); d, _ = T.query(np.stack([(yy + warp) * .34, xx + warp], -1).reshape(-1, 2), k=2); e = (d[:, 1] - d[:, 0]).reshape(h, w); net = np.maximum(net, k * np.exp(-(e / 2.6) ** 2))
    dens = np.clip(.5 + .28 * soft_noise(h, w, 40, 22, 3), 0, 1); f.a = .13 + .17 * dens + net * (.20 + .22 * dens)
    f.t = net * 1.6
    # threads that leave one spot of the edge for a while
    for i in range(330):
        L = np.exp(rng.normal(4.5, .6)); n = max(4, int(L / 14)); y, x = rng.random() * h, rng.random() * w; r = np.exp(rng.normal(.45, .45)); k = .34 + .40 * rng.random() ** 1.3; wob = np.cumsum(rng.normal(0, .8, n + 1)); q = np.linspace(0, 1, n + 1)
        beads = 1 + .55 * np.sin(q * L / rng.uniform(9, 16) + rng.random() * 6); taper = np.sin(np.pi * np.clip(q, .04, .96)) ** .5
        f.thread(np.stack([y + q * L, x + wob], 1), np.maximum(r * beads * taper, .6), k * (.72 + .28 * beads / 1.55) * taper)
    for i in range(6500): r = np.exp(rng.normal(.02, .42)); f.blob(rng.random() * h, rng.random() * w, r, np.clip(.30 + .78 * rng.random() - .10 * max(r - 1.3, 0), .2, 1), r * rng.uniform(1.0, 1.6)) # the big ones fall apart first
    mist = np.clip(.45 + .22 * soft_noise(h, w, 30, 24, 11) + .13 * soft_noise(h, w, 9, 7, 12), 0, 1)
    return np.stack([f.a, light(f.t, True), mist], -1)

def foam(h=1024, w=256):
    """white with round holes of all sizes: as the threshold rises the holes grow, until only lace is left"""
    yy, xx = np.mgrid[0:h, 0:w]; from scipy.spatial import cKDTree; a = np.ones((h, w)) * .98; wx, wy = soft_noise(h, w, 13, 13, 21) * 3, soft_noise(h, w, 13, 13, 22) * 3
    for cells, r in ((70, 30), (260, 17), (900, 9.5), (2600, 5)):
        p = np.stack([rng.random(cells) * h, rng.random(cells) * w], 1); R = r * np.exp(rng.normal(0, .30, cells)); P = np.concatenate([p + (i * h, j * w) for i in (-1, 0, 1) for j in (-1, 0, 1)]); RR = np.tile(R, 9)
        d, i = cKDTree(P).query(np.stack([yy + wy, xx + wx], -1).reshape(-1, 2), k=4); e = (d / RR[i]).min(1).reshape(h, w); a = np.minimum(a, np.clip(.06 + .80 * e ** 1.7, 0, 1))
    patch = np.clip(.5 + .30 * soft_noise(h, w, 30, 22, 23) + .16 * soft_noise(h, w, 9, 8, 24), 0, 1); a = np.clip(a * (.45 + .75 * patch) + (patch - .5) * .25, 0, 1)
    grain = ndi.gaussian_filter(rng.random((h, w)), .8, mode="wrap"); grain = (grain - grain.mean()) / grain.std()
    return np.stack([a, np.clip(.60 + .12 * grain + .35 * (a - .4), 0, 1), np.clip(ndi.gaussian_filter(a, 9, mode="wrap") * 1.3, 0, 1)], -1)

def tongue(seed, n=256):
    """water shot up from the middle of the lower edge: fingers that part, each with drops at its end"""
    global rng; rng = np.random.default_rng(seed); S = 2; m = n * S; f = Field(m, m, False, False); base = np.array([m * .97, m * .5]); mist = np.zeros((m, m))
    for i in range(95):
        a = rng.normal(0, .27); L = m * (.20 + .70 * rng.random() ** 1.1) * np.cos(a * 1.1); st = 30; q = np.linspace(0, 1, st); bend = np.sign(a) * abs(rng.normal(.10, .22)); ang = a + bend * q ** 2
        P = base + np.array([0, (rng.random() - .5) * m * .24]) + np.stack([-np.cos(ang) * L * q, np.sin(ang) * L * q], 1) + np.stack([0 * q, np.cumsum(rng.normal(0, 1.5, st))], 1); P[:, 1] = np.clip(P[:, 1], m * .06, m * .94)
        r = S * np.exp(rng.normal(-.05, .40)); beads = 1 + .60 * np.sin(q * L / S / rng.uniform(5, 10) + rng.random() * 6) * q; k = .40 + .50 * rng.random(); stop = rng.uniform(.55, 1.0); f.thread(P, np.maximum(r * (1.5 - 1.0 * q) * beads, .8), k * (1 - .55 * q) * (.7 + .3 * beads) * np.clip((stop - q) * 6, 0, 1))
        e = P[-1]; mist[int(np.clip(e[0], 0, m - 1)), int(np.clip(e[1], 0, m - 1))] += 1
        for j in range(rng.integers(6, 16)): u = rng.uniform(.40, 1.15); p = base + np.array([-np.cos(a + bend * u * u) * L * u, np.sin(a + bend * u * u) * L * u]) + rng.normal(0, m * .024, 2) * u; f.blob(*p, S * np.exp(rng.normal(-.10, .42)), .30 + .70 * rng.random()) if m * .04 < p[0] < m * .97 and m * .04 < p[1] < m * .96 else None
    yy, xx = np.mgrid[0:m, 0:m]; web = np.exp(-(((xx - m * .5) / (m * (.07 + .16 * (1 - yy / m)))) ** 2)) * np.clip((yy / m - .38) * 1.8, 0, 1) * (.42 + .22 * soft_noise(m, m, 18, 5, seed)); f.a = np.maximum(f.a, np.clip(web, 0, .8)); f.t += np.clip(web, 0, 1) * 2
    return shrink(f, mist, m, S)

def cloud(seed, n=256):
    """drops torn off along one way (up): loose strands of them, thick here and thin there, with short threads between"""
    global rng; rng = np.random.default_rng(seed); S = 2; m = n * S; f = Field(m, m, False, False); mist = np.zeros((m, m)); den = soft_noise(m, m, 46, 26, seed + 9); lanes = [(rng.normal(0, .13), rng.normal(0, .30), rng.uniform(-.30, .15), rng.uniform(.25, .60)) for _ in range(13)]
    for i in range(1500):
        x0, lean, y0, L = lanes[rng.integers(len(lanes))]; u = rng.random() ** 1.3; p = np.array([m * (.5 - (y0 + L * u)), m * (.5 + x0 + lean * (y0 + L * u) + rng.normal(0, .012 + .055 * u))])
        if not (m * .05 < p[0] < m * .95 and m * .05 < p[1] < m * .95) or den[int(p[0]), int(p[1])] < rng.normal(-.3, .7): continue
        r = S * np.exp(rng.normal(-.05, .46)); k = (.30 + .70 * rng.random()) * (1 - .35 * u); f.blob(*p, r, k, r * rng.uniform(1.1, 2.0)); mist[int(p[0]), int(p[1])] += 1
        if i % 11 == 0: l = m * rng.uniform(.04, .13); st = 8; q = np.linspace(0, 1, st); o = np.array([-1, lean]); f.thread(p + np.outer(q * l, o) + np.stack([0 * q, np.cumsum(rng.normal(0, .7, st))], 1), r * (.9 - .5 * q), k * (1 - .3 * q))
    return shrink(f, mist, m, S)

def shrink(f, mist, m, S):
    g = light(f.t, False); mi = ndi.gaussian_filter(mist, m * .055); mi = mi / mi.max() * (.80 + .20 * np.clip(soft_noise(m, m, 14, 14, 5), -1, 1)); yy, xx = np.mgrid[0:m, 0:m]; edge = np.clip(np.minimum(np.minimum(yy, m - 1 - yy), np.minimum(xx, m - 1 - xx)) / (m * .05), 0, 1)
    a = np.stack([f.a * edge, g, np.clip(mi, 0, 1) * np.clip(1.25 - 2.5 * np.hypot(yy / m - .5, xx / m - .5), 0, 1) ** .7], -1); return a.reshape(m // S, S, m // S, S, 3).mean((1, 3))

if __name__ == "__main__":
    out = np.zeros((N, N, 3)); out[:, :512] = fan(); out[:, 512:768] = foam()
    for i, c in enumerate((tongue(31), tongue(32), cloud(33), cloud(34))): out[i * 256:(i + 1) * 256, 768:] = c
    img = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8)); to = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Assets/Alpspace/Shaders/SprayWater.png"; img.save(to)
    for c, n in enumerate("rgb"): print(n, [round(float(np.percentile(out[:, a:b, c], q)), 2) for a, b in ((0, 512), (512, 768), (768, 1024)) for q in (10, 50, 90)])
