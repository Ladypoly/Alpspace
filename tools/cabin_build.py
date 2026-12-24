"""The cable car players wait in while the hut or a slope loads: cabin, frost, and what passes outside. Unity axes: x right, y up, z ahead.
blender -b --factory-startup --python-exit-code 1 --python tools/cabin_build.py [-- shot]
Colour of the cabin: rgb tint, alpha how far a part swings. Outside is a snowstorm: UV of the passing parts is (phase, kind): 0 still, 1 pylon, 2 cabin coming the other way."""
import bpy, bmesh, sys, os, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import meshkit as mk
from hub_lib import export_fbx
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "Assets", "Alpspace", "Cabin")
SHOT = "shot" in sys.argv
K = 4.0  # the kit's bevels are made for houses, so everything is built four times as large and shrunk at the end
mk.STRIP.clear()
mk.STRIP.update(oak=0, dark=1, red=2, cream=3, iron=4, brass=5, wool=6, leather=7)
mk.TILE_U, mk.TILE_V = 2.0 * K, .5 * K
bpy.ops.wm.read_factory_settings(use_empty=True)
W, L, R = 1.5, 2.25, .55          # half width, half length, corner
SILL, HEAD, TOP = .80, 2.08, 2.60
rng = np.random.default_rng(7)


def plan(inset, seg=6):
    """The wall's outline, `inset` metres further in, with the same points for every inset. Seen from above it runs clockwise."""
    w, l, r = W - inset, L - inset, max(R - inset, .02)
    pts = []
    for cx, cz, a0 in ((w - r, l - r, 90), (w - r, -l + r, 0), (-w + r, -l + r, -90), (-w + r, l - r, -180)):
        for k in range(seg + 1):
            a = math.radians(a0 - 90 * k / seg)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return np.array(pts)


class Cab(mk.Geo):
    """Geo in metres, with a swing weight for each face. As in the kit, (b-a)x(c-a) points at the viewer in x, y, z; `make` turns that over for Blender's mirrored axes."""
    swing = 0.0

    def face(self, pts, uv, tint=(1, 1, 1)):
        super().face(pts, uv, (*tint[:3], self.swing))

    def b(self, c, s, strip, tint=(1, 1, 1), R=None, bevel=.03, seed=0, ends=None):
        self.box(np.array(c) * K, np.array(s) * K, strip, tint, R, bevel, seed, ends)

    def t(self, pts, r, sides=8, strip="brass", tint=(1, 1, 1), cap=True):
        self.tube(np.array(pts, float) * K, np.array(r) * K, sides, strip, tint, cap)

    def turn(self, prof, c, sides=16, strip="brass", tint=(1, 1, 1), R=None):
        self.lathe([(a * K, h * K) for a, h in prof], np.array(c) * K, sides, strip, tint, R)

    def quad(self, pts, strip, tint=(1, 1, 1), along=None, off=(0, 0)):
        self.poly(np.array(pts, float) * K, strip, tint, along, off)

    def ring(self, prof, strip, tint=(1, 1, 1), skip=()):
        """Runs a profile of (inset, height) round the whole cabin; it is seen from inside when it climbs."""
        for i in range(len(prof) - 1):
            (a0, y0), (a1, y1) = prof[i], prof[i + 1]
            P, Q = plan(a0), plan(a1)
            n = len(P)
            s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([plan(0), plan(0)[:1]]), axis=0), axis=1))]) * K
            v0 = sum(math.dist(prof[j], prof[j + 1]) for j in range(i)) * K
            v1 = v0 + math.dist(prof[i], prof[i + 1]) * K
            top = max(sum(math.dist(prof[j], prof[j + 1]) for j in range(len(prof) - 1)) * K, mk.TILE_V)
            for k in range(n):
                k2 = (k + 1) % n
                if np.linalg.norm(P[k] - P[k2]) < 1e-6 or k in skip:
                    continue
                pts = [(P[k][0], y0, P[k][1]), (P[k2][0], y0, P[k2][1]), (Q[k2][0], y1, Q[k2][1]), (Q[k][0], y1, Q[k][1])]
                vv = lambda v: (mk.STRIP[strip] + .03 + .94 * v / top) / 8
                self.face(np.array(pts[::-1]) * K, [(s[k] / mk.TILE_U, vv(v1)), (s[k + 1] / mk.TILE_U, vv(v1)), (s[k + 1] / mk.TILE_U, vv(v0)), (s[k] / mk.TILE_U, vv(v0))], tint)

    def pillow(self, c, size, strip="wool", tint=(1, 1, 1), n=(8, 9), R=None, dent=0.0, puff=.42):
        """A stuffed cushion: full in the middle, pinched at the seam, with an optional sat-in hollow."""
        R = np.eye(3) if R is None else R
        sx, sy, sz = size
        U, V = np.linspace(-1, 1, n[0] + 1), np.linspace(-1, 1, n[1] + 1)
        sq = lambda t: np.sign(t) * np.abs(t) ** .55  # rows gather towards the seam
        for side in (1, -1):
            P = np.zeros((n[0] + 1, n[1] + 1, 3))
            for i, u in enumerate(sq(U)):
                for j, w in enumerate(sq(V)):
                    h = ((1 - abs(u) ** 5) * (1 - abs(w) ** 5)) ** puff
                    if side > 0:
                        h -= dent * math.exp(-(u * u + w * w) * 3)
                        h += .05 * math.sin(u * 7 + w * 3) * (1 - abs(u)) * (1 - abs(w))
                    pinch = 1 - .035 * (abs(u) * abs(w)) ** 6
                    P[i, j] = (u * sx / 2 * pinch, side * h * sy / 2, w * sz / 2 * pinch)
            P = (np.asarray(c) + (P @ R.T)) * K
            for i in range(n[0]):
                for j in range(n[1]):
                    q = [P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]
                    uv = [((sz * (V[b] + 1) / 2) / 2.0, (mk.STRIP[strip] + .04 + .92 * (U[a] + 1) / 2) / 8) for a, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
                    self.face(q if side > 0 else q[::-1], uv if side > 0 else uv[::-1], tint)

    def band(self, path, widths, thick, strip, tint=(1, 1, 1), across=(1, 0, 0)):
        """A flat thing that follows a line: straps, skis, the snowboard."""
        p = np.asarray(path, float)
        a = np.asarray(across, float)
        t = np.gradient(p, axis=0)
        t /= np.linalg.norm(t, axis=1)[:, None]
        up = np.cross(t, a)
        up /= np.linalg.norm(up, axis=1)[:, None]
        w = np.asarray(widths, float)[:, None] / 2
        A, B, C, D = p - a * w + up * thick / 2, p + a * w + up * thick / 2, p + a * w - up * thick / 2, p - a * w - up * thick / 2
        for i in range(len(p) - 1):
            for q0, q1 in ((A, B), (B, C), (C, D), (D, A)):
                if np.linalg.norm(q0[i] - q1[i]) < 1e-5 and np.linalg.norm(q0[i + 1] - q1[i + 1]) < 1e-5:
                    continue
                q = [q0[i], q1[i], q1[i + 1], q0[i + 1]]
                m = sum(q) / 4
                nn = np.cross(q[1] - q[0], q[2] - q[0])
                if nn @ (m - (p[i] + p[i + 1]) / 2) < 0:
                    q = q[::-1]
                self.quad(q, strip, tint, t[i])
        self.quad([A[0], B[0], C[0], D[0]], strip, tint)
        self.quad([D[-1], C[-1], B[-1], A[-1]], strip, tint)


def snow_uv(g, first):
    """Faces drawn on the leather band's lower part move up to its snow or its lamp glass."""
    for i in range(first[0], len(g.uv)):
        g.uv[i] = [(u, (7 + (.52 + .20 * ((v * 8) % 1)) if first[1] == "snow" else 7 + (.80 + .15 * ((v * 8) % 1))) / 8) for u, v in g.uv[i]]


def leather(g, first):
    for i in range(first, len(g.uv)):
        g.uv[i] = [(u, (7 + .03 + .42 * min(max(v * 8 - 7, 0), 1)) / 8) for u, v in g.uv[i]]


cab = Cab()
# ---- shell: one continuous form ------------------------------------------------
cab.ring([(.03, -.01), (.03, .09), (.02, .10), (-.002, .101)], "iron", (.42, .42, .46))
wall0 = len(cab.f)
cab.ring([(0, .095), (0, .725)], "oak", (.95, .92, .9))
cab.ring([(0, .72), (.05, .735), (.06, .765), (.05, .795), (.03, .80), (-.10, .80)], "dark", (1.25, 1.2, 1.15))
cab.ring([(-.10, HEAD), (.0, HEAD), (.012, HEAD + .012), (.012, HEAD + .09), (0, HEAD + .10)], "red")
cove = [(.45 * (1 - math.cos(a)), HEAD + .10 + (TOP - HEAD - .10) * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)]
cab.ring(cove, "cream", (.98, .97, .95))
# wainscot battens and window posts, round the outline
out0, inn = plan(0), plan(0)
loop = np.vstack([out0, out0[:1]])
run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(loop, axis=0), axis=1))])
total = run[-1]


def at(s):
    s %= total
    i = min(np.searchsorted(run, s, side="right") - 1, len(loop) - 2)
    t = (s - run[i]) / max(run[i + 1] - run[i], 1e-9)
    p = loop[i] * (1 - t) + loop[i + 1] * t
    d = (loop[i + 1] - loop[i]) / max(np.linalg.norm(loop[i + 1] - loop[i]), 1e-9)
    return p, d


def upright(p, d):
    """Axes for a part standing on the wall: x along it, z out of the room."""
    n = np.array([-d[1], d[0]])
    if n @ p < 0:
        n = -n
    x = np.cross([0, 1, 0], [n[0], 0, n[1]])
    return np.stack([x, [0, 1, 0], [n[0], 0, n[1]]], 1), n


for k in range(int(total / .205)):
    p, d = at((k + .5) * total / int(total / .205))
    if p[1] < -L + .02 and abs(p[0]) < .9:
        continue  # the doors have their own panels
    M, n = upright(p, d)
    cab.b((p[0] - n[0] * .004, .41, p[1] - n[1] * .004), (.028, .62, .022), "oak", (.72, .68, .66), M, 0, k)
seg = 7
side_len = 2 * (L - R)
posts = []
for c in range(4):
    posts += [run[c * seg], run[c * seg + seg - 1]]
posts += [run[seg - 1] + side_len * f for f in (1 / 3, 2 / 3)] + [run[2 * seg + seg - 1] + side_len * f for f in (1 / 3, 2 / 3)]
for s in posts:
    p, d = at(s + 1e-4)
    M, n = upright(p, d)
    q = p + n * .045
    cab.b((q[0], (SILL + HEAD) / 2, q[1]), (.062, HEAD - SILL + .02, .10), "red", (1, 1, 1), M, .035, int(s * 10))
    q = p - n * .012
    cab.b((q[0], (SILL + HEAD) / 2, q[1]), (.026, HEAD - SILL - .02, .018), "brass", (1, 1, 1), M, .02)

# ---- floor: worn boards under the bench line, brass strip at the door -----------
nb = 12
for k in range(nb):
    x0, x1 = -W + 2 * W * k / nb, -W + 2 * W * (k + 1) / nb
    g = .003
    zs = [L + .02 - (R - math.sqrt(max(R * R - max(abs(x) - (W - R), 0) ** 2, 0))) for x in (x0 + g, x1 - g)]
    t = .78 + .22 * rng.random()
    worn = 1.12 if abs(x0 + x1) < 1.4 else .92
    cab.quad([(x0 + g, 0, -zs[0]), (x0 + g, 0, zs[0]), (x1 - g, 0, zs[1]), (x1 - g, 0, -zs[1])], "dark", (min(t * worn * 1.3, 1), min(t * worn * 1.22, 1), min(t * worn * 1.15, 1)), (0, 0, 1), (rng.random(), rng.random()))
cab.quad([(-W, -.012, -L), (-W, -.012, L), (W, -.012, L), (W, -.012, -L)], "dark", (.12, .1, .1), (0, 0, 1))
cab.b((0, .004, -L + .10), (1.7, .012, .10), "brass", (.9, .9, .9), bevel=.02)
# ---- ceiling: narrow boards with a joint -------------------------------------------
cw, cl = W - .45, L - .45
nc = 9
for k in range(nc):
    x0, x1 = -cw - .01 + (2 * cw + .02) * k / nc, -cw - .01 + (2 * cw + .02) * (k + 1) / nc
    t = .86 + .14 * rng.random()
    cab.quad([(x0 + .003, TOP, -cl - .01), (x1 - .003, TOP, -cl - .01), (x1 - .003, TOP, cl + .01), (x0 + .003, TOP, cl + .01)], "oak", (t, t * .97, t * .94), (0, 0, 1), (rng.random(), rng.random()))
cab.quad([(-cw - .03, TOP + .008, -cl - .07), (cw + .03, TOP + .008, -cl - .07), (cw + .03, TOP + .008, cl + .07), (-cw - .03, TOP + .008, cl + .07)], "dark", (.2, .18, .17), (0, 0, 1))
# ---- the double door behind you -----------------------------------------------------
z = -L + .012
for sx in (-1, 1):
    for x, w in ((.03, .05), (.84, .07)):
        cab.b((sx * x, 1.08, z), (w, 1.98, .045), "red", seed=3 + sx)
    for y, h in ((.14, .10), (.76, .10), (2.03, .10)):
        cab.b((sx * .435, y, z), (.75, h, .042), "red", seed=int(y * 10))
    cab.b((sx * .435, .45, z - .004), (.74, .50, .02), "cream")
    cab.t([(sx * .115, .92, z + .03), (sx * .115, .94, z + .075), (sx * .115, 1.24, z + .075), (sx * .115, 1.26, z + .03)], .013, 8, "brass")
    for y in (.95, 1.23):
        cab.turn([(.026, 0), (.026, .012), (.014, .02)], (sx * .115, y, z + .02), 10, "brass", R=np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float))
cab.b((0, 1.08, z + .004), (.018, 1.98, .05), "iron", (.35, .35, .38), bevel=.01)
# ---- benches ---------------------------------------------------------------------------
for sx in (-1, 1):
    zc, bl = .12, 2.55
    for k, x in enumerate((1.05, 1.17, 1.29, 1.41)):
        cab.b((sx * x, .435, zc), (.098, .032, bl), "oak", (.95 - .05 * k, .92 - .05 * k, .9 - .05 * k), bevel=.04, seed=k + sx)
    cab.b((sx * .992, .405, zc), (.03, .075, bl), "dark", (1.2, 1.15, 1.1), bevel=.04)
    for zz in (-1.0, .12, 1.24):  # a bent iron foot
        cab.t([(sx * 1.40, .02, zz), (sx * 1.38, .20, zz), (sx * 1.28, .33, zz), (sx * 1.06, .395, zz)], .016, 6, "iron", (.55, .55, .6))
        cab.t([(sx * 1.08, .395, zz), (sx * 1.04, .22, zz), (sx * 1.07, .02, zz)], .016, 6, "iron", (.55, .55, .6))
        cab.turn([(.035, 0), (.035, .008), (.018, .018)], (sx * 1.07, 0, zz), 8, "iron", (.55, .55, .6))
    for k, zz in enumerate((-.72, .12, .96)):
        cab.pillow((sx * 1.225, .495, zz), (.43, .125, .80), dent=.28 if (k + sx) % 2 else .12, tint=(1, 1, 1) if k != 1 else (1.0, .97, .93))
# things someone left: a folded blanket, a flask with its cup, gloves on the sill
BLANKET = len(cab.f)
for i in range(4):
    cab.pillow((1.23, .578 + i * .034, -.86), (.36 - i * .008, .062, .32 - i * .006), "leather", ((.50, .035, .025), (.90, .80, .62))[i == 2], (6, 6), mk.rot_y(6 + i * 2.5), puff=.24)
for i in range(BLANKET, len(cab.uv)):  # plain wool: the snow's fine grain, dyed
    cab.uv[i] = [(u, (7 + .52 + .20 * ((v * 8) % 1)) / 8) for u, v in cab.uv[i]]
cab.turn([(0, 0), (.040, 0), (.042, .01), (.042, .19), (.036, .205), (.030, .212)], (-1.18, .545, .42), 14, "red")
cab.turn([(.034, 0), (.034, .055), (.028, .062), (0, .062)], (-1.18, .757, .42), 14, "brass")
cab.turn([(0, .006), (.027, .006), (.032, .06), (.035, .06), (.029, 0), (0, 0)][::-1], (-1.12, .546, .56), 12, "brass", (.9, .9, .9))
# ---- rails, straps, lamps -------------------------------------------------------------------
for sx in (-1, 1):
    x, y = sx * .66, 2.30
    cab.t([(x, y, -1.45), (x, y, 1.35)], .017, 6, "brass")
    for zz in (-1.45, -.05, 1.35):
        cab.t([(x, y, zz), (x, TOP - .005, zz)], .012, 6, "brass")
        cab.turn([(.034, 0), (.034, .008), (.014, .02)], (x, TOP, zz), 10, "brass", R=np.diag([1., -1, -1]))
        cab.turn([(.0, -.024), (.024, -.012), (.024, .012), (0, .024)], (x, y, zz), 8, "brass")
    for k in range(5):
        zz = -1.15 + k * .56 + (.1 if k > 2 else 0)
        first = len(cab.f)
        for w, y0, y1 in ((.35, .022, -.05), (.7, -.05, -.12)):
            cab.swing = w
            cab.b((x, y + (y0 + y1) / 2, zz), (.030, y0 - y1, .012), "leather", bevel=0)
        cab.b((x, y + .0, zz), (.042, .05, .046), "leather", (.9, .9, .9), bevel=0)
        cab.swing = 1.0
        a = np.linspace(0, 2 * math.pi, 15)
        cab.t(np.stack([x + np.sin(a) * .062, y - .185 + np.cos(a) * .066, np.full(15, zz)], 1), .010, 4, "leather", (1.15, 1.1, 1.05), False)
        leather(cab, first)
        cab.swing = 0.0
for zz in (-.75, .75):
    down = np.diag([1., -1, -1])
    cab.turn([(.175, 0), (.178, .02), (.165, .045), (.148, .052)], (0, TOP, zz), 20, "brass", R=down)
    first = len(cab.f)
    cab.turn([(.15, .045), (.135, .082), (.095, .112), (.045, .126), (0, .13)], (0, TOP, zz), 20, "leather", R=down)
    snow_uv(cab, (first, "lamp"))
    cab.turn([(.022, .126), (.016, .142), (0, .15)], (0, TOP, zz), 8, "brass", R=down)
# ---- the board that shows the way: hangs over the front window ------------------------------
tilt = math.radians(11)
Rb = np.array([[1, 0, 0], [0, math.cos(tilt), math.sin(tilt)], [0, -math.sin(tilt), math.cos(tilt)]])
BC = np.array([0, 2.26, 1.86])
cab.b(BC, (1.72, .46, .035), "dark", (.95, .9, .88), Rb, .04, 5)
for dx, dy, sx, sy in ((0, .215, 1.76, .03), (0, -.215, 1.76, .03), (.865, 0, .03, .46), (-.865, 0, .03, .46)):
    cab.b(BC + Rb @ np.array([dx, dy, -.018]), (sx, sy, .03), "brass", (1, 1, 1), Rb, .03)
for sx in (-1, 1):
    top = BC + Rb @ np.array([sx * .7, .23, 0])
    cab.t([top, (sx * .7, TOP - .004, top[2])], .010, 6, "brass")
# ---- skis and a board in the back corner ---------------------------------------------------------


def ski(base, lean, width, length, strip, tint, tip=.20, thick=.013, flat=False):
    s = np.linspace(0, 1, 15)
    bend = np.where(s > .86, ((s - .86) / .14) ** 2 * tip, 0) + (np.where(s < .12, ((.12 - s) / .12) ** 2 * tip * .5, 0) if flat else 0)
    p = np.array(base) + np.outer(s * length, [0, math.cos(lean[0]), math.sin(lean[0])]) + np.outer(bend, [0, 0, 1])
    p[:, 0] += s * length * math.sin(lean[1])
    w = width * (1 - .16 * np.sin(np.clip(s / .9, 0, 1) * math.pi)) * np.where(s > .93, np.sqrt(np.clip((1.02 - s) / .09, .05, 1)), 1)
    if flat:
        w = width * (1 - .10 * np.sin(s * math.pi)) * np.sqrt(np.clip(np.minimum(s, 1 - s) / .10, .12, 1))
    cab.band(p, w, thick, strip, tint)
    return p


for i, (x, st, ti) in enumerate(((1.13, "red", (1, 1, 1)), (1.235, "red", (.95, .95, .95)))):
    p = ski((x, .012, -1.52 - .02 * i), (-.17, .02), .085, 1.70, st, ti)
    cab.b(p[6] + np.array([0, .02, .03]), (.052, .24, .03), "iron", (.5, .5, .55), bevel=.02)
    cab.b(p[7] + np.array([0, .04, .035]), (.06, .07, .045), "brass", bevel=.03)
p = ski((-1.17, .012, -1.50), (-.19, -.02), .27, 1.52, "wool", (1, 1, 1), .16, .016, True)
for k in (5, 9):
    cab.b(p[k] + np.array([0, 0, .035]), (.13, .22, .035), "iron", (.45, .45, .5), bevel=.04)
    cab.b(p[k] + np.array([0, .0, .075]), (.15, .05, .05), "leather", bevel=.04)
for x in (.98, 1.33):  # poles
    cab.t([(x, .02, -1.62), (x + .02, 1.16, -1.83)], [.007, .009], 6, "iron", (.9, .9, .95))
    cab.turn([(.04, 0), (.042, .008), (0, .012)], (x + .002, .10, -1.635), 8, "iron", (.4, .4, .45))
    cab.t([(x + .02, 1.16, -1.83), (x + .022, 1.29, -1.853)], .015, 7, "iron", (.35, .35, .4))
# a brass bar keeps them standing
for sx in (-1, 1):
    cab.t([(sx * .93, .96, -1.72), (sx * 1.43, .96, -1.60)], .012, 6, "brass")
# ---- roof ribs that carry the ceiling, one over each pair of side posts -----------------------
for zz in (-(L - R), -(L - R) / 3, (L - R) / 3, L - R):
    for sx in (-1, 1):
        path = [(sx * (W - a - .012), y - .012, zz) for a, y in cove]
        cab.band(path, [.07] * len(path), .03, "dark", (1.1, 1.05, 1.0), (0, 0, 1))
    if abs(zz) < 1:
        cab.b((0, TOP - .014, zz), (2 * cw + .06, .03, .07), "dark", (1.1, 1.05, 1.0), bevel=.03)
# ---- curtains tied back at the corners ----------------------------------------------------------


def curtain(cx, cz, ax, side, seed):
    """Heavy wool in folds: hangs from the header, gathered by a brass tie, `ax` along the wall, `side` which way it falls."""
    ys = np.linspace(HEAD - .015, SILL + .03, 10)
    n = 22
    a = np.asarray(ax, float)
    nrm = np.array([-cx / (W - R), 0, -cz / (L - R)])
    nrm /= np.linalg.norm(nrm)
    P = np.zeros((len(ys), n + 1, 3))
    for i, y in enumerate(ys):
        k = (HEAD - y) / (HEAD - SILL)
        tie = math.exp(-((k - .62) / .13) ** 2)
        wide = (.30 + .05 * k) * (1 - .62 * tie) - .05 * max(0, k - .7)
        for j in range(n + 1):
            u = j / n
            fold = math.sin(u * math.pi * 11 + seed + .5 * math.sin(k * 3 + u * 5)) * (.020 - .008 * tie) + .006 * math.sin(u * 47 + k * 9)
            P[i, j] = np.array([cx, y - .012 * math.sin(u * 3) * k, cz]) + a * side * (u * wide + .02) + nrm * (.045 + fold)
    first = len(cab.uv)
    for i in range(len(ys) - 1):
        for j in range(n):
            q = [P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]]
            uv = [(b / n * .4, (7 + .54 + .18 * (1 - e / (len(ys) - 1))) / 8) for e, b in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            t = (.42, .028, .022) if not .90 < (i + .5) / (len(ys) - 1) < .99 else (.85, .62, .32)
            if np.cross(q[1] - q[0], q[2] - q[0]) @ nrm < 0:
                q, uv = q[::-1], uv[::-1]
            cab.face(np.array(q) * K, uv, t)
            cab.face((np.array(q) - nrm * .004)[::-1] * K, uv[::-1], t)
    m = P[int(.62 * (len(ys) - 1))]
    c = m.mean(0) + nrm * .004
    e = np.linspace(0, 2 * math.pi, 15)
    cab.t(c + np.outer(np.cos(e), a) * .078 + np.outer(np.sin(e), nrm) * .032, .008, 4, "brass", cap=False)


for sx in (-1, 1):
    curtain(sx * (W - .03), L - R - .03, (0, 0, 1), -1, 1.0 + sx)
    curtain(sx * (W - .03), -(L - R) + .03, (0, 0, 1), 1, 2.3 + sx)
# ---- wall lamps on the side posts ---------------------------------------------------------------
LAMPS = []
for sx in (-1, 1):
    for zz in (-(L - R) / 3, (L - R) / 3):
        x = sx * (W - .03)
        cab.turn([(.034, 0), (.034, .010), (.018, .022)], (x, 1.78, zz), 10, "brass", R=np.array([[0, -sx, 0], [sx, 0, 0], [0, 0, 1]], float))
        cab.t([(x, 1.78, zz), (x - sx * .05, 1.765, zz), (x - sx * .085, 1.785, zz), (x - sx * .09, 1.82, zz)], .008, 6, "brass")
        cab.turn([(0, 0), (.03, .004), (.036, .02), (.030, .028)], (x - sx * .09, 1.815, zz), 12, "brass")
        first = len(cab.f)
        cab.turn([(.026, .02), (.043, .055), (.046, .09), (.036, .13), (.030, .145)], (x - sx * .09, 1.815, zz), 12, "leather")
        snow_uv(cab, (first, "lamp"))
        cab.turn([(.031, .143), (.034, .150), (.020, .165), (0, .172)], (x - sx * .09, 1.815, zz), 12, "brass")
        LAMPS.append((x - sx * .09, 1.90, zz))
# ---- a heater glowing under each bench -------------------------------------------------------------
for sx in (-1, 1):
    cab.b((sx * 1.36, .20, .12), (.16, .26, .86), "iron", (.36, .36, .40), bevel=.04)
    first = len(cab.f)
    cab.quad([(sx * 1.279, .11, -.26), (sx * 1.279, .11, .50), (sx * 1.279, .29, .50), (sx * 1.279, .29, -.26)][::sx], "leather", (1.0, .42, .16))
    snow_uv(cab, (first, "lamp"))
    for k in range(20):
        cab.b((sx * 1.272, .20, -.25 + k * .039), (.012, .20, .014), "iron", (.30, .30, .34), bevel=0)
    for y in (.10, .30):
        cab.b((sx * 1.270, y, .12), (.016, .018, .82), "brass", bevel=0)
# ---- someone's helmet and goggles, a sheepskin over the other bench ------------------------------------
Rh = mk.rot_y(-35)
hc = np.array([-1.22, .575, .98])
for sg in (1,):
    prof = [(.118, 0), (.128, .02), (.132, .06), (.124, .11), (.100, .152), (.060, .178), (0, .186)]
    cab.turn(prof, hc, 18, "cream", (1.1, 1.08, 1.05))
    cab.turn([(.112, .002), (.118, 0)], hc, 18, "iron", (.2, .2, .22))
    a = np.linspace(-1.15, 1.15, 13)
    front = np.stack([np.sin(a) * .134, np.full(13, .062) - .010 * np.cos(a * 2), np.cos(a) * .134 + .006], 1) @ Rh.T + hc
    cab.band(front, [.075] * 13, .022, "iron", (.18, .18, .2), (0, 1, 0))
    cab.band((front - hc) * [1.075, 1, 1.075] + hc, [.052] * 13, .012, "brass", (1.2, .75, .35), (0, 1, 0))
    a = np.linspace(1.1, 2 * math.pi - 1.1, 15)
    cab.band(np.stack([np.sin(a) * .136, np.full(15, .062), np.cos(a) * .136], 1) @ Rh.T + hc, [.034] * 15, .005, "wool", (1.3, 1.3, 1.3), (0, 1, 0))
SK = len(cab.f)
nu, nv = 16, 12
Pk = np.zeros((nu + 1, nv + 1, 3))
skr = np.random.default_rng(31)
for i in range(nu + 1):
    for j in range(nv + 1):
        u, w = i / nu * 2 - 1, j / nv * 2 - 1
        edge = 1 + .07 * math.sin(math.atan2(w, u) * 7) + .04 * math.sin(math.atan2(w, u) * 13 + 1)
        sq = 1 - .16 * (abs(u) * abs(w)) ** 1.5
        x = -1.215 + w * .235 * sq * edge
        y = .572 + .020 * (1 - max(abs(u), abs(w)) ** 6) + .016 * abs(math.sin(i * 1.9 + j * .7) * math.sin(j * 2.3 - i * .4)) * (1 - max(abs(u), abs(w)) ** 8) + skr.uniform(-.009, .009)  # locks of wool
        if x > -.99:  # falls over the front edge
            y -= min((x + .99) * 2.6, .13)
            x = -.99 + (x + .99) * .25
        Pk[i, j] = (x, y, -.62 + u * .37 * sq * edge)
for i in range(nu):
    for j in range(nv):
        q = [Pk[i, j], Pk[i + 1, j], Pk[i + 1, j + 1], Pk[i, j + 1]]
        if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:
            q = q[::-1]
        uv = [(b[2] * 1.9, (7 + .53 + .19 * (j + (1 if abs(b[0] - Pk[i, j + 1][0]) < abs(b[0] - Pk[i, j][0]) else 0)) / nv) / 8) for b in q]
        g_ = .93 * skr.uniform(.84, 1.06) * (.80 if i in (0, nu - 1) or j in (0, nv - 1) else 1)
        cab.face(np.array(q) * K, uv, (g_ * 1.05, g_ * .99, g_ * .88))
# ---- snow walked in through the door -----------------------------------------------------------------
first = len(cab.f)
for x, zz, rx, rz, sd in ((-.42, -1.98, .30, .13, 1), (.30, -1.93, .38, .17, 2), (.06, -1.60, .13, .07, 3), (-.26, -1.36, .10, .055, 4), (.24, -1.12, .07, .04, 5)):
    q = np.random.default_rng(sd)
    e = 1 + .25 * np.sin(np.arange(16) * 2 * math.pi / 16 * 3 + sd) + q.uniform(-.1, .1, 16)
    rg = [[(x + math.cos(t) * rx * e[k] * f, .004 + h, zz + math.sin(t) * rz * e[k] * f) for k, t in enumerate(np.arange(16) / 16 * 2 * math.pi)] for f, h in ((1, 0), (.82, .018), (.45, .030))]
    for a_, b_ in zip(rg, rg[1:]):
        for k in range(16):
            cab.quad([a_[(k + 1) % 16], a_[k], b_[k], b_[(k + 1) % 16]], "leather")
    cab.quad(rg[-1][::-1], "leather")
snow_uv(cab, (first, "snow"))
# ---- the enamel plate over the door; its words are set in Unity ------------------------------------------
cab.b((0, 2.235, -L + .075), (.86, .17, .02), "red", (.95, .95, .95), bevel=.06)
for y in (2.325, 2.145):
    cab.b((0, y, -L + .080), (.88, .012, .024), "brass", bevel=0)

# ---- snow lying on the outer ledge ----------------------------------------------------------------
first = len(cab.f)
Pn = len(plan(0))
hs = .05 + .075 * rng.random(Pn)
for k in range(Pn):
    k2 = (k + 1) % Pn
    A = [plan(q) for q in (-.035, -.07, -.13, -.20, -.24)]
    if np.linalg.norm(A[0][k] - A[0][k2]) < 1e-6:
        continue
    n = max(1, int(np.linalg.norm(A[0][k] - A[0][k2]) / .30))
    for m in range(n):
        e = []
        for q in (m / n, (m + 1) / n):
            h = (hs[k] * (1 - q) + hs[k2] * q) * (1 + .5 * math.sin((k + q) * 9.1) * (0 < q < 1))
            e.append([np.array([A[j][k][0] * (1 - q) + A[j][k2][0] * q, SILL + y * h, A[j][k][1] * (1 - q) + A[j][k2][1] * q]) for j, y in enumerate((0, .85, 1.1, .55, -.8))])
        for j in range(4):
            cab.quad([e[1][j], e[0][j], e[0][j + 1], e[1][j + 1]], "leather")
snow_uv(cab, (first, "snow"))

# ---- frost: a soft edge on each pane -----------------------------------------------------------------
frost = mk.Geo()
P = plan(-.045)
s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([P, P[:1]]), axis=0), axis=1))])
for k in range(len(P)):
    k2 = (k + 1) % len(P)
    if np.linalg.norm(P[k] - P[k2]) < 1e-6:
        continue
    corner = lambda q: 1.0 if (q % seg) not in (0, seg - 1) else .8
    for lo, hi in ((SILL, SILL + .46), (HEAD, HEAD - .30)):
        q = [(P[k][0], lo, P[k][1]), (P[k2][0], lo, P[k2][1]), (P[k2][0], hi, P[k2][1]), (P[k][0], hi, P[k][1])]
        uv = [(s[k], 0), (s[k + 1], 0), (s[k + 1], 1), (s[k], 1)]
        frost.face(np.array(q) * K, uv, (1, 1, 1, 0))


def make(name, g, scale=1 / K, weld=True, smooth=52):  # chamfers share their normals: rounder to the eye and fewer corners
    me = bpy.data.meshes.new(name)
    v = np.array(g.v) * scale
    B = np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1)
    me.from_pydata(B.tolist(), [], [f[::-1] for f in g.f])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array([q for f in g.uv for q in f[::-1]], np.float32).ravel())
    col = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    t = np.array([(*c[:3], c[3] if len(c) > 3 else 0.0) for f, c in zip(g.f, g.tint) for _ in f], np.float32)
    col.data.foreach_set("color", np.clip(t * [1 / 1.35, 1 / 1.35, 1 / 1.35, 1], 0, 1).astype(np.float32).ravel())  # tints up to 1.35
    me.color_attributes.active_color = col
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    bm = bmesh.new()
    bm.from_mesh(me)
    if weld:
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(me)
    bm.free()
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(smooth))
    me.update()
    return o


O_CAB = make("Cabin_Room", cab)
O_FROST = make("Cabin_Frost", frost, weld=False, smooth=0)


def only_seen(o, eyes=150):
    """Players never leave the room, so whatever no head in it can see goes. Returns that rest as an object, as the bake needs it for shade."""
    q = np.random.default_rng(3)
    E = np.stack([q.uniform(-1.38, 1.38, eyes * 2), q.uniform(-2.12, 2.12, eyes * 2), q.uniform(.35, 2.45, eyes * 2)], 1)
    E = E[(np.abs(E[:, 0]) < .92) | (E[:, 2] > .85)][:eyes]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.faces.ensure_lookup_table()
    tree = BVHTree.FromBMesh(bm)
    seen = np.zeros(len(bm.faces), bool)
    for f in bm.faces:
        c, n = np.array(f.calc_center_median()), np.array(f.normal)
        co = np.array([v.co for v in f.verts])
        pts = [c] + [c + (v - c) * .85 for v in co]
        if f.calc_area() > .008:  # a large face may show through a mere slit
            w = q.dirichlet(np.ones(len(co)) * .6, int(min(500, f.calc_area() / .004)))
            pts += list(w @ co)
        for e in E if len(pts) < 100 else E[:60]:
            if (e - c) @ n < .002:
                continue
            for a in pts:
                d = e - a
                l = np.linalg.norm(d)
                if tree.ray_cast(Vector(a + n * .0006), Vector(d / l), l)[0] is None:
                    seen[f.index] = True
                    break
            if seen[f.index]:
                break
    for _ in range(2):  # no holes: a face mostly among seen ones stays
        more = [f.index for f in bm.faces if not seen[f.index] and sum(any(seen[k.index] for k in e.link_faces if k is not f) for e in f.edges) * 2 > len(f.edges)]
        seen[more] = True
    rest = bm.copy()
    rest.faces.ensure_lookup_table()
    bmesh.ops.delete(rest, geom=[f for f in rest.faces if seen[f.index]], context="FACES")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not seen[f.index]], context="FACES")
    me = o.data.copy()
    rest.to_mesh(me)
    bm.to_mesh(o.data)
    print("seen", int(seen.sum()), "of", len(seen), "faces")
    ro = bpy.data.objects.new("Cabin_Rest", me)
    bpy.context.scene.collection.objects.link(ro)
    return ro


O_REST = only_seen(O_CAB)

# ==== outside ===========================================================================================
out_v, out_f, out_c, out_uv, out_n2 = [], [], [], [], []


def add(v, f, c, phase, kind, a=1.0):
    """c: one colour per vertex, light already in it; the shader adds sun and haze."""
    o = len(out_v)
    out_v.extend(np.asarray(v, float).tolist())
    out_f.extend((np.asarray(f) + o).tolist())
    out_c.extend(np.concatenate([np.asarray(c, float), np.broadcast_to(np.asarray(a, float).reshape(-1, 1), (len(v), 1))], 1).tolist())
    out_n2.extend([(phase, kind)] * len(v))


def solid(g, phase, kind, cols):
    """A Geo as flat-shaded triangles, lit by sun and sky here since it moves and no bake can hold it."""
    sun = np.array([-.5505, .4204, .7206])
    V, F, C = [], [], []
    for f, tint in zip(g.f, g.tint):
        p = np.array([g.v[i] for i in f]) / K
        n = np.cross(p[1] - p[0], p[2] - p[0])
        n /= np.linalg.norm(n) + 1e-12
        lit = np.array([1, .80, .55]) * max(n @ sun, 0) * 1.0 + np.array([.34, .44, .72]) * (.55 + .45 * n[1])
        for k in range(1, len(f) - 1):
            b = len(V)
            V += [p[0], p[k], p[k + 1]]
            C += [np.clip(np.array(tint[:3]) * lit / 1.5, 0, 1)] * 3
            F.append((b, b + 1, b + 2))
    add(V, F, C, phase, kind)


RED, CREAM, IRON, SNOW, GLASS = (.55, .07, .05), (.74, .71, .64), (.30, .32, .36), (.92, .95, 1.0), (.10, .16, .25)
WIRE = 3.75
g = Cab()
for x in (0, -7.0):  # the wires, ours and the one coming back
    g.t([(x, WIRE, z) for z in np.linspace(-66, 66, 9)], .022, 3, "iron", (.16, .17, .2), False)
g.t([(0, TOP + .1, 0), (0, WIRE + .1, 0)], .06, 6, "iron", RED)
solid(g, 0, 0, None)


def pylon(phase):
    g = Cab()
    g.t([(-3.5, -36, 0), (-3.5, -18, 0), (-3.5, 4.6, 0)], [.95, .7, .42], 10, "iron", CREAM)
    g.t([(-3.5, .9, 0), (-3.5, 1.5, 0)], .475, 10, "iron", RED, False)
    g.b((-3.5, 4.75, 0), (8.6, .42, .5), "iron", RED, bevel=0)
    g.b((-3.5, 5.02, 0), (8.5, .15, .46), "iron", SNOW, bevel=0)
    for x in (0, -7.0):
        g.b((x, 4.35, 0), (.16, .55, .3), "iron", RED, bevel=0)
        g.b((x, 4.06, 0), (.12, .16, 2.5), "iron", IRON, bevel=0)
        for z in (-1.05, -.63, -.21, .21, .63, 1.05):
            g.turn([(0, -.05), (.17, -.05), (.17, .05), (0, .05)], (x, 3.95, z), 8, "iron", (.2, .2, .23), np.array([[0, 1, 0], [1, 0, 0], [0, 0, -1]], float))
    for y in np.arange(-6, 4.2, .6):
        g.b((-3.5, y, -.62), (.42, .035, .035), "iron", IRON, bevel=0)
    for x in (-3.71, -3.29):
        g.t([(x, -7, -.62), (x, 4.4, -.62)], .022, 4, "iron", IRON, False)
    solid(g, phase, 1, None)


pylon(.30)
pylon(.80)


def other(phase):
    """The cabin that comes down the other wire."""
    g = Cab()
    rows = [(.45, -.12, IRON), (.02, 0, RED), (-.10, .30, RED), (-.10, .62, CREAM), (-.10, .78, CREAM), (-.07, .80, GLASS), (-.04, 2.08, GLASS), (-.10, 2.10, RED), (-.08, 2.42, RED), (.35, 2.68, SNOW), (.75, 2.74, SNOW)]
    for (a0, y0, c), (a1, y1, _) in zip(rows, rows[1:]):
        A, B = plan(a0, 3), plan(a1, 3)
        for k in range(len(A)):
            k2 = (k + 1) % len(A)
            if np.linalg.norm(A[k] - A[k2]) < 1e-6:
                continue
            q = [(A[k][0] - 7, y0, A[k][1]), (A[k2][0] - 7, y0, A[k2][1]), (B[k2][0] - 7, y1, B[k2][1]), (B[k][0] - 7, y1, B[k][1])]
            g.quad(q, "iron", c)
    top = plan(.75, 3)
    g.quad([(p[0] - 7, 2.74, p[1]) for p in top], "iron", SNOW)
    for sx in (-1, 1):
        for z in (-1.7, -.57, .57, 1.7):
            g.b((sx * 1.56 - 7, 1.44, z), (.05, 1.30, .09), "iron", RED, bevel=0)
    g.t([(-7, 2.6, 0), (-6.8, 3.2, 0), (-7, WIRE + .08, 0)], .06, 6, "iron", IRON)
    solid(g, phase, 2, None)


other(.15)

SUN = np.array([-.5505, .4204, .7206])
# two specks at the ends keep Unity from hiding the moving parts too early
add([(-9, -60, -120), (-9, -60, -120.01), (-8.99, -60, -120)], [(0, 1, 2)], [(0, 0, 0)] * 3, 0, 5)
add([(3, 6, 120), (3, 6, 120.01), (3.01, 6, 120)], [(0, 1, 2)], [(0, 0, 0)] * 3, 0, 5)
v = np.array(out_v)
me = bpy.data.meshes.new("Cabin_Outside")
me.from_pydata(np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], [tuple(f)[::-1] for f in out_f])
vi = np.zeros(len(me.loops), int)
me.loops.foreach_get("vertex_index", vi)
me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.array(out_n2, np.float32)[vi].ravel())
col = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
col.data.foreach_set("color", np.array(out_c, np.float32)[vi].ravel())
me.color_attributes.active_color = col
O_OUT = bpy.data.objects.new("Cabin_Outside", me)
bpy.context.scene.collection.objects.link(O_OUT)
# ---- the storm: a dome of fog, and cards the shader blows past the windows ---------------------------------


def plain(name, V, F, U, U2=None):
    v = np.array(V, float)
    me = bpy.data.meshes.new(name)
    me.from_pydata(np.stack([-v[:, 0], -v[:, 2], v[:, 1]], 1).tolist(), [], F)
    vi = np.zeros(len(me.loops), int)
    me.loops.foreach_get("vertex_index", vi)
    for n_, u in (("UVMap", U), ("Seed", U2)):
        if u is not None:
            me.uv_layers.new(name=n_).data.foreach_set("uv", np.array(u, np.float32)[vi].ravel())
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    return o


V, F, U = [], [], []
nu, nv = 28, 12
for j in range(nv + 1):
    e = math.radians(-90 + 180 * j / nv)
    for i in range(nu + 1):
        a = 2 * math.pi * i / nu
        V.append((math.sin(a) * math.cos(e) * 140, math.sin(e) * 140, math.cos(a) * math.cos(e) * 140))
        U.append((i / nu, j / nv))
for j in range(nv):
    for i in range(nu):
        a = j * (nu + 1) + i
        F.append((a, a + 1, a + nu + 2, a + nu + 1))
O_FOG = plain("Cabin_Fog", V, F, U)
V, F, U, U2 = [], [], [], []
sr = np.random.default_rng(17)
FLAKES, GUSTS = 1150, 12
for k in range(FLAKES + GUSTS):
    gust = k >= FLAKES
    if gust:
        x, y = (1 if k % 2 else -1) * sr.uniform(3.2, 7), sr.uniform(-.5, 3)
    else:
        x, y = math.copysign(abs(sr.normal(0, 1)) ** 1.2 * 4.2 + (1.95 if k % 5 else 0), sr.random() - .5), sr.uniform(-2.5, 5)
    ph, sz = sr.random(), sr.random()
    o_ = len(V)
    for cx, cy in ((0, 0), (1, 0), (1, 1), (0, 1)):
        V.append((x + cx - .5, y + cy - .5, 0))  # a metre wide only for the export, which throws away cards without a size
        U.append((cx, cy))
        U2.append((ph, sz + (2 if gust else 0)))
    F.append((o_, o_ + 1, o_ + 2, o_ + 3))
for q in (-14, 14):
    o_ = len(V)
    V += [(q, q / 3, q), (q, q / 3, q + .001), (q + .001, q / 3, q)]
    U += [(0, 0)] * 3
    U2 += [(0, 9)] * 3
    F.append((o_, o_ + 1, o_ + 2))
O_SNOW = plain("Cabin_Snow", V, F, U, U2)
bpy.context.view_layer.update()

# ---- second UV of the room, for the baked light: big faces get more room than knobs --------------------------------------
bpy.ops.object.select_all(action="DESELECT")
O_CAB.select_set(True)
bpy.context.view_layer.objects.active = O_CAB
O_CAB.data.uv_layers.new(name="Light")
O_CAB.data.uv_layers.active = O_CAB.data.uv_layers["Light"]
bpy.ops.object.mode_set(mode="EDIT")
bpy.ops.mesh.select_all(action="SELECT")
bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=.4, correct_aspect=True, scale_to_bounds=False)
bpy.ops.uv.select_all(action="SELECT")
bpy.ops.uv.average_islands_scale()
bpy.ops.uv.pack_islands(margin=.002, margin_method="FRACTION", rotate=True, scale=True)
bpy.ops.object.mode_set(mode="OBJECT")
O_CAB.data.uv_layers.active = O_CAB.data.uv_layers["UVMap"]
O_CAB.data.uv_layers["UVMap"].active_render = True
uv = np.zeros(len(O_CAB.data.loops) * 2, np.float32)
O_CAB.data.uv_layers["Light"].data.foreach_get("uv", uv)
print("light uv from", uv.min().round(3), "to", uv.max().round(3))
for o in (O_CAB, O_REST, O_FROST, O_OUT, O_FOG, O_SNOW):
    o.data.calc_loop_triangles()
    p = np.array([v.co for v in o.data.vertices])
    print(o.name, "triangles", len(o.data.loop_triangles), "vertices", len(p), "from", p.min(0).round(2), "to", p.max(0).round(2))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT, "output", "cabin", "cabin.blend"))
export_fbx([O_CAB, O_REST, O_FROST, O_OUT, O_FOG, O_SNOW], os.path.join(OUT, "Cabin.fbx"))
print("lamps", LAMPS)
print("size", os.path.getsize(os.path.join(OUT, "Cabin.fbx")) // 1000, "KB")

if SHOT:
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    tex = n.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(os.path.join(OUT, "Cabin.png"))
    tex.image.alpha_mode = "CHANNEL_PACKED"
    vc = n.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    mix = n.new("ShaderNodeMix")
    mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
    mix.inputs[0].default_value = 1
    l.new(tex.outputs[0], mix.inputs[6])
    l.new(vc.outputs[0], mix.inputs[7])
    p = n["Principled BSDF"]
    l.new(mix.outputs[2], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = .5
    def oneside(m):
        n, l = m.node_tree.nodes, m.node_tree.links
        o_ = n["Material Output"]
        was = o_.inputs[0].links[0].from_socket
        g_, t_, x_ = n.new("ShaderNodeNewGeometry"), n.new("ShaderNodeBsdfTransparent"), n.new("ShaderNodeMixShader")
        l.new(g_.outputs["Backfacing"], x_.inputs[0])
        l.new(was, x_.inputs[1])
        l.new(t_.outputs[0], x_.inputs[2])
        l.new(x_.outputs[0], o_.inputs[0])
    oneside(m)
    O_CAB.data.materials.append(m)
    m2 = bpy.data.materials.new("o")
    m2.use_nodes = True
    n, l = m2.node_tree.nodes, m2.node_tree.links
    vc = n.new("ShaderNodeVertexColor")
    vc.layer_name = "Col"
    em = n.new("ShaderNodeEmission")
    em.inputs[1].default_value = 1.5
    l.new(vc.outputs[0], em.inputs[0])
    l.new(em.outputs[0], n["Material Output"].inputs[0])
    oneside(m2)
    O_OUT.data.materials.append(m2)
    # stand the moving parts where the shader would have them at one moment
    uv = np.zeros(len(O_OUT.data.loops) * 2, np.float32)
    O_OUT.data.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    seen = {}
    for li, lo in enumerate(O_OUT.data.loops):
        seen[lo.vertex_index] = uv[li]
    for i, (ph, kd) in seen.items():
        length = 150 if .5 < kd < 2.5 else 0
        O_OUT.data.vertices[i].co.y -= length * (ph - .5)
    O_REST.hide_render = O_FROST.hide_render = O_FOG.hide_render = O_SNOW.hide_render = True
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "OPTIX"
        pr.get_devices()
        for dv in pr.devices:
            dv.use = dv.type == "OPTIX"
        sc.cycles.device = "GPU"
    except Exception as e:
        print("cpu", e)
    sc.cycles.samples = 40
    sc.cycles.use_denoising = True
    sc.view_settings.view_transform = "Standard"
    w = bpy.data.worlds.new("w")
    sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.72, .80, .95, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .9
    su = bpy.data.lights.new("s", "SUN")
    su.energy, su.angle, su.color = 1.0, .6, (1, .86, .7)
    so = bpy.data.objects.new("s", su)
    so.rotation_euler = Vector((SUN[0] * -1, -SUN[2], SUN[1])).to_track_quat("Z", "Y").to_euler()
    sc.collection.objects.link(so)
    for z in (-.75, .75):
        pl = bpy.data.lights.new("p", "POINT")
        pl.energy, pl.color, pl.shadow_soft_size = 22, (1, .72, .4), .12
        po = bpy.data.objects.new("p", pl)
        po.location = (0, -z, TOP - .22)
        sc.collection.objects.link(po)
    for p_ in LAMPS:
        pl = bpy.data.lights.new("w", "POINT")
        pl.energy, pl.color, pl.shadow_soft_size = 6, (1, .62, .30), .07
        po = bpy.data.objects.new("w", pl)
        po.location = (-p_[0] * .93, -p_[2], p_[1])
        sc.collection.objects.link(po)
    cam = bpy.data.objects.new("c", bpy.data.cameras.new("c"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    cam.data.lens_unit, cam.data.clip_start, cam.data.clip_end = "FOV", .05, 3000
    sc.render.resolution_x, sc.render.resolution_y = 960, 600
    sc.render.image_settings.file_format = "JPEG"
    for name, eye, look, fov in (("front", (0, 1.62, -1.3), (0, 1.55, 3), 88), ("back", (0, 1.62, 1.2), (0, 1.1, -3), 88), ("side", (-.6, 1.45, -.4), (3, .9, .9), 84), ("bench", (.35, 1.0, .55), (1.3, .5, -.3), 62)):
        cam.data.angle = math.radians(fov)
        e, k = Vector((-eye[0], -eye[2], eye[1])), Vector((-look[0], -look[2], look[1]))
        cam.location = e
        cam.rotation_euler = (k - e).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(ROOT, "output", "cabin", f"b_{name}.jpg")
        bpy.ops.render.render(write_still=True)
