"""The snowball field in front of the hut, left of the way to the gondola: two curved snow forts that face each other, a heap of snow with ready-made snowballs behind each of them,
and at the far end what to throw at: a plank for tin cans, a snowman and a frame for a gong. All of it joins the meshes of HutYard.fbx (no new draws) on free places of their light map.
What moves when hit (cans, hat, gong) goes to SnowToys.fbx, one mesh each with its pivot at the origin; the places go to snowfight.json (Unity axes, metres from the hut).
Runs on HutYard.fbx as it is, once or again.      bash tools/hub_run.sh hub_fort.py"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector
import hub_lib as B, hub_layout as L
from hub_lib import V, Part, rbox, sheet, sweep, tube, lathe, dome, nz, rnd, circ
from hub_hq import P3, to, win, finish, clamp, lerp, hewn, roundlog, rock, thin, mesh_ob, kill, cubesphere, islands
import hub_wear as WR
HUB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'Assets', 'Alpspace', 'Hub')
FORTS = [((-9.90, 14.8), 0, 'A'), ((-1.40, 14.8), 180, 'B')]      # middle of the arc, where it looks, name
HEAPS = [(-10.15, 13.10), (-1.15, 13.10)]
SIGN = (-5.65, 18.02); CANS, MAN, GONG = (-5.65, 17.55), (-8.25, 17.65), (-3.05, 17.60)
R, SPAN = 1.55, 68
RED, BLUE, CREAM, PINK = (.80, .10, .09), (.10, .27, .62), (.98, .93, .82), (.90, .16, .48)
def ss(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
def G(x, y): return L.snow_y(x, y)
new = {}
def put(q, zone=None): new.setdefault(zone or q.sheet[3:], []).append(q); return q


def snowy(f, nu, nv, tris, seed, k=1.0, wrap=False, shade=1.0, cut=None):
    """Fine surface thinned out: normals and the blue of the folds come from the fine one."""
    P = WR.grid(f, [i / nu for i in range(nu + 1)], [j / nv for j in range(nv + 1)], wrap); ob = mesh_ob('s', P.v, P.f, P.uv); v, fs, uv, N, C = thin(ob, tris); kill(ob); mid = cut and sum(p[1] for u in P.uv[cut * 1::nv] for p in u) / (4 * len(P.uv[cut * 1::nv])); uv = [[(a + 20 * (sum(p[0] for p in u) > 0), b + 20 * (sum(p[1] for p in u) / len(u) > mid)) for a, b in u] if cut else u for u in uv]; Q = to(Part(v, fs, uv), 'plain', 'window', seed, k=k, ang=180); Q.n = N
    def c(i): d = clamp(C[i] * 1.1, -.30, .05); return (clamp(.5 * shade * (1 + d * 1.25)), clamp(.5 * shade * (1 + d)), clamp(.5 * shade * (1 + d * .55)), .5)
    Q.c = [[c(i) for i in q] for q in Q.f]; return Q


def fort(at, look, name):
    """A wall of cut snow blocks, trodden together and blown over: one skin from drift to drift, sinking into the snow at both ends, with two dips to look and throw through."""
    a0 = math.radians(look); o = {'A': 3.1, 'B': 11.7}[name]; ROW, LONG = .27, .50; rr = rnd('fort' + name); push = {}
    def block(l, z):      # how far a block stands out here, joints between blocks go in
        r = math.floor(z / ROW); x = l / LONG + (r % 2) * .5 + .13 * r; c = math.floor(x); p = push.setdefault((r, c), (rr.uniform(-.022, .022), rr.uniform(-.05, .05), rr.uniform(-.05, .05))); u, w = x - c, z / ROW - r
        e = min(min(u, 1 - u) * LONG, min(w, 1 - w) * ROW); return p[0] + p[1] * (u - .5) * .6 + p[2] * (w - .5) * .5 - .050 * math.exp(-(e / .020) ** 2) - .012 * math.exp(-(e / .055) ** 2)
    def top(t):
        s = t * R; h = .98 + .035 * nz((s, 0, 0), 1.6, o); h -= .27 * sum(ss(.30, .20, abs(s - q)) for q in (-.62, .62)); e = SPAN - abs(math.degrees(t)); return h * ss(-2, 17, e) ** .7 + .012 * nz((s, 1, 0), 6, o)
    def f(u, v):
        t = math.radians(lerp(-SPAN - 4, SPAN + 4, u)); h = max(.02, top(t)); s = t * R; k = ss(0, .55, h)
        # across the wall, from the drift outside over the top to the drift inside: (distance from the middle line, height)
        prof = [(.80, -.10), (.56, .03), (.36, .15), (.27, .30), (.235, .62), (.205, .90), (.12, 1.0), (0, 1.02), (-.12, 1.0), (-.19, .90), (-.215, .62), (-.24, .30), (-.33, .11), (-.50, .01), (-.66, -.10)]
        x = v * (len(prof) - 1); i = min(int(x), len(prof) - 2); w = x - i; P = [prof[clamp(j, 0, len(prof) - 1)] for j in (i - 1, i, i + 1, i + 2)]; q = [.5 * (2 * P[1][j] + (P[2][j] - P[0][j]) * w + (2 * P[0][j] - 5 * P[1][j] + 4 * P[2][j] - P[3][j]) * w * w + (3 * P[1][j] - P[0][j] - 3 * P[2][j] + P[3][j]) * w ** 3) for j in (0, 1)]
        off, z = q[0], q[1] * h if q[1] > 0 else q[1]; wall = ss(.10, .24, z) * k; side = 1 if off > 0 else -1; flat = ss(.10, .19, abs(off)); d = (block(s, z) if flat > 0 else 0) * wall * flat; crown = block(s, .13 + off * .35) * wall * (1 - flat) * .55
        off += side * d + .020 * nz((s, z, off), 3.2, o) * (.4 + wall); off *= .55 + .45 * k; z += crown + .022 * nz((s, off * 2, z), 2.3, o + 5) * (1 - .4 * wall) + .05 * nz((s * .7, off, 0), 1.3, o + 9) * (1 - wall) * ss(-.1, .06, z)
        a = a0 + t; x, y = at[0] + math.cos(a) * (R + off), at[1] + math.sin(a) * (R + off); return x, y, G(x, y) + z
    q = snowy(f, 260, 120, 1250, 'fort' + name, .8, cut=60); q.ld = .82; put(q)
    # a pennant in the colours of the side, stuck into the end of the wall
    a = a0 + math.radians(SPAN - 17) * (-1 if name == 'A' else 1); x, y = at[0] + math.cos(a) * R, at[1] + math.sin(a) * R; z = G(x, y); ln = 1.05; put(to(tube([(x, y, z + .5), (x + .01, y, z + 1.1), (x, y, z + 1.95)], lambda t: .017 - .004 * t, 7), 'log_b', 'strip', 7, ang=60).tint(1.1)); col = PINK if name == 'A' else BLUE
    for sd in (-1, 1):
        def cloth(u, v): w = .30 * (1 - u) + .012; return (x + .016 + .62 * u, y + .05 * math.sin(u * 7 + v) * u ** .7, z + 1.74 - .10 * u * u + (v - .5) * w)
        P = sheet(cloth, 8, 2, flip=sd > 0).mv(0, sd * .0025, 0); u = [i / 8 for i in range(9) for _ in range(3)]; q = to(P, 'white', 'window', 3, ang=80); q.c = [[tuple(.5 * c for c in (CREAM if .10 < u[i] < .20 else col)) + (u[i] * .7,) for i in g] for g in q.f]; put(q, 'Sway')


BALL = cubesphere(3)
def ball(x, y, z, r, seed, low=-2):
    """A pressed snowball; faces that look down below `low` lie on others and stay away."""
    v, f = BALL; o = seed * 3.7; pts = []; N = []
    for p in v: n = Vector(tuple(math.tan(c * .72) for c in p)).normalized(); w = r * (1 + .10 * nz(n, 1.7, o) + .05 * nz(n, 4.1, o + 3)); pts.append(V(x, y, z) + n * w); N.append((n + .35 * Vector((nz(n, 2.6, o + 1), nz(n, 2.6, o + 7), nz(n, 2.6, o + 13)))).normalized())
    f = [q for q in f if sum(N[i].z for i in q) / 4 > low]; used = sorted({i for q in f for i in q}); at = {i: k for k, i in enumerate(used)}; P = Part([pts[i] for i in used], [[at[i] for i in q] for q in f]); P.uv = [[((P.v[i].x - x) * 1.5, (P.v[i].y - y) * 1.5 + (0 if sum(N[used[j]].z for j in q) > -.4 else .4)) for i in q] for q in P.f]
    q = to(P, 'plain', 'window', seed, ang=180); q.n = [N[i] for i in used]; q.c = [[tuple(.5 * (1 - (.10 if N[used[i]].z < -.2 else 0)) for _ in range(3)) + (.5,) for i in g] for g in q.f]; return put(q)


def heap(x, y, k):
    """Shovelled snow with a trodden flat top, and snowballs stacked on it for whoever comes first."""
    o = 20 + k * 7; TOP = .46
    def f(u, v): a = 2 * math.pi * u; r = v; e = 1 + .16 * nz((math.cos(a), math.sin(a), 0), 1.1, o); z = TOP * (1 - ss(.36, 1.0, r)) + (.035 * nz((math.cos(a) * r * 2, math.sin(a) * r * 2, 0), 1.7, o) + .016 * nz((math.cos(a) * r * 5, math.sin(a) * r * 5, 0), 2.1, o)) * ss(.30, .45, r) - .07 * ss(.8, 1, r); px, py = x + math.cos(a) * r * .74 * e, y + math.sin(a) * r * .68 * e; return px, py, G(px, py) + z
    put(snowy(f, 64, 26, 300, f'heap{k}', .8, wrap=True)); r = .056; g = G(x, y) + TOP; turn = math.radians(20 + 50 * k); n = 0
    def at(a, b): return x + math.cos(turn) * a - math.sin(turn) * b, y + math.sin(turn) * a + math.cos(turn) * b
    d = 2 * r * .985; up = d * .70
    for lay, m in enumerate((3, 2, 1)):
        for i in range(m):
            for j in range(m):
                if 0 < i < m - 1 and 0 < j < m - 1: continue      # nobody sees the ones inside
                ball(*at((i - (m - 1) / 2) * d, (j - (m - 1) / 2) * d), g + r * .82 + lay * up, r, 100 * k + n, -.62 if lay else -.45); n += 1
    for i, (a, b) in enumerate(((.40, .05), (.43, .17), (-.42, -.12), (.02, -.44), (-.12, .43))):      # some have rolled off
        px, py = at(a, b); rad = math.hypot(px - x, py - y) / .71; ball(px, py, G(px, py) + TOP * (1 - ss(.36, 1.0, rad)) + r * .70, r, 100 * k + 60 + i, -.5)
    return x, y, g + .16


def stand():
    """Two stumps and a plank for the tin cans."""
    x, y = CANS; z = G(x, y); h = .80; W = 2.10
    for s in (-1, 1):
        px = x + s * .74; q = roundlog((px, y, z - .15), (px + s * .015, y, z + h - .045), .135, 'log_a', 5 + s, 16, .4, up=(0, 1, 0), caps=(False, True), taper=1.0)
        for k, f in enumerate(q.f):      # the strip shows a log from one side: there and back round the stump, without its blurred edges
            if max(q.v[i].z for i in f) - min(q.v[i].z for i in f) > .1: q.t[k] = [(t[0], win('log_a', 0, .16 + .68 * abs((math.degrees(math.atan2(q.v[i].y - y, q.v[i].x - px)) + 7 * s) / 180))[1]) for t, i in zip(q.t[k], f)]
        put(q); drift(px, y, .36, .30, .12, 40 + s)
    put(hewn([(x - W / 2, y, z + h - .022), (x, y, z + h - .022), (x + W / 2, y, z + h - .022)], .27, .050, 'beam_c', 31, wane=(.006, .016), seg=.5)); return z + h + .004


def drift(x, y, rx, ry, h, seed):
    q = dome(rx, ry, h, 14, 4, seed, .16, .10).fn(lambda p: V(p.x + x, p.y + y, p.z + G(x + p.x, y + p.y) - .012)); put(to(q, 'plain', 'window', seed, k=.8, ang=180))


def man():
    """Snowman: rolled balls that have settled into each other, coal, a carrot, branches and a knitted scarf. The hat is a toy of its own."""
    x, y = MAN; g = G(x, y); face = math.radians(-90); c, s = math.cos(face), math.sin(face); A = lambda f, l, z: V(x + c * f - s * l, y + s * f + c * l, g + z)      # forward, left, up
    for k, (r, z, sq, n) in enumerate(((.47, .36, .90, 320), (.335, .97, .92, 250), (.235, 1.43, .95, 220))):
        def f(u, v, r=r, z=z, sq=sq, k=k):
            a = 2 * math.pi * u; b = math.radians(lerp(-62, 90, v)); d = V(math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)); w = r * (1 + .07 * nz(d, 1.4, 50 + k) + .035 * nz(d, 3.6, 60 + k) + .012 * nz(d, 9, 70 + k)); return x + d.x * w, y + d.y * w, g + z + d.z * w * sq
        put(snowy(f, 44, 22, n, f'man{k}', .8, wrap=True))
    drift(x, y, .74, .66, .16, 77)
    def coal(p, r, seed): put(rock(r * 2, r * 1.8, r * 1.7, seed, 22, 6, .10, reg='char', k=1).tint(.55).mv(p.x, p.y, p.z - r * .85))
    for l in (-.082, .082): coal(A(.212, l, 1.505), .023, f'e{l}')
    for i in range(6): a = math.radians(-46 + 92 * i / 5); coal(A(.222 - .03 * abs(i - 2.5) / 2.5, .115 * math.sin(a), 1.395 - .062 * math.cos(a) + .02), .014, f'm{i}')
    for i, z in enumerate((1.13, 1.00, .86)): coal(A(.300 + .018 * (i > 0), 0, z), .024, f'b{i}')
    rib = [(.031 * (1 - t) ** .8 * (1 + .05 * math.sin(t * 40)) + .002, t * .25) for t in [i / 11 for i in range(12)]]; q = lathe([(0, -.03)] + rib + [(0, .253)], 10).fn(lambda p: V(p.x + .02 * (p.z / .25) ** 2, p.y, p.z)); D = Matrix.Translation(A(.215, 0, 1.445)) @ Matrix.Rotation(face, 4, 'Z') @ Matrix.Rotation(math.radians(96), 4, 'Y'); q = to(q.x(D), 'white', 'window', 9, ang=60); put(q.tint(.98, .42, .07).shade(lambda p: 1 + .25 * nz((p.x, p.y * 9, p.z), 8, 2)))
    for sd in (-1, 1):
        root = A(-.02, sd * .28, 1.04); el = A(.10, sd * .60, 1.17); tip = A(.16, sd * .80, 1.45); put(to(tube(B.smooth_path([root, el, tip], 7), lambda t: .017 - .009 * t, 6), 'bark', 'window', 12 + sd, ang=70))
        for e, ln in ((A(.24, sd * .93, 1.52), .0), (A(.06, sd * .90, 1.60), .0), (A(.22, sd * .72, 1.66), .0)): put(to(tube([tip.lerp(el, .06), tip.lerp(e, .5) + V(0, 0, .012), e], lambda t: .009 - .005 * t, 5), 'bark', 'window', 15, ang=70))
    # scarf: once round the neck, two ends in front, stripes knitted in
    def knit(P, wide, seed):
        q = to(P, 'white', 'window', seed, ang=75); L_ = [p for u in P.uv for p in u]; q.c = [[tuple(.5 * a * (1 + .10 * math.sin(p[0] * 420)) for a in (CREAM if (p[0] / .115) % 1 < .30 else RED)) + (.12,) for p in u] for u in P.uv]; return put(q)
    ring = [A(.225 * math.cos(a), .225 * math.sin(a), 1.215 + .018 * math.cos(a) + .012 * math.sin(3 * a)) for a in [2 * math.pi * i / 28 for i in range(28)]]; oval = lambda w, h, n=10: [(w * math.cos(2 * math.pi * i / n), h * math.sin(2 * math.pi * i / n)) for i in range(n)]; knit(sweep(ring, oval(.036, .062), closed=True), .1, 1)
    for l, ln, sw in ((.055, .50, .035), (.115, .36, .06)):
        P = [A(.245, l * .8, 1.225), A(.305, l, 1.13), A(.352, l + sw * .4, 1.13 - ln * .45), A(.362, l + sw, 1.13 - ln)]; path = B.smooth_path(P, 12); knit(sweep(path, oval(.056, .013), up=(c, s, .15)), .1, 2)
        e = path[-1]
        for i in range(5): b = e + V(-s, c, 0) * (-.044 + .022 * i); put(to(tube([b + V(0, 0, .006), b + V(c * .006, s * .006, -.03), b + V(0, 0, -.065)], .0065, 4), 'white', 'window', 3, ang=80).tint(*CREAM))
    return g + 1.43 + .235 * .95


def frame():
    """Timber frame the gong hangs from."""
    x, y = GONG; z = G(x, y); H = 1.86; W = .56
    for s in (-1, 1):
        put(hewn([(x + s * (W + .05), y, z - .2), (x + s * (W + .02), y, z + .9), (x + s * W, y, z + H)], .125, .125, 'beam_a', 3 + s, up=(0, 1, 0), seg=.7)); drift(x + s * (W + .05), y, .33, .30, .15, 60 + s)
        put(hewn([(x + s * (W - .02), y, z + H - .40), (x + s * .20, y, z + H - .03)], .075, .075, 'beam_b', 13 + s, up=(0, 1, 0), wane=(.005, .014)))
    put(hewn([(x - W - .28, y, z + H + .055), (x, y, z + H + .068), (x + W + .28, y, z + H + .055)], .15, .13, 'beam_b', 9, seg=.6))
    def cap(u, v): a = lerp(-1, 1, u); b = 2 * math.pi * v; e = (1 - abs(a) ** 6) ** .5; w = .070 * e * (1 + .25 * nz((a * 3, 0, 0), 1.7, 4)); return x + a * (W + .25), y + w * math.cos(b), z + H + .128 + max(-.012, .062 * e * math.sin(b) * (1 + .4 * nz((a * 4, 1, 0), 1.3, 8)))
    put(snowy(cap, 34, 12, 170, 'cap', .8))
    for s in (-1, 1): put(to(tube([(x + s * .17, y, z + H + .02), (x + s * .17, y, z + H - .055)], .010, 7), 'iron', 'window', 2, ang=60)); put(to(sweep([(x + s * .17 + .021 * math.cos(a), y, z + H - .062 + .021 * math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(10)]], circ(.006, 6), up=(0, 1, 0), closed=True), 'iron', 'window', 2, ang=70))
    return z + H - .080


def sign():
    """Board for the score behind the tins: slate in a hewn frame on two posts, boarded up at the back. Returns the middle of the slate, 1 cm in front."""
    x, y = SIGN; g = G(x, y); W, H, Z = 2.40, .90, 1.75
    for s in (-1, 1): px = x + s * 1.02; put(hewn([(px, y + .085, g - .2), (px + s * .006, y + .085, g + 1.2), (px, y + .085, Z + H / 2 + .16)], .115, .100, 'beam_a', 21 + s, up=(0, 1, 0), seg=.8)); drift(px, y + .085, .34, .30, .15, 80 + s)
    q = to(rbox(W + .06, .022, H + .06, .004).mv(x, y + .008, Z - H / 2 - .03), 'iron', 'window', 5, k=5, ang=30).tint(.62, .66, .70, .30); put(q)
    for k in range(4): h = (H + .10) / 4; put(hewn([(x - W / 2 - .03, y + .030, Z - H / 2 - .05 + h * (k + .5)), (x + W / 2 + .03, y + .030, Z - H / 2 - .05 + h * (k + .5))], .020, h - .006, 'beam_c', 50 + k, wane=(.002, .005), seg=.8))
    for s in (-1, 1): put(hewn([(x + s * (W / 2 + .035), y, Z - H / 2 - .085), (x + s * (W / 2 + .035), y, Z + H / 2 + .085)], .070, .085, 'beam_b', 31 + s, up=(0, 1, 0), wane=(.004, .010), seg=.5))
    for s in (-1, 1): put(hewn([(x - W / 2 - .13, y - .004, Z + s * (H / 2 + .035)), (x + W / 2 + .13, y - .004, Z + s * (H / 2 + .035))], .096, .070, 'beam_b', 34 + s, wane=(.004, .010), seg=.6))
    for a in (-1, 1):
        for b in (-1, 1): put(to(lathe([(.013, 0), (.011, .005), (0, .009)], 8).rot('X', 90).mv(x + a * (W / 2 + .035), y - .052, Z + b * (H / 2 + .035)), 'iron', 'window', 3))
    def cap(u, v): a = lerp(-1, 1, u); b = 2 * math.pi * v; e = (1 - abs(a) ** 8) ** .5; w = .066 * e * (1 + .25 * nz((a * 4, 0, 0), 1.7, 14)); return x + a * (W / 2 + .13), y + .02 + w * math.cos(b), Z + H / 2 + .066 + max(-.012, .070 * e * math.sin(b) * (1 + .4 * nz((a * 5, 1, 0), 1.3, 18)))
    put(snowy(cap, 40, 12, 180, 'signcap', .8)); return x, y - .003 - .010, Z, W, H


# ---------------------------------------------------------------- what moves
def can(col, seed):
    """A tin with a paper label, rolled rims, beads in the metal and a dented side. Stands on its origin."""
    r, h = .060, .150; o = seed * 5.3; prof = [(0, .004), (.052, .003), (.0615, 0), (.0622, .004), (r, .008), (r, .022), (.0585, .025), (r, .028)]; low = len(prof) - 1; prof += [(r + .0006, .0285), (r + .0006, .075), (r + .0006, .1215)]; prof += [(r, .122), (.0585, .125), (r, .128), (r, .142), (.0622, .146), (.0612, .150), (.0555, .149), (.0540, .145), (0, .145)]
    P = lathe(prof, 16.0); q = to(P, 'metal', 'window', seed, k=.7, ang=38); e = to(P.copy(), 'enamel', 'window', seed, k=1.2, ang=38)
    for k, f in enumerate(q.f):
        z = [q.v[i].z for i in f]; lab = min(z) > .0282 and max(z) < .1218 and max(math.hypot(q.v[i].x, q.v[i].y) for i in f) > .059
        if lab: q.t[k] = e.t[k]
        for j, i in enumerate(f):
            a = math.atan2(q.v[i].y, q.v[i].x); q.c[k][j] = tuple(.5 * c for c in col) + (.55,) if lab else (.42, .42, .43, .92)
    # painted on the label: a cream band with a star on two sides, laid on as thin skin that follows the tin
    for side in (0, 180):
        star = [((.027 if i % 2 == 0 else .0115) * math.sin(math.pi * i / 5), (.027 if i % 2 == 0 else .0115) * math.cos(math.pi * i / 5)) for i in range(10)][::-1]; ring = [(.035 * math.cos(math.atan2(b, a)), .035 * math.sin(math.atan2(b, a))) for a, b in star]; v = [(0, 0)] + star + ring; k0 = len(q.v); R_ = r + .0021
        for a, b in v: t = a / R_ + math.radians(side); q.v.append(V(R_ * math.cos(t), R_ * math.sin(t), .075 + b))
        for i in range(10):
            j = (i + 1) % 10
            for g, colr in (((0, 1 + i, 1 + j), col), ((1 + i, 11 + i, 11 + j, 1 + j), CREAM)): q.f.append([k0 + n for n in g]); q.uv.append([(900 + side + v[n][0], v[n][1]) for n in g]); q.t.append([win('enamel', .5 + v[n][0] * 4, .5 + v[n][1] * 6) for n in g]); q.c.append([tuple(.5 * c for c in colr) + (.55,)] * len(g))
    dent = Vector((math.cos(o), math.sin(o), 0)) * r + V(0, 0, .045)
    for p in q.v: w = math.exp(-((p - dent).length / .024) ** 2); n = Vector((p.x, p.y, 0)); p -= (n.normalized() * .0045 * w) if n.length > .03 else V(0, 0, 0)
    return q


def hat():
    """The snowman's felt hat: soft brim, dented crown, ribbon with a small fir twig. Origin where it sits on the head."""
    def f(u, v):
        a = 2 * math.pi * u; prof = [(.128, -.020), (.150, -.012), (.235, .004), (.243, .010), (.235, .016), (.152, .010), (.143, .022), (.139, .10), (.131, .165), (.112, .188), (.060, .176), (0, .164)]; x = v * (len(prof) - 1); i = min(int(x), len(prof) - 2); w = x - i; r, z = [lerp(prof[i][j], prof[i + 1][j], w) for j in (0, 1)]; b = ss(.15, .24, r)
        z += b * (.030 * math.cos(2 * a + .4) + .010 * math.sin(3 * a)); top = ss(.10, .18, z) * (1 - b); return r * math.cos(a) * (1 - .06 * top), r * math.sin(a) * (1 - .14 * top * abs(math.cos(a))), z - .020 * top * math.exp(-(math.sin(a) * r / .035) ** 2) + .003 * nz((math.cos(a) * r * 9, math.sin(a) * r * 9, z * 9), 1, 3)
    P = WR.grid(f, [i / 26 for i in range(27)], [j / 22 for j in range(23)], True); q = to(P, 'tweed', 'window', 3, k=1.0, ang=70).tint(.36, .33, .34, .35); out = [q]
    band = WR.grid(lambda u, v: ((.1455 - .003 * v) * math.cos(2 * math.pi * u), (.1455 - .003 * v) * math.sin(2 * math.pi * u), .022 + .036 * v), [i / 26 for i in range(27)], [0, .06, .5, .94, 1], True); 
    for a, p in enumerate(band.v): n = Vector((p.x, p.y, 0)).normalized(); p += n * (.0015 if a % 5 in (1, 2, 3) else -.004)
    out.append(to(band, 'felt_red', 'window', 4, ang=70).tint(1.25, 1.1, 1.1, .4)); 
    for i in range(3): a = math.radians(38 + 14 * i); b = V(.146 * math.cos(a), .146 * math.sin(a), .03); out.append(to(sweep([b, b * 1.04 + V(0, 0, .05), b * 1.10 + V(0, 0, .11 - .02 * i)], lambda j, t: [(w * (.011 * (1 - t) ** .5 + .001), h * .003) for w, h in ((1, 0), (0, 1), (-1, 0), (0, -1))], up=(math.cos(a), math.sin(a), 0)), 'felt', 'window', 5 + i, ang=60).tint(.9, .95, .28, .3))
    return out


def gong():
    """Hangs from its origin on two cords: a beaten disc, enamelled as a target."""
    out = []; r = .30; cz = -.47; prof = [(0, .010), (.055, .010), (.075, .004), (.082, .004), (.150, .007), (.158, .007), (.225, .004), (.232, .004), (.270, .000), (.292, -.010), (.300, -.024), (.296, -.040), (.288, -.040), (.284, -.026), (.262, -.010), (.15, -.003), (0, .000)]; P = lathe(prof[::-1], 32.0); q = to(P, 'brass', 'window', 2, k=2.2, ang=30); e = to(P.copy(), 'enamel', 'window', 2, k=2.2, ang=30)
    for k, f in enumerate(q.f):
        m = sum((q.v[i] for i in f), Vector()) / len(f); d = max(math.hypot(q.v[i].x, q.v[i].y) for i in f); front = m.z > .0028 and d < .271 or (m.z > -.001 and .226 < d < .271)
        if front: c = RED if d < .076 else CREAM if d < .151 else RED if d < .226 else CREAM; q.t[k] = e.t[k]; q.c[k] = [tuple(.5 * a for a in c) + (.6,)] * len(f)
        else: q.c[k] = [(.45, .42, .38, .95)] * len(f)
    q.x(Matrix.Rotation(math.radians(90), 4, 'X')).mv(0, 0, cz); out.append(q)      # its face looks at -y, back to the hut
    for s in (-1, 1): p = V(s * .17, 0, 0); h = V(s * .19, .022, cz + .205); out.append(to(tube([p, p.lerp(h, .5) + V(s * .004, .004, 0), h, h + V(0, -.028, -.012)], .0065, 6), 'mortar', 'window', 3, ang=70).tint(.95, .74, .50, .2)); out.append(to(rbox(.022, .022, .022, .006).mv(h.x, h.y - .03, h.z - .024), 'mortar', 'window', 3).tint(.8, .62, .42, .2))
    return out


def toys(places):
    """Own file, no light map: one mesh each."""
    coll = bpy.context.scene.collection; obs = []; mat = bpy.data.materials.new('SnowToys')
    for n, parts in (('SnowCanRed', [can(RED, 1)]), ('SnowCanBlue', [can(BLUE, 2)]), ('SnowCanGreen', [can((.12, .42, .24), 3)]), ('SnowHat', hat()), ('SnowGong', gong())): o = finish(n, parts, coll, mat); WR.crisp(o, parts) if n != 'SnowHat' else None; obs.append(o); print('[fort]', n, 'triangles', sum(len(f.vertices) - 2 for f in o.data.polygons), 'size', [round(v, 3) for v in o.dimensions])
    B.export_fbx(obs, os.path.join(HUB, 'SnowToys.fbx')); return obs


def read(path):
    old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=path, colors_type='LINEAR'); out = {}
    for o in [o for o in bpy.data.objects if o not in old]: 
        if o.type == 'MESH': o.data.transform(Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix(); out[o.name] = o
    return out


def field(x, y, z): return -11.05 < x < -.25 and 12.25 < y < 18.6 and z > -.6


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True); yard = read(os.path.join(HUB, 'HutYard.fbx')); outer = read(os.path.join(HUB, 'HutOuter.fbx'))
    for n, o in yard.items():
        gone = WR.drop(o, field)
        if gone: print('[fort] earlier field out of', n, gone)
    n0 = {n: sum(len(f.vertices) - 2 for f in o.data.polygons) for n, o in yard.items()}
    print('[fort] without the field', n0)
    for f in FORTS: fort(*f)
    heaps = [heap(x, y, k) for k, (x, y) in enumerate(HEAPS)]; plank = stand(); head = man(); hook = frame(); board = sign(); coll = bpy.context.scene.collection; w = {}
    for sh, ps in new.items(): w['HutYard_' + sh] = finish('new_' + sh, ps, coll, bpy.data.materials.new('x'))
    WR.DENS = 62 / 2048; WR.bring({**yard, **outer}, w); B.export_fbx(sorted(yard.values(), key=lambda o: o.name), os.path.join(HUB, 'HutYard.fbx'))
    print('[fort] triangles', {n: (n0[n], sum(len(f.vertices) - 2 for f in o.data.polygons)) for n, o in yard.items() if n0[n] != sum(len(f.vertices) - 2 for f in o.data.polygons)})
    toys(None); r3 = lambda *p: [round(float(v), 3) for v in p]; d = .150
    t = []; low = plank + .002      # a pyramid of six in the middle, one tin at either end
    t = []; low = plank + .002
    for dx, up in ((-.130, 0), (0, 0), (.130, 0), (-.065, 1), (.065, 1), (0, 2), (-.62, 0), (.62, 0)): k = len(t); t.append(dict(name=f'can{k}', mesh=('SnowCanRed', 'SnowCanBlue', 'SnowCanGreen')[(0, 1, 2, 2, 0, 1, 0, 1)[k]], at=r3(CANS[0] + dx, low + up * d, CANS[1]), r=.13, yaw=(90, 84, 97, 92, 80, 88, 99, 83)[k]))
    t.append(dict(name='hat', mesh='SnowHat', at=r3(MAN[0], head - .035, MAN[1]), r=.26, yaw=0)); t.append(dict(name='gong', mesh='SnowGong', at=r3(GONG[0], hook, GONG[1]), r=.36, middle=r3(GONG[0], hook - .47, GONG[1]), yaw=0))
    p = os.path.join(HUB, 'snowfight.json'); was = json.load(open(p)) if os.path.exists(p) else {}
    json.dump(dict(note='hut coordinates in Unity axes (x right, y up, z out of the front door). at: where the mesh of SnowToys.fbx goes (cans and hat stand on it, the gong hangs from it), yaw in degrees round y; r: how near a snowball has to come, measured from the middle of the thing. sign, switch: middle of the face to write on, 1 cm in front of it; turn = Euler(pitch, yaw, 0). heaps: top of the pile of snowballs. forts: middle of the arc on the ground, radius of the wall, where it looks (degrees round y), height; side: colour of its pennant.',
        heaps=[r3(x, z, y) for x, y, z in heaps], targets=t, forts=[dict(at=r3(x, G(x, y), y), r=R, yaw=90 if look == 0 else 270, height=.98, span=2 * SPAN, side='pink' if n == 'A' else 'blue') for (x, y), look, n in FORTS], snowman=dict(at=r3(MAN[0], G(*MAN), MAN[1]), r=.5, height=1.65), sign=dict(at=r3(board[0], board[2], board[1]), yaw=0, pitch=0, w=board[3], h=board[4]), **{k: was[k] for k in ('switch',) if k in was}), open(p, 'w'), indent=1)
    # what stops people: boxes only, along the axes
    p = os.path.join(HUB, 'hut_parts.json'); d = json.load(open(p)); c = [q for q in d['colliders'] if not q[0].startswith('snow_f')]; box = lambda n, x, y, w, l, h: c.append(['snow_f_' + n, r3(x, G(x, y) + h / 2, y), [w, h, l]])
    for (x, y), look, n in FORTS:
        s = 1 if look == 0 else -1; box(n + '0', x + s * R, y, .42, 1.35, .95)
        for e in (-1, 1): box(n + str(2 + e), x + s * 1.12, y + e * 1.02, .75, .55, .85)
    box('cans', *CANS, 2.1, .27, .8); box('man', *MAN, .75, .75, 1.6)
    for s in (-1, 1): box(f'sign{s}', SIGN[0] + s * 1.02, SIGN[1] + .085, .12, .12, 2.6); box(f'gong{s}', GONG[0] + s * .6, GONG[1], .14, .14, 1.9)
    d['colliders'] = c; json.dump(d, open(p, 'w'), indent=1); print('[fort] colliders', len(c))


if __name__ == '__main__': main()
