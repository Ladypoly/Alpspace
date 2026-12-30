"""The big things of Midnight Fair's long country, each in its own metres: x right, y up, z ahead; a front looks to -z, up the mountain, where riders come from.
The moon, the torn fence, the pinball table, tin ducks, the puppet stage, swans and hearts, the house of cards, the claw, popcorn, mirrors, the cannon."""
from midnight_fair_rides import *

GOLDP, TIN, DUSK, INK, PINK, LILAC = (1.15, 1.0, .72), (.80, .84, .92), (.16, .20, .42), (.05, .045, .09), (.95, .42, .60), (.56, .40, .82)
LEMON, HOTP = (1.0, .80, .22), (.86, .10, .36)


def disc(c, r, n=20, z=0.0, a0=0.0): return [(c[0] + r * math.cos(t), c[1] + r * math.sin(t), z) for t in np.radians(lin(a0, a0 + 360, n + 1))[:-1]]


# ---- the golden moon ---------------------------------------------------------
def full_moon(g, r, awake=False, thick=.42, lamps=True):
    """The fair's paper moon: a flat gilded ball with a face. Asleep until the big top."""
    a, e = np.radians(lin(0, 360, 29)), np.radians(lin(-90, 90, 13))
    P = lambda t, q, k=1.0: np.array([r * k * math.cos(q) * math.cos(t), r * k * math.cos(q) * math.sin(t), -r * thick * k * math.sin(q)])
    with g.lit(.62): g.skin([[P(t, q) for t in a] for q in e], "canvas", (1.0, .70, .24), u=lin(0, 6, 29), flip=True)
    Z = lambda x, y, k=1.02: -r * thick * k * math.sqrt(max(0.0, 1 - x * x - y * y)) - .01 * r
    at = lambda x, y, k=1.02: (x * r, y * r, Z(x, y, k))
    dark = (.20, .07, .03)
    for s in (-1, 1):
        if awake:
            g.ball(at(s * .30, .20, 1.0), r * .115, "steel", INK, 10, 6, (.8, 1.25, .35)); g.ball(at(s * .30 - .035, .27, 1.09), r * .035, "canvas", (1.6, 1.6, 1.5), 6, 4)
            g.pipe([at(s * (.30 + x), .44 + .05 * (1 - (x / .14) ** 2)) for x in lin(-.14, .14, 5)], r * .022, 5, "beam", dark)
        else: g.pipe([at(s * (.30 + x), .16 - .085 * (1 - (x / .16) ** 2)) for x in lin(-.16, .16, 7)], [r * w for w in (.012, .022, .028, .030, .028, .022, .012)], 5, "beam", dark)
        with g.lit(.5): g.skin([[at(s * .46 + q * math.cos(t), -.16 + q * .8 * math.sin(t), 1.012) for t in np.radians(lin(0, 360, 13))] for q in (.13, .001)], "canvas", (1.0, .34, .16), flip=True)
    g.ball(at(0, -.02, .97), r * .085, "canvas", (1.0, .60, .18), 8, 5, (1, 1.2, .8))
    w = .34 if awake else .22; g.pipe([at(x, -.34 - (.16 if awake else .07) * (1 - (x / w) ** 2)) for x in lin(-w, w, 9)], [r * q for q in (.010, .022, .030, .034, .036, .034, .030, .022, .010)], 5, "beam", dark)
    g.pipe([(r * 1.01 * math.cos(t), r * 1.01 * math.sin(t), 0) for t in np.radians(lin(0, 360, 33))], r * .035, 6, "gold", W1, False)
    if lamps: g.row([(r * 1.05 * math.cos(t), r * 1.05 * math.sin(t), -.05 * r) for t in np.radians(lin(0, 360, 41))], r * .22, WARM, max(.06, r * .022), 0, closed=True, far=1)


def hook(g, r):  # where it hung: a gilded ring of lamps with nothing in it, the hook still swinging
    g.pipe([(r * 1.12 * math.cos(t), r * 1.12 * math.sin(t), 0) for t in np.radians(lin(0, 360, 33))], .16, 6, "gold", W1, False); g.pipe([(r * 1.32 * math.cos(t), r * 1.32 * math.sin(t), 0) for t in np.radians(lin(0, 360, 33))], .10, 5, "gold", W1, False)
    for k in range(16): t = 2 * math.pi * k / 16; g.pipe([(r * 1.12 * math.cos(t), r * 1.12 * math.sin(t), 0), (r * 1.32 * math.cos(t), r * 1.32 * math.sin(t), 0)], .05, 4, "gold", W1, False)
    g.row([(r * 1.22 * math.cos(t), r * 1.22 * math.sin(t), -.14) for t in np.radians(lin(0, 360, 41))], .7, AMBER, .10, 1, closed=True, far=1)
    g.pipe([(0, r * 1.12, 0), (.05, r * .7, 0), (.12, r * .52, 0), (.42, r * .36, 0), (.36, r * .18, 0), (-.05, r * .12, 0), (-.30, r * .26, 0)], [.05, .05, .07, .09, .09, .07, .02], 7, "steel", TIN)


def bent(q, n=4):  # a round line through a few points
    q = np.asarray(q, float); e = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); o = []
    for i in range(len(q) - 1):
        a, b, c, d = e[i:i + 4]
        for t in np.arange(n) / n: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [q[-1]])


def torn_fence(g, x0, x1, ground, h, hole=None, w=1.1, tint=(.62, .30, .28), seed=4):
    """The fair's back wall: boards side by side from x0 to x1; ground(x), h(x): the snow and the height over it. hole (x, y, r): broken through round, as big as the moon that did it."""
    rs = np.random.default_rng(seed); x = x0; n = int(round((x1 - x0) / w)); w = (x1 - x0) / n
    for k in range(n):
        x = x0 + w * k; m = x + w / 2; y0, y1 = ground(m) - .9, ground(m) + h(m) + rs.uniform(-.30, .35); t = tuple(np.array(tint) * rs.uniform(.75, 1.25)); parts = [(y0, y1, 0, 0)]
        if hole and abs(m - hole[0]) < hole[2]: c = math.sqrt(hole[2] ** 2 - (m - hole[0]) ** 2); a, b = hole[1] - c, hole[1] + c; parts = ([(y0, a + rs.uniform(-.9, .2), 0, 1)] if a > y0 + 1.0 else []) + ([(b + rs.uniform(-.3, .9), y1, 1, 0)] if y1 - b > 1.2 else [])
        for lo, hi, j0, j1 in parts:
            q0, q1 = rs.uniform(-.8, .8, 2) * j0, rs.uniform(-.8, .8, 2) * j1; mid0, mid1 = (lo + rs.uniform(-.3, 1.4)) if j0 else lo, (hi - rs.uniform(-.3, 1.4)) if j1 else hi + .4
            g.slab([(x - .04, lo + q0[0]), (m, mid0), (x + w + .04, lo + q0[1]), (x + w + .04, hi + q1[0]), (m, mid1), (x - .04, hi + q1[1])], .13, "planks", t, t, .02, z=(k % 2) * .06 + rs.uniform(-.04, .04) * .3)
            if not j1 and k % 4: g.pipe([(x + .08, hi + .08, .06), (m, hi + .44, .06), (x + w - .08, hi + .08, .06)], .12, 5, "snow", W1, flat=.8)
    m = max(2, int((x1 - x0) / 6)); X = lin(x0, x1, m + 1)
    for p, q in zip(X[:-1], X[1:]):  # rails and struts behind
        c = (p + q) / 2
        for f in (.12, .5, .88):
            y = [ground(e) + h(e) * f for e in (p, q)]
            if hole and any((e - hole[0]) ** 2 + (yy - hole[1]) ** 2 < (hole[2] + .8) ** 2 for e, yy in ((p, y[0]), (c, sum(y) / 2), (q, y[1]))): continue
            g.box((c, sum(y) / 2, .34), (math.hypot(q - p, y[1] - y[0]), .30, .22), "beam", tuple(np.array(tint) * .8), rz(math.degrees(math.atan2(y[1] - y[0], q - p))), .02)
        if not hole or abs(p - hole[0]) > hole[2]: g.pipe([(p, ground(p) - 1.5, h(p) * .42), (p, ground(p) + h(p) * .72, .5)], .19, 5, "beam", (.5, .42, .40), False)


def backdrop(g, half, h, hole, foot):
    """A painted night sky on canvas, a round hole torn in its middle: the moon went through here."""
    hx, hy, r = hole; rs = np.random.default_rng(6); n = 48; T_ = np.radians(lin(-90, 270, n + 1)); rag = 1 + .05 * np.sin(T_ * 7) + rs.uniform(-.035, .06, n + 1); rag[-1] = rag[0]
    def edge(t):  # where the ray from the hole's middle meets the canvas' rim
        c, s = math.cos(t), math.sin(t); k = min([q for q in ((half - hx) / c if c > 1e-6 else 9e9, (-half - hx) / c if c < -1e-6 else 9e9, (h - hy) / s if s > 1e-6 else 9e9, (foot - hy) / s if s < -1e-6 else 9e9)]); return np.array([hx + c * k, hy + s * k])
    I = np.array([(hx + r * q * math.cos(t), hy + r * q * math.sin(t)) for t, q in zip(T_, rag)]); O = np.array([edge(t) for t in T_]); rows = [np.column_stack([I * (1 - q) + O * q, .5 * np.sin(I[:, 0] * .5 + q * 5) * q * (1 - q)]) for q in lin(0, 1, 7)]
    with g.lit(.10): g.skin(rows, "night", (1.9, 1.8, 2.3), u=lin(0, 13, n + 1), both=True, fold=True)
    for k in range(0, n, 2):  # rags of canvas hang from the edge
        a, b = np.array([*I[k], 0.0]), np.array([*I[k + 1], 0.0]); d = np.array([hx, hy, 0]) - a; d /= np.linalg.norm(d); L = rs.uniform(.8, 2.6); tip = (a + b) / 2 + d * L * .45 + [0, -L * .5, .9 * rs.choice((-1, 1))]
        for f in ((a, b, tip), (b, a, tip + [0, 0, .02])): g.poly2(f, "canvas", (.10, .14, .36), [0, 0, 1.0])
    for x in lin(-half, half, 7):
        if abs(x) > r * .5 or True: g.pipe([(x, h + .3, .2), (x * .98, h + 3.5, .4)], .05, 4, "steel", DARKP, False)
    g.pipe([(-half - 1, h + .2, .1), (half + 1, h + .2, .1)], .32, 8, "beam", (.9, .7, .5)); g.row([(hx + r * 1.10 * math.cos(t), hy + r * 1.10 * math.sin(t), -.25) for t in np.radians(lin(-20, 200, 34))], 1.1, WARM, .13, 1, far=1)


# ---- the pinball table -------------------------------------------------------
def star(g, r, c, z0, tint=GOLDP, points=5, inner=.44, glow=.7, up=.22):
    P = [(c[0] + r * (1 if k % 2 == 0 else inner) * math.sin(math.pi * k / points), c[1] + r * (1 if k % 2 == 0 else inner) * math.cos(math.pi * k / points)) for k in range(2 * points)]
    with g.lit(glow): [g.poly([(c[0], c[1], z0 - r * up), (*P[(k + 1) % (2 * points)], z0), (*P[k], z0)][::-1], "gold", tint) for k in range(2 * points)]


def mushroom(g, r, tint=REDP, lamp=AMBER, seed=0):
    """A bumper: lit drum, a rubber ring round its waist, a wide enamelled cap with a star on it."""
    g.turn([(r * .92, -1.6), (r * .92, .10), (r * .84, .30)], 20, "steel", TIN)
    with g.lit(.55): g.turn([(r * .70, .28), (r * .66, r * .40), (r * .72, r * .62)], 20, "canvas", tuple(np.array(lamp) * .9 + .1), tiles=4)
    for k in range(10): t = 2 * math.pi * k / 10; g.pipe([(r * .74 * math.cos(t), .25, r * .74 * math.sin(t)), (r * .72 * math.cos(t), r * .64, r * .72 * math.sin(t))], .07 * r / 3, 5, "gold", W1, False)
    g.turn([(r * .84, .30), (r * .98, .38), (r * 1.0, .62), (r * .96, .84), (r * .80, .92)], 24, "canvas", (.90, .16, .10))
    p = [(r * .72, r * .60), (r * 1.10, r * .62), (r * 1.20, r * .68), (r * 1.18, r * .76), (r * 1.0, r * .90), (r * .72, r * 1.02), (r * .38, r * 1.09), (0, r * 1.11)]
    g.turn(p[:4], 28, "carve", tiles=6); g.turn(p[3:], 28, "canvas", tint, tiles=4, tints=[[tint if (j // 2) % 2 else CREAM for j in range(29)] for _ in p[3:]])
    g.turn([(r * 1.02, r * .92), (r * .74, r * 1.09), (r * .42, r * 1.17), (0, r * 1.20)], 18, "snow", flute=lambda a, t: 1 + .10 * math.sin(a * 3 + seed) * (1 - t))
    g.row([(r * 1.215 * math.cos(t), r * .70, r * 1.215 * math.sin(t)) for t in np.radians(lin(0, 360, 41))], r * .20, lamp, .035 * r, 1, closed=True, far=1); g.pool((0, r * .5, -r * 1.7), lamp, 2.0, 6 * r)


def flipper(g, L=11.0, side=1, tint=REDP):
    """One of the two paddles at the way out: thick at its pivot, a rubber band round it. Points inwards."""
    R0, R1 = 1.55, .72; k = math.asin((R0 - R1) / L); o = [(R0 * math.cos(t), R0 * math.sin(t)) for t in lin(-math.pi / 2 + k, math.pi / 2 - k, 12)] + [(-L + R1 * math.cos(t), R1 * math.sin(t)) for t in lin(math.pi / 2 - k, 3 * math.pi / 2 + k, 9)]
    o = [(x * side, y) for x, y in o][::side]
    with g.at((0, 0, 0), 0, (90, 0)):  # lies flat: its front looks up
        g.slab(o, 1.5, "canvas", tint, (.90, .84, .72), .12, z=-1.5); c = np.mean(o, 0); q = [(c[0] + (x - c[0]) * 1.03, c[1] + (y - c[1]) * 1.10, -.75) for x, y in o]; g.pipe(q + [q[0]], .26, 6, "canvas", (.92, .20, .12), False); star(g, .9, (0, 0), -1.52)
    g.row([(x, 1.55, -y) for x, y in o], .8, AMBER, .10, 1, closed=True)
    A = np.array(o); g.pillow([[(side * -x, 1.50, zz * (1.1 - .05 * x)) for x in lin(.8, L - .6, 6)] for zz in (-.7, 0, .7)], .22, .06, seed=side + 3)


def coil(g, r, L, n=9, w=.30):  # the plunger's spring and knob, lying along z
    g.pipe([(r * math.cos(t), r * math.sin(t), L * t / (2 * math.pi * n)) for t in lin(0, 2 * math.pi * n, n * 12 + 1)], w, 6, "steel", TIN, False)
    g.pipe([(0, 0, -5), (0, 0, L + 1)], r * .30, 10, "steel", (.9, .9, 1)); g.ball((0, 0, -6.4), r * 1.15, "canvas", REDP, 16, 9); g.pipe([(0, 0, -5.2), (0, 0, -4.7)], r * .62, 12, "gold")


def slingshot(g, side=1):
    """The three-cornered kicker above a flipper."""
    o = [(-2.6, -5.5), (2.4, -2.0), (2.4, 5.5), (-.6, 5.5)]; o = [(x * side, y) for x, y in o][::side]
    with g.at((0, 0, 0), 0, (90, 0)): g.slab([(x, y) for x, y in o], 2.6, "panel", W1, REDP, .2, z=-1.7)
    for x, y in o: g.turn([(.55, 0), (.55, 1.9), (.34, 2.2), (0, 2.4)], 10, "gold", W1, (x, 0, -y))
    q = [(x * 1.16, 1.15, -y * 1.08) for x, y in o]; g.pipe(q + [q[0]], .20, 6, "canvas", CREAM, False); g.row([(x, 1.85, -y) for x, y in o], .7, AQUA, .09, 1, closed=True)


def score_board(g, w=46, h=11):
    """The painted back glass at the table's head: moons and stars, four dials that have stopped, two lamps left on."""
    o = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .72)] + [(w / 2 * math.cos(t), h * .72 + h * .34 * math.sin(t)) for t in np.radians(lin(8, 172, 21))] + [(-w / 2, h * .72)]
    g.slab(o, .9, "night", (1.7, 1.6, 2.1), GOLDP, .12, edge_strip="gold"); g.pipe([(x, y, -.05) for x, y in o] + [(*o[0], -.05)], .34, 7, "gold", W1, False)
    g.row([(x * .985, y * .975 + .15, -.42) for x, y in o], .85, None, .13, 1, colours=[AMBER, AQUA, ROSE], closed=True, far=1)
    for k, x in enumerate((-11.4, -3.8, 3.8, 11.4)):
        g.slab([(x - 2.7, 1.5), (x + 2.7, 1.5), (x + 2.7, 6.3), (x - 2.7, 6.3)], .3, "beam", GOLDP, W1, .1, z=-.34, edge_strip="gold")
        with g.lit(.8): g.slab([(x - 2.25, 1.95), (x + 2.25, 1.95), (x + 2.25, 5.85), (x - 2.25, 5.85)], .1, "canvas", (1.0, .84, .58), W1, .03, z=-.42, back=False); g.poly([(x - 2.25, 3.86, -.45), (x - 2.25, 3.94, -.45), (x + 2.25, 3.94, -.45), (x + 2.25, 3.86, -.45)][::-1], "beam", INK)
        n = (0, 7, 7, 7)[k]  # a clock face of numbers would be words: pips tell the score instead
        for j in range(max(1, n)): a = 2 * math.pi * j / max(1, n - 1) if j else 0; q = .62 if j else 0; star(g, .52, (x + 1.5 * q / .62 * math.sin(a) * .92, 3.9 + 1.35 * q / .62 * math.cos(a)), -.47, (.85, .10, .08), 5, .44, .2, .06)
    for s in (-1, 1): roundel(g, 0 if s < 0 else 2, 2.5, (s * 18.6, 5.2, -.45), False)
    for x in (-15, -5, 5, 15): g.pool((x, 5, -6), (AQUA, AMBER)[abs(int(x)) % 2 == 0], 2.6, 30)
    for x in (-w * .455, w * .455): g.pipe([(x, -18, 1.4), (x, h * .85, .95)], .62, 9, "steel", (.45, .46, .60)); g.pipe([(x, -18, 7.0), (x, h * .55, 1.3)], .36, 6, "steel", (.45, .46, .60))


# ---- tin ducks ---------------------------------------------------------------
DUCK = [(-2.05, .10), (-1.2, -.28), (.1, -.40), (1.25, -.18), (1.95, .45), (2.45, 1.35), (1.85, 1.18), (1.25, 1.28), (.55, 1.42), (-.10, 1.40), (-.42, 1.72), (-.30, 2.15), (-.38, 2.62), (-.78, 2.98), (-1.30, 3.02), (-1.74, 2.74), (-1.90, 2.36), (-2.62, 2.12), (-2.58, 1.92), (-1.86, 1.94), (-1.62, 1.66), (-1.72, 1.30), (-2.16, .86)]
def tin_duck(g, s=1.0, tint=LEMON, mirror=1, hit=False):
    """A shooting gallery duck cut out of tin, painted on its front, a rod and a hinge behind it."""
    o = [(x * mirror, y) for x, y in DUCK][::mirror]
    with g.at((0, 0, 0), scale=s):
        p = np.array(o); c = np.stack([p * .75 + np.roll(p, -1, 0) * .25, p * .25 + np.roll(p, -1, 0) * .75], 1).reshape(-1, 2)
        with g.only(NEAR): g.slab(c, .14, "canvas", tint, TIN, .05, edge_strip="steel")
        with g.only(MID | FAR | VAST): g.slab(o, .14, "canvas", tint, TIN, .05, edge_strip="steel")
        X = lambda x: x * mirror
        wing = [(-.75, .55), (-.1, .18), (.8, .30), (1.5, .85), (.75, .98), (.05, 1.02), (-.55, .92)]; g.slab([(X(x), y) for x, y in wing][::mirror], .10, "canvas", tuple(np.array(tint) * .72), tuple(np.array(tint) * .5), .04, z=-.10, back=False)
        g.slab([(X(x), y) for x, y in [(-1.88, 1.98), (-1.84, 2.32), (-2.60, 2.10), (-2.56, 1.94)]][::mirror], .10, "canvas", (.95, .28, .04), (.7, .2, .03), .02, z=-.07, back=False)
        for r, t in ((.52, REDP), (.34, CREAM), (.17, REDP)): g.poly([(x, y, -.12 - .03 * (.6 - r)) for x, y, _ in disc((X(.1), .62), r, 14)][::-1], "canvas", t) if hit else None
        g.poly([(x, y, -.03) for x, y, _ in disc((X(-1.22), 2.45), .17, 10)][::-1], "canvas", CREAM); g.poly([(x, y, -.05) for x, y, _ in disc((X(-1.27), 2.45), .09, 8)][::-1], "steel", INK)
        g.pipe([(0, -1.6, .25), (0, 1.7, .20)], .09, 6, "steel", DARKP); g.pillow([[(X(x), y, z) for x, y in ((-.62, 3.02), (-1.05, 3.10), (-1.5, 2.94))] for z in (-.02, .16)], .14, .05, seed=2); g.pillow([[(X(x), y, z) for x, y in ((.1, 1.44), (.9, 1.38), (1.7, 1.22))] for z in (-.02, .16)], .15, .05, seed=3)


def wave_board(g, x0, x1, ground, top=1.5, tint=(.06, .30, .52), seed=0, amp=.55, wave=5.4):
    """A painted board of waves, the crest cut out in curls and gilded, on the snow from x0 to x1."""
    n = max(4, int((x1 - x0) / .9)); X = lin(x0, x1, n + 1); G_ = np.array([ground(x) for x in X]); up = np.array([top + amp * abs(math.sin(math.pi * x / wave + seed)) ** .7 for x in X]); A = np.column_stack([X, G_ - 1.0, 0 * X]); B_ = np.column_stack([X, G_ + up, 0 * X])
    for z, f in ((0, False), (.16, True)): g.skin([A[::-1] + [0, 0, z], B_[::-1] + [0, 0, z]] if not f else [A + [0, 0, z], B_ + [0, 0, z]], "siding", tint)
    g.skin([B_[::-1] + [0, .02, .20], B_[::-1] + [0, .16, .08], B_[::-1] + [0, .02, -.06], B_[::-1] + [0, -.22, -.05]], "gold", W1, u=X[::-1] / 4, flip=True); g.row(B_ + [0, -.42, -.10], .8, AQUA, .085, 1)
    for e, w in ((0, 1), (-1, -1)): g.poly([A[e], A[e] + [0, 0, .16], B_[e] + [0, 0, .16], B_[e]][::w], "siding", tint)


def popgun(g, L=4.6):  # a cork gun on its stand, pointed at the ducks
    g.turn([(.5, -.5), (.4, .2), (.16, .5), (.13, 1.5), (.24, 1.6)], 9, "steel", DARKP)
    with g.at((0, 1.75, 0), 0, (6, 0)): g.pipe([(0, 0, -L * .15), (0, 0, L * .25), (0, 0, L * .8)], [.20, .22, .17], 9, "steel", TIN); g.pipe([(0, 0, L * .78), (0, 0, L * .84)], .24, 9, "gold"); g.pipe([(0, -.02, -L * .12), (0, -.18, -L * .32), (0, -.34, -L * .52)], [.20, .24, .36], 8, "beam", (.86, .36, .20)); g.pipe([(0, 0, L * .82), (0, 0, L * .93)], [.15, .12], 8, "canvas", (.80, .56, .34)); g.pipe([(.13, .28, .1), (0, .33, .1), (-.13, .28, .1)], .03, 4, "steel", TIN)


# ---- the puppet stage --------------------------------------------------------
def drape(g, x0, x1, y0, y1, tint=REDP, folds=9, tied=0.0, z=0.0, both=True, gold=True, hem=.21):
    """A curtain in folds; tied 0..1: how far a cord pulls its lower half aside to x0."""
    n = folds * 6; T_ = lin(0, 1, n + 1); rows = []
    for k, t in enumerate(lin(0, 1, 9)):  # from the hem up
        pull = tied * (math.exp(-((t - .34) / .20) ** 2) * .62 + .30 * (t < .34) * (1 - t / .34) * .0 + (1 if t < .34 else math.exp(-((t - .34) / .30) ** 2)) * hem); x = x0 + (x1 - x0) * T_ * (1 - pull); d = .10 * abs(x1 - x0) / folds * 3.0 * (1 - .35 * t); rows.append(np.column_stack([x, y0 + (y1 - y0) * t + 0 * x, z + d * np.sin(T_ * folds * 2 * math.pi)]))
    rows = np.array(rows); g.skin(rows[:, ::-1] if x1 > x0 else rows, "canvas", tint, both=both, tints=[[tuple(np.array(tint) * (1.15 + .55 * math.sin(T_[j] * folds * 2 * math.pi + math.pi))) for j in range(n + 1)] for _ in range(9)])
    if gold: g.skin([rows[0] + [0, -.05, -.02], rows[0] + [0, .55, -.02]], "gold", W1, both=True)
    if tied: p = rows[3]; g.pipe(p[::6] + [0, 0, -.10], .16, 6, "gold", W1)


def proscenium(g, half=31.0, h=24.0, foot=lambda x: 0.0):
    """The stage's gilded frame: two columns with masks, a swung head with a lit moon in its middle."""
    for s in (-1, 1):
        y = foot(s * half); g.turn([(3.0, y - 2), (3.0, y + 1.6), (2.4, y + 2.0)], 14, "panel", W1, (s * half, 0, 0), tiles=6); g.turn([(2.0, y + 2.0), (1.7, h * .5), (1.6, h * .84)], 14, "stripeb", W1, (s * half, 0, 0), flute=lambda a, t: 1 + .06 * abs(math.cos(a * 5))); g.turn([(1.6, h * .83), (2.6, h * .90), (2.9, h * .97), (2.5, h)], 14, "carve", W1, (s * half, 0, 0), tiles=6); g.turn([(2.95, h * .985), (2.2, h * 1.03), (0, h * 1.05)], 14, "snow", W1, (s * half, 0, 0))
        g.row([(s * half + 1.85 * math.cos(a * 7), y + 2.4 + a * (h * .80 - y - 2.4), 1.85 * math.sin(a * 7)) for a in lin(0, 1, 40)], .8, WARM, .11, 1, far=1); roundel(g, 3 if s < 0 else 2, 2.0, (s * half, h * .62, -1.95), False)
    X = lin(-1, 1, 33); low = np.array([[x * half, h * .80 + 2.4 * math.cos(x * math.pi / 2) ** .8 + .7 * abs(math.sin(x * math.pi * 4)), 0] for x in X]); top = np.array([[x * half * 1.03, h * .98 + 5.4 * math.cos(x * math.pi / 2) ** 2.6 + .8 * abs(math.cos(x * math.pi * 3)), 0] for x in X])
    for z, wind in ((-.8, True), (.8, False)):
        q = [low * (1 - t) + top * t + [0, 0, z] for t in (0, .18, .82, 1)]
        for a, b, st, n in ((q[0], q[1], "bead", 13), (q[1], q[2], "siding", 9), (q[2], q[3], "carve", 13)): g.skin([a, b], st, (.34, .03, .07) if st == "siding" else W1, u=lin(0, n, 33), flip=wind)
    g.skin([low + [0, 0, -.8], low + [0, 0, .8]], "gold", u=lin(0, 13, 33)); g.pillow([[top[k] + [0, 0, z] for k in range(33)] for z in (-.8, 0, .8)], .6, .2, seed=6); g.row(low + [0, .7, -.98], .75, AMBER, .13, 1, far=1); g.row(top + [0, -.5, -.98], .75, AMBER, .13, 1, far=1)
    with g.at((0, h * .98 + 1.2, -1.2)): moon(g, 2.6)
    for x in (-20, -7, 7, 20): g.pool((x, h * .7, -5), WARM, 2.4, 32)


def flat(g, outline, tint, edge=GOLDP, z=0.0, strip="canvas", lamps=None, props=True):
    """A painted piece of scenery: a board cut to a shape, braced from behind."""
    g.slab(outline, .22, strip, tint, edge, .06, z=z, edge_strip="beam"); o = np.array(outline); lo, hi = o.min(0), o.max(0)
    if lamps: g.row([(x, y - .3, z - .10) for x, y in outline if y > lo[1] + .3 * (hi[1] - lo[1])], .9, lamps, .09, 1, far=2)
    if props:
        for x in lin(lo[0] + .25 * (hi[0] - lo[0]), hi[0] - .25 * (hi[0] - lo[0]), max(2, int((hi[0] - lo[0]) / 7))): g.pipe([(x, lo[1], z + 2.6), (x, lo[1] + .55 * (hi[1] - lo[1]), z + .28)], .10, 4, "beam", (.7, .6, .5), False)


def hills(w, h, n, seed, low=-2.0): r = np.random.default_rng(seed); a, b, c = r.uniform(0, 6, 3); X = lin(-w / 2, w / 2, n); return [(-w / 2, low), (w / 2, low)] + [(x, h * (.62 + .22 * math.sin(x * .21 + a) + .16 * math.sin(x * .47 + b))) for x in X[::-1]]
def paper_fir(w, h, tiers=4):
    R_ = [(w * .06, -1.5), (w * .06, h * .10)]
    for k in range(tiers): R_ += [(w / 2 * (1 - k / tiers) + w * .04, h * (.10 + .86 * k / tiers)), (w / 2 * (1 - (k + 1) / tiers) * .62 + w * .02, h * (.10 + .86 * (k + .86) / tiers))]
    return R_ + [(0, h)] + [(-x, y) for x, y in R_[::-1]]


def puppet(g, H=20.0):
    """The jester on its strings: jointed limbs of painted wood, a cap with bells. Its feet hang at 0, its hands and knees are pulled up unevenly."""
    s = H / 10.0
    with g.at(scale=s):
        half = lambda y0, y1, r0, r1, l, r_: [g.turn([(r0, y0), ((r0 + r1) / 2 * 1.04, (y0 + y1) / 2), (r1, y1)], 14, "canvas", t, arc=a) for a, t in (((-90, 90), l), ((90, 270), r_))]
        half(3.85, 6.55, 1.15, .82, REDP, YELP); g.turn([(1.55, 3.55), (1.18, 3.95), (1.10, 4.2)], 14, "stripeb", tiles=3)  # body and its skirt
        skirt(g, 1.58, 3.62, .55, 9, "roof", sides=14); g.turn([(1.35, 6.35), (1.42, 6.62), (.5, 6.9)], 16, "canvas", CREAM, flute=lambda a, t: 1 + .14 * math.cos(a * 8))
        for y in (4.7, 5.3, 5.9): g.ball((0, y, -1.02 + (y - 4.7) * .13), .15, "gold", W1, 7, 5)
        with g.at((0, 7.75, 0), 14, (9, 7)):  # head
            g.ball((0, 0, 0), .98, "canvas", (.98, .78, .62), 16, 10, (.92, 1.06, .95)); g.ball((0, -.08, -1.0), .23, "canvas", (.92, .22, .16), 8, 6)
            for e in (-1, 1):
                g.ball((e * .34, .24, -.84), .17, "canvas", CREAM, 8, 6, (1, 1.25, .5)); g.ball((e * .34, .20, -.93), .085, "steel", INK, 6, 4, (1, 1.2, .5)); g.ball((e * .55, -.28, -.72), .19, "canvas", (.95, .36, .32), 8, 5, (1, .8, .35)); g.pipe([(e * .52, .56, -.75), (e * .34, .64, -.76), (e * .18, .56, -.80)], .035, 4, "beam", (.24, .08, .05))
                g.pipe([(e * .30, .72, 0), (e * .95, 1.35, .05), (e * 1.62, 1.28, .05), (e * 1.92, .72, .05)], [.62, .48, .28, .09], 9, "canvas", (REDP, YELP)[e > 0]); g.ball((e * 1.94, .60, .05), .17, "gold", W1, 8, 6)
            g.pipe([(-.46, -.42, -.74), (-.20, -.62, -.80), (.2, -.62, -.80), (.46, -.42, -.74)], .05, 5, "beam", (.50, .06, .06)); g.pipe([(0, .75, .05), (0, 1.55, .22), (.18, 2.05, .55)], [.55, .34, .09], 9, "canvas", TEALP); g.ball((.18, 2.08, .62), .17, "gold", W1, 8, 6)
        hands = []
        for e, up_, fw in ((-1, 7.6, -1.5), (1, 5.9, -1.9)):  # arms
            a, b, c = np.array([e * .95, 6.2, 0]), np.array([e * 2.05, (6.2 + up_) / 2 - .9, -.5]), np.array([e * 2.7, up_, fw]); g.ball(a, .34, "canvas", CREAM, 8, 5); g.pipe([a, a * .5 + b * .5, b], [.30, .27, .22], 8, "canvas", (YELP, REDP)[e > 0]); g.ball(b, .22, "beam", (.8, .5, .3), 7, 5); g.pipe([b, b * .5 + c * .5, c], [.21, .24, .34], 8, "canvas", (REDP, YELP)[e > 0]); g.ball(c, .34, "canvas", CREAM, 8, 6); hands.append(c)
            for q in (-.28, 0, .28): g.pipe([c, c + [q, .42 - abs(q) * .3, -.14]], [.11, .07], 5, "canvas", CREAM)
            g.pipe([c + [0, .45, -.1], c + [0, .55, -.14]], .03, 3, "gold")
        knees = []
        for e, kn, ft in ((-1, (-.75, 2.45, -1.35), (-.8, .95, -.6)), (1, (.72, 1.95, -.25), (.85, .10, .25))):  # legs
            a, b, c = np.array([e * .55, 3.7, 0]), np.array(kn), np.array(ft); g.pipe([a, b], [.36, .27], 8, "canvas", (YELP, REDP)[e > 0]); g.ball(b, .27, "beam", (.8, .5, .3), 7, 5); g.pipe([b, c], [.25, .19], 8, "stripeb", W1); knees.append(b); d = c + [0, -.10, 0]; g.pipe([d + [0, .1, .25], d + [0, -.02, -.25], d + [0, .02, -.85], d + [0, .42, -1.25], d + [0, .72, -1.05]], [.24, .30, .24, .13, .05], 7, "canvas", (TEALP, PLUMP)[e > 0]); g.ball(d + [0, .78, -1.0], .13, "gold", W1, 6, 5)
    return [np.array(q) * s for q in (*hands, *knees, (-.8, 8.6, 0), (.8, 8.6, 0))]


def shell(g, col=AMBER):  # a footlight in its scallop
    g.skin([[(.62 * k * math.cos(t), .05 + .70 * k * math.sin(t) + .0, .38 - .42 * (1 - k) - .10 * abs(math.cos(t * 5)) * k) for t in np.radians(lin(8, 172, 26))] for k in (.15, .4, .7, .9, 1)], "gold", W1, both=True)
    with g.lit(1.0): g.ball((0, .22, -.02), .15, "canvas", col, 7, 5)
    g.lamp((0, .24, -.06), col, .26, 0, 0, 7)


# ---- swans, hearts -----------------------------------------------------------
def heart(r, n=24, c=(0, 0)): return [(c[0] + r * 16 * math.sin(t) ** 3 / 16, c[1] + r * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in -lin(math.pi, 3 * math.pi, n + 1)[:-1]]


def swan(g, tint=(.96, .95, .98), seat=True):
    """A swan boat: hull with folded wings, a long neck, a red bench behind it."""
    U = (0, 1, 0); loft(g, [((0, .55, -2.6), (0, 0, 1), U, .25, .30), ((0, .50, -2.1), (0, 0, 1), U, .85, .72), ((0, .45, -1.0), (0, 0, 1), U, 1.28, .92), ((0, .45, .4), (0, 0, 1), U, 1.32, .92), ((0, .62, 1.6), (0, .2, 1), U, .95, .70), ((0, 1.10, 2.5), (0, .5, 1), U, .36, .28), ((0, 1.45, 2.9), (0, .6, 1), U, .08, .08)], 14, "canvas", tint)
    N = [(0, .9, -2.2), (0, 1.7, -2.75), (0, 2.7, -2.70), (0, 3.6, -2.25), (0, 4.35, -2.15), (0, 4.75, -2.55), (0, 4.62, -2.98)]; g.pipe(N, [.62, .46, .34, .28, .27, .33, .26], 11, "canvas", tint); g.pipe([(0, 4.60, -3.05), (0, 4.42, -3.45), (0, 4.28, -3.72)], [.20, .14, .05], 7, "canvas", (.98, .45, .06)); g.ball((0, 4.80, -3.0), .13, "steel", INK, 6, 4)
    for e in (-1, 1):
        g.ball((e * .25, 4.76, -2.86), .07, "steel", INK, 5, 4)
        for k, (a, b) in enumerate(((2.5, 1.9), (2.2, 1.45), (1.8, 1.0))):  # three layers of feathers, each a full round body
            q = []
            for t in lin(0, 1, 9): hh = .5 * b * math.sin(math.pi * min(.985, .13 + .87 * t)) ** .65; q.append(((e * (1.02 + .13 * k + .14 * math.sin(math.pi * t)), .50 + .22 * k + .55 * t + hh, -1.75 + a * 1.55 * t), (0, .25, 1), U, .10 + .16 * math.sin(math.pi * min(.97, .12 + .88 * t)), hh))
            loft(g, q, 10, "canvas", tuple(np.array(tint) * (1 - .05 * k)))
    if seat: g.box((0, 1.10, .55), (1.7, .30, .9), "canvas", REDP, None, .08); g.box((0, 1.65, 1.05), (1.8, 1.0, .25), "canvas", REDP, rx(-14), .08); g.pillow([[(x, 1.27, z) for x in (-.7, 0, .7)] for z in (.2, .55, .9)], .20, .05, seed=1)
    g.pillow([[(x, 1.28, z) for x in (-.7, 0, .7)] for z in (-1.7, -1.1, -.4)], .24, .10, seed=2); g.turn([(.10, 4.95), (.30, 5.08), (.26, 5.18), (.36, 5.42)], 8, "gold", W1, (0, .02, -2.45)); g.row([(1.36 * math.cos(t), .62, -.3 + 2.3 * math.sin(t)) for t in np.radians(lin(-150, 150, 19))], .7, ROSE, .07, 1)


def lantern(g, r=.5, col=ROSE, tint=(1.0, .36, .52)):
    with g.lit(.9): g.turn([(r * .35, -r * 1.05), (r * .85, -r * .62), (r, 0), (r * .85, r * .62), (r * .35, r * 1.05)], 10, "canvas", tint, flute=lambda a, t: 1 + .03 * math.cos(a * 10))
    for y in (-1.05, 1.05): g.turn([(r * .38, y * r - .05), (r * .40, y * r + .05), (0, y * r + .07 * (1 if y > 0 else -1))], 8, "gold")
    g.pipe([(0, -r * 1.1, 0), (0, -r * 1.7, 0)], [.05, .01], 4, "gold"); g.lamp((0, 0, 0), col, r * 1.2, 0, 0, 7)


def heart_rib(g, w=9.6, h=11.5, y0=-1.0, col=(ROSE, WARM), t=.42, glow=.16):
    """A heart-shaped arch to ride through: its tip is in the snow, its two bows overhead."""
    H = np.array(heart(1.0, 40)); H = (H - [0, H[:, 1].min()]) / [np.ptp(H[:, 0]) / 2, np.ptp(H[:, 1])]; P = [(x * w * (.80 + .35 * min(1, y * 1.6)), y0 - 6.5 + y * (h + 6.5 - y0), 0) for x, y in H]; P = [p for p in P if p[1] > y0 - .8]; k = next((i for i in range(len(P)) if abs(P[i][0] - P[i - 1][0]) > w * .8), 0); P = P[k:] + P[:k]
    with g.lit(glow): g.pipe(P, t, 8, "canvas", (.95, .16, .34))
    g.pipe([(x, y, -.02) for x, y, _ in P], t * .5, 6, "gold", W1, flat=2.3); g.row([(x * .965, y - .12, -t) for x, y, _ in P], .75, None, .10, 1, colours=list(col), far=1); return P


def pavilion(g, r=4.4):  # the garden's little temple, with a cupid's bow on top
    g.turn([(r * 1.2, -1.8), (r * 1.2, .1), (r * 1.1, .35), (0, .38)], 16, "stone", (.95, .92, 1.0))
    for k in range(8): t = 2 * math.pi * (k + .5) / 8; g.turn([(.34, .35), (.30, .6), (.24, .8), (.21, 4.4), (.34, 4.7)], 9, "canvas", CREAM, (r * .92 * math.cos(t), 0, r * .92 * math.sin(t)))
    g.turn([(r * .78, 4.7), (r * 1.08, 4.75), (r * 1.10, 5.3), (r * 1.16, 5.45)], 24, "carve", tiles=6); onion(g, 5.3, r * 1.05, 4.0, "stripeb", 8, lamps=ROSE, sides=17); g.turn([(.9, .38), (.7, .8), (.35, 1.2), (.55, 2.0), (1.3, 2.3), (1.35, 2.5)], 12, "stone", (.95, .92, 1)); g.turn([(1.3, 2.42), (.7, 2.85), (0, 3.0)], 12, "snow"); g.pool((0, 4.0, 0), ROSE, 2.0, 15); g.row([(r * 1.13 * math.cos(t), 4.7, r * 1.13 * math.sin(t)) for t in np.radians(lin(0, 360, 33))], .6, ROSE, .08, 1, closed=True)


# ---- the house of cards --------------------------------------------------------
def pip(kind, r, c=(0, 0)):
    n = 18 if r < .7 else 36  # a big one is ridden past at arm's length: no corners
    if kind == 0: return heart(r, n, (c[0], c[1] + r * .1))
    if kind == 1: return [(c[0], c[1] - r * 1.1), (c[0] + r * .80, c[1]), (c[0], c[1] + r * 1.1), (c[0] - r * .80, c[1])]
    if kind == 2: return [(c[0] - x, c[1] - y + r * .16) for x, y in heart(r * .86, n)] + []
    o = []  # club: three leaves
    for a in (-30, 90, 210): m = (c[0] + r * .46 * math.cos(math.radians(a)), c[1] + r * .46 * math.sin(math.radians(a)) + r * .05); o += arc_pts(*m, r * .46, a - 105, a + 105, 7 if n == 18 else 15)
    return o


def card(g, w=7.0, h=10.0, suit=0, value=5, court=None, back=REDP, snow=True):
    """One playing card, standing on its lower edge at 0; its front looks to -z, its back is patterned. court: 0-3 = moon, ghost, owl or fox instead of pips."""
    R_ = w * .09; o = arc_pts(w / 2 - R_, R_, R_, -90, 0, 4) + arc_pts(w / 2 - R_, h - R_, R_, 0, 90, 4) + arc_pts(-w / 2 + R_, h - R_, R_, 90, 180, 4) + arc_pts(-w / 2 + R_, R_, R_, 180, 270, 4); col = (.80, .04, .06) if suit < 2 else INK
    g.slab(o, .16, "canvas", (1.02, .97, .88), GOLDP, .04, edge_strip="gold", back=False); z = -.02
    g.poly([(x, y, .16) for x, y in o], "canvas", (1.0, .95, .86)); i = w * .07; g.poly([(-w / 2 + i, i, .185), (w / 2 - i, i, .185), (w / 2 - i, h - i, .185), (-w / 2 + i, h - i, .185)], "carve", back, (1, 0, 0), scale=.5) if back else None
    P = lambda r, c, up=1: g.poly([(c[0] + (x - c[0]) * up, c[1] + (y - c[1]) * up, z) for x, y in pip(suit, r, c)][::-1], "canvas", col)
    for s in (-1, 1): P(w * .075, (s * w * .39, h / 2 + s * h * .40), s)
    if court is not None: roundel(g, court, w * .36, (0, h * .5, -.10), False); [P(w * .10, (s * w * .22, h * (.5 + .36 * s)), s) for s in (-1, 1)]
    else:
        L = {1: [(0, .5)], 2: [(0, .74), (0, .26)], 3: [(0, .78), (0, .5), (0, .22)], 5: [(-.2, .76), (.2, .76), (0, .5), (-.2, .24), (.2, .24)], 7: [(-.2, .78), (.2, .78), (-.2, .5), (.2, .5), (0, .64), (-.2, .22), (.2, .22)]}[value]
        with g.only(NEAR | MID): [P(w * (.24 if value == 1 else .125), (x * w, y * h), 1 if y >= .5 else -1) for x, y in L]
        with g.only(FAR | 8): P(w * .24, (0, h * .5))
    if snow: g.pillow([[(x, h, zz) for x in lin(-w * .44, w * .44, 5)] for zz in (-.02, .18)], .26, .08, seed=value + suit)


def card_tower(g, floors=4, w=6.0, h=8.6, seed=0, lean=17):
    """Cards leaning on each other in pairs, a lying card on every pair, one pair fewer on each floor."""
    r = np.random.default_rng(seed); H = h * math.cos(math.radians(lean)); step = 2 * h * math.sin(math.radians(lean)) + .7
    for f in range(floors):
        y = f * (H + .24); n = floors - f
        for k in range(n):
            x = (k - (n - 1) / 2) * step
            for s in (-1, 1):
                with g.at((x + s * (step / 2 - .3), y, 0), 90 * s, (lean, 0)), g.at((0, 0, 0), r.uniform(-2, 2)): card(g, w, h, int(r.integers(4)), int([1, 2, 3, 5, 7][r.integers(5)]), int(r.integers(4)) if r.random() < .25 else None, (REDP, BLUEP, TEALP)[(k + f) % 3], snow=False)
        if n > 1:
            for k in range(n - 1): g.box(((k - (n - 2) / 2) * step, y + H + .12, 0), (h * .92, .14, w), "canvas", (1.0, .95, .86), None, .03); g.pillow([[((k - (n - 2) / 2) * step + x * h * .42, y + H + .20, zz * w * .46) for x in (-1, 0, 1)] for zz in (-1, 0, 1)], .22, .10, seed=k + f)
    top = floors * (H + .24); g.row([(s * t * (floors * step / 2), (1 - t) * top + .3, -w * .52) for s in (-1, 1) for t in (lin(1, 0, 8) if s < 0 else lin(0, 1, 8))], 1.2, None, .11, 1, colours=[ROSE, WARM, VIOL], far=1); return top


# ---- the claw ------------------------------------------------------------------
def claw(g, r=6.0, held=True, rope=26.0):
    """The grab of the prize machine: three steel fingers round the moon, a polished drum, a chain up to its trolley."""
    if held:
        with g.at((0, 0, 0), 12, (4, 8)): full_moon(g, r * .92)
    for k in range(3):
        a = math.radians(90 + 120 * k); d = np.array([math.cos(a), 0, math.sin(a)]); q = [(.18, 1.35), (.62, 1.42), (1.10, .95), (1.22, .20), (1.06, -.55), (.66, -1.05), (.34, -1.02)]; q = bent(q, 4); g.pipe([d * r * x + [0, r * y, 0] for x, y in q], [r * w for w in np.interp(lin(0, 6, len(q)), range(7), (.085, .085, .080, .072, .064, .052, .030))], 10, "steel", TIN); g.ball(d * r * .62 + [0, r * 1.42, 0], r * .14, "gold", W1, 9, 6); g.pipe([d * r * .16 + [0, r * 1.95, 0], d * r * 1.02 + [0, r * 1.05, 0]], r * .035, 6, "steel", (.7, .72, .8))
    g.turn([(0, r * 1.15), (r * .34, r * 1.20), (r * .42, r * 1.38), (r * .42, r * 1.86), (r * .30, r * 2.05), (r * .10, r * 2.12)], 16, "steel", TIN); g.turn([(r * .44, r * 1.50), (r * .47, r * 1.56), (r * .47, r * 1.70), (r * .44, r * 1.76)], 16, "canvas", (.95, .62, .06)); g.row([(r * .49 * math.cos(t), r * 1.63, r * .49 * math.sin(t)) for t in np.radians(lin(0, 360, 17))], .8, AQUA, .12, 1, closed=True, far=1)
    g.pipe([(0, r * 2.05, 0), (0, r * 2.1 + rope * .5, 0), (0, r * 2.1 + rope, 0)], .17, 7, "canvas", (.42, .38, .36)); [g.turn([(.10, y - .16), (.30, y - .09), (.30, y + .09), (.10, y + .16)], 8, "gold", W1) for y in lin(r * 2.1 + 1.5, r * 2.1 + rope - 1.0, 9)]; g.pool((0, 0, -r * 1.6), WARM, 3.0, 40)


def big_bear(g, s, tint, belly, ribbon, look):  # a prize bear as big as a car: fewer corners the further off it is seen
    with g.only(NEAR): teddy(g, s, tint, belly, ribbon, look, 14)
    with g.only(MID): bear(g, s, tint, belly, ribbon, look)
    with g.only(FAR | VAST), g.at(scale=s): g.ball((0, .32, 0), .31, "canvas", tint, 5, 3, (1.15, 1.05, 1)); g.ball((0, .74, -.02), .25, "canvas", tint, 5, 3)


def plush(g, k, s, r):  # what fills a prize machine
    tint = [(.60, .34, .16), (.86, .80, .74), (.80, .42, .50), (.40, .56, .78), (.50, .36, .66), (.92, .66, .22)][k % 6]
    if k % 4 == 3:
        for grade, a, b in ((NEAR, 14, 9), (MID, 8, 5), (FAR | VAST, 5, 3)):
            with g.only(grade): g.ball((0, s * .42, 0), s * .46, "canvas", [REDP, YELP, TEALP, PINK][k % 4], a, b)
        with g.only(NEAR | MID): [g.pipe([(s * .465 * math.cos(t) * math.cos(a), s * .42 + s * .465 * math.sin(t), s * .465 * math.cos(t) * math.sin(a)) for t in np.radians(lin(-80, 80, 9))], s * .022, 4, "canvas", CREAM, False) for a in np.radians((0, 60, 120, 180, 240, 300))]
    else: big_bear(g, s, tint, (.95, .82, .62), (REDP, TEALP, YELP)[k % 3], r.uniform(-20, 20))


# ---- popcorn -------------------------------------------------------------------
def kernel(g, s=1.0, seed=0, lod=NEAR | MID | FAR):
    r = np.random.default_rng(seed); B_ = []
    for k in range(5): a = 2 * math.pi * k / 5 + r.uniform(-.3, .3); q = r.uniform(.42, .60) if k else .62; B_.append((((.42 * math.cos(a)) * s * (k > 0), (.40 + (.22 if k % 2 else 0)) * s, .42 * math.sin(a) * s * (k > 0)), q * s, [(1.05, .96, .74), (1.0, .88, .58), (1.08, 1.0, .82)][k % 3]))
    for grade, sides, rows in ((NEAR, 8, 5), (MID, 5, 3)):
        with g.only(lod & grade): [g.ball(c, q, "snow", col, sides, rows, (1, .86, 1)) for c, q, col in B_]
    with g.only(lod & NEAR): g.ball((.1 * s, .12 * s, -.3 * s), .28 * s, "canvas", (.80, .46, .10), 6, 4)
    with g.only(lod & FAR): g.ball((0, .45 * s, 0), .92 * s, "snow", (1.05, .95, .74), 5, 3, (1, .72, 1))


def popcorn_box(g, w=15.0, h=24.0, seed=0):
    """A striped box as big as a barn, on its side: its mouth looks downhill (+z), corn runs out of it."""
    k = .72; back, front = -h / 2, h / 2; S = lambda z, a: a * (w / 2) * (k + (1 - k) * (z - back) / h)
    prof = lambda z: [(S(z, x), S(z, y)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    for z0, z1 in ((back, front),):
        A, B_ = [np.array([[x, y, z] for x, y in prof(z)]) for z in (z0, z1)]
        for i in range(4): E = lambda Q: [Q[i] + (Q[i + 1] - Q[i]) * t for t in lin(0, 1, 9)]; g.skin([E(A), E(B_)], "roof", u=lin(0, 1.0, 9), both=True)
        [g.poly([A[k] for k in q], "canvas", REDP) for q in ((3, 2, 1, 0), (0, 1, 2, 3))]
    top = [np.array([S(front, x), S(front, y), front]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]
    for a, b in zip(top[:-1], top[1:]):  # its rim is cut in scallops
        t = lin(0, 1, 25)[:, None]; q = a + (b - a) * t; g.skin([q, q + np.column_stack([0 * t, 0 * t, 1.3 * np.abs(np.sin(t[:, 0] * math.pi * 4))[:, None] ** .7])], "canvas", CREAM, both=True); g.row(q + [0, 0, -.25], .8, AMBER, .12, 1, far=1)
    with g.at((0, S(0, 1) + .05, -2), 0, (90 - 7, 0)): roundel(g, 0, w * .27, (0, 0, 0), False)


def floss(g, h=9.0, tint=PINK, seed=0):
    """A candyfloss tree: a paper stick, sugar clouds wound round it."""
    r = np.random.default_rng(seed); g.pipe([(0, -1.2, 0), (0, h * .55, 0)], [h * .022, h * .034], 8, "stripeb", W1, twist=.8); n = 16; f = lambda a, t: 1 + .065 * math.sin(a * 2 + t * 5 + seed) + .055 * math.sin(a * 3 - t * 6 + seed * 2)  # soft waves only: anything quicker than the corners can follow shows as facets
    prof = [(h * .30 * math.sin(math.pi * min(1, .06 + .94 * t)) ** .55 * (1.04 - .46 * t) * (.90 + .17 * abs(math.sin(math.pi * (2.6 * t + .1)))), h * (.36 + .66 * t)) for t in lin(0, 1, n)]
    with g.lit(.10): g.turn(prof[:-1] + [(0, h * 1.02)], 28, "snow", tint, flute=f)
    g.turn([(p[0] * 1.03 + .03, p[1] + .12) for p in prof[10:-1]] + [(0, h * 1.05)], 28, "snow", W1, flute=lambda a, t: f(a, (10 + 5 * t) / 15)); g.row([(prof[i % n][0] * 1.06 * math.cos(i * 1.1), prof[i % n][1], prof[i % n][0] * 1.06 * math.sin(i * 1.1)) for i in range(1, n - 1)], 1.5, ROSE, .10, 1)


# ---- mirrors ---------------------------------------------------------------------
def mirror(g, w=4.2, h=8.0, moon_at=(.2, .62), bend=0.0, seed=0, snow=True):
    """A fairground glass in a gilded frame, both sides: night in it, and the moon, never where it is."""
    n = 14; o = [(-w / 2, .0), (w / 2, .0), (w / 2, h * .72)] + [(w / 2 * math.cos(t), h * .72 + h * .28 * math.sin(t)) for t in np.radians(lin(12, 168, n))] + [(-w / 2, h * .72)]
    if bend: o = [(x * (1 - bend * math.sin(math.pi * min(y / h, 1) * 2)), y) for x, y in o]
    c = np.array([0, h * .47]); q = [tuple(c + (np.array(p) - c) * (.90, .945)) for p in o]; m = np.array([moon_at[0] * w * .5, moon_at[1] * h]); R_ = w * .17
    for s in (-1, 1):
        z = s * .12; W_ = s
        for (a, b), (a1, b1) in zip(zip(o, q), zip(o[1:] + o[:1], q[1:] + q[:1])):
            f = [(*a, z * .6), (*a1, z * .6), (*b1, z), (*b, z)]; g.poly(f[::-1] if s < 0 else f, "gold", GOLDP, np.subtract(a1, a).tolist() + [0])
        with g.lit(.20): g.poly([(x, y, z * .98) for x, y in q][::W_], "night", (1.35, 1.55, 2.6))
        y0_ = q[0][1]; e_ = abs(q[0][0]) * .985; tilt = .05 * math.sin(seed * 2.1 + s); hill = [(x * e_, h * (.30 + tilt * x - .10 * x * x)) for x in lin(1, -1, 9)]
        for k, (fx, fh) in enumerate(((-.52 + .2 * math.sin(seed), .24), (.40, .17))): g.poly([(e_ * fx + x, h * .24 + max(y, 0), z * .98 + s * .008) for x, y in paper_fir(w * .25, h * (fh + .06), 5)][::W_], "canvas", (.03, .07, .12))
        with g.lit(.10): g.poly([(x, y, z * .98 + s * .016) for x, y in [(-e_, y0_ + .02), (e_, y0_ + .02)] + hill][::W_], "snow", (.50, .62, .98))
        with g.lit(.9): g.poly([(x * 1.0, y, z * .98 + s * .028) for x, y, _ in disc(m, R_, 28)][::W_], "canvas", (1.0, .80, .40))
        g.poly([(m[0] + x, m[1] + y, z * .98 + s * .040) for x, y in ((-.10 * w, -.02 * w), (-.055 * w, -.045 * w), (0, -.05 * w), (.055 * w, -.045 * w), (.10 * w, -.02 * w), (.05 * w, -.075 * w), (0, -.085 * w), (-.05 * w, -.075 * w))][::-W_], "beam", (.40, .14, .05))
    for a, b in zip(o, o[1:] + o[:1]): g.poly([(*b, -.072), (*b, .072), (*a, .072), (*a, -.072)], "gold", (.8, .7, .5))
    g.pipe([(x, y, 0) for x, y in o[2:-1]], .13, 6, "gold", W1); g.row([(x, y, -.20) for x, y in o[1:]], .62, None, .075, 1, colours=[VIOL, WARM], start=seed)
    if snow: g.pillow([[(x, y + .04, zz) for x, y in o[5:-4]] for zz in (-.10, .10)], .20, .08, seed=seed)


# ---- the great cannon ---------------------------------------------------------------
def cannon_shell(g, r0, r1, L, R_in, mouth=True, sides=24):
    """The barrel's outside, lying along z from 0 (breech) to L (muzzle), open at both ends for the ride inside: only its upper part shows, its foot is in the snow."""
    rows = [(0, r0 * .96), (.6, r0 * 1.06), (2.2, r0 * 1.06), (2.8, r0), (L * .22, r0 * .985), (L * .235, r0 * 1.05), (L * .26, r0 * 1.05), (L * .275, r0 * .97), (L * .56, (r0 + r1) / 2), (L * .575, (r0 + r1) / 2 * 1.06), (L * .60, (r0 + r1) / 2 * 1.06), (L * .615, (r0 + r1) / 2 * .98), (L * .92, r1), (L * .94, r1 * 1.10), (L * .975, r1 * 1.18), (L, r1 * 1.14)]; a = np.radians(lin(-28, 208, sides + 1))
    P = np.array([[(r * math.cos(t), r * math.sin(t), z) for t in a] for z, r in rows]); ring_ = {1, 2, 5, 6, 9, 10, 13, 14}
    for i in range(len(rows) - 1): g.skin(P[i:i + 2], "carve" if i in (1, 5, 9) else "gold", (1.05, .95, .80) if i in (1, 5, 9) else (.80, .62, .40), u=lin(0, 9, sides + 1), smooth=True)
    for e, z in ((0, 0.0), (-1, L)):  # both ends: a flat ring from the outside to the bore
        inn = np.array([(R_in * math.cos(t), R_in * 1.0 * math.sin(t), z) for t in a]); f = [P[e], inn]; g.skin(f if e else f[::-1], "carve", u=lin(0, 9, sides + 1)); g.row(inn * [1.06, 1.06, 1] + [0, 0, -.12 if e == 0 else .12], .8, (AMBER, ROSE)[e == 0], .13, 1, far=1)
    return P


def wheel_big(g, r=8.5, tint=REDP):  # a cannon's wheel in the y-z plane, thick enough to be seen from afar
    T_ = np.radians(lin(0, 360, 33)); g.pipe([(0, r * math.cos(t), r * math.sin(t)) for t in T_], .55, 7, "beam", tint, False); g.pipe([(0, (r + .55) * math.cos(t), (r + .55) * math.sin(t)) for t in T_], .28, 5, "steel", (.4, .4, .46), False, flat=2.0); g.pipe([(-1.2, 0, 0), (1.2, 0, 0)], r * .17, 12, "gold"); g.ball((-1.2, 0, 0), r * .13, "gold", W1, 9, 6); g.ball((1.2, 0, 0), r * .13, "gold", W1, 9, 6)
    for k in range(10): t = 2 * math.pi * k / 10; g.pipe([(0, r * .1 * math.cos(t), r * .1 * math.sin(t)), (0, r * .5 * math.cos(t), r * .5 * math.sin(t)), (0, r * .98 * math.cos(t), r * .98 * math.sin(t))], [.38, .26, .36], 7, "beam", tint, False)
    g.row([(-.5, r * .82 * math.cos(t), r * .82 * math.sin(t)) for t in T_], .9, AMBER, .10, 1, closed=True)
    g.pillow([[(x, (r + .75) * math.cos(t), (r + .75) * math.sin(t)) for t in np.radians(lin(-42, 42, 7))] for x in (-.5, 0, .5)], .30, .1, seed=2)


def crate(g, s=2.4, tint=(.92, .70, .46), mark=True, seed=0):
    """A powder crate: boards between corner posts, a painted star, rope handles."""
    h = s / 2
    with g.only(MID | FAR): g.box((0, h, 0), (s * 1.02, s * 1.0, s * 1.02), "planks", tint, None, 0)
    for yaw in (0, 90, 180, 270):
        with g.only(NEAR), g.at((0, h, 0), yaw):
            for k in range(4): g.box((0, -h + s * (k + .5) / 4, -h + .06), (s * .98, s * .235, .10), "planks", tint, None, 0)
            for e in (-1, 1): g.box((e * h * .93, 0, -h), (s * .10, s * 1.02, s * .10), "beam", tuple(np.array(tint) * .8), None, .02)
            if mark: star(g, s * .24, (0, 0), -h - .02, (.85, .08, .06), 5, .44, .05, .04)
    g.poly([(-h, s, -h), (-h, s, h), (h, s, h), (h, s, -h)], "planks", tint); g.pillow([[(x * h * .9, s, z * h * .9) for x in (-1, 0, 1)] for z in (-1, 0, 1)], .26, .12, seed=seed)


def shot_pile(g, r=1.5, n=4):  # cannonballs in a heap, snow on every one
    for lv in range(n):
        m = n - lv
        for i in range(m):
            for j in range(m):
                if 0 < i < m - 1 and j or (lv < n - 1 and j == m - 1 and 0 < i < m - 1): continue  # nobody sees the back ones
                c = np.array([(i - (m - 1) / 2) * 2 * r, r + lv * r * 1.42, (j - (m - 1) / 2) * 2 * r]); g.ball(c, r, "steel", (.22, .22, .30), 10, 6)
                if i in (0, m - 1) or j in (0, m - 1) or lv == n - 1: g.turn([(r * .80, r * .62), (r * .55, r * .90), (0, r * 1.08)], 10, "snow", W1, c)


# ---- small things that stand and lie beside the ways ------------------------------------------------------------------
def pole_bit(g, k=0):  # a carousel pole, still in the snow where it came down
    h = 4.2 + 1.1 * (k % 3); g.pipe([(0, -.8, 0), (0, h, 0)], .11, 7, "gold", twist=2.2); g.turn([(.11, h), (.26, h + .10), (.30, h + .34), (.16, h + .62), (0, h + .74)], 9, "gold"); g.lamp((0, h + .95, 0), (AMBER, WARM, ROSE)[k % 3], .15); g.turn([(.52, -.3), (.50, .10), (.34, .22), (.13, .30)], 10, "carve", tiles=2)
    f = [(.10, h - .3, 0), (.10, h - 1.3, 0), (1.5, h - .75, .1)]; g.poly(f[::-1], "canvas", (REDP, TEALP, YELP)[k % 3]); g.poly(f, "canvas", (REDP, TEALP, YELP)[k % 3])


def pin(g, k=0):  # a rubber post of the pinball table, lit from within
    col = (AMBER, AQUA, ROSE)[k % 3]; g.turn([(.62, -.8), (.62, .12), (.44, .26)], 12, "gold")
    with g.lit(.6): g.turn([(.36, .24), (.34, 1.15)], 12, "canvas", tuple(np.array(col) * .9 + .1))
    g.turn([(.36, 1.12), (.66, 1.22), (.72, 1.45), (.62, 1.68), (.36, 1.74)], 14, "canvas", (.90, .16, .10)); g.turn([(.40, 1.72), (.34, 2.0), (.16, 2.16), (0, 2.2)], 12, "gold"); g.pool((0, 1.4, -1.0), col, 1.1, 9)


def target(g, k=0):  # a tin target on its rod
    h = 2.3 + .5 * (k % 2); C = lambda r, n=20: [(r * math.cos(a), h + r * math.sin(a)) for a in lin(0, 2 * math.pi, n + 1)[:-1]]; g.pipe([(0, -.8, .12), (0, h, .12)], .07, 6, "steel", TIN); g.slab(C(1.15), .10, "canvas", CREAM, REDP, .03, edge_strip="steel")
    for j, (rr, c) in enumerate(((.92, REDP), (.62, CREAM), (.30, REDP))): g.poly([(x, y, -.03 - .025 * j) for x, y in C(rr, 18)][::-1], "canvas", c)
    g.row([(x, y, -.10) for x, y in C(1.06, 16)], .8, (AMBER, AQUA)[k % 2], .07, 1, closed=True); g.pillow([[(x, h + 1.12 - .30 * abs(x) ** 2, z) for x in (-.55, 0, .55)] for z in (-.02, .14)], .16, .05, seed=k)


def paper_star(g, k=0):  # a star cut out of board, from the stage's sky
    s = 1.5 + .3 * (k % 3); o = [((s if j % 2 == 0 else s * .42) * math.sin(j * math.pi / 5), s * .75 + (s if j % 2 == 0 else s * .42) * math.cos(j * math.pi / 5)) for j in range(10)][::-1]
    with g.lit(.12): g.slab(o, .14, "gold", (1.1, .95, .6), GOLDP, .04, edge_strip="beam")
    g.row([(x * .86, s * .75 + (y - s * .75) * .86, -.08) for x, y in o], .75, (WARM, VIOL, AQUA)[k % 3], .08, 1, closed=True); g.pipe([(0, -.6, .2), (0, s * .8, .2)], .06, 5, "beam", (.5, .36, .24))


def chips(g, k=0):  # a stack of the bank's chips, one of them leaning on it
    C = (REDP, BLUEP, GREENP, PLUMP, YELP); n = 3 + k % 4; y = -.15
    for j in range(n):
        a = k * 1.7 + j * 2.4; c = C[(j + k) % 5]; o = (.13 * math.sin(a), 0, .13 * math.cos(a)); g.turn([(1.02, y), (1.10, y + .05), (1.10, y + .29), (1.02, y + .34)], 18, "stripeb", tuple(np.array(c) * 1.2 + .1), o, tiles=6); y += .35
    g.turn([(1.02, y - .01), (.70, y + .015), (0, y + .02)], 18, "canvas", tuple(np.array(C[(n - 1 + k) % 5]) * 1.1)); g.pillow([[(x, y + .02, z) for x in (-.6, 0, .6)] for z in (-.6, 0, .6)], .20, .08, seed=k)
    with g.at((1.75, .62, -.3), 20 * (k % 3), (0, 68)): c = tuple(np.array(C[k % 5]) * 1.1 + .1); g.turn([(1.02, -.17), (1.10, -.12), (1.10, .12), (1.02, .17)], 24, "stripeb", c, tiles=6); [g.turn([(1.02, .17), (.74, .185), (.70, .15), (0, .15)] if e > 0 else [(0, -.15), (.70, -.15), (.74, -.185), (1.02, -.17)], 24, "canvas", c) for e in (-1, 1)]


def capsule(g, k=0):  # the ball a prize comes in, half sunk in
    s = .95 + .25 * (k % 3); c = (REDP, TEALP, YELP, PLUMP, BLUEP)[k % 5]
    with g.at((0, s * .62, 0), 37 * k, (24 - 11 * (k % 4), 16 * (k % 3) - 12)): g.turn([(0, -s)] + [(s * math.cos(a), s * math.sin(a)) for a in np.radians(lin(-78, 0, 7))], 16, "canvas", tuple(np.array(c) * 1.2)); g.turn([(s * 1.05, -.07), (s * 1.08, 0), (s * 1.05, .07)], 16, "gold"); g.turn([(s * math.cos(a), s * math.sin(a)) for a in np.radians(lin(0, 78, 7))] + [(0, s)], 16, "steel", (1.2, 1.15, 1.35)); g.turn([(.34 * s, .92 * s), (.28 * s, 1.02 * s), (0, 1.04 * s)], 10, "canvas", tuple(np.array(c) * 1.2))


def salute_gun(g, tint=REDP, k=0):  # a brass gun of the salute, its mouth up over the run
    with g.at((0, 1.75, 0), 0, (-24, 0)):
        g.pipe([(0, 0, z) for z in (1.6, 1.3, .9, .85, -.6, -.65, -.85, -.9, -2.5, -2.6, -2.9, -3.0)], [.10, .30, .62, .70, .60, .70, .70, .58, .46, .58, .60, .50], 14, "gold", (1.0, .85, .62)); g.ball((0, 0, 1.78), .20, "gold", W1, 8, 5)
        with g.lit(.8): g.pipe([(0, 0, -3.03), (0, 0, -3.01)], .36, 10, "canvas", (1.0, .55, .25))
    for s in (-1, 1):
        T_ = np.radians(lin(0, 360, 19)); g.pipe([(s * 1.0, 1.45 + 1.45 * math.cos(a), 1.45 * math.sin(a)) for a in T_], .15, 5, "beam", tint, False); g.ball((s * 1.0, 1.45, 0), .28, "gold", W1, 8, 5)
        for j in range(8): a = math.pi * j / 4; g.pipe([(s * 1.0, 1.45, 0), (s * 1.0, 1.45 + 1.36 * math.cos(a), 1.36 * math.sin(a))], .08, 4, "beam", tint, False)
        g.pipe([(s * .62, 1.5, -.4), (s * .5, .15, 3.3)], .16, 5, "beam", tint)
    g.pillow([[(x, 1.75 + .60 + .42 * z_, -z_ + .1) for x in (-.3, 0, .3)] for z_ in (-.5, .4, 1.4)], .18, .05, seed=k); g.pool((0, 3.2, -4.2), (AMBER, ROSE)[k % 2], 1.6, 14)

