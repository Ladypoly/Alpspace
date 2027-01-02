"""The trick ramp beside the hut's terrace, all of it snow, rock and ice: a chute between uneven banks down the hillside, a snowed-in nose of rock growing out of the cliff to jump from,
an ice cave in the wall behind the start where the tunnel comes out, a shoulder of snow to land on, and the tunnel itself, which is ridden: in at the foot of the landing, 385 m through
the mountain and out of the cave. Its line and speed are tools/practice_way.json. Reads First Thaw's ground, writes output/practice/shape.bin (per mesh: name,
points, normals, light and what it is, uv, faces) and shape.json (the places the page and the builder need). Fourth of the light: 0 snow, 1 bare rock; uv.y above 100 is ice.
Its light stands in the vertices: the mountain's own colours, its own sun, and the shade the ramp throws on itself. No bake. Metres of the hut: x, y up, z out of the door.
The flight: output/practice/big/plan.md."""
import os, sys, struct, json, math; sys.path[:0] = ['tools/slopes', 'tools']
import numpy as np, first_thaw as ft
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates, maximum_filter
from PIL import Image
TRY = os.environ.get('PRACTICE_TRY', ''); WAY = (TRY + '/tools/' if TRY else 'tools/') + 'practice_way.json'; OUT = TRY + '/out/' if TRY else 'output/practice/'      # a try writes nothing into the project
H = ft.load()['h']; ground = lambda x, z: ft.sample(H, np.asarray(x, float), np.asarray(z, float))
MID, APART, LANES, HALF = -28.4, 2.0, 5, 5.4          # five lanes of 2 m: a tumbling rider reaches .92 m to the side (tools/practice_reach.py). The first one flies 2.8 m outside the terrace's rail (x -21.6)
PAD_Y, LIP, LIP_Y, DROP, UP, R, END = 52., -40.6, 24., math.radians(44.968), math.radians(40), 17., 2.5      # END: the edge's last metres are straight, so a board leaves as steeply as they stand
BOW, BOW_Y = LIP - END * math.cos(UP), LIP_Y - END * math.sin(UP); FOOT = BOW - R * (math.sin(UP) + math.sin(DROP)); FOOT_Y = BOW_Y - R * (math.cos(DROP) - math.cos(UP))
START = round(FOOT - (PAD_Y - FOOT_Y) / math.tan(DROP), 1); BACK_Z = START - 16.; CAVE_Y = PAD_Y - 3.      # CAVE_Y: whoever rolls out of the cave climbs a little to the edge of the drop and is hardly faster there than one who starts from a stand; where the pad tips over, and the wall with the cave
TOP, TOP_Y, FALL, BEHIND = 12.76, -2.6, math.radians(33), 5.      # the landing: where it begins, how high, how steep
BEND, TURN = 13.5, 0.      # the flight and the fall of the snow go straight on: nobody is turned into the tunnel's mouth, it lies at the bottom of the snow
def along(x, z):
    """how far down the landing's own fall line, and how far to the right of its middle"""
    x, z = np.asarray(x, float) - MID, np.asarray(z, float) - BEND; return BEND + x * math.sin(TURN) + z * math.cos(TURN), x * math.cos(TURN) - z * math.sin(TURN)
SUN = np.asarray(ft.SUN, float); SUNL, SKYL = np.array([.86, .775, .64]), np.array([.175, .245, .40]); BACK = np.array([.40, .40, .42]); rng = np.random.default_rng(7)      # BACK: what the snow all round throws up at the timber

def run_y(z):
    """what the boards ride on, along the middle"""
    z = np.asarray(z, float); s = np.clip((z - FOOT) / R - math.sin(DROP), -1, 1); y = np.where(z < FOOT, FOOT_Y + (FOOT - z) * math.tan(DROP), FOOT_Y + R * (math.cos(DROP) - np.sqrt(1 - s * s))); y = np.where(z > BOW, BOW_Y + (z - BOW) * math.tan(UP), y); u = np.clip((START - 2.5 - z) / 12.5, 0, 1)
    return -np.logaddexp(-y * 2.2, -PAD_Y * 2.2) / 2.2 - (PAD_Y - CAVE_Y) * u * u * (3 - 2 * u)      # the pad rolls over into the drop
GATE_S, GATE_Y = 93., -43.; DZ, DY = GATE_S - 46.4, GATE_Y + 22.5      # the tunnel's mouth on that line, well behind the farthest landing (output/ramp2/plan.md); how far that is from where it first was
_hs = np.arange(-80, 200.01, .1)
def _fall(k): d = np.interp(_hs, [9., 12.5, 22., 40., 70., 84., 96., 120.], [0, .66 + k, .60 + k, .54 + k, .50 + k, .44 + k, .41, .41]); return TOP_Y - .63 - np.cumsum(d) * .1
_lo, _hi = -.3, .3
for _ in range(40): _m = (_lo + _hi) / 2; _lo, _hi = (_m, _hi) if np.interp(GATE_S, _hs, _fall(_m)) > GATE_Y else (_lo, _m)
_hy = _fall(_lo)
def hill_y(z):
    """down at once from the terrace's front edge and on, half a metre down for every metre, into the tunnel's mouth"""
    return np.interp(np.asarray(z, float), _hs, _hy)
def half(s): return np.interp(s, [14., 30., 52., 76., 88., 96.], [5.6, 9.5, 12.5, 11.5, 9.4, 9.])      # so far to either side the snow is open; then the banks begin
# --- the glacier: the landing breaks off towards the ramp as a wall of ice over a crevasse. Lines on the map, from the wall under the yard round the terrace's corner and out to the trees: its edge, its foot, the crevasse's other edge, where that runs out into the gully; and how deep the crevasse is there, 0 to 1 ---
RIM = np.array([(-9, -3.4), (-14, -3.5), (-17.6, -3.5), (-20.6, -1.2), (-22.8, 2.2), (-25.5, 5), (-30, 6.2), (-35, 5.8), (-38.6, 3.4), (-41.2, -.6), (-43.8, -5.2), (-46.6, -9.8), (-50, -14.5)], float)
TOE = np.array([(-9.5, -5.2), (-14.5, -5.6), (-18.6, -5.9), (-22.6, -3.2), (-24.9, -.2), (-27, 2), (-30.3, 3.2), (-33.8, 2.8), (-36, .8), (-38.4, -2.6), (-41.2, -6.6), (-44.6, -10.8), (-48.8, -15.2)], float)
BANK_ = np.array([(-10, -7), (-15, -7.6), (-19.4, -8.6), (-23.4, -7.6), (-26, -5.6), (-28, -3.6), (-30.2, -2.8), (-32.2, -3.2), (-33.6, -4.6), (-35.4, -7), (-38.4, -10), (-42.6, -13.2), (-47.4, -16.6)], float)
_was = RIM
RIM = np.array([(-9, -3.4), (-14, -3.5), (-17.6, -3.6), (-20.6, -4.3), (-23.4, -4.5), (-26.4, -4.4), (-30.4, -4.1), (-35.2, -2.2), (-39.6, 2.), (-43, -1.2), (-43.7, -6.5), (-44.5, -11.6), (-47.5, -18.6)], float)      # nearer to the ramp, so that with a fall like on the tracks the one who only rides over the edge comes down on snow as well. On the left the glacier comes round and looks at the terrace across the crevasse
TOE, BANK_ = TOE + RIM - _was, BANK_ + RIM - _was; TOE[8:12] = RIM[8:12] + [(2.2, -2.7), (3., -1.3), (3.1, -.1), (2.5, -.3)]
YARD_ = (RIM - _was) * .8 + np.array([(-10, -10), (-15.5, -11), (-20, -12.5), (-24, -12.5), (-26.6, -11.6), (-28.4, -10.6), (-30, -10.3), (-31, -10.5), (-31.6, -11.4), (-33, -13), (-36, -15.5), (-40.5, -18), (-46, -20.5)], float)
GULF = np.array([0, 0, .05, .55, 1, 1, 1, 1, 1, 1, .8, .3, 0])
def _curve(P, t): from scipy.interpolate import PchipInterpolator; return PchipInterpolator(np.arange(len(P)), P, axis=0)(t)
_rt = np.linspace(0, len(RIM) - 1, 400); _rp = np.r_[[(0, -3.2)], _curve(RIM, _rt), [(-58, -24)]]
_ux, _uz = np.meshgrid(np.arange(-70, 0, .5), np.arange(-45, 30, .5)); _q = np.stack([_ux, _uz], -1).reshape(-1, 1, 2); _a, _b = _rp[:-1][None], _rp[1:][None]
_k = np.clip(((_q - _a) * (_b - _a)).sum(-1) / np.maximum(((_b - _a) ** 2).sum(-1), 1e-9), 0, 1); _w = _q - _a - (_b - _a) * _k[..., None]; _d = np.hypot(_w[..., 0], _w[..., 1]); _j = _d.argmin(1); _i = np.arange(len(_j)); _e = (_b - _a)[0][_j]; _s = np.sign(_e[:, 0] * _w[_i, _j, 1] - _e[:, 1] * _w[_i, _j, 0]); _RD = (_d[_i, _j] * np.where(_s == 0, 1, _s)).reshape(_ux.shape)
_RD *= 1 if _RD[int((-20 + 45) / .5), int((-30 + 70) / .5)] > 0 else -1
def past_rim(x, z):
    """metres past the glacier's edge towards the ramp; less than nothing on the landing"""
    x, z = np.asarray(x, float), np.asarray(z, float); d = map_coordinates(_RD, [np.atleast_1d((z + 45) * 2).ravel(), np.atleast_1d((x + 70) * 2).ravel()], order=1, mode='nearest').reshape(np.shape(x + z)); return np.where(x > 0, -50., d)
def on_ice(x, z):
    """in the glacier's wall, its crevasse or so near that a tree would hang over it"""
    t = np.linspace(1.5, len(RIM) - 1.3, 60); a, b = _curve(RIM, t), _curve(BANK_, t); q = np.concatenate([a * (1 - u) + b * u for u in np.linspace(0, 1, 8)]); return (np.hypot(np.asarray(x, float)[..., None] - q[:, 0], np.asarray(z, float)[..., None] - q[:, 1]) < 2.4).any(-1)
def hill(x, z):
    """the landing: level under the terrace, clean across below it, falling away softly at the back. On both sides the snow rounds up into banks, on the left first into a long low drift with the
    gully behind it. They lead down into the tunnel's mouth"""
    s, t = along(x, z); soft = lambda d, k, m: np.where(d < m / k / 2, d * d * k, m * d - m * m / k / 4); y = hill_y(s); low_ = np.interp(s, [18., 30., 56., 74., 84., 92.], [0, 1.7, 2.4, 2.6, 4.4, 6.]); d = np.maximum(-t - half(s), 0); up = soft(d, .055, .95)
    left = np.maximum(-np.logaddexp(-up * 2, -low_ * 2) / 2 + np.logaddexp(0, -low_ * 2) / 2, 0); crest = np.sqrt(np.maximum(low_, 0) / .055) + 1.5; y = y + left - soft(np.maximum(d - crest, 0), .06, .62)
    y = y + soft(np.maximum(t - half(s), 0), .055, .95) * np.interp(s, [30., 44.], [0, 1]) - soft(np.maximum(BEHIND - s, 0), .06, .85) * np.clip((-37 - np.asarray(x, float)) / 7, 0, 1) + soft(np.clip(t - 5.4, 0, 14), .05, .42) * np.interp(s, [8., 14.], [1, 0]); y = -np.logaddexp(-y * 1.8, 2.3 * 1.8) / 1.8
    x, z = np.asarray(x, float), np.asarray(z, float); y = y - 2.1 * np.clip((2.4 - z) / 6.5, 0, 1.2) ** 1.5 * np.clip((-22.4 - x) / 3., 0, 1) * np.clip((x + 41.) / 3., 0, 1); m = np.clip((-39 - x) / 3.5, 0, 1) * np.clip((7 - z) / 9, 0, 1); m = m * m * (3 - 2 * m); ss = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); u = ss((np.minimum(13.9 + .685 * (x + 21.2), 2.3) - z) / 2.4) * ss((x + 40.) / 2.5); y = y - u * np.logaddexp(0, (y - (1.05 - .498 * (-21.2 - x))) * 2.5) / 2.5; return y * (1 - m) + m * (.45 * np.sin(x * .74 + z * .41) * np.sin(z * .93 - x * .33 + 1) - .3) + m * np.maximum(y, -1.15 - .034 * np.maximum(-47 - x, 0) ** 2 - soft(np.maximum(-9 - z, 0), .16, 2.6))      # the glacier's own back behind its wall on the left, just under the terrace's floor
light = np.asarray(Image.open('Assets/Alpspace/Thaw/ThawLight.png').convert('RGB'), float) / 255; light = np.where(light <= .04045, light / 12.92, ((light + .055) / 1.055) ** 2.4)
def snow_light(x, z):      # the mountain's own light at a place, as ThawGround reads it (the picture lies upside down)
    h, w = light.shape[:2]; u = np.clip((x + 1536) / 3072 * w, 0, w - 1).astype(int); v = np.clip(h - 1 - (z + 768) / 6144 * h, 0, h - 1).astype(int); return light[v, u] * 1.25
_P = np.fromfile('output/practice/big/probe.bin', '<f4').reshape(4, 221, 81)[0]; _P = np.where(_P < -900, -999., _P)      # the great mountain's mesh, measured from above every metre: x -70.., z -130..
def top(x, z):
    """what one sees of the hillside before anything is built: the ground or the great mountain over it"""
    x, z = np.asarray(x, float), np.asarray(z, float); i, j = np.clip(z + 130, 0, 219.99), np.clip(x + 70, 0, 79.99); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; q = np.stack([_P[a, b], _P[a + 1, b], _P[a, b + 1], _P[a + 1, b + 1]]); w = np.stack([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v])
    return np.maximum(ground(x, z), np.where((q > -900).all(0), (q * w).sum(0), -999.))
# --- whoever steers right flies as steeply as all the others, towards the terrace. Steep, so that a held jump hardly carries further; the broad soft bank on the right turns back who steers too far. Nothing steers them ---
IN, INR, BANK, WIDE = 4.9, 10., 4., 3.6                 # so far the run is flat, to the left and, towards the terrace, to the right; the banks begin. The right one's height and width
def inr(z): return 5.1 + (INR - 5.1) * np.clip((np.asarray(z, float) + 70) / (LIP + 70), 0, 1)      # the foot of the right bank: it opens towards the terrace
def side(x, z):
    """the bank on the right, along the whole run"""
    u = np.clip((np.asarray(x, float) - MID - inr(z)) / WIDE, 0, 1); return run_y(z) + BANK * u * u * (3 - 2 * u)
def shade(p):
    """0 in the ramp's own shadow, 1 in the sun: a walk towards the sun, through the nose, the hillside beside the cut and the landing hill"""
    s = np.ones(len(p))
    for t in np.r_[.5:12:.5, 12:46:1.]:
        q = p + SUN * t; x, y, z = q.T; g = ground(x, z); near = np.abs(x - MID); inside = (near < 5.) & (z > BACK_Z) & (z < LIP) & (y < run_y(z) - .15) & (y > g)
        inside |= (y < top(x, z) - .6) & ((near > 8.) | (z < BACK_Z - 1)) & (z < LIP + 2); inside |= (z > BEHIND - 22) & (x > MID - 40) & (y < hill(x, z) - 1.2) & (y > g) & (past_rim(x, z) < -.5); s = np.minimum(s, np.where(inside, 0., 1.))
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
def signs():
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
def strata(V):
    """how a face of rock is built: ledges of every length that rise and sink, run together and break off, bare stretches between them, and a few deep cracks. Returns how far the blocks stand out, how much snow lies there and how deep the cracks are, 0 to 1"""
    x, y, z = V[..., 0], V[..., 1], V[..., 2]; at = lambda a, b, c: np.stack([a, b, c], -1); flat = at(x, 0 * x, z); along = x + z
    tilt = .22 * noise(flat, 17., 1) + .10 * noise(V, 9., 2); q = y + tilt * 5. + 1.5 * noise(V * [1, .5, 1], 8.5) + .6 * noise(V * [1, .6, 1], 3.6, 2)      # the beds are bent and lie crooked
    step = 4.6 + 1.3 * noise(flat, 14., 2); w = q / step; n = np.floor(w); fall = w - n; own = noise(at(along, n * 7.3, 0 * x), 6.5, 1); thick = np.clip(.5 + .45 * own, 0, 1.3)      # a bed is thick here and runs out there
    shelf = np.clip((1 - fall) * 1.9, 0, 1) * thick; second = np.clip(noise(at(along * .8, q * 2.4, along * .2), 4.2, 2) - .55, 0, 1)
    snow = np.clip(np.maximum(np.clip(1 - np.abs(fall - .06) / (.10 + .16 * np.clip(own, 0, 1.2)), 0, 1) * np.clip(own * 1.5 + .25, 0, 1), second * 1.5), 0, 1) * np.clip(1.1 + .9 * noise(V, 8.5, 1), 0, 1)
    c = noise(at(along + tilt * y * 1.6, y * .16, 0 * x), 5.2, 2); crack = np.clip(1 - np.abs(c - .35) / .17, 0, 1) * np.clip(noise(at(along, y * .5, 0 * x + 9), 9., 1) * 1.6 + .5, 0, 1); return shelf, snow * (1 - crack), crack
ARCH_W, ARCH_H = 4.7, 5.6                              # the cave's mouth: half its width, its height
def rows(far): return np.r_[BACK_Z, BACK_Z + 2.4, np.arange(BACK_Z + 4.8, START - 2.2, 4.4 if far else 2.2), np.arange(START - 1.2, START + 2.1, 1.1 if not far else 3.2), np.arange(START + 3.4, FOOT - 1.4, 5.2 if far else 2.6), np.linspace(FOOT, LIP, 7 if far else 15)]
def cols(far): return np.r_[-IN, -3.2, -1.6, 0, 1.6, 3.2, INR] if not far else np.r_[-IN, 0, INR]
def normals(P, f):
    g = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); n = np.zeros_like(P)
    for i in range(3): np.add.at(n, f[:, i], g)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
def field(R_, C_, flip=False):
    a = np.arange(R_ * C_).reshape(R_, C_); q = a[:-1, :-1].ravel(), a[1:, :-1].ravel(), a[:-1, 1:].ravel(), a[1:, 1:].ravel(); f = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[2], q[1], q[3]], 1)]); return f[:, ::-1] if flip else f
def run(far):
    X, Z = np.meshgrid(MID + cols(far), rows(far)); X[:, -1] = MID + inr(Z[:, -1]); grid('Run' + far * '_Far', X, run_y(Z), Z, np.ones(X.shape, bool), np.stack([X - MID, Z - LIP], -1))
    if not far:      # what the boards ride on is the same snow in fine steps, a mesh of its own (RideRun): over the drawn one's rows a board at 15 m/s went across a kink ten times a second, and that shook the riders' hands
        z = np.r_[np.arange(BACK_Z, LIP - .2, .4), LIP]; X, Z = np.meshgrid(MID + np.r_[-IN, INR], z); X[:, -1] = MID + inr(Z[:, -1]); grid('RideRun', X, run_y(Z), Z, np.ones(X.shape, bool), np.stack([X - MID, Z - LIP], -1))
def edge(far):
    """once round the run, corner points several times with the direction turning: place, way out, how much of a front it is"""
    z, x = rows(far), MID + cols(far); k = 2 if far else 4; turn = lambda a, b: np.radians(np.linspace(a, b, k + 1)[1:-1]); P, N = [], []
    def put(px, pz, a): P.append((px, pz)); N.append((math.sin(a), math.cos(a)))      # a: 0 down the hill, 90 to the right
    for q in z: put(MID - IN, q, -math.pi / 2)
    for a in turn(-90, 0): put(MID - IN, LIP, a)
    for q in x: put(q, LIP, 0.)
    for a in turn(0, 90): put(MID + INR, LIP, a)
    for q in z[::-1]: put(MID + float(inr(q)), q, math.pi / 2)
    for a in turn(90, 180): put(MID + float(inr(BACK_Z)), BACK_Z, a)
    for q in np.r_[x[:-1], MID + float(inr(BACK_Z))][::-1]: put(q, BACK_Z, math.pi)
    for a in turn(180, 270): put(MID - IN, BACK_Z, a)
    P.append(P[0]); N.append(N[0]); return np.array(P), np.array(N)
TABLE, TABLE_Y = (0., 1.5, 3.2, 4.7, 5.2), (0., .32, .64, .74, .1)      # beyond the edge the snow goes on for a few metres, nearly level: whoever lets go a moment late still feels snow under them and is thrown up, as over a knoll on the mountains, not out over a drop
def profile(x, z, nx, nz, m):
    """from the run's edge outwards: over the bank, then up to the hillside where the run lies in it, or down the rock where it stands above it, and out onto the mountain. m points on the face. Returns d, y"""
    y0 = float(run_y(z)); front, back = max(nz, 0.) ** 2, max(-nz, 0.) ** 2 * (z < START); T = lambda d: float(top(x + nx * d, z + nz * d)); s = np.clip((LIP - z) / 9, 0, 1); b = (.25 + .85 * s * s * (3 - 2 * s)) * (1 + .30 * float(noise(np.array([x * 3, 0, z]), 7.))) * (1 - front) * (1 - back); w_ = max(nx, 0.) ** 2 * float(np.interp(z, [START - 4, START + 6], [0, 1]))      # the broad one on the right
    lip = front * .35; D = [0., .55 + .1 * front, 1.15 - .45 * front, 1.75 - .75 * front, 2.05 - 1.05 * front]; Y = [y0, y0 + .30 * b - .04 * front, y0 + .86 * b - .16 * front, y0 + b - .50 * front, y0 + .82 * b - 1.0 * front]; f2 = front * front; D, Y = [a * (1 - f2) + q * f2 for a, q in zip(D, TABLE)], [a * (1 - f2) + (y0 + q) * f2 for a, q in zip(Y, TABLE_Y)]; D, Y = [a * (1 - w_) + c * WIDE * w_ for a, c in zip(D, (0, .25, .5, .76, 1.))], [a * (1 - w_) + (y0 + BANK * c * c * (3 - 2 * c)) * w_ for a, c in zip(Y, (0, .25, .5, .76, 1.))]
    d0, y1 = D[-1], Y[-1]; h = T(d0 + 1.2) - y1; way = [(d0, y1)]
    if h > -.4:      # the hillside is higher: up to it, steeper the higher it is
        while way[-1][1] < T(way[-1][0]) and len(way) < 400:
            d, y = way[-1]; steep = 1.0 + .30 * np.clip(h, 0, 6) + .55 * (d - d0) + 11 * np.clip(back * 1.6 - .3, 0, 1); way.append((d + .15 / math.hypot(1, steep), y + .15 * steep / math.hypot(1, steep)))
        e = way[-1][0]; tail = [(e + 1.6, T(e + 1.6) + .10), (e + 3.6, T(e + 3.6) + .08), (e + 6.0, T(e + 6.) + .05), (e + 6.6, T(e + 6.6) - .7)]
    else:
        deep = np.clip((-h - 2.2) / 4, 0, 1); lean = 1.45 * (1 - deep) + .27 * deep; foot = 2.6 * deep
        d, y = d0 + deep * (.5 * w_ - .55 * (.4 + .6 * front) * (1 - w_)), y1 - deep * (1.2 - .75 * w_); way.append((d, y))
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
    r = np.arange(k); body = np.interp(r, [4, 7, 4 + m - 1, 4 + m + 2], [0, 1, 1, 0])[None]; wall = np.clip(np.abs(np.gradient(V[..., 1], axis=1)) / np.maximum(np.hypot(np.gradient(D, axis=1), np.gradient(V[..., 1], axis=1)), 1e-6) * 2.4 - 1.5, 0, 1); big, mid = noise(V, 5.2), noise(V * [1, 1.9, 1], 2.3, 1); tall = np.clip((np.abs(Y[:, 4 + m] - Y[:, 4]) - 2) / 5, 0, 1)[:, None]; shelf, bed, crack = strata(V)      # each block stands out below its ledge
    rib = noise(np.stack([V[..., 0], V[..., 1] * .22, V[..., 2]], -1), 3.1, 1); push = body * wall * (big * .7 + (np.abs(rib) - .6) * 1.15 + (np.abs(mid) - .6) * .45 + shelf * 1.5 - crack * 1.5) * (.25 + .75 * tall)
    cave = np.maximum(-N[:, 1], 0)[:, None] ** 8 * (V[..., 2] < START); mouth_ = cave * np.clip((8.5 - np.abs(V[..., 0] - MID)) / 2, 0, 1) * np.clip((CAVE_Y + 7.5 - V[..., 1]) / 2, 0, 1); push *= 1 - mouth_
    base = V; calm = np.ones(V.shape[:2]); f = field(*V.shape[:2])
    for _ in range(30):      # where the skin would fold over itself the rock stands out less, and at last the column is evened out
        V = base.copy(); V[..., 0] += N[:, :1] * push * calm; V[..., 2] += N[:, 1:] * push * calm; V[:, 5:-4, 1] += (noise(V, 1.7, 2) * .16 * body * (1 - mouth_) * calm)[:, 5:-4]; V[-1] = V[0]; p = V.reshape(-1, 3); n = normals(p, f); g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); area = np.linalg.norm(g, axis=1); bad = f[((g * n[f].sum(1)).sum(1) < .25 * area * np.linalg.norm(n[f].sum(1), axis=1)) & (area > 1e-4)]
        if not len(bad): break
        m_ = np.zeros(calm.size); m_[bad.ravel()] = 1; m_ = m_.reshape(calm.shape); m_[0] = m_[-1] = np.maximum(m_[0], m_[-1]); m_ = np.clip(gaussian_filter(m_, 1., mode=('wrap', 'nearest')) * 3, 0, 1); calm *= 1 - .4 * m_; e = m_[..., None] * .5 * (np.arange(k) > 4)[None, :, None] * (np.arange(k) < k - 4)[None, :, None] * (1 - mouth_[..., None]); base = base * (1 - e) + gaussian_filter(base, (1., 1., 0), mode=('wrap', 'nearest', 'nearest')) * e; base[-1] = base[0]
    print('nose: folds left', len(bad), 'after', _, V.reshape(-1, 3)[bad[:8, 0]].round(0).tolist() if len(bad) else '')
    p = V.reshape(-1, 3); f = field(*V.shape[:2]); n = normals(p, f); n = -n if n[1:k:1, 1].mean() < 0 else n; f = f if (np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]) * n[f[:, 0]]).sum() > 0 else f[:, ::-1]; nn = n.reshape(V.shape); nn[0] = nn[-1] = (nn[0] + nn[-1]) / np.linalg.norm(nn[0] + nn[-1], axis=-1, keepdims=True); nn[:, 0] = nn[:, 0] * .3 + [0, .7, 0]; nn /= np.linalg.norm(nn, axis=-1, keepdims=True); n = nn.reshape(-1, 3)
    # snow lies wherever it can: on ledges, and always on the bank, the foot and what runs out onto the mountain
    ledge = np.clip((.66 - .17 * noise(V * [1, 2.4, 1], 2.6, 2) - .10 * noise(V, 7.) - .60 * bed + .3 * crack - nn[..., 1]) / .2, 0, 1); col = r[None] * np.ones((len(P), 1)); rock = np.where(col < 5, 0, ledge) * np.clip(tall * 1.6 + (col > 4 + m), 0, 1)
    c = lit(p, n).reshape(V.shape); melt = np.interp(r, [4 + m, 4 + m + 1, k - 2], [0, .45, 1])[None, :, None]; c = c * (1 - melt) + snow_light(V[..., 0], V[..., 2]) * melt; deep_ = np.clip((G - V[..., 1]) / 3, 0, 1); c += (np.array([.17, .19, .23]) * (cave * np.clip(1.15 - (V[..., 1] - CAVE_Y) / 34, .3, 1))[..., None] + np.array([.10, .10, .11]) * (body * tall)[..., None]); c *= 1 - .35 * (deep_ * wall)[..., None]; c *= 1 - .5 * (crack * body * wall)[..., None]
    F = lambda q: ((np.abs(q[..., 0] - MID) / ARCH_W) ** 2.4 + (np.maximum(q[..., 1] - CAVE_Y, 0) / ARCH_H) ** 2.4) ** (1 / 2.4); w = F(p); wallp = (mouth_ * np.ones(V.shape[:2])).reshape(-1) > .5; near_ = wallp & (w > .62) & (w < 1.38); p[near_, 0] = MID + (p[near_, 0] - MID) / w[near_]; hi = near_ & (p[:, 1] > CAVE_Y); p[hi, 1] = CAVE_Y + (p[hi, 1] - CAVE_Y) / w[hi]
    f = f[~((F(p)[f] < 1.02).all(1) & (p[f][..., 2] < BACK_Z - .02).any(1) & (np.abs(p[f][..., 0] - MID) < ARCH_W * 1.02).all(1))]
    add('Nose' + far * '_Far', p, n, np.c_[c.reshape(-1, 3) / 1.25, rock.reshape(-1)], np.stack([np.full(len(p), 9.), np.full(len(p), 60.)], 1), f)
    if not far:
        global SKIN; SKIN = V; q = [i for i in range(len(P)) if N[i, 1] > .3]; I, J, K = [], [], []
        for i in q[:-1]:
            for u in rng.random(3):
                a = V[i, 4] * (1 - u) + V[i + 1, 4] * u; h, w_ = .35 + 1.5 * rng.random() ** 2, .05 + .06 * rng.random(); g = np.radians([90, 210, 330]); b = len(I); I += [(a[0] + math.cos(t) * w_, a[1] + .12, a[2] - .12 + math.sin(t) * w_) for t in g] + [(a[0], a[1] - h, a[2] - .12)]; J += [(math.cos(t), .1, math.sin(t)) for t in g] + [(0, -1., 0)]; K += [(b + (j + 1) % 3, b + j, b + 3) for j in range(3)]
        I, J, K = np.array(I), np.array(J), np.array(K); K = np.where(((np.cross(I[K[:, 1]] - I[K[:, 0]], I[K[:, 2]] - I[K[:, 0]]) * J[K].sum(1)).sum(1) < 0)[:, None], K[:, ::-1], K); add('Icicles', I, J, np.c_[lit(I, J) / 1.25, np.zeros(len(I))], np.stack([I[:, 0] - MID, np.full(len(I), 140.)], 1), K)
def above(p, f, X, Z):
    """how high a mesh lies over places on the map; -999 where it does not. What sinks into the ground at its edge does not count"""
    H = np.full(X.shape, -999.); t = p[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); t = t[(t[..., 0].max(1) > X.min()) & (t[..., 0].min(1) < X.max()) & (t[..., 2].max(1) > Z.min()) & (t[..., 2].min(1) < Z.max()) & (np.abs(n[:, 1]) > .12 * np.linalg.norm(n, axis=1))]
    for a, b, c in t:
        d = (b[0] - a[0]) * (c[2] - a[2]) - (b[2] - a[2]) * (c[0] - a[0])
        if abs(d) < 1e-9: continue
        u = ((X - a[0]) * (c[2] - a[2]) - (Z - a[2]) * (c[0] - a[0])) / d; v = ((b[0] - a[0]) * (Z - a[2]) - (b[2] - a[2]) * (X - a[0])) / d; i = (u >= -.01) & (v >= -.01) & (u + v <= 1.01); H[i] = np.maximum(H[i], (a[1] + u * (b[1] - a[1]) + v * (c[1] - a[1]))[i])
    return H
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
# --- the tunnel: ridden, no trick. Its floor's middle, one point a metre, from the foot of the landing through the mountain to the cave behind the start ---
_W = json.load(open(WAY)); F_ = np.array(_W['floor']); S_ = np.arange(len(F_), dtype=float); N_ = len(F_); T_ = np.gradient(F_, axis=0); T_ /= np.linalg.norm(T_, axis=1)[:, None]
R_ = np.stack([T_[:, 2], 0 * S_, -T_[:, 0]], 1); R_ /= np.linalg.norm(R_, axis=1)[:, None]; U_ = np.cross(T_, R_); U_ *= np.sign(U_[:, 1:2])      # right and up, never rolled
W_ = gaussian_filter(np.interp(S_, [0, 4, 9, 15, 30, N_ - 40, N_ - 10, N_ - 1], [11.6, 10.4, 8.9, 7.6, 6.1, 6.1, 5.2, 5.0]), 1.2, mode='nearest'); H_ = np.interp(S_, [0, 6, 30, N_ - 40, N_ - 10, N_ - 1], [9.4, 9.2, 9.0, 9.0, 6.3, 5.8]); CURB = 1.5      # half its width, its height; round all the way, so a board carves up its walls
FULL = 2. + 4. * np.clip(1 - S_ / 45, 0, 1) + 3. * np.clip(1 - (N_ - 1 - S_) / 45, 0, 1)      # 2: the lower half is as round as the upper; more: a flat floor with round corners, at both ends
def frame(q): return [np.stack([np.interp(q, S_, A[:, i]) for i in range(3)], -1) for A in (F_, R_, U_, T_)]
def near_way(p, last=70):
    """for places near the lower mouth: how far along the tunnel, how far to its right, how high over its floor"""
    k = np.concatenate([((q[:, None, [0, 2]] - F_[None, :last][..., [0, 2]]) ** 2).sum(-1).argmin(1) for q in np.array_split(p, max(1, len(p) // 4000))]); d = p - F_[k]; return k + (d * T_[k]).sum(1), (d * R_[k]).sum(1), (d * U_[k]).sum(1)
def arch(a, w, h): return np.cos(a) * w, h / 2 + np.sin(a) * h / 2      # a: 0 at the right wall, pi at the left one, both half way up
def section(a, w, h, p):
    """once round the ice: a from 0 at the right over the roof to the left and back under the board"""
    c, q = np.cos(a), np.sin(a); e = np.where(q < 0, 2 / p, 1.); return np.sign(c) * np.abs(c) ** e * w, h / 2 + np.sign(q) * np.abs(q) ** e * h / 2
def tunnel():
    """walls, roof and floor in one skin, seen from inside, in four pieces. uv.x runs once round, uv.y metres along; red: how high, green: how much floor, blue: daylight, fourth: which wall. What is ridden is the same
    skin without its lumps and in finer steps (Ride0..3): they only stand out where no board gets to"""
    lay = np.r_[np.linspace(0, math.pi, 9)[:-1], math.pi + np.linspace(0, math.pi, 14)]; s = np.r_[np.arange(0, N_ - 5, 2.86), N_ - 4.]; f0, r0, u0, _ = frame(s); w, h, pw = (np.interp(s, S_, q) for q in (W_, H_, FULL)); P, C, UV = [], [], []
    for i in range(len(s)):
        x, y = section(lay, w[i], h[i], pw[i]); x[-1], y[-1] = x[0], y[0]
        L = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; p = f0[i] + np.outer(x, r0[i]) + np.outer(y, u0[i]); o = np.outer(x / w[i] ** 2, r0[i]) + np.outer((y - h[i] / 2) / (h[i] / 2) ** 2, u0[i]); o /= np.maximum(np.linalg.norm(o, axis=1), 1e-6)[:, None]
        k = np.clip((y / h[i] - .62) / .25, 0, 1) * np.clip(s[i] / 8, 0, 1) * np.clip((N_ - 1 - s[i]) / 14, 0, 1); p = p + o * (.04 + (np.abs(noise(p, 11.)) * .34 + noise(p, 5., 1) * .07) * k)[:, None]; p[:, 1] -= np.interp(s[i], [0, 2.5], [.22, 0]) * (y < .3)
        P.append(p); UV.append(np.stack([L / L[-1], np.full(len(x), s[i])], 1)); day = max(math.exp(-s[i] / 11), .8 * math.exp(-(s[-1] - s[i]) / 8)); C.append(np.stack([y / h[i], np.clip(1 - y / 1.1, 0, 1), np.full(len(x), day), np.clip(.5 + x / w[i] * .5, 0, 1)], 1))
    P, C, UV = np.array(P), np.array(C), np.array(UV); m = P.shape[1]; p = P.reshape(-1, 3); f = field(len(s), m); mid = np.repeat(f0 + u0 * 4, m, 0); n = normals(p, f); n = n * np.sign(((mid - p) * n).sum(1).mean()); q = n.reshape(P.shape); q[:, 0] = q[:, -1] = q[:, 0] + q[:, -1]; n = q.reshape(-1, 3); n /= np.linalg.norm(n, axis=1)[:, None]; f = facing(p, n, f); cut_ = np.linspace(0, len(s) - 1, 5).round().astype(int)
    for k in range(4):
        i0, i1 = cut_[k] * m, (cut_[k + 1] + 1) * m; g = f[(f.min(1) >= i0) & (f.max(1) < i1)] - i0; add(f'Tunnel{k}', p[i0:i1], n[i0:i1], C.reshape(-1, 4)[i0:i1], UV.reshape(-1, 2)[i0:i1], g)
    lay = np.linspace(0, 2 * math.pi, 41); s = np.r_[np.arange(0, N_ - 1.5, 1.5), N_ - 1.]; f0, r0, u0, _ = frame(s); P = []
    for i in range(len(s)): x, y = section(lay, np.interp(s[i], S_, W_), np.interp(s[i], S_, H_), np.interp(s[i], S_, FULL)); P.append(f0[i] + np.outer(x, r0[i]) + np.outer(y, u0[i]))
    P = np.array(P); m = P.shape[1]; p = P.reshape(-1, 3); f = field(len(s), m); mid = np.repeat(f0 + u0 * 4, m, 0); n = mid - p; n /= np.linalg.norm(n, axis=1)[:, None]; f = facing(p, n, f); cut_ = np.linspace(0, len(s) - 1, 5).round().astype(int)
    for k in range(4): i0, i1 = cut_[k] * m, (cut_[k + 1] + 1) * m; g = f[(f.min(1) >= i0) & (f.max(1) < i1)] - i0; add(f'Ride{k}', p[i0:i1], n[i0:i1], np.ones((i1 - i0, 3)), np.zeros((i1 - i0, 2)), g)
def within(p, more=0.):
    """which places lie inside the tunnel (or so many metres round it)"""
    out_ = np.zeros(len(p), bool); lo, hi = F_.min(0) - 12, F_.max(0) + 12; j = np.nonzero(((p > lo) & (p < hi)).all(1))[0]
    for a in np.array_split(j, max(1, len(j) // 4000)):
        if not len(a): continue
        k = ((p[a][:, None] - (F_ + U_ * 3)[None]) ** 2).sum(-1).argmin(1); d = p[a] - F_[k]; s, t, h = (d * T_[k]).sum(1), (d * R_[k]).sum(1), (d * U_[k]).sum(1); out_[a] = (np.abs(s) < 1.2) & (h > -more - .1) & ((np.abs(t) / (W_[k] + more)) ** 2 + (np.maximum(h - H_[k] / 2, 0) / (H_[k] / 2 + more)) ** 2 < 1)
    return out_
def crossing(P, f, more=.5):
    """which triangles run through the tunnel"""
    w = np.array([(a, b, 8 - a - b) for a in range(9) for b in range(9 - a)]) / 8.; t = P[f]; hit = np.zeros(len(f), bool); near = np.nonzero(((t.max(1) > F_.min(0) - 10) & (t.min(1) < F_.max(0) + 10)).all(1))[0]; hit[near] = within(np.einsum('wk,tkc->twc', w, t[near]).reshape(-1, 3), more).reshape(-1, len(w)).any(1); return hit
STEP, KNOT0, KNOT1 = 4., -20., 4. * math.ceil((N_ + 19) / 4)      # the ride's knots: every 4 m, from the landing before the mouth to past the start's line
def knots():
    """for the ride's graph: places on the snow STEP apart, how fast there the wind blows"""
    out_ = []
    for s in np.arange(KNOT0, KNOT1 + 1, STEP):
        if s < 0: p = F_[0] + T_[0] * s; p[1] = F_[0, 1] + float(hill(p[0], p[2]) - hill(F_[0, 0], F_[0, 2]))      # on the landing's snow
        elif s <= N_ - 1: p = np.array([np.interp(s, S_, F_[:, i]) for i in range(3)])
        else: z = F_[-1, 2] + s - (N_ - 1); p = np.array([MID, float(run_y(min(z, START - .9))), z])      # level past the line, or the curve would dive before it
        out_.append([round(float(q), 3) for q in p] + [round(float(np.interp(s, S_, _W['speed'])), 2), 1.])
    return dict(step=STEP, first=KNOT0, end=N_ - 1, stop=round(N_ - 1 + (START - .9) - F_[-1, 2], 2), knots=out_)
# --- First Thaw's own ground where the tunnel goes in: its points lie 4 m apart, some go down to the landing's height and some go altogether (ThawGround.shader, ThawBuild) ---
GX, GZ = np.arange(-64, 5, 4.), np.arange(4, 149, 4.)
def opening():
    """the ground's own points round the mouth: how high each may stand, and which are gone"""
    global LOW, GONE; X, Z = np.meshgrid(GX, GZ); G = ground(X, Z); s, t, h = (q.reshape(X.shape) for q in near_way(np.stack([X, G, Z], -1).reshape(-1, 3))); w = np.interp(s, S_, W_); room = (Z > 26) & (s < 40); near = np.abs(np.where(s < 0, X - MID, t)) < np.where(s < 0, half(Z), w) + np.where(((X > MID) | (s > -14)) & (s < 3.5), 7.6, np.where(s < -12, 7., 5.))      # its triangles are 4 m wide; what they leave open the cave's own rock covers
    hl = np.minimum(hill(X, Z) - .6, G); LOW = np.where(room & near & (s <= 3.5), hl, G); GONE = room & (s > 3.5) & (np.abs(t) < w + np.where(s < 26, 4.6, 2)) & (h > -4) & (h < np.interp(s, S_, H_) + np.where(s < 26, 7, 2.5))
    y_ = np.full(X.size, F_[0, 1])
    for _ in range(6): s2, u2, _h = near_way(np.stack([X.ravel(), y_, Z.ravel()], -1)); y_ = np.interp(s2, S_, F_[:, 1])
    s2, u2, y_ = (q.reshape(X.shape) for q in (s2, u2, y_)); GONE |= (s2 > 2.5) & (s2 < 22) & (Z < 72 + DZ) & (np.abs(u2) < np.interp(s2, S_, W_) + 4.6) & (G > y_ - 4)
    keep = lambda j, i: crossing(np.stack([X, np.where(GONE, G, LOW), Z], -1).reshape(-1, 3), np.array([t_ for v in (j - 1, j) for u in (i - 1, i) if 0 <= v < len(GZ) - 1 and 0 <= u < len(GX) - 1 for m in [v * len(GX) + u] for t_ in ((m, m + 1, m + len(GX) + 1), (m, m + len(GX) + 1, m + len(GX))) if j * len(GX) + i in t_ and all(not GONE.ravel()[q] or q == j * len(GX) + i for q in t_)] or [(0, 0, 0)]), .5).any()
    for j, i in sorted(np.argwhere(GONE & (s2 > 4)).tolist(), key=lambda q: -abs(float(u2[q[0], q[1]]))):      # only what the tunnel needs stays open: a hole beside the rock over the mouth would show its ice, and swallow a rider passing by
        if G[j, i] > y_[j, i] + 1 and not keep(j, i): GONE[j, i] = False; LOW[j, i] = G[j, i]
    LOW = np.where(GONE, np.minimum(G, hill(X, Z)), LOW); print('ground: lowered', int((LOW < G - .01).sum()), 'open at', [(int(a), int(b)) for a, b in zip(X[GONE], Z[GONE])]); return np.where(LOW < G - .01, LOW, 999.), GONE
def low(x, z):
    """the ground's triangles as they are then (ThawKit.hlsl Field), nothing where it is open"""
    x, z = np.asarray(x, float), np.asarray(z, float); u, v = np.clip((x - GX[0]) / 4, 0, len(GX) - 1.001), np.clip((z - GZ[0]) / 4, 0, len(GZ) - 1.001); i, j = u.astype(int), v.astype(int); fx, fz = u - i, v - j; g = np.where(GONE, np.nan, LOW); r = fx > fz
    a, d, b = g[j, i], g[j + 1, i + 1], np.where(r, g[j, i + 1], g[j + 1, i]); return np.where(r, a + (b - a) * fx + (d - b) * fz, a + (b - a) * fz + (d - b) * fx)
def flank(far):
    """rock and snow over the steep side towards the yard, from the terrace down to the mouth: 4 m triangles stood there, bare and flat"""
    d = 3. if far else 1.4; X, Z = np.meshgrid(np.arange(-21, -2.9, d), np.arange(15, 90.1, d)); Y = low(X, Z); Yo = np.where(np.isnan(Y), ground(X, Z), Y); a = np.stack([low(X + e, Z + g) for e, g in ((1.6, 0), (-1.6, 0), (0, 1.6), (0, -1.6))]); steep = np.nanmax(np.abs(np.nan_to_num(a, nan=-999.) - Yo) * (~np.isnan(a)), 0) / 1.6; fresh = np.abs(np.where(np.isnan(Y), 0, Y) - ground(X, Z)) > .05
    wide = int(round(3 / d)); near = distance_transform_edt(~(fresh | np.isnan(Y))) * d < 13; on = np.clip((steep - .75) / .6, 0, 1) * near; on = np.maximum.reduce([np.roll(np.roll(on, i, 0), j, 1) for i in range(-wide // 2, wide // 2 + 1) for j in range(-wide // 2, wide // 2 + 1)]); k = np.clip(gaussian_filter(on, 1.2 / d) * 1.5, 0, 1) * np.clip((Z - 15) / 5, 0, 1) * np.clip((90 - Z) / 4, 0, 1) * np.clip((-3 - X) / 4, 0, 1); own = np.clip((k - .25) / .45, 0, 1)
    P = np.stack([X, Yo, Z], -1); Q = np.stack([X, Yo * (1 - own) + gaussian_filter(Yo, 1.1 / d) * own, Z], -1); gz, gx = np.gradient(gaussian_filter(Yo, 1.9 / d), d); n = np.stack([-gx, 1 + 0 * gx, -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    big, mid = noise(Q, 5.4), noise(Q * [1, 1.7, 1], 2.4, 1); q_ = Q[..., 1] / 3.1 + noise(Q * [1, .3, 1], 6., 2) * .4; shelf = np.clip((1 - (q_ - np.floor(q_))) * 1.8, 0, 1); rib = noise(Q * [1, .22, 1], 3.3, 1); push = k * (.55 + .55 * big + (np.abs(rib) - .5) * .8 + (np.abs(mid) - .5) * .35 + shelf * .8); V = Q + n * np.maximum(push, 0)[..., None]
    for _ in range(40):      # nowhere may the old ground look through
        g = low(V[..., 0], V[..., 2]); d_ = g + .16 - V[..., 1]; bad = (d_ > 0) & (k > .22); V = V + n * np.where(bad, .10, 0)[..., None]
        if not bad.any(): break
    V[..., 1] -= np.clip(.24 - k, 0, 1) * 5; s, t, h = (q.reshape(X.shape) for q in near_way(V.reshape(-1, 3))); w = np.interp(s, S_, W_)
    V[..., 1] = np.minimum(V[..., 1], np.interp(s, S_, F_[:, 1]) - .5 + np.maximum(np.abs(t) - w + .4, 0) * 4.5 + np.maximum(-3 - s, 0) * 2 + np.maximum(s - 1, 0) * 9)      # a bank of snow that ends at the floor's corner, no broken edge before the ice
    s, t, h = (q.reshape(X.shape) for q in near_way(V.reshape(-1, 3))); w, hh = np.interp(s, S_, W_), np.interp(s, S_, H_); free = (k > .06) & (V[..., 0] > MID + half(V[..., 2]) - np.where(V[..., 1] > hill(V[..., 0], V[..., 2]) + .1, .3, 2.5)) & ~((s > .3) & (h > -3) & ((t / (w + .5)) ** 2 + (np.maximum(h - CURB, 0) / (hh - CURB + .5)) ** 2 < 1))      # never into the tunnel
    p, f, nn, _ = pick(V, free); y = nn[:, 1]; snow = snow_light(p[:, 0], p[:, 2]); m = np.clip((k[free_used(free)] - .15) / .4, 0, 1)[:, None]; c = lit(p, nn) + np.array([.07, .075, .085]); rock = np.clip((.70 - y + noise(p, 3., 2) * .10) / .22, 0, 1) * m[:, 0]; add('Flank' + far * '_Far', p, nn, np.c_[(c * m + snow * (1 - m)) / 1.25, rock * np.clip((p[:, 2] - 28) / 10, 0, 1)], np.stack([np.full(len(p), 9.), np.full(len(p), 60.)], 1), f)
def scarp(far):
    """the step in the hillside behind the gully at the terrace's back, and round the corner the wall under the yard as far as the glacier: they stood there bare and flat, as 4 m triangles. The same blocks, ledges and snow as on the nose above. Edge and foot stay where they are"""
    d = 2.8 if far else 1.25; m = 8 if far else 17; xs, zs = np.arange(-60., -24, d), np.arange(-17.5, -.9, d); turn = np.linspace(0, math.pi / 2, 7 if far else 15)
    A = np.r_[np.c_[xs, 0 * xs - 35], np.c_[-23.5 + 15 * np.sin(turn), -18.5 - 16.5 * np.cos(turn)], np.c_[0 * zs - 8.5, zs]]; B = np.r_[np.c_[xs, 0 * xs - 19], np.c_[-23.5 + .6 * np.sin(turn), -18.5 - .6 * np.cos(turn)], np.c_[np.interp(zs, [-13, -9, -6, -3.5], [-23.5, -20, -17.4, -15]), zs]]; V = np.zeros((len(A), m, 3)); u = np.linspace(0, 1, 170); deeper = np.where(np.arange(len(A)) >= len(xs) + len(turn), np.interp(A[:, 1], [-15, -11, -3], [0, 9, 15]), 0); under_ = np.zeros((len(A), m), bool)      # beside the glacier it goes on down into the crevasse
    for i in range(len(A)): w = A[i][None] * (1 - u[:, None]) + B[i][None] * u[:, None]; y_ = top(w[:, 0], w[:, 1]); w = np.r_[w, w[-1:] + [-.6, 0]]; y_ = np.r_[y_, y_[-1] - deeper[i]]; s_ = np.r_[0, np.cumsum(np.sqrt((np.diff(w, axis=0) ** 2).sum(1) + np.diff(y_) ** 2))]; t = np.linspace(0, s_[-1], m); under_[i] = (t > s_[-2] - .6) & (deeper[i] > .1); V[i] = np.stack([np.interp(t, s_, w[:, 0]), np.interp(t, s_, y_), np.interp(t, s_, w[:, 1])], -1)
    V = gaussian_filter(V, (1.1, .8, 0), mode='nearest'); f = field(len(A), m); n = normals(V.reshape(-1, 3), f); n = (-n if n[:, 1].mean() < 0 else n).reshape(V.shape); q = np.arange(len(A)); ends = np.clip((A[:, 0] + 60) / 7, 0, 1) * np.where(q >= len(xs) + len(turn), np.clip((-.9 - A[:, 1]) / 2, 0, 1), 1)
    k = gaussian_filter(maximum_filter(np.clip((.80 - n[..., 1]) / .25, 0, 1), (3, 3 if far else 7)), (1., .7)) * ends[:, None]; shelf, bed, crack = strata(V)
    push = k * np.maximum(.55 + noise(V, 5.2) * .5 + (np.abs(noise(V * [1, .22, 1], 3.1, 1)) - .5) * .7 + (np.abs(noise(V * [1, 1.9, 1], 2.3, 1)) - .5) * .35 + shelf * 1.3 - crack * 1.1, .3); out_ = n * [1, .25, 1]; V = V + out_ * push[..., None]; level = np.stack([n[..., 0], n[..., 2]], -1); level /= np.maximum(np.linalg.norm(level, axis=-1, keepdims=True), 1e-6)
    for _ in range(40):      # nowhere may the old ground look through
        g = np.maximum(top(V[..., 0], V[..., 2]), top(V[..., 0] - level[..., 0] * .3, V[..., 2] - level[..., 1] * .3) - .3); bad = (V[..., 1] < g + .12) & (k > .15) & ~under_
        if not bad.any(): break
        V = V + out_ * np.where(bad, .12, 0)[..., None]
    for _ in range(0 if far else 8):      # no fold: where faces turn over, the skin is evened out
        p = V.reshape(-1, 3); nn = normals(p, f); g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); over = f[(g * nn[f].sum(1)).sum(1) < .2 * np.linalg.norm(g, axis=1) * np.linalg.norm(nn[f].sum(1), axis=1)]
        if not len(over): break
        e = np.zeros(len(p)); e[over.ravel()] = 1; e = np.clip(gaussian_filter(e.reshape(k.shape), 1.) * 3, 0, 1)[..., None] * .7; V = V * (1 - e) + gaussian_filter(V, (1., 1., 0), mode='nearest') * e
    V[..., 1] = np.where((k > .15) | under_, V[..., 1], np.minimum(V[..., 1], top(V[..., 0], V[..., 2])) - (.05 + 4. * np.clip(.12 - k, 0, .12))); p = V.reshape(-1, 3); nn = normals(p, f); up = nn[:, 1].mean() > 0; nn, f = (nn, f) if up else (-nn, f[:, ::-1]); nn = nn.reshape(V.shape)
    ledge = np.clip((.66 - .17 * noise(V * [1, 2.4, 1], 2.6, 2) - .10 * noise(V, 7.) - .55 * bed + .3 * crack - nn[..., 1]) / .2, 0, 1); w = np.clip((k - .12) / .4, 0, 1); c = (lit(p, nn.reshape(-1, 3)).reshape(V.shape) + .10) * (1 - .5 * crack)[..., None] * w[..., None] + snow_light(V[..., 0], V[..., 2]) * (1 - w[..., None])
    f = f[(k.reshape(-1)[f] > .02).any(1)]; use, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); i = [j for j, o in enumerate(out) if o[0] == 'Flank' + far * '_Far'][0]; o = out[i]; out[i] = (o[0], np.r_[o[1], p[use]], np.r_[o[2], nn.reshape(-1, 3)[use]], np.r_[o[3], np.c_[c.reshape(-1, 3) / 1.25, (ledge * w).reshape(-1)][use]], np.r_[o[4], np.stack([np.full(len(use), 9.), np.full(len(use), 60.)], 1)], np.r_[o[5], f + len(o[1])]); print('scarp', len(f), 'triangles, under the ground at', int(bad.sum()), 'folds', 0 if far else len(over))
CALM = [('terrace', 10., -5.4, 4.9, 5.1), ('flight', 6.15, -9.2, 2.9, 3.1), ('edge', 4.6, -12., 2.1, 2.1)]      # calm clear faces in the ice: where along the lines above, how high, half their height and width
LEDGE = -9.7      # the snow that has drifted against the foot of the terrace's face
FINS = [(2.7, -7.5, 1.5), (3.35, -5.6, 1.9), (3.95, -8.6, 1.3), (5.35, -7.2, 1.8), (6.95, -6.2, 2.1), (7.5, -9.5, 1.5), (8.35, -7.6, 1.6)]      # sharp broken fins that stand out of the wall at its cracks: where along the lines above, how high, how far out at the foot
def creased(p, n, f, turn):
    """points of their own where faces meet at more than `turn` degrees: broken edges stay edges, everything else stays round"""
    g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); u = g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); by = [[] for _ in range(len(p))]; c = math.cos(math.radians(turn)); src, N, F = [], [], np.zeros_like(f)
    for i, t in enumerate(f):
        for k in range(3): by[t[k]].append((i, k))
    for v, l in enumerate(by):
        if not l: continue
        if turn_free[v]: src.append(v); N.append(n[v]); [F.__setitem__((i, k), len(src) - 1) for i, k in l]; continue
        left = [i for i, _ in l]; groups = []
        while left:      # faces that agree with one another share a point
            a = max(left, key=lambda i: (g[i] ** 2).sum()); m = g[a].copy(); grp = [a]; left.remove(a); more = True
            while more:
                more = False
                for i in list(left):
                    if u[i] @ m >= c * np.linalg.norm(m): grp.append(i); m = m + g[i]; left.remove(i); more = True
            groups.append((set(grp), m / max(np.linalg.norm(m), 1e-9)))
        for grp, m in groups: src.append(v); N.append(m); [F.__setitem__((i, k), len(src) - 1) for i, k in l if i in grp]
    return np.array(src), np.array(N), F
def glacier(far):
    """the landing's snow breaks off as a wall of ice: a cornice with icicles, broken blocks and towers, the crevasse at their foot and its other side, which runs out into the gully. One skin; what of it is snow goes to the ramp's own snow, the ice is a mesh for itself. Its colours, for AlpGlacier.shader: r how clear and deep the ice is, 0 snow; g how bright it stands there, sun, sky and shade in one; b the sun that shines through thin ice; a 1, the side one sees. uv: metres along, to the right for whoever looks at the wall, metres up along its bent layers"""
    global ICE, ICE_T, FACES, turn_free; rs = np.random.default_rng(31); calm_at = [c[1] for c in CALM]
    length = np.r_[0, np.cumsum(np.hypot(*np.diff(_curve(RIM, _rt), axis=0).T))]; at_s = lambda v: np.interp(v, length, _rt); total = length[-1]; e = [2.]
    while e[-1] < total - 3: e.append(e[-1] + rs.choice([1.3, 1.7, 2.4, 3.4, 5.2]) * rs.uniform(.9, 1.15))      # slivers beside broad walls
    at_c = np.interp(calm_at, _rt, length); e = sorted([v for v in e if (np.abs(at_c - v) > (6.6, 4.6, 3.8)).all()] + [c + a * b for c, b in zip(at_c, (5.5, 3.5, 2.5)) for a in (-1, 1)]); e = [v for i, v in enumerate(e) if i == 0 or v - e[i - 1] > .9]; per = 1.9 if far else 1.; nb = len(e) + 1; gap = rs.uniform(.22, .55, nb)      # where the blocks part: never through a calm face
    S_s, crack = [], []
    for i, (a, b) in enumerate(zip([0.] + e, e + [total])):
        a_, b_ = a + (gap[i - 1] if a else 0), b - (gap[i] if b < total else 0); n = max(2, int(round((b_ - a_) / (per * (.78 if not far and a_ < at_c[0] < b_ else 1))))); q = np.linspace(a_, b_, n + 1); S_s += list(q); crack += [0.] * len(q)
        if b < total: S_s.append(b); crack.append(1.)
    S_s, crack = np.array(S_s), np.array(crack); t = at_s(S_s); blk = np.where(crack > 0, -1, np.searchsorted(e, S_s - 1e-6)); K = len(t); prev, nxt = np.maximum(np.r_[blk[:1], blk[:-1]], 0), np.maximum(np.r_[blk[1:], blk[-1:]], 0)
    R_, T__, B_, Y_ = (_curve(q, t) for q in (RIM, TOE, BANK_, YARD_)); gulf = np.interp(t, np.arange(len(GULF)), GULF); o = T__ - R_; o /= np.linalg.norm(o, axis=1, keepdims=True)
    for q in range(3): o = gaussian_filter(o, (1.2, 0), mode='nearest')
    o /= np.linalg.norm(o, axis=1, keepdims=True); still = np.max([np.clip(1.5 - np.abs(S_s - c) / w, 0, 1) for c, w in zip(at_c, (4.9, 3.3, 2.5))], 0); sure = np.clip(np.minimum(t - 2.6, 11.2 - t) / 1., 0, 1) * (1 - .85 * np.clip(1.5 - np.abs(t - 8.) / .6, 0, 1))      # calm in the inner corner, where the columns run together
    bd = rs.choice([0, 0, 0, 2., 3.6, 5.4], nb); bo = np.where(bd > 0, rs.uniform(.8, 2.4, nb), rs.uniform(-1.9, 1.3, nb)); pieces = 5; cuts = np.cumsum(rs.uniform(.5, 1.6, (nb, pieces)), 1); cuts = np.c_[np.zeros(nb), cuts / cuts[:, -1:]]; cave = rs.random((nb, pieces)) < .2; cave[:, 0] = False; slip, tip, slant = rs.uniform(-1., 1., (nb, pieces)), rs.uniform(.1, 1.2, (nb, pieces)), rs.uniform(-.9, .9, (nb, pieces + 1)) * (np.arange(pieces + 1) % pieces > 0)
    pick_ = lambda v: np.where((blk < 0).reshape((-1,) + (1,) * (v.ndim - 1)), np.minimum(v[prev], v[nxt]), v[np.maximum(blk, 0)]); mean_ = lambda v: np.where((blk < 0).reshape((-1,) + (1,) * (v.ndim - 1)), (v[prev] + v[nxt]) / 2, v[np.maximum(blk, 0)]); out_by, drop = pick_(bo) * sure * (1 - still), pick_(bd) * sure * (1 - still)
    gr = lambda P_: top(P_[:, 0], P_[:, 1]); inner = lambda d: hill(*(R_ + o * d).T); snow_y = inner(0.); snow_y = np.where(t > 9, np.maximum(snow_y, gr(R_) - 1.5), snow_y); tall_ = np.clip((snow_y - gr(R_)) / 3.5, 0, 1); gone_ = np.maximum(t - 11.3, 0) * 1.; snow_y = snow_y - gone_
    low_y = gr(T__) * (1 - gulf) - 1.6 * (1 - gulf) + gulf * (-32.5 + 1.6 * noise(np.stack([t * 9, 0 * t, 0 * t], 1), 7.)); foot_d = np.linalg.norm(T__ - R_, axis=1)
    along_ = S_s - np.array([S_s[blk == max(b, 0)].mean() for b in blk]); along_ = np.where(blk < 0, 0, along_); slope_ = pick_(rs.uniform(-.5, .5, nb))
    lip = (np.where(drop > .5, -1.1, .65 + .45 * noise(np.stack([S_s, 0 * S_s, 0 * S_s + 4], 1), 5.)) - .5 * crack) * tall_; left_ = np.clip((t - 6.9) / .8, 0, 1); notch, hoist = pick_(rs.choice([0, 0, -.7, -1.3, -2.], nb) + rs.uniform(-.3, .5, nb)), pick_(rs.uniform(-1., .35, nb)); hoist = hoist + left_ * pick_(rs.choice([0, -.5, -1.7, -2.6], nb)); lip = gaussian_filter(lip, .7, mode='nearest') + gaussian_filter(notch * (1 - still) - .9 * crack, 1.1, mode='nearest') * tall_ * sure; lip = -1.5 + np.logaddexp(0, (lip + 1.5) * 3) / 3;      # never so far back that the rows of the snow would cross
    brim = -1. * np.interp(t, [2.6, 4.4, 8.2, 8.8], [0, 1, 1, 0]) * tall_ + (np.where(t < 7.6, np.minimum(hoist, 0), hoist) * (1 - still) - .6 * crack) * tall_ * sure * (.3 + .7 * left_) + .8 * tall_ * left_ * (np.clip(along_ * slope_ * 1.3, -1, 1) - .5) * (1 - still); brim = gaussian_filter(brim, .8, mode='nearest'); rows, kind = [], []      # a row: how far out from the edge, how high; 0 snow, 1 ice
    def row(d, y, k): rows.append((d * np.ones(K), y * np.ones(K))); kind.append(k)
    row(-7.6, inner(-7.6) - .4 - gone_, 0); row(-5.8, inner(-5.8) + .1 - gone_, 0); row(-3.4, inner(-3.4) + .07 - gone_, 0); row(lip - 1.3, snow_y + .18 * tall_ + brim * .6, 0); row(lip - .2, snow_y + .12 * tall_ + brim, 0); row(lip, snow_y - .22 * tall_ + brim, 0); row(lip - .6, snow_y - .75 + np.minimum(brim, 0), 1)
    shelf_d = .25 + out_by; y0 = snow_y + np.minimum(brim, 0) - 1.1 - drop; row(np.where(drop > .5, shelf_d - 1., shelf_d - .35), y0 + .25, 1); first = len(rows); at, loc = [], []      # where a row lies in its piece
    for k in range(pieces):
        for h in ((.5,) if far else (.03, .5, .97)): at.append((k, h))
    turn_, prow, ridge = rs.uniform(-.38, .38, (nb, pieces)), rs.uniform(-.1, .55, (nb, pieces)), rs.uniform(-.9, .9, (nb, pieces)); slip = slip - 1.9 * cave; tu, pr, ri = mean_(turn_), mean_(prow), mean_(ridge); cv, sl, tp, sa = mean_(cuts), mean_(slip), mean_(tip), mean_(slant)
    for k, h in at:
        v = cv[:, k] * (1 - h) + cv[:, k + 1] * h; y = y0 + (low_y - y0) * v + along_ * (sa[:, k] * (1 - h) + sa[:, k + 1] * h); row(shelf_d * (1 - v) + foot_d * v + (sl[:, k] + tp[:, k] * (.5 - h) * 1.6 + tu[:, k] * along_ + pr[:, k] * (.8 - np.abs(along_ - ri[:, k]))) * sure * (.3 + .7 * min(1, k + h * .5)), y, 1)
    row(foot_d, low_y - .3, 1); last = len(rows) - 1; rows_ = len(rows); idx = np.arange(rows_); D, Y = np.array([q[0] for q in rows]).T, np.array([q[1] for q in rows]).T; V = np.stack([R_[:, :1] + o[:, :1] * D, Y, R_[:, 1:] + o[:, 1:] * D], -1)
    ck = np.nonzero(crack[1:-1] > 0)[0] + 1; V[ck, 3:7] = (V[ck - 1, 3:7] + V[ck + 1, 3:7]) / 2 - np.stack([o[ck, 0], .3 + 0 * ck, o[ck, 1]], 1)[:, None] * .12      # the snow lies over a crack, it has none itself
    # below the terrace's face the glacier itself comes forward, one broken block down to the ground; the snow lies on its top. To the left it gets lower and narrower and ends in the wall
    rel = S_s - at_c[0]; ss = lambda v: np.clip(v, 0, 1) ** 2 * (3 - 2 * np.clip(v, 0, 1)); n1 = lambda c, k: noise(np.stack([S_s, 0 * S_s, 0 * S_s + c], 1), k); led = ss((rel + 9.8) / 2.2) * ss((7.2 - rel) / 2.2); wave = n1(8, 4.); TL = LEDGE - 2.8 * ss((rel - 3.9) / 3.); rough_ = n1(23, 1.3)
    step = np.clip(2.05 + .9 * n1(55, 3.1) + .55 * np.sign(n1(91, 2.2)) * np.minimum(np.abs(n1(91, 2.2)) * 4, 1), 1.3, 3.) * led * (1 - .9 * ss((rel - 2.9) / 3.2)) * (1 - .35 * crack); q = V[:, first:last + 1]; j_ = int(np.median(np.argmax(q[np.abs(rel) < 4][..., 1] < LEDGE + .1, 1))); r_ = np.arange(last + 1 - first)[None] - j_; T_ = TL[:, None]; under_ = (q[..., 1] - q[:, j_:j_ + 1, 1]) / np.minimum(q[:, -1:, 1] - q[:, j_:j_ + 1, 1], -1)
    to_y = np.where(r_ <= 0, np.maximum(q[..., 1], T_ - .3 - .4 * r_), np.where(r_ == 1, T_ - .5 - .4 * np.abs(rough_)[:, None], T_ - .5 - .4 * np.abs(rough_)[:, None] + np.minimum(q[:, -1:, 1] - T_ + .9, -2) * np.clip(under_, .03, 1))); to_y = np.where(r_ == 0, T_ - .3, to_y); V[:, first:last + 1, 1] = q[..., 1] * (1 - led[:, None]) + to_y * led[:, None]
    # plates and ribs in every block, a blue hollow here and there, cracks from top to bottom. In the calm faces the ice lies still
    hold = np.ones(V.shape[:2]); flat_ = []
    for name, c, y, h, hw in CALM: i = int((np.abs(t - c) + crack).argmin()); hold = np.minimum(hold, np.clip(np.maximum(np.abs(S_s[:, None] - S_s[i]) - hw + .2, np.abs(V[..., 1] - y) - h + .2) / 1.3, 0, 1)); flat_.append((name, i, y, h, hw))
    down = (np.clip((idx - first + 1.2) / 1.5, 0, 1) * np.clip((last - idx) / 2., 0, 1))[None]; sv = np.stack([np.repeat(S_s[:, None], rows_, 1), V[..., 1], 0 * V[..., 0]], -1); rib = np.abs(noise(sv * [1, .16, 1], 2.9, 1)); hollow = np.zeros(V.shape[:2]); hollow[:, first:first + len(at)] = np.stack([np.where(blk < 0, 0, cave[np.maximum(blk, 0), k]) for k, h in at], 1) * sure[:, None]; hollow *= hold
    D2 = (noise(sv * [1, .55, 1] + [0, 0, 5], 4.4) * .15 - (rib - .6) * .3 + noise(sv, 1.9, 2) * .22) * down * hold - np.clip(crack[:, None] * (1.9 + .9 * noise(sv, 5., 1)) * np.clip((idx - first + 1.5) / 2, 0, 1)[None], 0, 3.2) * np.clip((last + .5 - idx) / 2, 0, 1)[None]; wander = (noise(sv * [1, .7, 1] + [0, 0, 77], 8.) * .9 + noise(sv * [1, 1, 1] + [0, 0, 91], 3.5) * .3) * down * hold * sure[:, None]; V[..., 0] += o[:, :1] * D2 - o[:, 1:] * wander; V[..., 2] += o[:, 1:] * D2 + o[:, :1] * wander      # no crack runs straight down
    for name, i, y, h, hw in flat_:      # a calm face is a plane, a little overhanging
        c_ = V[i, first + int(np.abs(V[i, first:last, 1] - y).argmin())]; n_ = np.array([o[i, 0], -.10, o[i, 1]]); off_ = ((V - c_) * n_).sum(-1); V = np.where(((np.abs(S_s[:, None] - S_s[i]) < hw + .5) & (hold < .999) & (idx >= 6))[..., None], V - (off_ * (1 - hold))[..., None] * np.array([o[i, 0], 0, o[i, 1]]), V)
    V[:, first:last + 1, ::2] += o[:, None] * ((r_ >= 1) * step[:, None] * (1 + .10 * np.clip(r_ - 1, 0, 9) / 9 + .16 * noise(np.stack([np.repeat(S_s[:, None], last + 1 - first, 1), V[:, first:last + 1, 1], 0 * V[:, first:last + 1, 0] + 140], -1), 2.4)))[..., None]
    for j, far_ in ((6, -1.), (7, -1.5), (8, -2.)): d_ = ((V[:, j] - V[:, 5])[:, ::2] * o).sum(1); V[:, j, ::2] += o * (np.maximum(far_ - d_, 0) * (t > 7.4) * (t < 9.6))[:, None]
    for j, far_ in ((6, .3), (7, .9), (8, 1.6)):      # under the snow's edge the ice goes down, it makes no shelf
        d_ = ((V[:, j] - V[:, 5])[:, ::2] * o).sum(1); over_ = np.maximum(d_ - far_, 0) * (t < 8.3); V[:, j, ::2] -= o * over_[:, None]; V[:, j, 1] = np.where(over_ > .1, np.minimum(V[:, j, 1], V[:, j - 1, 1] - .7), V[:, j, 1])
    # the crevasse's floor, and up its other side into the gully
    more, k2 = [], []; G_b, G_y = gr(B_), gr(Y_); w1 = lambda v: T__ * (1 - v) + B_ * v; w2 = lambda v: B_ * (1 - v) + Y_ * v; jag = noise(np.stack([S_s, 0 * S_s, 0 * S_s + 30], 1), 3.); jag2 = noise(np.stack([S_s, 0 * S_s, 0 * S_s + 60], 1), 4.5); deep = lambda v: low_y * (1 - v) + (G_b - 1.2 * (1 - gulf)) * v; fade = -1.3 * np.clip(1 - gulf * 2.2, 0, 1)
    def go(P_, y, k): more.append(np.stack([P_[:, 0], y, P_[:, 1]], -1)); k2.append(k)
    T_s = T__ + o * step[:, None]; w1 = lambda v: T_s * (1 - v) + B_ * v; go(w1(.32), low_y + .2, 1)
    for v, u in (((.62, .45), (.86, .85)) if far else ((.50, .20), (.64, .48), (.80, .78))): go(w1(v) + o * (jag * .7 * (1 - v) + jag2 * .5)[:, None] * gulf[:, None], deep(u), 1)
    go(w1(1.) + o * (jag2 * .6 * gulf)[:, None], G_b + .10 + fade, 0); go(w2(.22), gr(w2(.22)) + .32 + fade, 0); go(w2(.6), gr(w2(.6)) + .20 + fade, 0); go(Y_, G_y - .55 + fade, 0)
    V = np.concatenate([V, np.stack(more, 1)], 1); kind = np.array(kind + k2); m = V.shape[1]; pad = lambda a, v=0.: np.pad(a, ((0, 0), (0, m - rows_)), constant_values=v); hold, hollow, D2 = pad(hold, 1.), pad(hollow), pad(D2); f = field(K, m); p = V.reshape(-1, 3)
    wl = f[(f % m >= first).all(1) & (f % m <= last).all(1)]; gw = np.cross(p[wl[:, 1]] - p[wl[:, 0]], p[wl[:, 2]] - p[wl[:, 0]]); f = f if (gw * np.stack([o[:, 0], .25 + 0 * t, o[:, 1]], 1)[wl[:, 0] // m]).sum() > 0 else f[:, ::-1]; n = normals(p, f); N = n.reshape(V.shape)
    for j in (0, 1, 2): q = V[:, j]; hx, hz = ((hill(q[:, 0] + a, q[:, 2] + b) - hill(q[:, 0] - a, q[:, 2] - b)) / .6 for a, b in ((.3, 0), (0, .3))); N[:, j] = np.stack([-hx, 1 + 0 * hx, -hz], 1) / np.sqrt(1 + hx * hx + hz * hz)[:, None]      # the landing's snow goes on without a seam
    for j in (3, 4, 5): a = N[:-2, j] + N[2:, j]; N[1:-1, j] = np.where(crack[1:-1, None] > 0, a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-6), N[1:-1, j])      # a crack is the ice's: the snow lies over it without a dark line
    cave_ = sum(w * ((gaussian_filter(V, (s, s, 0), mode='nearest') - V) * N).sum(-1) for s, w in ((1., .9), (2.6, .45))); under_ = np.clip(1 - np.maximum(G_b[:, None] - V[..., 1], 0) / 16, .2, 1); open_ = under_ * np.clip(1 - cave_, .25, 1.25) * (1 - .45 * hollow); open_[:, :6] = np.clip(open_[:, :6], .8, 1); open_[:, -4:] = 1; open_[:, 6] *= .55
    ice = kind[None] * np.ones((K, 1)); clear = np.clip(.5 + .3 * noise(V, 4.6, 1) + .3 * hollow, .15, .9) * np.clip(1.1 - .5 * np.maximum(-cave_, 0), .3, 1) * (1 - .5 * crack[:, None]); clear = np.maximum(clear, 1 - hold); clear = np.where((ice < .5) | (N[..., 1] > .62 + .33 * np.clip(1.5 * np.max([np.clip(1.9 - np.abs(S_s - c) / w, 0, 1) for c, w in zip(at_c, (5.6, 3.8, 3.))], 0), 0, 1)[:, None]), 0, clear); thin = np.exp(-np.maximum(snow_y[:, None] - V[..., 1], 0) / 5.)
    # frost hangs down the step's front from under its snow, strongest at the rim, uneven; a breath of it on the face behind, where the snow meets it
    r2 = np.arange(m)[None] - first - j_; fall_ = (TL[:, None] - .5 - V[..., 1]) / (1.75 + .9 * n1(33, 1.5) + .5 * n1(61, .8))[:, None]; frost_ = np.where((r2 >= 1) & (np.arange(m)[None] <= last), np.clip(1.15 - .8 * fall_, 0, 1), np.where(r2 == 0, np.clip(.45 + .8 * n1(47, 1.2), 0, .8)[:, None], 0)) * np.clip(led * 1.6, 0, 1)[:, None]; clear = clear * (1 - frost_)
    q_ = V[..., 1] + np.where(hold < .999, 0, .9 * noise(V * [1, .4, 1], 9.) + .05 * (S_s[:, None] - 30)); uv = np.stack([np.repeat(total - S_s[:, None], m, 1), q_], -1).reshape(-1, 2)
    keep = (p[f][..., 1] > np.stack([np.where(gulf > .02, -99, gr(V[:, j, ::2]) - 3.5) for j in range(m)], 1).reshape(-1)[f]).any(1) & (p[f][..., 0] < -11.5).any(1); f = f[keep]; snowy = (kind[f % m] < .5).all(1); c_ = p[f].mean(1); f = f[snowy | ~((c_[:, 0] > -14.8) & (c_[:, 1] > -4.3))]; snowy = (kind[f % m] < .5).all(1)      # at the yard it ends in the rock, not in a splinter
    # what is snow: part of the ramp's snow, its light runs out into the mountain's
    fs = f[snowy]; use, fs = np.unique(fs, return_inverse=True); q = p[use]; k = np.clip((q[:, 1] - gr(q[:, ::2])) / 1.6, 0, 1)[:, None]; c = (lit(q, n[use]) * open_.reshape(-1, 1)[use]) * k + snow_light(q[:, 0], q[:, 2]) * (1 - k); i = [j for j, w in enumerate(out) if w[0] == 'Flank' + far * '_Far'][0]; w = out[i]; out[i] = (w[0], np.r_[w[1], q], np.r_[w[2], n[use]], np.r_[w[3], np.c_[c / 1.25, 0 * c[:, :1]]], np.r_[w[4], np.stack([q[:, 0] - MID, np.full(len(q), 60.)], 1)], np.r_[w[5], fs.reshape(-1, 3) + len(w[1])]); edge_c = snow_light(p[:, 0], p[:, 2]) * (1 - np.clip((p[:, 1] - gr(p[:, ::2])) / 1.6, 0, 1))[:, None] + lit(p, n) * open_.reshape(-1, 1) * np.clip((p[:, 1] - gr(p[:, ::2])) / 1.6, 0, 1)[:, None]
    # the ice, its broken edges sharp
    turn_free = (ice.reshape(-1) < .5) | (hold.reshape(-1) < .6); src, nn, fi = creased(p, n, f[~snowy], 30); pp = p[src]; L = lit(pp, nn) * open_.reshape(-1, 1)[src]; L = np.where((ice.reshape(-1)[src] < .5)[:, None], edge_c[src], L); thru = np.clip(.3 - nn @ SUN, 0, 1) * (1 - clear.reshape(-1)[src]) * (ice.reshape(-1)[src] > .5) * thin.reshape(-1)[src] * open_.reshape(-1)[src] * 1.3
    parts = [(pp, nn, L, clear.reshape(-1)[src], thru, uv[src], fi, np.where(ice.reshape(-1)[src] > .5, 140., 60.))]
    # fins that are one with the wall: wedges with a broken edge, their roots in the ice, running out into it at the top
    g = np.random.default_rng(12); tiers = 5 if far else 9; face = lambda i, y: np.array([np.interp(-y, -np.minimum.accumulate(V[i, first:last + 1, 1]), V[i, first:last + 1, k]) for k in (0, 2)]); dark_ = lambda y: np.interp(y, [-26, -16, -6], [.28, .6, .95])
    for c, y1, r0 in FINS:
        js = np.nonzero(crack > 0)[0]; i = int(js[np.abs(t[js] - c).argmin()]); y0 = low_y[i] - .4; y1 = min(y1, V[i, first, 1] - .9); sd = np.array([-o[i, 1], o[i, 0]]); sd = sd * np.sign(sd @ (R_[min(i + 1, K - 1)] - R_[i - 1])); q, w = [], []; lean = g.uniform(-.5, .5)
        for a in range(tiers):
            v = a / (tiers - 1); y = y0 + (y1 - y0) * v; k = (1 - v) ** .8; out_ = r0 * k * g.uniform(.75, 1.25) - .9 * v; wide = (.5 + r0 * .62 * k) * g.uniform(.85, 1.15); b = face(i, y); sh = lean * v + g.uniform(-.22, .22) * (0 < v)
            for u, d in ((-1., -1.2), (-.62, .42), (-.1, 1.), (.5, .5), (1., -1.2)): d_ = (max(out_, 0) * d + min(out_, 0) if d > 0 else d) + (g.uniform(-.14, .14) if d > 0 else 0); z_ = sh + u * wide; xy = b + o[i] * d_ + sd * z_; q.append([xy[0], y + (g.uniform(-.45, .45) if 0 < v < 1 else 0), xy[1]]); w.append([total - S_s[i] - z_, y])
        q, w = np.array(q), np.array(w); nq = np.repeat(np.array([[o[i, 0], .15, o[i, 1]]]), len(q), 0); tq = np.array([t_ for a in range(tiers - 1) for b in range(4) for t_ in ((a * 5 + b, a * 5 + b + 1, a * 5 + 5 + b), (a * 5 + b + 1, a * 5 + 6 + b, a * 5 + 5 + b))]); gq = np.cross(q[tq[:, 1]] - q[tq[:, 0]], q[tq[:, 2]] - q[tq[:, 0]]); tq = tq if (gq @ nq[0]).sum() > 0 else tq[:, ::-1]; nq = normals(q, tq); turn_free = np.zeros(len(q), bool); sr, nq, tq = creased(q, nq, tq, 24); q, w = q[sr], w[sr]
        parts.append((q, nq, lit(q, nq) * dark_(q[:, 1])[:, None], np.clip(.74 + .12 * noise(q, 3.), .5, .9), np.clip(.3 - nq @ SUN, 0, 1) * np.interp(q[:, 1], [-16, -5], [0, .45]), w, tq, np.full(len(q), 140.)))
    # snow that has drifted against the wall's foot: on the ground a soft wedge, under the terrace's face a ledge over the crevasse
    G_t = gr(T__); high_ = ss((t - 10.7) / .6); on_ = np.clip((.5 - gulf) / .3, 0, 1); y_g = G_t + (.9 + .6 * wave + 1.7 * high_) * on_ - 2.5 * (1 - on_); on_led = ((step > .22) & (TL > y_g + .5)) * 1.; up_y = np.where(on_led > 0, TL + .1 + .14 * wave, y_g); rise = np.clip((up_y - G_t) / 3, 0, 1); drift = []
    at_w = np.stack([face(i, up_y[i]) for i in range(K)]); ck = np.nonzero(crack[1:-1] > 0)[0] + 1; at_w[ck] = (at_w[ck - 1] + at_w[ck + 1]) / 2; at_w = gaussian_filter(at_w, (1.2, 0), mode='nearest')
    rim_ = V[:, first + j_ + 1]
    for d, y_, k_, dl, yl in ((-1.1, .3, 0., -.7, .2), (.05, 0., 0., .05, 0.), (.9, -.45, .35, 0., .12), (2., -.8, .7, 0., .10), (3.1, -1.15, .93, 0., .12), (3.9, -1.6, 1., .10, -.02), (4.5, -2.6, 1., -.25, -.45)):
        g_ = at_w + o * (d * (1 + .12 * wave + .25 * high_))[:, None]; i_ = at_w * (1 - k_) + rim_[:, ::2] * k_ + o * dl; yg_ = up_y + y_ * (.9 + .6 * wave) * (1 + 1.5 * high_); yi_ = up_y * (1 - k_) + rim_[:, 1] * k_ + (yl + (.10 * n1(13 + 40 * k_, 1.7) if 0 < k_ < .95 else 0)) * np.clip(step / .8, .2, 1) - 1.3 * np.clip(.55 - step, 0, 1)
        a_ = np.where(on_led[:, None] > 0, i_, g_); drift.append(np.stack([a_[:, 0], np.where(on_led > 0, yi_, yg_), a_[:, 1]], -1))
    W = np.stack(drift, 1); q = W.reshape(-1, 3); f2 = field(K, W.shape[1]); at_ = f2 // W.shape[1]; f2 = f2[(((on_ > .02) & (on_led < 1))[at_].all(1) | (on_led > 0)[at_].all(1)) & (q[f2][..., 0] < -13.).all(1)]; nq = normals(q, f2); flip = nq[:, 1].sum() < 0; nq = -nq if flip else nq; f2 = f2[:, ::-1] if flip else f2; use, f2 = np.unique(f2, return_inverse=True); f2 = f2.reshape(-1, 3); q, nq = q[use], nq[use]; k = np.clip((q[:, 1] - gr(q[:, ::2])) / 1.2, 0, 1)[:, None]; k = np.maximum(k, np.repeat(on_led, W.shape[1])[use][:, None]); nook = np.tile([.72, .8, .95, 1, 1, .85, .6], K)[use][:, None]; c = lit(q, nq) * nook * k + snow_light(q[:, 0], q[:, 2]) * (1 - k)
    i = [j for j, w in enumerate(out) if w[0] == 'Flank' + far * '_Far'][0]; w = out[i]; out[i] = (w[0], np.r_[w[1], q], np.r_[w[2], nq], np.r_[w[3], np.c_[c / 1.25, 0 * c[:, :1]]], np.r_[w[4], np.stack([q[:, 0] - MID, np.full(len(q), 60.)], 1)], np.r_[w[5], f2 + len(w[1])]); ln = np.abs(rel) < 4; print('drift', len(f2), 'triangles; ledge on the face y %.2f..%.2f' % (up_y[ln].min(), up_y[ln].max()), 'crown y %.2f..%.2f' % (V[ln, 5, 1].min(), V[ln, 5, 1].max()), 'faces', [(n_, round(float(S_s[i_]), 1)) for n_, i_, *_ in flat_])
    if not far:
        # icicles under the cornice, in groups
        g = np.random.default_rng(5); ok = [i for i in range(K) if sure[i] > .6 and crack[i] == 0 and drop[i] < .5 and still[i] < .05 and i + 1 < K and crack[i + 1] == 0 and np.abs(V[i + 1, 5] - V[i, 5])[1] < .35]; I = []
        for c in g.choice(ok, min(9, len(ok)), replace=False):
            for _ in range(g.integers(2, 6)): i = int(c); u = g.uniform(0, 1); j = i + 1; r0 = V[i, 5] * (1 - u) + V[j, 5] * u; l = .35 + g.gamma(1.8, .38); I.append((r0 - np.array([o[i, 0], 0, o[i, 1]]) * (g.uniform(.12, .3) + .06 * l) - [0, .34, 0], min(l, 2.3)))
        for i in [i for i in np.nonzero(on_led > 0)[0][:-1] if on_led[i + 1] > 0 and step[i] > .8 and np.abs(W[i + 1, 5] - W[i, 5])[1] < .3]:
            for _ in range(int(g.choice([0, 0, 1, 2, 3]))): u = g.uniform(0, 1); r0 = W[i, 5] * (1 - u) + W[i + 1, 5] * u; l = .45 + g.gamma(1.7, .42); I.append((r0 - np.array([o[i, 0], 0, o[i, 1]]) * .04 + [0, .05, 0], min(l, 1.2)))
        for b, l in I:
            r = .05 + .06 * l; th = np.arange(5) / 5 * 2 * math.pi + g.random(); d = np.stack([np.cos(th), 0 * th + .1, np.sin(th)], 1); q = np.r_[b + d * r * 1.3 + [0, .22, 0], b + d * r * .8 - [0, l * .4, 0], [b - [0, l, 0]]]; nq = np.r_[d, d, [[0, -1., 0]]]; nq /= np.linalg.norm(nq, axis=1, keepdims=True); tq = [t_ for i in range(5) for t_ in ((i, (i + 1) % 5, 5 + i), ((i + 1) % 5, 5 + (i + 1) % 5, 5 + i), (5 + i, 5 + (i + 1) % 5, 10))]
            parts.append((q, nq, lit(q, nq) * .9, np.full(11, .25), np.r_[np.full(5, .35), np.full(5, .6), .9], np.stack([th.repeat(1)[np.arange(11) % 5] * r, q[:, 1]], 1), facing(q, nq, np.array(tq)), np.full(11, 140.)))
        ICE = V; ICE_T = gulf; FACES = []
        for name, i, y, h, hw in flat_:      # measured on the finished wall: the plane through the face's own points, its middle on the mesh
            q = V[:, first:last + 1].reshape(-1, 3); w = uv.reshape(K, m, 2)[:, first:last + 1].reshape(-1, 2); on = ((np.abs(np.repeat(S_s, last + 1 - first) - S_s[i]) < hw + .1) & (np.abs(q[:, 1] - y) < h + .1) & ((name != 'terrace') | (q[:, 1] > LEDGE - .4))); q, w = q[on], w[on]; c_ = q.mean(0); nr = np.linalg.svd(q - c_)[2][2]; nr = nr * np.sign(nr @ [o[i, 0], 0, o[i, 1]]); rt = np.cross(nr, [0, 1., 0]); rt /= np.linalg.norm(rt); up_ = np.cross(rt, nr) * -1; up_ *= np.sign(up_[1]); A_ = np.c_[(q - c_) @ rt, (q - c_) @ up_, np.ones(len(q))]; fit = np.linalg.lstsq(A_, w, rcond=None)[0]; L_ = lambda v, k=3: [round(float(a), k) for a in v]
            FACES.append(dict(name=name, mid=L_(c_, 2), right=L_(rt), up=L_(up_), out=L_(nr), size=2 * h, wide=2 * hw, uv=L_(fit[2], 2), per_metre=L_(fit[:2].ravel(), 2), rough=round(float(np.abs((q - c_) @ nr).max()), 2), points=len(q)))
        print('calm faces', json.dumps(FACES))
    pp, nn, L, cl, th_, u_, plain = (np.concatenate([q[j] for q in parts]) for j in (0, 1, 2, 3, 4, 5, 7)); b = np.r_[0, np.cumsum([len(q[0]) for q in parts])]; F = np.concatenate([q[6] + b[i] for i, q in enumerate(parts)]); col = np.stack([cl, np.clip(L @ [.3, .5, .2] / 1.05, 0, 1), np.clip(th_, 0, 1), np.ones(len(pp))], 1); print('glacier', len(F), 'triangles', len(pp), 'points,', len(fs) // 3 if fs.ndim == 1 else len(fs), 'of snow,', K, 'columns', m, 'rows, blocks', nb, 'high %.1f' % (V[:, first, 1] - V[:, last, 1]).max())
    if os.environ.get('PRACTICE_PLAIN'): col, u_ = np.c_[np.clip(L / 1.25, 0, 1), 0 * th_], np.stack([np.full(len(pp), 9.), plain], 1)      # only to look at the form with the snow's own shader
    add('Glacier' + far * '_Far', pp, nn, col, u_, F); add('GlacierLight' + far * '_Far', L / 1.25, nn, 0 * col, u_, np.zeros((0, 3), int))      # the second: no mesh, the light of the first one's points as all the other meshes carry it, for its uv1
def finer(w, pick_):
    """the picked triangles cut in four, their neighbours to match: no crack between coarse and fine"""
    _, p, n, c, uv, f = w; e = np.sort(np.stack([f, np.roll(f, -1, 1)], -1), -1).reshape(-1, 2); k, at = np.unique(e, axis=0, return_inverse=True); at = at.reshape(-1, 3); cut = np.zeros(len(k), bool); cut[at[pick_]] = True; new = np.where(cut, np.cumsum(cut) - 1 + len(p), -1)[at]; half_ = lambda q: np.r_[q, q[k[cut]].mean(1)]; F = []
    for t, m in zip(f, new):
        z = (m >= 0).sum()
        if z == 0: F.append(t); continue
        if z == 3: F += [(t[0], m[0], m[2]), (m[0], t[1], m[1]), (m[2], m[1], t[2]), (m[0], m[1], m[2])]; continue
        r = int(np.argmax(m >= 0)) if z == 1 else (int(np.argmin(m >= 0)) + 1) % 3; (a, b, d), (x, y, _) = np.roll(t, -r), np.roll(m, -r)
        F += [(a, x, d), (x, b, d)] if z == 1 else [(x, b, y), (a, x, y), (a, y, d)]
    return w[0], half_(p), half_(n), half_(c), half_(uv), np.array(F, int)
def tucked(far):
    """where the glacier's own snow lies over the landing's sheet the sheet goes on underneath: no step, no slit, nothing of it looks through"""
    i, k = ([j for j, w in enumerate(out) if w[0] == name + far * '_Far'][0] for name in ('Hill', 'Flank')); q, g = out[k][1], out[k][5]; was = len(out[i][5])
    def lies(p, r):
        at = np.nonzero(past_rim(p[:, 0], p[:, 2]) > -12)[0]; hs = np.array([above(q, g, p[at, 0] + a * r, p[at, 2] + b * r) for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))]); edge = past_rim(p[at, 0], p[at, 2]) > -2.6; got = (hs > -900) & (hs > p[at, 1] - np.where(edge & (p[at, 0] > -41), 4, 2.4)); return at, hs, got, edge
    for r in (1.8, .9)[far:]:
        p, f = out[i][1], out[i][5]; at, hs, got, _e = lies(p, r * (1 + far)); near_ = np.zeros(len(p), bool); near_[at] = got.any(0) & (~got.all(0) | (hs.min(0) < p[at, 1] + .6)); out[i] = finer(out[i], near_[f].any(1))
    p, f = out[i][1], out[i][5]; at, hs, got, edge = lies(p, .3); on = got.all(0) | (edge & got.any(0)); p[at[on], 1] = np.minimum(p[at[on], 1], np.where(got, hs, 99).min(0)[on] - .55 - (edge * .2 + got.all(0) * np.clip((past_rim(p[at, 0], p[at, 2]) + 4.2) / 1.4, 0, 1) * np.clip((-39 - p[at, 0]) / 1.5, 0, 1) * 4)[on]); deep = np.zeros(len(p), bool); deep[at[got.all(0)]] = True; grown = np.ones(len(p), bool); over_ = np.zeros(len(p), bool); over_[at[~got.all(0) & (past_rim(p[at, 0], p[at, 2]) > np.where(p[at, 0] > -41, -1.7, -.9)) & (p[at, 0] > -44.6) & (p[at, 2] < 5)]] = True
    for _ in range(2): grown[f[~deep[f].all(1)]] = False; deep &= grown
    f = f[~deep[f].all(1) & ~over_[f].any(1)]; use, f = np.unique(f, return_inverse=True); w = out[i]; out[i] = (w[0], *(a[use] for a in w[1:5]), f.reshape(-1, 3)); print('tucked', int(on.sum()), 'points, triangles', was, '->', len(out[i][5]))
def rooted(far):
    """the snow's outer edge behind the glacier ended over the falling ground: it runs out into it as a fan of its own snow, on its own points"""
    from scipy.spatial import cKDTree; ice = cKDTree([w for w in out if w[0] == 'Glacier' + far * '_Far'][0][1])
    for name in ('Hill', 'Flank'):
        i = [j for j, w in enumerate(out) if w[0] == name + far * '_Far'][0]; w = out[i]; p, f = w[1], w[5]; _, u = np.unique(np.round(p, 3), axis=0, return_inverse=True); u = u.ravel(); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); k = np.sort(u[e], 1); _, at, c = np.unique(k, axis=0, return_index=True, return_counts=True); e = e[at[c == 1]]
        m = p[e].mean(1); e = e[(m[:, 0] < -38) & (m[:, 0] > -62) & (m[:, 2] < -11) & (m[:, 2] > -26)]; e = e[(ice.query(p[e])[0] > .25).any(1)]; e = e[(past_rim(p[e].mean(1)[:, 0], p[e].mean(1)[:, 2]) < .5)]; h_ = p[e][..., 1] - top(p[e][..., 0], p[e][..., 2]); e = e[(h_ > -.1).any(1) & (h_ < 4.5).all(1)]      # higher up an edge lies under other snow
        if not len(e): continue
        side = np.stack([-(p[e[:, 1]] - p[e[:, 0]])[:, 2], 0 * e[:, 0], (p[e[:, 1]] - p[e[:, 0]])[:, 0]], 1); use, v = np.unique(u[e], return_inverse=True); v = v.reshape(-1, 2); d = np.zeros((len(use), 3)); [np.add.at(d, v[:, a], side) for a in (0, 1)]; d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); src = np.zeros(len(use), int); src[v] = e; q, n, c = p[src], w[2][src], w[3][src]
        rows = [q]; high = np.maximum(q[:, 1] - top(q[:, 0], q[:, 2]), 0)
        for t, y in ((.45, .42), (1., -.7)): x = q + d * ((.9 * high + .8) * t)[:, None]; g = top(x[:, 0], x[:, 2]); rows.append(np.stack([x[:, 0], np.where(t < 1, np.minimum(g + high * y, q[:, 1] - .05), np.minimum(g + y, q[:, 1] - .3)), x[:, 2]], 1))
        P = np.concatenate(rows); K = len(q); F = np.concatenate([np.stack([[a + j * K, b + j * K, b + (j + 1) * K], [a + j * K, b + (j + 1) * K, a + (j + 1) * K]]) for j in (0, 1) for a, b in v]); N = np.concatenate([n, n * .5 + d * .35 + [0, .5, 0], n * 0 + d * .25 + [0, 1., 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True); G = facing(P, N, F); C = np.concatenate([c, c * .5, c * 0]); l = snow_light(P[:, 0], P[:, 2]) / 1.25; C[K:2 * K, :3] += l[K:2 * K] * .5; C[2 * K:, :3] = l[2 * K:]
        b = len(p); out[i] = (w[0], np.r_[p, P], np.r_[w[2], N], np.r_[w[3], C], np.r_[w[4], np.stack([P[:, 0] - MID, np.full(len(P), 60.)], 1)], np.r_[f, G + b]); print('rooted', name + far * '_Far', len(G), 'triangles, highest', round(float(high.max()), 1))
def free_used(on):
    cell = on[:-1, :-1] & on[1:, :-1] & on[:-1, 1:] & on[1:, 1:]; use = np.zeros(on.shape, bool)
    for i, j in ((0, 0), (1, 0), (0, 1), (1, 1)): use[i:on.shape[0] - 1 + i, j:on.shape[1] - 1 + j] |= cell
    return use
def pick(V, on):
    """the cells of a field whose four corners count: points, faces, normals"""
    use = free_used(on); cell = on[:-1, :-1] & on[1:, :-1] & on[:-1, 1:] & on[1:, 1:]; at = -np.ones(on.shape, int); at[use] = np.arange(use.sum()); i, j = np.nonzero(cell); q = at[i, j], at[i + 1, j], at[i, j + 1], at[i + 1, j + 1]; f = np.concatenate([np.stack([q[0], q[1], q[2]], 1), np.stack([q[2], q[1], q[3]], 1)]); p = V[use]; n = normals(p, f); n = n if n[:, 1].mean() > 0 else -n; return p, facing(p, n, f), n, use
def gate(far):
    """the lower mouth in one skin: out of the tunnel's rim, round a thick soft lip of ice, and back over the tunnel as snow and rock until the mountain has it. Long icicles hang from the lip"""
    a = np.linspace(0, math.pi, 17 if far else 53); path = [(1.6, -.42, 1.), (.5, -.22, 1.), (0., -.12, 1.), (-.38, .18, 1.), (-.68, .7, .95), (-.80, 1.4, .7), (-.60, 2.1, .3), (0., 2.8, 0.), (1.2, 3.5, 0.), (3., 4.1, 0.)] + [(z, 4.1 + min((z - 3) * .10, 2.2), 0.) for z in np.arange(5., 40., 2.)]; path = path[::2] if far else path; P, ICE = [], []
    for z, grow, ice in path:
        f0, r0, u0, t0 = (q for q in frame(max(z, 0.))); w, h = np.interp(max(z, 0), S_, W_) + grow * 1.05, np.interp(max(z, 0), S_, H_) + grow * .9; x, y = arch(a, w, h); c = np.radians([30., 60., 90.]); fx, fy = w - CURB + CURB * np.cos(c), CURB * (1 - np.sin(c)); k = np.clip((grow - .1) / 1., 0, 1); fx, fy = np.r_[fx * (1 - k) + w * k, w - (1 - k) * (CURB + .3)], np.r_[fy * (1 - k) + np.array([.7, -.2, -2.4]) * k, -1.2 * (1 - k) - 9 * k]
        x, y = np.r_[fx[::-1], x, -fx], np.r_[fy[::-1], y, fy]; pp = f0 + t0 * min(z, 0.) + np.outer(x, r0) + np.outer(y, u0)
        o = pp - (f0 + u0 * 3); o /= np.linalg.norm(o, axis=1)[:, None]; m = min(max(grow, 0) / 2.8, 1); lump = np.exp(-((z + .5) / 1.3) ** 2) * (.17 * noise(pp, 1.7, 2) + .20 * noise(pp, 3.6, 1)); P.append(pp + o * ((noise(pp, 13.) + noise(pp, 5.5, 1) * .34) * m + lump * (grow > .1))[:, None] * np.clip((y + 5) / 6, 0, 1)[:, None]); ICE.append(np.clip(ice * 1.25 - (.55 * np.clip(y / h, 0, 1) ** 3 * (grow > .5) + .22 * noise(pp, 2.2)) * (grow > .3), 0, 1))      # snow lies on top of the lip
    P = np.array(P); V = P.reshape(-1, 3); f = field(*P.shape[:2]); n = normals(V, f); top_ = n.reshape(P.shape)[len(path) // 2, P.shape[1] // 2]; n = n if top_[1] > 0 else -n; f = facing(V, n, f); ice = np.concatenate(ICE); rock = np.clip((.52 - n[:, 1] + noise(V, 3., 2) * .10) / .22, 0, 1) * (1 - np.clip(ice * 3, 0, 1))
    tag = far * '_Far'; add('Gate' + tag, V, n, np.c_[np.clip(lit(V, n) + .06, 0, 1.25) / 1.25, rock], np.stack([np.full(len(V), 9.), 60 + 80 * ice], 1), f)
    if far:      # from far away a dark blue hole is enough
        x, y = arch(np.linspace(0, math.pi, 9), W_[3], H_[3]); q = np.r_[[F_[3] + U_[3] * 3], F_[3] + np.outer(np.r_[x[:1], x, x[-1:]], R_[3]) + np.outer(np.r_[-.6, y, -.6], U_[3])]; k = len(q) - 1; n = np.tile(-T_[3], (len(q), 1)); add('GateIn_Far', q, n, np.c_[np.tile(SKYL * .5, (len(q), 1)), np.zeros(len(q))], np.stack([np.full(len(q), .5), np.full(len(q), 220.)], 1), facing(q, n, np.array([(0, i + 1, (i + 1) % k + 1) for i in range(k)]))); return
    # icicles in groups, each a slightly bent, knotty spear with a wide root in the lip
    g = np.random.default_rng(8); I, J, K = [], [], []; at = np.concatenate([c + g.normal(size=k) * .055 for c, k in ((.55, 4), (.82, 6), (1.12, 5), (1.36, 7), (1.68, 5), (1.95, 7), (2.28, 5), (2.56, 4))])
    for q in np.clip(at, .55, 2.6):
        l = min(.30 + g.gamma(1.7, .50), 2.5) * math.sin(q) ** 1.3; r = .055 + .062 * l; u = 4 + q / math.pi * 52; d = g.uniform(.9, 1.9); i, j = int(d), int(u); b = sum(P[i + x, j + y] * abs(1 - x - (d - i)) * abs(1 - y - (u - j)) for x in (0, 1) for y in (0, 1)); b = b + [0, .34 + .12 * l, 0]; th = np.arange(6) / 6 * 2 * math.pi + g.random(); lean = g.normal(size=2) * .035 * l; m = len(I) * 0 + sum(len(v) for v in I); rings = []
        for u, k in ((0, 1.35), (.12, 1.1), (.32, .86 * g.uniform(.9, 1.15)), (.55, .56 * g.uniform(.85, 1.3)), (.80, .27)): rings.append(np.stack([b[0] + lean[0] * u * u + np.cos(th) * r * k, np.full(6, b[1] - l * u), b[2] + lean[1] * u * u + np.sin(th) * r * k], 1))
        I.append(np.concatenate(rings + [[[b[0] + lean[0], b[1] - l, b[2] + lean[1]]]])); J.append(np.r_[np.tile(np.stack([np.cos(th), 0 * th + .12, np.sin(th)], 1), (5, 1)), [[0, -1., 0]]]); K += [t for v in range(4) for i in range(6) for t in ((m + v * 6 + i, m + v * 6 + (i + 1) % 6, m + v * 6 + 6 + i), (m + v * 6 + (i + 1) % 6, m + v * 6 + 6 + (i + 1) % 6, m + v * 6 + 6 + i))] + [(m + 24 + i, m + 24 + (i + 1) % 6, m + 30) for i in range(6)]
    I, J, K = np.concatenate(I), np.concatenate(J), np.array(K); J /= np.linalg.norm(J, axis=1)[:, None]; tip = np.tile(np.r_[np.repeat([0, .1, .32, .55, .8], 6), 1.], len(I) // 31)[:, None]; add('GateIce', I, J, np.c_[np.clip(lit(I, J) * (.75 + .5 * tip) + .10 * tip, 0, 1.25) / 1.25, np.zeros(len(I))], np.stack([np.full(len(I), 9.), np.full(len(I), 140.)], 1), facing(I, J, K))
BOX, FINE = ((-68., 3.), (-66., -12.), (22., 82. + DZ)), .46
def cave():
    """the tunnel's lower mouth as part of the mountain, one skin: the cliff on the right runs on over it as a brow and comes down on the left as a buttress. Rock is worked out as a body
    (below 0 is inside), so everything grows together; the cave is cut out of it, and ice of real thickness lines its rim and hangs down the rock at its feet. Ground points: how thick the ice is, how deep inside, how near the ice"""
    from skimage.measure import marching_cubes
    ax = [np.arange(a, b + .01, FINE) for a, b in BOX]; X, Y, Z = np.meshgrid(*ax, indexing='ij'); p = np.stack([X, Y, Z], -1).reshape(-1, 3); x2, z2 = np.meshgrid(ax[0], ax[2], indexing='ij'); flat = np.stack([x2, np.zeros(x2.shape), z2], -1).reshape(-1, 3)
    al, t2 = along(x2, z2); sg = al - GATE_S; up = lambda q: q[:, None, :]; S3, T3 = up(sg), up(t2); K3, U3, h = (q.reshape(X.shape) for q in near_way(p, 40))
    smin = lambda a, b, r: np.minimum(a, b) - np.maximum(r - np.abs(a - b), 0) ** 2 / (4 * r); smax = lambda a, b, r: -smin(-a, -b, r); step = lambda a, b, v: (lambda q: q * q * (3 - 2 * q))(np.clip((v - a) / (b - a), 0, 1))
    n = lambda size, k, sq=(1, 1, 1): noise(p * np.array(sq) + 17.3 * k, size, k % 3).reshape(X.shape); n2 = lambda size, k: noise(flat + 9.1 * k, size, k % 3).reshape(x2.shape)
    # the spur: how high its ridge is from left to right, and how it falls back into the hillside
    ridge = DY + np.interp(t2, [-31, -26, -23.5, -20.5, -17.5, -13, -7, -1, 5, 9, 13, 17, 21], [-30, -24, -20, -16., -12.5, -10.2, -8.8, -7.8, -7.2, -7.2, -9.4, -14.5, -21]); ridge = gaussian_filter(ridge, 1.8); rib = np.clip(1 - np.abs(n2(7., 4)) * 1.5, 0, 1); top_ = ridge + .8 * n2(9., 1) + rib * 1.5 * step(-1, 4, sg) - np.maximum(sg - 7, 0) * .40 - np.maximum(sg - 13, 0) * .45 - np.maximum(2 - sg, 0) * .35
    face = -2.2 - 3.6 * step(-11, -19, T3) - 1.6 * step(-15, -9, Y - DY) + .12 * (Y - DY + 14) * (Y - DY < -14); body = smax((Y - up(top_)) * .72, (face - S3) * .92, 2.4)
    g = gaussian_filter(ground(x2, z2), 1.9); gx, gz = np.gradient(g, FINE); infl = step(-29, -23, T3) * step(23, 19, T3) * step(-70, -62, S3) * step(27, 17, S3); own = (Y - up(g) - (.55 * infl - 1.6 * (1 - infl))) / up(np.sqrt(1 + gx ** 2 + gz ** 2)); d = smin(body, own, 3.2)
    flank = Y - up(hill(x2, z2)); wide_ = half(S3 + GATE_S) + np.interp(S3, [-30, -12, 0], [3.4, 2.6, 2.8]) + np.where(T3 > 0, np.interp(S3, [-40, -20], [8, 0]), 0) + np.where(T3 > 0, .24, .42) * np.clip(flank, 0, 30); channel = np.maximum(np.maximum((np.abs(T3) - wide_) * .92, S3 + 5.2), -9 - (Y - up(hill_y(z2)))); d = smax(d, -channel, 1.6)      # the way down to it, cut into the hillside, its walls leaning back
    # behind the brow it runs out into the slope as snow the wind laid there: over 10 m, level with the ground where it ends. Free riders pass there
    solid = d < 0; i = solid.shape[1] - 1 - np.argmax(solid[:, ::-1], axis=1); high = np.where(solid.any(1), ax[1][i], -999.); bed = low(x2, z2); open_ = np.isnan(bed); bed = np.maximum(np.where(open_ | (x2 > GX[-1]) | (x2 < GX[0]), g, bed), g); bed = gaussian_filter(bed, 1. / FINE); E0 = np.maximum(high - bed - .6, 0) * step(23, 19, t2) * step(-31, -27, t2) * step(34, 28, sg); E0 = np.maximum(E0, np.clip(hill(x2, z2) - bed, 0, 4) * step(4, 0, sg) * step(-12, -17, t2) * step(-37, -33, t2)); E1 = E0.copy(); m = int(10 / FINE)
    for a in range(-m, m + 1, 2):
        for b in range(-m, m + 1, 2):
            f_ = 1 - step(0, 10, math.hypot(a, b) * FINE)
            if f_ > 0: q = np.zeros_like(E0); q[max(a, 0):len(q) + min(a, 0), max(b, 0):q.shape[1] + min(b, 0)] = E0[max(-a, 0):len(q) - max(a, 0), max(-b, 0):q.shape[1] - max(b, 0)]; E1 = np.maximum(E1, q * f_)
    E1 = gaussian_filter(E1 * step(-36, -29, t2), 1. / FINE); E1 = np.where(open_, np.maximum(E1, .6), E1) - .4 * step(.10, 0, E1) - 3 * np.maximum.reduce([step(b - 4, b - 1, a) for a, b in ((z2, BOX[2][1]), (x2, BOX[0][1]), (-x2, -BOX[0][0]))]); y2 = bed + E1; a, b = np.gradient(y2, FINE); behind = np.maximum(step(3, 8, sg), np.maximum(step(15, 19, t2) * step(-14, -6, sg), step(-21, -25, t2) * step(-3, 3, sg))); d = d * (1 - up(behind)) + (Y - up(y2)) / up(np.sqrt(1 + a ** 2 + b ** 2)) * up(behind); calm = up(1 - behind * (1 - np.clip(E1 / 2.5, 0, 1)))      # the lumps fade out with it
    steep = 1 - step(.45, .95, np.gradient(gaussian_filter(d, 1.8), FINE, axis=1)); ledge = Y / 2.9 + .45 * n(7., 2); ledge = np.clip((1 - (ledge - np.floor(ledge))) * 1.7, 0, 1)
    crop = np.clip(n(5.5, 8) - .35, 0, 1.2) * (1 - steep) * step(-3, 2, S3)      # rock that looks out of the snow
    d -= (.70 * n(8.5, 0) + 1.15 * crop + steep * (.62 * (np.abs(n(4.2, 1, (1, .45, 1))) - .6) + .55 * ledge + .24 * n(1.7, 2, (1, .6, 1)))) * np.clip(infl + .25, 0, 1) * calm
    # the wind's cornice along the brow
    wide = np.clip(.62 + .55 * n2(5., 5), 0, 1.25) * step(-19, -14, t2) * step(15, 9, t2); corn = (np.sqrt(((Y - up(top_) + 1.45) / .62) ** 2 + ((S3 - face - 1.0) / 1.5) ** 2) - up(wide)) * .62; d = smin(d, np.where(up(wide) > .15, corn, 9.), .5); d = smax(d, np.where(T3 < 0, (-4.2 + .8 * n(4., 11) - S3) * .8 - 6 * step(-6, -1, T3), -9), 1.2)
    # the way in stays free, open to the sky before the brow; from 1 to 4 m in, the rock goes back behind the tunnel's own wall
    w3, h3 = np.interp(K3, S_, W_), np.interp(K3, S_, H_); e = np.sqrt((U3 / w3) ** 2 + (np.maximum(h - CURB, 0) / (h3 - CURB)) ** 2); hole = (e - 1) * h3 * .85; hole = np.where((K3 < 0) & (K3 < -16), 9., hole); d = smax(d, -(hole - 1.1 * step(.8, 4.2, K3) + .25 * n(3., 3) * step(1, -1, K3)), .8)
    d = np.maximum(d, -channel - 1.3)      # the way down to it stays free
    # ice: a rim of uneven thickness with broken edges, and water that froze as it ran down the rock at both feet
    rim = np.minimum(np.clip(.66 + .66 * n(3.1, 7), .45, 1.9) + .20 * n(1.3, 3) - np.maximum(hole, 0), (K3 + 2.0 + 1.3 * n(2.6, 4)) * .8); run = __import__("functools").reduce(np.minimum, [(n(1.15, 5, (1, .10, 1)) + .7 * n(5., 6, (1, .15, 1)) - .55) * .9, (2.9 - hole) * .7, DY - 15.4 - Y + 1.6 * n(2.2, 9, (1, .1, 1)), 3 - S3, (K3 + 6.0) * .5, (gaussian_filter(steep, 1.5) - .40) * 3]); ice = np.maximum(rim, run); thick = np.clip(ice * 1.7, -.2, .50 + .16 * n(1.5, 10, (1, .35, 1))) * step(4.0, 1.4, K3); d = d - np.maximum(thick, 0)
    v, f, _, _ = marching_cubes(d.astype(np.float32), 0.); o = np.array([b[0] for b in BOX]); grab = lambda a: map_coordinates(a, v.T.astype(float), order=1, mode='nearest'); nn = np.stack([grab(a) for a in np.gradient(gaussian_filter(d, .8), FINE)], 1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
    P = v.astype(float) * FINE + o; k, u, hh = near_way(P, 40); ow = np.interp(k, S_, W_); hd = grab(hole); icy = grab(gaussian_filter(np.clip(ice, -1.2, 1.2), .7)) * 1; icy = np.where((k > 2.2) & (k < 8) & (hd < 3), .6, np.where(k > 5, -1, icy)); deep = np.clip(k, 0, 9) * (hd < 1); close = np.exp(-np.maximum(hd, 0) / 3.2) * np.exp(-np.maximum(-k - 1, 0) / 3.5); white = ((nn[:, 1] > -.05) & (grab(corn) < .22) & (grab(np.broadcast_to(up(wide), X.shape)) > .15)) * 1.
    # what nobody can see goes: under the snow, under the ground, behind the tunnel's own skin
    lo = low(P[:, 0], P[:, 2]); lo = np.where(np.isnan(lo), -999, lo); lo = np.where((P[:, 0] < GX[0]) | (P[:, 0] > GX[-1]), ground(P[:, 0], P[:, 2]), lo); sn = np.where(k < 3, hill(P[:, 0], P[:, 2]), -999); sn = np.where(np.abs(u) < ow + 1, np.maximum(sn, np.interp(k, S_, F_[:, 1])), sn); hid = (P[:, 1] < np.maximum(lo, sn) - .55) | ((np.abs(u) < ow - .6) & (hh < -.2)); skin = ((k > 3.) & (hd > .55) & (hd < 2.6)) | ((k > 4.2) & (hd < 2.6)) | ((k > 1.5) & (np.abs(u) < ow - 1.8) & (hh < 3)); skin &= ~((k > 6) & (lo > -900) & (P[:, 1] > lo - .55))
    edge_ = ((P < o + .3) | (P > np.array([b[1] for b in BOX]) - .3)).any(1); f = f[~(hid | edge_ | skin)[f].all(1)]; f = f[~(edge_ | skin)[f].any(1)]
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, lab = connected_components(coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(len(P), len(P)))); many = np.bincount(lab[f[:, 0]], minlength=lab.max() + 1); print('cave: pieces', np.sort(many)[::-1][:6]); f = f[many[lab[f[:, 0]]] > 600]
    global SOLID; SOLID = lambda q: map_coordinates(d, ((np.asarray(q, float).reshape(-1, 3) - o) / FINE).T, order=1, mode='nearest', cval=9.)
    return P, nn, f, icy, deep, close, white
def slim(P, N, f, A, many, care):
    """as few triangles as asked for, more of them where care is high; everything known about a point comes from the nearest of the old ones"""
    import pymeshlab as ml; from scipy.spatial import cKDTree
    use = np.unique(f); at = -np.ones(len(P), int); at[use] = np.arange(len(use)); m = ml.MeshSet(); m.add_mesh(ml.Mesh(P[use].astype(float), at[f].astype(np.int32), v_scalar_array=care[use].astype(float))); m.meshing_decimation_quadric_edge_collapse(targetfacenum=many, qualitythr=.45, preserveboundary=True, boundaryweight=2., preservenormal=True, planarquadric=True, planarweight=.002, qualityweight=True)
    v, g = m.current_mesh().vertex_matrix().copy(), m.current_mesh().face_matrix().copy(); _, i = cKDTree(P[use]).query(v); return v, N[use][i], g, [a[use][i] for a in A]
def cut_along(v, n, f, A):
    """cuts the faces along the line where A[0] is 0, and says for each face on which side it lies"""
    a = A[0].copy()
    for _ in range(2):
        sm, m = np.zeros(len(v)), np.zeros(len(v))
        for i in range(3): np.add.at(sm, f[:, i], a[f[:, (i + 1) % 3]] + a[f[:, (i + 2) % 3]]); np.add.at(m, f[:, i], 2)
        a = .5 * a + .5 * sm / np.maximum(m, 1)
    for i in range(3):      # a point close beside the line lies on it: no slivers
        p, q = f[:, i], f[:, (i + 1) % 3]; w = a[p] * a[q] < 0; p, q = p[w], q[w]; h = a[p] / (a[p] - a[q]); a[p[h < .18]] = 0; a[q[h > .82]] = 0
    s = np.sign(a).astype(int); new, mix, out, side = {}, [], [], []
    def mid(p, q):
        k = (min(p, q), max(p, q))
        if k not in new: new[k] = len(v) + len(mix); h = a[k[0]] / (a[k[0]] - a[k[1]]); mix.append((k[0], k[1], h))
        return new[k]
    for tri in f:
        q = s[tri]
        if not ((q > 0).any() and (q < 0).any()): out.append(tri); side.append(1 if q.sum() > 0 or not q.any() else -1); continue
        if (q == 0).any(): i = int(np.where(q == 0)[0][0]); o, p, r_ = (int(tri[(i + j) % 3]) for j in range(3)); m = mid(p, r_); out += [(o, p, m), (o, m, r_)]; side += [s[p], s[r_]]; continue
        i = int(np.where(q == -np.sign(q.sum()))[0][0]); o, p, r_ = (int(tri[(i + j) % 3]) for j in range(3)); m, k = mid(o, p), mid(o, r_); out += [(o, m, k), (m, p, r_), (m, r_, k)]; side += [s[o], s[p], s[p]]
    if mix: i, j, h = (np.array(q) for q in zip(*mix)); i, j = i.astype(int), j.astype(int); join = lambda q: np.concatenate([q, q[i] + (q[j] - q[i]) * (h[:, None] if q.ndim > 1 else h)])
    else: join = lambda q: q
    out, side = np.array(out), np.array(side); n = join(n)
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    for own, least in ((-1, 60), (1, 110)):      # no single flecks of rock in the ice, or of ice in the rock
        w = np.where(side == own)[0]; q = out[w]; _, lab = connected_components(coo_matrix((np.ones(len(q) * 2), (np.r_[q[:, 0], q[:, 1]], np.r_[q[:, 1], q[:, 2]])), shape=(len(n), len(n)))); few = np.bincount(lab[q[:, 0]], minlength=lab.max() + 1) < least; side[w[few[lab[q[:, 0]]]]] = -own
    return join(v), n / np.linalg.norm(n, axis=1)[:, None], out, side, [join(a)] + [join(q) for q in A[1:]]
def tag_(far): return far * '_Far'
def brow(far):
    global CAVE
    if not far: CAVE = cave()
    P, N, f, *A = CAVE; v, n, f, A = slim(P, N, f, A, 1500 if far else 7200, 1 + 2.2 * np.exp(-(A[0] / .5) ** 2) + 1.2 * A[2])
    # every face is ice or rock. The ice's edge is cut through the faces along its own line; there each has its own points
    v, n, f, side, (ice, deep, close, white) = cut_along(v, n, f, A); f = f if (np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]) * n[f].sum(1)).sum() > 0 else f[:, ::-1]      # one skin, one way round: a small fold turned by its own normal would be a hole to look through
    of = side > 0; ids = np.unique(np.r_[f[~of].ravel(), f[of].ravel() + len(v)]); at = -np.ones(2 * len(v), int); at[ids] = np.arange(len(ids)); f = np.concatenate([at[f[~of]], at[f[of] + len(v)]]); is_ice = (ids >= len(v)) * 1.; v, n, ice, deep, close, white = (q[ids % len(v)] for q in (v, n, ice, deep, close, white))
    rock = np.clip((.70 - n[:, 1] + noise(v, 3., 2) * .10 + noise(v, 8., 1) * .10) / .22, 0, 1) * (1 - white) * (1 - is_ice); dark = np.exp(-deep / 5.)[:, None]; under_ = np.clip(.35 - n[:, 1], 0, 1)[:, None] * close[:, None]; rime = np.clip(1 - ice / .75, 0, 1) * is_ice      # ice is white with rime at its thin edge, clear and darker where it is thick
    c = (lit(v, n) + np.array([.07, .075, .085]) + .15 * rock[:, None]) * (.35 + .65 * dark) + (1 - dark) * np.array([.02, .10, .16]) + under_ * np.array([.10, .24, .31]) * (1 - is_ice[:, None] * .6); c *= 1 - (is_ice * (1 - rime) * np.clip(.26 + .30 * noise(v, 2.4, 1), 0, .6))[:, None]
    m = low(v[:, 0], v[:, 2]); m = np.where(np.isnan(m) | (v[:, 2] < 97) | (is_ice > 0), 1, np.clip((v[:, 1] - m) / 1.6, 0, 1))[:, None]; c = c * m + snow_light(v[:, 0], v[:, 2]) * (1 - m); rock = rock * m[:, 0]      # where it runs out it has the ground's own light
    add('Gate' + tag_(far), v, n, np.c_[np.clip(c, 0, 1.25) / 1.25, rock], np.stack([np.full(len(v), 9.), 60 + (78 - 40 * rime) * is_ice], 1), f)
    if far: x, y = arch(np.linspace(0, math.pi, 9), W_[4], H_[4]); q = np.r_[[F_[4] + U_[4] * 3], F_[4] + np.outer(np.r_[x[:1], x, x[-1:]], R_[4]) + np.outer(np.r_[-.6, y, -.6], U_[4])]; k = len(q) - 1; n = np.tile(-T_[4], (len(q), 1)); add('GateIn_Far', q, n, np.c_[np.tile(SKYL * .5, (len(q), 1)), np.zeros(len(q))], np.stack([np.full(len(q), .5), np.full(len(q), 220.)], 1), facing(q, n, np.array([(0, i + 1, (i + 1) % k + 1) for i in range(k)]))); return
    # icicles in groups under the brow: each a slightly bent, knotty spear, its wide root well inside the ice
    g = np.random.default_rng(8); I, J, K = [], [], []; q = v[f].mean(1); k_ = near_way(q, 40)[0]; q = q[(n[f].mean(1)[:, 1] < -.45) & (is_ice[f].min(1) > .5) & (ice[f].mean(1) > .08) & (k_ < .9)]; q = q[g.permutation(len(q))]; heads = []
    for b in q:
        if len(heads) < 16 and all(np.linalg.norm(b - c) > 1.5 for c in heads): heads.append(b)
    for c in heads:
        big = g.uniform(.5, 1.5)
        for _ in range(g.integers(3, 8)):
            b = c + np.array([g.normal() * .40, 0, g.normal() * .22]); y = b[1] + np.arange(-1., 1.6, .05); y = y[SOLID(np.stack([np.full(len(y), b[0]), y, np.full(len(y), b[2])], 1)) < 0]
            if not len(y) or y[0] > b[1] + .9: continue
            l = min(.55 + g.gamma(1.8, .60) * big, 3.0); r = .06 + .055 * l; b[1] = y[0] + .38 + .08 * l; th = np.arange(5) / 5 * 2 * math.pi + g.random(); lean = g.normal(size=2) * .035 * l; m = sum(len(q) for q in I); rings = []
            if SOLID(b[None] + np.stack([np.cos(th) * r * 1.6, 0 * th, np.sin(th) * r * 1.6], 1)).max() > -.02: continue
            for q_, w in ((0, 1.6), (.2, 1.05 * g.uniform(.9, 1.15)), (.55, .56 * g.uniform(.85, 1.3)), (.80, .27)): rings.append(np.stack([b[0] + lean[0] * q_ * q_ + np.cos(th) * r * w, np.full(5, b[1] - l * q_), b[2] + lean[1] * q_ * q_ + np.sin(th) * r * w], 1))
            I.append(np.concatenate(rings + [[[b[0] + lean[0], b[1] - l, b[2] + lean[1]]]])); J.append(np.r_[np.tile(np.stack([np.cos(th), 0 * th + .12, np.sin(th)], 1), (4, 1)), [[0, -1., 0]]]); K += [q_ for a in range(3) for i_ in range(5) for q_ in ((m + a * 5 + i_, m + a * 5 + (i_ + 1) % 5, m + a * 5 + 5 + i_), (m + a * 5 + (i_ + 1) % 5, m + a * 5 + 5 + (i_ + 1) % 5, m + a * 5 + 5 + i_))] + [(m + 15 + i_, m + 15 + (i_ + 1) % 5, m + 20) for i_ in range(5)]
    I, J, K = np.concatenate(I), np.concatenate(J), np.array(K); J /= np.linalg.norm(J, axis=1)[:, None]; tip = np.tile(np.r_[np.repeat([0, .2, .55, .8], 5), 1.], len(I) // 21)[:, None]; add('GateIce', I, J, np.c_[np.clip(lit(I, J) * (.75 + .5 * tip) + .10 * tip, 0, 1.25) / 1.25, np.zeros(len(I))], np.stack([np.full(len(I), 9.), np.full(len(I), 138.)], 1), facing(I, J, K))
def mouth(far):
    tag = far * '_Far'; at = np.array([MID, CAVE_Y, BACK_Z - 2.2]); p, n, f, line, _ = ring(far, 11 if far else 31, 5 if far else 10, 1., ARCH_W, ARCH_H, 3.); P = p + at; add('Mouth' + tag, P, n, np.c_[lit(P, n) / 1.25, np.zeros(len(P))], np.stack([p[:, 0], np.full(len(p), 140.)], 1), facing(P, n, f))
    if far: p, n, f, d = throat(line, far, 2.9, -.02); P = p + at; add('MouthIn' + tag, P, n, np.c_[np.tile(SKYL * .5, (len(P), 1)), np.zeros(len(P))], np.stack([d, np.full(len(p), 220.)], 1), facing(P, n, f))
    else:      # snow between the tunnel's floor and the start's, a hand under both
        x, z = np.meshgrid(MID + np.linspace(-6, 6, 5), [BACK_Z + .5, BACK_Z - .6, BACK_Z - 1.7, BACK_Z - 2.7]); p = np.stack([x.ravel(), np.full(x.size, CAVE_Y - .025), z.ravel()], 1); n = np.tile([0, 1., 0], (len(p), 1)); add('CaveFloor', p, n, np.c_[lit(p, n) * [[.75, .82, .9]] / 1.25, np.zeros(len(p))], np.stack([np.full(len(p), 9.), np.full(len(p), 60.)], 1), facing(p, n, field(4, 5)))
    brow(far)
def landing(far):
    # the shoulder to land on: only what stands above the mountain is drawn, and it runs out into it over metres
    s = 3.6 if far else 2.4; X, Z = np.meshgrid(np.arange(-74, -9.9, s), np.arange(-8 - 8 * s, 74 + DZ, s)); G = ground(X, Z); own = low(X, Z); G = np.where((X >= GX[0]) & (Z >= GZ[0]) & (Z < 50 + DZ), np.minimum(G, np.where(np.isnan(own), G - 30, own)), G); a, t = along(X, Z); Y = hill(X, Z); near_ice = np.clip((-past_rim(X, Z) - 7.5) / 4, 0, 1); rough = near_ice * np.clip(np.maximum(np.abs(t) - np.maximum(half(a) - 1, 5.2), np.where(X < -38, BEHIND - 1 - a, -9)) / 3, 0, 1)
    lump = gaussian_filter(rng.normal(size=X.shape), 1.3 if far else 2.); lump /= lump.std(); wave = gaussian_filter(rng.normal(size=X.shape), 2. if far else 3.6); Y = Y + (lump * .22 + wave / wave.std() * .55) * rough; own = Y; E = Y - G; w = 1.6 + 1.8 * rough; Y = G + np.where(E > w, E, np.where(E > -w, (E + w) ** 2 / (4 * w), 0)); E = Y - G; on = (E > .014) & (Z < 72 + DZ); k_, t_, h_ = near_way(np.stack([X, Y, Z], -1).reshape(-1, 3)); open_ = ((k_ > 5.) & (np.abs(t_) < np.interp(k_, S_, W_) - 1.2) & (k_ < 45)).reshape(X.shape); on &= ~open_; gone = past_rim(X, Z) > -.5      # there the glacier's own snow goes on
    grown = on.copy()
    for i in (-1, 0, 1):
        for j in (-1, 0, 1): grown |= np.roll(np.roll(on, i, 0), j, 1)
    dz_, dx_ = np.gradient(G, s); wall = np.clip((np.hypot(dx_, dz_) - .8) / .5, 0, 1); wall = np.maximum.reduce([np.roll(np.roll(wall, i, 0), j, 1) for i in (-1, 0, 1) for j in (-1, 0, 1)]); wall = np.maximum(wall, np.clip((G - own - .5) / .7, 0, 1))      # into the rock, not up along it
    Y = np.where(on, Y - np.maximum(Y - own - .5, 0) * wall, G - .12 - np.maximum(G - .12 - own - .3, 0) * wall); y_ = Y.ravel()
    for _ in range(6): q_, u_, _h = near_way(np.stack([X.ravel(), y_, Z.ravel()], -1)); y_ = np.where(np.abs(q_) < 60, np.interp(q_, S_, F_[:, 1]) + np.minimum(q_, 0) * T_[0, 1], y_)      # how far in and how far aside a place lies at the height of the floor
    deep = (np.interp(q_, [-2.6, -.9], [0, 1.]) * np.clip((np.interp(q_, S_, W_) + 2.6 - np.abs(u_)) / 1.2, 0, 1) * (q_ < 45)).reshape(X.shape); fl = (np.interp(q_, S_, F_[:, 1]) + np.minimum(q_, 0) * T_[0, 1] - np.interp(q_, [-.6, .6, 3], [-.02, .12, .7])).reshape(X.shape); Y = np.where(deep > 0, Y * (1 - deep) + np.minimum(Y, fl) * deep, Y); grown &= ~open_ & ~gone;
    grid('Hill' + far * '_Far', X, Y, Z, grown, np.stack([X - MID, np.full(Z.shape, 60.)], -1), np.clip(E / 1.6, 0, 1))
# the lesson board: a slab of ice standing in the snow, a little to the side of whoever waits in the lane. Every player sees their own over their own lane (the page moves it), so it can be small
BOARDS = [dict(x=round(MID + (LANES / 2 - .5 - i) * APART + (-1 if i == 0 else 1) * 2.2, 2), y=PAD_Y + 1.35, z=round(START + 1.1, 2), yaw=(-1 if i == 0 else 1) * 45.) for i in range(LANES)]; BOARD_W, BOARD_H, KEYS_Y = 2.43, 1.88, -1.14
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
def under(M, ref, C):
    """lowers the corners of the great mountain (one number a metre, as in cut()) until it stands nowhere over the ramp's own snow nor over First Thaw's ground within 55 m of the hut"""
    d = open('output/first_thaw/bin/peak.bin', 'rb').read(); o = 0; T = []; w, h = M.shape[1], M.shape[0]
    def block(kind):
        nonlocal o; r, c = struct.unpack_from('<ii', d, o); a = np.frombuffer(d, kind, r * c, o + 8).reshape(r, c); o += 8 + r * c * 4; return a
    for _ in range(int(block('<i4').ravel()[0])): p = block('<f4').reshape(-1, 3).astype(float); block('<f4'); T.append(p[block('<i4').reshape(-1, 3)])
    T = np.concatenate(T); lo, hi = T.min(1), T.max(1); T = T[(hi[:, 0] > CUT_X[0]) & (lo[:, 0] < -4) & (hi[:, 2] > CUT_Z[0]) & (lo[:, 2] < 30)]; r = np.hypot(T[..., 0], T[..., 2]); t = np.clip((r - 56) / 9, 0, 1); T[..., 1] -= 1.4 * (1 - t * t * (3 - 2 * t)); u, v = np.round(T[..., 0] - CUT_X[0]).astype(int), np.round(T[..., 2] - CUT_Z[0]).astype(int); on = (u >= 0) & (v >= 0) & (u < w) & (v < h); u, v = np.clip(u, 0, w - 1), np.clip(v, 0, h - 1)
    x, z = np.meshgrid(np.arange(-62., -11, 1.5), np.arange(-54., 12, 1.5)); near = np.hypot(x, z) < 55; x, z = x[near], z[near]; g = np.minimum(ground(x, z), C[np.round(z - CUT_Z[0]).astype(int), np.round(x - CUT_X[0]).astype(int)]); R = np.r_[ref - [0, .8, 0], np.stack([x, g - .35, z], 1)]; M = M.copy(); first = None
    A, B, D = T[:, 0], T[:, 1], T[:, 2]; det = (B[:, 0] - A[:, 0]) * (D[:, 2] - A[:, 2]) - (D[:, 0] - A[:, 0]) * (B[:, 2] - A[:, 2]); pairs = []
    for k in range(len(T)):
        if abs(det[k]) < 1e-6: continue
        q = R[:, 0] - A[k, 0], R[:, 2] - A[k, 2]; a = (q[0] * (D[k, 2] - A[k, 2]) - q[1] * (D[k, 0] - A[k, 0])) / det[k]; b = (q[1] * (B[k, 0] - A[k, 0]) - q[0] * (B[k, 2] - A[k, 2])) / det[k]; i = np.nonzero((a >= -.001) & (b >= -.001) & (a + b <= 1.001))[0]
        if len(i): pairs.append((k, np.stack([1 - a[i] - b[i], a[i], b[i]], 1), R[i, 1]))
    for turn in range(40):
        worst = 0.; n = 0
        for k, W, y in pairs:
            Y = np.where(on[k], np.minimum(T[k, :, 1], M[v[k], u[k]]), T[k, :, 1]); e = float((W @ Y - y).max())
            if e > .02: n += 1; worst = max(worst, e); [M.__setitem__((v[k, c], u[k, c]), min(M[v[k, c], u[k, c]], Y[c] - e)) for c in range(3) if on[k, c]]
        first = first or (n, worst)
        if not n: break
    print('great mountain over the ramp or the near ground: %d triangles, %.1f m before; %d, %.1f m after %d turns' % (*first, n, worst, turn)); return M
def sink(C):
    """lowers the ground's own points, 4 m apart, until none of their triangles looks through the glacier's crevasse"""
    global TRENCH; V = ICE[ICE_T > .12][:, 3:-2]; q = [V.reshape(-1, 3)]; a_, b_, c_, d_ = V[:-1, :-1], V[1:, :-1], V[:-1, 1:], V[1:, 1:]
    for u in (.25, .5, .75):
        for w in (.25, .5, .75): q.append((a_ * (1 - u) * (1 - w) + b_ * u * (1 - w) + c_ * (1 - u) * w + d_ * u * w).reshape(-1, 3))
    q = np.concatenate(q); q = q[q[:, 1] < top(q[:, 0], q[:, 2]) + .3]; gx, gz = np.arange(-64, 1, 4), np.arange(-40, 25, 4); X, Z = np.meshgrid(gx, gz); i, j = Z - CUT_Z[0], X - CUT_X[0]; L = np.minimum(ground(X, Z), C[i, j]); was = L.copy(); u, v = (q[:, 0] - gx[0]) / 4, (q[:, 2] - gz[0]) / 4; a, b = np.floor(u).astype(int), np.floor(v).astype(int); fx, fz = u - a, v - b; r = fx > fz; ids = np.stack([b * len(gx) + a, (b + 1) * len(gx) + a + 1, np.where(r, b * len(gx) + a + 1, (b + 1) * len(gx) + a)], 1); W = np.stack([1 - np.maximum(fx, fz), np.minimum(fx, fz), np.abs(fx - fz)], 1); l = L.ravel().copy()
    for turn in range(600):
        e = (l[ids] * W).sum(1) - q[:, 1] + .15; k = int(e.argmax())
        if e[k] <= 0: break
        m = W[k] > .2; l[ids[k][m]] -= e[k] * W[k][m] / (W[k][m] ** 2).sum()
    L = l.reshape(L.shape); low_ = L < was - .01; C[i[low_], j[low_]] = np.minimum(C[i[low_], j[low_]], L[low_]); TRENCH = q; print('crevasse: ground lowered at', int(low_.sum()), 'points, at most %.1f m, left over %.2f m, turns %d' % ((was - L).max(), max(e[k], 0), turn), [(int(x), int(z), round(float(d), 1)) for x, z, d in zip(X[low_], Z[low_], (was - L)[low_])])
def cut(cap):
    """how high First Thaw's own ground and the great mountain may stand where the ramp lies in the hillside (output/practice/cut.bin, one number a metre: x CUT_X.., z CUT_Z..; 999 anywhere else), and a third layer for the ground's own points: 1 open, for the tunnel's mouth, 2 only not drawn, where it runs under the great mountain. The ground's points lie 4 m apart, so whatever is nearer than that goes down, too; the skin's own rim covers 6 m. output/practice/peak_open.bin: the mountain's triangles that stood in the tunnel, and what is left of them"""
    k = 4 + 18; q = [SKIN[:, :k + 1:1].reshape(-1, 3)]; z, x = np.meshgrid(np.arange(BACK_Z, LIP - 4, 1.), np.linspace(MID - IN, MID + IN, 11)); q.append(np.stack([x.ravel(), run_y(z.ravel()), z.ravel()], 1)); q = np.concatenate(q); q = q[q[:, 1] < top(q[:, 0], q[:, 2]) + 1.2]; q = q[q[:, 2] < LIP - 4]
    X, Z = np.meshgrid(np.arange(CUT_X[0], CUT_X[1] + 1.), np.arange(CUT_Z[0], CUT_Z[1] + 1.)); C = np.full(X.shape, 999.)
    for a, y, b in q: near = (np.abs(X - a) < 4.3) & (np.abs(Z - b) < 4.3); C[near] = np.minimum(C[near], y - .45)
    sink(C); REF = np.r_[q, TRENCH]; M = C.copy(); y_, x_ = np.meshgrid(np.arange(BACK_Z, BACK_Z - 3.4, -1.), np.arange(MID - 5, MID + 5.1, 1.))      # room for the cave behind the wall
    for a, b in zip(x_.ravel(), y_.ravel()): near = (np.abs(X - a) < 4.3) & (np.abs(Z - b) < 4.3); C[near] = np.minimum(C[near], CAVE_Y - .35)
    O = np.zeros(X.shape); own, gone = cap
    for j, b in enumerate(GZ):
        for i, a in enumerate(GX): v, u = int(b - CUT_Z[0]), int(a - CUT_X[0]); C[v, u] = min(C[v, u], own[j, i]); O[v, u] = gone[j, i]
    # the ground under the great mountain is drawn further down (ThawKit.hlsl PeakRoom), and there the tunnel runs through it
    x, z = np.meshgrid(np.arange(-44., 41, 4), np.arange(-128., 4 * math.ceil(BACK_Z / 4) + 2, 4)); g = np.minimum(ground(x, z), C[(z - CUT_Z[0]).astype(int), (x - CUT_X[0]).astype(int)]); soft = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1)); room = soft(57, 81, np.hypot(x, z)) * (1 - soft(1.366, 1.436, np.abs(np.arctan2(x, -z)))); P = np.stack([x, g - room * (12 + .45 * np.maximum(g, 0)), z], -1).reshape(-1, 3); f = np.concatenate([field(*x.shape)]); n = x.shape[1]; a = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel(); f = np.concatenate([np.stack([a, a + n + 1, a + 1], 1), np.stack([a, a + n, a + n + 1], 1)]); hit = crossing(P, f, .6); todo = f[hit]; count = np.bincount(todo.ravel(), minlength=len(P)); hide = []
    while len(todo): v = int(np.bincount(todo.ravel()).argmax()); hide.append(v); todo = todo[(todo != v).all(1)]
    for v in hide: assert room.ravel()[v] > .99 and top(x.ravel()[v], z.ravel()[v]) > P[v, 1] + 8, 'the ground may only go where the great mountain hides it'; O[int(z.ravel()[v] - CUT_Z[0]), int(x.ravel()[v] - CUT_X[0])] = 2
    at_ = 4 * round((BACK_Z - 7.7) / 4)
    for a in range(-36, -19, 4): assert ground(np.array([float(a)]), np.array([float(at_)]))[0] > CAVE_Y + 9; O[int(at_ - CUT_Z[0]), int(a - CUT_X[0])] = 1      # the last of the tunnel comes up through the ground here, deep in the mountain: whoever rides it must not meet that ground
    np.stack([C, M, O]).astype('<f4').tofile(OUT + 'cut.bin'); down_ = top(X, Z) - C; print('cut: %d m2 go down, at most %.1f m, open %d points, not drawn under the mountain %d of %d triangles through' % ((down_ > 0).sum(), down_[C < 900].max(), (O == 1).sum(), len(hide), hit.sum()))
    M = under(M, REF, C); C_ = np.fromfile(OUT + 'cut.bin', '<f4').reshape(3, *X.shape); C_[1] = M; C_.tofile(OUT + 'cut.bin')
    d = open('output/first_thaw/bin/peak.bin', 'rb').read(); o = 0; go = []; more = []; total = 0
    def block(kind):
        nonlocal o; r, c = struct.unpack_from('<ii', d, o); a = np.frombuffer(d, kind, r * c, o + 8).reshape(r, c); o += 8 + r * c * 4; return a
    for i in range(int(block('<i4').ravel()[0])):
        p = block('<f4').reshape(-1, 3).astype(float); uv = block('<f4').reshape(-1, 2); f = block('<i4').reshape(-1, 3); r = np.hypot(p[:, 0], p[:, 2]); t = np.clip((r - 56) / 9, 0, 1); p[:, 1] -= 1.4 * (1 - t * t * (3 - 2 * t)); u, v = np.round(p[:, 0] - CUT_X[0]).astype(int), np.round(p[:, 2] - CUT_Z[0]).astype(int); on = (u >= 0) & (v >= 0) & (u < X.shape[1]) & (v < X.shape[0]); p[on, 1] = np.minimum(p[on, 1], M[v[on], u[on]]); hit = np.nonzero(crossing(p, f, .3))[0]; total += len(f); go.append(hit); n_ = 16; at = {}; w = []
        for a in range(n_ + 1):
            for b in range(n_ + 1 - a): at[a, b] = len(w); w.append((a / n_, b / n_, 1 - (a + b) / n_))
        w = np.array(w); small = np.array([(at[a, b], at[a + 1, b], at[a, b + 1]) for a in range(n_) for b in range(n_ - a)] + [(at[a + 1, b], at[a + 1, b + 1], at[a, b + 1]) for a in range(n_ - 1) for b in range(n_ - 1 - a)]); q = np.einsum('wk,tkc->twc', w, p[f[hit]]).reshape(-1, 3); qu = np.einsum('wk,tkc->twc', w, uv[f[hit]]).reshape(-1, 2); t = (small[None] + np.arange(len(hit))[:, None, None] * len(w)).reshape(-1, 3); t = t[~crossing(q, t, .3)] if len(t) else t; use, t = np.unique(t, return_inverse=True); more.append((q[use], qu[use], t.reshape(-1, 3)))
        if len(hit): c = p[f[hit]].reshape(-1, 3); print('great mountain, piece', i, ':', len(hit), 'triangles go, x %.0f..%.0f y %.0f..%.0f z %.0f..%.0f' % (c[:, 0].min(), c[:, 0].max(), c[:, 1].min(), c[:, 1].max(), c[:, 2].min(), c[:, 2].max()))
    with open(OUT + 'peak_open.bin', 'wb') as w:      # per piece: which triangles go, and what is left of them
        w.write(struct.pack('<ii', total, len(go)))
        for h, (q, u, t) in zip(go, more): w.write(struct.pack('<iii', len(h), len(q), len(t))); w.write(h.astype('<i4').tobytes()); w.write(q.astype('<f4').tobytes()); w.write(u.astype('<f4').tobytes()); w.write(t.astype('<i4').tobytes())
CUT_X, CUT_Z = (-64, 40), (-130, 150)      # ThawBuild.Cap has the same
SKIN_AT = np.arange(-50, -4, .5), np.arange(-130, 0, .5)

def apron(far):
    """towards the yard and the free ride the snow over the steep side ended as an open edge up to .8 m over the ground, and one saw through under it: it runs out into the ground"""
    i = [j for j, o in enumerate(out) if o[0] == 'Flank' + far * '_Far'][0]; name, p, n, c, u, f = out[i]; key = np.unique(np.round(p, 3), axis=0, return_inverse=True)[1].ravel(); first = np.full(key.max() + 1, -1); first[key[::-1]] = np.arange(len(p))[::-1]; g = key[f]
    e = np.concatenate([g[:, [0, 1]], g[:, [1, 2]], g[:, [2, 0]]]); _, back, count = np.unique(np.sort(e, 1), axis=0, return_inverse=True, return_counts=True); e = first[e[count[back.ravel()] == 1]]      # each open edge once, as its triangle runs
    floor = lambda q: np.where(np.isnan(low(q[:, 0], q[:, 2])) | (q[:, 2] < GZ[0]), ground(q[:, 0], q[:, 2]), low(q[:, 0], q[:, 2])); over = p[:, 1] - floor(p); a, b = p[e[:, 0]], p[e[:, 1]]; d = b - a; side = np.stack([-d[:, 2], d[:, 0]], 1); side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    mid = (a + b) / 2; here = (mid[:, 0] > -12.6) & (mid[:, 2] > 12) & (mid[:, 2] < 89) & (over[e].max(1) > -.15) & (over[e].max(1) < 2.5); t_ = np.maximum.reduce([over[e[:, 0]], over[e[:, 1]]])
    probe = mid[:, [0, 2]] + side * .3; inside = above(p, f, probe[:, 0], probe[:, 1]) > -900; side = np.where(inside[:, None], -side, side); e, side = e[here], side[here]; use = np.unique(e); at = {v: k for k, v in enumerate(use)}; way = np.zeros((len(use), 2))
    for (v, w), s in zip(e, side): way[at[v]] += s; way[at[w]] += s
    way /= np.maximum(np.linalg.norm(way, axis=1, keepdims=True), 1e-9); rings = [p[use]]; rise = np.maximum(over[use], 0)
    for k, (far_out, left) in enumerate([(.45, .62), (1., .25), (1.7, 0.)]): q = p[use].copy(); q[:, [0, 2]] += way * (.5 + rise * 1.9)[:, None] * far_out; q[:, 1] = floor(q) + rise * left - (.28 if k == 2 else .02); rings.append(q)
    m = len(use); q = np.concatenate(rings); t = []
    for v, w in e:
        for k in range(3): x, y = at[v] + k * m, at[w] + k * m; t += [(y, x, x + m), (y, x + m, y + m)]
    t = np.array(t); up_ = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); t[up_[:, 1] < 0] = t[up_[:, 1] < 0][:, ::-1]; up_ = np.cross(q[t[:, 1]] - q[t[:, 0]], q[t[:, 2]] - q[t[:, 0]]); nn = np.zeros(q.shape)
    for k in range(3): np.add.at(nn, t[:, k], up_)
    nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); nn[:m] = n[use]; cc = np.c_[snow_light(q[:, 0], q[:, 2]) / 1.25, np.zeros(len(q))]; cc[:m] = c[use]; cc[m:2 * m, :3] = (cc[m:2 * m, :3] + c[use][:, :3]) / 2
    out[i] = (name, np.r_[p, q], np.r_[n, nn], np.r_[c, cc], np.r_[u, np.tile([[9., 60.]], (len(q), 1))], np.r_[f, t + len(p)]); print('apron', name, 'edges', len(e), 'triangles', len(t), 'from x %.1f..%.1f z %.1f..%.1f, highest %.2f' % (*np.sort(p[use][:, 0])[[0, -1]], *np.sort(p[use][:, 2])[[0, -1]], rise.max()))

if __name__ == '__main__':
    cap = opening()
    for far in (False, True): run(far); nose(far); landing(far); mouth(far); flank(far); scarp(far); glacier(far); tucked(far); rooted(far); apron(far)
    tunnel(); cut(cap); board(); signs(); import practice_arc; RAIL = practice_arc.add(sys.modules['__main__'])      # the grind rail, last: what it draws from rng changes nothing else
    with open(OUT + 'shape.bin', 'wb') as o:
        o.write(struct.pack('<i', len(out)))
        for name, *arr, f in out:
            b = name.encode(); o.write(struct.pack('<i', len(b)) + b)
            for q in arr: o.write(struct.pack('<ii', *q.shape)); o.write(q.astype('<f4').tobytes())
            o.write(struct.pack('<ii', *f.shape)); o.write(f.astype('<i4').tobytes())
    X, Z = np.meshgrid(*SKIN_AT); np.maximum.reduce([above(p, f, X, Z) for n, p, *_, f in out if n in ('Nose', 'Run', 'Hill')]).astype('<f4').tofile(OUT + 'skin.bin')      # for practice_clear.py
    places = [dict(x=round(MID + (LANES / 2 - .5 - i) * APART, 2), y=round(float(run_y(START - .9)), 2), z=START - .9) for i in range(LANES)]      # first the lane next to the terrace
    plan = dict(mid=MID, half=HALF, apart=APART, bend=BEND, turn=math.degrees(TURN), padY=PAD_Y, boardW=BOARD_W, boardH=BOARD_H, keysY=KEYS_Y, lip=LIP, lipY=LIP_Y, start=START, places=places, boards=BOARDS, back=BACK_Z, gate=[round(float(along(F_[0, 0], F_[0, 2])[0]), 2), round(float(along(F_[0, 0], F_[0, 2])[1]), 2), round(float(F_[0, 1]), 2)], way=knots(), drops=[dict(x=round(-20.6 - 2 * i, 2), y=round(float(hill(-20.6 - 2 * i, 19.)) + .95, 2), z=19.) for i in range(LANES)], up=math.degrees(UP), drop=math.degrees(DROP), round=R, arc=RAIL)
    for q in (OUT + 'shape.json', OUT + 'places.json' if TRY else 'Assets/Alpspace/Practice/places.json'): open(q, 'w', newline='\n').write(json.dumps(plan, indent=1))
    size = sum(len(a) * 4 * (3 + 1 + 1 + 1) + len(f) * 6 for _, a, *_, f in out)
    for name, p, n, c, u, f in out:
        g = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); bad = ((g * n[f[:, 0]]).sum(1) < 0); bad.any() and print('   wrong way round:', p[f[bad, 0]][:6].round(2).tolist(), 'area', (np.linalg.norm(g[bad], axis=1)[:6] / 2).round(4).tolist()); print(f'{name:12} points {len(p):5} triangles {len(f):5}  faces against their normals {int(((g * n[f[:, 0]]).sum(1) < 0).sum())}  empty {int((np.linalg.norm(g, axis=1) < 1e-6).sum())}  light {c.mean(0).round(2)}  y {p[:, 1].min():.1f}..{p[:, 1].max():.1f}')
    print('near', sum(len(q[-1]) for q in out if not q[0].endswith('_Far')), 'far', sum(len(q[-1]) for q in out if q[0].endswith('_Far')), 'about %.0f KB' % (size / 1024)); print('foot of the drop z %.1f y %.1f' % (FOOT, FOOT_Y), 'places', places)
