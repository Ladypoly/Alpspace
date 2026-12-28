"""Boards, skis, race flags, cowbell and pace rider. blender -b --factory-startup --python tools/gear_build.py"""
import bpy, bmesh, math, sys
from pathlib import Path
import numpy as np
from mathutils import Vector, Matrix
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Assets/Alpspace/Ride"
bpy.ops.wm.read_factory_settings(use_empty=True)
WHITE, METAL = (.125, .0625), (.375, .0625)
DARK, GREY, RED = (.035, .035, .045), (.22, .23, .27), (.75, .05, .03)


class M:
    """Mesh in Unity axes; every corner has its UV and a colour whose alpha is how much it shines."""

    def __init__(self):
        self.v, self.f, self.uv, self.c = [], [], [], []

    def grid(self, P, UV, col, wrap=False, flip=False):
        P = np.asarray(P, float)
        n, m = P.shape[:2]
        b = len(self.v)
        self.v += [tuple(p) for p in P.reshape(-1, 3)]
        for i in range(n - 1):
            for j in range(m if wrap else m - 1):
                q = [(i, j), (i, (j + 1) % m), (i + 1, (j + 1) % m), (i + 1, j)]
                if flip:
                    q = q[::-1]
                self.f.append([b + a * m + k for a, k in q])
                self.uv.append([UV(a, k) if callable(UV) else UV for a, k in q])
                self.c.append([col(a, k) if callable(col) else col for a, k in q])

    def cap(self, P, uv, col, flip=False):
        b = len(self.v)
        self.v += [tuple(p) for p in P]
        q = list(range(b, b + len(P)))
        col = col(0, 0) if callable(col) else col
        self.f.append(q[::-1] if flip else q)
        self.uv.append([uv] * len(P))
        self.c.append([col] * len(P))

    def tube(self, path, r, col, sides=8, uv=WHITE, flat=1.0, up=(0, 1, 0)):
        p = np.asarray(path, float)
        r = np.broadcast_to(np.asarray(r, float), len(p))
        t = np.gradient(p, axis=0)
        rings = []
        for i in range(len(p)):
            f = t[i] / np.linalg.norm(t[i])
            u = np.array(up, float)
            x = np.cross(u, f)
            x /= np.linalg.norm(x) + 1e-9
            y = np.cross(f, x)
            a = np.arange(sides) / sides * 2 * math.pi
            rings.append(p[i] + np.outer(np.cos(a) * r[i], x) + np.outer(np.sin(a) * r[i] * flat, y))
        self.grid(rings, uv, col, wrap=True)
        self.cap(rings[0], uv, col, True)
        self.cap(rings[-1], uv, col)

    def slab(self, prof, y0, y1, col, T=np.eye(4), uv=WHITE, bevel=.006, floor=False):
        """A flat outline (x, z) raised from y0 to y1 with a soft top rim."""
        prof = np.asarray(prof, float)
        c = prof.mean(0)
        inn = c + (prof - c) * (1 - bevel / np.abs(prof - c).max())
        rings = [np.column_stack([q[:, 0], np.full(len(q), y), q[:, 1]]) for q, y in ((prof, y0), (prof, y1 - bevel), (inn, y1))]
        rings = [r @ T[:3, :3].T + T[:3, 3] for r in rings]
        self.grid(rings, uv, col, wrap=True, flip=True)
        self.cap(rings[-1], uv, col, True)
        if floor:
            self.cap(rings[0], uv, col)

    def make(self, name, smooth=40):
        me = bpy.data.meshes.new(name)
        v = np.asarray(self.v)
        me.from_pydata([(-x, -z, y) for x, y, z in v], [], [q[::-1] for q in self.f])
        uv = me.uv_layers.new(name="UVMap")
        ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
        for p, u, c in zip(me.polygons, self.uv, self.c):
            for k, li in enumerate(p.loop_indices):
                uv.data[li].uv = u[len(u) - 1 - k]
                q = c[len(c) - 1 - k]
                ca.data[li].color = (*q[:3], q[3] if len(q) > 3 else .3)
        me.color_attributes.active_color = ca
        o = bpy.data.objects.new(name, me)
        bpy.context.scene.collection.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bm.to_mesh(me)
        bpy.context.view_layer.objects.active = o
        o.select_set(True)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth))
        o.select_set(False)
        return o


def turn(yaw=0, pitch=0, at=(0, 0, 0)):
    a, b = math.radians(yaw), math.radians(pitch)
    Y = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]])
    X = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])
    T = np.eye(4)
    T[:3, :3], T[:3, 3] = Y @ X, at
    return T


def oval(w, l, n=16, p=2.6):
    a = np.arange(n) / n * 2 * math.pi
    s = lambda q: np.sign(q) * np.abs(q) ** (2 / p)
    return np.column_stack([s(np.cos(a)) * w / 2, s(np.sin(a)) * l / 2])


def deck(m, length, tip, waist, tipz, rise, thick, u0, u1, x0=0.0, rows=26, cols=6, tail=1.0, nose_only=False):
    """The board itself: rounded ends, sidecut, turned-up nose, wood core shown on the steel-lined side."""
    t = np.sin(np.linspace(-1, 1, rows + 1) * math.pi / 2)
    z = t * length / 2
    e = np.clip((np.abs(z) - tipz) / (length / 2 - tipz), 0, 1)
    w = (waist + (tip - waist) * np.clip(np.abs(z) / tipz, 0, 1) ** 2) * np.sqrt(np.maximum(1 - e ** 2.4, .0016))
    lift = np.where(z > 0, rise, rise * tail) * e ** 1.7 + .012 * (1 - np.clip(np.abs(z) / tipz, 0, 1) ** 2)
    s = np.linspace(-1, 1, cols + 1)
    top = np.array([[(x0 + s[j] * w[i] / 2 * .985, lift[i] + thick + .002 * (1 - s[j] ** 2), z[i]) for j in range(cols + 1)] for i in range(rows + 1)])
    low = np.array([[(x0 + s[j] * w[i] / 2, lift[i], z[i]) for j in range(cols + 1)] for i in range(rows + 1)])
    art = lambda i, j: (u0 + (u1 - u0) * (s[j] * .5 + .5), .2515 + (t[i] * .5 + .5) * .747)
    m.grid(top, art, (1, 1, 1, .55), flip=True)
    m.grid(low, art, (.8, .8, .8, .8), flip=False)
    for j, fl in ((0, True), (cols, False)):
        mid = low[:, j] * .45 + top[:, j] * .55
        out = np.sign(s[j]) * .0015
        mid = mid + np.array([out, 0, 0])
        m.grid(np.stack([low[:, j], mid], 1), METAL, (.95, .97, 1, 1), flip=fl)
        m.grid(np.stack([mid, top[:, j]], 1), WHITE, (.62, .36, .16, .3), flip=fl)
    return lambda q: float(np.interp(q, z, lift)) + thick


def shell(m, P, spine, half, thick, col, inner, z=None):
    """A bent band: spine points with their normals, half its width along z at each. Both faces, both rims, both ends."""
    p, n = (np.asarray(q, float) for q in spine)
    half = np.broadcast_to(half, len(p))
    d = np.array([0, 0, 1.0]) if z is None else np.asarray(z, float)
    ring = []
    for off, s in ((thick * .55, -1), (thick, -.72), (thick, .72), (thick * .55, 1), (0, .9), (0, -.9)):
        ring.append(p + n * off + d * (half * s)[:, None])
    ring = [P(q) for q in ring]
    m.grid(ring[:4], WHITE, col)
    m.grid([ring[3], ring[4]], WHITE, inner)
    m.grid(ring[4:], WHITE, inner)
    m.grid([ring[5], ring[0]], WHITE, inner)


def buckle(m, T, at, n, along, col):
    """A ratchet: its bed on the strap, the lever over it, both bent like the strap."""
    n, along = np.asarray(n, float) / np.linalg.norm(n), np.asarray(along, float) / np.linalg.norm(along)
    B = np.eye(4)
    B[:3, 0], B[:3, 1], B[:3, 2], B[:3, 3] = along, n, np.cross(along, n), at
    m.slab(oval(.044, .026, 8, 5), 0, .007, (.30, .32, .36, .9), T @ B, METAL, .002, True)
    L = np.eye(4)
    L[:3, :3], L[:3, 3] = np.array([[.98, -.17, 0], [.17, .98, 0], [0, 0, 1]]), (.006, .007, 0)
    m.slab(oval(.040, .016, 8, 4), 0, .006, col, T @ B @ L, METAL, .002, True)


def binding(m, T, col):
    """Snowboard binding round a boot 11 cm wide: chassis with raised sides and a heel hoop, disc with its screws, ribbed footbed, winged highback with windows, ankle and toe strap with ladders and ratchets."""
    P = lambda pts: np.asarray(pts, float) @ T[:3, :3].T + T[:3, 3]
    CHASSIS, PAD, LADDER, STEEL = (.055, .06, .07, .55), (.10, .105, .12, .12), (.12, .125, .14, .35), (.80, .83, .88, .95)
    lite = tuple(min(1, q * .55 + .42) for q in col)
    m.slab(oval(.132, .275, 14, 4), 0, .012, CHASSIS, T)
    m.slab(oval(.104, .262, 12, 3.4), .012, .021, PAD, T, bevel=.005)
    m.slab(oval(.074, .074, 12, 2), .020, .0235, STEEL, T, METAL, .003)
    for x, z in ((-.018, -.018), (.018, -.018), (-.018, .018), (.018, .018)):
        m.slab(oval(.011, .011, 6, 2), .0232, .0262, (.16, .17, .19, .9), T @ turn(at=(x, 0, z)), METAL, .002)
    for z in (.078, .096, .114):
        m.slab(oval(.074, .008, 6, 5), .021, .0245, col + (.2,) if len(col) == 3 else col, T @ turn(at=(0, 0, z)), bevel=.002)
    # the hoop: up along both sides and round the heel in one piece
    q = np.linspace(0, 1, 19)
    side = np.interp(q, [0, .30, .5, .70, 1], [1, 1, 0, -1, -1])
    ang = np.clip((q - .28) / .44, 0, 1) * math.pi
    x = np.cos(ang) * .066
    z = np.where(q < .28, .108 - q / .28 * .153, np.where(q > .72, .108 - (1 - q) / .28 * .153, -.045 - np.sin(ang) * .078))
    top = .024 + .052 * np.clip(np.minimum(q, 1 - q) / .24, 0, 1) ** 1.3 + .020 * np.sin(ang) ** 2
    out = np.column_stack([np.cos(ang), np.zeros(19), -np.sin(ang)])
    out[q < .28], out[q > .72] = (1, 0, 0), (-1, 0, 0)
    mid = np.column_stack([x, np.zeros(19), z])
    up = lambda h: np.array([0, 1, 0]) * np.asarray(h)[:, None]
    rail = [mid + up(np.full(19, .004)) + out * .006, mid + up(top * .8) + out * .006, mid + up(top) + out * .003, mid + up(top) - out * .003, mid + up(np.full(19, .004)) - out * .003]
    m.grid([P(r) for r in rail], WHITE, CHASSIS)
    for e, fl in ((0, False), (-1, True)):
        m.cap([P([r[e]])[0] for r in rail], WHITE, CHASSIS, fl)
    # the highback: three ribs of plastic with two windows between them, wings that reach round the calf, a grip at the top
    a = np.linspace(-1.2, 1.2, 9)
    H = np.array([0, .16, .34, .52, .70, .86, 1])
    rows, rin = [], []
    for h in H:
        w = np.interp(h, [0, .35, .75, 1], [.066, .062, .060, .050])
        wing = np.interp(h, [0, .3, .7, 1], [.80, .62, .98, .55])
        y = .050 + .232 * h - .030 * (np.abs(a) / 1.2) ** 2.2 * h
        lean = .030 * h + .012 * h * h
        rows.append(np.column_stack([np.sin(a * wing) * w, y, -.066 - lean - np.cos(a * wing) * .064]))
        rin.append(np.column_stack([np.sin(a * wing) * (w - .008), y, -.066 - lean - np.cos(a * wing) * .055]))
    hole = {(2, 3), (2, 4), (4, 3), (4, 4)}
    for R, fl, k in ((rows, True, (*col, .6)), (rin, False, PAD)):
        for i in range(6):
            for lo, hi in ((0, 3), (3, 5), (5, 8)):
                if (i, lo) in hole:
                    continue
                m.grid([P(R[i][lo:hi + 1]), P(R[i + 1][lo:hi + 1])], WHITE, k, flip=fl)
    for i in (2, 4):  # the rims of the windows
        o, n_ = [rows[i][3], rows[i][4], rows[i][5], rows[i + 1][5], rows[i + 1][4], rows[i + 1][3]], [rin[i][3], rin[i][4], rin[i][5], rin[i + 1][5], rin[i + 1][4], rin[i + 1][3]]
        m.grid([P(o), P(n_)], WHITE, (*lite, .4), wrap=True, flip=True)
    m.grid([P(rows[-1]), P(rin[-1])], WHITE, (*lite, .4), flip=True)
    m.grid([P(rows[0]), P(rin[0])], WHITE, PAD)
    for e in (0, -1):
        m.grid([P([r[e] for r in rows]), P([r[e] for r in rin])], WHITE, (*lite, .4), flip=e == 0)
    m.slab(oval(.030, .020, 8, 3), 0, .010, STEEL, T @ turn(0, -90, (0, .115, -.143)), METAL, .003)  # the forward lean's block
    # straps: a padded part over the boot, ladders at both ends down to the chassis, the ratchet on the outside
    for z0, h, wide, lean in ((-.030, .125, .027, .030), (.092, .072, .019, -.004)):
        b = np.linspace(0, math.pi, 15)
        arc = np.column_stack([np.cos(b) * .069, .020 + np.sin(b) ** .72 * h, z0 + np.sin(b) * lean])
        g = np.gradient(arc, axis=0)
        nrm = np.column_stack([g[:, 1], -g[:, 0], np.zeros(15)])
        nrm /= np.linalg.norm(nrm, axis=1)[:, None]
        nrm *= np.where((nrm * (arc - (0, .02, z0))).sum(1) < 0, -1, 1)[:, None]
        w = np.interp(np.arange(15), [0, 3, 4, 7, 10, 11, 14], [.0085, .0085, wide * .8, wide, wide * .8, .0085, .0085])
        th = .0045
        shell(m, P, (arc[:5], nrm[:5]), w[:5].clip(0, .0085), th, LADDER, LADDER)
        shell(m, P, (arc[10:], nrm[10:]), w[10:].clip(0, .0085), th, LADDER, LADDER)
        shell(m, P, (arc[3:12] + nrm[3:12] * .002, nrm[3:12]), np.r_[w[4] * .7, w[4:11], w[10] * .7], .012, (*col, .4), PAD)
        shell(m, P, (arc[5:10] + nrm[5:10] * .0125, nrm[5:10]), w[5:10] * .45, .003, (*lite, .5), (*lite, .5))
        buckle(m, T, arc[3] + nrm[3] * .008, nrm[3], g[3], STEEL)
    for s in (-1, 1):  # the bolts the straps turn on
        for y, z in ((.030, -.030), (.019, .092)):
            m.slab(oval(.014, .014, 6, 2), 0, .005, STEEL, T @ turn(at=(s * .071, y, z)) @ np.array([[0, s, 0, 0], [-s, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.0]]), METAL, .002)


def board(k, name, col):
    m = M()
    u = k * .25
    y = deck(m, 1.62, .345, .285, .60, .115, .017, u + .004, u + .246)
    for z, yaw in ((.265, 90 - 15), (-.265, 90 + 9)):
        binding(m, turn(yaw, 0, (0, y(z) - .002, z)), col)
    return m.make("Board_" + name)


def skis(k, name, col):
    m = M()
    u = k * .25
    SHOE, STEEL = (.06, .065, .075, .55), (.82, .85, .90, .95)
    lite = tuple(min(1, q * .55 + .42) for q in col)
    for s in (-1, 1):
        a, b = (u + .055, u + .122) if s < 0 else (u + .128, u + .195)
        y = deck(m, 1.78, .128, .088, .70, .14, .02, a, b, x0=s * .125, rows=24, cols=3, tail=.45)
        h = y(0)
        base = lambda z, p=0, yy=0: turn(0, p, (s * .125, h - .004 + yy, z))
        m.slab(oval(.072, .44, 14, 5), 0, .013, SHOE, base(-.01), bevel=.004)  # the rail both pieces slide on
        m.slab(oval(.030, .40, 8, 6), .012, .016, STEEL, base(-.01), METAL, .002)
        # toe piece: a rounded housing, two wings that hold the boot's nose, the spring's knob in front with its scale
        m.slab(oval(.074, .090, 14, 3), .013, .040, SHOE, base(.185), bevel=.010)
        m.slab(oval(.062, .072, 14, 2.6), .040, .062, (*col, .7), base(.188), bevel=.016)
        m.slab(oval(.022, .034, 8, 3), .0615, .0645, (*lite, .8), base(.196), bevel=.002)
        m.tube([(s * .125, h + .030, .222), (s * .125, h + .030, .243)], [.013, .011], STEEL, 8, METAL)
        for q in (-1, 1):
            m.tube([(s * .125 + q * .020, h + .036, .150), (s * .125 + q * .037, h + .036, .138), (s * .125 + q * .043, h + .036, .112)], [.012, .011, .007], (*col, .7), 6, flat=1.25)
        m.slab(oval(.050, .046, 8, 4), .013, .021, STEEL, base(.118), METAL, .003)  # the plate the sole glides on
        # heel piece: housing, the jaw over the boot's heel, the lever to step out with, the brake's two arms along the ski
        m.slab(oval(.070, .105, 14, 3.4), .013, .044, SHOE, base(-.185), bevel=.009)
        m.slab(oval(.060, .080, 14, 2.8), .044, .076, (*col, .7), base(-.190, -8), bevel=.016)
        m.slab(oval(.050, .030, 10, 3), .036, .050, STEEL, base(-.138), METAL, .004)
        m.tube([(s * .125, h + .066, -.215), (s * .125, h + .092, -.252), (s * .125, h + .098, -.292)], [.015, .013, .010], SHOE, 8, flat=.55)
        m.slab(oval(.024, .030, 8, 3), .0, .004, (*lite, .7), turn(0, 0, (s * .125, h + .1015, -.276)), bevel=.002)
        for q in (-1, 1):
            m.tube([(s * .125 + q * .030, h + .016, -.095), (s * .125 + q * .047, h + .017, -.120), (s * .125 + q * .049, h + .022, -.255)], .0042, STEEL, 5, METAL)
            m.tube([(s * .125 + q * .049, h + .020, -.245), (s * .125 + q * .049, h + .024, -.292)], [.0085, .007], (.75, .05, .03, .4), 6)
    return m.make("Skis_" + name)


def flag(name, cell):
    """Feather banner: bent pole on a foot weighted with snow; the cloth waves in the shader (alpha 0 marks cloth)."""
    m = M()
    h = np.linspace(0, 1, 15)
    bend = lambda q: .62 * max(0, q - .55) ** 2 / .2025
    path = np.array([(bend(q), q * 4.4 - .35 * max(0, q - .8), 0) for q in h])
    m.tube(path, np.linspace(.035, .012, 15), (.85, .87, .92, .9), 6, METAL, up=(0, 0, 1))
    m.tube([(0, -.3, 0), (0, .28, 0)], [.10, .085], (*DARK, .3), 10, up=(0, 0, 1))
    r = np.linspace(.17, .985, 13)
    u0 = cell * .25
    rows = []
    for q in r:
        x0 = bend(q)
        w = .92 * (1 - .75 * max(0, (q - .62) / .38) ** 2.2) * (.75 + .25 * min(1, (q - .17) / .1))
        y = q * 4.4 - .35 * max(0, q - .8)
        rows.append([(x0 + .02 + w * s, y - .22 * s * (1 - q * .3), 0) for s in (0, .34, .67, 1)])
    f = lambda i, j: (u0 + .008 + (r[i] - .17) / .815 * .234, .245 - (j / 3) * .115)
    c = lambda i, j: (1, 1, 1, 0) if j else (1, 1, 1, .08)
    m.grid(rows, f, c, flip=True)
    m.grid(np.asarray(rows) + np.array([0, 0, -.004]), lambda i, j: (f(i, j)[0], .375 - f(i, j)[1]), c)
    return m.make("Flag_" + name, 60)


def bell():
    """A cowbell: flattened, flared sides, rolled rim, strap loop and clapper."""
    m = M()
    prof = [(.115, .30), (.15, .285), (.17, .25), (.20, .10), (.225, -.02), (.238, -.10), (.246, -.115), (.240, -.128), (.222, -.10), (.19, .08), (.15, .235)]
    a = np.arange(16) / 16 * 2 * math.pi
    s = lambda q, p: np.sign(q) * np.abs(q) ** p
    rings = [np.column_stack([s(np.cos(a), .75) * r, np.full(16, y), s(np.sin(a), .75) * r * .62]) for r, y in prof]
    gold = (1.0, .62, .12)
    m.grid(rings, METAL, lambda i, j: (*gold, 1) if i < 8 else (.35, .18, .04, .3), wrap=True, flip=False)
    m.cap(rings[0], METAL, (*gold, 1), True)
    b = np.linspace(0, math.pi, 9)
    m.tube(np.column_stack([np.cos(b) * .075, .30 + np.sin(b) * .085, np.zeros(9)]), .016, (.6, .06, .04, .4), 8, up=(0, 0, 1))
    m.tube([(0, .2, 0), (.01, -.06, 0)], .012, (.4, .3, .2, .5), 6, up=(0, 0, 1))
    m.tube([(.01, -.06, 0), (.011, -.10, 0), (.011, -.145, 0)], [.02, .04, .018], (.7, .45, .15, .9), 8, up=(0, 0, 1))
    return m.make("Bell", 50)


def sign(k, name):
    """A mode sign: two peeled posts on snowy feet, a framed board and a roof of settled snow."""
    m = M()
    wood = lambda i, j: (.50 + .1 * (j % 2), .27 + .05 * (j % 2), .12, .12)
    P = np.array([(-.57, -.0), (.57, 0), (.57, 1.71), (-.57, 1.71)])
    F = lambda z, g=0: [(x * (1 + g), .64 + y + (g * .85 if y > 1 else -g * .85), z) for x, y in P]
    u = k * .25
    uv = [(u + .002, .252), (u + .248, .252), (u + .248, .998), (u + .002, .998)]
    b = len(m.v)
    m.v += F(-.045)
    m.f.append([b, b + 3, b + 2, b + 1])
    m.uv.append([uv[0], uv[3], uv[2], uv[1]])
    m.c.append([(1, 1, 1, .15)] * 4)
    face = m.make("SignFace_" + name)
    m.__init__()
    for s in (-1, 1):
        m.tube([(s * .66, -.4, 0), (s * .66, 1.2, 0), (s * .655, 2.62, 0)], [.085, .078, .07], wood, 9, up=(0, 0, 1))
        m.slab(oval(.55, .5, 14, 2.2), -.05, .12, (.95, .97, 1.0, .1), turn(0, 0, (s * .66, 0, 0)), bevel=.08)
    for y in (.60, 2.39):
        m.tube([(-.86, y, -.03), (0, y + .012, -.03), (.86, y, -.03)], [.06, .055, .06], wood, 8)
    m.grid(np.array([F(-.044), F(-.05, .045), F(.03, .045), F(.03)]), WHITE, (.30, .15, .07, .2), wrap=True, flip=False)
    m.cap(F(.03), WHITE, (.36, .2, .1, .1), False)
    x = np.linspace(-.92, .92, 11)
    snow = []
    for q in x:
        e = 1 - (abs(q) / .92) ** 6
        h = .05 + .13 * e * (1 + .25 * math.sin(q * 5 + k * 2))
        snow.append([(q, 2.43, -.14 * (.4 + .6 * e)), (q, 2.43 + h * .75, -.12 * (.4 + .6 * e)), (q, 2.43 + h, 0), (q, 2.43 + h * .75, .12 * (.4 + .6 * e)), (q, 2.43, .14 * (.4 + .6 * e))])
    m.grid(snow, WHITE, (.97, .98, 1, .1), wrap=True, flip=False)
    return [face, m.make("SignPost_" + name)]


def arch():
    """The next gate, drawn in light: a slim ribbon over the way through."""
    m = M()
    a = np.linspace(0, math.pi, 33)
    path = np.column_stack([np.cos(a) * 11, np.sin(a) ** .7 * 6.5, np.zeros(33)])
    m.tube(path, .16, (1, 1, 1, .5), 6, up=(0, 0, 1), flat=2.2)
    return m.make("Arch", 80)


def bar(name, x0, l, h, z, col):
    m = M()
    a = np.linspace(math.pi / 2, 3 * math.pi / 2, 9)
    r = h / 2
    left = [(x0 + r + np.cos(q) * r, np.sin(q) * r) for q in a]
    right = [(x0 + l - r - np.cos(q) * r, -np.sin(q) * r) for q in a]
    m.cap([(x, y, z) for x, y in left + right], WHITE, col, False)
    return m.make(name)


def rider():
    """Pace rider: a crouched snowboarder grown from a stick figure, one light shell for the ghost shader."""
    J = dict(hip=(-.08, .62, -.03, .125), belly=(-.03, .80, 0, .125), chest=(.05, 1.0, .03, .15), neck=(.10, 1.17, .05, .065), head=(.13, 1.33, .07, .125), top=(.13, 1.43, .07, .09),
             kl=(.14, .42, .27, .085), al=(-.03, .13, .28, .07), tl=(.13, .08, .30, .06), kr=(.14, .42, -.25, .085), ar=(-.03, .13, -.28, .07), tr=(.13, .08, -.30, .06),
             sl=(.05, 1.07, .22, .08), el=(.10, .90, .46, .062), hl=(.22, .92, .66, .055), sr=(.04, 1.07, -.16, .08), er=(.02, .92, -.42, .062), hr=(.14, .98, -.62, .055))
    E = "hip-belly belly-chest chest-neck neck-head head-top hip-kl kl-al al-tl hip-kr kr-ar ar-tr chest-sl sl-el el-hl chest-sr sr-er er-hr".split()
    names = list(J)
    me = bpy.data.meshes.new("Rider")
    me.from_pydata([(-J[n][0], -J[n][2], J[n][1]) for n in names], [tuple(names.index(q) for q in e.split("-")) for e in E], [])
    o = bpy.data.objects.new("Rider", me)
    bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    sk = o.modifiers.new("Skin", "SKIN")
    sk.branch_smoothing = .6
    for i, n in enumerate(names):
        me.skin_vertices[0].data[i].radius = (J[n][3], J[n][3])
    me.skin_vertices[0].data[0].use_root = True
    ss = o.modifiers.new("Sub", "SUBSURF")
    ss.levels = 2
    de = o.modifiers.new("Dec", "DECIMATE")
    de.ratio = .3
    for q in ("Skin", "Sub", "Dec"):
        bpy.ops.object.modifier_apply(modifier=q)
    # goggles, helmet brim and the board under it
    m = M()
    m.slab(oval(.12, .15, 12), 0, .05, (0, 0, 0, 1), turn(0, 0, (.13, 1.30, .07)) @ np.array([[0, 1, 0, .085], [1, 0, 0, .02], [0, 0, 1, 0], [0, 0, 0, 1.0]]))
    deck(m, 1.62, .345, .285, .60, .115, .017, .004, .246, rows=16, cols=2)
    b = m.make("tmp")
    me = o.data
    uv = me.uv_layers.new(name="UVMap")
    for d in uv.data:
        d.uv = WHITE
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    for d in ca.data:
        d.color = (1, 1, 1, .5)
    me.color_attributes.active_color = ca
    bpy.ops.object.shade_smooth()
    b.select_set(True)
    o.select_set(True)
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.join()
    o.select_set(False)
    return o


COL = [("Free", (.95, .42, .06)), ("Trick", (.95, .80, .08)), ("Gold", (.95, .10, .45)), ("Race", RED)]
objs = [board(k, n, c) for k, (n, c) in enumerate(COL)] + [skis(k, n, c) for k, (n, c) in enumerate(COL)]
for k, n in enumerate(("Race", "Tricks", "Free")):
    objs += sign(k, n)
objs += [arch(), bar("BarBack", -.02, 1.04, .085, .004, (.02, .02, .05, 0)), bar("BarFill", 0, 1, .055, 0, (1, .32, .62, .5))]
objs += [flag("Red", 0), flag("Blue", 1), flag("Trick", 2), flag("Check", 3), bell(), rider()]
sg = bpy.data.materials.new("Signs")
mat = bpy.data.materials.new("Gear")
mat.use_nodes = True
nt = mat.node_tree
bs = nt.nodes["Principled BSDF"]
im = nt.nodes.new("ShaderNodeTexImage")
im.image = bpy.data.images.load(str(OUT / "Gear.png"))
at = nt.nodes.new("ShaderNodeVertexColor")
at.layer_name = "Col"
mx = nt.nodes.new("ShaderNodeMix")
mx.data_type, mx.blend_type = "RGBA", "MULTIPLY"
mx.inputs[0].default_value = 1
nt.links.new(im.outputs[0], mx.inputs[6])
nt.links.new(at.outputs[0], mx.inputs[7])
nt.links.new(mx.outputs[2], bs.inputs["Base Color"])
bs.inputs["Roughness"].default_value = .35
sg.use_nodes = True
si = sg.node_tree.nodes.new("ShaderNodeTexImage")
si.image = bpy.data.images.load(str(OUT / "Signs.png"))
sg.node_tree.links.new(si.outputs[0], sg.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
for o in objs:
    o.data.materials.clear()
    o.data.materials.append(sg if o.name.startswith("SignFace") else mat)
    print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons))
for o in objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = objs[0]
bpy.ops.export_scene.fbx(filepath=str(OUT / "Gear.fbx"), use_selection=True, object_types={"MESH"}, apply_scale_options="FBX_SCALE_UNITS", axis_forward="-Z", axis_up="Y", bake_space_transform=True, mesh_smooth_type="OFF", add_leaf_bones=False, bake_anim=False, colors_type="LINEAR", path_mode="STRIP")
# a picture to judge them by
place = {"Board_Free": (0, 0), "Board_Trick": (.6, 0), "Board_Gold": (1.2, 0), "Board_Race": (1.8, 0), "Skis_Free": (2.5, 0), "Skis_Gold": (3.1, 0), "Skis_Race": (3.7, 0), "Rider": (4.7, 0), "Bell": (4.7, -1.2), "SignPost_Race": (6.2, -1.2), "SignFace_Race": (6.2, -1.2), "Flag_Red": (6, 1.5), "Flag_Check": (7.3, 1.5)}
for o in objs:
    if o.name in place:
        x, y = place[o.name]
        o.location = (x, y, .6 if o.name == "Bell" else 0)
    else:
        o.hide_render = True
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, -.01))
sc = bpy.context.scene
w = bpy.data.worlds.new("W")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (.5, .65, .9, 1)
su = bpy.data.objects.new("S", bpy.data.lights.new("S", "SUN"))
su.data.energy = 3
su.rotation_euler = (.7, .4, 0)
sc.collection.objects.link(su)
cam = bpy.data.objects.new("C", bpy.data.cameras.new("C"))
sc.collection.objects.link(cam)
sc.camera = cam
sc.render.engine = "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 800
for n, (p, t, l) in dict(a=((2.6, -4.6, 3.0), (2.6, -.1, .2), 38), b=((.1, -1.5, .75), (.3, 0, .1), 40), c=((5.0, -4.2, 1.5), (5.6, .5, 1.5), 28), d=((6.2, -6.2, 1.6), (6.2, -1.2, 1.4), 36)).items():
    cam.location = p
    cam.data.lens = l
    cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = str(ROOT / f"output/gear/{n}.png")
    bpy.ops.render.render(write_still=True)
