"""What tells the city's story along the whole run: clocks that stopped, the orange flags of the people who walked out, their fires and tents, the drawbridges and lanterns of the old quarter.
Run at the end of whiteout_city_more.py in the same names."""
ORANGE = (1.0, .34, .03)
near_busy = lambda x, z, r: any((x - bx) ** 2 + (z - bz) ** 2 < (br + r) ** 2 for bx, bz, br in busy)


def clock_face(g, m, N3, R_, n=16):
    """The trim sheet's clock on a round plate in a ring. All of them show the same time: a quarter to eight."""
    m, N3 = np.asarray(m, float), unit(np.asarray(N3, float))
    D3 = unit(np.cross(N3, UPV))
    ang = np.linspace(0, 2 * math.pi, n + 1)
    P_ = lambda r, t, o=0.0: m + D3 * (R_ * r * math.sin(t)) + UPV * (R_ * r * math.cos(t)) + N3 * o
    for a, b in zip(ang[:-1], ang[1:]):
        uv = [((384 + 122 * (r * math.sin(t))) / 1024, (7.5 + .475 * (r * math.cos(t))) / 8) for r, t in ((0, 0), (1, a), (1, b))]
        put(g, [m, P_(.95, a), P_(.95, b)], N3, uv, (1.0, .84, .60), -1)
        plain(g, [P_(.95, a), P_(.95, b), P_(1.10, b, .10 * R_), P_(1.10, a, .10 * R_)], N3, "steel", (.20, .44, .36))
        q = [P_(1.10, a, .10 * R_), P_(1.10, b, .10 * R_), P_(1.10, b, -.16 * R_), P_(1.10, a, -.16 * R_)]
        plain(g, q, np.mean(q, 0) - m, "steel", (.16, .36, .30))


def clock_post(z, u, h=5.4, R_=1.15):
    """A street clock with two faces on an iron post."""
    p, g = AT(z, u, -.4), props[chunk(z)]
    g.lathe([(.42, 0), (.42, .9), (.26, 1.1), (.16, 1.4), (.13, h - R_ * 1.3), (.30, h - R_ * 1.15)], p, 9, "steel", (.12, .20, .18))
    for s in (-1, 1):
        clock_face(g, p + [0, h, s * .22], (0, 0, s), R_)
    cap(g, p + [0, h + R_ * 1.04, 0], (1.5, .34, .8), None, (4, 3), .05, seed=int(z))
    busy.append((p[0], z, 1.4))


def flag(z, u, k=0, base=None, lit_=False):
    """A bamboo stick with an orange cloth: somebody walked here."""
    p = AT(z, u, -.35) if base is None else np.asarray(base, float)
    g, r = props[chunk(z)], np.random.default_rng(int(z * 7) + k)
    h, a = r.uniform(2.1, 2.5), r.uniform(-.5, .9)
    t = p + [r.uniform(-.18, .18), h, r.uniform(-.12, .12)]
    g.tube([p, t], .035, 5, "beam", (.86, .70, .42))
    d = np.array([math.cos(a), 0, math.sin(a)])
    rows = [(t + d * .82 * f + [0, -.05 - .16 * f * f, 0] + np.array([-d[2], 0, d[0]]) * .09 * math.sin(f * 5), t + d * .82 * f + [0, -.62 + .20 * f - .16 * f * f, 0] + np.array([-d[2], 0, d[0]]) * .07 * math.sin(f * 5 + .6)) for f in (0, .35, .7, 1.0)]
    for (a0, b0), (a1, b1) in zip(rows[:-1], rows[1:]):
        n = np.cross(a1 - a0, b0 - a0)
        for s in (1, -1):
            plain(g, [a0, a1, b1, b0], n * s, "steel", ORANGE)
    if lit_:  # a storm lamp hangs on it
        c = t + [0, -.95, -.12]
        g.lathe([(0, -.05), (.10, -.03), (.11, 0), (.07, .04)], c, 6, "steel", DARK), g.lathe([(.08, .30), (.04, .38), (0, .42)], c, 6, "steel", DARK)
        for j in range(3):
            b = j * 2.09
            n = np.array([math.cos(b), 0, math.sin(b)])
            s = np.array([-n[2], 0, n[0]])
            shine(g, [c + n * .07 - s * .07 + [0, .04, 0], c + n * .07 + s * .07 + [0, .04, 0], c + n * .07 + s * .07 + [0, .30, 0], c + n * .07 - s * .07 + [0, .30, 0]], n, (1.0, .74, .36))


def barrel(z, u, k=0):
    """An oil drum with a fire in it, a plank to sit on."""
    p, g, r = AT(z, u, -.12), props[chunk(z)], np.random.default_rng(k)
    g.lathe([(.30, 0), (.31, .30), (.33, .32), (.31, .34), (.31, .60), (.33, .62), (.31, .64), (.31, .92), (.27, .92), (.27, .74)], p, 12, "steel", (.34, .16, .08))
    rim = [p + [.27 * math.cos(a), .76, .27 * math.sin(a)] for a in np.arange(8) * math.pi / 4]
    for q in ((0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)):
        shine(g, [rim[i] for i in q], (0, 1, 0), (1.0, .40, .06))
    for j in range(5):  # what burns: ends of boards
        a = j * 1.26 + r.uniform(0, .6)
        d = np.array([math.cos(a), 0, math.sin(a)])
        g.beam(p + d * .10 + [0, .72, 0], p + d * .26 + [0, 1.10 + .2 * r.uniform(), 0], .05, .09, "beam", (.22, .12, .07), bevel=0)
    for j in range(4):  # tongues of flame, each a narrow leaf seen from both sides
        a = j * 1.57 + .4
        d, h = np.array([math.cos(a), 0, math.sin(a)]) * .13, r.uniform(.42, .72)
        s = np.array([-d[2], 0, d[0]])
        q = [p + d + [0, .78, 0] - s, p + d + [0, .78, 0] + s, p + d * .5 + s * .8 + [0, .78 + h * .5, 0], p + d * .2 + [0, .78 + h, 0]]
        for n in (d, -d):
            shine(g, q, n, (1.0, .56, .12))
    yaw = r.uniform(0, 360)
    M = rot_y(yaw)
    for s in (-1, 1):
        g.box(p + M @ np.array([1.5, .18, s * .7]), (.36, .36, .30), "planks", (.50, .36, .24), M, .02)
    g.beam(p + M @ np.array([1.5, .40, -1.1]), p + M @ np.array([1.5, .40, 1.1]), .30, .07, "beam", (.62, .46, .30), bevel=0)
    lamp(z, u, 1.5, 9, 13, 2)
    busy.append((p[0], z, 2.4))


def luggage(z, u, k=0):
    """What they could not carry any further."""
    p, g, r = AT(z, u, -.06), props[chunk(z)], np.random.default_rng(k)
    for j, t in enumerate(((.42, .20, .10), (.14, .26, .30), (.56, .44, .26))):
        M = rot_y(r.uniform(0, 180))
        L, H = r.uniform(.6, .9), r.uniform(.40, .56)
        c = p + [r.uniform(-.7, .7) + (j - 1) * .8, H / 2, r.uniform(-.5, .5)]
        g.box(c, (L, H, .26), "steel", t, M, .05)
        for s in (-.25, .25):
            g.box(c + M @ np.array([s * L, 0, 0]), (.05, H + .02, .28), "steel", (.70, .56, .30), M, 0)
        g.tube([c + M @ np.array([-.12, H / 2, 0]), c + M @ np.array([-.10, H / 2 + .09, 0]), c + M @ np.array([.10, H / 2 + .09, 0]), c + M @ np.array([.12, H / 2, 0])], .02, 4, "steel", DARK, cap=False)
        cap(g, c + [0, H / 2 - .02, 0], (L * .96, .12, .26), M, (3, 2), .02, seed=k + j)
    busy.append((p[0], z, 1.8))


def bivouac(z, u, yaw, tint, k=0):
    """A small mountain tent: cloth pulled over two crossed poles, sunk between them, its door rolled up on a lamp's light, snow on its lee side."""
    p, M, g = AT(z, u, -.12), rot_y(yaw), props[chunk(z)]
    V_ = lambda a, b, c: p + M @ np.array([a, b, c], float)
    rings, n = [], 12
    for h, s in ((0, 1.0), (.55, .93), (1.05, .72), (1.38, .40), (1.50, 0.0)):
        rings.append([V_(1.55 * s * f * math.cos(a), h * (1 if s == 0 or f > .97 else .96), 1.35 * s * f * math.sin(a)) for a in np.arange(n) * 2 * math.pi / n for f in [1.0 if round(a / (math.pi / 2) - .5, 3) % 1 == 0 else .90]])
    mid_ = V_(0, .4, 0)
    sh = g.chart()
    for j in range(4):
        for i in range(n):
            q = [rings[j][i], rings[j][(i + 1) % n], rings[j + 1][(i + 1) % n], rings[j + 1][i]]
            q = q[:3] if j == 3 else q
            out = np.mean(q, 0) - mid_
            if i in (2, 3) and j < 2:  # the door: warm light, a rolled up flap over it
                shine(g, q, out, (1.0, .72, .36))
            elif j >= 1 and i in (7, 8, 9):
                plain(g, q, out, "steel", tint, None, True)
                at_ = [(i + (c in (1, 2)), j + (c > 1)) for c in range(len(q))]  # one blanket: corners shared between its faces, thin at its edges, thick in the middle
                lie = lambda c, v: v + unit(v - mid_) * (.02 if c[0] in (7, 10) and c[1] < 4 or c[1] == 1 else .13) + (V_(0, -.16 * ((c[0] * 7 + k * 3) % 3), 0) - p if c[1] == 1 else 0)
                snowy(g, [lie(c, v) for c, v in zip(at_, q)], out, sh, at_)
            else:
                plain(g, q, out, "steel", tint if i % 3 else tuple(np.array(tint) * .8), None, True)
    a, b = rings[2][2], rings[2][4]
    g.tube([a, (a + b) / 2 + unit((a + b) / 2 - mid_) * .06, b], .07, 6, "steel", tuple(np.array(tint) * .7))
    for i in (1, 4, 7, 10):  # guy lines
        e_ = rings[2][i]
        o = (e_ - V_(0, 1.05, 0)) * [1, 0, 1]
        g.tube([e_, e_ + unit(o) * 1.3 - [0, 1.15, 0]], .012, 3, "steel", DARK, cap=False)
    lamp(z, u, 1.1, 6, 9, 2)
    busy.append((p[0], z, 2.6))


def drawbridge(d, tint=(.30, .10, .07), seed=0):
    """One leaf of a canal bridge that stands half open: riders go up its planks and leave over its tip. A white portal carries the beams that balance it."""
    e, zz, free_ = deckway(d, .85, tint, "steel", 4.0, False, (.90, .88, .82), .62)
    w, z0, z1 = d["w"], d["z0"], d["z1"]
    zs = [z for z in np.arange(z0 + 6, z1, 2.0)]
    for a in zs:  # cross girders under the planks, planks at its open end
        g = props[chunk(a)]
        if free_(a) > .9:
            g.beam(e(a, -.98, -.62), e(a, .98, -.62), .16, .34, "steel", tint, bevel=0)
    for sg in (-1, 1):  # the main girders, deep at the hinge
        for a, b in zip(zs[:-1], zs[1:]):
            if free_(b) > .6:
                props[chunk(a)].beam(e(a, sg * .86, -.95), e(b, sg * .86, -.95), .26, .60, "steel", tint, bevel=0)
    g = props[chunk(z1)]
    for k in range(9):  # the tip: an iron nose, lamps
        q = -.9 + .225 * k
        c = e(z1 + .06, q, -.36)
        shine(g, [c + [-.16, -.08, .02], c + [.16, -.08, .02], c + [.16, .08, .02], c + [-.16, .08, .02]], (0, 0, 1), REDL)
    g.beam(e(z1, -1.03, -.34), e(z1, 1.03, -.34), .10, .40, "steel", (.90, .88, .82), bevel=0)
    zh = float(np.interp(1.0, [free_(z) for z in np.linspace(z0 + 4, z1, 24)], np.linspace(z0 + 4, z1, 24))) - 3.0  # the hinge: where the leaf leaves the quay
    top = 9.6
    Y = lambda sg, h: e(zh, sg * 1.17, 0) * [1, 0, 1] + [0, float(d["y"](zh)) + h, 0]
    white = (.92, .90, .84)
    for sg in (-1, 1):
        g, wl = props[chunk(zh)], walls[chunk(zh)]
        b, t = Y(sg, -3.2), Y(sg, top)
        g.beam(b, t, .56, .56, "beam", white, (0, 0, 1), .05)
        g.beam(Y(sg, 6.2) + [0, 0, -2.4], Y(sg, 9.0), .26, .26, "beam", white, (1, 0, 0), 0), g.box(Y(sg, -.2), (1.5, 2.6, 2.2), "stone", (.62, .52, .44), None, .06)
        cap(g, Y(sg, 1.05), (1.5, .4, 2.2), None, (3, 3), .06, seed=seed + sg)
        wl.box(Y(sg, 3), (.8, 13, .8), "stone", (1, 1, 1), None, 0)
        tip, back = e(min(zh + 15, z1 - 2), sg * 1.10, 0), Y(sg, top + .3) + [0, 0, -7.5]  # the balance beam: its front end holds the leaf by a chain, its back end the weight
        head = np.array([tip[0], t[1] + 4.0, t[2] + 13.0])
        back[1] = t[1] - 2.0
        m = t + [0, .45, 0]
        g.beam(back, m, .42, .62, "beam", white, bevel=.04), g.beam(m, head, .42, .62, "beam", white, bevel=.04)
        props[chunk(head[2])].tube([head, tip + [0, .2, 0]], .05, 5, "steel", DARK, cap=False)
        cap(g, (back + m) / 2 + [0, .30, 0], (.5, .22, 6.6), frame(m - back), (2, 5), .04, seed=seed)
    a, b = Y(-1, top - .2), Y(1, top - .2)
    g = props[chunk(zh)]
    g.beam(a, b, .5, .62, "beam", white, bevel=.04), g.beam(a - [0, 1.5, 0], b - [0, 1.5, 0], .26, .34, "beam", white, bevel=0)
    cap(g, (a + b) / 2 + [0, .30, 0], (np.linalg.norm(b - a), .3, .55), None, (9, 2), .05, seed=seed)
    back = (Y(-1, top) + Y(1, top)) / 2 + [0, -1.7, -7.5]
    g.box(back, (np.linalg.norm(b - a) * .94, .95, 1.5), "planks", (.30, .10, .07), None, .06)
    cap(g, back + [0, .46, 0], (np.linalg.norm(b - a) * .94, .3, 1.3), None, (9, 3), .06, seed=seed + 1)
    for z in (z0 + 8, (z0 + z1) / 2, z1):
        busy.append((e(z, 0)[0], z, w + 1))


def lanterns(z, ua, ub, high=7.6, k=0):
    """Paper lamps on a rope between two posts: somebody is at home."""
    a, b = AT(z, ua, -.4), AT(z, ub, -.4)
    top = max(a[1], b[1]) + high
    g = props[chunk(z)]
    for p in (a, b):
        g.lathe([(.20, 0), (.16, .5), (.09, .8), (.07, top - p[1]), (.12, top - p[1] + .06), (0, top - p[1] + .22)], p, 7, "steel", (.12, .20, .18))
        busy.append((p[0], z, 1.2))
    f = lambda t: np.array([a[0] + (b[0] - a[0]) * t, top - .1 - 1.1 * 4 * t * (1 - t), z])
    t_ = np.linspace(0, 1, 9)
    for p, q in zip(t_[:-1], t_[1:]):
        g.tube([f(p), f(q)], .025, 3, "steel", DARK, cap=False)
    for j, t in enumerate(t_[1:-1]):
        c, col = f(t), ((1.0, .62, .20), (1.0, .40, .16), (1.0, .82, .46))[(j + k) % 3]
        ring = lambda y, r: [c + [r * math.cos(x), y, r * math.sin(x)] for x in np.arange(6) * math.pi / 3]
        A_, B_, C_ = ring(-.10, .11), ring(-.34, .24), ring(-.58, .11)
        for lo, hi in ((A_, B_), (B_, C_)):
            for i in range(6):
                q = [lo[i], lo[(i + 1) % 6], hi[(i + 1) % 6], hi[i]]
                shine(g, q, (np.mean(q, 0) - c) * [1, 0, 1], col)
        g.lathe([(.12, -.10), (.05, -.02), (0, 0)], c, 6, "steel", DARK)
    lamp(z, (ua + ub) / 2, high - 2, 5, 15, 2)


clock_face, flag, barrel, luggage, lanterns = [tally(n, f) for n, f in (("clock_face", clock_face), ("flag", flag), ("barrel", barrel), ("luggage", luggage), ("lanterns", lanterns))]
drawbridge = tally("drawbridge", drawbridge)
for k, n in enumerate(("roof_f", "roof_g", "roof_h")):
    drawbridge(deck[n], ((.30, .10, .07), (.10, .22, .20), (.30, .10, .07))[k], k * 7)


def landing(z, u):
    """Do jumpers come down here? Nothing stands there, nor close beside."""
    return any(s["z"] - 6 < z < s["z"] + s["land"] + 8 and s["a"] - 3 < u < s["b"] + 3 for s in vc.STEPS)


def first(zs, us, r=.6, ways=3.0, apart=1.2):
    """The first of these places that is free, or None."""
    for z in zs:
        for u in us:
            if abs(u) < float(vc.floor_w(z)) + 3 and not landing(z, u) and clear(z, u, r, ways) and not near_busy(float(vc.centre(z)) + u, z, apart):
                return float(z), float(u)


def set_(name, fn, zs, us, *a, **k):
    at = first(zs, us, **k)
    if at:
        fn(*at, *a)
        say(name, "stands at", at)
    else:
        say("no room for", name, zs[0])


SIDES = [s * q for q in (12, 14, 10, 16, 18, 20, 8, 22, 24, 26, 30, 34, 38) for s in (1, -1)]
for z in (352, 850, 1286, 1716, 2112, 2476, 4100, 4376):  # every clock of the city stands still
    set_("clock", clock_post, np.arange(z, z + 40, 5.0), SIDES, r=1.0, ways=4.6)
e_ = edge_of(deck["viaduct"])  # the station's own hangs under its roof
c_ = e_(1486, .35, 6.15)
for s in (-1, 1):
    clock_face(props[chunk(1486)], c_ + [0, 0, s * .16], (0, 0, s), .85)
props[chunk(1486)].beam(c_ + [0, .85, 0], c_ + [0, 1.25, 0], .12, .12, "steel", DARK, bevel=0)

# the last car lies in the park with a lamp beside it: from here on they walked
set_("luggage", luggage, np.arange(1690, 1730, 4.0), [-26, -24, -28, -22, -30, -32], 3, r=1.6, ways=3.4)
last, planted = -24.0, 0
D_ = deck["bridge"]
for k, z in enumerate(np.arange(1694, vc.FINISH - 20, 17.0)):
    if D_["z0"] + 16 < z < D_["z1"] - 3:  # over the bridge they tied them to the railing
        s = 1 if k % 2 else -1
        flag(z, 0, k, edge_of(D_)(z, s * 1.02, float(vc.S.deck_bank(D_, 1.0, z)) - .4), k % 4 == 0)
        planted += 1
        continue
    # as near as it goes to where the last one stood, so that they read as one trail
    at = first([z, z + 4, z - 4], sorted(np.arange(-34, 34.1, 2.0), key=lambda u: abs(u - last) + .15 * abs(u)), .2, 2.6, .5)
    if at:
        flag(*at, k, None, k % 4 == 0)
        last, planted = at[1], planted + 1
say("flags", planted)
for k, z in enumerate((2470, 2520, 2570, 2630, 2866)):  # the night in the car park: fires, small tents, bags
    set_("fire", barrel, np.arange(z, z + 44, 4.0), SIDES, k, r=.8, ways=2.8, apart=1.4)
for k, z in enumerate((2130, 2520, 2660, 2938, 3420)):
    set_("luggage", luggage, np.arange(z, z + 40, 4.0), SIDES, 10 + k, r=1.4, ways=3.2)
for k, z in enumerate(np.arange(4396, 4700, 19.0)):  # over the canal, where nobody jumps through
    if all(clear(z, 2 + s * 13.2, .3, 2.4) for s in (-1, 1)):
        lanterns(z, 2 - 13.2, 2 + 13.2, 7.6, k)


def night():
    """Small tents beside the fires. Called by whiteout_city_town.py, which makes the tents."""
    for k, z in enumerate((2470, 2530, 2600, 2870)):
        at = first(np.arange(z, z + 50, 4.0), SIDES, 2.2, 3.2, 2.2)
        if at:
            bivouac(*at, (25, -40, 70, 10)[k], (ORANGE, (.12, .34, .30), (1.0, .45, .03), ORANGE)[k], k)
        say("small tent", at)


def letters(x, z, u, col, z0=4046.0, z1=4080.0, w=12.5, gap=4.6):
    """SOS on the stadium's pitch, thirty metres long: tarpaulins trodden into the snow. Painted into the ground, so nothing lies on top of anything."""
    t = (z - z0) / (z1 - z0)
    ink = np.zeros(np.shape(z))
    Lz = (z1 - z0) / 2.2  # seen flat from afar: strokes across the way are that much broader

    def stroke(x_, t_, a_, b_):  # metres from the line of an oval
        r = np.sqrt((x_ / a_) ** 2 + (t_ / b_) ** 2) + 1e-6
        return np.where(r < .3, 99, np.abs(r - 1) * r / (np.hypot(x_ / a_ ** 2, t_ / b_ ** 2 / Lz) + 1e-6)), np.degrees(np.arctan2(t_ / b_, x_ / a_)) % 360
    for k, c in enumerate((-w - gap, 0.0, w + gap)):
        x_ = u - c
        if k == 1:
            d = stroke(x_, t - .5, .40 * w, .41)[0]
        else:  # two arcs: the upper one open to the right, the lower one open to the left
            (d0, a0), (d1, a1) = stroke(x_, t - .70, .39 * w, .205), stroke(x_, t - .295, .39 * w, .205)
            d = np.minimum(np.where((a0 > 25) & (a0 < 272), d0, 99), np.where((a1 > 205) | (a1 < 92), d1, 99))
        ink = np.maximum(ink, 1 - smooth(1.1, 1.5, d + .35 * (noise(x, z, 1.7, 91) - .5)))
    ink = ink * (.82 + .18 * noise(x, z, .9, 92))
    return col * (1 - ink[..., None]) + np.array([.80, .15, .03]) * ink[..., None]
