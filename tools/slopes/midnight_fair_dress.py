"""Midnight Fair as it stands: gate, coaster, stalls, yeti and ghost train, giant wheel, helter-skelter, carousel, dodgems, high striker, flume, chair swing, big top.
Run by slope_build.py inside its own names. The pieces are midnight_fair_rides.py's; everything goes into kits of 50 m, which midnight_fair_mesh.py turns into meshes of three grades with one lightmap."""
from midnight_fair_giants import *  # noqa
import midnight_fair_mesh as MM
import midnight_fair_kit as KT
SR = vc.S
WAYS = [vc.way(k) for k in vc.WAYS]
LET = dict(np.load(ROOT / "output/fair/letters.npz"))
YETI = dict(np.load(ROOT / "output/fair/yeti_low.npz"))
UX = np.array([1.0, 0, 0])
KITS = {}      # (half, kind) -> kit; kinds: b built, l landmark (seen from anywhere), s snow that is ridden or lies on something, y the yeti
MOVERS = {}    # name -> (kit, place, yaw)
deck = {d["id"]: d for d in SR.DECKS}
cx = lambda z: float(vc.centre(z))


KIND0 = "b"


def K(z, kind="b"): return KITS.setdefault((int(np.clip((z - ZB) // 50, 0, 2 * N - 1)), KIND0 if kind == "b" else kind), Kit())
def P0(z, u, up=0.0): return np.array([cx(z) + u, gy(cx(z) + u, z) + up, z])
def wall(z): return walls[chunk(z)]


LAND = 37.0  # so far to the side nothing stands where a jump comes down
D = vc.D  # so far down has the big top moved
DOWN = [(q["z"] + 1, q["z"] + 30, 19.0) for q in SR.STEPS if q["d"] < 1 and 1500 < q["z"] < 5400]  # behind the small jumps


def on_way(z, u, r, room=6.5):
    """Would something of radius r stand in a rider's way here, or where a jump lands?"""
    zz = np.arange(z - r - 4, z + r + 5, 3.0)
    if min(np.abs(u - f(zz)).min() for f in WAYS) < r + room: return True
    if any(d["z0"] - r - 2 < z < d["z1"] + r + 4 and abs(u - float(d["u"](np.clip(z, d["z0"], d["z1"])))) < d["w"] + r + 1.5 for d in SR.DECKS): return True
    return any(a < z < b and abs(u) < w for a, b, w in ((184, 304, LAND), (640, 792, LAND), (996, 1052, LAND), (1128, 1296, LAND), (2888, 3060, LAND), (4280, 4444, LAND), (1480 + D, 1690 + D, LAND), *DOWN))


def around(q):  # the outline round points on a plane, one after the other
    q = sorted(map(tuple, np.round(q, 4))); out = []
    for r in (q, q[::-1]):
        k = len(out)
        for p in r:
            while len(out) - k > 1 and (out[-1][0] - out[-2][0]) * (p[1] - out[-2][1]) - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0]) <= 1e-9: out.pop()
            out.append(p)
        out.pop()
    return np.array(out)


def hull(q, z, u, h, turn=0.0):
    """What stops a rider, not seen: walls that lean back by 25 degrees all round, and uphill a long pointed nose, so that nobody ever comes to a stop on it: they slide past, or up and over. q: its corners on the ground (x, z); turn: where the nose points, -1 to 1 across its width."""
    q = np.asarray(q, float); c = q.mean(0); d = q - c; q = c + d * (1 + .35 / np.linalg.norm(d, axis=1).max()); hw = (q[:, 0].max() - q[:, 0].min()) / 2; deep = min(1.75 * hw * (1 + .6 * abs(turn)), 13.0); nose = np.array([q[:, 0].mean() + turn * hw, q[:, 1].min() - deep])
    q = around(q); n = len(q); far_ = lambda a, b: abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])) / math.hypot(*(b - a)); inr = min(far_(q[i], q[(i + 1) % n]) for i in range(n)); h = min(h, .90 * inr / .47); k = 1 - .47 * h / inr
    B = around(np.vstack([q, nose])); T_ = [c + ((p if np.linalg.norm(p - nose) > 1e-3 else np.array([nose[0], q[:, 1].min()])) - c) * k for p in B]; g = wall(z); m = len(B)
    lo = [np.array([p[0], gy(p[0], p[1]) - .35, p[1]]) for p in B]; hi = [np.array([p[0], gy(p[0], p[1]) + h, p[1]]) for p in T_]; mid = np.mean(hi, 0) - [0, h / 2, 0]
    def tri(*f):
        N = np.cross(f[1] - f[0], f[2] - f[0])
        if np.linalg.norm(N) > 1e-6: g.poly(list(f) if N @ (np.mean(f, 0) - mid) > 0 else list(f)[::-1], "stone")
    for i in range(m): j = (i + 1) % m; tri(lo[i], lo[j], hi[j]); tri(lo[i], hi[j], hi[i])
    for i in range(1, m - 1): tri(hi[0], hi[i], hi[i + 1])


def solid_box(z, u, yaw, w, d, h, low=2.0):
    c, R = P0(z, u), rot_y(yaw); hull([(c + R @ np.array([a * w / 2, 0, b * d / 2]))[[0, 2]] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], z, u, h); busy.append((c[0], z, max(w, d) * .62 + 1))


def solid_drum(z, u, r, h, low=2.0, n=8, turn=0.0):
    c = P0(z, u); busy.append((c[0], z, r + 1.2))
    if r < .9: return  # nothing thin stops a rider: poles, masts, small firs, posts
    a = np.radians(lin(0, 360, n + 1))[:-1]; hull([(c[0] + r * math.cos(t), z - r * math.sin(t)) for t in a], z, u, h, turn)


def level(z, u, yaw, w, d):
    """Height for something level on a slope: high enough that the uphill side is only snowed in, not buried."""
    R = rot_y(yaw); y = [gy(*(np.array([cx(z) + u, 0, z]) + R @ np.array([a * w / 2, 0, b * d / 2]))[[0, 2]]) for a in (-1, 0, 1) for b in (-1, 0, 1)]
    return min(y) + .62 * (max(y) - min(y)), max(y) - min(y)


def foot(g, z, u, w, d, yaw, e=.32, top=None, far=False):
    """Snow blown up all round something that stands on a slope, so that it sits in the ground."""
    n = 12; R = rot_y(yaw); r = np.random.default_rng(int(z * 13 + u * 31) % 99991); h = r.uniform(.22, .60, n); h = (h + np.roll(h, 1)) / 2; o = np.array([cx(z) + u, 0, z]); rows = [[], [], []]
    for k in range(n + 1):
        a = 2 * math.pi * k / n; c, s = math.cos(a), -math.sin(a); q = np.array([math.copysign(abs(c) ** e, c) * w / 2, 0, math.copysign(abs(s) ** e, s) * d / 2]); q1 = q / (np.linalg.norm(q) + 1e-6)
        p = o + R @ q; H = h[k % n] if top is None else max(h[k % n], min(9.0 if far else 5.0, top - gy(p[0], p[2]) + .06 - .20 * h[(k * 5) % n]))  # where the ground falls away the snow is piled up to the floor
        hill = max(0.0, -(R @ q1)[2]) ** 4 * min(w, 7.0) * .55  # a bank of snow running up to it from the hill
        for i, (out, up) in enumerate(((.06, H), (min(.35 + H * .30, 1.6) + hill * .42, max(H * .62, hill * .22)), (min(.80 + H * 1.15, 4.2) + hill, -.10))): p = o + R @ (q + q1 * out); rows[i].append([p[0], gy(p[0], p[2]) + up, p[2]])
    old, was = (g.R, g.o, g.k), g._m; g.R, g.o, g.k = np.eye(3), np.zeros(3), 1.0; g._m &= 7 if far else 3; g.skin(rows, "snow", flip=True); g._m = was; g.R, g.o, g.k = old


@contextmanager
def stand(z, u, yaw=0.0, w=5.0, d=3.4, h=3.0, plinth=True, solid=True, kind="b", lean=None, up=0.0, tint=(.70, .62, .60)):
    """Something with a level foot: a boarded plinth down into the snow, snow blown against its uphill side."""
    y, fall = level(z, u, yaw, w, d); g = K(z, kind); r = np.random.default_rng(int(z * 7 + u * 13) % 99991)
    with g.at((cx(z) + u, y + up, z), yaw, lean or (r.uniform(-1.2, 1.2), r.uniform(-1.6, 1.6))):
        if plinth and fall > .35:
            q = [(-w / 2 - .15, -d / 2 - .15), (w / 2 + .15, -d / 2 - .15), (w / 2 + .15, d / 2 + .15), (-w / 2 - .15, d / 2 + .15)]
            for i in range(4): a, b = q[i], q[(i + 1) % 4]; g.poly([(a[0], .03, a[1]), (b[0], .03, b[1]), (b[0], -fall - .8, b[1]), (a[0], -fall - .8, a[1])], "planks", tint, (b[0] - a[0], 0, b[1] - a[1]))
            g.poly([(a, .03, b) for a, b in q][::-1], "planks", tint)
        yield g
    if plinth: foot(g, z, u, w + .3, d + .3, yaw, top=y + up)
    if solid: solid_box(z, u, yaw, w, d, h)


@contextmanager
def round_stand(z, u, r, h, kind="b", yaw=0.0, solid=True, strip="planks", tint=(.62, .56, .58)):
    y, fall = level(z, u, 0, 2 * r, 2 * r); g = K(z, kind)
    with g.at((cx(z) + u, y, z), yaw):
        if fall > .5: g.turn([(r * 1.04, .02), (0, .06)], 12, strip, tint)
        yield g
    foot(g, z, u, 2.08 * r, 2.08 * r, 0, 1.0, top=y, far=True)
    if solid == "soft": busy.append((cx(z) + u, z, r + 1.2))
    elif solid: solid_drum(z, u, r, h)


def bar(g, a, b, w, strip="beam", tint=W1):
    """A plain squared timber, open at its ends."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; M = frame(d, (0, 1, 0) if abs(d[1]) < .95 * np.linalg.norm(d) else (0, 0, 1)); q = [M @ np.array([x * w / 2, y * w / 2, 0]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    old = g._m
    for i in range(4):  # from further off only the sides a rider coming down looks at
        s, t = q[i], q[(i + 1) % 4]; g._m = old if abs((s + t)[2]) > abs((s + t)[0]) + abs((s + t)[1]) or old & NEAR == 0 else old & (NEAR if w < .24 else 3); g._keep = w > .25 and abs(d[1]) > 3; g.poly([b + t, b + s, a + s, a + t], strip, tint, d); g._keep = 0
    g._m = old


# ---- snow to ride on -----------------------------------------------------------
def deck_snow(d, flank=None, step=2.6):
    """The snow on a deck, rolled over at both edges; flank(z, side) gives how far out and how high above the ground its foot lies, None: it hangs over the boards."""
    zz = lin(d["z0"], d["z1"], int((d["z1"] - d["z0"]) / step) + 2); e = lambda z, q: np.array([cx(z) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) - d.get("crown", 0) * q * q + float(SR.deck_bank(d, q, z)), z]); rows = []
    for z in zz:
        r = [e(z, q) for q in (-1, -.93, -.80, -.5, 0, .5, .80, .93, 1)]; out = []
        for s, p in ((-1, r[0]), (1, r[-1])):
            y0 = gy(p[0] + s * .4, z); f = flank(z, s) if flank else None
            if f: k = min(f, .4 + 1.15 * max(p[1] - y0, 0)); q = np.array([p[0] + s * k, min(gy(p[0] + s * k, z) - .15, p[1] - .05), z]); m = p * .55 + q * .45 + [0, .22 * (p[1] - q[1]) ** .5, 0]; out.append((m, q))
            else: low = max(p[1] - .85, min(y0 - .15, p[1] - .1)); out.append((np.array([p[0] + s * .30, p[1] - .28, z]), np.array([p[0] + s * .12, low, z])))
        rows.append([out[0][1], out[0][0]] + r + [out[1][0], out[1][1]])
    foot = [np.array([p[0], min(gy(p[0], zz[0] - 2.4) - .18, p[1]), zz[0] - 2.4]) for p in rows[0]]; rows[0] = [np.array([p[0], min(p[1], gy(p[0], p[2]) + .16), p[2]]) for p in rows[0]]; rows = [foot] + rows
    ends = [p + [0, -.75, .10] for p in rows[-1]]; mid = [p + [0, -.30, .32] for p in rows[-1]]
    P = np.array(rows + [mid, ends]); by = {}
    for i in range(len(P) - 1): by.setdefault(int((P[i][5][2] - ZB) // 50), []).append(i)
    for h, ii in by.items(): KITS.setdefault((h, "s"), Kit()).skin(P[ii[0]:ii[-1] + 2, ::-1], "snow")
    for i in range(len(rows) - 1):
        for k in range(1, P.shape[1] - 2): wall(P[i][k][2]).poly([P[i][k], P[i + 1][k], P[i + 1][k + 1], P[i][k + 1]], "stone")
        for s, k in ((-1, 1), (1, -2)):  # and walls below it, so nobody ends up among the posts
            a, b = P[i][k], P[i + 1][k]; ha, hb = a[1] - gy(a[0], a[2]), b[1] - gy(b[0], b[2])
            if max(ha, hb) > .12: xa, xb = a[0] + s * (.6 + .5 * max(ha, 0)), b[0] + s * (.6 + .5 * max(hb, 0)); f = [[xa, gy(xa, a[2]) - .3, a[2]], [xb, gy(xb, b[2]) - .3, b[2]], b, a]; wall(a[2]).poly(f if s < 0 else f[::-1], "stone")
    r = rows[-1]; wall(zz[-1]).poly([[r[1][0], gy(r[1][0], zz[-1]) - 1, zz[-1]], [r[-2][0], gy(r[-2][0], zz[-1]) - 1, zz[-1]], r[-2], r[1]], "stone")
    if flank is None:  # boards below it
        for i in range(2, len(zz) - 1, 6): j = min(i + 6, len(zz) - 1); K((zz[i] + zz[j]) / 2).skin([[e(z, q) - [0, .56, 0] for q in (-.99, -.6, 0, .6, .99)] for z in zz[i:j + 1]], "planks", (.55, .47, .45), su=.6)
    # lamps along the edge where it ends
    q = [e(zz[-1], t) + [0, .10, .16] for t in lin(-1, 1, 13)]; K(zz[-1] - 2).row(q, .8, None, .11, 1, colours=[ROSE, AMBER], far=1); K(zz[-1] - 2).pool(e(zz[-1], 0) + [0, 2.0, -1.5], AMBER, 1.6, 13)
    if flank is None or d["id"] == "coaster":  # thin posts along both edges with big lamps on a cable, and their light on the snow
        was = {}
        for i, z in enumerate(np.arange(zz[0] + 9, zz[-1] - 3, 12.0)):
            for s in (-1, 1):
                p = e(z, s * .985); q = p + [s * .35, 3.5, 0]; K(z).turn([(.10, -1.0), (.075, .2), (.05, 3.5), (0, 3.6)], 5, "canvas", REDP if i % 2 else CREAM, p + [s * .35, 0, 0])
                if s in was: KT.chain(K(z), was[s], q, .55, ((AMBER, WARM), (ROSE, WARM))[s > 0], .8)
                was[s] = q
            K(z).pool(e(z, 0) + [0, 3.2, 0], (AMBER, ROSE, WARM, AQUA)[i % 4], 1.7, 15)
    for z in zz[::3]: busy.append((e(z, 0)[0], z, d["w"] + 2.5))
    return e


def trestle(z, xs, top, tint=(.92, .84, .78), kind="b", brace=4.2, w=.30, far=True):
    """One bent across the way: posts from the snow up to top, ties and crosses between them."""
    g = K(z, kind); foot = [np.array([x, gy(x, z) - .6, z]) for x in xs]; h = max(top - f[1] for f in foot)
    if h < 1.1: return
    for f in foot: bar(g, f, [f[0], top, z], w, "beam", tint)
    bar(g, [xs[0] - .5, top - w * .5, z], [xs[-1] + .5, top - w * .5, z], w * 1.1, "beam", tint); n = max(1, int(h / brace))
    with g.only(NEAR | MID):
        for k in range(n):
            y0, y1 = top - h * (k + 1) / n + .3, top - h * k / n - .3
            for a, b in zip(foot[:-1], foot[1:]):
                if y1 < max(a[1], b[1]): continue
                q0 = max(y0, min(a[1], b[1]) + .3); bar(g, [a[0], q0, z - .12], [b[0], y1, z - .12], w * .55, "beam", tint); bar(g, [b[0], q0, z + .12], [a[0], y1, z + .12], w * .55, "beam", tint)
            if k: bar(g, [foot[0][0], y1 + .3, z], [foot[-1][0], y1 + .3, z], w * .6, "beam", tint)


def track(pts, gauge=.42, kind="b", posts=5.0, tint=(.92, .84, .78), rail=(.85, .80, .76), ties=1.1, lamps=None, trest=True, snow=True):
    """A coaster track: two rails on sleepers over a spine of timber, on posts down to the snow. The board runs on its middle line at the height given."""
    p = np.asarray(pts, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); at = lambda s: np.array([np.interp(s, L, p[:, k]) for k in range(3)]); n = max(2, int(L[-1] / 2.2)); S_ = lin(0, L[-1], n + 1); Q = np.array([at(s) for s in S_]); T = np.gradient(Q, axis=0); side = np.cross([0, 1.0, 0], T); side /= np.linalg.norm(side, axis=1, keepdims=True)
    cut = lambda i0, i1: K((Q[i0][2] + Q[min(i1, n)][2]) / 2, kind)
    for i in range(0, n, 6):
        j = min(i + 6, n); g = cut(i, j)
        for s in (-1, 1): g.pipe(Q[i:j + 1] + side[i:j + 1] * s * gauge - [0, .06, 0], .055, 5, "steel", rail, False)
        with g.only(NEAR | MID): g.pipe(Q[i:j + 1] - [0, .42, 0], .14, 4, "beam", tint, False)
        if snow: g.pipe(Q[i:j + 1] - [0, .17, 0], .24, 5, "snow", W1, False, flat=.45)
    for s in np.arange(.4, L[-1], ties):
        c = at(s); i = min(int(s / L[-1] * n), n - 1); g = K(c[2], kind)
        with g.only(NEAR): bar(g, c - side[i] * (gauge + .28) - [0, .20, 0], c + side[i] * (gauge + .28) - [0, .20, 0], .15, "beam", tint)
    if trest:
        for s in np.arange(1.2, L[-1], posts):
            c = at(s); i = min(int(s / L[-1] * n), n - 1); h = c[1] - gy(c[0], c[2])
            if h > .5: w = .45 + .085 * h; trestle(c[2], [c[0] - w, c[0] + w], c[1] - .30, tint, kind, 4.2, .20 if h < 9 else .27)
    if lamps:
        for s in np.arange(.8, L[-1], 1.5):
            c = at(s); i = min(int(s / L[-1] * n), n - 1)
            for e in (-1, 1): K(c[2], kind).lamp(c + side[i] * e * (gauge + .30) - [0, .12, 0], lamps[int(s / 1.5) % len(lamps)], .085, 1, (s / 4.5) % 1, NEAR | MID | (FAR if int(s / 1.5) % 2 == 0 else 0))
    return Q


# ---- the gate ------------------------------------------------------------------
with stand(60, 0, 0, 40, 2, 3, plinth=False, solid=False, lean=(0, 0)) as g: gate(g, LET)
for s in (-1, 1): solid_drum(60, s * 19, 3.0, 8)
for s, cell in ((-1, 0), (1, 0)):
    for z, u, yaw in ((70, 27, 35), (42, 25.5, 20)):
        with round_stand(z, s * u, 1.5, 3, yaw=s * yaw) as g: booth(g, cell, "roof" if s < 0 else "stripeb", (TEALP, REDP)[z > 50], int(z))
for s in (-1, 1):
    for z in (28, 48): fence(K(z), P0(z - 9, s * 15.5), P0(z + 9, s * 16.2), gy)

# ---- lips: ropes of lamps lie on the snow ------------------------------------------
for q in SR.STEPS:
    v = np.arange(q["a"] + 1, q["b"] - .5, 1.25); pts = [np.array([cx(float(SR.lip(q, a))) + a, 0, float(SR.lip(q, a)) - .35]) for a in v]
    for k, p in enumerate(pts): p[1] = gy(p[0], p[2]) + .13; K(p[2]).lamp(p, (ROSE, AMBER)[k % 2], .12, 1, (k / 3) % 1, 7 if k % 2 == 0 else 3)
    for g_, a in zip(range(9), np.arange(q["a"] + 4, q["b"] - 2, 11)): z = float(SR.lip(q, a)); K(z).pool(P0(z - 2.2, a, 2.2), AMBER, 1.15, 13)
    for s, a in ((-1, q["a"] - .5), (1, q["b"] + .5)):  # a tall lamp at each end
        z = float(SR.lip(q, a)); g = K(z)
        with g.at(P0(z, a)):
            g.turn([(.30, -1), (.26, .3), (.14, .5)] + [(.11, y) for y in lin(.6, 5.0, 12)] + [(.22, 5.1), (.26, 5.25)], 8, "canvas", CREAM, flute=BARLEY(2, .18)); g.turn([(.20, 5.25), (.34, 5.45), (.36, 5.9), (.14, 6.2), (0, 6.25)], 8, "gold")
            with g.lit(1.0): g.ball((0, 5.68, 0), .33, "canvas", AMBER, 8, 5)
            g.lamp((0, 5.7, 0), AMBER, .55, 0, 0, 7); g.pool((0, 5.4, 0), AMBER, 2.2, 18); g.turn([(.40, 6.0), (.30, 6.25), (0, 6.42)], 8, "snow")

# ---- the coaster --------------------------------------------------------------------
d = deck["coaster"]; e = deck_snow(d)
WOOD = (.96, .86, .78)
for z in np.arange(d["z0"] + 9, d["z1"], 6.4):
    x = [e(z, q)[0] for q in (-.96, -.34, .34, .96)]; trestle(z, x, e(z, 0)[1] - .55, WOOD, brace=3.4)
for s in (-1, 1):
    pts = [e(z, s) + [s * .20, -.62, 0] for z in np.arange(d["z0"] + 7, d["z1"] + .1, 3.05)]
    for i in range(0, len(pts) - 1, 8):
        q = np.array(pts[i:i + 9]); g = K(q[:, 2].mean()); g.skin([q - [0, .40, 0], q + [0, .16, 0]], "bead", flip=s > 0, u=lin(0, 1.2 * (len(q) - 1), len(q)) / 4); g.row(q + [s * .10, -.1, 0], .62, None, .075, 1, colours=[AMBER, AMBER, ROSE])
        with g.only(NEAR | MID):
            for a, b in zip(q[:-1], q[1:]):
                y = min(gy(a[0], a[2]), gy(b[0], b[2]))
                if a[1] - y > 2: bar(g, [a[0], gy(a[0], a[2]) + .2, a[2]], b - [0, .5, 0], .14, "beam", WOOD)
RAILS = {r["id"]: r for r in SR.rails()}
track(RAILS["coaster_rail"]["points"], posts=4.4, lamps=[AMBER, WARM])
# the old ride itself, up on the bank: out over three hills and back on a long chain lift
C_ = np.array([(-54, 262, 5), (-52, 285, 9), (-53, 318, 19), (-55, 345, 26), (-57, 362, 26.5), (-59, 392, 13), (-61, 416, 8), (-62, 440, 14), (-64, 462, 19), (-66, 484, 13), (-67, 508, 7), (-69, 530, 11), (-70, 548, 14), (-72, 570, 9), (-75, 592, 6), (-82, 606, 7), (-90, 602, 8.5), (-94, 585, 10), (-94, 540, 12), (-92, 480, 13), (-90, 420, 14), (-87, 350, 14), (-83, 300, 12), (-76, 268, 9), (-66, 252, 6), (-57, 253, 5), (-54, 262, 5)], float)
from numpy import interp as _i
def smooth_path(C, step=2.0):
    t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); s = np.arange(0, t[-1], step); M = np.zeros((len(C), 3)); M[1:-1] = (C[2:] - C[:-2]) / (t[2:] - t[:-2])[:, None]; M[0] = M[-1] = (C[1] - C[-2]) / (t[1] - t[0] + t[-1] - t[-2]); o = []
    for a in s:
        i = min(np.searchsorted(t, a, "right") - 1, len(C) - 2); h = t[i + 1] - t[i]; q = (a - t[i]) / h; o.append((2 * q ** 3 - 3 * q * q + 1) * C[i] + (q ** 3 - 2 * q * q + q) * h * M[i] + (3 * q * q - 2 * q ** 3) * C[i + 1] + (q ** 3 - q * q) * h * M[i + 1])
    return np.array(o)
C = smooth_path(C_); y0 = np.array([gy(cx(b) + a, b) for a, b, _ in C]); y0 = np.convolve(np.pad(y0, 12, "edge"), np.ones(25) / 25, "valid"); RIDE = np.stack([[cx(b) + a for a, b, _ in C], y0 + C[:, 2], C[:, 1]], 1)
RIDE[:, 1] = np.maximum(RIDE[:, 1], [gy(a, c) + 2.4 for a, _, c in RIDE]); track(RIDE, kind="l", posts=7.0, ties=2.2, lamps=[AMBER, AMBER, ROSE], tint=(1.0, .92, .84), rail=REDP)
for k in range(4):  # the train, stuck at the top of the first hill for years
    i = int(np.argmin(np.abs(RIDE[:60, 2] - (352 - k * 2.6)))); a, b = RIDE[i], RIDE[i + 1]; f = b - a
    with K(a[2], "l").at(a + [0, .05, 0], R=frame(f)) as g: ghost_car(g, (REDP, BLUEP)[k % 2])
z = 338; i = int(np.argmin(np.abs(RIDE[:60, 2] - z)))
with K(z, "l").at(RIDE[i] + [1.0, -6.5, -4.6], -14) as g:
    letters(g, "THE OLD RATTLER", LET, 26, (0, 0, 0), 0, (1.0, .70, .24), REDP, 1, .10, 1.6, .4)
    for x in (-9, 0, 9): g.pool((x, 0, -4), AMBER, 2.6, 22)
    for y in (-.6, 4.6): bar(g, (-13.5, y, .6), (13.5, y, .6), .22, "beam", WOOD)
    for x in (-12, -4, 4, 12): bar(g, (x, -9, .75), (x, 5.2, .75), .22, "beam", WOOD)

# ---- the street of stalls ---------------------------------------------------------------
r_ = np.random.default_rng(5)
GOODS = [(3, "food", "roof", REDP), (8, "bears", "stripeb", TEALP), (10, "ducks", "roof", BLUEP), (9, "food", "stripeb", PLUMP), (8, "bears", "roof", REDP), (3, "food", "stripeb", GREENP), (10, "ducks", "roof", TEALP), (9, "food", "roof", BLUEP)]
ST = [(312, -12.5, -50), (331, 12.0, 52), (352, -11.2, -62), (372, 13.0, 60), (394, -11.4, -64), (415, 13.2, 62), (436, -11.4, -64), (458, 13.4, 58), (510, 11.6, 50)]
for k, (z, u, yaw) in enumerate(ST):
    c, goods, stripe, tint = GOODS[k % len(GOODS)]
    with stand(z, u, yaw, 5.4, 3.6, 3.4) as g: stall(g, c, 5.0, 3.2, goods, stripe, tint, k * 3 + 1, (AMBER, WARM)[k % 2])
with stand(322, 10.5, 38, 2.2, 1.6, 2.4) as g: popcorn(g)
with stand(384, -10.6, -48, 2.2, 1.6, 2.4) as g: popcorn(g, "stripeb")
with round_stand(300, -10.5, 1.5, 3, yaw=-20) as g: booth(g, 0, "roof", PLUMP, 5)
with round_stand(316, 17.5, 1.5, 3, yaw=20) as g: booth(g, 1, "stripeb", PLUMP, 6)


def pole(z, u, h=7.4, tint=REDP, solid=True):
    g = K(z)
    with g.at(P0(z, u)): g.turn([(.22, -1), (.20, .5), (.11, .8)] + [(.10, y) for y in lin(1.0, h - .3, 7)] + [(.16, h - .2), (.12, h)], 6, "canvas", CREAM, flute=BARLEY(2, .2)); finial(g, h, .9)
    if solid: solid_drum(z, u, .35, h, n=5)
    return P0(z, u, h - .1)


for k, z in enumerate((306, 342, 383, 425, 466)):
    a, b = pole(z, -8.9), pole(z + 3, 10.6); garland(K(z), a, b, 1.5); K(z).pool((a + b) / 2 - [0, 2.0, 0], WARM, 1.2, 14)
    if k: garland(K(z), last_[0], a, 2.2); garland(K(z), last_[1], b, 2.2)
    last_ = (a, b)
for z, u, s in ((324, -8.8, 1), (404, 10.4, -1), (446, -8.6, 1), (362, 10.4, -1), (520, -10, 1)):
    with K(z).at(P0(z, u), 0 if s > 0 else 180) as g: lamp_post(g, 4.8, (TEALP, REDP)[z % 4 == 0])
    solid_drum(z, u, .3, 5, n=5)


def awning(pts):
    """The long toffee counter: a ridge pole over striped canvas on low twisted posts. Its ridge is ridden."""
    p = np.asarray(pts, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = int(L[-1] / 1.5); q = np.array([[np.interp(s, L, p[:, k]) for k in range(3)] for s in lin(0, L[-1], n + 1)]); hh = np.array([a[1] - gy(a[0], a[2]) for a in q])
    for i in range(0, n, 12):
        j = min(i + 12, n); Q = q[i:j + 1]; H = hh[i:j + 1][:, None]; g = K(Q[:, 2].mean()); g.pipe(Q - [0, .07, 0], .075, 6, "gold", W1, True)
        for s in (-1, 1):
            w = np.minimum(1.25, .35 + H * .6); a, m, b = Q - [0, .10, 0], Q + np.column_stack([s * w * .55, -.10 - .30 * H.clip(0, 1.3), 0 * w]), Q + np.column_stack([s * w, -.12 - .42 * H.clip(0, 1.5), 0 * w]); g.skin([b, m, a], "roof" if s < 0 else "stripeb", u=lin(0, (j - i) * .75 / 4, j - i + 1), both=True, flip=s < 0)
            with g.only(NEAR | MID): t = np.abs(np.sin(np.arange(2 * (j - i) + 1) * math.pi / 2 + .35)) ** .7; X = np.array([[np.interp(x, range(len(b)), b[:, c]) for c in range(3)] for x in lin(0, len(b) - 1, 2 * (j - i) + 1)]); g.skin([X - np.column_stack([0 * t, .13 + .16 * t, 0 * t]), X], "carve", u=lin(0, (j - i) * .75, len(t)) / 4, both=True, flip=s < 0)
            g.row(b + [s * .05, -.04, 0], .5, AMBER, .05, 1)
            for k in range(0, len(Q), 3):
                if H[k][0] > .75: b_ = b[k]; g.turn([(.05, 0), (.07, .1)] + [(.045, y) for y in lin(.15, max(.2, b_[1] - gy(b_[0], b_[2]) - .02), 4)], 5, "canvas", CREAM, (b_[0] - s * .1, gy(b_[0], b_[2]) - .05, b_[2]))
        g.pillow([[x + [0, -.08 - .22 * abs(t), 0] + UX * t * .55 for x in Q] for t in (-1, -.35)], .10, .04, seed=i); g.pool(Q.mean(0) + [0, 1.2, 0], AMBER, .9, 9)


awning(RAILS["garland"]["points"])

# ---- the yeti and the ghost train ---------------------------------------------------------
vault = SR.CEILINGS[0]; zv = lin(341, 537, 50); vu = np.interp(zv, [q[0] for q in vc.CEILINGS[0]["path"]], [q[1] for q in vc.CEILINGS[0]["path"]]); vy = np.array([gy(cx(z) + u, z) for z, u in zip(zv, vu)])
arch_ = lambda a, h, n: [(a * math.cos(t), h * abs(math.sin(t)) ** .72) for t in np.radians(lin(0, 180, n))]
inner = np.array([[[cx(z) + u + x, y - .9 + yy, z] for x, yy in arch_(8.5, 9.9, 13)] for z, u, y in zip(zv, vu, vy)])
outer = np.array([[[cx(z) + u + x, y - .9 + yy, z] for x, yy in arch_(10.6 + .5 * math.sin(z * .21), 11.2 + .5 * math.sin(z * .13 + 1), 13)] for z, u, y in zip(zv, vu, vy)])
outer[:, 0, 1] = [min(p[1], gy(p[0], p[2]) - 1) for p in outer[:, 0]]; outer[:, -1, 1] = [min(p[1], gy(p[0], p[2]) - 1) for p in outer[:, -1]]
leant = outer.copy(); leant[:, 0, 0] += 2.6; leant[:, -1, 0] -= 2.6; leant[:, 0, 1] = [gy(p[0], p[2]) - .4 for p in leant[:, 0]]; leant[:, -1, 1] = [gy(p[0], p[2]) - .4 for p in leant[:, -1]]  # its walls lean back for whoever comes against them from outside
KIND0 = "g"  # inside the ghost train: seen from in there only, so it is simple and gone much sooner
for i in range(0, 49, 7):
    j = min(i + 7, 49); g = K(zv[(i + j) // 2]); s_ = K(zv[(i + j) // 2], "s")
    with g.only(NEAR | MID): g.skin(inner[i:j + 1].transpose(1, 0, 2), "night", (1.5, 1.45, 1.9), u=np.arange(j - i + 1) * 1.0 + i, flip=False, fold=True)
    s_.skin(outer[i:j + 1].transpose(1, 0, 2), "snow", flip=True)
for i in range(0, 49):
    for k in range(0, 12, 2):
        f = [inner[i][k], inner[i][k + 2], inner[i + 1][k + 2], inner[i + 1][k]]; c = np.mean(f, 0); n = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(zv[i]).poly(f if n @ (np.array([cx(zv[i]) + vu[i], vy[i] + 3, zv[i]]) - c) > 0 else f[::-1], "stone")
        if i % 2 == 0 and i < 48: f = [leant[i][k], leant[i][k + 2], leant[i + 2][k + 2], leant[i + 2][k]]; c = np.mean(f, 0); n = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(zv[i]).poly(f if n @ (c - np.array([cx(zv[i]) + vu[i], vy[i], zv[i]])) > 0 else f[::-1], "stone")
    if i % 3 == 0: busy.append((cx(zv[i]) + vu[i], zv[i], 13))
for i in range(2, 49, 3):  # ribs with lamps, every one a colour
    c = [VIOL, AQUA, MINT, ROSE][(i // 3) % 4]; g = K(zv[i]); A = inner[i]; mid = A.mean(0); q = [p + (mid - p) * .035 for p in A]; g.pipe(q, .20, 6, "carve", W1, False); g.row([p + (mid - p) * .03 + [0, 0, -.12] for p in q], .75, c, .085, 1, far=2); g.pool([cx(zv[i]) + vu[i], vy[i] + 6.6, zv[i]], c, 2.3, 15)
rg = np.random.default_rng(3)
for k, z in enumerate(np.arange(358, 532, 9.5)):  # who lives in there
    s = 1 if k % 2 else -1; u = float(np.interp(z, zv, vu)); y = float(np.interp(z, zv, vy)); g = K(z)
    if k % 5 != 3:
        with g.at((cx(z) + u + s * 6.7, y + .55 + rg.uniform(0, 1.6), z), -s * 38): ghost(g, rg.uniform(1.0, 1.7), [(.80, .95, .92), (.95, .80, .95), (.80, .88, 1.0)][k % 3], .42)
    else:
        with g.at((cx(z) + u + s * 6.2, gy(cx(z) + u + s * 6.2, z) + .1, z), s * 8, (0, -s * 5)): ghost_car(g, (PLUMP, TEALP)[k % 2])
    with g.only(NEAR | MID):
        Kit.coarse = True
        for j in range(2):
            with g.at((cx(z) + u + rg.uniform(-4, 4), y + rg.uniform(6.0, 7.4), z + rg.uniform(-4, 4)), rg.uniform(-40, 40), (rg.uniform(-10, 10), rg.uniform(-14, 14))): bat(g, rg.uniform(.7, 1.2))
        Kit.coarse = False
track(RAILS["ghost_rail"]["points"], posts=3.6, lamps=[MINT, VIOL])
KIND0 = "b"
zy, uy = 339.5, 28.0
with K(zy, "y").at((cx(zy) + uy, gy(cx(zy) + uy, zy) - .35, zy)) as g:
    form(g, YETI)
    for s in (-1, 1): g.pool((s * 9, 7, -15), WARM, 3.0, 24); g.pool((s * 5.5, 15, -10), AMBER, 1.6, 15)
    g.pool((0, 5, 5), MINT, 3.0, 18)
for s in (-1, 1):
    c = np.array([cx(zy) + uy + s * 9.6, 0, zy + 1]); solid_drum(zy + 1, uy + s * 10.6, 3.4, 9)
with stand(326, 13.4, 24, 8.6, .8, 5, plinth=False, solid=False, lean=(0, 1.5)) as g:  # the board out in front
    for s in (-1, 1): post(g, s * 3.6, .2, -2.2, 4.6, CREAM, .14)
    fascia(g, 1, 7.6, 2.6, 0, PLUMP, MINT, .8); g.pool((0, 3.8, -2.4), MINT, 1.8, 12)
for s in (-1, 1): solid_drum(326 + s * -1.5, 13.4 + s * 3.4, .3, 4, n=5)
i = 49; g = K(530); ring_i, ring_o = inner[i], outer[i]  # the way out: a painted front over the hole
g.skin([ring_i + [0, 0, .25], ring_i * .45 + ring_o * .55 + [0, 0, .35]], "carve", u=lin(0, 6, 13), flip=True); g.skin([ring_i * .45 + ring_o * .55 + [0, 0, .35], ring_o * 1.0 + [0, .25, .25]], "panel", u=lin(0, 7, 13), flip=True, both=True); g.row(ring_i * .52 + ring_o * .48 + [0, 0, .5], .6, MINT, .09, 1)
with g.at((ring_o[6][0], ring_o[6][1] - .3, ring_o[6][2] + .2), 172): ghost(g, 2.3, (.85, .97, .95), .5)

# ---- the giant wheel -------------------------------------------------------------------------
zw, uw = 672.0, -2.0; hub = P0(zw, uw, 32.0); g = Kit(); wheel(g, 29.0); MOVERS["Wheel"] = (g, hub, 0.0)
g = K(zw, "l")
with g.at((hub[0], 0, zw)): wheel_stand(g, hub[1], 39.5, lambda x, z: gy(hub[0] + x, zw + z))
for s in (-1, 1): solid_drum(zw, uw + s * 39.5, 3.0, 10)
for k in range(6): a = math.radians(60 * k + 30); g.pool(hub + [24 * math.cos(a), 24 * math.sin(a), -5], (AMBER, ROSE, WARM)[k % 3], 2.2, 34)

# ---- helter-skelter and its slide ---------------------------------------------------------------
d = deck["slide"]; e = deck_snow(d)
for z in np.arange(d["z0"] + 12, d["z1"], 7.0): trestle(z, [e(z, q)[0] for q in (-.94, 0, .94)], e(z, 0)[1] - .5, (1.0, .80, .40), brace=3.6)
for s in (-1, 1):  # the chute: striped boards standing up on both sides, a gilded rim with lamps
    zz = np.arange(d["z0"] + 6, d["z1"] + .1, 3.05)
    for i in range(0, len(zz) - 1, 8):
        z = zz[i:i + 9]; b = np.array([e(a, s) for a in z]); grow = np.clip((z - d["z0"] - 6) / 14, 0, 1)[:, None]; o = np.array([0, 1.0, 0]); X = UX * s; lo, up_ = b + X * .24 - o * 1.25, b + X * .62 + o * (.10 + .62 * grow); g = K(z.mean()); g.skin([lo, up_], "stripeb", flip=s > 0, u=lin(0, .75 * (len(z) - 1), len(z)) / 2); g.skin([up_, b + X * .30 + o * (.02 + .55 * grow), b + X * .22 - o * .1], "beam", (1.0, .78, .22), flip=s > 0); g.pipe(up_, .10, 6, "gold", W1, False); g.pipe(up_ + o * .10, .11, 5, "snow", W1, False, flat=.7); g.row(up_ + X * .13 - o * .25, .60, None, .08, 1, colours=[AMBER, AQUA, AMBER])
with round_stand(934, -39.6, 4.8, 18, "l", 40) as g: helter(g)

# ---- the carousel -------------------------------------------------------------------------------
d = deck["carousel"]; e = deck_snow(d, lambda z, s: 5.0 if z < 951 else .55); zc, uc = 962.0, 0.0; y = gy(cx(zc), zc); base = float(d["y"](zc)) - 5.6 - 1.35
with K(zc).at((cx(zc), base, zc)) as g: carousel_still(g); g.turn([(12.0, -4.5), (12.0, 0)], 32, "stone", (.72, .74, .84)); carousel_crown(g)
g = Kit(); carousel_turning(g); MOVERS["Carousel"] = (g, np.array([cx(zc), base + .26, zc]), 0.0)
solid_drum(zc, uc, 11.4, base + 5.2 - y, n=14)

# ---- the dodgems ---------------------------------------------------------------------------------
hall = vc.CEILINGS[1]; hz = np.arange(851, 984, 6.6); hu = np.interp(hz, [q[0] for q in hall["path"]], [q[1] for q in hall["path"]]); hy = np.array([gy(cx(z) + u, z) for z, u in zip(hz, hu)]); hy = np.convolve(np.pad(hy, 3, "reflect", reflect_type="odd"), np.ones(7) / 7, "valid"); W_ = 13.2
sec = [(-1.10, 7.6), (-1.0, 8.2), (-.62, 9.9), (-.28, 11.1), (0, 12.0), (.28, 11.1), (.62, 9.9), (1.0, 8.2), (1.10, 7.6)]
R_ = np.array([[[cx(z) + u + a * W_, y + h, z] for a, h in sec] for z, u, y in zip(hz, hu, hy)])
for i in range(0, len(hz) - 1, 7):
    j = min(i + 7, len(hz) - 1); g = K(hz[(i + j) // 2]); g.skin(R_[i:j + 1].transpose(1, 0, 2)[::-1], "roof", (.95, .90, .90), u=np.arange(j - i + 1) * 1.65, flip=True)
    with g.only(NEAR | MID): g.skin(R_[i:j + 1].transpose(1, 0, 2)[::-1] - [0, .3, 0], "night", (1.7, 1.6, 1.8), u=np.arange(j - i + 1) * 1.65, flip=False, fold=True)
    K(hz[(i + j) // 2], "s").skin(R_[i:j + 1, 1:-1].transpose(1, 0, 2)[::-1] + [0, .42, 0], "snow", flip=True)
for i, (z, u, y) in enumerate(zip(hz, hu, hy)):
    g = K(z); T = [np.array([cx(z) + u + a * W_, y + h - .55, z]) for a, h in sec]
    if i % 2 == 0:
        for s in (-1, 1): x = cx(z) + u + s * W_ * .985; post(g, x, z, gy(x, z) - .8, y + 7.7, CREAM, .22); solid_drum(z, u + s * W_ * .985, .4, 7, n=5); g.slab([(q * -s + x, r + y) for q, r in [(0, 5.6), (.5, 5.9), (1.4, 7.0), (2.6, 7.7), (0, 7.7)]][::-s], .12, "carve", W1, REDP, .04, z=z - .06)
        g.pipe(T[1:-1], .16, 5, "gold", W1, False); g.row([p + [0, -.22, 0] for p in T[1:-1]], .9, None, .085, 1, colours=[AMBER, AQUA, AMBER, ROSE], far=2)
    if i % 3 == 1: g.pool((cx(z) + u, y + 7.8, z), (WARM, AQUA, ROSE)[(i // 3) % 3], 3.0, 19)
for s in (-1, 1):  # along the eaves
    q = np.array([[cx(z) + u + s * 1.12 * W_, y + 7.7, z] for z, u, y in zip(hz, hu, hy)])
    for i in range(0, len(q) - 1, 7): Q = q[i:i + 8]; g = K(Q[:, 2].mean()); g.skin([Q - [0, .9, 0], Q + [0, .12, 0]], "carve", u=np.arange(len(Q)) * 1.65, flip=s < 0, both=True); g.row(Q + [s * .1, -.85, 0], .62, AMBER, .08, 1); valance(g, *[Q[k] - [0, .85, 0] for k in ((0, -1) if s < 0 else (-1, 0))], .6, 4 * len(Q), "stripeb")
for z, sgn, name in ((hz[0], -1, True), (hz[-1], 1, False)):  # its two gable fronts
    i = 0 if sgn < 0 else -1; T = R_[i] + [0, 0, sgn * .05]; low = np.array([[p[0], T[0][1] - .75 + 1.5 * math.cos(a * math.pi / 2), p[2]] for p, (a, _) in zip(T, sec)]); low[:, 1] = np.minimum(low[:, 1], T[:, 1] - .3); top = T + [0, .85, 0]; g = K(z, "b"); g.skin([low, low * .7 + top * .3], "bead", u=lin(0, 6, 9), flip=sgn < 0); g.skin([low * .7 + top * .3, top], "siding", (.045, .16, .40), u=lin(0, 5, 9), flip=sgn < 0); g.pipe(top, .14, 6, "gold", W1); g.pipe(top + [0, .12, 0], .20, 6, "snow", W1, flat=.7); g.row(top + [0, -.25, sgn * .15], .55, None, .09, 1, colours=[AQUA, ROSE, AMBER]); g.row(low + [0, .2, sgn * .15], .55, AMBER, .08, 1)
    if name:
        with g.at((T[4][0], T[4][1] - 2.05, z - .55)): letters(g, "DODGEMS", LET, 12.5, (0, 0, 0), 0, (.30, .95, 1.0), PLUMP, 1, .08, 0, .35, AQUA, .6)
        g.pool((T[4][0], T[4][1] - 1, z - 5), AQUA, 2.6, 20)
rb = np.random.default_rng(9)
for k, z in enumerate(np.arange(858, 982, 8.5)):  # the cars, snowed in along both sides
    for s in (-1, 1):
        u = float(np.interp(z, hz, hu)) + s * rb.uniform(9.6, 11.6)
        if rb.random() < .85:
            with K(z).at(P0(z, u, .05), rb.uniform(0, 360), (rb.uniform(-6, 6), rb.uniform(-6, 6)), scale=1.25) as g: bumper(g, [REDP, TEALP, BLUEP, YELP, PLUMP, GREENP][k % 6], True, k)
            solid_drum(z, u, 1.1, 1.6, n=6)

# ---- the steel rails that riders grind: queue rails with lamps -------------------------------------
for id_ in ("fence", "swing_rail"):
    p = np.array(RAILS[id_]["points"]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); g = K(p[:, 2].mean()); g.pipe(p - [0, .07, 0], .08, 8, "gold", (1.1, 1.0, .9))
    for s in np.arange(.8, L[-1], 2.6):
        c = np.array([np.interp(s, L, p[:, k]) for k in range(3)]); y = gy(c[0], c[2]); h = c[1] - y
        g.turn([(.10, -.5), (.10, h * .2), (.14, h * .28), (.07, h * .4), (.06, h * .75), (.12, h * .85), (.05, h - .08)], 7, "beam", REDP, (c[0], y, c[2]))
    g.pipe(p - [0, .5, 0] * np.clip((p[:, 1] - [gy(a, b) for a, _, b in p])[:, None], 0, 1), .045, 5, "steel", REDP, False); g.row(p + [-.13, -.16, 0], .9, None, .07, 1, colours=[AMBER, WARM, ROSE]); g.pool(p[len(p) // 2] + [0, 2, 0], WARM, 1.3, 14)

# ---- high striker: the trigger stands here -----------------------------------------------------------
STAND = (1086.5, 15.5)
with stand(*STAND, 14, 3.4, 3.0, 14, kind="l", lean=(0, 0)) as g:
    striker(g); g.pipe([(0, 14.5, .6), (0, 19.2, .3)], .22, 7, "gold")
    with g.at((0, 23.2, .3)): hook(g, 3.1)  # where the golden moon hung
for s, u in ((-1, -17), (1, 24)):
    with stand(1080, u, 40 * s, 5.4, 3.6, 3.4) as g: stall(g, (8, 10)[s > 0], 5.0, 3.2, ("bears", "ducks")[s > 0], ("roof", "stripeb")[s > 0], (REDP, BLUEP)[s > 0], 31 + s)
a, b = pole(1072, -13.5, 8), pole(1076, 22, 8); garland(K(1074), a, b, 1.7)

# ---- the log flume --------------------------------------------------------------------------------------
d = deck["flume"]; e = deck_snow(d); FL = (.62, .74, .80)
for z in np.arange(d["z0"] + 12, d["z1"], 6.2): trestle(z, [e(z, q)[0] for q in (-.95, -.35, .35, .95)], e(z, 0)[1] - .6, (.80, .74, .72), brace=3.0)
for s in (-1, 1):  # a trough of old planks, icicles below its rim, ice where water ran over
    zz = np.arange(d["z0"] + 5, d["z1"] + .1, 3.0)
    for i in range(0, len(zz) - 1, 9):
        z = zz[i:i + 10]; b = np.array([e(a, s) for a in z]); X, o = UX * s, np.array([0, 1.0, 0]); g = K(z.mean()); g.skin([b + X * .22 - o * 1.45, b + X * .50 + o * .28], "planks", (.60, .74, .82), flip=s > 0, su=.8); g.skin([b + X * .50 + o * .28, b + X * .20 + o * .28, b + X * .12 - o * .2], "beam", (.70, .82, .88), flip=s > 0); g.pipe(b + X * .36 + o * .36, .17, 6, "snow", W1, flat=.7); g.row(b + X * .60 - o * .15, .75, None, .08, 1, colours=[AQUA, WARM, WARM])
        with g.only(NEAR | MID):
            for k, p in enumerate(b[:-1]):
                bar(g, p + X * .50 - o * 1.45, p + X * .62 + o * .4, .16, "beam", (.55, .50, .50))
                for j in range(3): ln = .35 + .8 * ((k * 7 + j * 5) % 9) / 9; c = p + (b[k + 1] - p) * (j / 3) + X * .30 - o * 1.35; g.turn([(0, -ln), (.05, -ln * .5), (.10, .15)], 5, "snow", (.62, .86, .96), c)


def log_boat(g):
    g.pipe([(0, .1, -1.6), (0, .02, -1.2), (0, 0, 0), (0, .02, 1.2), (0, .10, 1.55)], [.34, .55, .60, .56, .36], 10, "beam", (.82, .62, .48)); g.skin([[(x * .40, .46 + .12 * abs(x), z) for x in (-1, 0, 1)] for z in (1.1, 0, -1.0)], "canvas", (.20, .10, .07)); g.pipe([(0, .3, -1.6), (0, .85, -1.9), (0, 1.05, -1.75)], [.14, .10, .06], 6, "gold"); g.pillow([[(x * .34, .5, z) for x in (-1, 0, 1)] for z in (-.9, 0, .9)], .20, .05, seed=4)


for z, u, yaw in ((1331, -38, 30), (1338, -35.5, 70), (1404, -38, 12)):
    with K(z).at(P0(z, u, .55), yaw, (12, 0), scale=1.5) as g: log_boat(g)
    solid_drum(z, u, 2.0, 1.6, n=6)
with stand(1322, -36.5, -28, 5.2, 2.4, 4.0) as g:
    for s in (-1, 1): post(g, s * 2.1, 0, -.4, 3.2, CREAM, .13)
    fascia(g, 7, 4.8, 2.5, -.1, TEALP, AQUA, .7); bench(g, 2.6)
ST2 = [(1306, 27.5, 48), (1330, 38, 62), (1392, 38, 66), (1420, 34, 60), (1440, 26.5, 44)]
for k, (z, u, yaw) in enumerate(ST2):
    c, goods, stripe, tint = GOODS[(k * 3 + 1) % len(GOODS)]
    with stand(z, u, yaw, 5.4, 3.6, 3.4) as g: stall(g, c, 5.0, 3.2, goods, stripe, tint, 40 + k * 3, (WARM, AMBER)[k % 2])
last_ = None
for k, z in enumerate((1302, 1336, 1372, 1408, 1440)):
    a, b = pole(z, -10.6 if k else -14, 8), pole(z + 2, 22.5, 8); garland(K(z), a, b, 1.9); K(z).pool((a + b) / 2 - [0, 2.2, 0], WARM, 1.5, 17)
    if last_: garland(K(z), last_[0], a, 1.8); garland(K(z), last_[1], b, 1.8)
    last_ = (a, b)
zs_, us_ = 1361, 40.5
with round_stand(zs_, us_, 2.0, 9, "l") as g: swing_still(g); y = g.o[1]
g = Kit(); swing_turning(g); MOVERS["Swing"] = (g, np.array([cx(zs_) + us_, y, zs_]), 0.0)
with stand(1344, 31, 30, 4.4, .8, 4, plinth=False) as g:
    for s in (-1, 1): post(g, s * 1.8, .1, -.6, 2.6, CREAM, .11)
    fascia(g, 11, 4.2, 1.9, 0, BLUEP, AQUA, .6)

LONG = (ROOT / "tools/slopes/midnight_fair_long.py").read_text(encoding="utf-8")
if __import__("os").environ.get("FAIR_TRY"):  # a trial: every section by itself, all that is wrong in one go
    k_ = 0; bad_ = 0
    for part in __import__("re").split(r"(?m)^(?=# ---- )", LONG):
        try: exec(compile("\n" * k_ + part, "midnight_fair_long.py", "exec"), globals())
        except Exception as e_: bad_ += 1; import traceback; q_ = [f for f in traceback.extract_tb(e_.__traceback__) if "midnight_fair" in f.filename][-3:]; print("SECTION", part[:60].splitlines()[0], "->", type(e_).__name__, e_, [(f.filename[-26:], f.lineno) for f in q_], flush=True)
        k_ += part.count("\n")
    if bad_: raise SystemExit(f"{bad_} sections broken")
else: exec(compile(LONG, "midnight_fair_long.py", "exec"), globals())
assert (CH, N, ZB) == (100.0, vc.BUILD["pieces"], vc.BUILD["back"]), "a name of slope_build.py was written over"

# ---- the big top ---------------------------------------------------------------------------------------------
CANDLE = (1.0, .84, .62); TZ0, TZ1 = 5637.0, 5808.6; KP = [(5716, -18), (5716, 18), (5768, -18), (5768, 18)]; floor_ = gy(cx(5745), 5745)
def tent_y(u, z):
    """Height of the canvas: it hangs between four king poles and a low eave."""
    wide = 43.0 if z < 5770 else 43.0 * math.sqrt(max(.02, 1 - ((z - 5770) / 40) ** 2)); a = abs(u) / 43.0; lift = max(0, 5700 - z) * .26  # the front climbs with the hill
    edge = 14.5 + lift; ridge = 36 + lift * .75; y = edge + (ridge - edge) * max(0, 1 - a) ** .86
    if z > 5770: y = min(y, edge + (ridge - edge) * max(0, 1 - ((z - 5770) / 38) ** 1.5))
    return floor_ + y + sum(9.5 * math.exp(-math.hypot((u - q) * 1.0, z - p) / 9.0) for p, q in KP)
tz = np.concatenate([lin(TZ0, 5700, 11), lin(5706, 5770, 13)[0:], lin(5775, TZ1, 7)]); tu = np.concatenate([lin(-43, -18, 9), lin(-14, 14, 7), lin(18, 43, 9)]); ROUND = lambda z: 1.0 if z <= 5770 else math.sqrt(1 - ((z - 5770) / 39) ** 2) * 1.015; T = np.array([[[cx(z) + u * ROUND(z), tent_y(u, z), z] for u in tu] for z in tz])  # its back is round like the wall under it
for i0, i1 in ((0, 10), (10, 23), (23, len(tz) - 1)):
    g = K(tz[(i0 + i1) // 2], "l"); q = T[i0:i1 + 1]; 
    with g.lit(.10): g.skin(q, "roof", u=lin(0, 2.5, len(tu)), v=(.02, .98), flip=True)
    with g.lit(.20): g.skin(q - [0, .25, 0], "roof", (1.0, .90, .80), u=lin(0, 2.5, len(tu)), v=(.02, .98))
    s_ = K(tz[(i0 + i1) // 2], "s"); keep = [j for j, u in enumerate(tu) if 21 < abs(u)]
    for side_ in (-1, 1):
        J = [j for j in range(len(tu)) if tu[j] * side_ > 23]; w = np.array([[.05 + .5 * math.sin(math.pi * (k + .6) / (len(J) + .2)) * (.8 + .4 * math.sin(z * .4 + k)) for k in range(len(J))] for z in tz[i0:i1 + 1]]); s_.skin(q[:, J] + np.stack([0 * w, w, 0 * w], -1), "snow", flip=True)
for s in (-1, 1):  # the walls of the tent, in panels
    for i0, i1 in ((0, 10), (10, 23)):
        z = tz[i0:i1 + 1]; top = np.array([[cx(a) + s * 43, tent_y(43, a), a] for a in z]); low = np.array([[cx(a) + s * 44.5, min(gy(cx(a) + s * 44.5, a) - 1.0, tent_y(43, a) - .05), a] for a in z]); g = K(z.mean(), "l"); (g_ := g._g, setattr(g, "_g", .16), g.skin([low, top], "stripeb", flip=s < 0, both=True, u=np.round((z[-1] - z[0]) / 16) * (z - z[0]) / (z[-1] - z[0])), setattr(g, "_g", g_)); valance(g, top[0], top[-1], 1.6, 36, "roof"); g.row(top + [-s * .5, -.4, 0], 1.3, None, .13, 1, colours=[AMBER, WARM, AMBER], far=1)
        for a, b in zip(low[:-1], low[1:]): f = [a, b, b + [0, 16, 0], a + [0, 16, 0]]; n = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(a[2]).poly(f if n[0] * s < 0 else f[::-1], "stone")
aa = np.radians(lin(0, 180, 17)); back = [(cx(5770) + 43 * math.cos(t), 5770 + 38 * math.sin(t)) for t in aa]; top = np.array([[x, tent_y(43, z) + .12, z] for x, z in back]); low = np.array([[x, gy(x, min(z, vc.Z1 - 1)) - 1, z] for x, z in back]); g = K(5790, "l"); (setattr(g, "_g", .16), g.skin([low, top], "stripeb", both=True, u=lin(0, 7, 17)), setattr(g, "_g", 0.0)); g.row(top - [0, .5, 0], 1.3, None, .13, 1, colours=[AMBER, WARM, AMBER], far=1)
for a, b in zip(low[:-1], low[1:]): f = [a, b, b + [0, 16, 0], a + [0, 16, 0]]; n = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(a[2]).poly(f if n @ (np.array([cx(5770), 0, 5770]) - np.array(a)) * 1.0 > 0 else f[::-1], "stone")
for k, (z, u) in enumerate(KP):
    g = K(z, "l"); c = P0(z, u); h = tent_y(u, z) - c[1] + 2.2
    with g.at(c): g.turn([(1.6, -1), (1.6, .5), (1.2, .7), (.7, 1.0)] + [(.52, y) for y in lin(1.2, h, 22)], 10, "canvas", (1.0, .90, .76), flute=BARLEY(2, .14)); finial(g, h, 3.0); g.row([(.62 * math.cos(t * 9), 1.6 + t * (h - 4), .62 * math.sin(t * 9)) for t in lin(0, 1, 60)], .7, (AMBER, ROSE)[k % 2], .11, 1, far=1)
    solid_drum(z, u, 1.3, 9); g.pool(c + [0, 17, 0], CANDLE, 1.5, 46)
for (z0, u0), (z1, u1) in ((KP[0], KP[1]), (KP[2], KP[3]), (KP[0], KP[2]), (KP[1], KP[3]), (KP[0], KP[3]), (KP[1], KP[2])): garland(K((z0 + z1) / 2, "l"), P0(z0, u0, 0) * [1, 0, 1] + [0, floor_ + 27, 0], P0(z1, u1, 0) * [1, 0, 1] + [0, floor_ + 27, 0], 4.0, 2.2, size=.9)
for z, u in KP:
    for tzz, tuu in ((TZ0 + 14, 42), (5700, 42), (5742, 42)):
        q = np.array([cx(tzz) + math.copysign(tuu, u), tent_y(tuu, tzz) - 1.2, tzz])
        if abs(tzz - z) < 60: garland(K(z, "l"), P0(z, u) * [1, 0, 1] + [0, floor_ + 29, 0], q, 4.5, 2.4, size=.9)
# its mouth: a great painted arch
z = TZ0; M_ = T[0]; X = lin(-1, 1, 25); top = np.array([[cx(z) + 43.6 * x, tent_y(43 * x, z) + 1.6 + 3.2 * max(0, math.cos(x * math.pi / 2)) ** 4, z - .4] for x in X]); low = np.array([[cx(z) + 43.6 * x, min(tent_y(43 * x, z) - .5, gy(cx(z), z) + 15.0 + 10.5 * math.cos(x * math.pi / 2) ** .8 + .7 * abs(math.sin(x * math.pi * 5))), z - .4] for x in X]); g = K(z, "l")
for wind, dz in ((True, 0.0), (False, .9)):
    q0, q1, q2, q3 = [low * (1 - t) + top * t + [0, 0, dz] for t in (0, .16, .84, 1)]
    for a, b, st, n_ in ((q0, q1, "bead", 14), (q1, q2, "siding", 12), (q2, q3, "carve", 14)): g.skin([a, b], st, (.36, .025, .045) if st == "siding" else W1, u=lin(0, n_, 25), flip=wind)
g.skin([low, low + [0, 0, .9]], "gold", u=lin(0, 14, 25)); g.pillow([[top[k] + [0, 0, dz] for k in range(25)] for dz in (.0, .45, .9)], .55, .2, seed=8); g.row(low + [0, .9, -.15], .8, AMBER, .14, 1, far=1); g.row(top + [0, -.5, -.15], .8, AMBER, .14, 1, far=1)
with g.at((cx(z), (low[12][1] + top[12][1]) / 2 - 1.9, z - .9)): letters(g, "BIG TOP", LET, 25, (0, 0, 0), 0, (1.0, .72, .24), REDP, 1, .15, 0, .6)
for x in (-24, -8, 8, 24): g.pool((cx(z) + x, low[12][1] + 3, z - 7), WARM, 2.6, 34)
for s in (-1, 1):
    with g.at((cx(z) + s * 45.5, gy(cx(z) + s * 45.5, z) - 1.5, z), 0, (0, -s * 1.2)): tower(g, 4.0, 26, ("roof", "stripeb")[s > 0], cell=(101, 102)[s > 0], door=False)
    solid_drum(z, s * 45.5, 4.6, 12, turn=s)  # its nose at the outer side: everybody slides into the tent
# the ring, benches and who sits on them
RZ, RU = 5746, 0; c = P0(RZ, RU); g = K(RZ, "l")
g.turn([(14.6, -.6), (14.6, .42), (14.3, .52), (13.7, .52), (13.4, .42), (13.4, -.4)], 40, "bead", tiles=22, c=(c[0], c[1] - .0, c[2]), arc=(-250, 70)); g.turn([(14.5, .50), (14.0, .74), (13.5, .50)], 40, "snow", c=(c[0], c[1], c[2]), arc=(-250, 70)); g.row([(c[0] + 14.7 * math.cos(t), c[1] + .35, c[2] - 14.7 * math.sin(t)) for t in np.radians(lin(-250, 70, 60))], .9, None, .10, 1, colours=[AMBER, ROSE])
rs = np.random.default_rng(12)
with g.at(c + [0, 21.5, 0]):  # a crown of lamps hangs over the ring
    for r_, y_, h_ in ((9.0, 0, .9), (5.6, 2.6, .7), (2.6, 4.8, .55)):
        g.turn([(r_, y_), (r_ + .16, y_ + h_ * .5), (r_, y_ + h_), (r_ - .12, y_ + h_ * .5), (r_, y_)], 28, "carve", tiles=round(r_ * 1.4)); skirt(g, r_ + .1, y_, .6, 28, "roof"); ring_ = [(r_ * math.cos(t) * 1.03, y_ + h_ * .5, r_ * math.sin(t) * 1.03) for t in np.radians(lin(0, 360, 45))]; g.row(ring_, .62, (AMBER, WARM, ROSE)[int(y_ > 0) + int(y_ > 3)], .15, 1, closed=True)
        for t in np.radians(lin(0, 360, 9)[:-1]): g.pipe([(r_ * math.cos(t), y_ + h_, r_ * math.sin(t)), (r_ * .28 * math.cos(t), y_ + 3.0, r_ * .28 * math.sin(t))], .035, 4, "gold", (.9, .7, .4), False)
    g.pipe([(0, -1.0, 0), (0, 13, 0)], .12, 6, "gold"); g.ball((0, -1.4, 0), .9, "gold", W1, 12, 8)
with g.at(c + [0, 13.2, 1.5], 0, (-6, 0)): full_moon(g, 4.6, True)  # home again, and awake
for t in np.radians((45, 135, 225, 315)): g.pool(c + [6 * math.cos(t), 19, 6 * math.sin(t)], CANDLE, 1.2, 40)


def snowman(g, h, tint, sides=8):
    b = lambda r, cy: [(r * math.sin(math.pi * t / 5), cy - r * math.cos(math.pi * t / 5)) for t in range(1, 5)]
    g.turn([(h * a, h * y) for a, y in b(.56, .45) + b(.42, 1.15) + b(.30, 1.70)] + [(0, h * 2.0)], sides, "snow"); g.turn([(h * .30, h * 1.42), (h * .37, h * 1.48), (h * .29, h * 1.55)], sides, "canvas", tint); g.turn([(h * .32, h * 1.86), (h * .33, h * 1.95), (h * .20, h * 2.14), (h * .03, h * 2.32)], sides, "canvas", tint); g.ball((0, h * 2.36, 0), h * .07, "canvas", CREAM, 5, 3); g.turn([(h * .05, 0), (0, h * .34)], 5, "canvas", (1.0, .42, .05), (0, h * 1.70, -h * .28)) if False else g.pipe([(0, h * 1.72, -h * .26), (0, h * 1.68, -h * .62)], [h * .055, .005], 5, "canvas", (1.0, .42, .05))
    with g.only(NEAR | MID):
        for e in (-1, 1): g.ball((e * h * .11, h * 1.80, -h * .27), h * .035, "steel", (.03, .03, .05), 5, 3); g.pipe([(e * h * .36, h * 1.2, 0), (e * h * .78, h * 1.62, -h * .15)], .03, 4, "beam", (.40, .28, .22), False)


for k in range(3):  # tiers of benches round the back half
    R0 = 24 + 4.6 * k; A = np.radians(lin(-28, 208, 34)); y1 = .7 + 1.15 * k; Pn = lambda r, h: [(c[0] + r * math.cos(t) * 1.12, max(c[1], gy(c[0] + r * math.cos(t) * 1.12, min(c[2] + r * math.sin(t), vc.Z1 - 1))) * 0 + c[1] + h, c[2] + r * math.sin(t) * .96) for t in A]
    g.skin([Pn(R0, -.8), Pn(R0, y1)], "panel", (.9, .8, .8), u=lin(0, 22 + 4 * k, 34), flip=False); g.skin([Pn(R0, y1), Pn(R0 + 1.0, y1 + .03), Pn(R0 + 4.6, y1 + .06)], "planks", (.75, .60, .52), flip=False); g.skin([Pn(R0 + .1, y1 + .10), Pn(R0 + .5, y1 + .20), Pn(R0 + 1.1, y1 + .08)], "snow", flip=False)
    for e in (0, -1): f = [Pn(R0, -.8)[e], Pn(R0, y1)[e], Pn(R0 + 4.6, y1 + .06)[e], Pn(R0 + 4.6, -.8)[e]]; g.poly(f if e == 0 else f[::-1], "panel", (.9, .8, .8), np.subtract(f[3], f[0]))
    for t in A[1:-1]:
        if rs.random() < .80:
            p = (c[0] + (R0 + 2.0) * math.cos(t) * 1.12, c[1] + y1 + .02, c[2] + (R0 + 2.0) * math.sin(t) * .96); yaw = math.degrees(math.atan2(p[0] - c[0], p[2] - c[2])) + rs.uniform(-12, 12); q = K(p[2], "b")
            with q.at(p, yaw):
                if rs.random() < .62: snowman(q, rs.uniform(.75, 1.1), [REDP, TEALP, BLUEP, YELP, PLUMP, GREENP][rs.integers(6)])
                else: bear(q, rs.uniform(1.7, 2.4), [(.50, .27, .12), (.75, .52, .30), (.86, .80, .74), (.35, .20, .14)][rs.integers(4)], ribbon=[REDP, TEALP, BLUEP][rs.integers(3)], arms=True)
    f = [np.array(q) for q in Pn(R0, 0)]
    for a, b in zip(f[:-1], f[1:]): wall(a[2]).poly([b - [0, 2, 0], a - [0, 2, 0], a + [0, 4.5, 0], b + [0, 4.5, 0]], "stone")
for k in range(5): t = math.radians(20 + 35 * k); g.pool((c[0] + 22 * math.cos(t), c[1] + 9, c[2] + 18 * math.sin(t)), (WARM, ROSE, AMBER, AQUA, WARM)[k], 2.6, 24)
g.pool(c + [0, 14, -26], CANDLE, 1.3, 48); g.pool(c + [0, 14, -66], CANDLE, 1.2, 44)

# ---- on the run itself: stalls, tents of light, canes, lost teddies, wherever nobody rides fast or lands --------------------------
def light_tent(g, r=3.3, h=9.0, col=(AMBER, WARM, ROSE)):  # a pole with strings of lamps down to the snow all round, like a maypole
    g.turn([(.34, -.6), (.34, .5), (.22, .62), (.16, .9), (.13, h - .4)], 8, "canvas", (1, .92, .84), flute=BARLEY(2, .12)); finial(g, h - .4, 1.7)
    with g.lit(.9):
        for a in range(5): t = 2 * math.pi * a / 5; q = [(math.sin(t) * .95, h + 1.35 + math.cos(t) * .95), (math.sin(t + .628) * .40, h + 1.35 + math.cos(t + .628) * .40), (0, h + 1.35), (math.sin(t - .628) * .40, h + 1.35 + math.cos(t - .628) * .40)]; [g.poly([(x, y, .10 * f) if i != 2 else (x, y, .30 * f) for i, (x, y) in (list(enumerate(q)) if f < 0 else list(enumerate(q))[::-1])], "gold", (1.3, 1.1, .7)) for f in (-1, 1)]
    for k in range(10):
        t = 2 * math.pi * k / 10; a, b = np.array([.12 * math.cos(t), h - .6, .12 * math.sin(t)]), np.array([r * math.cos(t), .15, r * math.sin(t)]); pts = sag(a, b, .75, 9)
        with g.only(NEAR): g.pipe(pts, .018, 3, "steel", (.25, .25, .25), False)
        g.row(pts, .52, col[k % len(col)], .085, 1, k / 10)
    g.pool((0, 1.9, 0), col[0], .9 if col[0][2] > col[0][0] else 1.9, 13); g.pool((0, h, -.8), WARM, 1.0, 12); drift(g, 3.4, 2.6, .5, int(r * 7), (.4, 0, .6))


def canes(g, h=6.4):  # two sugar canes as high as a house, with a bow
    for s, z in ((-1, -.16), (1, .16)):
        pts = [(s * (-1.75 + 2.3 * t), -.9 + (h + .9) * t, z) for t in lin(0, .84, 9)]; e = np.array(pts[-1]); d = np.array([s * 2.3, h + .9, 0]); d /= np.linalg.norm(d); n_ = np.array([s * d[1], -s * d[0], 0]) ; R_ = .95; pts += [tuple(e + n_ * R_ * (1 - math.cos(a)) + d * R_ * math.sin(a)) for a in np.radians(lin(25, 200, 8))]
        g.pipe(pts, .30, 10, "roof", W1, True, .34, twist=1.1); g.row([(p_[0], p_[1], p_[2] - .33) for p_ in pts[1:]], .55, (ROSE, WARM)[s > 0], .07, 1)
    with g.at((0, h * .37, -.52)):
        for s in (-1, 1): g.skin([[(s * (.12 + 1.15 * math.sin(math.pi * t) ** .8 * (t + .25)), (.55 * math.sin(2 * math.pi * t) * t + .10 * (v_ - .5)), -.24 * math.sin(math.pi * t) + .34 * (v_ - .5)) for t in lin(0, 1, 9)] for v_ in (0, 1)], "canvas", REDP, both=True); g.pillow([[(s * x_, -.15 - x_ * 1.25 + y_, -.02 * x_) for x_ in (.10, .5, .85)] for y_ in (.0, .30)], .05, .02, REDP, seed=2)
        g.ball((0, 0, -.10), .24, "canvas", REDP, 8, 6)
    g.pool((0, 2.2, -2.2), ROSE, 1.6, 12); drift(g, 4.6, 2.4, .8, 5)


def light_arch(z, u=0.0, half=15.0, h=13.5, cols=(AMBER, ROSE, AQUA)):  # carved ribs over the run, three rows of running lamps, a star on top
    a, b = P0(z, u - half), P0(z, u + half); y0 = min(a[1], b[1]) - 1.0; top = max(a[1], b[1]) + h; T_ = lin(0, 180, 33); g = K(z, "l")
    c_ = lambda t, r_, dz: (cx(z) + u - (half - r_) * math.cos(math.radians(t)), y0 + (top - y0 - r_) * math.sin(math.radians(t)) ** .72, z + dz)
    for f in (-1, 1): g.skin([[c_(t, r_, f * .55) for t in T_] for r_ in (0, 1.5)], "carve", u=lin(0, 14, 33), flip=f > 0)
    g.skin([[c_(t, 1.5, dz) for t in T_] for dz in (-.55, .55)], "carve", u=lin(0, 14, 33), flip=False); g.pillow([[c_(t, -.02, dz) for t in T_[5:28]] for dz in (-.55, 0, .55)], .42, .16, seed=int(z))
    for r_, col in zip((.12, .75, 1.38), cols): g.row([c_(t, r_, -.62) for t in lin(0, 180, 65)], .62, col, .115, 1, far=1)
    with g.at(c_(90, -1.9, -.1)), g.lit(.9):
        for k in range(10): t, t2 = math.pi * k / 5, math.pi * (k + 1) / 5; r1, r2 = (2.3, 1.0) if k % 2 == 0 else (1.0, 2.3); [g.poly([(0, 0, f * .55), (r1 * math.sin(t), r1 * math.cos(t), 0), (r2 * math.sin(t2), r2 * math.cos(t2), 0)][::-f], "gold", (1.4, 1.15, .7)) for f in (-1, 1)]
    for s in (-1, 1): solid_drum(z, u + s * (half - .7), 1.3, 9); g.pool((cx(z) + u + s * (half - 4), y0 + 6, z - 2), cols[0], 3.0, 24)
    g.pool((cx(z) + u, top - 3, z - 3), cols[1], 3.0, 30)


ri = np.random.default_rng(37); made, spots = 0, []; railxz = np.concatenate([np.array(r_["points"])[:, [0, 2]] for r_ in COURSE["rails"]])
for z in (110.0, 172.0, 440.0, 600.0, 812.0, 1068.0, 1118.0, 1320.0, 1430.0):
    z = next((q for q in (z, z - 8, z + 8, z - 16, z + 16, z - 24, z + 24) if all(not on_way(q, s * 14.3, 1.3, 3.0) for s in (-1, 1)) and all(abs(q - a) > 70 for a, *_ in spots)), None)
    if z and all(not on_way(z, s * 14.3, 1.3, 3.0) for s in (-1, 1)): light_arch(z, 0, cols=((AMBER, ROSE, AQUA), (AQUA, WARM, AQUA), (ROSE, AMBER, ROSE))[made % 3]); made += 1; spots += [(z, -14.3, 2.0), (z, 14.3, 2.0)]
say("arches of light", made)
KINDS = [("tent", 4.2), ("lights", 3.5), ("stall", 3.4), ("canes", 2.3), ("teddy", 2.4), ("lights", 3.5), ("horse", 1.5), ("cart", 1.7), ("cars", 2.6), ("booth", 1.7), ("stall", 3.4), ("lights", 3.5)]; k = tries = 0; count_ = {}
ZONES = ((250, 312, 0), (312, 470, -1), (780, 862, 0), (1412, 1446, 0), (1050, 1126, 0))  # where the run is widest and barest
while k < 72 and tries < 16000:
    tries += 1; zone = ZONES[tries % 5] if k % 5 < 3 and tries < 9000 else (92, 1446, 0); z = ri.uniform(*zone[:2]); wide = float(vc.floor_w(z)); u = (zone[2] or ri.choice((-1, 1))) * (8.5 + (wide - 11) * ri.uniform(0, 1) ** 1.7); what, r = KINDS[k % len(KINDS)]; x = cx(z) + u
    if on_way(z, u, r, 4.5) or any((x - bx) ** 2 + (z - bz) ** 2 < (r + br + 5.5) ** 2 for bx, bz, br in busy) or any(math.hypot(z - a, u - b) < r + c_ + 13 for a, b, c_ in spots) or ((railxz[:, 0] - x) ** 2 + (railxz[:, 1] - z) ** 2).min() < (r + 5) ** 2: continue
    if math.hypot(z - 1086.5, u - 9) < 20 or 318 < z < 372 and 8 < u < 46 or 868 < z < 1000 and u < -6 and abs(u) < 46: continue
    yaw = math.degrees(math.atan2(u, 26)) * 1.0; tint = (REDP, TEALP, PLUMP, BLUEP)[k % 4]; stripe = ("roof", "stripeb")[k % 2]
    if what == "tent":
        with round_stand(z, u, r - .5, 5, yaw=yaw) as g: tent(g, r - .5, 5.8, stripe, k)
    elif what == "lights":
        with round_stand(z, u, .6, 6) as g: light_tent(g, 3.2, ri.uniform(8.0, 10.5), ((AMBER, WARM), (ROSE, WARM), (AQUA, MINT), (AMBER, ROSE, AQUA, MINT))[k // 3 % 4])
    elif what == "stall":
        c_, goods, st_, tn = GOODS[k % len(GOODS)]
        with stand(z, u, yaw, 5.4, 3.6, 3.4) as g: stall(g, c_, 5.0, 3.2, goods, st_, tn, int(z), (AMBER, WARM)[k % 2])
    elif what == "canes":
        with round_stand(z, u, 1.7, 5, yaw=yaw, solid="soft") as g: canes(g)
    elif what == "teddy":
        with round_stand(z, u, 1.8, 4, yaw=yaw) as g:
            with g.at((0, -.35, 0), 0, (ri.uniform(-7, 7), 6)): teddy(g, 5.2, ((.60, .34, .16), (.86, .80, .74), (.80, .42, .50))[k % 3], ribbon=tint, sides=12)
            drift(g, 5.0, 2.8, 1.0, k, (0, -.1, -1.2)); g.pool((0, 3.2, -4.2), AMBER, 1.6, 13)
    elif what == "horse":
        with round_stand(z, u, .8, 4, yaw=yaw + 60) as g:
            with g.at((0, 1.15, 0), 0, (8, 0), scale=1.5): horse(g, ((.86, .82, .76), (.45, .28, .20), (.75, .70, .80))[k % 3], tint, seed=k)
            g.pipe([(0, -.8, 0), (0, 5.2, 0)], .085, 8, "gold", twist=2.0); g.ball((0, 5.3, 0), .20, "gold", W1, 8, 6); drift(g, 4.0, 2.2, .9, k + 3, (0, 0, .2)); g.pool((0, 3.5, -2.4), WARM, 1.1, 10)
    elif what == "cart":
        with round_stand(z, u, 1.4, 3, yaw=yaw) as g: popcorn(g, stripe, 2)
    elif what == "cars":
        with round_stand(z, u, 2.0, 2, yaw=yaw) as g:
            for q, (a, b, w_) in enumerate(((-1.2, 0, 20), (1.2, .7, -50))):
                with g.at((a, .05, b), w_): bumper(g, (tint, YELP)[q], True, k + q)
            drift(g, 5.2, 2.6, .7, k, (0, 0, -1.4)); g.pool((0, 3, -1.5), (ROSE, AQUA)[k % 2], 1.2, 10)
    else:
        with round_stand(z, u, 1.5, 3, yaw=yaw) as g: booth(g, 0, stripe, tint, k)
    spots.append((z, u, r)); k += 1; count_[what] = count_.get(what, 0) + 1
say("on the run", k, "of", tries, count_)

# chains of lamps from side to side, all the way down, each with its light on the snow; and small firs full of lamps beside the way
def free(z, u, r, room, near=1.0):
    x = cx(z) + u
    if on_way(z, u, r, room) or any((x - bx) ** 2 + (z - bz) ** 2 < (r + br + near) ** 2 for bx, bz, br in busy) or any(math.hypot(z - a, u - b) < r + c_ + near + 1 for a, b, c_ in spots): return False
    if ((railxz[:, 0] - x) ** 2 + (railxz[:, 1] - z) ** 2).min() < (r + 3) ** 2: return False
    return not (840 < z < 1002 and 5 < u < 43 or 318 < z < 372 and 8 < u < 46 or 850 < z < 1000 and u < -6 or math.hypot(z - 1086.5, u - 9) < 14)


def mast(z, u, h, tint):
    c = P0(z, u); g = K(z)
    with g.at(c): g.turn([(.24, -1), (.21, .5), (.11, .9), (.085, h)], 6, "canvas", tint, flute=None); g.ball((0, h + .20, 0), .26, "gold", W1, 7, 5)
    solid_drum(z, u, .35, h, n=5); return c + [0, h, 0]


GLOW_ = ((AMBER, 2.0), (WARM, 1.7), (ROSE, 1.7), (AMBER, 2.0), (WARM, 1.7), (AQUA, .85)); last = {}; LANE_LOG = []; chains = firs_ = 0; LANE_FIRS = []; rf_ = np.random.default_rng(77)
for i_, z in enumerate([*np.arange(98.0, 1450.0, 19.0), *np.arange(1484.0 + D, 1628.0 + D, 19.0)]):
    if abs(z - 1484.0 - D) < 1: last = {}
    wide = float(vc.floor_w(z)); ends = {}; col, power = GLOW_[i_ % 6]
    for s in (-1, 1):
        if s < 0 and 246 < z < 616 and i_ % 2: continue
        for u in np.arange(13.0 + 4.0 * math.sin(i_ * 1.9 + s), wide + 9, 1.1):
            z_ = next((z + d for d in (0, 3, -3, 6, -6) if free(z + d, s * u, .35, 3.4)), None)
            if z_ is not None: ends[s] = (z_, s * float(u)); break
    top = {}
    for s, (z_, u) in ends.items():
        h = 8.6 if abs(u) < 24 else 11.0 if abs(u) < 36 else 15.0; top[s] = mast(z_, u, h, (CREAM, REDP, CREAM, TEALP)[i_ % 4]); p = P0(z_, u - s * 2.5, 4.5); K(z_).pool(p, col, power, 11)
        if s in last and np.linalg.norm(last[s] - top[s]) < 30 and abs(last[s][0] - top[s][0]) < 10: KT.chain(K(z_), last[s], top[s], 1.6)
    if len(top) == 2: a, b = top[-1], top[1]; L_ = np.linalg.norm(a - b); KT.chain(K(z), a, b, min(L_ * .055, max(.4, (a[1] + b[1]) / 2 - gy((a[0] + b[0]) / 2, z) - 6.2)), ((AMBER, WARM), (ROSE, WARM), (AMBER, WARM, AQUA, WARM))[i_ % 3]); K(z).pool((a + b) / 2 - [0, min(L_ * .055, 3) + 1.0, 0], col, power * 1.1, 13); chains += 1
    last = top; LANE_LOG.append((int(z), {s: round(e[1]) for s, e in ends.items()}, len(top) == 2))
    for s in (-1, 1):
        for u in rf_.uniform(9, wide + 9, 12) if i_ % 2 == (s > 0) or i_ % 3 == 0 else ():
            z_ = z + rf_.uniform(5, 14); h = rf_.uniform(4.6, 8.0)
            if free(z_, s * u, 1.3, 3.6, 2.0): LANE_FIRS.append((z_, s * float(u), h)); solid_drum(z_, s * u, .45, 5, n=5); K(z_).pool(P0(z_, s * u, 2.6), (AMBER, ROSE, AQUA, WARM)[firs_ % 4], 1.3, 11); firs_ += 1; break
say("rings turned otherwise", sorted(set(KT.TURNED), key=str)); say("lane", LANE_LOG); say("chains over the run", chains, "lit firs beside it", firs_)

# ---- up on the banks, all the way down: tents, towers, lamps, garlands ------------------------------------------
rk = np.random.default_rng(21); Kit.coarse = True
for s in (-1, 1):
    z = 92.0; k = 0; was = None
    while z < 1600 + D:
        if 1432 < z < 1484 + D: z = 1484.0 + D; was = None
        wide = float(vc.floor_w(z)); u = s * (wide + rk.uniform(7, 15)); near_coaster = s < 0 and 246 < z < 616; hall_side = False
        if not near_coaster and not on_way(z, u, 4, 6):
            w = rk.random()
            if w < .46:
                r = rk.uniform(3.2, 5.0)
                with round_stand(z, u, r, 5, yaw=rk.uniform(0, 360)) as g: tent(g, r, rk.uniform(4.6, 6.6), ("roof", "stripeb")[rk.integers(2)], int(z))
            elif w < .62:
                with round_stand(z, u, 2.6, 9, yaw=s * 60, kind="l") as g: tower(g, 2.4, rk.uniform(9.5, 13), ("roof", "stripeb")[rk.integers(2)], cell=100 + int(rk.integers(4)))
            elif w < .88:
                c_, goods, stripe, tint = GOODS[rk.integers(len(GOODS))]
                with stand(z, s * (wide + 4.5), s * 62, 5.4, 3.6, 3.4) as g: stall(g, c_, 5.0, 3.2, goods, stripe, tint, int(z), (AMBER, WARM)[k % 2])
            else:
                with round_stand(z, u, 1.5, 3, yaw=s * 60) as g: booth(g, 0, ("roof", "stripeb")[k % 2], (REDP, TEALP, PLUMP)[k % 3], k)
        zp = z + 13; up_ = s * (float(vc.floor_w(zp)) + 2.5)
        if not near_coaster and not (s < 0 and 246 < zp < 616) and not on_way(zp, up_, .5, 5):
            q = pole(zp, up_, 7.0)
            if was is not None and q[2] - was[2] < 34: garland(K((q[2] + was[2]) / 2), was, q, 1.7, 1.5)
            was = q
            with K(zp).at(P0(zp, up_ - s * 1.0), 0 if s < 0 else 180) as g:
                if k % 2 == 0: lamp_post(g, 5.0, (TEALP, REDP, BLUEP)[k % 3], colour=(WARM, AMBER)[k % 3 == 0])
        else: was = None
        z += rk.uniform(24, 31); k += 1
Kit.coarse = False


# ---- meshes ---------------------------------------------------------------------------------------------------
def covered(x, z):  # no firs in the big top, in the prize machine, among the scenery or where candyfloss grows
    u = abs(x - cx(z)); return z > 1626 + D and u < 54 or 3912 < z < 4290 and u < 64 or 4290 < z < 4706 and u < float(vc.floor_w(z)) + 20 or 2640 < z < 2900 and u < float(vc.floor_w(z)) + 16 or 1884 < z < 2170 and u < 74 or 2300 < z < 2600 and u < float(vc.floor_w(z)) + 20


def extra():
    for i in range(N):  # some firs wear lamps
        for x, y, z, h, k, yw, *_ in trees[i]:
            small = h < 8.01 and any(abs(z - a) < .1 and abs(x - cx(a) - b) < .1 for a, b, _ in LANE_FIRS)
            if small or (int(x * 7 + z * 3) % 4 == 0) and h > 6 and abs(x - cx(z)) < float(vc.floor_w(z)) + 26:
                g = K(z); n = int(h * (6.5 if small else 4.2)); col = [AMBER, WARM, ROSE, AQUA][int(z) % 4]
                for j in range(n): t = (j + .5) / n; r = h * .235 * (1 - t) + .06; a = t * 5.2 * 2 * math.pi; g.lamp((x + r * math.cos(a), y + h * (.14 + .82 * t), z + r * math.sin(a)), (col, WARM)[j % 2], .085, 1, (j / 3) % 1, 7 if j % 6 == 0 else 3 if j % 2 == 0 else 1)
                g.lamp((x, y + h * 1.0, z), WARM, .20, 0, 0, 7)
    if KT.COUNT is not None: Path("output/fair/count.json").write_text(json.dumps([KT.COUNT, {f"{h:02d}{k}": g.who for (h, k), g in KITS.items()}])); raise SystemExit("counted")
    out, lampset, pools, stat, dens = {}, {}, [], [], {}
    for (h, kind), g in sorted(KITS.items()):
        pools += g.pools
        if g.lamps: lampset[f"{h:02d}{kind}"] = g.lamps
        if not g.f: continue
        MM.pack(g, 256 if kind == "s" else 1024 if kind == "y" or kind == "b" and sum(1 for q in g.grade if q & NEAR) > 5200 else 512); row = [f"{h:02d}{kind}"]; dens[row[0]] = round(g.density, 1)
        for grade, name in ((NEAR, "Near"), (MID, "Mid"), (FAR, "Far"), (KT.VAST, "Vast"))[:2 if kind == "g" else 4][::3 if kind == "s" else 1]:
            keep = [i for i, q in enumerate(g.grade) if q & grade]
            if not keep: row.append(0); continue
            o, _ = MM.to_mesh(f"{name}_{h:02d}{kind}", g, keep, scene); row.append(MM.count(o)); out.setdefault("BuiltVast" if name == "Vast" and kind != "y" else {"b": "Built", "g": "Built", "l": "Built", "y": "Yeti", "s": "Deck"}[kind] + ("" if name == "Near" else name), []).append((h // 2, o))
        stat.append(row)
    ride = {}
    for name, (g, at, yaw) in MOVERS.items():
        row = [name]; pools += [(q[0] + at[0], q[1] + at[1], q[2] + at[2], *q[3:]) for q in g.pools]; g.pools = []; lampset[name] = g.lamps if not hasattr(g, "hang_l") else [(*l[:9], l[9] + (100 if i in g.hang_l else 0), *(g.hang_l.get(i, (0, 0)))) for i, l in enumerate(g.lamps)]
        for grade, k in ((NEAR, "Near"), (MID, "Mid"), (FAR, "Far")): o, _ = MM.to_mesh(f"{name}{k}", g, [i for i, q in enumerate(g.grade) if q & grade], scene); row.append(MM.count(o)); out.setdefault("Movers", []).append((0, o))
        ride[name] = dict(at=[float(q) for q in at], yaw=yaw); stat.append(row)
    (OUT / "movers.json").write_text(json.dumps(ride)); (OUT / "lamps.json").write_text(json.dumps([[round(float(v), 3) for v in q] for q in pools])); (OUT / "bulbs.json").write_text(json.dumps({k: [[round(float(v), 3) for v in (*q, 0, 0)[:12]] for q in L] for k, L in lampset.items()}))
    stat = [(r + [0] * 4)[:5] for r in stat]; s_ = np.array([r[1:5] for r in stat], float); say("kits near/mid/far/vast", s_.sum(0), "lamps", sum(map(len, lampset.values())), "pools", len(pools)); say("heaviest", sorted(stat, key=lambda r: -r[2])[:14], sorted(stat, key=lambda r: -r[3])[:12]); say("texels a metre", dens); (WORK / "kits.json").write_text(json.dumps(stat)); return out
