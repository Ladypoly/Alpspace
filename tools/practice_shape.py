"""The trick ramp beside the hut's terrace, all of it snow, rock and ice: a chute between uneven banks down the hillside, a snowed-in nose of rock growing out of the cliff to jump from,
an ice cave in the wall behind the start where the tunnel comes out, and a shoulder of snow to land on. Reads First Thaw's ground, writes output/practice/shape.bin (per mesh: name,
points, normals, light and what it is, uv, faces) and shape.json (the places the page and the builder need). Fourth of the light: 0 snow, 1 bare rock; uv.y above 100 is ice.
Its light stands in the vertices: the mountain's own colours, its own sun, and the shade the ramp throws on itself. No bake. Metres of the hut: x, y up, z out of the door.
The flight: output/practice/big/plan.md."""
import sys, struct, json, math; sys.path[:0] = ['tools/slopes', 'tools']
import numpy as np, first_thaw as ft
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
H = ft.load()['h']; ground = lambda x, z: ft.sample(H, np.asarray(x, float), np.asarray(z, float))
MID, APART, LANES, HALF = -28.4, 2.0, 5, 5.4          # five lanes of 2 m: a tumbling rider reaches .92 m to the side (tools/practice_reach.py). The first one flies 2.8 m outside the terrace's rail (x -21.6)
PAD_Y, LIP, LIP_Y, DROP, UP, R = 32., -26., 8., math.radians(40), math.radians(36), 18.5
FOOT = LIP - R * (math.sin(UP) + math.sin(DROP)); FOOT_Y = LIP_Y - R * (math.cos(DROP) - math.cos(UP))
START = round(FOOT - (PAD_Y - FOOT_Y) / math.tan(DROP), 1); BACK_Z = START - 7.      # where the pad tips over, and the wall with the cave
TOP, TOP_Y, FALL, BEHIND = 12.76, -2.6, math.radians(33), 5.      # the landing: where it begins, how high, how steep
BEND, TURN = 13.5, math.radians(-22)      # past the terrace the flight and the fall of the snow turn away from the cliff's nose
def along(x, z):
    """how far down the landing's own fall line, and how far to the right of its middle"""
    x, z = np.asarray(x, float) - MID, np.asarray(z, float) - BEND; return BEND + x * math.sin(TURN) + z * math.cos(TURN), x * math.cos(TURN) - z * math.sin(TURN)
SUN = np.asarray(ft.SUN, float); SUNL, SKYL = np.array([.86, .775, .64]), np.array([.175, .245, .40]); BACK = np.array([.40, .40, .42]); rng = np.random.default_rng(7)      # BACK: what the snow all round throws up at the timber

def run_y(z):
    """what the boards ride on, along the middle"""
    z = np.asarray(z, float); s = np.clip((z - FOOT) / R - math.sin(DROP), -1, 1); y = np.where(z < FOOT, FOOT_Y + (FOOT - z) * math.tan(DROP), FOOT_Y + R * (math.cos(DROP) - np.sqrt(1 - s * s)))
    return -np.logaddexp(-y * 2.2, -PAD_Y * 2.2) / 2.2      # the pad rolls over into the drop
def hill_y(z):
    z = np.asarray(z, float); y = np.minimum(TOP_Y, TOP_Y - (z - TOP - 3) * math.tan(FALL)); return -np.logaddexp(-y * 1.1, -TOP_Y * 1.1) / 1.1
def hill(x, z):
    """the shoulder: level towards the cliff on the right, where it comes from, falling away softly on the left and at the back"""
    s, t = along(x, z); soft = lambda d, k, m: np.where(d < m / k / 2, d * d * k, m * d - m * m / k / 4); y = hill_y(s) - soft(np.maximum(-t - 5.6, 0), .06, .52) - soft(np.maximum(BEHIND - s, 0), .06, .85) + soft(np.clip(t - 5.4, 0, 14), .05, .42); return -np.logaddexp(-y * 1.8, 2.3 * 1.8) / 1.8
light = np.asarray(Image.open('Assets/Alpspace/Thaw/ThawLight.png').convert('RGB'), float) / 255; light = np.where(light <= .04045, light / 12.92, ((light + .055) / 1.055) ** 2.4)
def snow_light(x, z):      # the mountain's own light at a place, as ThawGround reads it (the picture lies upside down)
    h, w = light.shape[:2]; u = np.clip((x + 1536) / 3072 * w, 0, w - 1).astype(int); v = np.clip(h - 1 - (z + 768) / 6144 * h, 0, h - 1).astype(int); return light[v, u] * 1.25
_P = np.fromfile('output/practice/big/probe.bin', '<f4').reshape(4, 221, 81)[0]; _P = np.where(_P < -900, -999., _P)      # the great mountain's mesh, measured from above every metre: x -70.., z -130..
def top(x, z):
    """what one sees of the hillside before anything is built: the ground or the great mountain over it"""
    x, z = np.asarray(x, float), np.asarray(z, float); i, j = np.clip(z + 130, 0, 219.99), np.clip(x + 70, 0, 79.99); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; q = np.stack([_P[a, b], _P[a + 1, b], _P[a, b + 1], _P[a + 1, b + 1]]); w = np.stack([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v])
    return np.maximum(ground(x, z), np.where((q > -900).all(0), (q * w).sum(0), -999.))
def shade(p):
    """0 in the ramp's own shadow, 1 in the sun: a walk towards the sun, through the nose, the hillside beside the cut and the landing hill"""
    s = np.ones(len(p))
    for t in np.r_[.5:12:.5, 12:46:1.]:
        q = p + SUN * t; x, y, z = q.T; g = ground(x, z); near = np.abs(x - MID); inside = (near < 5.) & (z > BACK_Z) & (z < LIP) & (y < run_y(z) - .15) & (y > g)
        inside |= (y < top(x, z) - .6) & ((near > 8.) | (z < BACK_Z - 1)) & (z < LIP + 2); inside |= (z > BEHIND - 22) & (x > MID - 40) & (y < hill(x, z) - .1) & (y > g); s = np.minimum(s, np.where(inside, 0., 1.))
    return s
def lit(p, n, under=1.):      # sun and sky, linear
    return np.clip(n @ SUN, 0, 1)[:, None] ** 1.35 * 1.04 * SUNL * shade(p + n * .06)[:, None] + SKYL * ((.62 + .38 * n[:, 1]) * under)[:, None] + BACK * (np.clip(.55 - .45 * n[:, 1], 0, 1) * (under < 1) * under)[:, None]

out = []
def add(name, p, n, c, uv, f): c = np.asarray(c, float); out.append((name, np.asarray(p, float), np.asarray(n, float), c if c.shape[1] == 4 else np.c_[c, np.zeros(len(c))], np.asarray(uv, float), np.asarray(f, int)))      # fourth of the light: 0 bare, .5 painted, 1 glows by itself
def grid(name, X, Y, Z, on, uv, soft=None):
    """a field of heights as a mesh; soft: how far a point is out of the mountain, to melt its light into the ground's"""
    p = np.stack([X, Y, Z], -1); a, b = np.gradient(p, axis=0), np.gradient(p, axis=1); n = np.cross(a, b); n /= np.linalg.norm(n, axis=-1, keepdims=True); n *= np.sign(n[..., 1:2] + 1e-9)
    c = lit(p.reshape(-1, 3), n.reshape(-1, 3)).reshape(p.shape)
    if soft is not None: k = np.clip(soft, 0, 1)[..., None]; c = c * k + snow_light(X, Z) * (1 - k)
    cell = on[:-1, :-1] & on[1:, :-1] & on[:-1, 1:] & on[1:, 1:]; use = np.zeros(X.shape, bool)
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)): use[i:X.shape[0] - 1 + i, j:X.shape[1] - 1 + j] |= cell
    at = -np.ones(X.shape, int); at[use] = np.arange(use.sum()); i, j = np.nonzero(cell); q = at[i, j], at[i + 1, j], at[i, j + 1], at[i + 1, j + 1]; f = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[2], q[1], q[3]], 1)])
    add(name, p[use], n[use], c[use] / 1.25, uv[use], f)

NAVY, PINK, WHITE = np.array([.014, .019, .062]), np.array([.80, .10, .38]), np.array([.80, .84, .92]); LANE = np.array([[.05, .26, .72], [.95, .45, .03], [.80, .05, .30], [.03, .45, .20], [.35, .10, .62]])      # PracticeSnow.shader has the same five
RAIL = dict(x=-19.36, y=1.62, z=-.36, yaw=225.)      # the plank at the terrace's rail that says who did what
def signs():
    for name, at, wide, high in (('Rail', RAIL, 2.3, .74),):
        w = Wood(); a = math.radians(at['yaw']); r, f = np.array([math.cos(a), 0, -math.sin(a)]), np.array([math.sin(a), 0, math.cos(a)]); c = np.array([at['x'], at['y'], at['z']]); w.rail([c - r * wide / 2 + f * .03, c + r * wide / 2 + f * .03], .045, high, 'beam_a', caps=True)
        for s in (-1, 1):
            foot, top = (-1.55, high / 2 - .06); w.rail([c + r * s * wide * .36 + f * .085 + [0, foot, 0], c + r * s * wide * .36 + f * .085 + [0, top, 0]], .06, .07, 'beam_b', up=f, caps=True)
        w.done(name)
    # the jumping plank: out through the gap in the terrace's front rail (hub_terrace.DIVE), over the run-out. Two beams from under the deck carry it, its end is worn round and it hangs a little
    w = Wood(); x0, wide, n = -14.435, 1.44, 5; sag = lambda z: -.012 - .05 * max(0., (z - 11.) / 1.9) ** 2
    for i in range(n):
        x = x0 + (i - (n - 1) / 2) * wide / n; end = 12.90 - .10 * abs(i - (n - 1) / 2) + rng.uniform(-.03, .03); zs = [10.98, 11.5, 12.0, 12.5, end]; w.rail([(x, sag(z) - .025, z) for z in zs], wide / n - .012, .05, ('beam_a', 'beam_b', 'beam_c')[i % 3], tint=1.05, caps=True)
    for x in (x0 - .48, x0 + .48): w.rail([(x, sag(z) - .125, z) for z in (10.9, 11.6, 12.3, 12.55)], .11, .15, 'beam_b', caps=True)
    w.rail([(x0 - wide / 2 + .02, sag(12.4) - .068, 12.4), (x0 + wide / 2 - .02, sag(12.4) - .068, 12.4)], .10, .036, 'beam_c', caps=True)
    w.done('Dive')
# --- timber: hewn beams and logs from the hut's own sheet ---
STRIP = dict(iron=(1764, 60), beam_a=(0, 296), beam_b=(304, 296), beam_c=(608, 296), log_a=(912, 416), log_b=(1336, 416))
class Wood:
    def quad(s, q, n, reg='beam_a', tint=1., under=1., paint=None):
        """one flat board, its grain along the second side"""
        q, n = np.array(q, float), np.array(n, float); y, hh = STRIP[reg]; L = np.linalg.norm(q[3] - q[0]); o = rng.random(); lo, hi = 1 - (y + hh - 5) / 2048, 1 - (y + 5) / 2048; s.raw(q, np.tile(n, (4, 1)), [[0, 1, 2], [0, 2, 3]], np.array([[o, lo], [o, hi], [o + np.linalg.norm(q[2] - q[1]) / 2.2, hi], [o + L / 2.2, lo]]), tint, under, paint)
    def raw(s, q, n, f, uv=None, tint=1., under=1., paint=None, glow=None):
        """loose faces, each turned the way its normal looks"""
        q, n, f = np.array(q, float), np.array(n, float), np.array(f, int); g = np.cross(q[f[:, 1]] - q[f[:, 0]], q[f[:, 2]] - q[f[:, 0]]); f = np.where(((g * n[f[:, 0]]).sum(1) < 0)[:, None], f[:, ::-1], f); base = sum(len(z) for z in s.p)
        c = np.tile(np.r_[np.array(glow) / 1.25, 1.], (len(q), 1)) if glow is not None else np.c_[lit(q, n, under) * tint * (1 if paint is None else paint), np.full(len(q), 0. if paint is None else .5)]
        s.p.append(q); s.n.append(n); s.c.append(c); s.f.append(f + base); s.u.append(np.stack([q[:, 0] * .3 + q[:, 2] * .3, .93 + .05 * (q[:, 1] % 1)], 1) if uv is None else uv)
    def fan(s, q, n, paint): s.raw(q, np.tile(n, (len(q), 1)), [[0, i, i + 1] for i in range(1, len(q) - 1)], paint=paint)
    def peak(s, at, r, n, k, paint, far=False):
        """a carved mountain with snow on its top, as on the hut's own sign"""
        q = lambda P, d: [at + r * x * k + [0, y * k, 0] + n * d for x, y in P]
        for P in ([(-.62, 0), (-.30, .43), (0, .30), (0, 0)], [(0, 0), (0, .80), (-.30, .43), (0, .30)][:0] or [(0, 0), (-.30, .43), (-.12, .62), (0, .84)], [(0, 0), (0, .84), (.20, .52), (.62, 0)]): s.fan(q(P, 0), n, paint)
        if not far: s.fan(q([(0, .84), (-.12, .62), (-.20, .535), (-.09, .56), (-.03, .47), (.05, .57), (.13, .49), (.20, .52)], .012), n, WHITE)
    def ball(s, c, k, glow):
        d = np.array([(1, 0, 0), (0, 0, 1), (-1, 0, 0), (0, 0, -1), (0, 1.25, 0), (0, -1.25, 0)]); s.raw(np.array(c) + d * k, d, [[i, (i + 1) % 4, a] for i in range(4) for a in (4, 5)], glow=glow)
    def lantern(s, x, y, z, k=1.):
        """the terrace's: a pane of warm light between four bars, a plate below, a pointed lid with snow on it"""
        s.rail([(x, y - .17 * k, z), (x, y + .17 * k, z)], .20 * k, .20 * k, 'iron', up=(0, 0, 1), glow=(1.25, .80, .34))
        for a in (-1, 1):
            for b in (-1, 1): s.rail([(x + a * .11 * k, y - .19 * k, z + b * .11 * k), (x + a * .11 * k, y + .19 * k, z + b * .11 * k)], .03 * k, .03 * k, 'iron', sides=3, up=(0, 0, 1), tint=.45)
        s.rail([(x, y - .23 * k, z), (x, y - .17 * k, z)], .32 * k, .32 * k, 'iron', up=(0, 0, 1), caps=True, tint=.45); q = np.array([(x + a * .20 * k, y + .17 * k, z + b * .20 * k) for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1))] + [(x, y + .42 * k, z)]); mid = q.mean(0)
        for i in range(4): t = q[[i, (i + 1) % 4, 4]]; n = np.cross(t[1] - t[0], t[2] - t[0]); n = n / np.linalg.norm(n) * np.sign(n @ (t.mean(0) - mid)); s.raw(t, np.tile(n, (3, 1)), [[0, 1, 2]], tint=.45); h = t + (q[4] - t) * [[.45], [.45], [0]] + n * .02 * k; s.raw(h, np.tile(n, (3, 1)), [[0, 1, 2]], paint=WHITE)
    def __init__(s): s.p, s.n, s.c, s.u, s.f = [], [], [], [], []
    def rail(s, pts, w, h, reg='beam_a', sides=4, up=(0, 1, 0), tint=1., under=.8, caps=False, only=None, paint=None, glow=None):
        """a beam (4 sides) or a log (more) along points; u runs along the grain, 2.2 m a repeat"""
        pts = np.asarray(pts, float); up = np.asarray(up, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; y, hh = STRIP[reg]; o = rng.random(); t0 = tint * rng.uniform(.86, 1.08); lo, hi = 1 - (y + hh - 5) / 2048, 1 - (y + 5) / 2048
        d = np.gradient(pts, axis=0) if len(pts) > 2 else np.tile(pts[1] - pts[0], (2, 1)); d = d / np.linalg.norm(d, axis=1, keepdims=True); a = np.cross(up, d); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a)
        ring = [(math.cos(t) * w / 2, math.sin(t) * h / 2) for t in np.linspace(0, 2 * math.pi, sides, False)] if sides != 4 else [(w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)]
        tone = lambda c: np.tile(np.r_[np.array(glow) / 1.25, 1.], (len(c), 1)) if glow is not None else np.c_[c * (1 if paint is None else paint), np.full(len(c), 0. if paint is None else .5)]
        for i in only or range(sides):
            (x0, y0), (x1, y1) = ring[i], ring[(i + 1) % sides]; k = len(pts); q = np.concatenate([pts + a * x0 + b * y0, pts + a * x1 + b * y1])
            if sides != 4: m = np.concatenate([a * x0 / w + b * y0 / h, a * x1 / w + b * y1 / h])
            else: m = np.tile(a * (y1 - y0) - b * (x1 - x0), (2, 1)) * np.sign((y1 - y0) * (x0 + x1) - (x1 - x0) * (y0 + y1))
            m /= np.linalg.norm(m, axis=1, keepdims=True); v0, v1 = (lo + (hi - lo) * i / sides, lo + (hi - lo) * (i + 1) / sides) if sides > 4 else (lo, hi); j = np.arange(k - 1); e = np.concatenate([np.stack([j, j + k, j + 1], 1), np.stack([j + 1, j + k, j + k + 1], 1)]); g = np.cross(q[e[0, 1]] - q[e[0, 0]], q[e[0, 2]] - q[e[0, 0]]); e = e if g @ m[0] > 0 else e[:, ::-1]
            base = sum(len(z) for z in s.p); s.f.append(e + base); s.p.append(q); s.n.append(m); s.u.append(np.stack([np.tile(o + L / 2.2, 2), np.r_[np.full(k, v0), np.full(k, v1)]], 1)); s.c.append(tone(lit(q, m, under) * t0))
        if caps:
            for e, sg in ((0, -1), (-1, 1)):
                q = np.array([pts[e] + a[e] * x + b[e] * y2 for x, y2 in ring]); m = np.tile(d[e] * sg, (len(q), 1)); r = np.array(ring) / max(w, h); base = sum(len(z) for z in s.p); f = np.array([[0, i, i + 1] for i in range(1, len(q) - 1)]); g = np.cross(q[1] - q[0], q[2] - q[0]); f = f if g @ m[0] > 0 else f[:, ::-1]
                cx, cy, cr = (900, 1794, 24) if reg == 'iron' else (106 if sides > 4 else 326, 1938, 196); s.f.append(f + base); s.p.append(q); s.n.append(m); s.u.append(np.stack([(cx + r[:, 0] * cr) / 2048, 1 - (cy + r[:, 1] * cr) / 2048], 1)); s.c.append(tone(lit(q, m, under) * (tint if reg == 'iron' else 1)))
    def done(s, name):
        p, f = np.concatenate(s.p), np.concatenate(s.f); s.f = [f[np.linalg.norm(np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]), axis=1) > 1e-6]]; add(name, *(np.concatenate(z) for z in (s.p, s.n, s.c, s.u, s.f)))

_N = np.random.default_rng(11).normal(size=(3, 32, 32, 32)); _N = np.stack([gaussian_filter(q, .7, mode='wrap') for q in _N]); _N /= _N.std()
def noise(p, size, k=0):
    """soft lumps of about this size, the same everywhere for the same place"""
    return map_coordinates(_N[k], (np.asarray(p, float) / size).reshape(-1, 3).T % 32, order=1, mode='grid-wrap').reshape(np.shape(p)[:-1])
IN = 4.9                                               # so far the run is flat; the banks begin
ARCH_W, ARCH_H = 4.3, 5.2                              # the cave's mouth: half its width, its height
def rows(far): return np.r_[BACK_Z, BACK_Z + 2.4, BACK_Z + 4.8, np.arange(START - 1.2, START + 2.1, 1.1 if not far else 3.2), np.arange(START + 3.4, FOOT - 1.4, 5.2 if far else 2.6), np.linspace(FOOT, LIP, 7 if far else 15)]
def cols(far): return np.r_[-IN, -3.2, -1.6, 0, 1.6, 3.2, IN] if not far else np.r_[-IN, 0, IN]
def normals(P, f):
    g = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); n = np.zeros_like(P)
    for i in range(3): np.add.at(n, f[:, i], g)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def field(R_, C_, flip=False):
    a = np.arange(R_ * C_).reshape(R_, C_); q = a[:-1, :-1].ravel(), a[1:, :-1].ravel(), a[:-1, 1:].ravel(), a[1:, 1:].ravel(); f = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[2], q[1], q[3]], 1)]); return f[:, ::-1] if flip else f
def run(far):
    X, Z = np.meshgrid(MID + cols(far), rows(far)); grid('Run' + far * '_Far', X, run_y(Z), Z, np.ones(X.shape, bool), np.stack([X - MID, Z - LIP], -1))
def edge(far):
    """once round the run, corner points several times with the direction turning: place, way out, how much of a front it is"""
    z, x = rows(far), MID + cols(far); k = 2 if far else 4; turn = lambda a, b: np.radians(np.linspace(a, b, k + 1)[1:-1]); P, N = [], []
    def put(px, pz, a): P.append((px, pz)); N.append((math.sin(a), math.cos(a)))      # a: 0 down the hill, 90 to the right
    for q in z: put(MID - IN, q, -math.pi / 2)
    for a in turn(-90, 0): put(MID - IN, LIP, a)
    for q in x: put(q, LIP, 0.)
    for a in turn(0, 90): put(MID + IN, LIP, a)
    for q in z[::-1]: put(MID + IN, q, math.pi / 2)
    for a in turn(90, 180): put(MID + IN, BACK_Z, a)
    for q in x[::-1]: put(q, BACK_Z, math.pi)
    for a in turn(180, 270): put(MID - IN, BACK_Z, a)
    P.append(P[0]); N.append(N[0]); return np.array(P), np.array(N)
def profile(x, z, nx, nz, m):
    """from the run's edge outwards: over the bank, then up to the hillside where the run lies in it, or down the rock where it stands above it, and out onto the mountain. m points on the face. Returns d, y"""
    y0 = float(run_y(z)); front, back = max(nz, 0.) ** 2, max(-nz, 0.) ** 2 * (z < START); T = lambda d: float(top(x + nx * d, z + nz * d)); s = np.clip((LIP - z) / 9, 0, 1); b = (.25 + .85 * s * s * (3 - 2 * s)) * (1 + .30 * float(noise(np.array([x * 3, 0, z]), 7.))) * (1 - front) * (1 - back)
    lip = front * .35; D = [0., .55 + .1 * front, 1.15 - .45 * front, 1.75 - .75 * front, 2.05 - 1.05 * front]; Y = [y0, y0 + .30 * b - .04 * front, y0 + .86 * b - .16 * front, y0 + b - .50 * front, y0 + .82 * b - 1.0 * front]
    d0, y1 = D[-1], Y[-1]; h = T(d0 + 1.2) - y1; way = [(d0, y1)]
    if h > -.4:      # the hillside is higher: up to it, steeper the higher it is
        while way[-1][1] < T(way[-1][0]) and len(way) < 400:
            d, y = way[-1]; steep = 1.0 + .30 * np.clip(h, 0, 6) + .55 * (d - d0) + 11 * np.clip(back * 1.6 - .3, 0, 1); way.append((d + .15 / math.hypot(1, steep), y + .15 * steep / math.hypot(1, steep)))
        e = way[-1][0]; tail = [(e + 1.6, T(e + 1.6) + .10), (e + 3.6, T(e + 3.6) + .08), (e + 6.0, T(e + 6.) + .05), (e + 6.6, T(e + 6.6) - .7)]
    else:
        deep = np.clip((-h - 2.2) / 4, 0, 1); lean = 1.45 * (1 - deep) + .27 * deep; foot = 2.6 * deep
        d, y = d0 - .55 * deep * (.4 + .6 * front), y1 - 1.2 * deep; way.append((d, y))
        while y > T(d) + foot and len(way) < 400: y -= .15; d += .15 * lean; way.append((d, y))
        e = d; tail = [(e + 1.2 + .5 * deep, T(e + 1.2 + .5 * deep) + .10 + .55 * foot), (e + 2.6 + deep, T(e + 2.6 + deep) + .08 + .22 * foot), (e + 4.6 + deep, T(e + 4.6 + deep) + .04), (e + 5.2 + deep, T(e + 5.2 + deep) - .7)]
    w = np.array(way); l = np.r_[0, np.cumsum(np.hypot(*np.diff(w, axis=0).T))]; t = np.linspace(0, l[-1], m + 1)[1:]; return np.r_[D, np.interp(t, l, w[:, 0]), [q[0] for q in tail]], np.r_[Y, np.interp(t, l, w[:, 1]), [q[1] for q in tail]]
def nose(far):
    """banks, cut and rock in one skin round the run"""
    P, N = edge(far); m = 7 if far else 18; A = [profile(x, z, nx, nz, m) for (x, z), (nx, nz) in zip(P, N)]; D, Y = np.array([a[0] for a in A]), np.array([a[1] for a in A]); k = D.shape[1]
    for q in (D, Y): q[:, 5:] = np.where(np.ones_like(q[:, 5:], bool), gaussian_filter(q[:, 5:], (.7, 0), mode='wrap'), 0)      # no jerk from one column to the next
    for q in (D, Y): soft = gaussian_filter(q[:, 5:], (2.2, 0), mode='wrap'); w_ = np.clip((START + 3 - P[:, 1:]) / 3, 0, 1) * (np.abs(N[:, :1]) > .02); q[:, 5:] = q[:, 5:] * (1 - w_) + soft * w_      # and no crease where the cave's wall meets the banks
    V = np.stack([P[:, :1] + N[:, :1] * D, Y, P[:, 1:] + N[:, 1:] * D], -1); G = top(V[..., 0], V[..., 2])
    # the rock: blocks, ledges and cracks; nothing at the bank and nothing where it meets the ground
    r = np.arange(k); body = np.interp(r, [4, 7, 4 + m - 1, 4 + m + 2], [0, 1, 1, 0])[None]; wall = np.clip(np.abs(np.gradient(V[..., 1], axis=1)) / np.maximum(np.hypot(np.gradient(D, axis=1), np.gradient(V[..., 1], axis=1)), 1e-6) * 2.4 - 1.5, 0, 1); big, mid = noise(V, 5.2), noise(V * [1, 1.9, 1], 2.3, 1); tall = np.clip((np.abs(Y[:, 4 + m] - Y[:, 4]) - 2) / 5, 0, 1)[:, None]; step = 3.4 + .5 * noise(np.stack([P[:, 0], 0 * P[:, 0], P[:, 1]], 1), 9.)[:, None]; q_ = V[..., 1] / step + noise(V * [1, .3, 1], 6., 2) * .45; fall = q_ - np.floor(q_); shelf = np.clip((1 - fall) * 1.9, 0, 1.) * 1.25      # each block stands out below its ledge
    rib = noise(np.stack([V[..., 0], V[..., 1] * .22, V[..., 2]], -1), 3.1, 1); push = body * wall * (big * .7 + (np.abs(rib) - .6) * 1.15 + (np.abs(mid) - .6) * .45 + shelf * .95) * (.25 + .75 * tall)
    cave = np.maximum(-N[:, 1], 0)[:, None] ** 8 * (V[..., 2] < START); mouth_ = cave * np.clip((8.5 - np.abs(V[..., 0] - MID)) / 2, 0, 1) * np.clip((PAD_Y + 7.5 - V[..., 1]) / 2, 0, 1); push *= 1 - mouth_
    V[..., 0] += N[:, :1] * push; V[..., 2] += N[:, 1:] * push; V[:, 5:-4, 1] += (noise(V, 1.7, 2) * .16 * body * (1 - mouth_))[:, 5:-4]; V[-1] = V[0]
    p = V.reshape(-1, 3); f = field(*V.shape[:2]); n = normals(p, f); n = -n if n[1:k:1, 1].mean() < 0 else n; f = f if (np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]) * n[f[:, 0]]).sum() > 0 else f[:, ::-1]; nn = n.reshape(V.shape); nn[0] = nn[-1] = (nn[0] + nn[-1]) / np.linalg.norm(nn[0] + nn[-1], axis=-1, keepdims=True); nn[:, 0] = nn[:, 0] * .3 + [0, .7, 0]; nn /= np.linalg.norm(nn, axis=-1, keepdims=True); n = nn.reshape(-1, 3)
    # snow lies wherever it can: on ledges, and always on the bank, the foot and what runs out onto the mountain
    ledge = np.clip((.66 - nn[..., 1]) / .22, 0, 1); col = r[None] * np.ones((len(P), 1)); rock = np.where(col < 5, 0, ledge) * np.clip(tall * 1.6 + (col > 4 + m), 0, 1)
    c = lit(p, n).reshape(V.shape); melt = np.interp(r, [4 + m, 4 + m + 1, k - 2], [0, .45, 1])[None, :, None]; c = c * (1 - melt) + snow_light(V[..., 0], V[..., 2]) * melt; deep_ = np.clip((G - V[..., 1]) / 3, 0, 1); c += (np.array([.17, .19, .23]) * (cave * np.clip(1.15 - (V[..., 1] - PAD_Y) / 34, .3, 1))[..., None] + np.array([.10, .10, .11]) * (body * tall)[..., None]); c *= 1 - .35 * (deep_ * wall)[..., None]
    F = lambda q: ((np.abs(q[..., 0] - MID) / ARCH_W) ** 2.4 + (np.maximum(q[..., 1] - PAD_Y, 0) / ARCH_H) ** 2.4) ** (1 / 2.4); w = F(p); wallp = (mouth_ * np.ones(V.shape[:2])).reshape(-1) > .5; near_ = wallp & (w > .62) & (w < 1.38); p[near_, 0] = MID + (p[near_, 0] - MID) / w[near_]; hi = near_ & (p[:, 1] > PAD_Y); p[hi, 1] = PAD_Y + (p[hi, 1] - PAD_Y) / w[hi]
    f = f[~((F(p)[f] < 1.02).all(1) & (p[f][..., 2] < BACK_Z - .02).any(1) & (np.abs(p[f][..., 0] - MID) < ARCH_W * 1.02).all(1))]
    add('Nose' + far * '_Far', p, n, np.c_[c.reshape(-1, 3) / 1.25, rock.reshape(-1)], np.stack([np.full(len(p), 9.), np.full(len(p), 60.)], 1), f)
    if not far:
        global SKIN; SKIN = V; q = [i for i in range(len(P)) if N[i, 1] > .3]; I, J, K = [], [], []
        for i in q[:-1]:
            for u in rng.random(3):
                a = V[i, 4] * (1 - u) + V[i + 1, 4] * u; h, w_ = .35 + 1.5 * rng.random() ** 2, .05 + .06 * rng.random(); g = np.radians([90, 210, 330]); b = len(I); I += [(a[0] + math.cos(t) * w_, a[1] + .12, a[2] - .12 + math.sin(t) * w_) for t in g] + [(a[0], a[1] - h, a[2] - .12)]; J += [(math.cos(t), .1, math.sin(t)) for t in g] + [(0, -1., 0)]; K += [(b + (j + 1) % 3, b + j, b + 3) for j in range(3)]
        I, J, K = np.array(I), np.array(J), np.array(K); K = np.where(((np.cross(I[K[:, 1]] - I[K[:, 0]], I[K[:, 2]] - I[K[:, 0]]) * J[K].sum(1)).sum(1) < 0)[:, None], K[:, ::-1], K); add('Icicles', I, J, np.c_[lit(I, J) / 1.25, np.zeros(len(I))], np.stack([I[:, 0] - MID, np.full(len(I), 140.)], 1), K)
def ring(far, k, m, thick, wide, high, seed):
    """a thick uneven curtain of ice round an opening, in its own metres: x across, y up from the snow, z out of the hole. Returns points, normals, faces, the arch's line and which way is out"""
    a = np.linspace(-.06, math.pi + .06, k); sg = lambda v: np.sign(v) * np.abs(v) ** (2 / 2.4); cx, cy = -sg(np.cos(a)) * wide, sg(np.maximum(np.sin(a), 0)) * high - np.where(np.sin(a) < 0, .5, 0); o = np.stack([cx / wide ** 2, cy / high ** 2], 1); o /= np.linalg.norm(o, axis=1, keepdims=True); t = np.linspace(0, 2 * math.pi, m + 1); V = np.zeros((k, m + 1, 3))
    for i in range(k):
        u = i / (k - 1); r = .92 + .5 * abs(2 * u - 1) ** 3 + .55 * float(noise(np.array([u * 23, seed, 1.]), 1.6)); r = max(r, .6) * thick; q = np.stack([np.full(m + 1, u * 31), np.cos(t) * 2 + seed, np.sin(t) * 2], 1); r = r * (1 + .30 * noise(q, 1.3, 1)); V[i] = np.stack([cx[i] + o[i, 0] * (np.cos(t) * r + .55 * thick), cy[i] + o[i, 1] * (np.cos(t) * r + .55 * thick), np.sin(t) * r * 1.5], 1)
    V = gaussian_filter(V, (k / 24, 0, 0), mode='nearest')      # one flowing curtain, no corners
    V[:, -1] = V[:, 0]; p = V.reshape(-1, 3); f = field(k, m + 1); mid = np.repeat(V[:, :-1].mean(1), m + 1, 0); n = p - mid; n /= np.linalg.norm(n, axis=1, keepdims=True)
    if not far:
        r_ = np.random.default_rng(int(seed)); I, J, K = [], [], []
        for i in range(3, k - 3):
            for u in r_.uniform(-.5, .5, 2):
                h = (.5 + 1.3 * r_.random()) * math.sin(a[i]) ** 2 * high / 5.2; w = .09 + .08 * r_.random(); x, y, z = cx[i] + u * .5, cy[i] - .20, r_.uniform(-.9, 1.1); g = np.radians([90, 210, 330]); b = len(p) + len(I); I += [(x + math.cos(q) * w, y, z + math.sin(q) * w) for q in g] + [(x, y - h, z)]; J += [(math.cos(q), .1, math.sin(q)) for q in g] + [(0, -1., 0)]; K += [(b + (j + 1) % 3, b + j, b + 3) for j in range(3)]
        p, n, f = np.r_[p, I], np.r_[n, J], np.r_[f, K]
    return p, n, f, np.stack([cx, cy], 1), o
def facing(p, n, f): return np.where(((np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]) * n[f].sum(1)).sum(1) < 0)[:, None], f[:, ::-1], f)
def throat(line, far, deep, floor):
    """the first metres inside, seen from the mouth: walls, ground and an end that glows; how deep a point lies stands in uv.x, 0 at the mouth and 1 at the end"""
    L = line[:: 3 if far else 1]; zs = np.linspace(0, -deep, 3 if far else 6); k = len(L); R_ = np.stack([np.stack([L[:, 0] * (1 + .12 * math.sin(j * 1.9)) * (1 - .10 * j / len(zs)), np.maximum(L[:, 1], 0) * (1 + .10 * math.sin(j * 2.7 + 1)) * (1 - .06 * j / len(zs)) - .3 * (L[:, 1] < .05), np.full(k, z)], 1) for j, z in enumerate(zs)]); p = R_.reshape(-1, 3); n = np.c_[-p[:, 0], 2.2 - p[:, 1], 0 * p[:, 0]]; f = field(len(zs), k); d = np.repeat(np.linspace(0, 1, len(zs)), k); b = len(p)
    e = np.r_[[(0, 2.2, -deep)], R_[-1]]; g = np.array([(-6., floor, .8 if floor > 0 else 2.7), (6., floor, .8 if floor > 0 else 2.7), (-6., floor, -deep - .1), (6., floor, -deep - .1)]); p = np.r_[p, e, g]; n = np.r_[n, np.tile([0, 0, 1.], (len(e), 1)), np.tile([0, 1., 0], (4, 1))]; f = np.r_[f, [(b, b + 1 + i, b + 1 + (i + 1) % k) for i in range(k)], [(b + len(e), b + len(e) + 2, b + len(e) + 1), (b + len(e) + 1, b + len(e) + 2, b + len(e) + 3)]]; d = np.r_[d * .72, 1., np.full(len(e) - 1, .72), [0, 0, .72, .72]]; return p, n / np.linalg.norm(n, axis=1, keepdims=True), f, d
GATE, GATE_T, GATE_W, GATE_H = 63., -2., 5.0, 6.0                   # the lower mouth: how far along the lane, half its width, its height
def down(s_, t): return MID + (s_ - BEND) * math.sin(TURN) + t * math.cos(TURN), BEND + (s_ - BEND) * math.cos(TURN) - t * math.sin(TURN)      # a place along the turned lane, and to the right of it
def mouth(far):
    tag = far * '_Far'
    def put(name, at, turn, k, m, thick, wide, high, seed, deep, floor):
        c, s_ = math.cos(turn), math.sin(turn); W = lambda q: np.stack([at[0] + q[:, 0] * c + q[:, 2] * s_, at[1] + q[:, 1], at[2] - q[:, 0] * s_ + q[:, 2] * c], 1); D = lambda q: np.stack([q[:, 0] * c + q[:, 2] * s_, q[:, 1], -q[:, 0] * s_ + q[:, 2] * c], 1)
        p, n, f, line, o = ring(far, k, m, thick, wide, high, seed); P, N = W(p), D(n); add(name + tag, P, N, np.c_[lit(P, N) / 1.25, np.zeros(len(P))], np.stack([p[:, 0], np.full(len(p), 140.)], 1), facing(P, N, f))
        p, n, f, d = throat(line, far, deep, floor); P, N = W(p), D(n); add(name + 'In' + tag, P, N, np.c_[np.tile(SKYL * .5, (len(P), 1)), np.zeros(len(P))], np.stack([d, np.full(len(p), 220.)], 1), facing(P, N, f)); return line, o, W, D
    put('Mouth', (MID, PAD_Y, BACK_Z - 2.2), 0., 11 if far else 31, 5 if far else 10, 1., ARCH_W, ARCH_H, 3., 2.9, -.02)
    # below, the mouth opens towards who comes down the hill: a hump of snow over blue ice where the landing runs out
    x, z = down(GATE, GATE_T); gy = float(ground(x, z)); line, o, W, D = put('Gate', (x, gy, z), TURN + math.pi, 11 if far else 29, 5 if far else 10, 1.05, GATE_W, GATE_H, 11., 7., .05)
    k = 9 if far else 21; m = 5 if far else 12; a = np.linspace(0, math.pi, k); V = np.zeros((m, k, 3))
    for j in range(m):
        u = j / (m - 1); w, h = (GATE_W + 1.5) * (1 + .35 * math.sin(u * 2.2)), (GATE_H + 1.35) * (1 - u ** 2.2) + .2; x_ = -np.cos(a); wide = np.sign(x_) * (np.abs(x_) + .55 * (1 - np.sin(a)) ** 3 * (.35 + u)); q = np.stack([wide * w, np.sin(a) ** .8 * h, np.full(k, .3 - u * 23)], 1); q[:, 1] += .55 * noise(q + 40, 3.1) * np.sin(a) * min(u * 5, 1); V[j] = W(q)
    G = ground(V[..., 0], V[..., 2]); V[..., 1] = np.where(np.sin(a)[None] < .02, G - .5, np.maximum(V[..., 1] - gy + G * np.linspace(0, 1, m)[:, None] + gy * (1 - np.linspace(0, 1, m)[:, None]), G - .4)); V[-1, :, 1] = G[-1] - .5
    p = V.reshape(-1, 3); f = field(m, k); n = normals(p, f); n = n if n[:, 1].mean() > 0 else -n; f = facing(p, n, f); melt = np.clip((V[..., 1] - G) / 1.6, 0, 1).reshape(-1, 1); add('Hump' + tag, p, n, np.c_[(lit(p, n) * melt + snow_light(p[:, 0], p[:, 2]) * (1 - melt)) / 1.25, np.zeros(len(p))], np.stack([p[:, 0] - MID, np.full(len(p), 60.)], 1), f)
def landing(far):
    # the shoulder to land on: only what stands above the mountain is drawn, and it runs out into it over metres
    s = 3.4 if far else 2.1; X, Z = np.meshgrid(np.arange(-74, -9.9, s), np.arange(-8 - 8 * s, 74, s)); G = ground(X, Z); a, t = along(X, Z); Y = hill(X, Z); rough = np.clip(np.maximum(np.abs(t) - 5.2, BEHIND - 1 - a) / 3, 0, 1)
    lump = gaussian_filter(rng.normal(size=X.shape), 1.3 if far else 2.); lump /= lump.std(); wave = gaussian_filter(rng.normal(size=X.shape), 2. if far else 3.6); Y = Y + (lump * .22 + wave / wave.std() * .55) * rough; own = Y; E = Y - G; w = 1.6 + 1.8 * rough; Y = G + np.where(E > w, E, np.where(E > -w, (E + w) ** 2 / (4 * w), 0)); E = Y - G; on = (E > .014) & (Z < 72)
    grown = on.copy()
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): grown |= np.roll(np.roll(on, i, 0), j, 1)
    dz_, dx_ = np.gradient(G, s); wall = np.clip((np.hypot(dx_, dz_) - .8) / .5, 0, 1); wall = np.maximum.reduce([np.roll(np.roll(wall, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    Y = np.where(on, Y - np.maximum(Y - own - .5, 0) * wall, G - .12 - np.maximum(G - .12 - own - .3, 0) * wall); grid('Hill' + far * '_Far', X, Y, Z, grown, np.stack([X - MID, np.full(Z.shape, 60.)], -1), np.clip(E / 1.6, 0, 1))
# the lesson board: a slab of ice standing in the snow, a little to the side of whoever waits in the lane. Every player sees their own over their own lane (the page moves it), so it can be small
BOARDS = [dict(x=round(MID + (LANES / 2 - .5 - i) * APART + (-1 if i == 0 else 1) * 2.6, 2), y=PAD_Y + 1.95, z=round(START + 1.78, 2), yaw=(-1 if i == 0 else 1) * 45.) for i in range(LANES)]; BOARD_W, BOARD_H, KEYS_Y = 2.43, 1.88, -1.14
def board():
    """in its own metres round its middle, x to the right, z into the ice: flat in front, broken at the rim, a cap of snow and a heap at the foot"""
    X, T0, B0 = BOARD_W / 2 + .16, BOARD_H / 2 + .14, -4.2; e = np.array([(-X, B0), (-X - .05, -1.5), (-X + .03, -.7), (-X - .07, .1), (-X + .02, .7), (-X + .16, T0 - .02), (-.7, T0 + .10), (-.2, T0 + .02), (.35, T0 + .12), (X - .3, T0 + .04), (X - .02, .82), (X + .06, .2), (X - .04, -.6), (X + .06, -1.4), (X, B0)]); k = len(e)
    p, n, c, u, f = [], [], [], [], []; v = np.array([0, 0, -1.]); sun = np.array([.80, .84, .90])
    def put(q, m, l, y, t): b = sum(len(w) for w in p); q = np.array(q, float); m = np.broadcast_to(np.array(m, float), q.shape); t = np.array(t); g = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); t = np.where(((g * m[t].sum(1)).sum(1) < 0)[:, None], t[:, ::-1], t); p.append(q); n.append(m / np.linalg.norm(m, axis=1, keepdims=True)); c.append(np.c_[np.tile(np.array(l) / 1.25, (len(q), 1)), np.zeros(len(q))]); u.append(np.c_[q[:, 0], np.full(len(q), y)]); f.append(t + b)
    mid = (0, -.6); s = np.array([(x * .955, y - (.05 if y > 0 else 0)) for x, y in e]); put(np.r_[[(*mid, 0)], [(x, y, 0) for x, y in s]], v, sun * .55, 180., [(0, i + 1, (i + 1) % k + 1) for i in range(k)])      # 180: the face to read on, dark and calm
    for a, b, z0, z1 in ((s, e, 0, .07), (e, e, .07, .26)): put(np.r_[[(x, y, z0) for x, y in a], [(x, y, z1) for x, y in b]], np.tile(np.array([(x, y * 1.2, -.9 if z0 == 0 else 0) for x, y in e]), (2, 1)), sun, 140., [q for i in range(k - 1) for q in ((i, i + 1, i + k), (i + 1, i + k + 1, i + k))])
    xs = np.linspace(-X - .06, X + .06, 9); h = np.array([0, .10, .17, .20, .16, .19, .15, .08, 0]); base = np.interp(xs, e[5:10, 0], e[5:10, 1]) - .03; Q = np.stack([np.stack([xs, base + h * w - .05 * (w == 0), np.full(9, z)], 1) for z, w in ((-.07, 0), (-.05, .7), (.12, 1), (.30, .6), (.33, 0))]); put(Q.reshape(-1, 3), np.stack([np.stack([0 * xs, np.full(9, w), np.full(9, z)], 1) for z, w in ((-1, .1), (-.7, .7), (0, 1), (.7, .7), (1, .1))]).reshape(-1, 3), sun, 60., field(5, 9))
    # the heap at its foot lies on the snow as it falls away there, whichever way the board is turned
    low = lambda x, z: min(float(run_y(BOARDS[0]['z'] - x * q + z * .707)) for q in (.707, -.707)) - BOARDS[0]['y']; rings = [(0, .50), (.45, .42), (.8, .16), (1.12, -.30)]; m = 14; w = np.linspace(0, 2 * math.pi, m, False); H = [(0, low(0, .1) + .50, .12)]
    for a, h in rings[1:]: H += [(math.cos(q) * (X + .7) * a * (1 + .10 * math.sin(q * 3 + a * 4)), 0, .12 + math.sin(q) * 1.05 * a) for q in w]; H[-m:] = [(x, (low(x, z) if a > .5 else (low(x, z) + low(0, .1)) / 2) + h, z) for x, _, z in H[-m:]]
    H = np.array(H); t = [(0, i + 1, (i + 1) % m + 1) for i in range(m)] + [t for r in range(2) for i in range(m) for a, b in ((1 + r * m + i, 1 + r * m + (i + 1) % m),) for t in ((a, a + m, b), (b, a + m, b + m))]
    up = np.zeros_like(H); g = np.cross(H[[q[1] for q in t]] - H[[q[0] for q in t]], H[[q[2] for q in t]] - H[[q[0] for q in t]]); g *= np.sign(g[:, 1:2]); [np.add.at(up, [q[i] for q in t], g) for i in range(3)]; put(H, up, sun, 60., t)
    add('Board', *(np.concatenate(q) for q in (p, n, c, u, f)))
def cut():
    """how high First Thaw's own ground and the great mountain may stand where the ramp lies in the hillside (output/practice/cut.bin, one number a metre: x -60.., z -100..; 999 anywhere else). The ground's points lie 4 m apart, so whatever is nearer than that goes down, too; the skin's own rim covers 6 m"""
    k = 4 + 18; q = [SKIN[:, :k + 1:1].reshape(-1, 3)]; z, x = np.meshgrid(np.arange(BACK_Z, LIP - 4, 1.), np.linspace(MID - IN, MID + IN, 11)); q.append(np.stack([x.ravel(), run_y(z.ravel()), z.ravel()], 1)); q = np.concatenate(q); q = q[q[:, 1] < top(q[:, 0], q[:, 2]) + 1.2]; q = q[q[:, 2] < LIP - 4]
    y_, x_ = np.meshgrid(np.arange(BACK_Z, -87.7, -1.), np.arange(MID - 5, MID + 5.1, 1.)); q = np.concatenate([q, np.stack([x_.ravel(), np.full(x_.size, PAD_Y + .1), y_.ravel()], 1)])      # room for the cave behind the wall
    X, Z = np.meshgrid(np.arange(-60, 1.), np.arange(-100, -9.)); C = np.full(X.shape, 999.)
    for a, y, b in q: near = (np.abs(X - a) < 4.3) & (np.abs(Z - b) < 4.3); C[near] = np.minimum(C[near], y - .45)
    M = C.copy()      # two layers: the ground's, and the great mountain's, whose triangles are larger, so more of it goes round the cave
    for a, y, b in q[-x_.size:]: near = (np.abs(X - a) < 9) & (np.abs(Z - b) < 9); M[near] = np.minimum(M[near], y - .45)
    np.stack([C, M]).astype('<f4').tofile('output/practice/cut.bin'); low = top(X, Z) - C; print('cut: %d m2 go down, at most %.1f m' % ((low > 0).sum(), low.max()))

if __name__ == '__main__':
    for far in (False, True): run(far); nose(far); landing(far); mouth(far)
    cut(); board(); signs()
    with open('output/practice/shape.bin', 'wb') as o:
        o.write(struct.pack('<i', len(out)))
        for name, *arr, f in out:
            b = name.encode(); o.write(struct.pack('<i', len(b)) + b)
            for q in arr: o.write(struct.pack('<ii', *q.shape)); o.write(q.astype('<f4').tobytes())
            o.write(struct.pack('<ii', *f.shape)); o.write(f.astype('<i4').tobytes())
    places = [dict(x=round(MID + (LANES / 2 - .5 - i) * APART, 2), y=round(float(run_y(START - .9)), 2), z=START - .9) for i in range(LANES)]      # first the lane next to the terrace
    json.dump(dict(mid=MID, half=HALF, apart=APART, bend=BEND, turn=math.degrees(TURN), padY=PAD_Y, boardW=BOARD_W, boardH=BOARD_H, keysY=KEYS_Y, lip=LIP, lipY=LIP_Y, start=START, places=places, boards=BOARDS, back=BACK_Z, gate=[GATE, GATE_T, round(float(ground(*down(GATE, GATE_T))), 2)], up=math.degrees(UP), drop=math.degrees(DROP), round=R, rail=RAIL), open('output/practice/shape.json', 'w'), indent=1)
    size = sum(len(a) * 4 * (3 + 1 + 1 + 1) + len(f) * 6 for _, a, *_, f in out)
    for name, p, n, c, u, f in out:
        g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); bad = ((g * n[f[:, 0]]).sum(1) < 0); bad.any() and print('   wrong way round:', p[f[bad, 0]][:6].round(2).tolist(), 'area', (np.linalg.norm(g[bad], axis=1)[:6] / 2).round(4).tolist()); print(f'{name:12} points {len(p):5} triangles {len(f):5}  faces against their normals {int(((g * n[f[:, 0]]).sum(1) < 0).sum())}  empty {int((np.linalg.norm(g, axis=1) < 1e-6).sum())}  light {c.mean(0).round(2)}  y {p[:, 1].min():.1f}..{p[:, 1].max():.1f}')
    print('near', sum(len(q[-1]) for q in out if not q[0].endswith('_Far')), 'far', sum(len(q[-1]) for q in out if q[0].endswith('_Far')), 'about %.0f KB' % (size / 1024)); print('foot of the drop z %.1f y %.1f' % (FOOT, FOOT_Y), 'places', places)
