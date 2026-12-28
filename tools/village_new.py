"""The new country between the frozen falls and the launch: covered bridge, water mill, high alm with its great bell, quarry with the hewn hall.
Run by village_dress.py inside slope_build.py's own names, after village_sets.py. All places come from village_course.py (DECKS, HALL, BELL)."""
from meshkit import STRIP, TILE_U

OAK, OLD, PALE = (.80, .62, .46), (.62, .50, .42), (.98, .84, .66)
MARBLE = np.array([.60, .545, .475])  # drawn on the calm snow strip: against real snow it has to read as cut stone
r_ = np.random.default_rng(4711)
U3 = np.array([0, 1.0, 0])


def post(g, a, b, w=.4, tint=OAK, up=(0, 0, 1), seed=0, h=None):
    g.beam(a, b, w, h or w, "beam", tint, up, .05, seed)


def lantern(p, power=1.6, reach=13):
    """An iron lantern hanging at p, and its light for the bake."""
    p = np.asarray(p, float)
    g = props[chunk(p[2])]
    g.tube([p + [0, 1.0, 0], p + [0, .42, 0]], .025, 4, "steel", DRK, cap=False)
    g.lathe([(.36, 0), (.31, .06), (.05, .24), (0, .26)], p + [0, .30, 0], 8, "steel", (.35, .22, .14))
    g.lathe([(0, 0), (.27, 0), (.27, .07)], p - [0, .36, 0], 8, "steel", (.35, .22, .14))
    for e in range(4):
        a = [e * math.pi / 2 + math.pi / 4, (e + 1) * math.pi / 2 + math.pi / 4]
        c4 = [p + [math.cos(b) * .25, y, math.sin(b) * .25] for y, bs in ((-.30, a), (.30, a[::-1])) for b in bs]
        nn = np.cross(np.subtract(c4[1], c4[0]), np.subtract(c4[2], c4[0]))
        g.picture(c4 if nn @ (np.mean(c4, 0) - p) > 0 else [c4[1], c4[0], c4[3], c4[2]], 0)
    LAMPS.append([*(p - [0, .5, 0]).tolist(), power, reach, 2])


def beacon(z, u, high=8.0):
    """A tall pole with a lantern on an arm: it shows over the snow which way a road goes."""
    p = at(z, u)
    g = props[chunk(z)]
    s = -1 if u > 0 else 1
    post(g, p - [0, 1.6, 0], p + [0, high + .5, 0], .34, OLD, seed=int(z))
    post(g, p + [0, high, 0], p + [s * 1.7, high, 0], .22, OLD, (0, 1, 0), seed=int(z) + 1)
    post(g, p + [0, high - 1.3, 0], p + [s * 1.2, high - .1, 0], .16, OLD, seed=int(z) + 2)
    g.soft_slab(p + [s * .7, high + .12, 0], (2.4, .16, .42), None, (3, 2), .06, seed=int(z))
    g.soft_slab(p + [0, high + .5, 0], (.6, .22, .6), None, (2, 2), .08, seed=int(z) + 3)
    lantern(p + [s * 1.5, high - 1.15, 0], 1.3, 11)
    walls[chunk(z)].box(p + [0, 2, 0], (.4, 5, .4), "stone", bevel=0)
    busy.append((p[0], p[2], 3.0))


for q in vc.ISLANDS:
    if q["a"] > 2000:
        beacon(q["a"] + 62, -q["hi"] * (float(vc.floor_w(q["a"] + 62)) + 1.5))


# ---- the covered bridge ----------------------------------------------------------------------------------------------------------------------
def covered_bridge():
    d = vc.DECKS[0]
    (za, ua, ea), (zb, ub, eb) = d["path"]
    A, Z_ = at(za, ua, ea), at(zb, ub, eb)
    run = Z_ - A
    f = run / np.linalg.norm(run)
    side = np.cross(U3, f)
    side /= np.linalg.norm(side)
    n, w = 15, d["w"]
    P = lambda t, s, y: A + run * t + side * s + U3 * y
    M = np.stack([side, np.cross(f, side), f], 1)
    bay = np.linalg.norm(run) / n
    eave, ridge = 5.4, 9.1
    LANE = [.06, .74, .22, .93, .31, .86, .12, .70, .02]  # how far up the snow strip each line along the deck lies
    SLIP = [0, .13, .34, .22, .47, .36, .61, .52, .70]  # and how far along it: no lane is the mirror of the next
    sheet = {}
    for k in range(n + 1):
        t = k / n
        c = P(t, 0, 0)
        g = props[chunk(c[2])]
        for s in (-1, 1):
            post(g, P(t, s * (w + .25), -.9), P(t, s * (w + .25), eave), .46, OAK, f, k)
            post(g, P(t, s * (w + .35), eave - .1), P(t, 0, ridge), .34, OLD, f, k + 3)
            post(g, P(t, s * (w + .1), eave - 2.0), P(t, s * (w - 2.0), eave - .1), .28, OAK, f, k + 7)
            post(g, P(t, s * 3.1, eave), P(t, s * 1.6, ridge - 1.9), .2, OLD, f, k + 8)
        post(g, P(t, -w - .7, eave), P(t, w + .7, eave), .42, OAK, (0, 1, 0), k + 9)
        post(g, P(t, -w - 1.1, -.95), P(t, w + 1.1, -.95), .5, OLD, (0, 1, 0), k + 11)
        if k % 2 == 1:
            lantern(P(t, 0, eave - 1.45), 1.5, 13)
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        c = P((t0 + t1) / 2, 0, 0)
        g, sol = props[chunk(c[2])], walls[chunk(c[2])]
        for s in (-1, 1):  # girders, sill, plank breastwork, crossed laths, wall plate
            post(g, P(t0, s * (w - .8), -1.35), P(t1, s * (w - .8), -1.35), .5, OLD, (0, 1, 0), k, .8)
            post(g, P(t0, s * (w + .25), .1), P(t1, s * (w + .25), .1), .3, OAK, (0, 1, 0), k + 2)
            for e in range(3):
                g.beam(P(t0, s * (w + .42), .42 + e * .5), P(t1, s * (w + .42), .42 + e * .5), .09, .47, "planks", tuple(np.array(PALE) * (.82 + .06 * ((k * 3 + e) % 4))), bevel=0, seed=k * 3 + e)
            post(g, P(t0, s * (w + .3), 1.85), P(t1, s * (w + .3), 1.85), .26, OAK, (0, 1, 0), k + 4)
            g.soft_slab(P((t0 + t1) / 2, s * (w + .3), 1.98), (.34, .10, bay * .96), M, (2, 4), .04, seed=k + 60)
            post(g, P(t0, s * (w + .25), eave), P(t1, s * (w + .25), eave), .36, OAK, (0, 1, 0), k + 5)
            for e in range(2):
                a, b = t0 + (t1 - t0) * e / 2, t0 + (t1 - t0) * (e + 1) / 2
                g.beam(P(a, s * (w + .3), 2.0), P(b, s * (w + .3), eave - .2), .1, .26, "planks", OLD, side, 0, k + e)
                g.beam(P(b, s * (w + .18), 2.0), P(a, s * (w + .18), eave - .2), .1, .26, "planks", OLD, side, 0, k + e + 2)
            lo, hi = eave - .42, ridge + .22  # the roof: boards below, shingles above, and snow that has crept a little down it
            R0, R1 = P(t0, s * (w + 1.3), lo), P(t1, s * (w + 1.3), lo)
            T0, T1 = P(t0, 0, hi), P(t1, 0, hi)
            facing(g, [R0, R1, T1, T0], -U3, "planks", tuple(np.array(OLD) * .8), f)
            up = np.cross(R1 - R0, T0 - R0)
            up = up / np.linalg.norm(up) * (1 if up[1] > 0 else -1)
            facing(g, [R0 + up * .16, R1 + up * .16, R1, R0], side * s, "beam", OLD, f)
            sl = (T0 - R0) / np.linalg.norm(T0 - R0)
            N_ = np.stack([sl, up, np.cross(sl, up)], 1)
            L_ = np.linalg.norm(T0 - R0)
            for e in range(2):  # a strip of shingles shows at the eaves
                facing(g, [R0 + sl * e * .55 + up * .16, R1 + sl * e * .55 + up * .16, R1 + sl * (e + 1) * .55 + up * .22, R0 + sl * (e + 1) * .55 + up * .22], up, "roof", (.9, .85, .85), f)
            g.soft_slab((R0 + R1) / 2 + sl * (L_ / 2 + .32) + up * .2, (L_ - .75, .42, bay * 1.0), N_, (5, 4), .16, seed=k * 2 + s + 90, rough=.07)
            sol.poly([R0, R1, T1, T0] if (np.cross(R1 - R0, T1 - R0)[1] < 0) else [T0, T1, R1, R0], "stone")
            sol.poly([T0, T1, R1, R0] if (np.cross(R1 - R0, T1 - R0)[1] < 0) else [R0, R1, T1, T0], "stone")
            q = [P(t0, s * (w + .15), -1), P(t1, s * (w + .15), -1), P(t1, s * (w + .15), eave), P(t0, s * (w + .15), eave)]
            nn = np.cross(q[1] - q[0], q[2] - q[0])
            sol.poly(q if nn @ (-side * s) > 0 else q[::-1], "stone")
        nu = 8  # what is ridden: snow blown in between the walls, planks under it
        us_ = np.linspace(-w - .1, w + .1, nu + 1)
        rows = [[P(t0 + (t1 - t0) * e / 2, u, (.10 * (abs(u) / w) ** 4 if 0 < k + e / 2 < n else .0)) for u in us_] for e in range(3)]
        for ra, rb in zip(rows[:-1], rows[1:]):
            for i in range(nu):  # lane by lane the strip is folded back on itself, so no lane shows an edge
                q = [ra[i], rb[i], rb[i + 1], ra[i + 1]]
                uv = [(float(p @ f) / TILE_U + SLIP[e], (STRIP["snow"] + .02 + .96 * LANE[e]) / 8) for p, e in zip(q, (i, i, i + 1, i + 1))]
                on = [(float((p - A) @ f), float((p - A) @ side)) for p in q]
                if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:
                    q, uv, on = q[::-1], uv[::-1], on[::-1]
                if id(g) not in sheet:
                    sheet[id(g)] = g.chart()
                g.light[len(g.f)] = (sheet[id(g)], on)  # the whole floor on one sheet of the lightmap: board by board it showed an edge at every one
                g.face(np.asarray(q), np.asarray(uv), (.97, .98, 1.0))
        facing(sol, [P(t0, -w - .2, 0), P(t1, -w - .2, 0), P(t1, w + .2, 0), P(t0, w + .2, 0)], U3, "stone")
        for e in range(5):
            facing(g, [P(t0, -w - .2 + (2 * w + .4) * e / 5, -.62), P(t1, -w - .2 + (2 * w + .4) * e / 5, -.62), P(t1, -w - .2 + (2 * w + .4) * (e + 1) / 5, -.62), P(t0, -w - .2 + (2 * w + .4) * (e + 1) / 5, -.62)], -U3, "planks", tuple(np.array(OLD) * .75), side)
        for s in (-1, 1):
            facing(g, [P(t0, s * (w + .2), -.62), P(t1, s * (w + .2), -.62), P(t1, s * (w + .2), .15), P(t0, s * (w + .2), .15)], side * s, "beam", OLD, f)
    for t, look in ((0, -1), (1, 1)):  # the gables: upright boards with a round-headed opening, and wings that lead in
        g = props[chunk(P(t, 0, 0)[2])]
        for k in range(26):
            s0, s1 = -w - 1.1 + (2 * w + 2.2) * k / 26, -w - 1.1 + (2 * w + 2.2) * (k + 1) / 26
            m = (s0 + s1) / 2
            top = lambda s: eave - .3 + (ridge - eave + .3) * (1 - abs(s) / (w + 1.1))
            low = eave - 1.15 + 1.25 * math.sqrt(max(0.0, 1 - (m / (w + .3)) ** 2))
            if top(m) - low < .2:
                continue
            q = [P(t, s0, low) + f * look * .3, P(t, s1, low) + f * look * .3, P(t, s1, max(low + .05, top(s1))) + f * look * .3, P(t, s0, max(low + .05, top(s0))) + f * look * .3]
            tint = tuple(np.array(OAK) * r_.uniform(.8, 1.05))
            facing(g, q, f * look, "planks", tint, U3)
            facing(g, [p - f * look * .1 for p in q], -f * look, "planks", tuple(np.array(OLD) * .8), U3)
        for s in (-1, 1):
            g.beam(P(t, s * (w + 1.5), eave - .55) + f * look * .36, P(t, 0, ridge + .3) + f * look * .36, .14, .5, "beam", PALE, f, .03, 5)
            for e in range(4):  # wing walls
                a, b = P(t, s * (w + .4 + e * .75), 0) + f * look * (e * 2.3), P(t, s * (w + .4 + (e + 1) * .75), 0) + f * look * ((e + 1) * 2.3)
                a[1], b[1] = gy(a[0], a[2]), gy(b[0], b[2])
                post(g, b - [0, 1, 0], b + [0, 1.75, 0], .3, OLD, seed=e)
                for h in (.45, 1.0, 1.5):
                    g.beam(a + [0, h, 0], b + [0, h, 0], .1, .4, "planks", tuple(np.array(PALE) * (.8 + .05 * e)), bevel=0, seed=e)
                q = [a - [0, 1, 0], b - [0, 1, 0], b + [0, 2.4, 0], a + [0, 2.4, 0]]
                nn = np.cross(q[1] - q[0], q[2] - q[0])
                walls[chunk(a[2])].poly(q if nn @ (-side * s) > 0 else q[::-1], "stone")
    for t in (.20, .80):  # stone piers on both banks: the way below crosses in the middle, with a nose against the ice
        c = P(t, 0, -1.8)
        foot = min(gy(*(c + side * e)[[0, 2]]) for e in (-w, 0, w)) - 2
        if c[1] - foot < 3.5:
            continue
        for tgt in (props[chunk(c[2])], walls[chunk(c[2])]):
            o = np.array([c[0], foot, c[2]])
            Fh = np.array([f[0], 0, f[2]]) / math.hypot(f[0], f[2])
            m = Masonry(tgt, o, side, Fh)
            H_ = max(2, round(c[1] - foot))
            half = 2.0
            for a0, a1 in ((-w + .4, -w + 3.4), (w - 3.4, w - .4)):  # two legs, so the way below stays open between them
                m.block(a0, a1, 0, H_, -half, half, step=1.0 if tgt is props[chunk(c[2])] else float(H_), tint=(1.0, .97, .93))
        g = props[chunk(c[2])]
        for a in (-w + 1.9, w - 1.9):
            g.box(o + side * a + U3 * (H_ + .15), (3.5, .5, 4.6), "stone", (1.05, 1.0, .96), np.stack([side, U3, Fh], 1), .08)
            for s in (-1, 1):
                post(g, o + side * a + U3 * (H_ * .72) + Fh * s * 1.9, P(t, a, -1.7) + f * s * 5.2, .34, OLD, side, 3)
        busy.append((c[0], c[2], 9))
    for t in np.linspace(0, 1, 10):
        c = P(t, 0, 0)
        busy.append((c[0], c[2], 11.0))
    say("covered bridge", round(float(np.linalg.norm(run))), "m, falls", round(float(-run[1]), 1), "way under it", [round(float(P(t, 0, -1.7)[1] - gy(P(t, 0, 0)[0], P(t, 0, 0)[2])), 1) for t in np.linspace(.1, .9, 9)])


covered_bridge()
banner_arch(2362, 9.0, 6.8, 4, YEL, title="OLD BRIDGE", u=-20.5)


# ---- the water mill --------------------------------------------------------------------------------------------------------------------------
WHEEL = dict(z=2652.0, u=-43.0, r=6.2, wide=2.0)


def wheel(g, c, R, turn=0.0, ice=True):
    """An overshot wheel on its axle: x through the hub. c: the hub."""
    c, ra, w = np.asarray(c, float), WHEEL["r"], WHEEL["wide"]
    n = 20
    at_ = lambda a, r, x: c + R @ np.array([x, r * math.sin(a), r * math.cos(a)])
    for k in range(n):
        a0, a1 = turn + 2 * math.pi * k / n, turn + 2 * math.pi * (k + 1) / n
        for s in (-1, 1):
            q = [at_(a0, ra - .75, s * w / 2), at_(a1, ra - .75, s * w / 2), at_(a1, ra, s * w / 2), at_(a0, ra, s * w / 2)]
            facing(g, q, R[:, 0] * s, "planks", tuple(np.array(OAK) * (.85 + .1 * (k % 3))), q[1] - q[0])
            facing(g, [p - R[:, 0] * s * .14 for p in q], -R[:, 0] * s, "planks", OLD, q[1] - q[0])
            for r0, out in ((ra, 1), (ra - .75, -1)):
                e = [at_(a0, r0, s * w / 2), at_(a1, r0, s * w / 2), at_(a1, r0, s * (w / 2 - .14)), at_(a0, r0, s * (w / 2 - .14))]
                facing(g, e, (np.mean(e, 0) - c) * out, "beam", OLD)
        g.beam(at_(a0, ra - .8, 0), at_(a0 + .16, ra - .02, 0), w - .3, .1, "planks", tuple(np.array(PALE) * .8), at_(a1, ra, 0) - at_(a0, ra, 0), 0, k)
        if ice and k % 2 == 0:
            p = at_(a0, ra - .1, w * .3 * (-1) ** (k // 2))
            ln = 1.0 + .8 * ((k * 7) % 5) / 5
            g.lathe([(0, -ln), (.07, -ln * .45), (.16, .25)], p, 5, "snow", ICICLE)
    for s in (-1, 1):
        for k in range(4):
            a = turn + math.pi * k / 4
            g.beam(at_(a, ra - .4, s * w * .34), at_(a + math.pi, ra - .4, s * w * .34), .2, .3, "beam", OAK, R[:, 0], .03, k)
    g.tube([c - R[:, 0] * 2.6, c + R[:, 0] * 2.6], .42, 10, "beam", OLD)
    for s in (-1, 1):
        g.tube([c + R[:, 0] * s * .8, c + R[:, 0] * s * 1.2], .55, 10, "steel", (.30, .24, .20))


def water_mill():
    z, u = WHEEL["z"], WHEEL["u"]
    x0, y0, z0 = at(z, u)
    chalet("farmhouse", z + 1, u - 9.6, 15, 9, 5.0, .34, float(vc.yaw(z)), 0, seed=77)
    R = rot_y(float(vc.yaw(z)))
    hub = np.array([x0, y0 + WHEEL["r"] - 1.1, z0])
    g, sol = props[chunk(z)], walls[chunk(z)]
    globals()["MILL_HUB"], globals()["MILL_R"] = hub, R
    wheel(g, hub, R)
    w = np.stack([hub + R @ np.array([a, b, c]) for a in (-1.3, 1.3) for b, c in ((-6.2, -4.5), (6.0, -4.5), (6.0, 4.5), (-6.2, 4.5))])
    for q in ([0, 1, 2, 3], [7, 6, 5, 4], [0, 4, 5, 1], [1, 5, 6, 2], [2, 6, 7, 3]):
        p = w[q]
        nn = np.cross(p[1] - p[0], p[2] - p[0])
        sol.poly(p if nn @ (p.mean(0) - hub) > 0 else p[::-1], "stone")
    m = Masonry(g, hub + R @ np.array([2.7, -15, 0]), R[:, 2], R[:, 0])  # the wall that carries the outer end of the axle
    m.block(-1.6, 1.6, 0, 15, -.5, .5, tint=(1, .97, .93))
    g.box(hub + R @ np.array([2.7, .25, 0]), (1.4, .5, 3.6), "stone", (1.05, 1, .95), R, .06)
    g.soft_slab(hub + R @ np.array([2.7, .5, 0]), (1.6, .3, 3.8), R, (2, 3), .1, seed=8)
    # the launder: a wooden channel on trestles that brings the water from the hill, frozen where it stood
    top = hub + R @ np.array([0, WHEEL["r"] + .7, -1.5])
    pts = []
    for k in range(9):
        zz_ = z - 2 - k * 8.0
        p = np.array([float(vc.centre(zz_)) + u - k * .9, 0, zz_])
        p[1] = max(gy(p[0], p[2]) + .8, top[1] + k * 1.3)
        pts.append(p)
    pts[0] = top
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        gg = props[chunk(b[2])]
        f = (b - a) / np.linalg.norm(b - a)
        s = np.cross(U3, f)
        gg.beam(a, b, 1.5, .12, "planks", OLD, bevel=0, seed=k)
        for e in (-1, 1):
            gg.beam(a + s * e * .75 + U3 * .4, b + s * e * .75 + U3 * .4, .12, .8, "planks", tuple(np.array(OAK) * .95), bevel=0, seed=k + e)
        gg.beam(a + U3 * .45, b + U3 * .45, 1.36, .2, "snow", (.62, .84, .95), bevel=0, seed=k)
        gg.soft_slab((a + b) / 2 + U3 * .56, (1.2, .22, np.linalg.norm(b - a) * .9), np.stack([s, np.cross(f, s), f], 1), (2, 4), .05, seed=k + 5)
        ground_y = gy(b[0], b[2])
        if b[1] - ground_y > 1.2:
            for e in (-1, 1):
                post(gg, [b[0] + e * (1.0 + .1 * (b[1] - ground_y)), ground_y - 1, b[2]], b + s * e * .7 - U3 * .1, .26, OLD, seed=k)
            post(gg, b - s * 1.2 - U3 * .2, b + s * 1.2 - U3 * .2, .24, OLD, (0, 1, 0), k)
        for j in range(4):
            q = a + (b - a) * (j + r_.uniform(.2, .8)) / 4 + s * r_.choice((-.75, .75))
            ln = r_.uniform(.5, 1.7)
            gg.lathe([(0, -ln), (.05 + ln * .02, -ln * .45), (.1 + ln * .05, .2)], q, 5, "snow", ICICLE)
    for k in range(3):
        crystals(z - 9 + k * 9, u + 7.5, 2.2 + .5 * k, .3, 80 + k, 6, clear=6)
    busy.append((x0, z0, 12.0))


water_mill()
chalet("hut", 2560, 50, 11, 9, 5.0, .30, -20, 0, seed=79)
falls2 = [icefall(*q) for q in ((2150, 2300, -46, -74, 41, 2.0), (2210, 2330, 88, 116, 43, 1.9), (2510, 2600, -44, -72, 47, 1.9), (2470, 2560, 44, 70, 49, 1.7))]


# ---- the high alm: the great bell, fences, stooks, gates ---------------------------------------------------------------------------------------
def bell_shape(g, c, size, tilt=0.0, R=None, sides=26):
    """A cattle bell as big as a house: c is where its yoke hangs."""
    R = np.eye(3) if R is None else R
    T = R @ np.array([[1, 0, 0], [0, math.cos(tilt), -math.sin(tilt)], [0, math.sin(tilt), math.cos(tilt)]])
    brass, dark = (.88, .56, .19), (.40, .25, .11)
    S = np.diag([1.0, 1.0, .82])
    prof = [(1.95, -7.6), (2.28, -7.62), (2.34, -7.3), (2.16, -7.0), (2.06, -6.2), (1.90, -4.6), (1.74, -3.3), (1.50, -2.4), (1.0, -1.85), (0, -1.7)]
    q = [(a * size, b * size) for a, b in prof]
    g.lathe(q, c, sides, "steel", brass, T @ S)
    g.lathe([(0, -2.3 * size), (1.3 * size, -2.6 * size), (1.6 * size, -3.6 * size), (1.95 * size, -7.6 * size)][::-1], c, sides, "steel", dark, T @ S)
    for y, r in ((-6.55, 2.13), (-3.7, 1.83)):  # raised rings
        g.lathe([(r * size, (y - .1) * size), ((r + .07) * size, y * size), (r * size, (y + .1) * size)], c, sides, "steel", (.75, .22, .14), T @ S)
    for k in range(12):  # an edelweiss wreath: raised petals
        a = 2 * math.pi * k / 12
        n_ = np.array([math.cos(a), .16, math.sin(a) / .82])
        n_ /= np.linalg.norm(n_)
        s_ = np.cross(U3, n_)
        s_ /= np.linalg.norm(s_)
        u_ = np.cross(n_, s_)
        m = np.array([math.cos(a) * 2.0, -5.2, math.sin(a) * 2.0 * .82]) + n_ * .10
        W = lambda q: np.asarray(c, float) + T @ (q * size)
        for e in range(6):  # pointed petals, raised at the middle
            b = e * math.pi / 3 + .3
            d, w_ = s_ * math.cos(b) + u_ * math.sin(b), -s_ * math.sin(b) + u_ * math.cos(b)
            facing(g, [W(m + n_ * .10), W(m + d * .27 + w_ * .13 + n_ * .08), W(m + d * .56), W(m + d * .27 - w_ * .13 + n_ * .08)], T @ n_, "snow", (1, .97, .88))
        g.lathe([(.15 * size, .09 * size), (.10 * size, .19 * size), (0, .21 * size)], W(m), 7, "steel", (.95, .62, .12), T @ np.stack([s_, n_, np.cross(s_, n_)], 1))
    g.tube([np.asarray(c, float) + T @ (np.array([0, -2.4, 0]) * size), np.asarray(c, float) + T @ (np.array([0, -7.2, 0]) * size)], .12 * size, 6, "steel", dark)
    g.lathe([(0, -.55 * size), (.42 * size, -.38 * size), (.55 * size, 0), (.42 * size, .38 * size), (0, .55 * size)], np.asarray(c, float) + T @ (np.array([0, -7.3, 0]) * size), 12, "steel", dark, T)


def bell_gate():
    z, u = vc.BELL["z"], vc.BELL["u"]
    c = at(z, u)
    g, sol = props[chunk(z)], walls[chunk(z)]
    half, top = 21.0, 17.5
    feet = [at(z, u + s * half) for s in (-1, 1)]
    y = c[1] + top
    hang = np.array([c[0], y - 1.2, z])
    globals()["BELL_HANG"], globals()["BELL_SIZE"] = hang, .92
    for s, p in zip((-1, 1), feet):
        for e in (-1, 1):  # each side: two raking legs of three trunks, braced
            for k in range(3):
                off = np.array([.42 * (k - 1), 0, e * .1 * k])
                post(g, [p[0] + off[0] + s * 2.2, gy(p[0], z + e * 5) - 2, z + e * 5.2], [p[0] + off[0] - s * .6, y, z + e * .5 + off[2]], .62, tuple(np.array(OAK) * (.9 + .06 * k)), seed=k + 9)
            for h in (.3, .62) if e > 0 else ():  # one pair joins both legs
                a = p + (np.array([p[0] - s * .6, y, z]) - p) * h
                g.beam(a - [s * -1.2, 0, 3.6 * (1 - h)], a + [s * 1.2, 0, 3.6 * (1 - h)], .3, .34, "beam", OLD, bevel=.04, seed=int(h * 9))
            sol.beam([p[0] + s * 2.2, gy(p[0], z + e * 5) - 2, z + e * 5.2], [p[0] - s * .6, y, z + e * .5], 1.1, 1.0, "stone", bevel=0)
            g.box([p[0] + s * 2.2, gy(p[0] + s * 2.2, z + e * 5.2) + .15, z + e * 5.2], (2.4, 1.3, 2.0), "stone", (1.0, .97, .92), None, .12)
        for e in (0, 1):
            post(g, [p[0] - s * .3, y - 6, z + (e - .5) * .56], [p[0] - s * 7.0, y - .3, z + (e - .5) * .56], .4, OLD, seed=e)
        busy.append((p[0], z, 8.0))
    for k, (dy, dz) in enumerate(((0, -.42), (0, .42), (.72, 0))):  # the head beam: three trunks
        g.tube([[c[0] - half - 1.5 - .16 * k, y + dy, z + dz], [c[0] + half + 1.5 + .16 * k, y + dy, z + dz]], .52, 9, "beam", tuple(np.array(OAK) * (.85 + .08 * k)), seed=k)
    g.soft_slab([c[0], y + 1.12, z], (2 * half + 4, .5, 1.8), None, (12, 3), .22, seed=31)
    n = 10  # a little shingled roof over the bell
    for s in (-1, 1):
        for k in range(n):
            a, b = c[0] - 5.4 + 10.8 * k / n, c[0] - 5.4 + 10.8 * (k + 1) / n
            facing(g, [[a, y + 1.2, z + s * 3.0], [b, y + 1.2, z + s * 3.0], [b, y + 3.4, z], [a, y + 3.4, z]], np.array([0, 1.0, s]), "roof", (.9, .85, .8), (1, 0, 0))
        facing(g, [[c[0] - 5.4, y + 1.15, z + s * 3.0], [c[0] + 5.4, y + 1.15, z + s * 3.0], [c[0] + 5.4, y + 3.3, z], [c[0] - 5.4, y + 3.3, z]], np.array([0, -1.0, -s]), "planks", OLD, (1, 0, 0))
        g.soft_slab([c[0], y + 2.45, z + s * 1.45], (11.0, .42, 3.6), np.stack([[1, 0, 0], np.array([0, .81, s * .59]), np.array([0, -s * .59, .81])], 1), (8, 3), .2, seed=33 + s)
    for k in range(2):  # leather collar with brass studs
        g.box(hang + [0, .1 - .95 * k, 0], (1.5 - .5 * k, 1.0, .5), "planks", (.45, .22, .12), None, .05)
    say("bell over the snow", round(float(hang[1] - 7.62 * .92 - c[1]), 1))


bell_gate()
if "BELL_MOVES" not in globals():
    bell_shape(props[chunk(vc.BELL["z"])], BELL_HANG, BELL_SIZE)


def fence(points, seed=0):
    """A split-rail fence up the meadow: crossed stakes, two poles, snow on top. (z, u)"""
    pts = [at(*p) for p in points]
    for k, (a, b) in enumerate(zip(pts[:-1], pts[1:])):
        n = max(1, int(np.linalg.norm(b - a) / 3.4))
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            p, q = np.array([p[0], gy(p[0], p[2]), p[2]]), np.array([q[0], gy(q[0], q[2]), q[2]])
            g = props[chunk(p[2])]
            f = (q - p) / np.linalg.norm(q - p)
            s = np.cross(U3, f)
            for e in (-1, 1):
                g.beam(p + s * e * .28 - U3 * .5, p - s * e * .2 + U3 * 1.55, .09, .11, "beam", tuple(np.array(OLD) * r_.uniform(.8, 1.1)), f, 0, i + seed)
            for h in (.55, 1.05):
                g.beam(p + U3 * (h + r_.uniform(-.06, .06)) - f * .3, q + U3 * (h + .2 + r_.uniform(-.06, .06)) + f * .3, .10, .13, "beam", tuple(np.array(OLD) * r_.uniform(.8, 1.1)), bevel=0, seed=i)


def stook(z, u, size=1.0):
    """Hay hung to dry on a pole, with a snow hat."""
    p = at(z, u)
    g = props[chunk(z)]
    k = size * r_.uniform(.9, 1.1)
    prof = [(.55, 0), (.95, .25), (1.08, .8), (1.0, 1.5), (.74, 2.2), (.34, 2.75)]
    g.lathe([(a * k, b * k) for a, b in prof], p - [0, .25, 0], 11, "planks", (1.0, .80, .42), rot_y(r_.uniform(0, 90)))
    g.lathe([(.92 * k, 1.75 * k), (1.0 * k, 1.95 * k), (.82 * k, 2.4 * k), (.45 * k, 2.95 * k), (0, 3.15 * k)], p - [0, .22, 0], 11, "snow")
    g.tube([p + [0, 2.6 * k, 0], p + [.05, 3.5 * k, .03]], .05, 5, "beam", OLD)
    busy.append((p[0], z, 2.5))


edge = lambda z, s, more: s * (float(vc.floor_w(z)) + more)
fence([(z, edge(z, -1, 1.5)) for z in range(2792, 2856, 9)], 1)
fence([(z, edge(z, 1, 1.5)) for z in range(2792, 2856, 9)], 2)
fence([(z, edge(z, -1, 2.5)) for z in range(2890, 3150, 13)], 3)
fence([(z, edge(z, 1, 4.0)) for z in range(2890, 3150, 13)], 4)
for z, u in ((2806, -44), (2822, 45), (2838, -52), (2905, 62), (2918, 66), (2932, 61), (2946, 67), (3022, -62), (3036, -66), (3050, -61), (3064, -66), (3120, 62), (3134, 58), (2990, -64), (3110, -60)):
    if abs(u) > float(vc.floor_w(z)) + 3:
        stook(z, u, 1.35)
for k, (kind, z, u, L, W, up, yw) in enumerate((("stadel", 2824, -56, 11, 9, 5.0, 20), ("chalet", 2880, 72, 15, 11, 6.2, -70), ("stadel", 2964, -72, 12, 9, 5.2, 64), ("farmhouse", 3010, 74, 16, 12, 6.6, -82), ("hut", 3088, -70, 11, 9, 5.0, 74), ("stadel", 3132, 72, 12, 9, 5.2, -60), ("chalet", 3500, 60, 14, 10, 6.0, -70))):
    chalet(kind, z, u, L, W, up, .32, yw, 0, seed=120 + k)


def cattle_gate(z, half, tint=OAK):
    """Two trunk posts and a carved head beam over the whole way, the gate leaves folded back against the fence."""
    c = at(z, 0)
    g, sol = props[chunk(z)], walls[chunk(z)]
    top = max(gy(c[0] + s * half, z) for s in (-1, 1)) + 7.4
    for s in (-1, 1):
        p = np.array([c[0] + s * half, gy(c[0] + s * half, z), z])
        g.tube([p - [0, 1.5, 0], [p[0], top + .4, z]], [.62, .5], 10, "beam", tint, seed=int(z) + s, wobble=.08)
        post(g, [p[0], top - 2.4, z], [p[0] - s * 2.6, top - .2, z], .32, OLD, seed=3)
        sol.box([p[0], p[1] + 3.5, z], (1.1, 9, 1.1), "stone", bevel=0)
        g.soft_slab([p[0], top + .4, z], (1.4, .35, 1.4), None, (3, 3), .12, seed=5 + s)
        for h in (.5, 1.0, 1.5):  # the open leaf
            g.beam([p[0] + s * .5, p[1] + h, z], [p[0] + s * .9, gy(p[0] + s * .9, z + 5.4) + h, z + 5.4], .1, .2, "planks", PALE, bevel=0, seed=int(h * 4))
        g.beam([p[0] + s * .5, p[1] + .4, z + .2], [p[0] + s * .9, gy(p[0] + s * .9, z + 5.4) + 1.6, z + 5.2], .1, .18, "planks", PALE, bevel=0)
        busy.append((p[0], z, 4.0))
    g.tube([[c[0] - half - 1.6, top, z], [c[0], top + .35, z], [c[0] + half + 1.6, top, z]], .44, 9, "beam", tint, seed=int(z))
    g.soft_slab([c[0], top + .55, z], (2 * half + 2.4, .36, 1.0), None, (14, 2), .14, seed=7)
    for k in range(5):  # small bells on the beam
        b = np.array([c[0] + (k - 2) * half * .34, top - .35, z])
        g.lathe([(.36, -1.1), (.33, -1.02), (.27, -.5), (.12, -.2), (0, -.16)], b, 10, "steel", (.93, .68, .28))
        g.box(b + [0, 0, 0], (.16, .5, .1), "planks", (.45, .22, .12), None, 0)


cattle_gate(2776, float(vc.floor_w(2776)) + 2.0)
cattle_gate(3164, float(vc.floor_w(3164)) + 2.0)


# ---- the quarry --------------------------------------------------------------------------------------------------------------------------------
def marble(g, q, out, tint, along=None, off=(0, 0)):
    """Sawn stone: the calm strip drawn out fifteen times, so its marks run as long veins."""
    q = np.asarray(q, float)
    n = np.cross(q[1] - q[0], q[2] - q[0])
    if np.linalg.norm(n) < 1e-6:
        return
    q = q if n @ out > 0 else q[::-1]
    n = np.cross(q[1] - q[0], q[2] - q[0])
    n /= np.linalg.norm(n)
    a = np.asarray(along if along is not None else (q[1] - q[0]), float)
    a = a - n * (a @ n)
    a /= np.linalg.norm(a) + 1e-9
    b = np.cross(n, a)
    u, v = q @ a, q @ b
    v = v - v.min()
    lo = .03 + .28 * (off[1] % 1)
    g.face(q, np.stack([u / 62 + off[0], (6 + lo + v / max(v.max(), 1e-6) * min(.66, v.max() * .34)) / 8], 1), tint)


def cut_block(g, c, R, size, seed, course=2.0, snow=.4, sides=(0, 1, 2, 3), marks=True):
    """A block of pale stone as the wedges left it: sawn beds, each a hand further out or in than the next, drill marks, snow on top. c: middle of its foot."""
    q = np.random.default_rng(seed)
    c = np.asarray(c, float)
    lx, ly, lz = size
    rows = max(1, int(round(ly / course)))
    h = ly / rows
    tone = MARBLE * q.uniform(.93, 1.06)
    inset = np.r_[q.uniform(0, .16, rows), 0]
    L = lambda x, y, z: c + R @ np.array([x, y, z])
    for k in range(rows):
        i, j = inset[k], inset[k + 1] if k + 1 < rows else inset[k]
        a, b, y0, y1 = lx / 2 - i, lz / 2 - i, k * h, (k + 1) * h
        for s in sides:
            ends = [((-a, b), (a, b)), ((a, b), (a, -b)), ((a, -b), (-a, -b)), ((-a, -b), (-a, b))][s]
            out = R @ np.array([(0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0)][s], float)
            (x0, z0), (x1, z1) = ends
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 5.5))
            for e in range(n):
                t0, t1 = e / n, (e + 1) / n
                p = [(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) for t in (t0, t1)]
                marble(g, [L(p[0][0], y0, p[0][1]), L(p[1][0], y0, p[1][1]), L(p[1][0], y1, p[1][1]), L(p[0][0], y1, p[0][1])], out, tuple(np.clip(tone * q.uniform(.86, 1.08), 0, 1)), L(x1, 0, z1) - L(x0, 0, z0), (q.uniform(0, 1), 0))
            if marks and k == rows - 1 and q.random() < .8:  # half-round holes along the upper edge
                m = int(math.hypot(x1 - x0, z1 - z0) / .85)
                for e in range(1, m, 1 if m < 16 else 2):
                    t = e / m
                    p = L(x0 + (x1 - x0) * t, 0, z0 + (z1 - z0) * t) + out * .015
                    al = (R @ np.array([x1 - x0, 0, z1 - z0])) / math.hypot(x1 - x0, z1 - z0) * .075
                    facing(g, [p - al + U3 * (y1 - h * .85), p + al + U3 * (y1 - h * .85), p + al + U3 * y1, p - al + U3 * y1], out, "stone", (.55, .52, .50), U3)
        if k + 1 < rows and abs(i - j) > .01:  # the ledge between two beds
            a2, b2 = lx / 2 - j, lz / 2 - j
            for s in sides:
                A_, B_ = [((-a, b), (a, b)), ((a, b), (a, -b)), ((a, -b), (-a, -b)), ((-a, -b), (-a, b))][s], [((-a2, b2), (a2, b2)), ((a2, b2), (a2, -b2)), ((a2, -b2), (-a2, -b2)), ((-a2, -b2), (-a2, b2))][s]
                n = max(1, int(math.dist(*A_) / 5.5))  # in the wall's own lengths: the mountain is bent later, and one long strip would leave the wall
                on = lambda E_, t: L(E_[0][0] + (E_[1][0] - E_[0][0]) * t, y1, E_[0][1] + (E_[1][1] - E_[0][1]) * t)
                for e in range(n):
                    facing(g, [on(A_, e / n), on(A_, (e + 1) / n), on(B_, (e + 1) / n), on(B_, e / n)], U3 * (1 if i < j else -1), "snow", tuple(np.clip(tone * (1.05 if i < j else .7), 0, 1)))
    if ly > 6:  # what fine joints show is stone, not daylight
        a, b = lx / 2 - .34, lz / 2 - .34
        for s in sides:
            (x0, z0), (x1, z1) = [((-a, b), (a, b)), ((a, b), (a, -b)), ((a, -b), (-a, -b)), ((-a, -b), (-a, b))][s]
            out = R @ np.array([(0, 0, 1), (1, 0, 0), (0, 0, -1), (-1, 0, 0)][s], float)
            n = max(1, int((lx if s % 2 == 0 else lz) / 5.5))
            for e in range(n):
                q0, q1 = [(x0 + (x1 - x0) * t, z0 + (z1 - z0) * t) for t in (e / n, (e + 1) / n)]
                facing(g, [L(q0[0], 0, q0[1]), L(q1[0], 0, q1[1]), L(q1[0], ly + .1, q1[1]), L(q0[0], ly + .1, q0[1])], out, "stone", (.46, .44, .42), U3)
    i = inset[rows - 1]
    if snow:
        g.soft_slab(L(0, ly - .03, 0), (lx - 2 * i + .1, snow, lz - 2 * i + .1), R, (max(2, int(lx / 2.4)), max(2, int(lz / 2.4))), min(.3, snow * .5), seed=seed + 3)
    else:
        facing(g, [L(-lx / 2 + i, ly, -lz / 2 + i), L(lx / 2 - i, ly, -lz / 2 + i), L(lx / 2 - i, ly, lz / 2 - i), L(-lx / 2 + i, ly, lz / 2 - i)], U3, "snow", tuple(tone))


def solid_box(c, R, size):
    walls[chunk(c[2])].box(np.asarray(c, float) + [0, size[1] / 2, 0], size, "stone", R=R, bevel=0)


def benches(z0, z1, sgn, seed):
    """The quarry's wall: three tall steps cut into the hill, in lengths of 12 to 20 m, none quite in line with the next."""
    q = np.random.default_rng(seed)
    for k in range(3):  # each step has joints of its own
        z = z0 - (0, 9, 4)[k]
        while z < z1:
            L = min(q.uniform(20, 36), max(12, z1 - z))
            zm = z + L / 2
            u0 = float(vc.floor_w(zm)) + 9 + (0, 10.5, 21.5)[k] + q.uniform(-1.0, 1.0)
            deep = 13.0
            mid, back = u0 + deep / 2, u0 + 11
            R = rot_y(float(vc.yaw(zm)))
            if any(vc.in_cut(zz_, sgn * uu_, 3.5) for zz_ in (z, zm, z + L) for uu_ in (u0, mid, back)):
                z += L
                continue
            x = float(vc.centre(zm)) + sgn * mid
            tops = [gy(float(vc.centre(zz_)) + sgn * back, zz_) for zz_ in (z + 1, zm, z + L - 1)]
            feet = [gy(*(np.array([x, 0, zm]) + R @ np.array([-sgn * (deep / 2 + out_), 0, e * (L / 2 + 1.0)]))[[0, 2]]) for out_ in (-3.0, .7, 1.4) for e in np.linspace(-1, 1, 11)]  # under its real front edge, corners too
            top, foot = max(tops) + .5, min(feet) - 1.5
            if top - foot > 4:
                foot -= 4
                size = (deep + 1.2, top - foot, L + 1.6)
                cut_block(props[chunk(zm)], [x, foot, zm], R, size, seed * 100 + int(z) + k, course=2.4, snow=.55, sides=(0, 1 if sgn < 0 else 3, 2), marks=k == 0)
                solid_box([x, foot, zm], R, size)
                busy.append((x, zm, max(deep, L) * .6))
            z += L


benches(3572, 3984, 1, 5)
benches(3572, 3600, -1, 6)
benches(3866, 3984, -1, 7)
benches(3640, 3826, -1, 8)
for k, (z, u, s, yw) in enumerate(((3580, 43, (4.2, 3.0, 3.0), 20), (3584, -44, (3.6, 2.6, 2.8), -14), (3618, 42, (5.0, 3.2, 3.4), 5), (3655, -3, (4.4, 3.4, 3.2), 12), (3690, 4, (5.2, 5.0, 3.6), -8), (3700, -3, (3.6, 2.6, 2.8), 33),
                                   (3778, 2, (5.6, 4.0, 3.6), 10), (3812, -2, (4.2, 3.0, 3.2), -20), (3836, 3, (3.4, 2.4, 2.8), 40), (3908, 44, (4.6, 3.2, 3.2), 12), (3925, -44, (4.4, 3.0, 3.0), -30), (4142, 44, (4.4, 3.4, 3.2), 15), (4196, -47, (5.0, 3.6, 3.4), -10))):
    c = at(z, u, -.7)
    R = rot_y(float(vc.yaw(z)) + yw)
    cut_block(props[chunk(z)], c, R, s, 900 + k, course=1.7, snow=.36)
    solid_box(c, R, s)
    busy.append((c[0], z, 5.0))
r0 = next(r for r in COURSE["rails"] if r["id"] == "block_a")["points"]
for rid in ("block_a", "block_b"):  # steel rails that slide the blocks down to the road lie on sleepers of cut stone
    p = np.array(next(r for r in COURSE["rails"] if r["id"] == rid)["points"])
    for j in range(2, len(p) - 1, 3):
        y = gy(p[j][0], p[j][2])
        if p[j][1] - y > .5:
            cut_block(props[chunk(p[j][2])], [p[j][0], y - .6, p[j][2]], rot_y(float(vc.yaw(p[j][2]))), (1.5, p[j][1] - y + .45, .7), int(p[j][2]), course=1.2, snow=0, marks=False)


def derrick(z, u, aim, high=29.0, arm=23.0):
    """A guyed derrick: mast, boom and tackle with the great bell over the way."""
    p = at(z, u)
    g = props[chunk(z)]
    iron, rust = (.30, .27, .27), (.62, .28, .16)
    top = p + [0, high, 0]

    def lattice(a, b, w, n, tint):
        f = (b - a) / np.linalg.norm(b - a)
        s = np.cross(f, U3 if abs(f[1]) < .8 else np.array([1.0, 0, 0]))
        s /= np.linalg.norm(s)
        t = np.cross(s, f)
        wd = lambda q: w * (.45 + .55 * math.sin(math.pi * min(max(q, .04), .96)) ** .5)
        c = lambda q, k: a + (b - a) * q + (s * (1, 1, -1, -1)[k % 4] + t * (1, -1, -1, 1)[k % 4]) * wd(q) / 2
        for i in range(n):
            for k in range(4):
                q0, q1 = i / n, (i + 1) / n
                g.beam(c(q0, k), c(q1, k), .16, .16, "steel", tint, s, 0)
                g.beam(c(q0, k), c(q1, k + 1), .09, .09, "steel", tint, s, 0)
                if i:
                    g.beam(c(q0, k), c(q0, k + 1), .09, .09, "steel", tint, f, 0)
    lattice(p + [0, .6, 0], top, 1.7, 8, rust)
    cut_block(g, p - [0, 1.8, 0], rot_y(12), (4.4, 2.6, 4.4), 77, course=1.3, snow=.2)
    solid_box(p - [0, 1.8, 0], rot_y(12), (3.6, high * .6, 3.6))
    a = math.radians(aim)
    tip = p + np.array([math.sin(a) * arm, high * .82, math.cos(a) * arm])
    lattice(p + [0, 3.2, 0], tip, 1.3, 8, rust)
    for k in range(3):
        g.tube([top - [0, .3 * k, 0], tip + [0, .2, 0]], .035, 4, "steel", iron, cap=False)
    for k in range(5):  # guys to the quarry's rim
        b = a + math.pi + (k - 2) * .62
        far = 58
        e = np.array([p[0] + math.sin(b) * far, 0, z + math.cos(b) * far])
        e[1] = gy(e[0], e[2]) + .4
        g.tube([top, e], .035, 4, "steel", iron, cap=False)
    g.lathe([(.5, -.3), (.62, 0), (.5, .3)], tip, 12, "steel", iron, rot_y(aim) @ np.array([[0, 1, 0], [1, 0, 0], [0, 0, 1.0]]))
    y = gy(tip[0], tip[2])
    load = np.array([tip[0], y + 13.4, tip[2]])  # the bell hangs seven metres down from there plus 3.1
    for s in (-.12, .12):
        g.tube([tip + [s, -.5, 0], load + [s, 5.6, 0]], .035, 4, "steel", iron, cap=False)
    g.box(load + [0, 5.2, 0], (.8, 1.2, .5), "steel", (.92, .60, .10))
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.tube([load + [0, 4.7, 0], load + [sx * 1.9, 3.1, sz * 1.4]], .04, 4, "steel", iron, cap=False)
    for e in (-1, 1):  # a yoke of two oak beams, the bell's collar between them
        g.beam(load + rot_y(aim) @ np.array([-2.3, 2.95, e * 1.2]), load + rot_y(aim) @ np.array([2.3, 2.95, e * 1.2]), .4, .45, "beam", OAK, bevel=.05, seed=e)
    g.beam(load + rot_y(aim) @ np.array([0, 2.95, -1.6]), load + rot_y(aim) @ np.array([0, 2.95, 1.6]), .5, .5, "beam", OAK, bevel=.05, seed=4)
    bell_shape(g, load + [0, 2.6, 0], .92, .06, rot_y(aim + 25))
    busy.append((p[0], z, 6))
    say("derrick's load hangs", round(float(load[1] + 2.6 - 7.65 * .92 - y), 1), "m over the snow at u", round(float(tip[0] - vc.centre(tip[2])), 1), "z", round(float(tip[2])))


derrick(3738, 1.0, float(vc.yaw(3738)) + 62)


# ---- the hall ------------------------------------------------------------------------------------------------------------------------------------
def marble_hall():
    H = vc.HALL
    z0, z1, w, up = H["z0"], H["z1"], H["half"] + 1.5, H["high"]
    n = 5
    zz_ = np.linspace(z0, z1, n + 1)
    floor_ = lambda z: gy(float(vc.centre(z)), z)
    wide = 37.0
    for k in range(n):
        a, b = zz_[k], zz_[k + 1]
        m = (a + b) / 2
        i = chunk(m)
        g, sol = props[i], walls[i]
        ya = floor_(a) + up  # each room's ceiling is level: it steps down with the hill
        R = np.eye(3)
        cx = lambda z: float(vc.centre(z))
        thick = 7.5
        dark, lit_ = tuple(MARBLE * .92), tuple(MARBLE)
        # ceiling with two shafts to the sky in each room
        shafts = [(-14.5, 5.0), (14.5, 5.0)] if k % 2 == 0 else [(0.0, 6.0)]
        xs = sorted({-wide, -w, w, wide, *[c + s * h for c, h in shafts for s in (-1, 1)]} | {-7.5, 7.5})
        zs_ = [a, m - 5.0, m + 5.0, b]
        for x0, x1 in zip(xs[:-1], xs[1:]):
            for q0, q1 in zip(zs_[:-1], zs_[1:]):
                mid = (x0 + x1) / 2
                hole = q0 == zs_[1] and any(abs(mid - c) < h for c, h in shafts)
                if hole:
                    for s, A_, B_, out in ((0, (x0, q0), (x1, q0), (0, 0, 1)), (1, (x0, q1), (x1, q1), (0, 0, -1)), (2, (x0, q0), (x0, q1), (1, 0, 0)), (3, (x1, q0), (x1, q1), (-1, 0, 0))):
                        for e in range(3):
                            yb, yt = ya + thick * e / 3, ya + thick * (e + 1) / 3 + (.55 if e == 2 else 0)
                            marble(g, [[cx(A_[1]) + A_[0], yb, A_[1]], [cx(B_[1]) + B_[0], yb, B_[1]], [cx(B_[1]) + B_[0], yt, B_[1]], [cx(A_[1]) + A_[0], yt, A_[1]]], np.array(out, float), tuple(np.clip(MARBLE * r_.uniform(.94, 1.06), 0, 1)))
                    continue
                nx = max(1, int((x1 - x0) / 7))
                for e in range(nx):
                    p, q = x0 + (x1 - x0) * e / nx, x0 + (x1 - x0) * (e + 1) / nx
                    if abs(mid) < w + 1:
                        marble(g, [[cx(q0) + p, ya, q0], [cx(q0) + q, ya, q0], [cx(q1) + q, ya, q1], [cx(q1) + p, ya, q1]], -U3, tuple(np.clip(MARBLE * r_.uniform(.80, .95), 0, 1)), (0, 0, 1))
                sol.poly([[cx(q0) + x0, ya, q0], [cx(q0) + x1, ya, q0], [cx(q1) + x1, ya, q1], [cx(q1) + x0, ya, q1]], "stone")
                sol.poly([[cx(q0) + x0, ya + thick + .8, q0], [cx(q1) + x0, ya + thick + .8, q1], [cx(q1) + x1, ya + thick + .8, q1], [cx(q0) + x1, ya + thick + .8, q0]], "stone")
        # one roof of settled snow over all rooms, down to where the next one lies lower, holes only over the shafts
        up_ = floor_(zz_[k - 1]) - floor_(a) if k else 0.0
        roof = lambda x, z: ya + thick + .85 + up_ * (1 - float(smooth(a, a + 7, z))) + .28 * float(noise(x + 900, z, 6.5, 5)) + .22 * float(noise(x + 900, z, 2.6, 8)) - 1.6 * float(smooth(30, 38, abs(x)))
        xg = sorted({*xs, *np.arange(-36.0, 37.0, 3.0)})
        xg = [xg[0]] + [q for p, q in zip(xg[:-1], xg[1:]) if q - p > .8 or q in xs]
        zg = sorted({*zs_, *np.linspace(a, b, 9)})
        zg = [zg[0]] + [q for p, q in zip(zg[:-1], zg[1:]) if q - p > .8 or q in zs_]
        for x0, x1 in zip(xg[:-1], xg[1:]):
            for q0, q1 in zip(zg[:-1], zg[1:]):
                if zs_[1] - .01 <= q0 and q1 <= zs_[2] + .01 and any(abs((x0 + x1) / 2 - c) < h for c, h in shafts):
                    continue
                g.poly([[cx(q0) + x0, roof(x0, q0), q0], [cx(q1) + x0, roof(x0, q1), q1], [cx(q1) + x1, roof(x1, q1), q1], [cx(q0) + x1, roof(x1, q0), q0]], "snow", (1, 1, 1), (1, 0, 0), (0, .35), .5)
        for c_, h_ in shafts:  # snow hangs round over the edge of each shaft
            for (px, pz), (qx, qz) in zip([(-h_, -5), (h_, -5), (h_, 5), (-h_, 5)], [(h_, -5), (h_, 5), (-h_, 5), (-h_, -5)]):
                e0, e1 = np.array([cx(m + pz) + c_ + px, roof(c_ + px, m + pz), m + pz]), np.array([cx(m + qz) + c_ + qx, roof(c_ + qx, m + qz), m + qz])
                g.tube([e0 - U3 * .28, (e0 + e1) / 2 - U3 * .22, e1 - U3 * .28], [.42, .5, .42], 7, "snow", wobble=.12, seed=int(m + px))
        # the step in the ceiling where the next room lies lower, and the two outer faces
        yn = floor_(b) + up if k + 1 < n else ya + thick
        for z, look, lo_, hi_ in ((a, -1, ya, ya + thick) if k == 0 else (None,) * 4, (b, 1, yn, ya) if k + 1 < n else (None,) * 4, (b, 1, ya, ya + thick), ):
            if z is None:
                continue
            if look > 0 and k + 1 < n:
                lo_, hi_ = (floor_(b) + up, ya) if hi_ == ya else (floor_(b) + up + thick, ya + thick)
            rows = max(1, round((hi_ - lo_) / 2.3))
            for e in range(rows):
                for j in range(12):
                    x0, x1 = -wide + 2 * wide * j / 12, -wide + 2 * wide * (j + 1) / 12
                    ins = r_.uniform(0, .12)
                    inner = hi_ == ya and k + 1 < n
                    marble(g, [[cx(z) + x, y, z + look * ins * (0 if inner else 1)] for x, y in ((x0, lo_ + (hi_ - lo_) * e / rows), (x1, lo_ + (hi_ - lo_) * e / rows), (x1, lo_ + (hi_ - lo_) * (e + 1) / rows), (x0, lo_ + (hi_ - lo_) * (e + 1) / rows))],
                           np.array([0, 0, -1.0 if (look < 0 or inner) else 1.0]), tuple(np.clip(MARBLE * r_.uniform(.9, 1.06), 0, 1)))
            p = [[cx(z) - wide, lo_, z], [cx(z) + wide, lo_, z], [cx(z) + wide, hi_, z], [cx(z) - wide, hi_, z]]
            sol.poly(p, "stone")
            sol.poly(p[::-1], "stone")
        # side walls, sawn in beds, and square pillars left standing
        for s in (-1, 1):
            y0 = min(gy(cx(z) + s * w, z) for z in (a, m, b)) - 2
            rows = int(math.ceil((ya - y0) / 2.4))
            for e in range(rows):
                ins = r_.uniform(0, .22)
                for z, q in ((a, m), (m, b)):
                    lo_, hi_ = y0 + (ya - y0) * e / rows, y0 + (ya - y0) * (e + 1) / rows
                    marble(g, [[cx(z) + s * (w + ins), lo_, z], [cx(q) + s * (w + ins), lo_, q], [cx(q) + s * (w + ins), hi_, q], [cx(z) + s * (w + ins), hi_, z]], np.array([-s, 0, 0.0]), tuple(np.clip(MARBLE * r_.uniform(.88, 1.04), 0, 1)), (0, 0, 1))
            for z, q in ((a, m), (m, b)):  # what the joints between the beds show: stone, not daylight
                facing(g, [[cx(z) + s * (w + .3), y0, z], [cx(q) + s * (w + .3), y0, q], [cx(q) + s * (w + .3), ya + 1.4, q], [cx(z) + s * (w + .3), ya + 1.4, z]], np.array([-s, 0, 0.0]), "stone", (.42, .40, .38), (0, 0, 1))
            p = [[cx(a) + s * w, y0, a], [cx(b) + s * w, y0, b], [cx(b) + s * w, ya, b], [cx(a) + s * w, ya, a]]
            sol.poly(p if s < 0 else p[::-1], "stone")
            for z, look in ((a, -1), (b, 1)):  # the ends of the walls
                if (look < 0 and k == 0) or (look > 0 and k + 1 == n):
                    for e in range(rows):
                        lo_, hi_ = y0 + (ya - y0) * e / rows, y0 + (ya - y0) * (e + 1) / rows
                        marble(g, [[cx(z) + s * w, lo_, z], [cx(z) + s * wide, lo_, z], [cx(z) + s * wide, hi_, z], [cx(z) + s * w, hi_, z]], np.array([0, 0, float(look)]), tuple(np.clip(MARBLE * r_.uniform(.9, 1.05), 0, 1)))
                    sol.poly([[cx(z) + s * w, y0, z], [cx(z) + s * wide, y0, z], [cx(z) + s * wide, ya, z], [cx(z) + s * w, ya, z]][::look * s], "stone")
        if k:
            for s in ((-1,) if k <= 2 else (-1, 1)):  # the bend before the hall carries riders to the right: no pillars there yet
                x = cx(a) + s * 13.6
                y = gy(x, a) - 1.2
                cut_block(g, [x, y, a], R, (3.0, ya + (floor_(zz_[k - 1]) - floor_(a)) - y + .3, 3.6), 500 + k * 2 + s, course=2.2, snow=0, marks=False)
                solid_box([x, y, a], R, (3.0, ya + 8 - y, 3.6))
        for s in (-1, 1):  # lanterns low on the walls
            lantern([cx(m) + s * (w - .9), gy(cx(m) + s * (w - 1), m) + 4.6, m], 1.8, 15)
        for q in range(5):
            x = cx(m) + r_.uniform(-w, w)
            ln = r_.uniform(.8, 2.4)
            g.lathe([(0, -ln), (.05 + ln * .025, -ln * .45), (.12 + ln * .06, .1)], [x, ya, a + r_.uniform(.5, 2)], 5, "snow", ICICLE)
    CAVES.append((z0, z1, lambda z: np.asarray(z, float) * 0, w))
    for z in np.linspace(z0, z1, 7):
        for s in (-1, 0, 1):
            busy.append((float(vc.centre(z)) + s * 26, z, 13.0))


marble_hall()
for z in range(1636, 1712, 8):  # fast riders swing wide out of this bend: no tree stands there
    busy.append((float(vc.centre(z)) + 60, z, 13.0))
banner_arch(3968, 15.0, 8.2, 4, (.62, .80, .95), title="MARBLE HALL", u=0.0)
say("new country", falls2)
