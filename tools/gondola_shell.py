"""Outside of the cable car: body, roof with its snow, hanger, sliding doors, the far version, and the platform with its sign."""
import math
import numpy as np
from gondola_kit import Geo, Outline, V, facing, rot, row, unit
from gondola_room import BL, BR, DOWN, FL, FR, FRONT, GLASS, HEAD, OAK, OPEN, SILL, STEEL_DARK, WALNUT, WINDOWS, blob, outward, stand
S = Outline(1.62, 2.37, 2.345, .67, .67, .645)
DZ, DT, DW = -2.385, .0225, .885  # the leaf: middle, half thickness, width
NAVY = (.62, .70, .95)


def bays():
    return [(0, 1), (1, 2), (2, 3), (3, 6), (6, 9), (9, 10), (10, 13), (13, 16), (16, 17), (17, 18), (18, 19), (19, 22), (22, 25), (28, 31), (31, 34)]


# ---- roof: rings that shrink towards a ridge -----------------------------------------------------------------------------
def roof_y(f):
    return 2.405 + .345 * (1 - f ** 3) ** .62


def roof_at(o, t, f, up=0.0):
    p = o.at(t, 0, .028)
    return V(p[0] * f, roof_y(f) + up, p[2] * (.35 + .65 * f))


def roof(g, o, fs, seams=True):
    ts = list(range(o.N + 1))
    g.quads([[roof_at(o, t, f) for t in ts] for f in fs], "steel", (.62, .64, .70), u=[o.metres(t) for t in ts], flip=True)
    if not seams:
        return
    for t in (.0, .5, 1, 1.5, 2, 2.5, 3, 5, 7, 9, 10, 12, 14, 16, 16.5, 17, 17.5, 18, 18.5, 19, 21, 23, 25, 28, 30, 32):
        p = [roof_at(o, t, f, .010) for f in (1.0, .96, .88, .76, .62)]
        d = unit(V(*(o.at(t, 0) - o.at(t, 0, 1))))
        g.band(p, .013, .026, "steel", (.80, .82, .88), across=np.cross([0, 1, 0], d))


def snowcap(g, o, seed, cols=60, edge=.86, high=.105):
    r = np.random.default_rng(seed)
    q = r.random(9)
    wave = lambda t, k, a: a * math.sin(t / o.N * 2 * math.pi * k + q[k % 9] * 7)
    G = []
    for k, (df, h) in enumerate(((.012, -.012), (.030, .25), (.022, .62), (-.03, .92), (-.13, 1.0), (-.32, 1.02), (-.60, 1.0), (-edge, .94))):
        R_ = []
        for j in range(cols + 1):
            t = j / cols * o.N
            e = edge + wave(t, 3, .030) + wave(t, 7, .024) + wave(t, 13, .012)
            f = max(e + df * (1 if k < 4 else e / edge), 0)
            lump = 1 + .20 * math.sin(t * 1.7 + k * 1.3) * (k in (3, 4, 5)) + .10 * math.sin(t * 3.1 - k)
            R_.append(roof_at(o, t % o.N, f, high * h * lump))
        G.append(R_)
    m = np.mean(G[-1], 0)[1]
    for p in G[-1]:
        p[1] = m
    G = np.array(G)
    v = [0, .15, .3, .5, .9, .2, .85, .3]
    f = [np.linalg.norm(r_[:, [0, 2]], axis=1).mean() for r_ in G]
    for k in range(len(G) - 1):  # each ring at its own true length, so that the grain does not bunch up towards the middle
        for j in range(cols):
            q, w = [G[k, j], G[k + 1, j], G[k + 1, j + 1], G[k, j + 1]], [(j / cols * f[a] * 3.1 , float(row("snow", v[a]))) for a in (k, k + 1)]
            u2 = [((j + 1) / cols * f[a] * 3.1, float(row("snow", v[a]))) for a in (k, k + 1)]
            g.face(q, [w[0], w[1], u2[1], u2[0]])


def icicles(g, o, y, seed, n=28):
    r = np.random.default_rng(seed)
    for k in range(n):
        t = r.uniform(0, 25) if k % 5 else r.uniform(28, 34)
        l, w = r.uniform(.03, .15) * (1.4 if r.random() > .8 else 1), r.uniform(.006, .011)
        p = o.at(t, y, .030)
        a = np.arange(5) / 5 * 2 * math.pi
        top = [p + V(math.cos(q) * w, 0, math.sin(q) * w) for q in a]
        tip = p - V(0, l, 0)
        for i in range(5):
            q = [top[(i + 1) % 5], top[i], tip]
            if np.cross(q[1] - q[0], q[2] - q[0]) @ (q[0] - p) < 0:
                q = q[::-1]
            g.face(q, [(.3, float(row("snow", .5)))] * 3, (.86, .95, 1.08))


def wheel(g, c, r, wide=.05, sides=12, tint=STEEL_DARK):
    """A grooved pulley on an axle along x."""
    M = rot("z", -90)
    h = wide / 2
    g.lathe([(0, -h - .012), (.024, -h - .012), (.026, -h), (r * .60, -h + .004), (r, -h), (r - .016, -.004), (r - .016, .004), (r, h), (r * .60, h - .004), (.026, h), (.024, h + .012), (0, h + .012)], c, sides, "steel", tint, R=M)


def bolt(g, p, n, r=.011, tint=(.9, .9, .92)):
    g.lathe([(r, 0), (r, r * .7), (0, r * .75)], p, 6, "steel", tint, R=facing(n))


def beam(g, a, b, w, h, strip, tint, bevel=.006, up=(1, 0, 0)):
    a, b = np.asarray(a, float), np.asarray(b, float)
    f = unit(b - a)
    r = unit(np.cross(up, f))
    g.box((a + b) / 2, (w, h, np.linalg.norm(b - a)), strip, tint, np.stack([np.asarray(up, float), np.cross(f, np.asarray(up, float)), f], 1), bevel)


def hanger(g):
    """Two legs, a pivot, a rocker with four pulleys. The rope lies in their grooves at y 4.38."""
    y0 = roof_y(0) - .02
    g.box((0, y0 + .03, 0), (.46, .07, 1.42), "dark", (.9, .9, 1), bevel=.010, skip="y-")
    g.box((0, y0 + .075, 0), (.30, .03, 1.30), "steel", STEEL_DARK, bevel=.006, skip="y-")
    for z in (-.60, -.38, .38, .60):
        for x in (-.105, .105):
            bolt(g, V(x, y0 + .09, z), (0, 1, 0), .016)
    red = (1, 1, 1)
    for s in (-1, 1):
        for x in (-.062, .062):  # each leg is a pair of plates
            beam(g, (x, y0 + .08, s * .50), (x, 4.06, s * .055), .018, .105, "red", red, .004)
        for f in (.12, .40, .66):
            c = V(0, y0 + .08 + (4.06 - y0 - .08) * f, s * (.50 - .445 * f))
            g.tube([c - V(.078, 0, 0), c + V(.078, 0, 0)], .017, 8, "steel", STEEL_DARK)
        g.box((0, y0 + .12, s * .50), (.20, .09, .16), "steel", STEEL_DARK, bevel=.010, skip="y-")
        for x in (-.10, .10):
            bolt(g, V(x, y0 + .13, s * .50), (x, 0, 0), .016)
    c = V(0, y0 + .08 + (4.06 - y0 - .08) * .40, 0)
    g.box(c, (.030, .07, .62), "red", red, bevel=.008)
    g.lathe([(0, -.115), (.040, -.112), (.044, -.10), (.070, -.09), (.070, .09), (.044, .10), (.040, .112), (0, .115)], (0, 4.07, 0), 16, "steel", STEEL_DARK, R=rot("z", -90))
    for x in (-.048, .048):  # the rocker's cheeks
        o = [(-.74, 4.40), (-.74, 4.50), (-.66, 4.57), (.66, 4.57), (.74, 4.50), (.74, 4.40), (.60, 4.36), (.16, 4.20), (.10, 3.99), (-.10, 3.99), (-.16, 4.20), (-.60, 4.36)]
        sx = np.sign(x)
        for d in (0, 1):
            xx = x + sx * (.006 if d else -.006)
            face = sx if d else -sx
            for q in ([0, 1, 2, 3, 4, 5, 6, 11], [11, 6, 7, 10], [10, 7, 8, 9]):
                p = [V(xx, o[k][1], o[k][0]) for k in q]
                n = np.cross(p[1] - p[0], p[2] - p[0])[0]
                g.poly(p if n * face > 0 else p[::-1], "red", red, along=(0, 0, 1))
        m = V(x, 4.35, 0)
        for k in range(12):
            a, b = o[k], o[(k + 1) % 12]
            q = [V(x - .006, a[1], a[0]), V(x + .006, a[1], a[0]), V(x + .006, b[1], b[0]), V(x - .006, b[1], b[0])]
            out = np.cross(V(0, b[1] - a[1], b[0] - a[0]), V(1, 0, 0))
            n = np.cross(q[1] - q[0], q[2] - q[0])
            g.poly(q if n @ out * (1 if out @ (q[0] - m) > 0 or k in (6, 8, 9, 11) else -1) > 0 else q[::-1], "red", red)
    for z in (-.62, -.22, .22, .62):
        wheel(g, V(0, 4.475, z), .100, .060)
        for x in (-.056, .056):
            bolt(g, V(x, 4.475, z), (x, 0, 0), .020)
    g.box((0, 4.585, 0), (.13, .03, 1.30), "dark", (.9, .9, 1), bevel=.008)


def body(o, g, far=False):
    # skirt, rubber bumper, riveted seam
    g.sweep(o, [(-.16, -.315), (-.07, -.29), (-.022, -.225), (-.010, -.16), (-.010, -.10)], "dark", 0, 34, (.70, .72, .80))
    g.sweep(o, [(-.010, -.165), (.014, -.168), (.027, -.155), (.029, -.135), (.024, -.115), (.010, -.106), (-.010, -.108)], "rubber", 0, 34, v=[0, .15, .35, .5, .7, .9, 1])
    g.sweep(o, [(-.006, -.102), (-.002, -.098), (-.002, -.056), (-.004, -.052)], "rivet", 0, 34, (.92, .92, .95), v=[0, .08, .92, 1])
    g.poly([o.at(t, -.315, -.16) for t in range(o.N)], "dark", (.4, .4, .4))
    red, R1 = (1.04, 1, 1), "red"
    for a, b in bays():
        at, w, cuts = outward(a, b, o)
        side = b - a == 1 and a != 9
        steps = [(0, 0), (.050, 0), (.055, .006), (.062, .008), (.068, .004), (.070, -.003), (.090, -.003), (.0945, -.003)]
        g.panel(at, 0, w, -.054, .652, cuts, "red", steps, red, tints=[red, (1.2, 1.1, 1.1), (1.2, 1.1, 1.1), red, (.7, .7, .7), red, (1, 1, 1), red], strips=[R1, R1, R1, R1, R1, R1, "gold"])
        c = w / 2
        if a in (1, 17):  # the crest on both long sides
            p, n = at(c, .300, 0), o.nrm(o.go(a, c))
            r_ = unit(at(c + .1, .3, 0) - at(c - .1, .3, 0))
            M = facing(n)
            g.lathe([(.262, -.004), (.262, .008), (.256, .014), (.246, .014), (.242, .010)], p, 26, "brass", R=M)
            g.disc("crest", p + n * .009, r_, V(0, 1, 0), .245, 24, dome=.010, n=n)
        if a == 9:
            p = at(c, .300, 0)
            g.lathe([(.172, -.004), (.172, .008), (.166, .014), (.158, .014), (.154, .010)], p, 28, "brass", R=facing((0, 0, 1)))
            g.disc("seven", p + V(0, 0, .009), V(-1, 0, 0), V(0, 1, 0), .157, 24, dome=.006, n=V(0, 0, 1))
    for a, b in ((25, 26), (27, 28)):  # beside the doors
        at, w, _ = outward(a, b, o)
        g.quads([[at(0, y, 0), at(w, y, 0)] for y in (-.054, .652)], "red", red, flip=True)  # the window's sheet goes on above the belt
    # belt: gilded bead, cream band, drip sill
    g.sweep(o, [(0, .650), (.010, .653), (.014, .661), (.010, .669), (.003, .672)], "brass", 0, 26)
    g.sweep(o, [(0, .650), (.010, .653), (.014, .661), (.010, .669), (.003, .672)], "brass", 27, 34)
    for a, b in ((0, 26), (27, 34)):
        g.sweep(o, [(.003, .671), (.003, .760)], "cream", a, b)
        g.sweep(o, [(.0055, .686), (.0055, .691)], "red", a, b)
        g.sweep(o, [(.0055, .741), (.0055, .746)], "red", a, b)
        g.sweep(o, [(.003, .760), (.018, .762), (.024, .769), (.024, .780), (.018, .788), (0, .803)], "oak", a, b, WALNUT, caps=b == 26 or a == 27)
    m, rad = OPEN
    for a, b in WINDOWS:
        at, w, cuts = outward(a, b, o)
        g.opening(at, 0, w, SILL, HEAD, m, rad, cuts, "cream", [
            (.016, .008, "brass", (1, 1, 1), (.1, .4)), (.006, .010, "brass", (1, 1, 1), (.4, .7)), (.004, .010, "rubber", (1, 1, 1), (.1, .2)),
            (-.012, .008, "rubber", (1, 1, 1), (.2, .6)), (-.017, -.004, "rubber", (1, 1, 1), (.6, .9)), (-.019, -GLASS, "oak", (.62, .52, .48), (.2, .5))], (1, .99, .97), cs=3)
    for t in (0, 1, 2, 3, 9, 10, 16, 17, 18, 19):
        M, p = stand(o, t), o.at(t, (SILL + HEAD) / 2, .004)
        g.box(p, (.036, HEAD - SILL - .02, .016), "red", red, M, .005, skip="z- y- y+")
        for y in (SILL + .040, HEAD - .030):
            g.box(o.at(t, y, .006), (.046, .050, .020), "brass", R=M, bevel=.005, skip="z-")
    # frieze and gutter
    g.sweep(o, [(0, HEAD - .008), (.012, HEAD - .006), (.018, HEAD + .004), (.012, HEAD + .014), (.003, HEAD + .017)], "brass", 0, 34)
    g.sweep(o, [(.003, HEAD + .016), (.003, 2.335)], "red", 0, 34, red)
    for y in (2.106, 2.316):
        g.sweep(o, [(.0055, y), (.0055, y + .005)], "gold", 0, 34)
    g.sweep(o, [(.003, 2.334), (.010, 2.338), (.026, 2.352), (.030, 2.362), (.030, 2.398), (.024, 2.404), (.012, 2.402)], "steel", 0, 34, (.70, .72, .78))
    # enamel name boards on the long sides
    for a in (0, 16):
        for sg in (1,):
            tm = a + 1.5
            n, c = o.nrm(tm), o.at(tm, 2.213, .003)
            r_ = unit(np.cross([0, 1, 0], -n))
            w, h = 1.62, .187
            q = lambda x, y, d: c + r_ * x + V(0, y, 0) + n * d
            g.decal("word", q(-w / 2, -h / 2, .016), q(w / 2, -h / 2, .016), q(w / 2, h / 2, .016), q(-w / 2, h / 2, .016))
            M = np.stack([r_, [0, 1, 0], -n], 1)
            for y in (-h / 2, h / 2):
                g.box(q(0, y, .009), (w + .018, .010, .022), "brass", R=M, bevel=.003)
            for x in (-w / 2, w / 2):
                g.box(q(x, 0, .009), (.010, h, .022), "brass", R=M, bevel=.003, skip="y- y+")
    # lamps at the front, a load plate over the door
    for x in (-.62, .62):
        p = V(x, 2.215, 2.373)
        F = facing((0, 0, 1))
        g.lathe([(.088, 0), (.090, .010), (.084, .028), (.076, .036), (.068, .036), (.066, .030)], p, 20, "brass", R=F)
        g.lathe([(.067, .030), (.045, .040), (0, .045)], p, 16, "glow", R=F)
    g.decal("load", V(-.17, 2.240 - .085, -2.352), V(.17, 2.240 - .085, -2.352), V(.17, 2.240 + .085, -2.352), V(-.17, 2.240 + .085, -2.352))


def doorway(g):
    """What the leaves hang from: a round bar on brackets, a channel at the floor, the opening's edge."""
    zb = S.at(26.5, 0)[2]
    for sx in (-1, 1):
        g.quads([[V(sx * .87, y, zb), V(sx * .87, y, -2.29)] for y in (-.05, HEAD)], "steel", (.8, .8, .82), flip=sx < 0)
    g.quads([[V(-.87, HEAD, zb), V(.87, HEAD, zb)], [V(-.87, HEAD, -2.29), V(.87, HEAD, -2.29)]], "steel", (.8, .8, .82), flip=False)
    g.box((0, 2.150, DZ), (3.28, .030, .012), "steel", (.95, .95, 1), bevel=.004)
    for x in (-1.56, -1.12, -.56, 0, .56, 1.12, 1.56):
        back = S.at(26.5, 0)[2] if abs(x) < .96 else None
        if back is None:  # past the bend the wall falls back: a longer arm
            t = min(np.linspace(28, 34, 200), key=lambda q: abs(S.at(q, 0)[0] - abs(x)))
            back = S.at(t, 0)[2]
        g.box((x, 2.150, (DZ + back) / 2 + .012), (.036, .034, abs(DZ - back) + .012), "dark", (.8, .8, .9), bevel=.005)
        bolt(g, V(x, 2.150, DZ - .006), (0, 0, -1), .011)
    for x in (-1.63, 1.63):
        g.box((x, 2.155, DZ), (.022, .060, .034), "rubber", (1.5, 1.5, 1.5), bevel=.006)
    G = [[V(-1.62, y, z), V(1.62, y, z)] for z, y in ((zb + .06, -.004), (DZ + .013, -.004), (DZ + .012, -.030), (DZ - .012, -.030), (DZ - .013, -.004), (-2.418, -.004), (-2.420, -.008), (-2.420, -.052), (-2.36, -.056))]
    g.quads(G, "steel", (.85, .85, .88), flip=False)
    for x in (-1.62, 1.62):
        p = [V(x, -.004, zb + .06), V(x, -.004, -2.418), V(x, -.052, -2.420), V(x, -.052, zb + .06)]
        g.poly(p if np.cross(p[1] - p[0], p[2] - p[0])[0] * x > 0 else p[::-1], "steel", (.8, .8, .82))


def quiver(g, t, sx):
    """A basket for skis in the hollow of a front corner, with a pair standing in it."""
    n = S.nrm(t)
    c = S.at(t, 0, .060)
    x = np.cross([0, 1, 0], n)
    P = lambda a, y, d: c + x * a + n * d + V(0, y, 0)
    loop = [P(math.cos(q) * .135, 0, math.sin(q) * .050) for q in np.arange(12) / 12 * 2 * math.pi]
    for y in (.06, .30, .54):
        g.tube([p + V(0, y, 0) for p in loop], .0075, 4, "steel", (.8, .8, .85), closed=True)
    for k in range(0, 12, 2):
        g.tube([loop[k] + V(0, .06, 0), loop[k] + V(0, .54, 0)], .0055, 4, "steel", (.8, .8, .85), cap=False)
    g.lathe([(0, .050), (.050, .050), (.050, .060), (0, .060)], c, 12, "dark", R=np.stack([x * 2.6, [0, 1, 0], np.cross(x * 1.0, [0, 1, 0])], 1))
    for a in (-.10, .10):
        for y in (.09, .51):
            g.box(P(a, y, -.052), (.030, .045, .030), "steel", STEEL_DARK, np.stack([x, [0, 1, 0], -n], 1), .004)
    for k, a in enumerate((-.055, .040)):
        s = np.array([0, .3, .6, .82, .88, .94, .98, 1])
        L = 1.62
        p = [P(a + .02 * q, .062 + q * L, .012 * (1 - k) - .004 + max(0, q - .84) ** 2 * 4.2 * (1 if k else 1)) for q in s]
        w = [.080, .072, .076, .084, .086, .074, .050, .018]
        g.band(p, w, .012, ("red", "cream")[0] if sx > 0 else "dark", ((1, 1, 1), (1.6, 1.8, 2.6))[sx < 0], across=-x, under="steel")
        g.box(p[1] + V(0, .20, 0) + n * .024, (.055, .16, .036), "dark", (.8, .8, .9), np.stack([x, [0, 1, 0], -n], 1), .006)


def shell():
    g = Geo()
    body(S, g)
    doorway(g)
    roof(g, S, (1.0, .985, .94, .86, .74, .55, .30, 0))
    snowcap(g, S, 3)
    icicles(g, S, 2.352, 8)
    hanger(g)
    quiver(g, 6, 1)
    quiver(g, 13, -1)
    return g


def leaf(left=False):
    """One sliding door. Built as the right one; the left one gets its own pictures."""
    g = Geo()
    w, y0, y1 = DW, .008, 2.098
    zo, zi = DZ - DT, DZ + DT
    sg = -1 if left else 1
    def outer(s, y, d): return V(s if not left else s - w, y, zo - d)
    def inner(s, y, d): return V((w - s) if not left else -s, y, zi + d)
    mid = .800
    red = (1.04, 1, 1)
    for at, inside in ((outer, False), (inner, True)):
        g.room = 1.0 if inside else 0.0
        body_, ti = ("oak", (1.0, .97, .94)) if inside else ("red", red)
        g.panel(at, 0, w, y0, mid, [], body_, [(0, 0), (.070, 0), (.075, -.006), (.083, -.009), (.110, -.009), (.1145, -.009)] if not inside else [(0, 0), (.070, 0), (.076, -.007), (.084, -.010), (.092, -.010), (.130, -.001), (.134, -.001)], ti,
                tints=None if inside else [red, (1.2, 1.1, 1.1), (.8, .8, .8), red, (1, 1, 1), red], strips=None if inside else ["red", "red", "red", "red", "gold"], upright=inside)
        nose = .10  # the stile at the meeting edge carries the handle, so the pane keeps away from it
        M = ((.085, .040, .075), .075)
        g.opening(at, 0, w, mid, y1, M[0], M[1], [], body_, [(.012, .006, "brass", (1, 1, 1), (.1, .4)), (.002, .008, "brass", (1, 1, 1), (.4, .7)), (.000, .007, "rubber", (1, 1, 1), (.1, .2)), (-.014, .004, "rubber", (1, 1, 1), (.2, .6)), (-.020, -DT, "rubber", (1, 1, 1), (.6, .9))], ti, cs=4)
        # kick plate, riveted
        c = (w / 2, y0 + .055)
        q = [at(.022, y0 + .018, .0025), at(w - .022, y0 + .018, .0025), at(w - .022, y0 + .066, .0025), at(.022, y0 + .066, .0025)]
        g.quads([[q[0], q[1]], [q[3], q[2]]], "rivet", (.95, .93, .90), flip=True, v=[0, 1])
    g.room = 0.0
    x0, x1 = (0, w) if not left else (-w, 0)
    for x, s in ((x0, -1), (x1, 1)):  # edges: a rubber nose where the leaves meet
        meet = (x == 0)
        st, d = ("rubber", .006) if meet else ("red", 0)
        G = [[V(x, y0, zi), V(x, y1, zi)], [V(x + s * d, y0, DZ + .010), V(x + s * d, y1, DZ + .010)], [V(x + s * d, y0, DZ - .010), V(x + s * d, y1, DZ - .010)], [V(x, y0, zo), V(x, y1, zo)]]
        g.quads(G, st, flip=s < 0, v=[.1, .4, .6, .9] if meet else None)
    g.poly([V(x0, y1, zo), V(x0, y1, zi), V(x1, y1, zi), V(x1, y1, zo)], "red")
    g.poly([V(x0, y0, zo), V(x1, y0, zo), V(x1, y0, zi), V(x0, y0, zi)], "dark")
    g.box(((x0 + x1) / 2, -.010, DZ), (w - .06, .036, .012), "steel", STEEL_DARK, bevel=.002, skip="y+")  # runs in the floor channel
    for x in (x0 + .17, x1 - .17):  # hangers and rollers on the bar
        g.box((x, 2.105, DZ - .0205), (.060, .110, .008), "steel", (.85, .85, .9), bevel=.002)
        g.lathe([(0, -.012), (.030, -.012), (.034, -.008), (.028, -.003), (.028, .003), (.034, .008), (.030, .012), (0, .012)], (x, 2.194, DZ), 14, "brass", R=rot("x", 90))
        g.box((x, 2.170, DZ - .0225), (.034, .070, .009), "steel", (.85, .85, .9), bevel=.002)
        bolt(g, V(x, 2.194, DZ - .026), (0, 0, -1), .012)
        for dx in (-.017, .017):
            bolt(g, V(x + dx, 2.080, DZ - .0245), (0, 0, -1), .007)
    # a brass bar to pull, and a flat cup inside, so that nothing catches when the leaf slides
    x = .043 * sg
    g.tube([(x, .98, zo - .001), (x, .985, zo - .030), (x, 1.02, zo - .038), (x, 1.36, zo - .038), (x, 1.395, zo - .030), (x, 1.40, zo - .001)], .0115, 8, "brass", cap=False)
    for y in (.98, 1.40):
        g.lathe([(.022, 0), (.022, .005), (.014, .010)], (x, y, zo), 12, "brass", R=facing((0, 0, -1)))
    g.room = 1.0
    g.box((x, 1.19, zi + .001), (.050, .22, .006), "brass", bevel=.002, skip="z-")
    g.box((x, 1.19, zi + .0065), (.028, .17, .001), "rubber", bevel=0, skip="z-")
    g.room = 0.0
    c = outer(w / 2, .455, -.009)
    if left:
        g.lathe([(.122, -.002), (.122, .006), (.116, .010), (.110, .008)], c, 24, "brass", R=facing((0, 0, -1)))
        g.disc("crest", c + V(0, 0, -.007), V(1, 0, 0), V(0, 1, 0), .112, 20, n=V(0, 0, -1))
    else:
        g.lathe([(.122, -.002), (.122, .006), (.116, .010), (.110, .008)], c, 24, "brass", R=facing((0, 0, -1)))
        g.disc("seven", c + V(0, 0, -.007), V(1, 0, 0), V(0, 1, 0), .112, 20, n=V(0, 0, -1))
        g.room = 1.0
        W_, H_ = .40, .139
        c = inner(w / 2, .47, .001)
        q = lambda x, y, d: c + V(-x, y, d)
        g.decal("mats", q(-W_ / 2, -H_ / 2, .005), q(W_ / 2, -H_ / 2, .005), q(W_ / 2, H_ / 2, .005), q(-W_ / 2, H_ / 2, .005))
        for y in (-H_ / 2, H_ / 2):
            g.box(q(0, y, .002), (W_ + .010, .008, .010), "brass", bevel=.002, skip="z-")
        for x in (-W_ / 2, W_ / 2):
            g.box(q(x, 0, .002), (.008, H_, .010), "brass", bevel=.002, skip="z- y- y+")
    return g


def far():
    """Seen from more than 25 m: the same colours in few faces."""
    o = Outline(1.62, 2.37, 2.345, .67, .67, .645, side=(1 / 3, 2 / 3), seg=2)
    g = Geo()
    n = o.N
    g.sweep(o, [(-.12, -.31), (0, -.16), (0, -.054)], "dark", 0, n, (.7, .7, .8))
    g.sweep(o, [(0, -.054), (0, .655)], "red", 0, n)
    g.sweep(o, [(.004, .655), (.02, .672), (.004, .690), (.004, .775), (.024, .785), (0, .81)], "cream", 0, n, v=[.2, .25, .3, .7, .75, .8])
    g.sweep(o, [(0, .81), (0, 2.08)], "cream", 0, n)
    g.sweep(o, [(0, 2.08), (.016, 2.09), (.003, 2.10), (.003, 2.335)], "red", 0, n)
    g.sweep(o, [(.003, 2.335), (.03, 2.36), (.03, 2.405)], "steel", 0, n, (.7, .72, .78))
    k = {0: 0, 1: 1, 2: 2, 3: 3, 9: 5, 10: 6, 16: 8, 17: 9, 18: 10, 19: 11, 26: 14, 27: 15, 34: 18}
    for a, b in WINDOWS + [(26, 27)]:
        a, b = k[a], k[b]
        at, w, cuts = outward(a, b, o)
        xs = [.085] + cuts + [w - .085]
        for x0, x1 in zip(xs, xs[1:]):
            if x1 - x0 > .02:
                g.decal("window", at(x0, .88, .004), at(x1, .88, .004), at(x1, 2.0, .004), at(x0, 2.0, .004))
    for x in (0,):
        g.box((x, 1.05, -2.36), (.09, 2.06, .05), "red", bevel=0, skip="y- y+ z+")
    for tm in (1.5, 9.5):
        nrm, c = o.nrm(tm), o.at(tm, 2.213, .02)
        r_ = unit(np.cross([0, 1, 0], -nrm))
        g.decal("word", *[c + r_ * x + V(0, y, 0) for x, y in ((-.81, -.0935), (.81, -.0935), (.81, .0935), (-.81, .0935))])
        g.disc("crest", o.at(tm, .30, .012), r_, V(0, 1, 0), .25, 10, n=nrm)
    ts = list(range(n + 1))
    g.quads([[roof_at(o, t, f) for t in ts] for f in (1, .90)], "steel", (.62, .64, .70), u=[o.metres(t) for t in ts], flip=True)
    g.quads([[roof_at(o, t, f, h) for t in ts] for f, h in ((.90, 0), (.88, .07), (.74, .10), (.45, .11), (0, .10))], "snow", u=[o.metres(t) for t in ts], flip=True, v=[0, .2, .4, .7, 1])
    y0 = roof_y(0)
    for s in (-1, 1):
        beam(g, (0, y0 + .05, s * .50), (0, 4.06, s * .055), .14, .105, "red", (1, 1, 1), 0)
    g.box((0, y0 + .06, 0), (.46, .12, 1.42), "dark", bevel=0, skip="y-")
    g.box((0, 4.44, 0), (.12, .26, 1.48), "red", bevel=0)
    g.box((0, 4.13, 0), (.12, .36, .24), "red", bevel=0)
    for z in (-.62, -.22, .22, .62):
        g.lathe([(0, -.07), (.10, -.07), (.10, .07), (0, .07)], (0, 4.475, z), 8, "steel", STEEL_DARK, R=rot("z", -90))
    return g


def lantern(g, c, s=1.0, hang=True):
    """A square brass lantern; c is where it hangs from, or stands on."""
    c = np.asarray(c, float)
    if hang:
        e = np.arange(8) / 8 * 2 * math.pi
        g.tube(np.stack([c[0] + np.cos(e) * .018 * s, c[1] - .018 * s + np.sin(e) * .018 * s, np.full(8, c[2])], 1), .003 * s, 4, "brass", closed=True)
        b = c - V(0, .300 * s, 0)
    else:
        b = c
    def sq(r, y, turn=0):
        return [b + V(x * r * s, y * s, z * r * s) for x, z in ((1, -1), (1, 1), (-1, 1), (-1, -1), (1, -1))]
    def skin(prof, strip, tint=(1, 1, 1)):
        g.quads([sq(r, y) for r, y in prof], strip, tint, flip=True)
    skin([(0, 0), (.062, 0), (.066, .006), (.066, .018), (.056, .026)], "brass")
    skin([(.050, .026), (.056, .185)], "glow")
    for x, z in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        g.tube([b + V(x * .053, .024, z * .053) * s, b + V(x * .060, .188, z * .060) * s], .0055 * s, 4, "brass", cap=False)
    skin([(.056, .184), (.072, .188), (.074, .198), (.050, .226), (.024, .240), (.020, .262), (.012, .268), (0, .272)], "brass")
    return b + V(0, .1 * s, 0)


def stand_():
    g = Geo()
    zf, zb, hw = -2.47, -4.15, 1.10
    # deck: a steel grating at the door, then boards
    for k in range(2):
        z1, z0 = zf - .012 - k * .130, zf - .012 - (k + 1) * .130
        g.quads([[V(-hw + .03, 0, z0), V(hw - .03, 0, z0)], [V(-hw + .03, 0, z1), V(hw - .03, 0, z1)]], "grate", u=[k * .5, k * .5 + 2.14], v=[0, 1], flip=True)
    g.box((0, -.02, zf - .006), (2 * hw, .044, .014), "steel", (.8, .8, .85), bevel=.004)
    g.box((0, -.02, zf - .278), (2 * hw - .06, .044, .010), "steel", (.8, .8, .85), bevel=.003, skip="x- x+")
    n = 11
    r = np.random.default_rng(9)
    a, b = zf - .286, zb + .004
    for k in range(n):
        z1, z0 = a + (b - a) * k / n - .003, a + (b - a) * (k + 1) / n + .003
        t = r.uniform(.62, .80)
        g.box((0, -.016, (z0 + z1) / 2), (2 * hw - .062, .032, z1 - z0), "pine", (t, t * .92, t * .85), bevel=.004, sub=(k % 2, 2), skip="y- x- x+", off=(r.random(), 0))
        for x in (-hw + .10, 0, hw - .10):
            for dz in (0,):
                p = V(x, .0025, (z0 + z1) / 2 + dz)
                g.poly([p + V(math.cos(q) * .006, 0, math.sin(q) * .006) for q in np.arange(6) / 6 * -2 * math.pi], "steel", STEEL_DARK)
    for sx in (-1, 1):
        g.box((sx * (hw - .013), -.055, (zf + zb) / 2), (.034, .115, zf - zb), "dark", (.9, .92, 1.05), bevel=.005)
    g.box((0, -.065, zb + .004), (2 * hw, .10, .022), "dark", (.9, .92, 1.05), bevel=.005)
    g.quads([[V(-hw, -.012, zb - .0095), V(hw, -.012, zb - .0095)], [V(-hw, -.060, zb - .0095), V(hw, -.060, zb - .0095)]], "rivet", v=[1, 0], flip=False)
    # the step
    g.quads([[V(-.85, -.220, zb - .36), V(.85, -.220, zb - .36)], [V(-.85, -.220, zb - .23), V(.85, -.220, zb - .23)], ], "grate", u=[0, 1.7], v=[0, 1], flip=True)
    g.quads([[V(-.85, -.220, zb - .23), V(.85, -.220, zb - .23)], [V(-.85, -.220, zb - .10), V(.85, -.220, zb - .10)], ], "grate", u=[.6, 2.3], v=[0, 1], flip=True)
    for z in (zb - .365, zb - .095):
        g.box((0, -.240, z), (1.74, .048, .012), "steel", (.8, .8, .85), bevel=.004)
    for sx in (-1, 1):
        g.box((sx * .862, -.235, zb - .20), (.018, .085, .40), "dark", (.9, .92, 1.05), bevel=.005)
        beam(g, (sx * .862, -.10, zb + .01), (sx * .862, -.23, zb - .10), .023, .05, "dark", (.9, .92, 1.05), .004)
        g.box((sx * .84, -.94, zb - .30), (.07, 1.40, .07), "oak", (.70, .62, .58), bevel=.008, skip="y- y+")
    # what it stands on: oak posts far down into the snow, boarded all round, so that uneven ground never shows a gap
    dark = (.70, .62, .58)
    for sx in (-1, 1):
        for z in (zf - .085, (zf + zb) / 2, zb + .085):
            g.box((sx * (hw - .075), -.86, z), (.13, 1.60, .13), "oak", dark, bevel=.012, skip="y- y+")
    r = np.random.default_rng(21)
    for k in range(5):
        y = -.215 - k * .285
        t = r.uniform(.60, .78, 4)
        for q, sx in enumerate((-1, 1)):
            g.box((sx * (hw - .014), y, (zf + zb) / 2), (.026, .281, zf - zb - .03), "pine", (t[q], t[q] * .90, t[q] * .82), bevel=.005, sub=(k % 2, 2), skip="z- z+ " + ("x-" if sx > 0 else "x+"), off=(r.random(), 0))
        for q, z in enumerate((zf - .018, zb + .012)):
            g.box((0, y, z), (2 * hw - .03, .281, .026), "pine", (t[q + 2], t[q + 2] * .90, t[q + 2] * .82), bevel=.005, sub=(k % 2, 2), skip="x- x+ " + ("z-" if q == 0 else "z+"), off=(r.random(), 0))
    for sx in (-1, 1):  # corner boards over the ends, a snow edge at the foot
        for z in (zf - .035, zb + .030):
            g.box((sx * (hw + .004), -.86, z), (.030, 1.55, .085), "oak", dark, bevel=.006, skip="y- y+")
    # rails: turned steel posts, an oak hand rail, two bars, a kick board
    for sx in (-1, 1):
        x = sx * (hw - .040)
        zs = [zf - .06, (zf + zb) / 2, zb + .055]
        for z in zs:
            g.lathe([(.048, 0), (.048, .010), (.036, .016), (.030, .040)], (x, 0, z), 12, "brass")
            g.lathe([(.024, .03), (.024, .955)], (x, 0, z), 10, "red")
            g.lathe([(.030, .935), (.034, .945), (.030, .958)], (x, 0, z), 12, "brass")
            for y in (.34, .64):
                g.lathe([(0, -.030), (.022, -.026), (.032, 0), (.022, .026), (0, .030)], (x, y, z), 10, "brass", R=rot("x", 90))
        for y in (.34, .64):
            g.tube([(x, y, zs[0]), (x, y, zs[2])], .0125, 8, "steel", (.95, .95, 1), cap=False)
        prof = [(math.cos(q) * .040, .985 + math.sin(q) * .027) for q in np.arange(9) / 8 * 2 * math.pi]
        G = [[V(x + a, y, zs[2] - .10), V(x + a, y, zs[0] + .035)] for a, y in prof]
        g.quads(G, "oak", (1.0, .95, .9), flip=True)
        for z, s in ((zs[2] - .10, -1), (zs[0] + .035, 1)):
            g.lathe([(.043, 0), (.043, .010), (.030, .022), (0, .026)], (x, .985, z), 12, "brass", R=facing((0, 0, s)) * V(1, 1, .70)[None])
        g.box((sx * (hw - .035), .055, (zs[0] + zs[2]) / 2), (.016, .090, zs[0] - zs[2] - .10), "oak", (.9, .85, .8), bevel=.004)
        L = zs[0] - zs[2]  # settled snow on the hand rail
        for c, l in ((-.30 * L, .42), (.18 * L, .60)):
            zc = (zs[0] + zs[2]) / 2 + c
            u = np.linspace(-1, 1, 9)
            G = []
            for q, h in ((-1, -.010), (-1.02, .010), (-.62, .034), (0, .044), (.62, .034), (1.02, .010), (1, -.010)):
                G.append([V(x + q * .040 * (1 - .5 * abs(k) ** 4), 1.004 + h * (1 - .8 * abs(k) ** 3) * (1 + .15 * math.sin(k * 9 + c)), zc + k * l / 2) for k in u])
            g.quads(G, "snow", flip=False)
        z = zs[2]
        g.lathe([(.020, 1.005), (.020, 1.10), (.034, 1.108), (.040, 1.120), (.075, 1.124), (.075, 1.132), (0, 1.134)], (x, 0, z), 12, "brass")
        lantern(g, (x, 1.133, z), 1.15, False)
        blob(g, (sx * .92, -.004, (zf + zb) / 2 - .1 * sx), .12, .50, .045, 40 + sx, n=14)
    blob(g, (.35, -.004, zb + .15), .30, .085, .030, 44, n=14)
    sign(g)
    return g


def sign(g):
    n = unit(V(.5, 0, -.87))  # looks this way
    x = np.cross([0, 1, 0], -n)  # the viewer's right
    c = V(-1.85, 1.75, -3.30)
    M = np.stack([x, [0, 1, 0], -n], 1)
    P = lambda a, y, d: c + x * a + V(0, y, 0) + n * d
    w, h = 1.70, .95
    g.box(P(0, 0, -.020), (w + .02, h + .02, .040), "dark", NAVY, M, .002, skip="x- x+ y- y+ z+")  # the flat field lies at depth 0
    g.quads([[P(-w / 2 - .01, y, -.040), P(w / 2 + .01, y, -.040)] for y in np.linspace(-h / 2 - .01, h / 2 + .01, 6)], "oak", (.8, .74, .7), flip=False)
    for y in (-1, 1):
        g.box(P(0, y * (h / 2 + .045), -.010), (w + .20, .090, .085), "oak", (.92, .86, .82), M, .014)
        g.box(P(0, y * (h / 2 - .006), .003), (w, .012, .010), "gold", (1, 1, 1), M, .003, skip="z+")
    for s in (-1, 1):
        g.box(P(s * (w / 2 + .045), 0, -.010), (.090, h, .085), "oak", (.92, .86, .82), M, .014, skip="y- y+")
        g.box(P(s * (w / 2 - .006), 0, .003), (.012, h - .02, .010), "gold", (1, 1, 1), M, .003, skip="z+")
        for y in (-1, 1):
            g.box(P(s * (w / 2 + .045), y * (h / 2 + .045), -.010), (.118, .118, .096), "brass", (1, 1, 1), M, .012)
            for dx, dy in ((-.03, -.03), (.03, .03)):
                bolt(g, P(s * (w / 2 + .045) + dx, y * (h / 2 + .045) + dy, .038), n, .009)
        # posts behind the board, down into the snow
        g.box(P(s * .70, -1.29, -.110), (.120, 4.12, .120), "oak", (.72, .64, .60), M, .016, skip="y-")
        for y in (-.30, .30):
            g.box(P(s * .70, y, -.055), (.150, .050, .012), "steel", STEEL_DARK, M, .003)
        beam(g, P(s * .70, .28, -.11), P(s * 1.00, .66, -.11), .07, .07, "oak", (.72, .64, .60), .010, up=n)
    # roof: a ridge beam, two boarded slopes, thick snow
    top, eave, half = 1.06, .66, 1.14
    ux = lambda s: unit(V(half, eave - top, 0))
    for s in (-1, 1):
        a, b = P(0, top, 0), P(s * half, eave, 0)
        d = unit(b - a)
        up = unit(np.cross(n, d)) * (1 if np.cross(n, d)[1] > 0 else -1)
        L = np.linalg.norm(b - a)
        Rm = np.stack([d, up, np.cross(d, up)], 1)
        g.box((a + b) / 2 - n * .06, (L + .02, .034, .46), "oak", (.66, .58, .54), Rm, .006)
        g.box((a + b) / 2 - up * .045 + n * .155, (L, .075, .030), "oak", (.92, .86, .82), Rm, .008)
        u, v = np.linspace(0, 1, 9), np.linspace(-1, 1, 7)  # snow, hanging over the eave
        G = []
        for q in v:
            r_ = []
            for f in u:
                e = 1 - abs(q) ** 6
                lip = 1 if f < .99 else .35
                hh = .105 * (.45 + .55 * e) * lip * (1 + .16 * math.sin(f * 9 + q * 2 + s))
                r_.append(a + d * (f * (L + .045)) + up * (.017 + hh) + np.cross(d, up) * q * .245 - n * .06 - V(0, .03 * (f > .99), 0))
            G.append(r_)
        lo = lambda r_, q: [a + d * (f * (L + .035)) + up * .012 + np.cross(d, up) * q * .235 - n * .06 for f in u]
        G = [lo(G[0], -1)] + G + [lo(G[-1], 1)]
        G = np.array(G)
        nrm = np.cross(G[4, 5] - G[4, 4], G[5, 4] - G[4, 4])
        g.quads(G, "snow", flip=nrm @ up < 0)
        E = np.array([[G[k][-1] for k in range(len(G))], [G[0][-1] * (1 - t) + G[-1][-1] * t for t in np.linspace(0, 1, len(G))]])
        nn = np.cross(E[0, 4] - E[0, 3], E[1, 3] - E[0, 3])
        g.quads(E, "snow", flip=nn @ d < 0)
        for k in range(5):
            p = a + d * (L * (.30 + .16 * k)) + n * .165 - up * .085
            l = .05 + .05 * ((k * 7 + 3 * (s > 0)) % 5) / 4
            for i in range(4):
                q0, q1 = math.pi / 2 * i, math.pi / 2 * (i + 1)
                g.face([p + (x * math.cos(q1) + n * math.sin(q1)) * .008, p + (x * math.cos(q0) + n * math.sin(q0)) * .008, p - V(0, l, 0)][::1], [(.3, float(row("snow", .5)))] * 3, (.86, .95, 1.08))
        # a lantern under each eave
        lantern(g, P(s * 1.045, .665, .02), 1.25)
        g.tube([P(s * 1.045, .72, .02), P(s * 1.045, .655, .02)], .005, 5, "steel", STEEL_DARK, cap=False)
    # the gable's board with the crest
    p = [P(-.92, .575, -.02), P(0, .975, -.02), P(.92, .575, -.02)]
    g.poly(p, "oak", (.80, .72, .68), along=x)
    g.poly([q - n * .05 for q in p][::-1], "oak", (.80, .72, .68), along=x)
    cc = P(0, .725, -.016)
    g.lathe([(.158, -.004), (.158, .010), (.150, .016), (.142, .012)], cc, 24, "brass", R=facing(n))
    g.disc("crest", cc + n * .010, x, V(0, 1, 0), .145, 20, dome=.006, n=n)


def mast():
    """The mountain station's frame: two steel portals over the car and clear of it, a train of guide wheels that the hanger's head runs under,
    and the rope it hangs from: made fast at the doors' end, over a shoe, then away along +z and down."""
    g = Geo()
    red, dark = (.92, .92, .92), STEEL_DARK
    X0, X1, Y0, Y1 = 2.78, 1.62, -1.65, 5.16  # the legs lean in above the roof only: |x| >= 2.0 up to y 2.95
    foot, head = 1.98, 1.42  # z of the legs, below and above
    leg = lambda sx, sz, y: V(sx * (X0 + (X1 - X0) * (y - Y0) / (Y1 - Y0)), y, sz * (foot + (head - foot) * (y - Y0) / (Y1 - Y0)))
    for sx in (-1, 1):
        for sz in (-1, 1):
            beam(g, leg(sx, sz, Y0), leg(sx, sz, Y1), .150, .170, "red", red, .012)
            c = leg(sx, sz, -.62)
            g.box(c + V(0, -.50, 0), (.52, 1.05, .56), "dark", (1.5, 1.45, 1.4), bevel=0, skip="y-")  # footing
            g.box(c + V(0, .040, 0), (.36, .030, .38), "steel", dark, bevel=0, skip="y-")
            g.lathe([(.40, -.02), (.33, .09), (.12, .15)], c + V(sx * .05, .02, 0), 8, "snow", (1, 1, 1))
            beam(g, leg(sx, sz, 3.95), V(sx * .86, Y1 - .04, sz * head), .090, .100, "red", red, 0, up=(0, 0, 1))  # knee brace
        for y, w in ((3.30, .10), (-.30, .10)):  # ties between the two portals, above and below the windows
            beam(g, leg(sx, -1, y), leg(sx, 1, y), w, w, "steel", dark, 0)
        a, b = leg(sx, -1, 3.36), leg(sx, 1, Y1 - .10)
        g.tube([a, b], .022, 4, "steel", dark, cap=False)
        a, b = leg(sx, 1, 3.36), leg(sx, -1, Y1 - .10)
        g.tube([a, b], .022, 4, "steel", dark, cap=False)
    for sz in (-1, 1):  # cross heads, with plates where the legs meet them
        z = sz * head
        g.box((0, Y1, z), (2 * X1 + .34, .24, .20), "red", red, bevel=.014)
        for sx in (-1, 1):
            for f in (-1, 1):
                g.box((sx * X1, Y1, z + f * .106), (.30, .232, .014), "steel", dark, bevel=0, skip="z+" if f < 0 else "z-")
                for a, b in ((-.10, .09), (.10, -.11)) if f == sz else ():
                    bolt(g, V(sx * X1 + a, Y1 + b * .8, z + f * .113), (0, 0, f), .016)
        g.box((0, Y1 + .137, z), (2 * X1 + .30, .036, .16), "snow", (1, 1, 1), bevel=.016, skip="y-")
    # twin girder along the rope, the wheel train between
    for sx in (-1, 1):
        g.box((sx * .20, 5.02, .10), (.060, .20, 4.00), "red", red, bevel=.010)
        strip_ = np.linspace(-1.88, 2.08, 7)  # a wavering ridge of snow
        g.band([V(sx * .20, 5.128 + .012 * math.sin(z * 4.1 + sx), z) for z in strip_], .085, .040, "snow", (1, 1, 1), across=(1, 0, 0))
    for z in (-1.02, -.51, 0, .51, 1.02):
        g.lathe([(.045, -.052), (.158, -.035), (.140, 0), (.158, .035), (.045, .052)], (0, 4.762, z), 10, "steel", dark, R=rot("z", -90))
        for sx in (-1, 1):
            g.box((sx * .070, 4.85, z), (.016, .28, .085), "steel", dark, bevel=0, skip="y+")
    g.box((0, 4.965, 0), (.34, .040, 2.30), "steel", dark, bevel=0)
    # shoes under the rope, each held from one side so that the hanger passes; the rope is made fast behind the first
    for z in (-1.74, 1.98):
        g.lathe([(.040, -.047), (.150, -.030), (.134, 0), (.150, .030), (.040, .047)], (0, 4.225, z), 10, "steel", dark, R=rot("z", -90))
        g.box((.135, 4.55, z), (.030, .84, .120), "steel", dark, bevel=0)
        g.box((.080, 4.225, z), (.090, .070, .070), "steel", dark, bevel=0)
    g.box((0, 4.52, -1.92), (.15, .98, .10), "red", red, bevel=.010)
    g.lathe([(.022, 0), (.050, .015), (.050, .10), (.030, .20), (.021, .22)], V(0, 4.38, -1.90), 10, "steel", (.85, .85, .9), R=facing((0, 0, 1)))
    z = np.concatenate([[-1.72, 1.98, 2.3], np.array([5, 9, 15, 24, 36, 52, 70, 90])])
    s = np.maximum(z - 1.98, 0)
    first = len(g.uv)
    g.tube(np.stack([z * 0, 4.38 - .085 * s - .0011 * s ** 2, z], 1), .022, 4, "steel", (.45, .47, .52), cap=False)
    for k in range(first, len(g.uv)):  # the picture drawn out along the rope: 45 turns of the sheet would cost all others their sharpness
        g.uv[k] = [(q[0] * .1, q[1]) for q in g.uv[k]]
    # the crest stands over the doors' cross head, painted on both faces; lamps hang below it
    c = V(0, Y1 + .40, -head)
    g.lathe([(.205, .022), (.225, .016), (.225, -.016), (.205, -.022)][::-1], c, 16, "gold", R=facing((0, 0, 1)))
    for f in (-1, 1):
        g.disc("crest", c + V(0, 0, f * .021), V(-f, 0, 0), V(0, 1, 0), .207, 16, n=V(0, 0, f))
        g.box((f * .10, Y1 + .16, -head), (.030, .16, .030), "steel", dark, bevel=0, skip="y- y+")
        lantern(g, V(f * .64, Y1 - .335, -head), .8, hang=False)
    return g
