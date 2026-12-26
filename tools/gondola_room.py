"""Inside of the cable car: panelled oak, buttoned leather, brass, lamps, and what riders left lying about. No door leaves: those are gondola_shell.py's."""
import math
import numpy as np
from gondola_kit import Geo, Outline, V, facing, rot, row, unit
W, L, R = 1.5, 2.25, .55
SILL, HEAD, TOP = .80, 2.08, 2.60
DOOR = .87
GLASS = .06  # how far outside the room's wall the panes sit
O = Outline(W, L, L, R, R, R)
RIGHT, FR, FRONT, FL, LEFT, BL, BR = (0, 3), (3, 9), (9, 10), (10, 16), (16, 19), (19, 26), (27, 34)
WINDOWS = [(0, 1), (1, 2), (2, 3), FR, FRONT, FL, (16, 17), (17, 18), (18, 19), BL, BR]
OPEN = ((.062, .058, .052), .085)  # margins and corner radius of every window
OAK, WALNUT, PALE = (1.0, .97, .94), (.60, .50, .46), (1.18, 1.14, 1.08)
STEEL_DARK = (.42, .43, .47)
DOWN = np.diag([1., -1, -1])


def inward(a, b, o=O):
    """The wall from a to b as seen from inside: place(s, y, depth towards the viewer), width, corners on the way."""
    e = o.metres(b)
    w = e - o.metres(a)
    return (lambda s, y, d: o.at(o.go(b, -s) if 0 < s < w else (b if s <= 0 else a), y, -d)), w, sorted(e - o.metres(k) for k in range(math.ceil(a + 1e-4), math.floor(b - 1e-4) + 1))


def outward(a, b, o):
    s0 = o.metres(a)
    w = o.metres(b) - s0
    return (lambda s, y, d: o.at(o.go(a, s) if 0 < s < w else (a if s <= 0 else b), y, d)), w, [o.metres(k) - s0 for k in range(math.ceil(a + 1e-4), math.floor(b - 1e-4) + 1)]


def stand(o, t, out=0.0):
    """Axes for a part standing on the wall at t: x to the viewer's right, y up, z into the wall (from inside: out of the room)."""
    n = o.nrm(t)
    return np.stack([np.cross([0, 1, 0], n), [0, 1, 0], n], 1)


def blob(g, c, rx, rz, h, seed, tint=(1, 1, 1), n=16, lay=.004):
    """A trodden lump of snow."""
    q = np.random.default_rng(seed)
    e = 1 + .22 * np.sin(np.arange(n) * 2 * math.pi / n * 3 + seed) + q.uniform(-.10, .10, n)
    a = np.arange(n) / n * 2 * math.pi
    G = [[(c[0] + math.cos(a[k % n]) * rx * e[k % n] * f, c[1] + lay + y * h, c[2] + math.sin(a[k % n]) * rz * e[k % n] * f) for k in range(n + 1)] for f, y in ((1, -.1), (.93, .5), (.70, .86), (.38, 1.0), (.0, .96))]
    g.quads(G, "snow", tint, flip=True)


def tufted(g, x0, x1, z0, z1, y, high, nx, nz, sx):
    """A buttoned leather cushion: diamonds between the buttons, full rolls at the rim. sx: which way is the wall."""
    D = 6  # steps from fold to fold
    cu, cv = nx * D, nz * D
    P = np.zeros((cu + 1, cv + 1, 3))
    rim = [0, .008, .026, .05]  # the outer rows gather round the edge
    U, Z = np.linspace(0, 1, cu + 1), np.linspace(0, 1, cv + 1)
    for i, u in enumerate(U):
        for j, w in enumerate(Z):
            fold = (abs(math.sin(math.pi * (i + j) / D)) * abs(math.sin(math.pi * (i - j) / D))) ** .40
            e = min(u * (x1 - x0), (1 - u) * (x1 - x0), w * (z1 - z0), (1 - w) * (z1 - z0))
            r = math.sqrt(max(0, 1 - (1 - min(e / .05, 1)) ** 2))
            P[i, j] = (sx * (x0 + (x1 - x0) * u), y + high * (.42 + .58 * r) + .034 * (fold - .80) * min(e / .07, 1), z0 + (z1 - z0) * w)
    T = [[(k := float(np.clip(.60 + .5 * (P[i:i + 2, j:j + 2, 1].mean() - y - high * .70) / (high * .30), .55, 1.12)), k, k) for j in range(cv)] for i in range(cu)]
    tri = [abs((i / D + 1) % 2 - 1) for i in range(cu + 1)]
    g.quads(P, "leather", u=(z1 - z0) * Z, v=tri, flip=sx < 0, alt=lambda i, j: (i + j + 1) % D == 0, tints=T)  # each cell is cut the way its fold lies
    for i in range(D // 2, cu, D // 2):  # buttons where folds cross
        for j in range(D // 2, cv, D // 2):
            if (i + j) % D == 0:
                g.lathe([(.013, -.004), (.010, .005), (0, .008)], P[i, j], 6, "brass", (1, 1, 1))
    A = [(sx * x0, z0), (sx * x0, z1), (sx * x1, z1), (sx * x1, z0)]
    mid = V((x0 + x1) / 2 * sx, 0, (z0 + z1) / 2)
    for k in range(3):  # skirt with a piped seam
        a, b = A[(k + 3) % 4], A[k]
        G = np.array([[V(a[0], y, a[1]), V(b[0], y, b[1])], [V(a[0], y + high * .42, a[1]), V(b[0], y + high * .42, b[1])]])
        c = np.cross(G[0][1] - G[0][0], G[1][0] - G[0][0])
        g.quads(G, "piping", flip=c @ (G[0][0] - mid) < 0, v=[.0, 1])


def bench(g, sx):
    zc, bl = .12, 2.55
    z0, z1 = zc - bl / 2, zc + bl / 2
    face = 1.135
    # seen from the aisle, right is -z on the right bench and +z on the left one
    at = (lambda s, y, d: V(face - d, y, z1 - s)) if sx > 0 else (lambda s, y, d: V(-face + d, y, z0 + s))
    n = 5
    g.quads([[at(0, .0, -.03), at(bl, .0, -.03)], [at(0, .06, -.03), at(bl, .06, -.03)]], "dark", (.6, .6, .6), flip=True)
    g.quads([[at(0, .06, -.03), at(bl, .06, -.03)], [at(0, .06, 0), at(bl, .06, 0)]], "dark", (.5, .5, .5), flip=True)
    for k in range(n):
        a, b = bl * k / n, bl * (k + 1) / n
        if k == 2:  # the heater behind a brass grille
            g.panel(at, a, b, .06, .385, [], "oak", [(0, 0), (.040, 0), (.044, -.006), (.046, -.05)], field="glow", tints=[OAK, OAK, (.5, .28, .16), (1.0, .36, .12)], strips=["oak", "oak", "oak"])
            for y in (.110, .335):
                g.box(at((a + b) / 2, y, -.002), (.014, .016, b - a - .08), "brass", bevel=.003)
            for q in range(17):
                s = a + .060 + (b - a - .12) * q / 16
                g.tube([at(s, .112, -.012), at(s, .223, -.004), at(s, .333, -.012)], .0052, 4, "brass", cap=False)
        else:
            g.panel(at, a, b, .06, .385, [], "oak", [(0, 0), (.040, 0), (.046, -.008), (.056, -.010), (.088, -.001)], OAK, upright=False)
    # seat frame: a rounded front rail with a brass line
    x = lambda q: sx * q
    prof = [(1.14, .385), (1.005, .385), (.990, .392), (.985, .405), (.985, .432), (.992, .442), (1.01, .445)]
    G = [[V(x(q), y, z0 - .012), V(x(q), y, z1 + .012)] for q, y in prof]
    g.quads(G, "oak", (.92, .86, .82), flip=sx < 0)
    g.quads([[V(x(.9835), y, z0 - .012), V(x(.9835), y, z1 + .012)] for y in (.413, .424)], "gold", flip=sx < 0)
    for z, s in ((z0, -1), (z1, 1)):  # shaped ends
        o = [(W - .02, 0), (W - .02, .60), (1.36, .60), (1.30, .585), (1.265, .54), (1.23, .47), (1.17, .445), (.99, .445), (.985, .385), (1.11, .345), (1.13, .30), (1.12, .05), (1.10, 0)]
        P = [V(x(a), y, z + s * .018) for a, y in o]
        Q = [V(x(a), y, z - s * .012) for a, y in o]
        c = V(x(1.32), .28, z + s * .018)
        cc = V(x(1.32), .28, z - s * .012)
        for k in range(len(o)):
            j = (k + 1) % len(o)
            for T, m, out in ((P, c, s), (Q, cc, -s)):
                q = [T[k], T[j], m]
                if np.cross(q[1] - q[0], q[2] - q[0])[2] * out < 0:
                    q = q[::-1]
                r = [(p[1] / 2, float(row("oak", (abs(p[0]) - .98) / .53))) for p in q]
                g.face(q, r, OAK)
            q = [P[k], P[j], Q[j], Q[k]]
            n_ = np.cross(q[1] - q[0], q[2] - q[0])
            if n_ @ ((P[k] + P[j]) / 2 - c) < 0:
                q = q[::-1]
            g.poly(q, "oak", PALE, along=P[j] - P[k])
    tufted(g, .995, 1.435, z0 + .004, z1 - .004, .445, .112, 2, 11, sx)
    # back rest: upright rolls of leather
    m = 25
    step = (bl - .02) / m
    S = np.linspace(0, 1, 5)
    ys = [(.545, .010), (.575, .042), (.66, .046), (.696, .032), (.710, 0)]
    G, zs, T = [], [], []
    for y, d in ys:
        r = []
        for k in range(m):
            for q in S[:-1] if k < m - 1 else S:
                f = math.sin(q * math.pi) ** .55
                r.append(V(x(W - .012 - d * (.55 + .45 * f) - .008 * f), y, z0 + .01 + (k + q) * step))
        G.append(r)
    T = [[(tuple(np.array([1, 1, 1]) * (.62 if j % 4 in (0, 3) else 1.10)))] * 1 for j in range(m * 4)]
    T = [[T[j][0] for j in range(m * 4)] for _ in ys[:-1]]
    g.quads(G, "leather", flip=sx < 0, tints=T, sub=(1, 2))


def ski(g, base, lean, width, length, tint, tip=.20, thick=.013, flat=False, strip="red"):
    s = np.concatenate([np.linspace(0, .12, 5), [.3, .5, .7, .84], np.linspace(.88, 1, 7)])
    bend = np.where(s > .86, ((s - .86) / .14) ** 2 * tip, 0) + (np.where(s < .12, ((.12 - s) / .12) ** 2 * tip * .5, 0) if flat else 0)
    p = np.array(base) + np.outer(s * length, [0, math.cos(lean[0]), math.sin(lean[0])]) + np.outer(bend, [0, 0, 1])
    p[:, 0] += s * length * math.sin(lean[1])
    w = width * (1 - .16 * np.sin(np.clip(s / .9, 0, 1) * math.pi)) * np.where(s > .93, np.sqrt(np.clip((1.02 - s) / .09, .05, 1)), 1)
    if flat:
        w = width * (1 - .10 * np.sin(s * math.pi)) * np.sqrt(np.clip(np.minimum(s, 1 - s) / .10, .12, 1))
    g.band(p, w, thick, strip, tint, across=(-1, 0, 0), under="steel")
    f = lambda q: np.array([np.interp(q, s, p[:, k]) for k in range(3)])
    return f, w


def curtain(g, t0, side, seed):
    """Heavy wool in folds from the header, gathered by a brass tie. side: which way along the wall it falls."""
    ys = np.linspace(HEAD - .012, SILL + .05, 9)
    n = 22
    g.stay = True
    P = np.zeros((len(ys), n + 1, 3))
    T = []
    for i, y in enumerate(ys):
        k = (HEAD - y) / (HEAD - SILL)
        tie = math.exp(-((k - .62) / .13) ** 2)
        wide = (.27 + .05 * k) * (1 - .62 * tie) - .05 * max(0, k - .7)
        for j in range(n + 1):
            u = j / n
            fold = math.sin(u * math.pi * 9 + seed + .5 * math.sin(k * 3 + u * 5)) * (.020 - .008 * tie) + .005 * math.sin(u * 47 + k * 9)
            P[i, j] = O.at(O.go(t0, side * (u * wide + .02)), y - .012 * math.sin(u * 3) * k, -.05 - fold)
    red, gold = V(.46, .030, .024), (.95, .66, .30)
    for i in range(len(ys) - 1):
        T.append([gold if .88 < (i + .5) / (len(ys) - 1) < .97 else tuple(red * (1.0 + .28 * math.sin((j + .5) / n * math.pi * 9 + seed))) for j in range(n)])
    g.quads(P, "snow", flip=side > 0, tints=T, v=np.linspace(1, 0, len(ys)))
    N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))  # the side towards the pane lies one cloth's thickness behind, square to every fold
    N /= np.linalg.norm(N, axis=2, keepdims=True)
    N *= np.sign(np.sum(N * O.nrm(t0), axis=2, keepdims=True).mean())
    g.quads(P + N * .0035, "snow", flip=side < 0, tints=T, v=np.linspace(1, 0, len(ys)))
    g.stay = False
    m = P[5]
    c = m.mean(0)
    a, nn = unit(m[-1] - m[0]), -O.nrm(t0)
    e = np.arange(16) / 16 * 2 * math.pi
    g.tube(c + nn * .004 + np.outer(np.cos(e), a) * .082 + np.outer(np.sin(e), nn) * .034 + np.outer(np.cos(e), [0, .012, 0]), .0085, 5, "brass", closed=True)


def lamp_wall(g, t):
    n = -O.nrm(t)  # into the room
    p = O.at(t, 1.72, -.016)
    M = facing(n)
    g.lathe([(.040, 0), (.040, .006), (.032, .010), (.030, .016), (.014, .022), (0, .024)], p, 12, "brass", R=M)
    a = [p + n * d + V(0, y, 0) for d, y in ((.01, 0), (.045, -.020), (.080, -.012), (.094, .018), (.095, .045))]
    g.tube(a, [.008, .007, .007, .007, .008], 7, "brass")
    q = p + n * .095 + V(0, .045, 0)
    g.lathe([(0, -.012), (.012, -.010), (.030, .002), (.040, .014), (.041, .020), (.034, .022)], q, 11, "brass")
    g.lathe([(.030, .021), (.043, .045), (.048, .075), (.043, .105), (.047, .128), (.050, .134)], q, 11, "glow", (1, 1, 1))
    g.lathe([(.050, .134), (.044, .126), (.030, .100)], q, 11, "glow", (1, 1, 1))
    g.lathe([(.049, .131), (.052, .134), (.049, .138)], q, 11, "brass")
    return q + V(0, .08, 0)


def build():
    g = Geo()
    # ==== walls: one skin from the floor to the ceiling ============================================================
    g.sweep(O, [(-.030, 0), (-.030, .070), (-.026, .078), (-.016, .084), (-.012, .098), (0, .10)], "oak", 27, 34 + 26, (.55, .46, .42), True)
    g.sweep(O, [(-.0305, .012), (-.0305, .060)], "brass", 27, 60, (.80, .78, .76), True)
    bays = [(k + f, k + f + .5) for k in (0, 1, 2, 16, 17, 18) for f in (0, .5)] + [(3, 6), (6, 9), (10, 13), (13, 16), (19, 22), (22, 25), (28, 31), (31, 34)] + [(9, 9 + 1 / 3), (9 + 1 / 3, 9 + 2 / 3), (9 + 2 / 3, 10)]
    for a, b in bays:
        at, w, cuts = inward(a, b)
        g.panel(at, 0, w, .098, .722, cuts, "oak", [(0, 0), (.044, 0), (.049, -.008), (.055, -.011), (.063, -.011), (.105, -.0005), (.110, -.0005)], OAK, upright=True)
    for a, b in ((25, 26), (27, 28)):
        at, w, _ = inward(a, b)
        g.quads([[at(0, .098, 0), at(w, .098, 0)], [at(0, HEAD, 0), at(w, HEAD, 0)]], "oak", OAK, flip=True)
    g.sweep(O, [(0, .712), (-.010, .716), (-.014, .728), (-.030, .742), (-.050, .752), (-.058, .762), (-.060, .775), (-.057, .788), (-.048, .797), (0, .801)], "oak", 27, 60, WALNUT, True)
    g.sweep(O, [(-.0605, .770), (-.0605, .780)], "gold", 27, 60, inside=True)
    m, rad = OPEN
    for a, b in WINDOWS:
        at, w, cuts = inward(a, b)
        g.opening(at, 0, w, SILL, HEAD, m, rad, cuts, "oak", [
            (.000, .007, "brass", (1, 1, 1), (.1, .3)), (-.010, .008, "brass", (1, 1, 1), (.3, .6)), (-.014, .000, "brass", (.9, .9, .9), (.6, .8)),
            (-.014, -.030, "oak", WALNUT, (.2, .4)), (-.024, -.034, "rubber", (1, 1, 1), (.1, .5)), (-.026, -GLASS, "rubber", (1, 1, 1), (.5, .9))], (.80, .72, .68), cs=4)
    for t in (0, 1, 2, 3, 9, 10, 16, 17, 18, 19):  # slim columns between the panes
        M, p = stand(O, t), O.at(t, (SILL + HEAD) / 2, -.005)
        g.box(p, (.040, HEAD - SILL - .03, .018), "oak", OAK, M, .006, skip="z+ y- y+")
        for y in (SILL + .025, HEAD - .025):
            g.box(O.at(t, y, -.007), (.050, .034, .024), "brass", R=M, bevel=.005, skip="z+")
    # header: red lacquer between gilded beads
    g.sweep(O, [(0, HEAD - .006), (-.012, HEAD - .004), (-.017, HEAD + .003), (-.014, HEAD + .011)], "brass", 0, 34, inside=True)
    g.sweep(O, [(-.014, HEAD + .010), (-.014, HEAD + .072)], "red", 0, 34, inside=True)
    g.sweep(O, [(-.0148, HEAD + .020), (-.0148, HEAD + .024)], "gold", 0, 34, inside=True)
    g.sweep(O, [(-.0148, HEAD + .060), (-.0148, HEAD + .064)], "gold", 0, 34, inside=True)
    g.sweep(O, [(-.014, HEAD + .071), (-.026, HEAD + .076), (-.032, HEAD + .086), (-.028, HEAD + .096), (-.016, HEAD + .100)], "brass", 0, 34, inside=True)
    cove = [(-.012 - .44 * (1 - math.cos(a)), HEAD + .10 + (TOP - HEAD - .10) * math.sin(a)) for a in np.linspace(0, math.pi / 2, 8)]
    g.sweep(O, cove, "cream", 0, 34, (1.02, 1.0, .98), True)
    for t in (0, 1, 2, 3, 16, 17, 18, 19):  # ribs grow out of the columns
        M = stand(O, t)
        n, x = O.nrm(t), M[:, 0]
        path = [O.at(t, y, q) - n * .012 for q, y in cove[:-1]] + [O.at(t, TOP - .014, -.46)]
        g.band(path, .050, .024, "oak", (.90, .84, .80), across=x)
        g.band([p - (n * math.cos(k / 7 * math.pi / 2) + V(0, math.sin(k / 7 * math.pi / 2), 0)) * .0126 for k, p in enumerate(path)], .012, .002, "gold", across=x)
    # ---- ceiling: tongue and groove between beams -------------------------------------------------------------------
    cw, cl = W - .45, L - .45
    nb = 14
    for k in range(nb):
        x0, x1 = -cw - .01 + (2 * cw + .02) * k / nb, -cw - .01 + (2 * cw + .02) * (k + 1) / nb
        t = 1.18 + .12 * math.sin(k * 2.7)
        e, y = .006, TOP - .012
        G = [[V(q, h, -cl - .01), V(q, h, cl + .01)] for q, h in ((x0, y + .008), (x0 + e, y), (x1 - e, y), (x1, y + .008))]
        g.quads(G, "pine", (t, t * .95, t * .88), u=[k * .77, k * .77 + 2 * cl], sub=(k % 2, 2), flip=True)
    frame = [(-cw, -cl), (cw, -cl), (cw, cl), (-cw, cl)]
    for k in range(4):  # a moulded frame round it
        (xa, za), (xb, zb) = frame[k], frame[(k + 1) % 4]
        a, b = V(xa, 0, za), V(xb, 0, zb)
        d = unit(b - a)
        n = -V((xa + xb) / 2, 0, (za + zb) / 2)
        n = unit(n - d * (n @ d))
        G = []
        for q, h in ((-.05, TOP - .002), (-.045, TOP - .022), (-.01, TOP - .030), (.028, TOP - .030), (.040, TOP - .024), (.050, TOP - .011)):
            G.append([a + n * q + d * q + V(0, h, 0), b + n * q - d * q + V(0, h, 0)])
        g.quads(G, "oak", (.86, .78, .74), flip=False)
    for zz in (-(L - R) / 3, (L - R) / 3):
        g.box((0, TOP - .022, zz), (2 * cw + .02, .030, .07), "oak", (.90, .84, .80), bevel=.008, skip="y+ x- x+")
    # ---- floor: boards with a chamfer, a steel mat with wet snow, a brass sill ------------------------------------------
    nb = 24
    rng = np.random.default_rng(7)
    mat = (-.80, .80, -2.235, -1.70)
    for k in range(nb):
        x0, x1 = -W + 2 * W * k / nb, -W + 2 * W * (k + 1) / nb
        zs = [L + .02 - (R - math.sqrt(max(R * R - max(abs(x) - (W - R), 0) ** 2, 0))) for x in (x0, x1)]
        t = .60 + .16 * rng.random()
        worn = 1.12 if abs(x0 + x1) < 1.2 else .90
        c = (t * worn, t * worn * .90, t * worn * .82)
        e = .0035
        under = x0 > mat[0] - .01 and x1 < mat[1] + .01
        a, b = (-mat[3] * -1 if under else -zs[0]), (-mat[3] * -1 if under else -zs[1])
        split = rng.uniform(-.9, .9)
        for za, zb, zc, zd in ((a, b, split - .002, split - .002), (split + .002, split + .002, zs[0], zs[1])):
            u0 = rng.random() * 2
            tt = tuple(np.array(c) * rng.uniform(.92, 1.08))
            G = [[V(x0, -.006, za), V(x0, -.006, zc)], [V(x0 + e, 0, za), V(x0 + e, 0, zc)], [V(x1 - e, 0, zb), V(x1 - e, 0, zd)], [V(x1, -.006, zb), V(x1, -.006, zd)]]
            g.quads(G, "pine", tt, u=[u0, u0 + abs(zc - za)], sub=(int(rng.integers(2)), 2), flip=False)
    g.poly([V(-W, -.007, -L), V(-W, -.007, L), V(W, -.007, L), V(W, -.007, -L)], "dark", (.35, .30, .28))
    rows = 4
    for k in range(rows):
        za, zb = mat[2] + .012 + (mat[3] - mat[2] - .024) * k / rows, mat[2] + .012 + (mat[3] - mat[2] - .024) * (k + 1) / rows
        g.quads([[V(mat[0] + .012, .002, za), V(mat[1] - .012, .002, za)], [V(mat[0] + .012, .002, zb), V(mat[1] - .012, .002, zb)]], "grate", u=[k * .7, k * .7 + 1.576], v=[0, 1], flip=True)
    for c, s in (((0, .001, mat[3]), (1.62, .014, .022)), ((0, .001, mat[2]), (1.62, .014, .022)), ((mat[0], .001, (mat[2] + mat[3]) / 2), (.022, .014, .535)), ((mat[1], .001, (mat[2] + mat[3]) / 2), (.022, .014, .535))):
        g.box(c, s, "brass", (.9, .88, .86), bevel=.004, skip="y-")
    G = [[V(-DOOR, y, z), V(DOOR, y, z)] for z, y in ((-L + .010, -.004), (-L + .004, .006), (-L - .030, .008), (-L - .045, .004), (-L - .046, -.02))]
    g.quads(G, "steel", (.9, .9, .92), flip=False)
    for k in range(5):
        z = -L - .002 - k * .006
        g.quads([[V(-DOOR, .0088, z), V(DOOR, .0088, z)], [V(-DOOR, .0088, z - .003), V(DOOR, .0088, z - .003)]], "rubber", flip=False)
    # ---- the door's frame -----------------------------------------------------------------------------------------------
    for sx in (-1, 1):
        g.box((sx * (DOOR + .030), 1.04, -L + .004), (.064, 2.08, .040), "oak", WALNUT, bevel=.008, skip="y- y+")
        g.quads([[V(sx * DOOR, 0, -L - .045), V(sx * DOOR, 0, -L + .01)], [V(sx * DOOR, HEAD, -L - .045), V(sx * DOOR, HEAD, -L + .01)]], "steel", (.8, .8, .82), flip=sx < 0)
        g.box((sx * (DOOR - .004), 1.04, -L - .020), (.016, 2.08, .018), "rubber", bevel=.005, skip="y- y+")
        g.tube([(sx * .915, .92, -L + .024), (sx * .915, .94, -L + .070), (sx * .915, 1.38, -L + .070), (sx * .915, 1.40, -L + .024)], .012, 8, "brass", cap=False)
        for y in (.92, 1.40):
            g.lathe([(.024, 0), (.024, .006), (.015, .012)], (sx * .915, y, -L + .024), 10, "brass", R=rot("x", 90))
    g.quads([[V(-DOOR, HEAD, -L - .045), V(DOOR, HEAD, -L - .045)], [V(-DOOR, HEAD, -L + .014), V(DOOR, HEAD, -L + .014)]], "steel", (.8, .8, .82), flip=False)
    # the enamel plate over it; its words are set in Unity
    g.box((0, 2.235, -L + .075), (.86, .17, .018), "red", bevel=.004, skip="z-")
    for y in (2.318, 2.152):
        g.box((0, y, -L + .080), (.872, .010, .022), "brass", bevel=.003, skip="z-")
    for x in (-.431, .431):
        g.box((x, 2.235, -L + .080), (.010, .176, .022), "brass", bevel=.003, skip="z-")
        g.box((x * .8, 2.235, -L + .04), (.03, .05, .07), "brass", bevel=.004)
    # ==== benches ==============================================================================================================
    for sx in (-1, 1):
        bench(g, sx)
    # ==== rails and straps =====================================================================================================
    for sx in (-1, 1):
        x, y = sx * .66, 2.30
        g.tube([(x, y, -1.47), (x, y, 1.37)], .0165, 10, "brass")
        for zz in (-1.45, -.05, 1.35):
            g.tube([(x, y, zz), (x, TOP - .02, zz)], .0105, 8, "brass", cap=False)
            g.lathe([(.036, .010), (.036, .017), (.026, .022), (.014, .040)], (x, TOP, zz), 14, "brass", R=DOWN)
            g.lathe([(.017, -.022), (.023, -.018), (.026, 0), (.023, .018), (.017, .022)], (x, y, zz), 12, "brass", R=rot("x", 90))
        for zz in (-1.47, 1.37):
            g.lathe([(0, -.024), (.016, -.018), (.023, 0), (.016, .018), (0, .024)], (x, y, zz), 10, "brass", R=rot("x", 90))
        for k in range(5):
            zz = -1.15 + k * .56 + (.1 if k > 2 else 0)
            a = np.linspace(-.5 * math.pi, 1.5 * math.pi, 7)
            for swing, r in ((.10, .0225),):  # a leather sleeve round the rail
                g.swing = swing
                G = [[V(x + math.cos(q) * r, y + math.sin(q) * r, zz + d) for q in a] for d in (-.020, .020)]
                g.quads(G, "leather", (.8, .8, .8), flip=True)
            for w0, w1, y0, y1 in ((.30, .60, .020, .070), (.60, .90, .070, .122)):
                g.swing = (w0 + w1) / 2
                g.box((x, y - (y0 + y1) / 2, zz), (.010, y1 - y0, .032), "leather", (.9, .9, .9), bevel=0, skip="y- y+")
            g.swing = .6
            g.box((x, y - .046, zz), (.018, .026, .038), "brass", bevel=.004)
            g.swing = 1.0
            e = np.arange(14) / 14 * 2 * math.pi
            g.tube(np.stack([np.full(14, x), y - .186 + np.cos(e) * .064, zz + np.sin(e) * .066], 1), .0098, 5, "oak", (.72, .58, .50), closed=True)
            g.box((x, y - .122, zz), (.026, .022, .034), "leather", (.9, .9, .9), bevel=.004, skip="y+")
            g.swing = 0.0
    # ==== lamps ================================================================================================================
    for zz in (-.75, .75):
        g.lathe([(.190, .012), (.194, .020), (.188, .030), (.172, .034), (.168, .046), (.176, .052), (.172, .060), (.158, .062)], (0, TOP, zz), 22, "brass", R=DOWN)
        g.lathe([(.160, .054), (.158, .075), (.140, .100), (.108, .122), (.066, .136), (.022, .140)], (0, TOP, zz), 20, "glow", R=DOWN)
        g.lathe([(.024, .136), (.024, .142), (.012, .150), (.013, .158), (0, .164)], (0, TOP, zz), 10, "brass", R=DOWN)
        for k in range(3):
            q = k * 2 * math.pi / 3 + .4
            p = [(r * math.cos(q), TOP - h, zz + r * math.sin(q)) for r, h in ((.166, .058), (.147, .102), (.112, .127), (.068, .141), (.020, .146))]
            g.tube(p, .0042, 4, "brass", cap=False)
    lamps = [tuple(lamp_wall(g, t)) for t in (1, 2, 17, 18)]
    # ==== the board that shows the way =========================================================================================
    Rb = np.array([[1, 0, 0], [0, math.cos(math.radians(11)), math.sin(math.radians(11))], [0, -math.sin(math.radians(11)), math.cos(math.radians(11))]])
    BC = V(0, 2.26, 1.86)
    B = lambda x, y, z: BC + Rb @ V(x, y, z)
    g.box(BC, (1.72, .46, .034), "dark", (.62, .66, .80), Rb, .003, skip="x- x+ y- y+")
    for sy in (-1, 1):
        g.box(B(0, sy * .236, -.004), (1.80, .040, .052), "oak", WALNUT, Rb, .009)
        g.box(B(0, sy * .2125, -.021), (1.71, .007, .008), "gold", (1, 1, 1), Rb, .002, skip="z+")
    for s in (-1, 1):
        g.box(B(s * .878, 0, -.004), (.040, .440, .052), "oak", WALNUT, Rb, .009, skip="y- y+")
        g.box(B(s * .8555, 0, -.021), (.007, .42, .008), "gold", (1, 1, 1), Rb, .002, skip="z+")
        for sy in (-1, 1):  # brass corners
            g.box(B(s * .868, sy * .226, -.004), (.074, .074, .058), "brass", (1, 1, 1), Rb, .010)
        top = B(s * .70, .25, -.004)
        g.tube([top, (s * .70, TOP - .02, top[2])], .009, 8, "brass", cap=False)
        g.lathe([(.030, .010), (.030, .016), (.012, .030)], (s * .70, TOP, top[2]), 12, "brass", R=DOWN)
        g.lathe([(.016, 0), (.016, .012), (.009, .018)], B(s * .70, .256, -.004), 10, "brass")
    # ==== a framed piste map under the front window ============================================================================
    z = L - .012
    bl, br, tr, tl = V(-.235, .235, z - .016), V(.235, .235, z - .016), V(.235, .562, z - .016), V(-.235, .562, z - .016)
    g.decal("map", bl, br, tr, tl)
    for c, s in (((0, .575, z - .012), (.522, .028, .030)), ((0, .222, z - .012), (.522, .028, .030)), ((-.247, .3985, z - .012), (.028, .325, .030)), ((.247, .3985, z - .012), (.028, .325, .030))):
        g.box(c, s, "brass", (1, 1, 1), bevel=.007, skip="z+")
    # ==== skis, poles and a board in the rack ==================================================================================
    for i, x in enumerate((1.105, 1.215)):
        f, _ = ski(g, (x, .012, -1.50 - .02 * i), (-.17, .02), .092, 1.72, ((1, 1, 1), (.95, .95, .95))[i])
        Rk = rot("x", -9.7)
        for q, s, h, st, ti in ((.40, (.060, .20, .012), .012, "steel", STEEL_DARK), (.445, (.066, .055, .040), .034, "dark", (.8, .8, .9)), (.475, (.048, .030, .024), .052, "red", (1, 1, 1)), (.345, (.062, .085, .046), .036, "dark", (.8, .8, .9)), (.325, (.034, .070, .020), .066, "steel", (1, 1, 1))):
            g.box(f(q) + V(0, .01, h), s, st, ti, Rk, .006)
        g.box(f(.62) + V(0, 0, .0085), (.060, .30, .002), "gold", (1, 1, 1), Rk, 0, skip="z-")
        g.box(f(.78) + V(0, 0, .0085), (.060, .05, .002), "cream", (1, 1, 1), Rk, 0, skip="z-")
    f, _ = ski(g, (-1.15, .012, -1.48), (-.19, -.02), .27, 1.54, (.95, .95, 1.1), .16, .014, True, "dark")
    Rk = rot("x", -10.9)
    c, up = f(.50) + V(0, 0, .0105), unit(f(.6) - f(.4))
    r_ = V(-1, 0, 0)
    g.disc("crest", c, r_, up, .108, 20)
    for q in (.33, .67):  # bindings: plate, high back, two straps
        p = f(q)
        g.lathe([(.070, .0), (.070, .010), (.055, .014), (0, .015)], p + V(0, 0, .008), 14, "steel", STEEL_DARK, R=rot("x", 90 - 10.9))
        for s, h, st, ti in (((.235, .110, .012), .026, "dark", (.9, .9, 1.0)),):
            g.box(p + V(0, 0, h), s, st, ti, Rk, .005)
        a = np.linspace(-.5, .5, 9)
        for dy, r in ((-.030, .085), (.034, .070)):
            pts = [p + Rk @ V(math.sin(b * math.pi) * .066 + .03 * (dy > 0), dy, .030 + math.cos(b * math.pi) * r) for b in a]
            g.band(pts, .036, .008, "dark", (.8, .8, .9), across=(0, 1, 0))
        g.box(p + Rk @ V(-.10, 0, .10), (.014, .10, .15), "dark", (.9, .9, 1.0), Rk, .006)
    for x in (.97, 1.33):  # poles
        a, b = V(x, .02, -1.60), V(x + .02, 1.16, -1.81)
        g.tube([a, b], [.006, .0085], 7, "steel", (.95, .95, 1.0), cap=False)
        d = unit(b - a)
        g.lathe([(.006, .0), (.044, .004), (.046, .009), (.012, .020)], a + d * .075, 12, "dark", (.8, .8, .9))
        g.tube([b - d * .02, b + d * .03, b + d * .11, b + d * .135], [.012, .015, .0165, .012], 8, "rubber", (2, 2, 2))
        e = np.arange(10) / 10 * 2 * math.pi
        g.tube(np.stack([b[0] + np.cos(e) * .020, b[1] + .06 + np.sin(e) * .072 - .03, b[2] + .024 + np.cos(e) * .010], 1), .004, 4, "red", closed=True)
    for sx in (-1, 1):  # a brass rail with leather keeps them standing
        p = [(sx * .93, .98, -1.70), (sx * 1.16, .98, -1.665), (sx * 1.44, .98, -1.585)]
        g.tube(p, .0115, 8, "brass")
        g.lathe([(.022, 0), (.022, .006), (.012, .012)], V(sx * 1.455, .98, -1.58), 10, "brass", R=rot("z", 90 * sx))
        g.tube([(sx * .93, .98, -1.70), (sx * .93, .06, -1.70), (sx * .93, .0, -1.70)], [.0115, .0115, .013], 8, "brass", cap=False)
        g.lathe([(.034, 0), (.034, .006), (.014, .014)], (sx * .93, 0, -1.70), 12, "brass")
        g.lathe([(0, -.018), (.013, -.013), (.018, 0), (.013, .013), (0, .018)], (sx * .93, .985, -1.70), 10, "brass")
        g.box((sx * 1.16, .012, -1.50), (.50, .024, .11), "oak", WALNUT, bevel=.006, skip="y-")
    # ==== curtains =============================================================================================================
    curtain(g, 3, 1, 1.0)
    curtain(g, 16, -1, 2.0)
    curtain(g, 0, -1, 2.3)
    curtain(g, 19, 1, 3.3)
    # ==== things people left ===================================================================================================
    for i in range(3):  # a folded plaid
        w_, d_, h_ = .37 - i * .010, .33 - i * .008, .036
        Ry = rot("y", 5 + i * 2.5)
        c = V(1.215, .572 + i * h_, -.80)
        u = np.linspace(-1, 1, 9)
        G = []
        for q, hh in ((-1, .1), (-1.012, .35), (-1, .75), (-.95, .97), (-.5, 1.03), (0, 1.0), (.5, 1.03), (.95, .97), (1, .75), (1.012, .35), (1, .1)):
            G.append([c + Ry @ V(q * w_ / 2, h_ * hh, v * d_ / 2 * (1 - .012 * (abs(q) > .9))) for v in u])
        g.quads(G, "wool", ((1.1, 1.1, 1.1), (1.0, 1.0, 1.0), (1.15, 1.15, 1.15))[i], flip=False)
        for s in (-1, 1):
            r = [c + Ry @ V(q * w_ / 2, h_ * hh, s * d_ / 2) for q, hh in ((-1, .1), (-1, .75), (-.95, .97), (.95, .97), (1, .75), (1, .1))]
            g.poly(r if s < 0 else r[::-1], "wool")
    c = V(-1.18, .553, .42)  # a flask with its cup
    g.lathe([(0, 0), (.036, 0), (.040, .004), (.041, .012)], c, 18, "steel")
    g.lathe([(.041, .012), (.0415, .02), (.0415, .165), (.040, .172)], c, 18, "red")
    g.lathe([(.0425, .040), (.0425, .046)], c, 18, "gold")
    g.lathe([(.040, .171), (.041, .176), (.036, .196), (.032, .200), (.034, .204), (.035, .250), (.033, .258), (.026, .262), (0, .262)], c, 18, "steel")
    e = np.linspace(-1.2, 1.2, 8)
    g.tube([c + V(-.012, .098 + math.sin(q) * .058, .040 + math.cos(q) * .036) for q in e], .0055, 6, "dark", cap=False)
    c2 = V(-1.10, .553, .54)
    g.lathe([(0, 0), (.026, 0), (.028, .003), (.034, .058), (.035, .060), (.032, .058), (.027, .010), (0, .010)], c2, 16, "steel")
    # a helmet with goggles
    hc = V(-1.22, .560, 1.02)
    Rh = rot("y", -128)
    HS = 24
    P = []
    for k, (r, y) in enumerate(((.112, .004), (.122, .0), (.128, .012), (.131, .050), (.126, .095), (.111, .133), (.084, .162), (.046, .180), (0, .186))):
        ringp = []
        for j in range(HS + 1):
            q = 2 * math.pi * j / HS
            f = max(math.cos(q), 0)
            ringp.append(hc + Rh @ V(math.sin(q) * r * .95, y + (.045 * f ** 3 if k < 3 else 0) + (.020 * f ** 3 if k == 3 else 0), math.cos(q) * r * 1.10))
        P.append(ringp)
    g.quads(P, "cream", (1.12, 1.12, 1.14), flip=False)
    for q in (-28, 0, 28):  # vents
        d = Rh @ rot("y", q) @ V(0, 0, 1)
        g.box(hc + d * .088 + V(0, .150, 0), (.018, .010, .050), "rubber", R=Rh @ rot("y", q) @ rot("x", 40), bevel=.003)
    a = np.linspace(-1.05, 1.05, 13)
    arc = lambda r, y, k=1.10: [hc + Rh @ V(math.sin(q) * r * .97, y - .008 * math.cos(q * 2), math.cos(q) * r * k) for q in a]
    g.band(arc(.142, .082), .074, .020, "dark", (.7, .7, .8), across=(0, 1, 0))
    g.band(arc(.1535, .082), [.030, .046, .054, .056, .056, .052, .046, .052, .056, .056, .054, .046, .030], .006, "brass", (1.2, .78, .42), across=(0, 1, 0))
    b = np.linspace(1.05, 2 * math.pi - 1.05, 15)
    g.band([hc + Rh @ V(math.sin(q) * .1325 * .96, .078, math.cos(q) * .1325 * 1.10) for q in b], .036, .004, "red", across=(0, 1, 0))
    # a sheepskin over the seat
    nu, nv = 20, 15
    S = np.zeros((nv + 1, nu + 1, 3))
    q = np.random.default_rng(31)
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, w = i / nu * 2 - 1, j / nv * 2 - 1
            k = 1 + .07 * math.sin(math.atan2(w, u) * 7) + .04 * math.sin(math.atan2(w, u) * 13 + 1)
            sq = 1 - .16 * (abs(u) * abs(w)) ** 1.5
            x = -1.205 + w * .235 * sq * k
            y = .574 + .024 * (1 - max(abs(u), abs(w)) ** 6) + .012 * math.sin(i * 1.3 + j * .7) * math.sin(j * 1.5 - i * .4) * (1 - max(abs(u), abs(w)) ** 8)
            if x > -.99:
                y -= min((x + .99) * 2.6, .13)
                x = -.975 + (x + .99) * .25
            S[j, i] = (x, y, -.62 + u * .37 * sq * k)
    T = [[tuple(V(1.05, .99, .88) * .93 * q.uniform(.97, 1.02) * (.90 if i in (0, nu - 1) or j in (0, nv - 1) else 1)) for i in range(nu)] for j in range(nv)]
    g.quads(S, "snow", flip=False, tints=T, u=np.linspace(0, 2.2, nu + 1), v=[abs((k / 5 + 1) % 2 - 1) for k in range(nv + 1)])
    # a brass bell by the door, its cord with a red tassel
    c = V(-.52, 2.20, -1.98)
    g.tube([(c[0], TOP - .02, c[2]), (c[0], c[1] + .11, c[2])], .006, 6, "brass", cap=False)
    g.lathe([(.030, .010), (.030, .016), (.010, .030)], (c[0], TOP, c[2]), 12, "brass", R=DOWN)
    g.lathe([(.052, .002), (.066, 0), (.067, .006), (.054, .022), (.044, .050), (.040, .078), (.030, .096), (.012, .104), (.010, .115), (0, .118)], c, 18, "brass")
    g.lathe([(.050, .020), (.052, .002)][::-1], c, 18, "brass", (.4, .36, .3))
    g.swing = .5
    g.tube([c + V(0, .06, 0), c + V(0, -.03, 0), c + V(0, -.20, 0)], .0035, 5, "wool", (1.3, .5, .4), cap=False)
    g.lathe([(0, -.075), (.012, -.072), (.010, -.03), (.007, -.015), (.012, -.006), (.007, .006), (0, .010)], c + V(0, -.20, 0), 8, "snow", (.62, .05, .04))
    g.swing = 0.0
    # snow walked in, and snow that has settled outside on the panes' lower edge
    for k, (x, zz, rx, rz, h) in enumerate(((-.46, -2.06, .22, .085, .030), (.34, -2.02, .27, .10, .034), (.02, -1.82, .12, .055, .018), (-.27, -1.52, .085, .050, .014), (.22, -1.25, .062, .040, .011), (-.12, -.98, .045, .030, .008), (.66, -1.86, .09, .06, .02))):
        blob(g, (x, 0, zz), rx, rz, h, k + 1, (1, 1, 1), 14)
    sr = np.random.default_rng(12)
    for a, b in WINDOWS:
        at, w, cuts = inward(a, b)
        xs = sorted({m[0] + .02, *cuts, w - m[0] - .02, *np.linspace(m[0] + .02, w - m[0] - .02, max(3, int(w / .085)))})
        q = sr.random(3) * 6
        hs = [(.050 + .018 * math.sin(x * 5.1 + q[0]) + .010 * math.sin(x * 12.7 + q[1]) + .5 * max(0, .10 - min(x - m[0], w - m[0] - x)) ** 1.3 * 6 * .4) for x in xs]
        base = SILL + m[1] + .020
        G = [[at(x, base + h * f, -GLASS - d) for x, h in zip(xs, hs)] for f, d in ((0, .004), (.9, .004), (1.0, .014), (.75, .030), (.0, .044))]
        g.quads(G, "snow", flip=True)
    return g, lamps


def mist():
    """A skin just outside the panes and the doors, seen from inside. UV: metres round the car, height."""
    F, U = [], []
    def wall(P, us, y0, y1):
        for (p, q), (a, b) in zip(zip(P, P[1:]), zip(us, us[1:])):
            F.append([V(q[0], y0, q[1]), V(q[0], y1, q[1]), V(p[0], y1, p[1]), V(p[0], y0, p[1])])
            U.append([(b, y0), (b, y1), (a, y1), (a, y0)])
    ts = O.cuts(27, 60)
    P = [O.at(t, 0, GLASS + .010)[[0, 2]] for t in ts]
    m = [O.metres(t) for t in ts]
    wall(P, m, SILL + .01, HEAD - .01)
    z = -2.432
    D = [(-.905, z), (0, z), (.905, z)]  # only this wall: returns at its ends would show from outside as white slivers
    u = [m[-1] + q for q in np.concatenate([[0], np.cumsum([math.dist(D[k], D[k + 1]) for k in range(2)])])]
    wall(D, u, -.01, 2.125)
    return F, U


def frost():
    """The panes' rime: fades from the rim inwards. UV: metres along, 0 rim to 1 clear."""
    F, U = [], []
    m, rad = OPEN
    for a, b in WINDOWS:
        at, w, cuts = inward(a, b)
        xs = [m[0] + .02] + [c for c in cuts if m[0] + .04 < c < w - m[0] - .04] + [w - m[0] - .02]
        for lo, hi in ((SILL + m[1] + .02, SILL + .50), (HEAD - m[2] - .02, HEAD - .34)):
            for x0, x1 in zip(xs, xs[1:]):
                q, u = [at(x0, lo, -GLASS + .004), at(x1, lo, -GLASS + .004), at(x1, hi, -GLASS + .004), at(x0, hi, -GLASS + .004)], [(O.metres(b) - x0, 0), (O.metres(b) - x1, 0), (O.metres(b) - x1, 1), (O.metres(b) - x0, 1)]
                F.append(q)
                U.append(u)
    return F, U
