"""The rides and stalls of Midnight Fair, each in its own metres: x right, y up, z ahead; a front looks to -z, up the mountain, where riders come from."""
from midnight_fair_kit import *

# ---- stalls ------------------------------------------------------------------
def crest(w, h, up, n=6):  # outline of a fascia board: straight below, a swung crest above with shoulders
    t = lin(-1, 1, n * 2 + 1); top = [(x * w / 2, h + up * (math.cos(x * math.pi / 2) ** 2 + .28 * (abs(math.sin(x * math.pi * 1.5)) ** 1.5) * (abs(x) < .98))) for x in t]; return [(-w / 2, 0), (w / 2, 0)] + top[::-1]

def fascia(g, cell, w, y, z, tint=REDP, lamps=AMBER, up=.5, h=None):  # a carved crest with the painted board let in
    h = h or w / 4; g.slab([(x, yy + y) for x, yy in crest(w + .5, h + .34, up)], .14, "carve", W1, tint, .05, edge_strip="gold", z=z); g.flat_sign(cell, w, h, (0, y + h / 2 + .17, z - .035)); e = [(-w / 2 - .12, y + .09), (w / 2 + .12, y + .09), (w / 2 + .12, y + h + .27), (-w / 2 - .12, y + h + .27), (-w / 2 - .12, y + .09)]; g.row([(a, b, z - .05) for a, b in e], .34, lamps, .05, 1, closed=True)
    with g.only(NEAR | MID): g.pipe([(x, yy + y + .03, z + .07) for x, yy in crest(w + .5, h + .34, up)[2:]], .10, 5, "snow", W1, flat=.9)

def post(g, x, z, y0, y1, tint=CREAM, r=.09, twist=True):
    g.turn([(r * 1.5, y0), (r * 1.5, y0 + .22), (r, y0 + .30)] + [(r, a) for a in lin(y0 + .32, y1 - .3, (3 if r < .08 else 4) if twist else 2)] + [(r * 1.4, y1 - .22), (r * 1.7, y1)], 5, "canvas" if twist else "beam", tint, (x, 0, z), flute=BARLEY(2, .20) if twist else None)

def stall(g, cell=8, w=5.0, d=3.2, goods="bears", stripe="roof", tint=REDP, seed=0, lamps=AMBER):
    r = np.random.default_rng(seed); h = 2.7; post_t = CREAM
    for sx in (-1, 1):
        post(g, sx * w / 2, -d / 2, -.3, h, post_t); post(g, sx * w / 2, d / 2, -.3, h + .5, post_t, twist=False)
        g.skin([[(sx * w / 2, y, z) for z in ((d / 2, -d / 2 + .9) if sx > 0 else (-d / 2 + .9, d / 2))] for y in (-.3, h)], stripe, both=True, smooth=False)
    g.skin([[(x, y, d / 2 - .04) for x in (w / 2, -w / 2)] for y in (-.3, h + .4)], "night" if goods != "food" else "siding", CREAM if goods == "food" else (1.5, 1.5, 1.6), smooth=False)
    g.slab([(-w / 2 + .05, -.3), (w / 2 - .05, -.3), (w / 2 - .05, .86), (-w / 2 + .05, .86)], .1, "panel", W1, tint, .03, z=-d / 2 + .02); g.box((0, .92, -d / 2 + .22), (w + .2, .09, .62), "beam", tint)
    with g.only(NEAR | MID): g.soft_slab((-w * .27, .96, -d / 2 + .12), (w * .36, .14, .42), None, (4, 2), .10, seed=seed)
    f = [(0, h + .10, h + .72), (.35, h + .02, h + .42), (.7, h - .16, h + .10)]; rows = []; ov = 1.05
    for t in lin(0, 1, 5): rows.append([(x * (w / 2 + .15), h + .55 - .85 * t - .16 * math.sin(math.pi * t) * (1 - .55 * abs(x)) - .05 * abs(math.cos(x * 9)), d / 2 + .1 - (d + ov) * t) for x in lin(-1, 1, 9)])
    A = np.array(rows); g.skin(A[::-1], stripe, both=True, su=1.0); g.pillow(A[:4], .26, .12, seed=seed + 5); valance(g, A[-1][-1], A[-1][0], .42, max(4, int(w * 1.4)), stripe); g.row([p - [0, .02, .06] for p in A[-1]], .36, lamps, .055, 1)
    with g.at((0, h + .04, -d / 2 - .45), 0, (-4, r.uniform(-1.6, 1.6))): fascia(g, cell, w * .84, 0, 0, tint, lamps)
    with g.only(NEAR | MID):
        for lv, y in enumerate((1.25, 2.05) if goods == "bears" else (1.15, 1.75, 2.3)):
            g.box((0, y, d / 2 - .28), (w - .2, .05, .46), "planks", (1.1, 1, .9)); n = int(w / (.86 if goods == "bears" else .66))
            if goods == "food" and lv < 2: n = int(w / .42)
            g._hide = g.R @ np.array([0, 0, 1.0])
            for k in range(n):
                x = -w / 2 + .35 + (w - .7) * k / max(n - 1, 1)
                with g.at((x, y + .03, d / 2 - .30), r.uniform(-14, 14)), g.only(NEAR if lv or k % 2 else 3):
                    if goods == "bears": bear(g, .80, [(.50, .27, .12), (.78, .74, .70), (.62, .10, .16), (.16, .30, .50), (.70, .46, .20)][r.integers(5)], ribbon=[REDP, YELP, TEALP][r.integers(3)], look=r.uniform(-20, 20))
                    elif goods == "ducks": duck(g, [(1.0, .62, .05), (.95, .25, .12), (.2, .55, .85)][r.integers(3)])
                    else:
                        g.ball((0, .17, 0), .115, "canvas", (.62, .02, .03) if lv == 0 else (.9, .55, .16), 6, 3); g.pipe([(0, .24, 0), (0, .48, 0)], .012, 3, "beam", CREAM)
        g._hide = None
    for x in lin(-w / 2 + .6, w / 2 - .6, max(2, int(w / 1.6))):
        g.pipe([(x, h + .25, -.3), (x, h - .28, -.3)], .012, 3, "steel", DARKP, False)
        with g.lit(1.0): g.ball((x, h - .38, -.3), .11, "canvas", WARM, 6, 4)
        g.lamp((x, h - .38, -.3), WARM, .14, 0, x % 1, 3)
    g.pool((0, h - .6, -.5), WARM, 1.5, 11); drift(g, w * 1.1, 1.7, .62, seed + 9, (r.uniform(-.8, .8), -.05, -d / 2 - .28))
    for sx in (-1, 1): drift(g, d * 1.2, 1.9, 1.0, seed + 11, (sx * (w / 2 + .3), -.05, 0), 90)

def booth(g, cell=0, stripe="roof", tint=TEALP, seed=0):  # an eight-sided ticket booth under an onion roof
    r = 1.25; a = np.radians(22.5 + 45 * np.arange(9)); P = lambda rr, y: [(rr * math.cos(t), y, -rr * math.sin(t)) for t in a]
    g.skin([P(r, -.4), P(r, .95)], "panel", u=lin(0, 2, 9)); g.turn([(r * 1.02, .95), (r * 1.18, 1.0), (r * 1.18, 1.08), (r * .98, 1.12)], 16, "beam", tint)
    for k in range(8):
        t = a[k]; post(g, r * .97 * math.cos(t), -r * .97 * math.sin(t), 1.0, 2.55, CREAM, .055); m = (a[k] + a[k + 1]) / 2
        with g.lit(.7): g.picture([P(r * .9, 1.1)[k], P(r * .9, 1.1)[k + 1], P(r * .9, 2.4)[k + 1], P(r * .9, 2.4)[k]], 0, (1.0, .72, .42))
        g.pipe([np.array(P(r * .93, 1.1)[k]) * .5 + np.array(P(r * .93, 1.1)[k + 1]) * .5, np.array(P(r * .93, 2.4)[k]) * .5 + np.array(P(r * .93, 2.4)[k + 1]) * .5], .025, 4, "gold", W1, False)
    g.turn([(r * 1.02, 2.45), (r * 1.10, 2.55), (r * 1.30, 2.75), (r * 1.34, 2.92), (r * 1.24, 2.98)], 16, "bead", tiles=3); skirt(g, r * 1.36, 2.80, .30, 16, stripe); onion(g, 2.95, r * 1.12, 2.3, stripe, 8, lamps=None); g.row([(1.39 * r * math.cos(t), 2.84, -1.39 * r * math.sin(t)) for t in np.radians(lin(0, 360, 25))], .36, AMBER, .05, 1, closed=True)
    with g.at((0, 2.78, -r * 1.42), 0, (-6, 2)): fascia(g, cell, 2.3, 0, 0, tint, AMBER, .3)
    g.pool((0, 2.2, -r * 1.3), WARM, 1.2, 9); drift(g, 3.6, 2.0, .7, seed, (.3, 0, -1.5)); drift(g, 3.2, 1.8, .8, seed + 1, (1.5, 0, .2), 90)

def wheel_spoked(g, r, w=.08, n=10, tint=REDP, c=(0, 0, 0)):  # stands in the y-z plane
    c = np.asarray(c, float); ring = [c + (0, r * math.cos(t), r * math.sin(t)) for t in np.radians(lin(0, 360, 13))]; g.pipe(ring, w * .5, 4, "beam", tint, False); g.ball(c, r * .17, "gold", W1, 6, 4)
    for k in range(0, n, 1 if n < 9 else 2): t = 2 * math.pi * k / n; g.pipe([c, c + (0, r * math.cos(t), r * math.sin(t))], w * .28, 3, "beam", tint, False)

def popcorn(g, stripe="roof", cell=2):
    for x in (-.85, .85): wheel_spoked(g, .62, .09, 10, REDP, (x, .55, .1))
    g.slab([(-.8, .55), (.8, .55), (.8, 1.25), (-.8, 1.25)], 1.1, "panel", W1, REDP, .05, z=-.55); g.box((0, 1.27, 0), (1.85, .07, 1.25), "beam", YELP)
    for x in (-.78, .78):
        for z in (-.5, .5): post(g, x, z, 1.28, 2.55, W1, .035, twist=False)
        g.pipe([(x, 1.0, .55), (x, 1.05, 1.1), (x * .9, 1.02, 1.35)], .035, 5, "beam", REDP)
    r = np.random.default_rng(3); T = lambda x, z: 1.32 + .42 * (1 - x * x) * (1 - z * z) + .06 * math.sin(x * 9 + z * 5)
    with g.lit(.55): g.skin([[(x * .72, T(x, z), z * .46) for x in lin(-1, 1, 6)] for z in lin(-1, 1, 5)], "snow", (1.0, .72, .34))
    A = np.array([[(x * 1.12, 2.58 + .52 * (1 - max(abs(x), abs(z)) ** 1.5), z * .85) for x in lin(-1, 1, 7)] for z in lin(-1, 1, 6)]); g.skin(A, stripe, both=True, su=1.4); g.pillow(A[1:-1, 1:-1], .20, .08, seed=2); E = 2.58
    for a, b in (((-1.12, E, -.85), (1.12, E, -.85)), ((1.12, E, .85), (-1.12, E, .85)), ((1.12, E, -.85), (1.12, E, .85)), ((-1.12, E, .85), (-1.12, E, -.85))): valance(g, a, b, .26, 5, stripe)
    g.row([(-1.14, E, -.88), (1.14, E, -.88), (1.14, E, .88), (-1.14, E, .88), (-1.14, E, -.88)], .28, AMBER, .045, 1, closed=True); g.flat_sign(cell, 1.7, .42, (0, 2.9, -.80)); g.lamp((0, 2.35, 0), WARM, .16, 0, .3, 3); g.pool((0, 2.2, -.7), WARM, 1.0, 8); drift(g, 2.6, 1.5, .4, 4, (.2, -.02, -.6))

def tent(g, r=4.0, h=5.0, stripe="stripeb", seed=0, sides=12, lamps=AMBER, wall=2.3, snow=True):
    """A round tent: walls in panels, a roof that sags between its poles, snow on it."""
    f = lambda a, t: 1 + .025 * math.cos(a * sides)
    old, g._g = g._g, max(g._g, .22)  # lit from inside, like a lantern
    g.turn([(r * .97, -.3), (r, wall)], sides * 2, stripe, tiles=max(2, round(r * .55)), flute=f)
    P = [(r * 1.10, wall - .02)] + [(r * 1.10 * (1 - t) + .1 * t, wall + (h - wall) * (t ** 1.45)) for t in (.18, .38, .6, .82, 1)]; g.turn(P, sides * 2, stripe, tiles=max(2, round(r * .6)), flute=lambda a, t: 1 + .04 * math.cos(a * sides) * (1 - t)); g._g = old; skirt(g, r * 1.12, wall + .04, .38, sides * 2, stripe)
    if snow: g.turn([(r * 1.13, wall + .02), (r * 1.15, wall + .16)] + [(p[0] + .03, p[1] + .24 * (1 - i * .15)) for i, p in enumerate(P[1:5])] + [(P[4][0] - .05, P[4][1])], sides * 2, "snow", flute=lambda a, t: 1 + .03 * math.sin(a * 5 + seed) + .04 * math.cos(a * sides) * (1 - t))
    finial(g, h - .1, .9)
    with g.lit(.8): g.skin([[(x * r * .24 * (1 - y / wall * .55), y, -r * 1.012 - .01) for x in (1, -1)] for y in (0, wall * .92)], "canvas", (1.0, .52, .17), smooth=False)
    if lamps:
        g.row([(1.14 * r * math.cos(t), wall - .02, -1.14 * r * math.sin(t)) for t in np.radians(lin(0, 360, 33))], .5, lamps, .055, 1, closed=True)
        for k in range(0, sides, 3): t = 2 * math.pi * (k + .5) / sides; g.row([((p + .16) * math.cos(t), y + .16, -(p + .16) * math.sin(t)) for p, y in P[:5]], .6, lamps, .05, 1)
    g.pool((0, wall * .8, -r * 1.35), AMBER, 1.2, 10)
    for k in range(3): t = seed + 2.1 * k; drift(g, r * 1.3, 2.2, .8, seed + k, (r * 1.05 * math.sin(t), -.05, r * 1.05 * math.cos(t)), math.degrees(t))

# ---- the gate ----------------------------------------------------------------
def tower(g, r=2.4, h=11.0, stripe="roof", door=True, lamps=AMBER, cell=100):
    g.turn([(r * 1.22, -1.5), (r * 1.22, .5), (r * 1.12, .62)], 16, "stone", (.9, .9, 1)); g.turn([(r, .6), (r * .94, h * .36)], 16, "siding", CREAM, tiles=4); g.turn([(r * .95, h * .36), (r * 1.10, h * .38), (r * 1.10, h * .42), (r * .93, h * .44)], 16, "bead", tiles=4); g.turn([(r * .92, h * .44), (r * .86, h * .80)], 16, stripe, tiles=2)
    g.turn([(r * .86, h * .79), (r * 1.05, h * .83), (r * 1.28, h * .90), (r * 1.32, h * .95), (r * 1.18, h * .97)], 16, "carve", tiles=3); g.turn([(r * 1.34, h * .945), (r * 1.36, h * .975), (r * 1.10, h * 1.0)], 16, "snow")
    for k in range(8):
        t = 2 * math.pi * (k + .5) / 8; post(g, r * 1.0 * math.cos(t), -r * 1.0 * math.sin(t), .6, h * .36, W1, .10); m = np.array([math.cos(t), 0, -math.sin(t)])
        with g.at((0, h * .62, 0), math.degrees(math.atan2(-m[0], -m[2]))):  # round-headed windows with light behind
            o = [(-.42, -.9), (.42, -.9), (.42, .35)] + arc_pts(0, .35, .42, 0, 180, 7)[1:-1] + [(-.42, .35)]; g.slab([(x * 1.28, y * 1.16) for x, y in o], .3, "beam", CREAM, W1, .05, edge_strip="gold", back=False, z=-r * .965)
            with g.lit(1.0): g.poly([(x, y, -r * .97) for x, y in o][::-1], "canvas", (1.0, .50, .14))
    if door: roundel(g, cell - 100, r * .62, (0, h * .22, -r * 1.12))
    onion(g, h * .97, r * 1.12, h * .52, stripe, 8, lamps=lamps); g.row([(1.34 * r * math.cos(t), h * .93, -1.34 * r * math.sin(t)) for t in np.radians(lin(0, 360, 33))], .42, lamps, .06, 1, closed=True); g.row([(1.12 * r * math.cos(t), h * .40, -1.12 * r * math.sin(t)) for t in np.radians(lin(0, 360, 33))], .42, lamps, .055, 1, closed=True); g.pool((0, h * .5, -r * 2.2), WARM, 2.2, 18)

def letters(g, name, LET, width, at, bend=0.0, colour=(1.0, .80, .42), side=REDP, pattern=1, size=.075, up=0.0, depth=.34, lamp=AMBER, glow=.35):
    """Tin letters from output/fair/letters.npz: front and rim, lamps down the middle of every stroke. bend: how far the ends lie back; up: how much higher the middle stands."""
    v, f, rim, pts = [LET[name + k] for k in ("_v", "_f", "_e", "_p")]; s = width / np.ptp(v[:, 0]); c = np.array([(v[:, 0].min() + v[:, 0].max()) / 2, v[:, 1].min()]); at = np.asarray(at, float)
    def place(q, z): q = (np.asarray(q, float) - c) * s; t = q[..., 0] / (width / 2); return np.stack([at[0] - q[..., 0] * -1, at[1] + q[..., 1] + up * (1 - t * t), at[2] + z + bend * t * t], -1)
    A, B_ = place(v, 0), place(v, depth)
    with g.lit(glow):
        g._keep = 1; g._m &= 7
        for a, b, d in f: g.poly([A[a], A[d], A[b]], "canvas", colour, (1, 0, 0))
        g._keep = 0; g._m |= 8
    for a, b in rim: g.poly([A[a], A[b], B_[b], B_[a]], "steel", side)
    P = place(pts, -.05)
    for k, p in enumerate(P): g.lamp(p, lamp, size, pattern, (p[0] * .11) % 1, NEAR | (MID if k % 2 == 0 else 0) | (FAR if k % 5 == 0 else 0))

def gate(g, LET, half=19.0):
    for s in (-1, 1):
        with g.at((s * half, -1.0, 0), 0, (0, s * -1.4)): tower(g, 2.5, 12.5, "roof" if s < 0 else "stripeb", cell=100 if s < 0 else 103)
    n = 24; A = lambda x: 11.2 + 4.6 * math.cos(x * math.pi / 2) ** 1.4; X = lin(-1, 1, n + 1); w = half - 2.2; low = [(x * w, A(x) - 1.0 + .5 * abs(math.sin(x * math.pi * 3)), 0) for x in X]; top = [(x * w, A(x) + 3.5 + 1.1 * math.cos(x * math.pi / 2) ** 6 + .35 * abs(math.cos(x * math.pi * 3)), 0) for x in X]
    for z, wind in ((-.45, False), (.45, True)):
        L, T = np.array(low) + [0, 0, z], np.array(top) + [0, 0, z]; M1, M2 = L * .80 + T * .20, L * .16 + T * .84
        for a, b, st, tl in ((L, M1, "bead", 9), (M1, M2, "siding", 8), (M2, T, "carve", 8)): g.skin([a[::-1], b[::-1]], st, (.30, .022, .040) if st == "siding" else W1, u=lin(0, tl, n + 1), flip=wind)
    for q, fl in ((low, False), (top, True)): g.skin([np.array(q) + [0, 0, -.45], np.array(q) + [0, 0, .45]], "gold", u=lin(0, 8, n + 1), flip=fl)
    g.pillow([[np.array(top[k]) + [0, .0, z] for k in range(0, n + 1)] for z in (-.42, 0, .42)], .30, .14, seed=4)
    for z in (-.49, .49): g.row([(p[0], p[1] + .62, z) for p in low], .42, AMBER, .07, 1); g.row([(p[0], p[1] - .22, z) for p in top], .42, AMBER, .07, 1)
    letters(g, "MIDNIGHT FAIR", LET, 27.5, (0, 10.75, -.86), 0, (1.0, .62, .18), REDP, 1, .085, 4.0, .4)
    with g.at((0, 22.4, 0)): moon(g, 2.3)
    for s in (-1, 1):  # scrolls that carry the arch
        for k, (r0, cx, cy) in enumerate(((1.5, 14.6, 9.3), (.95, 12.3, 10.4))): g.pipe([(s * (cx + r0 * (1 - .8 * t) * math.cos(t * 8)), cy + r0 * (1 - .8 * t) * math.sin(t * 8), 0) for t in lin(0, 1, 18)], [.16 * (1 - .6 * t) for t in lin(0, 1, 18)], 6, "gold")
    for x in (-9, 0, 9): g.pool((x, 10.5, -2.5), WARM, 2.0, 20)

def moon(g, r):  # the fair's own moon: a gilded crescent with a sleeping face, lit
    O, I = np.array(arc_pts(0, 0, r, 62, 298, 25)), np.array(arc_pts(r * .42, 0, r * .885, 84, 276, 25)); I[0], I[-1] = O[0], O[-1]; at = lambda q, z: np.column_stack([q, np.full(25, z)]); M = (O * .55 + I * .45)
    with g.lit(.55): g.skin([at(O, -.14), at(M, -.40), at(I, -.14)], "gold", (1.1, 1.0, .8), flip=True); g.skin([at(O, .14), at(M, .34), at(I, .14)], "gold", (1.1, 1.0, .8)); g.skin([at(O, -.14), at(O, .14)], "gold", (1.1, 1.0, .8)); g.skin([at(I, -.14), at(I, .14)], "gold", (1.1, 1.0, .8), flip=True)
    g.row([(x * 1.0, y * 1.0, -.22) for x, y in arc_pts(0, 0, r * 1.0, 66, 294, 24)], .32, WARM, .06, 1)

# ---- carousel ----------------------------------------------------------------
def loft(g, S, sides=8, strip="canvas", tint=W1, su=1.0):  # sections (centre, forward, up, half width, half height)
    rows = []
    for c, f, u, w, h in S: f = np.asarray(f, float) / np.linalg.norm(f); r = np.cross(u, f); r /= np.linalg.norm(r); u = np.cross(f, r); rows.append([np.asarray(c, float) + r * w * math.cos(a) + u * h * math.sin(a) for a in np.radians(lin(0, 360, sides + 1))])
    g.skin(rows, strip, tint, su=su); [g.poly(q[:-1][::k], strip, tint) for q, k in ((rows[0], -1), (rows[-1], 1))]

def horse(g, coat=(.86, .82, .76), saddle=REDP, mane=(.90, .62, .20), seed=0):
    """A galloping horse, nose to -z, carved and gilded."""
    U = (0, 1, 0); loft(g, [((0, 1.22, .92), (0, .3, -1), U, .09, .12), ((0, 1.24, .80), (0, .1, -1), U, .24, .27), ((0, 1.18, .52), (0, 0, -1), U, .30, .33), ((0, 1.12, .12), (0, 0, -1), U, .27, .30), ((0, 1.16, -.28), (0, .1, -1), U, .29, .35), ((0, 1.24, -.56), (0, .4, -1), U, .24, .34), ((0, 1.36, -.74), (0, .8, -1), U, .13, .24)], 9, "canvas", coat)
    N = (0, .6, 1); loft(g, [((0, 1.28, -.52), (0, 1, -.5), (0, .5, 1), .21, .33), ((0, 1.56, -.74), (0, 1, -.55), (0, .5, 1), .14, .24), ((0, 1.84, -.90), (0, 1, -.35), (0, .4, 1), .11, .18), ((0, 2.02, -.95), (0, .7, -1), (0, 1, .5), .125, .16), ((0, 2.00, -1.12), (0, -.35, -1), (0, 1, -.3), .125, .15), ((0, 1.90, -1.32), (0, -.6, -1), (0, 1, -.5), .085, .105), ((0, 1.80, -1.48), (0, -.6, -1), (0, 1, -.5), .075, .085), ((0, 1.76, -1.55), (0, -.6, -1), (0, 1, -.5), .05, .05)], 8, "canvas", coat)
    for s in (-1, 1): g.turn([(.045, 0), (.05, .05), (0, .19)], 4, "canvas", coat, (s * .07, 2.12, -.94)); g.ball((s * .118, 2.02, -1.13), .028, "steel", (.03, .02, .03), 4, 3)
    LEG = {(-1, -1): [(.13, 1.02, -.52), (.14, .78, -.88), (.14, .58, -.72), (.14, .42, -.66)], (1, -1): [(.13, 1.02, -.52), (.14, .82, -.96), (.14, .74, -1.28), (.14, .66, -1.42)], (-1, 1): [(.15, 1.04, .66), (.15, .74, .86), (.14, .52, 1.10), (.14, .40, 1.30)], (1, 1): [(.15, 1.04, .66), (.15, .72, .70), (.14, .46, .98), (.14, .30, 1.10)]}
    for (s, e), L in LEG.items():
        q = [(p[0] * s, p[1], p[2]) for p in L]; g.pipe(q, [.15, .085, .055, .05], 6, "canvas", coat, False); d = np.array(q[3]) - q[2]; d /= np.linalg.norm(d); g.pipe([np.array(q[3]) - d * .02, np.array(q[3]) + d * .13], [.05, .085], 6, "steel", (.12, .09, .09))
    m = [((-.02 if k % 2 else .02) + .0, y, z) for k, (y, z) in enumerate([(2.16, -1.04), (2.14, -.84), (1.98, -.70), (1.78, -.56), (1.58, -.40), (1.44, -.24)])]
    for s in (-1, 1): g.skin([m, [(s * (.14 + .06 * math.sin(k * 2.4)), p[1] - .20 - .05 * (k % 2), p[2] + .03 + .08 * (k % 2)) for k, p in enumerate(m)]], "gold", mane, both=True)
    g.pipe([(0, 1.36, .88), (0, 1.44, 1.10), (0, 1.22, 1.32), (0, .92, 1.36), (0, .70, 1.52)], [.05, .11, .12, .09, .01], 6, "gold", mane)
    g.skin([[(x * .315, 1.16 + .34 * math.sqrt(max(0, 1 - x * x)) - .16 * (abs(x) > .95), z) for x in lin(1, -1, 9)] for z in (-.22, 0, .30)], "carve", saddle and W1, u=lin(0, .5, 9), both=True); g.pipe([(0, 1.56, -.24), (0, 1.50, .04), (0, 1.60, .32)], [.09, .13, .10], 6, "canvas", saddle)
    for s in (-1, 1): g.pipe([(s * .09, 1.87, -1.36), (s * .15, 1.62, -.85), (s * .12, 1.60, -.3)], .016, 3, "canvas", saddle, False); g.pipe([(s * .28, 1.30, -.36), (s * .22, 1.36, -.70), (0, 1.22, -.90)], .028, 4, "gold", W1, False)

def carousel_still(g, r=11.0):  # what does not turn: plinth, steps, and the snow round it
    g.turn([(r * 1.10, -2.5), (r * 1.10, .02), (r * 1.04, .06), (r * 1.04, .24), (0, .26)], 32, "panel", W1, tiles=17, v=(0, .95)); g.turn([(r * 1.22, -.4), (r * 1.16, .10), (r * 1.10, .16)], 32, "snow")

def carousel_turning(g, r=11.0, h=5.6, n=10):
    """Horses on barley-twist poles round a drum of mirrors, under rounding boards. Turns as one piece."""
    g.turn([(r * .30, .2), (r * .30, 1.3)], 16, "panel", tiles=4); g.turn([(r * .27, 1.3), (r * .25, h - .9)], 16, "gold", (1.1, 1.05, .9), tiles=4); g.turn([(r * .25, h - .9), (r * .36, h - .2), (r * .42, h)], 16, "carve", tiles=4)
    for k in range(8):
        with g.at((0, 2.75, 0), 45 * k): roundel(g, k % 4, .82, (0, 0, -r * .285), False)
    g.turn([(r * .42, h - .02), (r * 1.0, h - .32)], 32, "night", (1.8, 1.7, 1.5), tiles=8)
    with g.only(MID | FAR): g.turn([(r * .55, 1.4), (r * .9, 1.0), (r * .9, 2.0), (r * .55, 2.2)], 12, "canvas", (.42, .30, .22))
    for row, (rr, m) in enumerate(((.86, n), (.60, n - 3))):
        for k in range(m):
            a = 360 / m * (k + .5 * row)
            with g.at((0, 0, 0), a), g.at((rr * r, .55 + .30 * math.sin(k * 2.2 + row), 0)):
                g.pipe([(0, -.4 + t * (h - .15), 0) for t in lin(0, 1, 3)], .045, 5, "gold", W1, False)
                with g.only(NEAR), g.at((0, -.35, 0), scale=1.45): horse(g, [(.86, .82, .76), (.20, .15, .14), (.62, .36, .18), (.78, .80, .86), (.90, .72, .52)][(k + 2 * row) % 5], [REDP, TEALP, BLUEP, PLUMP][k % 4], [(1, 1, 1), (1.0, .85, .6), (.9, .9, 1.0)][k % 3])
    g.row([(r * .93 * math.cos(t), h - .30, -r * .93 * math.sin(t)) for t in np.radians(lin(0, 360, 65))], .8, WARM, .08, 1, closed=True); g.row([(r * .44 * math.cos(t), h - .06, -r * .44 * math.sin(t)) for t in np.radians(lin(0, 360, 33))], .6, ROSE, .07, 1, closed=True)

def carousel_crown(g, r=11.0, h=5.6, roof=True):  # rounding boards and canvas; it stands still, riders cross it
    m = 16; q = [(r * 1.02 * math.cos(t), -r * 1.02 * math.sin(t)) for t in np.radians(lin(0, 360, 2 * m + 1))]; g.turn([(r * .98, h - .42), (r * 1.05, h - .36), (r * 1.09, h - .08), (r * 1.09, h + .75), (r * 1.13, h + .92), (r * 1.08, h + 1.02)], 32, "carve", tiles=16); g.turn([(r * .97, h - .4), (r * .99, h + .8)], 32, "beam", CREAM, both=True)
    for k in range(m):
        a = 360 / m * (k + .5)
        with g.at((0, h + .42, 0), a, (0, 0)): g.slab([(x * 1.05, y * 1.05) for x, y in arc_pts(0, .12, .92, 0, 360, 17)[:-1]], .16, "gold", W1, W1, .06, z=-r * 1.13, picture=g.picture_cell(100 + k % 4)); g.pipe([(x, y, -r * 1.10) for x, y in arc_pts(0, .16, 1.02, 10, 170, 9)], .13, 5, "snow", W1)
    g.row([(1.115 * r * math.cos(t), h - .22, -1.115 * r * math.sin(t)) for t in np.radians(lin(0, 360, 65))], .40, AMBER, .065, 1, closed=True); skirt(g, r * 1.07, h - .32, .5, 48, "roof", sides=32)
    for k in range(6): t = math.radians(60 * k); g.pool((r * .75 * math.cos(t), h - 1.4, -r * .75 * math.sin(t)), WARM, 1.6, 16)

# ---- the giant wheel ---------------------------------------------------------
def gondola(g, stripe, tint):  # hangs from its pivot at (0,0,0)
    g.turn([(.3, -2.62), (.95, -2.5), (1.12, -2.1), (1.16, -1.62), (1.22, -1.56), (1.12, -1.50)], 10, "panel", tint, tiles=2); g.turn([(1.12, -1.5), (1.0, -1.55), (.9, -2.1)], 10, "canvas", (.5, .05, .06)); g.turn([(1.42, -.42), (1.34, -.30), (.95, -.02), (.4, .22), (0, .30)], 10, stripe, tiles=1.5); g.turn([(1.42, -.42), (0, -.12)][::-1], 10, "canvas", (.9, .6, .3)); skirt(g, 1.43, -.40, .26, 10, stripe); g.turn([(1.36, -.26), (1.30, -.12), (.95, .12), (.4, .38), (0, .44)], 10, "snow")
    for k in range(4): t = math.radians(45 + 90 * k); g.pipe([(1.05 * math.cos(t), -1.55, 1.05 * math.sin(t)), (1.2 * math.cos(t), -.3, 1.2 * math.sin(t))], .035, 4, "gold", W1, False)
    with g.lit(1.0): g.ball((0, -.62, 0), .15, "canvas", WARM, 6, 4)
    g.row([(1.45 * math.cos(t), -.42, 1.45 * math.sin(t)) for t in np.radians(lin(0, 360, 13))], .7, AMBER, .07, 1, closed=True); g.lamp((0, -.62, 0), WARM, .3, 0, 0, 7)

def wheel(g, R=29.0, n=12, wide=1.9):
    """The turning part, axis along z through (0,0,0). Every gondola's faces are listed in g.hang with the place they hang from, so the shader keeps them upright. Between two neighbours there are 13 m."""
    g.hang, g.hang_l = {}, {}; TT = np.radians(lin(0, 360, 73))
    for z in (-wide, wide):
        for r, w, st, t in ((R, .20, "steel", (.95, .90, .85)), (R - 2.1, .11, "steel", REDP)): g.pipe([(r * math.cos(a), r * math.sin(a), z) for a in TT], w, 5, st, t, False)
        g.pipe([(5.2 * math.cos(a), 5.2 * math.sin(a), z) for a in TT[::3]], .13, 5, "gold", W1, False)
        with g.only(NEAR | MID):
            for k in range(72): a, b = TT[k], TT[k + 1]; p, q = ((R, a), (R - 2.1, b)) if k % 2 else ((R - 2.1, a), (R, b)); g.beam([p[0] * math.cos(p[1]), p[0] * math.sin(p[1]), z], [q[0] * math.cos(q[1]), q[0] * math.sin(q[1]), z], .09, .09, "steel", REDP, (0, 0, 1), 0)
        for k in range(n):
            a = 2 * math.pi * k / n; c, s = math.cos(a), math.sin(a)
            for e in (-1, 1): g.beam([c * 1.0 - s * e * .5, s * 1.0 + c * e * .5, z * .9], [c * R - s * e * .12, s * R + c * e * .12, z], .15, .15, "steel", (.95, .90, .85), (0, 0, 1), 0)
            with g.only(NEAR | MID):
                for j in range(5): q = 4 + j * 5; w0, w1 = .5 - .38 * q / R, .5 - .38 * (q + 4) / R; g.beam([c * q - s * w0, s * q + c * w0, z], [c * (q + 4) + s * w1, s * (q + 4) - c * w1, z], .06, .06, "steel", REDP, (0, 0, 1), 0)
            cc = [(AMBER, ROSE), (AQUA, WARM), (AMBER, VIOL)][k % 3]; g.row([(c * r, s * r, z * 1.10) for r in (3, R - 2.4)], 1.0, None or cc[0], .13, 1, 0, step=-1 / 3, far=1)
        g.row([((R + .1) * math.cos(a), (R + .1) * math.sin(a), z * 1.10) for a in TT], 1.05, None, .14, 1, colours=[AMBER, AMBER, ROSE], closed=True, far=1); g.row([(5.4 * math.cos(a), 5.4 * math.sin(a), z * 1.10) for a in TT[::3]], 1.0, AQUA, .12, 1, closed=True, far=1)
    g.turn([(0, 0), (.95, 0), (1.05, .3), (1.05, 5.2), (.95, 5.5), (0, 5.5)], 14, "gold", W1, (0, 0, 0)) if False else None
    with g.at((0, 0, -2.75), R=np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]).T): g.turn([(0, 0), (.7, .05), (1.0, .3), (1.0, 5.2), (.7, 5.45), (0, 5.5)][::1], 14, "gold", W1)
    for z, y in ((-2.3, 0), (2.3, 180)):
        with g.at((0, 0, 0), y): g.slab(arc_pts(0, 0, 2.6, 0, 360, 25)[:-1], .3, "gold", W1, W1, .1, z=-2.9, picture=g.picture_cell(100)); g.row([(x, yy, -2.95) for x, yy in arc_pts(0, 0, 2.75, 0, 360, 25)], .55, WARM, .10, 1, closed=True, far=1)
    for k in range(n):
        a = 2 * math.pi * k / n; p = np.array([(R - 2.6) * math.cos(a), (R - 2.6) * math.sin(a), 0]); f0, l0 = len(g.f), len(g.lamps)
        with g.at(p): gondola(g, ("roof", "stripeb")[k % 2], [W1, (1.0, .8, .8), (.8, 1.0, .9)][k % 3])
        g.hang.update({f: p[:2] for f in range(f0, len(g.f))}); g.hang_l.update({f: p[:2] for f in range(l0, len(g.lamps))}); g.pipe([(p[0], p[1], -wide), (p[0], p[1], wide)], .08, 5, "steel", DARKP)

def wheel_stand(g, hub, foot, gy, tint=(.95, .90, .85)):
    """Two trestles before and behind, feet far out: the way between them is 40 m wide at the snow."""
    for z in (-4.4, 4.4):
        for s in (-1, 1):
            a, b = np.array([s * foot, 0, z * 1.9]), np.array([s * 1.0, hub, z * .72]); a[1] = gy(a[0], a[2]) - 1.0; d = np.array([.0, 0, 1.3 * np.sign(z)]); side = np.array([.75 * s, 0, 0])
            for e in (-1, 1): g.beam(a + side * e * 1.5, b + side * e * .3, .34, .34, "steel", tint, (0, 0, 1), 0)
            n = 14
            for k in range(n):
                t0, t1 = k / n, (k + 1) / n; w0, w1 = 1.5 - 1.2 * t0, 1.5 - 1.2 * t1
                with g.only(NEAR | MID): g.beam(a + (b - a) * t0 + side * w0 * (1 if k % 2 else -1), a + (b - a) * t1 + side * w1 * (-1 if k % 2 else 1), .13, .13, "steel", REDP, (0, 0, 1), 0)
            g.row([a + (b - a) * t + [0, 0, .28 * np.sign(z)] for t in lin(.06, .98, 12)], .95, WARM, .12, 1, far=1); g.turn([(1.9, -.6), (1.8, .5), (1.4, .8)], 8, "stone", (.8, .8, .9), a + [0, .6, 0]); drift(g, 6, 5, 1.6, int(abs(foot)) + int(z), a + [0, 1.0, 0])

# ---- helter-skelter, striker, swing -------------------------------------------
def helter(g, r=4.4, h=22.0, turns=2.6):
    P = [(r * 1.0, -2), (r * .98, 1.5), (r * .86, h * .4), (r * .72, h * .72), (r * .66, h * .8)]; g.turn(P, 20, "roof", tiles=5, v=(0, 1))
    g.turn([(r * .62, h * .80), (r * .98, h * .82), (r * 1.02, h * .84), (r * .98, h * .86), (r * .6, h * .865)], 20, "carve", tiles=5); g.turn([(r * .54, h * .86), (r * .54, h * .97)], 16, "night", (1.5, 1.4, 1.3), tiles=2)
    for k in range(8): t = 2 * math.pi * k / 8; post(g, r * .84 * math.cos(t), -r * .84 * math.sin(t), h * .86, h * .985, CREAM, .08); g.pipe([(r * .92 * math.cos(q), h * .905, -r * .92 * math.sin(q)) for q in (t, t + math.pi / 4)], .05, 4, "gold", W1, False)
    with g.lit(.9): g.turn([(r * .30, h * .87), (r * .30, h * .97)], 8, "canvas", (1.0, .55, .18))
    g.turn([(r * .98, h * .975), (r * 1.06, h * .985), (r * 1.06, h * 1.01), (r * .9, h * 1.02)], 20, "bead", tiles=5); skirt(g, r * 1.07, h * .99, .5, 24, "stripeb"); onion(g, h * 1.01, r * .92, h * .30, "stripeb", 8, lamps=AMBER)
    N = int(turns * 18); W = 1.5; S = [[], [], [], [], []]; base = []
    for k in range(N + 1):
        t = k / N; y = h * .80 * (1 - t) ** 1.02 + .6 * t; a = math.radians(-90 + 360 * turns * (1 - t)); rr = np.interp(y, [p[1] for p in P], [p[0] for p in P]) - .1
        for q, (dr, dy) in zip(S, ((0, .55), (.12, .02), (W * .5, -.10), (W - .12, .02), (W, .62))): q.append(((rr + dr) * math.cos(a), y + dy, -(rr + dr) * math.sin(a)))
        base.append(((rr + W * .5) * math.cos(a), y - .35, -(rr + W * .5) * math.sin(a)))
    g.skin(S[::-1], "beam", (1.0, .78, .22), su=.5); g.skin([S[4], [np.array(p) + [0, -.95, 0] for p in S[4]], S[1]][::1], "stripeb", su=1.0, both=True); g.pipe(S[4], .07, 5, "gold", W1, False); g.skin([[np.array(p) + [0, d, 0] for p in S[e]] for e, d in ((3, .06), (2, .10), (1, .06))], "snow", (1, 1, 1))
    g.row([np.array(p) + [0, -.40, 0] for p in S[4]], .55, None, .075, 1, colours=[AMBER, AMBER, WARM])
    with g.at((0, h * .60, 0), 0, (6, 0)): letters_flat(g, 4, 6.4, 1.6, -r * .92)
    for k in range(5): t = 2 * math.pi * k / 5; g.pool((r * 2.0 * math.cos(t), h * (.2 + .15 * k), -r * 2.0 * math.sin(t)), WARM, 2.0, 18)
def letters_flat(g, cell, w, h, z): g.slab([(x, y - h * .62) for x, y in crest(w + .4, h + .3, .5)], .16, "gold", W1, W1, .05, z=z - .4); g.flat_sign(cell, w, h, (0, -h * .62 + h / 2 + .15, z - .43)); g.row([(-w / 2, -h * .56, z - .46), (w / 2, -h * .56, z - .46), (w / 2, h * .54, z - .46), (-w / 2, h * .54, z - .46), (-w / 2, -h * .56, z - .46)], .36, AMBER, .06, 1, closed=True)

def striker(g, h=15.0):  # the strength tester: anvil, scale, bell
    g.turn([(1.5, -.6), (1.5, .2), (1.35, .3), (1.35, .5), (1.5, .56), (1.4, .68), (.0, .7)], 16, "panel", tiles=4); o = [(-1.1, 0), (1.1, 0), (.86, h * .5), (.80, h * .8)] + arc_pts(0, h * .84, 1.35, -14, 194, 15) + [(-.80, h * .8), (-.86, h * .5)]
    with g.at((0, .6, .5)): g.slab(o, .34, "siding", (.30, .030, .045), W1, .07, edge_strip="gold", z=0); g.box((0, h * .42, -.10), (.34, h * .84, .12), "steel", W1); g.pillow([[(x, y + .02, z) for x, y in arc_pts(0, h * .84, 1.35, 150, 30, 7)] for z in (0, .17, .34)], .22, .1, seed=6)
    for k in range(11): y = 1.6 + (h * .70) * k / 10; c = [MINT, MINT, MINT, YELP, YELP, WARM, AMBER, AMBER, ROSE, ROSE, ROSE][k]; [g.lamp((s * .42, y, .42), c, .11, 1, k / 11, 7) for s in (-1, 1)]; g.box((0, y, .44), (1.3 - .3 * k / 10, .05, .05), "gold")
    g.row([(x * .90, .6 + yy, .44) for x, yy in o[1:-1]], .42, AMBER, .06, 1);  # mallet, puck and bell move: tools/act_fair.py
    with g.at((0, h * .30, .40), 0, (0, 1.5)): letters_flat(g, 6, 3.6, .9, .1)
    g.pool((0, 4, -1.8), WARM, 2.0, 16); g.pool((0, h * .8, -2.0), AMBER, 1.5, 16); drift(g, 4.5, 2.2, .7, 3, (.6, 0, 1.1))

def swing_turning(g, h=13.0, r=5.2, n=14):  # the swing's crown with chairs flying out; turns as one piece
    g.turn([(r * .30, h * .62), (r * .36, h * .66), (r * .62, h * .80), (r * 1.0, h * .92), (r * 1.04, h * .96), (r * 1.0, h * 1.0)], 24, "carve", tiles=6); g.turn([(r * 1.02, h * .995), (r * .7, h * 1.06), (r * .3, h * 1.18), (.1, h * 1.30)], 24, "stripeb", tiles=6); g.turn([(r * 1.05, h * 1.0), (r * 1.0, h * 1.03), (r * .7, h * 1.085), (r * .4, h * 1.17), (r * .3, h * 1.18)], 24, "snow"); skirt(g, r * 1.05, h * .955, .45, 28, "stripeb"); finial(g, h * 1.29, 1.2)
    g.row([(1.07 * r * math.cos(t), h * .975, -1.07 * r * math.sin(t)) for t in np.radians(lin(0, 360, 49))], .5, None, .08, 1, colours=[AQUA, AQUA, WHITE], closed=True)
    for k in range(8): t = 2 * math.pi * k / 8; g.row([(a * r * math.cos(t), y * h, -a * r * math.sin(t)) for a, y in ((.42, .68), (.68, .815), (1.02, .925))], .5, AMBER, .07, 1)
    for k in range(n):
        with g.at((0, 0, 0), 360 / n * k):
            a, b = np.array([r * .92, h * .93, 0]), np.array([r * 1.62, h * .36, 0])
            for e in (-.32, .32): g.pipe([a + [0, 0, e * .5], b + [0, .55, e]], .02, 3, "steel", (.5, .5, .5), False)
            with g.at(b, 0, (0, -24)): g.box((0, 0, 0), (.5, .06, .62), "canvas", REDP); g.box((.24, .30, 0), (.05, .55, .62), "canvas", REDP); g.pillow([[(x, .04, z) for x in (-.24, .2)] for z in (-.28, .28)], .10, .03, seed=k)
def swing_still(g, h=13.0): g.turn([(1.9, -1.5), (1.9, .5), (1.6, .7), (1.2, 1.2), (1.05, 2.0), (.95, h * .55), (1.25, h * .60), (1.3, h * .64)], 14, "panel", tiles=3); drift(g, 6, 4, 1.0, 2, (0, 0, -2)); g.pool((0, h * .5, -7), AQUA, 2.0, 18); g.pool((0, h * .5, 7), AMBER, 1.6, 18)

# ---- dodgems, ghost train -----------------------------------------------------
def bumper(g, tint=REDP, snow=True, seed=0):
    def sup(a, rx_, rz_, e=.72): c, s = math.cos(a), math.sin(a); return (rx_ * math.copysign(abs(c) ** e, c), rz_ * math.copysign(abs(s) ** e, s))
    A = np.radians(lin(0, 360, 14)); ring = lambda k, y, kz=1.0: [(sup(a, .72 * k, 1.05 * k * kz)[0], y, -sup(a, .72 * k, 1.05 * k * kz)[1]) for a in A]
    g.pipe(ring(1.04, .28), .13, 5, "steel", (.10, .10, .12), False); g.skin([ring(.98, .20), ring(1.0, .42), ring(.92, .62), ring(.80, .72)], "steel", tint, su=.7); g.skin([ring(.80, .72), ring(.72, .66), ring(.60, .36)], "canvas", (.16, .10, .10)); g.pipe([(sup(a, .73, 1.06)[0], .47, -sup(a, .73, 1.06)[1]) for a in A], .025, 3, "gold", W1, False)
    g.skin([[(x * .55, .70 + .22 * (1 - x * x), -.95 + .5 * t) for x in lin(-1, 1, 6)][::-1] for t in (0, .5, 1)], "steel", tint); g.skin([[(x * .52, y, z + .10 * x * x * -1) for x in lin(1, -1, 5)] for y, z in ((.40, .22), (.70, .52), (1.05, .60))], "canvas", CREAM, both=True); g.pipe([(0, .60, .85), (0, 2.4, .95), (0, 3.05, 1.05)], .025, 5, "steel", W1); wheelp = [(.17 * math.cos(a), .92 + .10 * math.sin(a), -.28 + .10 * math.sin(a)) for a in np.radians(lin(0, 360, 9))]; g.pipe(wheelp, .022, 4, "steel", DARKP, False)
    for s in (-1, 1):
        with g.lit(1.0): g.ball((s * .34, .58, -.98), .10, "canvas", WARM, 6, 4, (1, 1, .6))
        g.lamp((s * .34, .58, -1.05), WARM, .12, 0, .2 * s, 3)
    if snow: g.pillow([[(x * .5, .84 + .10 * (1 - x * x), -.95 + .5 * t) for x in lin(-1, 1, 5)] for t in lin(0, 1, 4)], .20, .10, seed=seed); g.pillow([[(x * .46, .55, z) for x in lin(-1, 1, 4)] for z in (-.05, .2, .45)], .22, .02, seed=seed + 1)

def ghost(g, s=1.0, tint=(.80, .95, .92), glow=.60, face=0):
    """A friendly sheet of a ghost, arms out."""
    tint = tuple(c * k for c, k in zip(tint, (.44, .60, .62)))  # mostly its own light, or the bake makes it patchy
    with g.at(scale=s), g.lit(.62):
        g._fine = .22; q = [(.74, -.06), (.66, .10), (.56, .40), (.485, .80), (.45, 1.15), (.42, 1.62), (.355, 1.80), (.215, 1.93), (0, 1.985)]; g._plain = True; g.turn(q, 20, "canvas", tint, flute=lambda a, t: 1 + .17 * math.cos(a * 5) * (1 - t) ** 1.7 + .05 * math.cos(a * 10 + 1) * (1 - t) ** 2.5)
        for e in (-1, 1): g.pipe([(e * .30, 1.10, -.05), (e * .62, 1.20, -.22), (e * .84, 1.42, -.34), (e * .92, 1.60, -.38)], [.17, .15, .13, .08], 6, "canvas", tint)
        g._fine = 1.0; g._plain = False
    with g.at(scale=s):
        for e in (-1, 1): g.ball((e * .16, 1.54, -.405), .075, "steel", (.02, .02, .05), 6, 4, (1, 1.55, .5)); g.ball((e * .16 - .022, 1.59, -.445), .020, "canvas", (3, 3, 3), 4, 2, (1, 1.2, .5))
        g.ball((0, 1.31, -.43), .12, "steel", (.10, .02, .06), 8, 4, (1.1, .85, .35)); g.ball((0, 1.265, -.462), .06, "canvas", (.9, .20, .25), 6, 2, (1.1, .5, .3)); [g.ball((e * .28, 1.40, -.345), .065, "canvas", (1.0, .45, .48), 5, 3, (1, .7, .35)) for e in (-1, 1)]

def bat(g, s=1.0):
    with g.at(scale=s):
        g.ball((0, 0, 0), .16, "canvas", (.12, .08, .16), 6, 4, (1, 1.2, 1))
        for e in (-1, 1): w = [(e * x, y, 0) for x, y in ((.08, .10), (.45, .34), (.85, .22), (1.05, -.05), (.80, -.02), (.62, -.20), (.42, -.06), (.24, -.22), (.08, -.10))]; [g.poly(w[::k], "canvas", (.16, .10, .22)) for k in (1, -1)]; g.turn([(.05, 0), (0, .14)], 4, "canvas", (.12, .08, .16), (e * .08, .12, 0)); [g.lamp((e * .06, .05, -.15), YELP, .05, 0, .5, 3)]

def ghost_car(g, tint=PLUMP):  # a little carriage with a grinning front
    P = lambda z, k: [(x * .75 * k, y, z) for x, y in ((-1, .25), (1, .25), (1, .85), (.7, 1.02), (-.7, 1.02), (-1, .85))]; g.skin([[(x * .75, y, z) for z in (-.9, 0, .9)] for x, y in ((1, .25), (1.05, .6), (1, .92))], "carve", both=True); g.skin([[(-x * .75, y, z) for z in (.9, 0, -.9)] for x, y in ((1, .25), (1.05, .6), (1, .92))], "carve", both=True); g.slab([(x * .8, y) for x, y in ((-1, .2), (1, .2), (1.05, .8), (.8, 1.15), (0, 1.32), (-.8, 1.15), (-1.05, .8))], .16, "siding", tint, W1, .05, z=-1.0, edge_strip="gold"); g.skin([[(x * .72, y, z) for x in lin(1, -1, 4)] for y, z in ((.5, .30), (1.0, .72), (1.45, .80))], "canvas", (.45, .04, .05), both=True)
    for e in (-1, 1):
        with g.lit(1.0): g.ball((e * .34, .86, -1.03), .10, "canvas", WARM, 6, 4, (1, 1, .5))
        g.lamp((e * .34, .86, -1.1), WARM, .12, 0, 0, 3)
        for z in (-.6, .6): g.turn([(.22, -.04), (.22, .04)], 9, "steel", DARKP, (e * .62, .2, z))
    g.pillow([[(x * .6, .55, z) for x in (-1, 0, 1)] for z in (-.6, 0, .5)], .16, .02, seed=5)
