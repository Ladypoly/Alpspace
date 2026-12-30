"""The trick ramp beside the hut's terrace: a groomed snow run on a timber viaduct, a kicker with a carved front, a start house with a snow roof, and a shoulder of snow
growing out of the cliff to land on. Reads First Thaw's ground, writes output/practice/shape.bin (per mesh: name, points, normals, light and what it is, uv, faces) and
shape.json (the places the page and the builder need). Its light stands in the vertices: the mountain's own colours, its own sun, and the shade the ramp throws on itself. No bake.
Metres of the hut: x, y up, z out of the door. The jump is the one of output/practice/tower3.py (2.3 s in the air), only moved as a whole: output/practice/move4.py."""
import sys, struct, json, math; sys.path[:0] = ['tools/slopes', 'tools']
import numpy as np, first_thaw as ft
from scipy.ndimage import gaussian_filter
from PIL import Image
H = ft.load()['h']; ground = lambda x, z: ft.sample(H, np.asarray(x, float), np.asarray(z, float))
MID, APART, LANES, HALF = -28.4, 2.0, 5, 5.4          # five lanes of 2 m: a tumbling rider reaches .92 m to the side (tools/practice_reach.py). The first one flies 2.8 m outside the terrace's rail (x -21.6)
START, PAD_Y, LIP, LIP_Y, DROP, UP, R = -47.5, 21.5, -5.5, 2., math.radians(38), math.radians(32), 16.
FOOT = LIP - R * (math.sin(UP) + math.sin(DROP)); FOOT_Y = LIP_Y - R * (math.cos(DROP) - math.cos(UP))
TOP, TOP_Y, FALL = 17.5, -11.25, math.radians(31)      # the landing: where it begins, how high, how steep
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
    s, t = along(x, z); soft = lambda d, k, m: np.where(d < m / k / 2, d * d * k, m * d - m * m / k / 4); return hill_y(s) - soft(np.maximum(-t - 5.6, 0), .06, .52) - soft(np.maximum(TOP + .5 - s, 0), .06, .62) + soft(np.clip(t - 5.4, 0, 14), .05, .42)
light = np.asarray(Image.open('Assets/Alpspace/Thaw/ThawLight.png').convert('RGB'), float) / 255; light = np.where(light <= .04045, light / 12.92, ((light + .055) / 1.055) ** 2.4)
def snow_light(x, z):      # the mountain's own light at a place, as ThawGround reads it (the picture lies upside down)
    h, w = light.shape[:2]; u = np.clip((x + 1536) / 3072 * w, 0, w - 1).astype(int); v = np.clip(h - 1 - (z + 768) / 6144 * h, 0, h - 1).astype(int); return light[v, u] * 1.25
RIDGE, RIDGE_Y, EAVE_Y = -49., 27.55, 25.35      # the start house
roof_y = lambda z: RIDGE_Y - np.abs(np.asarray(z, float) - RIDGE) * (RIDGE_Y - EAVE_Y) / 3.4
def shade(p):
    """0 in the ramp's own shadow, 1 in the sun: a walk towards the sun, through the slab of the run and over the landing hill"""
    s = np.ones(len(p))
    for t in np.arange(.5, 34, .5):
        q = p + SUN * t; y = run_y(q[:, 2]); inside = (np.abs(q[:, 0] - MID) < HALF) & (q[:, 2] > START - 4) & (q[:, 2] < LIP) & (q[:, 1] < y - .02) & (q[:, 1] > y - .62); inside |= (np.abs(q[:, 0] - MID) < 6.4) & (np.abs(q[:, 1] - roof_y(q[:, 2]) - .2) < .3) & (np.abs(q[:, 2] - RIDGE) < 3.4)
        inside |= (q[:, 2] > TOP - 9) & (q[:, 0] > MID - 16) & (q[:, 1] < hill(q[:, 0], q[:, 2]) - .1) & (q[:, 1] > ground(q[:, 0], q[:, 2])); s = np.minimum(s, np.where(inside, 0., 1.))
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

def snow(far):
    # the run: flat across, a rounded shoulder, then down to the timber's edge
    zs = np.r_[-52.0, -51.4, np.arange(START - 1.2, START + 2, .8), np.arange(START + 3, FOOT - 1, 4.5 if far else 2.6), np.linspace(FOOT, LIP, 7 if far else 14)]; lanes = np.r_[-4.8:4.81:1.6] if not far else np.r_[-4.8, 0, 4.8]
    side = np.r_[5.12, HALF - .06, HALF + .02]; xs = np.r_[-side[::-1], lanes, side]; down = np.r_[.56, .22, .05, 0 * lanes, .05, .22, .56]; X, Z = np.meshgrid(MID + xs, zs); Y = run_y(Z) - np.broadcast_to(down, X.shape)
    lump = gaussian_filter(rng.normal(size=X.shape), 1.1); lump /= lump.std(); edge = np.clip((np.abs(X - MID) - 4.7) / .6, 0, 1); X = X + lump * .05 * edge * np.sign(X - MID); Y = Y + lump * .05 * edge
    grid('Run' + far * '_Far', X, Y, Z, np.ones(X.shape, bool), np.stack([X - MID, Z - LIP], -1))
    # its thick lip bulges over the carved front and hangs down unevenly
    x = MID + np.r_[-HALF, lanes if far else np.arange(-4.8, 4.81, .6), HALF]; k = len(x); hang = gaussian_filter(rng.normal(size=k), .8) * .22; hang = np.where(np.abs(x - MID) < 2.9, np.minimum(hang, 0), hang);   # nowhere over the name on the front
    prof = np.array([(0, 0), (-.07, .15), (-.27, .27), (-.47, .25), (-.62, .10)])[::2 if far else 1]; m = len(prof); end = np.where(np.arange(k) % (k - 1) == 0, 1., 0.)
    P = np.stack([np.stack([x, LIP_Y + dy * (1 + hang * (i / (m - 1)) * 2) - end * .22 * (1 - i / (m - 1)), np.full(k, LIP + dz) - end * dz * .6], 1) for i, (dy, dz) in enumerate(prof)]); a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); n = np.cross(b, a); n /= np.linalg.norm(n, axis=-1, keepdims=True); n *= np.sign(n[..., 2:3] + n[..., 1:2] * .5 + 1e-9)
    at = np.arange(m * k).reshape(m, k); q = at[:-1, :-1].ravel(), at[1:, :-1].ravel(), at[:-1, 1:].ravel(), at[1:, 1:].ravel(); P, n = P.reshape(-1, 3), n.reshape(-1, 3); add('Edge' + far * '_Far', P, n, lit(P, n) / 1.25, np.stack([P[:, 0] - MID, np.full(len(P), 40.)], 1), np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[2], q[1], q[3]], 1)]))
    # the shoulder to land on: only what stands above the mountain is drawn, and it runs out into it over metres
    s = 3.4 if far else 2.1; X, Z = np.meshgrid(np.arange(-58, -11.9, s), np.arange(-6, 62, s)); G = ground(X, Z); a, t = along(X, Z); Y = hill(X, Z); rough = np.clip(np.maximum(np.abs(t) - 5.2, TOP - 1 - a) / 3, 0, 1)
    lump = gaussian_filter(rng.normal(size=X.shape), 1.3 if far else 2.); lump /= lump.std(); wave = gaussian_filter(rng.normal(size=X.shape), 2. if far else 3.6); Y = Y + (lump * .22 + wave / wave.std() * .55) * rough; own = Y; E = Y - G; w = 1.6 + 1.8 * rough; Y = G + np.where(E > w, E, np.where(E > -w, (E + w) ** 2 / (4 * w), 0)); E = Y - G; on = (E > .014) & (Z < 60)
    grown = on.copy()
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): grown |= np.roll(np.roll(on, i, 0), j, 1)
    dz_, dx_ = np.gradient(G, s); wall = np.clip((np.hypot(dx_, dz_) - .8) / .5, 0, 1); wall = np.maximum.reduce([np.roll(np.roll(wall, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)])      # against the cliff the snow runs on into the rock at its own height: laid on the rock its last row stood up like torn paper
    Y = np.where(on, Y - np.maximum(Y - own - .5, 0) * wall, G - .12 - np.maximum(G - .12 - own - .3, 0) * wall); grid('Hill' + far * '_Far', X, Y, Z, grown, np.stack([X - MID, np.full(Z.shape, 60.)], -1), np.clip(E / 1.6, 0, 1))

# the lesson board hangs from the start house's eaves, a little to the side of whoever stands below: every player sees their own over their own lane (the page moves it), so it can be small
BOARDS = [dict(x=round(MID + (LANES / 2 - .5 - i) * APART + (-1 if i == 0 else 1) * 2.6, 2), y=23.7, z=-45.72, yaw=(-1 if i == 0 else 1) * 45.) for i in range(LANES)]; BOARD_W, BOARD_H, KEYS_Y = 2.43, 1.88, -1.14
NAVY, PINK, WHITE = np.array([.014, .019, .062]), np.array([.80, .10, .38]), np.array([.80, .84, .92]); LANE = np.array([[.05, .26, .72], [.95, .45, .03], [.80, .05, .30], [.03, .45, .20], [.35, .10, .62]])      # PracticeSnow.shader has the same five
def board():
    """in its own metres round its middle, x to the right, z into the wood; lit as it hangs: from the front, in the roof's shade"""
    global shade; was = shade; shade = lambda p: np.full(len(p), .9); w = Wood(); tall = BOARD_H / 6; X, Y = BOARD_W / 2, BOARD_H / 2
    for i in range(6): y = -Y + (i + .5) * tall; w.rail([(-X, y, .05), (X, y, .05)], .06, tall, ('beam_a', 'beam_c', 'beam_b')[i % 3], tint=.80, only=(1, 3), under=.95)
    w.rail([(-X - .14, Y + .08, .04), (X + .14, Y + .08, .04)], .13, .17, 'beam_a', caps=True, under=1.); w.rail([(-X - .06, -Y - .05, .04), (X + .06, -Y - .05, .04)], .10, .10, 'beam_a', caps=True, under=1.)
    for x in (-X - .03, X + .03): w.rail([(x, -Y, .04), (x, Y, .04)], .09, .10, 'beam_b', up=(0, 0, 1), under=1.)
    for x in (-.62, .62):      # the keys EASY AIR and BACK TO THE HUT hang below it on straps
        w.rail([(x - .54, KEYS_Y, .03), (x + .54, KEYS_Y, .03)], .05, .20, 'beam_c', caps=True, tint=1.05, under=1.)
        for u in (-.38, .38): w.rail([(x + u, KEYS_Y + .10, .035), (x + u, -Y - .09, .035)], .02, .05, 'iron', tint=.5, up=(0, 0, 1))
    hook = 25.16 - 23.7
    for x in (-X + .1, X - .1): w.rail([(x, Y + .15, .04), (0, hook, .04)], .035, .035, 'iron', sides=3, up=(0, 0, 1), tint=.6)
    w.rail([(0, hook - .04, .04), (0, hook + .10, .04)], .08, .08, 'iron', sides=6, up=(0, 0, 1), tint=.5); w.done('Board'); shade = was

def house(far):
    """the start house: four posts, a rail like the terrace's at the sides, boards behind, and a roof under thick snow"""
    w = Wood(); X, F, B = 5.72, -46.4, -51.7; deck = PAD_Y - .5
    for e in (-1, 1):
        for z in (F, B): top = float(roof_y(z)) - .16; w.rail([(MID + e * X, deck - .4, z), (MID + e * X, top, z)], .34, .34, 'log_a', sides=4 if far else 6, up=(0, 0, 1))
        w.rail([(MID + e * X, float(roof_y(F)) - .28, F + .5), (MID + e * X, float(roof_y(F)) - .28, B - .5)], .26, .30, 'beam_a', caps=not far)
        for z0, z1 in ((-52.3, RIDGE), (RIDGE, -45.7)):      # the gable's upright boards, cut along the roof
            c = np.linspace(max(z0, -51.9), min(z1, -46.2), 2 if far else 5)
            for a, b in zip(c, c[1:]):
                lo = float(roof_y(F)) - .13; q = [(MID + e * (X + .10), lo, a), (MID + e * (X + .10), lo, b), (MID + e * (X + .10), max(float(roof_y(b)) - .10, lo), b), (MID + e * (X + .10), max(float(roof_y(a)) - .10, lo), a)]; w.quad(q, (e, 0, 0), 'beam_c' if int(a * 9) % 2 else 'beam_a', paint=NAVY * 1.5)
                if not far: w.quad([(x - e * .10, y, z) for x, y, z in q], (-e, 0, 0), 'beam_a', tint=.7)
        w.peak(np.array([MID + e * (X + .13), float(roof_y(F)) + .10, RIDGE]), np.array([0, 0, -e * 1.]), np.array([e * 1., 0, 0]), 1.45, PINK, far)
        if far: continue
        for y, h in ((deck + .72, .12), (deck + 1.62, .20)): w.rail([(MID + e * X, y, F), (MID + e * X, y, B)], .13 if h < .2 else .20, h, 'beam_b' if h < .2 else 'log_b', sides=4 if h < .2 else 7)
        for a, b in ((F, (F + B) / 2), ((F + B) / 2, B)):
            for i, (y0, y1) in enumerate(((deck + .78, deck + 1.54), (deck + 1.54, deck + .78))): w.rail([(MID + e * (X + .05 - .10 * i), y0, a), (MID + e * (X + .05 - .10 * i), y1, b)], .07, .12, 'beam_c')
        w.rail([(MID + e * X, deck + .4, (F + B) / 2), (MID + e * X, deck + 1.66, (F + B) / 2)], .16, .16, 'beam_a', up=(0, 0, 1))
        w.rail([(MID + e * X, float(roof_y(F)) - 1.25, F), (MID + e * (X - 1.0), float(roof_y(F)) - .34, F)], .14, .18, 'beam_b', up=(0, 0, 1))      # a brace in the corner, clear of the way out
    n = 3 if far else 9
    for i in range(n): h = (float(roof_y(B)) - .2 - deck - .2) / n; w.rail([(MID - X, deck + .2 + (i + .5) * h, B), (MID + X, deck + .2 + (i + .5) * h, B)], .10, h, ('beam_a', 'beam_b', 'beam_c')[i % 3], only=(1, 3), tint=.8)
    for z in (F, B): w.rail([(MID - 6.25, float(roof_y(z)) - .25, z), (MID + 6.25, float(roof_y(z)) - .25, z)], .24, .30, 'beam_a', caps=not far)
    w.rail([(MID - 6.35, RIDGE_Y - .22, RIDGE), (MID + 6.35, RIDGE_Y - .22, RIDGE)], .22, .28, 'beam_b', caps=not far); w.rail([(MID - 6.25, 25.26, -45.72), (MID + 6.25, 25.26, -45.72)], .16, .20, 'beam_a', caps=not far)      # what the lesson boards hang from
    for e in (-1, 1):
        nrm = np.array([0, 3.4, e * (RIDGE_Y - EAVE_Y)]); nrm /= np.linalg.norm(nrm); k = 1 if far else 3
        for i in range(k): z = RIDGE + e * 3.4 * (i + .5) / k; w.rail([(MID - 6.35, float(roof_y(z)), z), (MID + 6.35, float(roof_y(z)), z)], math.hypot(3.4, RIDGE_Y - EAVE_Y) / k, .08, ('beam_a', 'beam_c', 'beam_b')[i], up=nrm, caps=not far, under=.9, only=(1, 2, 3))
        if not far:
            for x in np.linspace(-6.2, 6.2, 6): w.rail([(MID + x, RIDGE_Y - .12, RIDGE), (MID + x, EAVE_Y - .12, RIDGE + e * 3.4)], .12, .17, 'beam_b', only=(1, 2, 3))
    if not far:
        for i, c in enumerate(LANE): w.rail([(MID + (LANES / 2 - .5 - i) * APART - .62, 25.12, -46.24), (MID + (LANES / 2 - .5 - i) * APART + .62, 25.12, -46.24)], .05, .20, 'beam_a', caps=True, paint=c)      # whose lane is whose
        for e in (-1, 1): w.lantern(MID + e * 5.36, 24.62, -46.12, 1.15)
    w.done('House' + far * '_Far')
    # the snow on it, pulled thin at the rims
    xs = np.r_[-6.52, -6.42, -6.0, np.linspace(-4.5, 4.5, 2 if far else 7), 6.0, 6.42, 6.52]; zs = RIDGE + np.r_[-3.62, -3.52, -3.1, -1.7, -.5, 0, .5, 1.7, 3.1, 3.52, 3.62]; Xg, Z = np.meshgrid(MID + xs, zs); rim = np.minimum(np.clip((6.56 - np.abs(Xg - MID)) / .56, 0, 1), np.clip((3.66 - np.abs(Z - RIDGE)) / .56, 0, 1)); deep = np.sqrt(1 - (1 - rim) ** 2)
    lump = gaussian_filter(rng.normal(size=Xg.shape), 1.2); lump /= lump.std(); y = RIDGE_Y - np.sqrt((Z - RIDGE) ** 2 + .16) * (RIDGE_Y - EAVE_Y) / 3.4; grid('Roof' + far * '_Far', Xg, y + .02 + deep * (.46 + lump * .05) - .10 * (1 - deep), Z, np.ones(Xg.shape, bool), np.stack([Xg - MID, np.full(Xg.shape, 60.)], -1))
FEET = []      # where posts go into the ground: x, y, z
SCHOOL = dict(x=9.18, y=.80, z=3.05, yaw=97.); RAIL = dict(x=-19.36, y=1.62, z=-.36, yaw=225.)      # the plank PRACTISE under the board TRICK SCHOOL, and the one at the terrace's rail that says who did what
def signs():
    for name, at, wide, high in (('School', SCHOOL, .92, .28), ('Rail', RAIL, 2.3, .74)):
        w = Wood(); a = math.radians(at['yaw']); r, f = np.array([math.cos(a), 0, -math.sin(a)]), np.array([math.sin(a), 0, math.cos(a)]); c = np.array([at['x'], at['y'], at['z']]); w.rail([c - r * wide / 2 + f * .03, c + r * wide / 2 + f * .03], .045, high, 'beam_a', caps=True)
        for s in (-1, 1):
            foot, top = ((.0, high / 2 + .30) if name == 'School' else (-1.55, high / 2 - .06)); w.rail([c + r * s * wide * .36 + f * .085 + [0, foot, 0], c + r * s * wide * .36 + f * .085 + [0, top, 0]], .06, .07, 'beam_b', up=f, caps=True)
        w.done(name)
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

def timber(far):
    """a viaduct: bents at an even step, each with four posts, its girts at the same heights all along, one clean cross to a storey, iron straps where they meet"""
    w = Wood(); deck = lambda z: run_y(z) - .60; zz = np.r_[np.linspace(-51.9, START + .6, 2 if far else 3), np.linspace(START + 2, FOOT, 3 if far else 5), np.linspace(FOOT, LIP - .05, 5 if far else 8)[1:]]
    for x in (-4.7, -1.6, 1.6, 4.7): w.rail([(MID + x, deck(z) - .33, z) for z in zz], .26, .38, 'beam_b', under=.6, only=(1, 2, 3))
    cut = np.linspace(-HALF, HALF, 3 if far else 5)
    for i, (a, b) in enumerate(zip(cut, cut[1:])): w.rail([(MID + (a + b) / 2, deck(z) - .06, z) for z in zz], b - a, .12, ('beam_c', 'beam_a', 'beam_b')[i % 3], under=.55, tint=.9, only=(2,))
    for e in (-1, 1):      # a shaped board covers the deck's edge, with a painted line along it, and curls over at the lip
        zs = np.r_[zz, LIP + .16]; w.rail([(MID + e * (HALF + .04), run_y(min(z, LIP)) - .50 + (.05 if z > LIP else 0), z) for z in zs], .15, .60, 'beam_a', caps=not far); w.rail([(MID + e * (HALF + .13), run_y(min(z, LIP)) - .52 + (.05 if z > LIP else 0), z) for z in zs], .05, .17, 'beam_a', caps=not far, paint=PINK)
        if not far: w.rail([(MID + e * (HALF + .04), LIP_Y - .45 + .30 * math.sin(t) - .12, LIP + .16 + .42 * (1 - math.cos(t))) for t in np.linspace(0, 2.6, 6)], .15, .26, 'beam_a', caps=True)
    rows = []
    for z in (-51.7, -46.4, -41.7, -37.0, -32.3, -27.9, -20.4, -15.7, -11.0, -6.4):
        top = float(deck(z)) - .52; low = z > -24; P = []; w.rail([(MID - 5.7, top - .16, z), (MID + 5.7, top - .16, z)], .30, .34, 'beam_a', caps=not far, under=.7); cap = top - .33
        for x, lean in ((-4.75, -.085), (-1.6, -.02), (1.6, .02), (4.75, .085)):
            at = lambda y, x=x, lean=lean: x + lean * (cap - y); g = cap - 6
            for _ in range(8): g = float(ground(MID + at(g), z))
            w.rail([(MID + at(g - .5), g - .5, z), (MID + at(cap), cap, z)], .34, .34, 'log_b' if x < 0 else 'log_a', sides=4 if far else (5 if low else 6), up=(0, 0, 1), under=.75); P.append((at, g)); far or FEET.append((MID + at(g), g, z))
        ys = [y for y in ((-12.6, -5.6) if low else (cap - 5.4, cap - 10.8)) if y > max(P[0][1], P[3][1]) + 1.3 and cap - y > 1.6]; rows.append((z, P, cap, ys, low))
        foot = max(P[0][1], P[3][1]) + .45; lv = [foot] + sorted(ys) + [cap]; bow = lambda i, y: MID + P[i][0](y)
        for y0, y1 in zip(lv, lv[1:]):
            if y1 - y0 > 1.5: w.rail([(bow(0, y0 + .22), y0 + .22, z + .22), (bow(3, y1 - .22), y1 - .22, z + .22)], .10, .24, 'beam_c', under=.75); w.rail([(bow(0, y1 - .22), y1 - .22, z - .22), (bow(3, y0 + .22), y0 + .22, z - .22)], .10, .24, 'beam_b', under=.75)
        for y in ys:
            w.rail([(bow(0, y) - .45, y, z + .23), (bow(3, y) + .45, y, z + .23)], .12, .28, 'beam_a', caps=not far, under=.75)
            if not far:
                for i in (0, 3): w.rail([(bow(i, y), y + .26, z), (bow(i, y), y + .40, z)], .39, .39, 'iron', sides=6, up=(0, 0, 1), tint=.55)
                w.rail([(bow(0, y) + (bow(3, y) - bow(0, y)) / 2 - .28, y, z + .305), (bow(0, y) + (bow(3, y) - bow(0, y)) / 2 + .28, y, z + .305)], .03, .22, 'iron', caps=True, tint=.55)
        for i in () if far else (0, 3): w.rail([(bow(i, cap - .34), cap - .34, z), (bow(i, cap - .18), cap - .18, z)], .40, .40, 'iron', sides=6, up=(0, 0, 1), tint=.55)
    # down the run: girts from bent to bent on the outer posts, iron rods crossed between them
    for A, B in zip(rows, rows[1:]):
        for i in (0, 3):
            e = -1 if i == 0 else 1; x = lambda Q, y: MID + Q[1][i][0](y) + e * .20; same = A[4] == B[4]
            if same:
                a, b = sorted(A[3], reverse=True), sorted(B[3], reverse=True); n = min(len(a), len(b)); La, Lb = [A[2] - .3] + a[:n], [B[2] - .3] + b[:n]
                for ya, yb in zip(La[1:], Lb[1:]): w.rail([(x(A, ya), ya + .02, A[0]), (x(B, yb), yb + .02, B[0])], .10, .24, 'beam_b', under=.8)
                if not far:
                    for (a0, b0), (a1, b1) in zip(zip(La, Lb), zip(La[1:], Lb[1:])): w.rail([(x(A, a0), a0, A[0]), (x(B, b1), b1 + .2, B[0])], .05, .05, 'iron', sides=3, tint=.5); w.rail([(x(A, a1), a1 + .2, A[0]), (x(B, b0), b0, B[0])], .05, .05, 'iron', sides=3, tint=.5)
            else:      # over the cliff's edge: two struts carry the wide field
                m = (A[0] + B[0]) / 2; ym = float(deck(m)) - .55; w.rail([(x(B, -5.6) - e * .20, -5.6, B[0]), (MID + e * 4.72, ym, m - .15)], .24, .28, 'beam_a', under=.8); w.rail([(x(A, A[1][i][1] + .5) - e * .20, A[1][i][1] + .5, A[0]), (MID + e * 4.72, ym, m + .15)], .24, .28, 'beam_a', under=.8)
    # the kicker's front: a dark board with an arched foot, the lanes' five mountains and the ramp's name (tools/PracticeSigns.cs) on it
    zf = LIP - .02; X = np.linspace(-HALF, HALF, 9 if far else 27); top = LIP_Y - .56; ends = np.array([-HALF, -4.75, -1.6, 1.6, 4.75, HALF]); j = np.clip(np.searchsorted(ends, X, 'right') - 1, 0, 4); u = (X - ends[j]) / (ends[j + 1] - ends[j]); arch = np.where((j == 0) | (j == 4), .55 * np.where(j == 0, 1 - u, u) ** 2, .42 * np.sin(np.pi * u) ** .8); foot = LIP_Y - 2.75 + arch
    n = np.array([0, 0, 1.]); q = np.concatenate([np.stack([MID + X, np.full(len(X), top), np.full(len(X), zf)], 1), np.stack([MID + X, foot, np.full(len(X), zf)], 1)]); k = len(X); i = np.arange(k - 1); w.raw(q, np.tile(n, (2 * k, 1)), np.concatenate([np.stack([i, i + k, i + 1], 1), np.stack([i + 1, i + k, i + k + 1], 1)]), uv=np.stack([q[:, 0] / 2.2, .86 + .07 * (q[:, 1] - LIP_Y + 2.8) / 2.3 * 1.9], 1), paint=NAVY * 1.6)
    if not far:
        w.raw(q - [0, 0, .07], np.tile(-n, (2 * k, 1)), np.concatenate([np.stack([i, i + k, i + 1], 1), np.stack([i + 1, i + k, i + k + 1], 1)]), uv=np.stack([q[:, 0] / 2.2, .86 + .07 * (q[:, 1] - LIP_Y + 2.8) / 2.3 * 1.9], 1), tint=.7, under=.6); w.rail([(MID + a, b, zf + .02) for a, b in zip(X, foot)], .16, .15, 'beam_a')
        for e in (-1, 1): w.rail([(MID + e * (HALF - .06), foot[0] + .02, zf + .03), (MID + e * (HALF - .06), top + .1, zf + .03)], .15, .15, 'beam_a', up=(0, 0, 1))
    w.rail([(MID - HALF - .05, top + .02, zf + .04), (MID + HALF + .05, top + .02, zf + .04)], .18, .20, 'beam_a', caps=not far)
    for i, c in enumerate(LANE): w.peak(np.array([MID + (LANES / 2 - .5 - i) * APART, LIP_Y - 2.16, zf + .035]), np.array([1., 0, 0]), n, 1.12, c, far)
    w.done('Timber' + far * '_Far')
def chain():
    """poles along both sides, between them a string of small lamps and pennants in the lanes' colours; two lanterns mark the lip. Nobody can touch it: no collider"""
    w = Wood(); zs = [-41.7, -37.0, -32.3, -27.6, -22.9, -18.2, -13.5, -9.2]; up = {z: float(run_y(z)) + 1.35 for z in zs}
    for e in (-1, 1):
        x = MID + e * (HALF + .30); knots = [(x, 24.2, -46.24)] + [(x, up[z], z) for z in zs] + [(x, LIP_Y + 1.95, -5.75)]
        for z in zs: w.rail([(x, float(run_y(z)) - .85, z), (x, up[z] + .06, z)], .075, .075, 'log_b', sides=5, up=(0, 0, 1), caps=False)
        for a, b in zip(knots, knots[1:]):
            a, b = np.array(a), np.array(b); c = lambda t: a + (b - a) * t - [0, .42 * 4 * t * (1 - t), 0]; w.rail([c(t) for t in np.linspace(0, 1, 4)], .02, .02, 'iron', sides=3, tint=.35)
            for i, t in enumerate((.14, .32, .50, .68, .86)):
                if i % 2: q = c(t); w.ball(q - [0, .075, 0], .055, (1.25, .86, .42)); continue
                q, d = c(t), (b - a) / np.linalg.norm(b - a); o = rng.uniform(-.05, .05); T = np.array([q - d * .13, q + d * .13, q + [o, -.40, 0]]); m = np.array([1., 0, 0]); col = LANE[(i // 2 + int(-a[2])) % 5] if (i // 2 + int(-a[2])) % 6 < 5 else WHITE
                for sg in (1, -1): w.raw(T + m * sg * .003, np.tile(m * sg, (3, 1)), [[0, 1, 2]], paint=col, under=1.)
        w.rail([(x, LIP_Y - .95, -5.75), (x, LIP_Y + 2.35, -5.75)], .15, .15, 'log_a', sides=7, up=(0, 0, 1), caps=True); w.rail([(x, LIP_Y + 2.10, -5.75), (x, LIP_Y + 2.10, -5.30)], .07, .08, 'beam_b', caps=True); w.rail([(x, LIP_Y + 1.80, -5.75), (x, LIP_Y + 2.08, -5.42)], .05, .06, 'beam_b'); w.rail([(x, LIP_Y + 1.98, -5.36), (x, LIP_Y + 2.08, -5.36)], .02, .02, 'iron', sides=3, up=(0, 0, 1), tint=.4); w.lantern(x, LIP_Y + 1.58, -5.36, 1.0)
    w.done('Chain')
def feet():
    """snow heaped round every post: it goes into the mountain, not onto it"""
    P, N, U, F = [], [], [], []
    for x, g, z in FEET:
        if max(abs(float(ground(x + q, z + e)) - g) for q, e in ((.8, 0), (-.8, 0), (0, .8), (0, -.8))) > 1.1: continue      # no snow lies on the bare wall
        t = np.linspace(0, 2 * math.pi, 4, False) + rng.random(); far, near = .90 + .25 * rng.random(4), .20; dx, dz = np.cos(t), np.sin(t); lo = np.stack([x + dx * far, ground(x + dx * far, z + dz * far) - .06, z + dz * far], 1); up = np.stack([x + dx * near, np.full(4, g + .30 + .12 * rng.random()), z + dz * near], 1)
        k = len(P) * 8; P.append(np.concatenate([lo, up])); n = np.stack([dx * .3, np.ones(4), dz * .3], 1); N.append(np.tile(n / np.linalg.norm(n, axis=1, keepdims=True), (2, 1))); U.append(P[-1][:, [0, 2]] - [MID, -100]); i, j = np.arange(4), (np.arange(4) + 1) % 4; F.append(np.concatenate([np.stack([i, i + 4, j], 1), np.stack([j, i + 4, j + 4], 1)]) + k)
    P, N = np.concatenate(P), np.concatenate(N); c = np.where((np.arange(len(P)) % 8 < 4)[:, None], snow_light(P[:, 0], P[:, 2]), lit(P, N)); add('Feet', P, N, c / 1.25, np.concatenate(U), np.concatenate(F))

if __name__ == '__main__':
    for far in (False, True): snow(far); timber(far); house(far)
    chain(); board(); signs(); feet()
    with open('output/practice/shape.bin', 'wb') as o:
        o.write(struct.pack('<i', len(out)))
        for name, *arr, f in out:
            b = name.encode(); o.write(struct.pack('<i', len(b)) + b)
            for q in arr: o.write(struct.pack('<ii', *q.shape)); o.write(q.astype('<f4').tobytes())
            o.write(struct.pack('<ii', *f.shape)); o.write(f.astype('<i4').tobytes())
    places = [dict(x=round(MID + (LANES / 2 - .5 - i) * APART, 2), y=round(float(run_y(START - .9)), 2), z=START - .9) for i in range(LANES)]      # first the lane next to the terrace
    json.dump(dict(mid=MID, half=HALF, apart=APART, bend=BEND, turn=math.degrees(TURN), padY=PAD_Y, boardW=BOARD_W, boardH=BOARD_H, keysY=KEYS_Y, lip=LIP, lipY=LIP_Y, start=START, places=places, boards=BOARDS, feet=[[round(float(v), 2) for v in q] for q in FEET], school=SCHOOL, rail=RAIL), open('output/practice/shape.json', 'w'), indent=1)
    size = sum(len(a) * 4 * (3 + 1 + 1 + 1) + len(f) * 6 for _, a, *_, f in out)
    for name, p, n, c, u, f in out:
        g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); bad = ((g * n[f[:, 0]]).sum(1) < 0); bad.any() and print('   wrong way round:', p[f[bad, 0]][:6].round(2).tolist(), 'area', (np.linalg.norm(g[bad], axis=1)[:6] / 2).round(4).tolist()); print(f'{name:12} points {len(p):5} triangles {len(f):5}  faces against their normals {int(((g * n[f[:, 0]]).sum(1) < 0).sum())}  empty {int((np.linalg.norm(g, axis=1) < 1e-6).sum())}  light {c.mean(0).round(2)}  y {p[:, 1].min():.1f}..{p[:, 1].max():.1f}')
    print('near', sum(len(q[-1]) for q in out if not q[0].endswith('_Far')), 'far', sum(len(q[-1]) for q in out if q[0].endswith('_Far')), 'about %.0f KB' % (size / 1024)); print('foot of the drop z %.1f y %.1f' % (FOOT, FOOT_Y), 'places', places)
