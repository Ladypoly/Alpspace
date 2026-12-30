"""Dragon's Rest: the bones (sculpted before by dragon_bones.py), the frozen skin between the fingers of the wings, the heart, what pilgrims set up along the way. The village is in dragon_village.py.
Run by dragon_rest_build.py inside the builder's own names."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
SR, W_ = vc.S, ROOT / "output/dragon"


class DB:  # places as dragon_bones.py names them; Blender's Python lacks what that file needs
    X = staticmethod(lambda z, u, up=0.0: np.array([float(vc.centre(z)) + u, float(SR.base(z)) + up, float(z)]))
    G = staticmethod(lambda z, u, up=0.0: np.array([float(vc.centre(z)) + u, gy(float(vc.centre(z)) + u, z) + up, float(z)]))
    _l = np.load(W_ / "lines.npz")
    finger = staticmethod(lambda i: DB._l[f"finger{i}"])
    left = staticmethod(lambda i: DB._l[f"left{i}"])


BONES = np.load(W_ / "bones.npz")
LOOSE = np.load(W_ / "low.npz")
SUNV = np.array([-.669, .208, .7135])  # where the sun stands in this mountain's sky: twelve degrees up, ahead and to the left
_sun = Vector(B(SUNV / np.linalg.norm(SUNV))).normalized()
BANNER = (1.0, .985, .97)
FLAGS += [BANNER]
CLOTH = {i: [] for i in range(N)}
FLESH = []  # the heart and what it hangs on
g_ = np.random.default_rng(5)
deck = SR.DECKS[0]
X3 = lambda z, u, up=0.0: np.array([float(vc.centre(z)) + u, gy(float(vc.centre(z)) + u, z) + up, float(z)])
LIPS = [q["z"] for q in vc.STEPS if q.get("throw")]
near_lip = lambda z, a=12, b=135: any(-a < z - l < b for l in LIPS)
near_way = lambda z, u, room: any(abs(u - float(f(z))) < room for f in WAYS)

# ---- what is solid, and what trees and stones keep away from -------------------------------------------
hv, hf, hz = BONES["hard/v"].astype(float), BONES["hard/f"], BONES["hard/z"]
for z in np.unique(hz):
    f = hf[hz == z]
    used, inv = np.unique(f, return_inverse=True)
    v = hv[used]
    add(solid, float(z), v, inv.reshape(-1, 3))
    low_ = v[:, 1] - vc.terrain(v[:, 0], v[:, 2])
    c = v[(low_ < 9) & (low_ > -2)]
    cell = np.unique(np.round(c[:, [0, 2]] / 5).astype(int), axis=0) * 5
    busy.extend((float(a), float(b_), 5.5) for a, b_ in cell)
for deck in (d_ for d_ in SR.DECKS if d_["id"] in ("back", "rim")):
  zz = np.arange(deck["z0"], deck["z1"] + .1, 2.0)
  qs = np.linspace(-1, 1, 11)
  top = np.stack([np.stack([vc.centre(z) + float(deck["u"](z)) + qs * deck["w"], float(deck["y"](z)) + SR.deck_bank(deck, qs, z), np.full(11, z)], -1) for z in zz])
  for a in range(len(zz) - 1):
    for j in range(10):
        f = [top[a, j], top[a + 1, j], top[a + 1, j + 1], top[a, j + 1]]
        turn_to(walls[chunk(zz[a])], f, (0, 1, 0), "stone")
_v, _f, _o = [], [], 0
for i in range(N):
    if f"near/{i:02d}/v" in BONES:
        _v.append(B(BONES[f"near/{i:02d}/v"])), _f.append(BONES[f"near/{i:02d}/f"][:, ::-1] + _o)
        _o += len(_v[-1])
BODY = BVHTree.FromPolygons(np.concatenate(_v).tolist(), np.concatenate(_f).tolist())


def open_sky(p):
    """1 where the sun gets past the mountain and the bones."""
    q = B(np.asarray(p, float).reshape(-1, 3))
    return np.array([bvh.ray_cast(Vector(v) + _sun * .8, _sun, 700)[0] is None and BODY.ray_cast(Vector(v) + _sun * 1.2, _sun, 500)[0] is None for v in q], float).reshape(np.shape(p)[:-1])


def grid_normals(P):
    n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


# ---- frozen skin -------------------------------------------------------------------------------------
def skin(a, b, sag, t0=.02, t1=1.0, s0=0.0, s1=1.0, ends=(0, 0, 1, 1), seed=0, n=26, m=9, lean=(0, 0, 0)):
    """What is left of the wing between two of its fingers: lines a and b, both from the wrist outwards. It hangs, it has gone stiff in the wind, and it is torn where ends says so (a, b, wrist, far end).
    Colour: r sun on it, g how near a torn edge, b how taut it is, a how far from the heart."""
    t, s = np.linspace(t0, t1, n), np.linspace(s0, s1, m)
    at_ = lambda q, x: np.stack([np.interp(x, np.linspace(0, 1, len(q)), q[:, k]) for k in range(3)], 1)
    A, B_ = at_(a, t), at_(b, t)
    S_, T_ = np.meshgrid(s, t)
    P = A[:, None] * (1 - S_[..., None]) + B_[:, None] * S_[..., None]
    belly = 4 * S_ * (1 - S_) * np.sin(np.pi * np.clip(T_ * .85 + .12, 0, 1)) ** .8
    wide = np.linalg.norm(A - B_, axis=1)[:, None]
    wind = belly * (1 + .35 * noise(T_ * 60, S_ * 14, 9, seed)) * np.minimum(1, wide / 16)
    P = P + np.array([0, -1.0, 0]) * (wind * sag)[..., None] + np.asarray(lean, float) * wind[..., None]
    fold = noise(S_ * 34, T_ * 12, 5, seed + 1) * 1.1 * belly * np.minimum(1, wide / 16)
    P = P + grid_normals(P) * fold[..., None]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff((A + B_) / 2, axis=0), axis=1))])
    d_ = np.minimum.reduce([S_ * wide / .16 + (1 - ends[0]) * 9e3, (1 - S_) * wide / .16 + (1 - ends[1]) * 9e3, (L[:, None] - 0 * S_) / .16 + (1 - ends[2]) * 9e3, (L[-1] - L[:, None] + 0 * S_) / .16 + (1 - ends[3]) * 9e3]) * .16
    g = vc.terrain(P[..., 0], P[..., 2])
    edge = np.clip(1 - d_ / 11, 0, 1)
    nr = grid_normals(P)
    lit_ = open_sky(P + nr * .3 * np.sign((nr @ SUNV))[..., None])
    a_ = np.interp(P[..., 2], [400, 950], [1, .25])
    col = np.stack([lit_, edge, 1 - belly * .8, a_], -1)
    uv = np.stack([np.broadcast_to(L[:, None], S_.shape), S_ * wide.mean()], -1) / 13 + seed * .37
    v, f = P.reshape(-1, 3), sheet(P)[1]
    up = P[..., 1] - g
    f = [q for q in f if max(up.reshape(-1)[k] for k in q) > -.6]
    CLOTH[chunk(P[..., 2].mean())].append((v, np.array(f), uv.reshape(-1, 2), col.reshape(-1, 4), nr.reshape(-1, 3)))
    # clear of the riders?
    for w in vc.WAYS:
        x = P[..., 0] - vc.centre(P[..., 2]) - vc.way(w)(P[..., 2])
        k = np.abs(x) < 9
        if k.any():
            h = (P[..., 1] - np.array([SR.surface(x_, z_, w) for x_, z_ in zip(P[..., 0][k], P[..., 2][k])]).reshape(-1) if False else (P[..., 1][k] - np.array([float(SR.surface(np.array([x_]), np.array([z_]), w)[0]) for x_, z_ in zip(P[..., 0][k], P[..., 2][k])])))
            say(f"skin {seed} over {w}: lowest {h.min():.1f} m")
    return P


F = [DB.finger(i) for i in range(4)]
skin(F[0], F[1], 4.0, .03, .90, seed=1, ends=(0, 0, 0, 1), n=30, m=10)
skin(F[1], F[2], 4.5, .03, .90, seed=2, ends=(0, 0, 0, 1), n=32, m=11)
skin(F[2], F[3], 6.0, .03, .80, seed=3, ends=(0, 0, 0, 1), n=32, m=11)
K = [DB.left(i) for i in range(3)]
skin(K[0], K[1], 2.5, .04, .92, seed=4, ends=(0, 0, 0, 1), n=24, m=8)
skin(K[1], K[2], 2.0, .04, .60, seed=5, ends=(0, 0, 0, 1), n=16, m=7)
V1_, V2_ = DB.G(902, -84, 10), DB.G(748, -88, 24)
arm = np.stack([np.interp(np.linspace(0, 1, 40), [0, .5, 1], q) for q in np.stack([V2_ + [0, -1, 4], DB.G(826, -91, 21), V1_ + [0, 0, -4]], 1)], 1)
foot = np.array([DB.G(z, -64 - 3 * math.sin((z - 748) / 26), -1.5) for z in np.linspace(752, 896, 40)])
skin(arm, foot, .5, .0, 1.0, seed=6, ends=(0, 1, 1, 1), n=34, m=8, lean=(-3.0, 0, 0))
# rags that still hang from the right forearm
W1_, W2_ = DB.X(858, 68, 27), DB.X(672, 54, 37)
fore = np.stack([np.interp(np.linspace(0, 1, 40), [0, .5, 1], q) for q in np.stack([W2_ + [0, -1, 6], DB.X(770, 66, 36), W1_ + [0, 0, -4]], 1)], 1)
hang = fore + np.stack([-7 - 3 * np.sin(np.linspace(0, 9, 40)), -13 - 6 * np.sin(np.linspace(1, 14, 40)), np.zeros(40)], 1)
skin(fore, hang, .3, .02, .98, seed=7, ends=(0, 1, 1, 1), n=34, m=6)

# ---- the heart, turned to crystal, hung in the ribs by its sinews ---------------------------------------
HZ, HU, HUP = 850.0, 0.0, 11.8
HEART = X3(HZ, HU, HUP)
hv_, hf_ = LOOSE["loose_heart/v"].astype(float), LOOSE["loose_heart/f"]
hn = np.zeros_like(hv_)
fn = np.cross(hv_[hf_[:, 1]] - hv_[hf_[:, 0]], hv_[hf_[:, 2]] - hv_[hf_[:, 0]])
for k in range(3):
    np.add.at(hn, hf_[:, k], fn)
hn /= np.linalg.norm(hn, axis=1, keepdims=True) + 1e-9
FLESH.append((hv_ + HEART, hf_, hv_[:, [0, 1]] / 9, np.stack([np.ones(len(hv_)), np.clip(.5 + hn[:, 1] * .3, 0, 1), np.ones(len(hv_)), np.zeros(len(hv_))], 1), hn))


def cord(P, r, seed, sides=5, glow=(1, .1), beat=(1, 0), long=1.0):
    """A sinew: it leaves the heart thick and glowing and grows into the bone."""
    P = np.asarray(P, float)
    n = len(P)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    t = np.gradient(P, axis=0)
    rows, nr = [], []
    for i in range(n):
        M = frame(t[i], (0, 0, 1) if abs(t[i][1]) > .7 * np.linalg.norm(t[i]) else (0, 1, 0))
        o = np.cos(a)[:, None] * M[:, 0] + np.sin(a)[:, None] * M[:, 1]
        rows.append(P[i] + o * r[i] * (1 + .18 * np.sin(a * 2 + i * 1.7 + seed))[:, None])
        nr.append(o)
    R_, nr = np.array(rows), np.array(nr)
    f = np.array(sheet(R_)[1])
    m = (R_[0, 0] - P[0]) @ np.cross(R_[1, 0] - R_[0, 0], R_[1, 1] - R_[0, 0])
    k = np.linspace(0, 1, n)[:, None] + a[None] * 0
    col = np.stack([glow[0] + (glow[1] - glow[0]) * k, .5 + 0 * k, beat[0] + (beat[1] - beat[0]) * np.clip(k * 2.5, 0, 1), k * long], -1)
    FLESH.append((R_.reshape(-1, 3), f if m > 0 else f[:, ::-1], np.stack([k * 3, np.broadcast_to(a / 6.28, k.shape)], -1).reshape(-1, 2), col.reshape(-1, 4), nr.reshape(-1, 3)))


DIRS = [((-.4, 8.6, -.2), (-.1, 1, -.25)), ((-2.5, 8.2, -.5), (-.5, 1, .35)), ((3.7, 6.6, 1.3), (.75, .75, .4)), ((-3.6, 5.6, -.8), (-1, .55, -.4)), ((3.4, 2.4, .2), (1, .25, -.6)), ((-3.6, 2.4, -.2), (-1, .22, .7)), ((2.6, -.4, .9), (1, -.10, .55)), ((-2.6, -1.6, .3), (-1, -.05, -.75)), ((1.2, 4.0, -1.8), (.35, .8, -1)), ((-.6, 3.6, 2.0), (-.3, .8, 1))]
for k, (p, d) in enumerate(DIRS):
    p, d = HEART + np.array(p), np.array(d) / np.linalg.norm(d)
    h = BODY.ray_cast(Vector(B(p + d * 1.5)), Vector(B(d)), 40)
    if h[0] is None:
        continue
    q = np.array([-h[0].x, h[0].z, -h[0].y])
    L = np.linalg.norm(q - p)
    t = np.linspace(0, 1, 9)[:, None]
    c = p + (q + d * .8 - p) * t + np.array([0, -1.0, 0]) * (np.sin(np.pi * t) * L * .10) + np.stack([noise(t[:, 0] * 9, t[:, 0] * 0, 3, 40 + k), noise(t[:, 0] * 9, t[:, 0] * 0, 3, 60 + k), noise(t[:, 0] * 9, t[:, 0] * 0, 3, 80 + k)], 1) * .7 * np.sin(np.pi * t)
    cord(c, np.interp(t[:, 0], [0, .15, .6, 1], [.62, .36, .22, .62]), k)
    if k > 1:  # a thinner one twines round it
        e = c + np.stack([np.cos(t[:, 0] * 8 + k), np.sin(t[:, 0] * 8 + k), np.sin(t[:, 0] * 6)], 1) * .55
        cord(e, np.interp(t[:, 0], [0, .5, 1], [.22, .10, .3]), k + 20, 4)
say("heart", HEART.round(1).tolist(), "sinews", len(FLESH) - 1)
(OUT / "heart.json").write_text(json.dumps([round(float(q), 3) for q in HEART]))
LAMPS.append([*(HEART + [0, -5.4, 0]).round(2).tolist(), 9, 38, 3]), LAMPS.append([*(HEART + [0, 2, -9]).round(2).tolist(), 6, 30, 3]), LAMPS.append([*(HEART + [0, 2, 9]).round(2).tolist(), 6, 30, 3])


# ---- things people brought up here ---------------------------------------------------------------------
STAIN = [(.95, .82, .72), (.80, .62, .52), (1.0, .92, .80)]
WARM, GREEN_ = (.7512, .9962), (.9925, .9962)


def glow_face(g, q, out, green=False, tint=(1, .93, .80)):
    global LAMP_UV
    LAMP_UV = GREEN_ if green else WARM
    shine(g, q, out, tint)


def turned(yaw, pitch=0.0, roll=0.0):
    a, b = math.radians(pitch), math.radians(roll)
    return rot_y(yaw) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1.0]])


def carve(g, p, R, scale, tint=(.95, .80, .66), fine=False, strip="beam"):
    """The village's dragon, sawn and carved out of a plank as on old roofs: a neck in an S with a comb, jaws wide open, a long tongue. R: its third column is where it looks."""
    R, p = np.asarray(R, float), np.asarray(p, float)
    P = lambda f, u, s: p + (R[:, 2] * f + R[:, 1] * u + R[:, 0] * s) * scale

    def loft(pts, wide, thick, kind, tone):
        q, w, th = np.array(pts, float), wide, thick
        d = np.gradient(q, axis=0)
        n = np.stack([-d[:, 1], d[:, 0]], 1) / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
        ring = [[P(*(q[k] + n[k] * w[k] * a), th[k] * b) for a, b in ((1, .4), (0, 1), (-1, .4), (-1, -.4), (0, -1), (1, -.4))] for k in range(len(q))]
        for k in range(len(q) - 1):
            mid = np.mean(ring[k] + ring[k + 1], 0)
            for a in range(6):
                b = (a + 1) % 6
                f = [ring[k][a], ring[k][b], ring[k + 1][b], ring[k + 1][a]]
                e = np.mean(f, 0) - mid
                turn_to(g, f, e + R[:, 0] * (np.sign(a - 2.4) * -.001), kind if a in (0, 1, 3, 4) else "beam", tone if a in (0, 1, 3, 4) else tint, f[3] - f[0], (k * .13, 0))
    loft([(-.75, -.30), (-.25, .02), (.20, .45), (.42, .98), (.36, 1.50), (.58, 1.92)], [.30, .32, .27, .22, .20, .24], [.17, .19, .18, .15, .13, .15], "steel", (1.15, 1.05, .95))
    loft([(.40, 1.80), (.72, 2.06), (1.10, 2.06), (1.48, 1.96), (1.74, 2.10), (1.70, 2.28)], [.22, .25, .15, .11, .08, .02], [.13, .17, .12, .09, .06, .02], strip, tint)
    loft([(.52, 1.76), (.90, 1.62), (1.28, 1.52), (1.50, 1.62)], [.16, .11, .08, .02], [.13, .11, .08, .03], strip, tint)
    loft([(.60, 2.12), (.34, 2.44), (-.04, 2.52), (-.32, 2.34), (-.24, 2.16)], [.12, .11, .08, .06, .02], [.07, .07, .05, .04, .02], strip, tint)
    loft([(.84, 1.84), (1.30, 1.79), (1.72, 1.62), (1.98, 1.70)], [.045, .05, .045, .01], [.05, .06, .05, .01], "snow", (.62, .06, .04))
    for (f0, u0), (f1, u1), (f2, u2) in (((-.42, .22), (-.10, .48), (-.52, .66)), ((.00, .62), (.17, .98), (-.26, 1.10)), ((.20, 1.10), (.15, 1.48), (-.20, 1.60)), ((.17, 1.56), (.34, 1.90), (-.08, 2.02))):  # the comb
        for s in (-1, 1):
            turn_to(g, [P(f0, u0, s * .05), P(f1, u1, s * .05), P(f2, u2, 0)], R[:, 0] * s, strip, tint)
    for s in (-1, 1):  # teeth and eyes
        for f0, u0, h in ((1.02, 1.93, -.13), (1.22, 1.90, -.12), (1.42, 1.87, -.16), (1.12, 1.62, .12), (1.36, 1.60, .13)):
            turn_to(g, [P(f0 - .05, u0, s * .06), P(f0 + .05, u0, s * .06), P(f0, u0 + h, s * .05)], R[:, 0] * s, "snow", (.95, .90, .80))
        turn_to(g, [P(.74, 2.12, s * .17), P(.86, 2.20, s * .16), P(.94, 2.10, s * .15), P(.82, 2.05, s * .17)], R[:, 0] * s, "steel", (1.9, 1.6, .9))


def lantern(p, s=1.0, green=True, strength=9, reach=16, yaw=0.0):
    """A lantern of horn panes in a carved frame, with a little steep roof."""
    p, g = np.asarray(p, float), props[chunk(p[2])]
    R = rot_y(yaw)
    e = lambda k, r, y: p + R @ np.array([math.cos(k * np.pi / 2 + .785) * r * s, y * s, math.sin(k * np.pi / 2 + .785) * r * s])
    for k in range(4):
        n = R @ np.array([math.cos((k + .5) * np.pi / 2 + .785), 0, math.sin((k + .5) * np.pi / 2 + .785)])
        glow_face(g, [e(k, .21, -.62), e(k + 1, .21, -.62), e(k + 1, .27, -.12), e(k, .27, -.12)], n, green, (1, 1, 1) if green else (1, .9, .7))
        g.beam(e(k, .235, -.68), e(k, .30, -.06), .05 * s, .05 * s, "beam", (.5, .42, .4), bevel=0)
        turn_to(g, [e(k, .42, -.10), e(k + 1, .42, -.10), e(k + 1, .03, .34), e(k, .03, .34)], n + [0, .6, 0], "roof", (.8, .75, .75))
        turn_to(g, [e(k, .42, -.10), e(k + 1, .42, -.10), e(k + 1, .2, -.10), e(k, .2, -.10)], (0, -1, 0), "beam", (.4, .35, .3))
        turn_to(g, [e(k, .24, -.68), e(k + 1, .24, -.68), p + [0, -.80 * s, 0]], (0, -1, 0), "beam", (.5, .42, .4))
        turn_to(g, [e(k, .37, .01), e(k + 1, .37, .01), e(k + 1, .05, .37), e(k, .05, .37)], n + [0, .6, 0], "snow")
    if strength:
        LAMPS.append([*p.round(2).tolist(), strength, reach, 3 if green else 2])


def mound(g, x, z, r, h, seed=0, n=11, long=(1.0, 1.0), turn=0.0):
    """Snow blown round the foot of something: flat at its edge, which lies in the snow, no two alike."""
    q, c, d = np.random.default_rng(seed + 77), math.cos(math.radians(turn)), math.sin(math.radians(turn))
    k = 1 + .22 * np.sin(np.arange(n) * 2 * np.pi / n * 2 + q.uniform(0, 6)) + q.uniform(-.09, .09, n)
    ring = []
    for f, up in ((1.0, -.06), (.72, .20), (.42, .68), (.16, 1.0)):
        ring.append([])
        for j in range(n):
            t = j * 2 * np.pi / n
            a_, b_ = math.cos(t) * r * f * k[j] * long[0], math.sin(t) * r * f * k[j] * long[1]
            X_, Z_ = x + a_ * c + b_ * d, z - a_ * d + b_ * c
            ring[-1].append(np.array([X_, gy(X_, Z_) + (up * h if f < 1 else -.06), Z_]))
    for lo, up in zip(ring[:-1], ring[1:]):
        for j in range(n):
            i = (j + 1) % n
            turn_to(g, [lo[j], lo[i], up[i], up[j]], (0, 1, 0), "snow", (1, 1, 1), lo[i] - lo[j])
    turn_to(g, ring[-1], (0, 1, 0), "snow", (1, 1, 1))


def bank(g, a, b, out, h, wide=1.7, seed=0):
    """Snow leaning on a wall from a to b: highest at the wall, running out flat over the ground that is there."""
    a, b, out = np.asarray(a, float), np.asarray(b, float), np.asarray(out, float)
    q = np.random.default_rng(seed % 9973 + 9)
    n = max(4, int(np.linalg.norm(b - a) / 1.3))
    rows = []
    for i in range(n + 1):
        t = i / n
        e = math.sin(math.pi * t) ** .5 * (.75 + .5 * q.random()) if 0 < i < n else 0.0
        row = []
        for f, up in ((-.05, 1.0), (.30, .74), (.64, .24), (1.0, -.05)):
            p = a + (b - a) * t + out * wide * f * (.8 + .4 * e)
            row.append(np.array([p[0], gy(p[0], p[2]) + (h * up * e if up > 0 else up), p[2]]))
        rows.append(row)
    for r0, r1 in zip(rows[:-1], rows[1:]):
        for j in range(3):
            turn_to(g, [r0[j], r1[j], r1[j + 1], r0[j + 1]], (0, 1, 0), "snow", (1, 1, 1), r1[j] - r0[j])


def hung(g, a, b, drop, wide, tint=BANNER, tail=True, wind=(0, 0, .5)):
    """A long cloth with the sleeping dragon on it, from the pole a-b downwards; both sides."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = np.cross(b - a, (0, 1.0, 0))
    n /= np.linalg.norm(n) + 1e-9
    y = np.linspace(0, 1, 6)
    row = lambda t: [q + np.array([0, -drop * t, 0]) + np.asarray(wind) * (t ** 2) * (.7 + .3 * math.sin(5 * t + a[2])) for q in (a, b)]
    c0, c1 = (3 * 256 + 3) / 1024, (3 * 256 + 253) / 1024
    for t0, t1 in zip(y[:-1], y[1:]):
        (p0, p1), (p2, p3) = row(t0), row(t1)
        s0, s1 = t0 * drop / (wide * 1.05), t1 * drop / (wide * 1.05)
        if s0 >= 1:  # below the picture: plain cloth from its margin
            u0, u1, v0, v1 = c0 + .032, c1 - .032, .8935, .8925
        else:
            u0, u1, v0, v1 = c0, c1, .998 - .121 * s0, .998 - .121 * min(1, s1)
        quad = [p2, p3, p1, p0]
        uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
        m = np.cross(quad[1] - quad[0], quad[2] - quad[0]) @ n
        g.face(quad if m > 0 else quad[::-1], uv if m > 0 else uv[::-1], tint)
        q2 = [q - n * .03 for q in quad]
        uv2 = [(u0 + u1 - u, v) for u, v in uv]
        g.face(q2[::-1] if m > 0 else q2, uv2[::-1] if m > 0 else uv2, tint)


def pole(z, u, high=7.0, banner=True, lamp_=True, side=None, yaw=None):
    """A pilgrims' mark: a carved pole, a yard with a long banner, a green lantern."""
    p, g = X3(z, u, -.8), props[chunk(z)]
    s = side or -np.sign(u)
    lean = np.array([g_.uniform(-.25, .25), 0, g_.uniform(-.25, .25)])
    t = p + [0, high + .8, 0] + lean
    g.tube([p, p * .5 + t * .5 + lean * .2, t], [.21, .17, .12], 7, "beam", STAIN[int(z) % 3], wobble=.10, seed=int(z))
    for y in (.30, .62):
        c = p + (t - p) * y
        g.tube([c, c + (t - p) * .035], .22 - .06 * y, 7, "steel", (1, 1, 1), cap=False)
    R = np.stack([(0, 0, -s), (0, 1, 0), (s, 0, 0)], 1).astype(float)
    carve(g, t + [s * .18, .15, 0], R, .42)
    if banner:
        a = t + [0, -.75, 0]
        b_ = a + np.array([-s * .1, .1, 1.45])
        g.beam(a + [0, 0, -.35], b_ + [0, 0, .12], .09, .09, "beam", STAIN[1], bevel=0)
        hung(g, a + [0, -.05, .12], b_ + [0, -.05, -.02], 3.3, 1.3, wind=(s * .5, 0, .15))
    if lamp_:
        a = t + [0, -1.0, 0]
        g.tube([a, a + [s * .5, .32, -.1], a + [s * .95, .22, -.15]], [.06, .05, .035], 5, "beam", STAIN[1])
        lantern(a + [s * .95, -.16, -.15], 1.15, True, 9, 17)
    mound(g, p[0], p[2], 1.25, .34, int(z))
    busy.append((p[0], z, 3))
    walls[chunk(z)].tube([p, p + [0, 3.5, 0]], .22, 5, "stone", cap=False)
    return t


n_p = 0
for z in np.arange(60, 1240, 34.0):
    for s in (-1, 1):
        for u in (s * 33, s * 38, s * 43):
            x = float(vc.centre(z)) + u
            if near_lip(z) or near_way(z, u, 13) or any((x - a) ** 2 + (z - b) ** 2 < (r + 1) ** 2 for a, b, r in busy):
                continue
            pole(z + g_.uniform(-4, 4), u + g_.uniform(-1.5, 1.5), g_.uniform(5.6, 7.8), n_p % 3 != 2, n_p % 2 == 0)
            n_p += 1
            break
say("poles", n_p)


def icicles(line, count, long, seed=0, r=.07):
    """Icicles along an edge given as points."""
    p, g = np.asarray(line, float), np.random.default_rng(abs(int(seed)))
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    for q in g.uniform(0, s[-1], count):
        c = np.array([np.interp(q, s, p[:, k]) for k in range(3)])
        L = long * g.uniform(.25, 1) * (1.7 if g.random() < .2 else 1)
        props[chunk(c[2])].lathe([(0, -L), (r * .5 + L * .018, -L * .45), (r + L * .045, .10)] if L > .9 else [(0, -L), (r + L * .045, .10)], c, 4, "snow", ICICLE)


exec(compile((ROOT / "tools/slopes/dragon_village.py").read_text(encoding="utf-8"), "dragon_village.py", "exec"))
exec(compile((ROOT / "tools/slopes/dragon_long.py").read_text(encoding="utf-8"), "dragon_long.py", "exec"))


def ground_colour(x, z, u, col, ic):
    """Snow the wind has combed, old ice where it was swept clean."""
    along, over = x * .30 + z * .95, x * .95 - z * .30
    ridges = noise(along * .16, over + 1.4 * noise(x, z, 17, 211), 1.9, 212) * .6 + noise(along * .13, over, 5.5, 213) * .55
    gap = noise(along * .20 + 40, over + 3 * noise(x, z, 26, 214), 8.5, 215)
    calm = np.maximum(smooth(640, 700, z) * smooth(985, 930, z) * smooth(30, 20, np.abs(u)), smooth(1250, 1280, z) * smooth(1420, 1395, z) * smooth(24, 16, np.abs(u)), smooth(3690, 3720, z) * smooth(4040, 4010, z))
    swept = smooth(.62, .80, gap + .30 * noise(along * .25, over, 1.7, 216) - .20 * ridges) * smooth(16, 60, z) * smooth(1640 + vc.K, 1560 + vc.K, z) * (1 - calm)
    old = np.clip(np.abs(col - 1).sum(-1) * 3, 0, 1) * (ic < .02)  # painted edges stay
    ic[...] = np.maximum(ic, swept * .62 * (1 - old))
    snow = np.array([.985, .975, .99]) * (1 + .06 * np.clip(ridges, -1, 1))[..., None] * (1 - smooth(.25, .6, gap)[..., None] * np.array([.10, .055, .03]))
    snow = snow * (1 - prints(u, z)[..., None] * np.array([.62, .52, .38]))
    ic[...] = ic * (1 - np.minimum(1, prints(u, z) * 2))
    out = snow * (1 - ic[..., None]) + ICE_TINT * ic[..., None]
    return out * (1 - old[..., None]) + col * old[..., None]


# ---- into meshes ----------------------------------------------------------------------------------
def soup(name, parts, light=None, sharp=False):
    """Joins pieces into one mesh with its own normals."""
    o_, F_ = 0, []
    for p in parts:
        F_.append(np.asarray(p[1]) + o_)
        o_ += len(p[0])
    F_ = np.concatenate([f.reshape(len(f), -1) for f in F_]) if len({np.shape(f)[1] for f in F_}) == 1 else [tuple(q) for f in F_ for q in f]
    o = new_object(name, np.concatenate([p[0] for p in parts]), F_.tolist() if isinstance(F_, np.ndarray) else F_)
    me = o.data
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([p[2] for p in parts])[li].astype(np.float32).ravel())
    if light is not None:
        me.uv_layers.new(name="Light").data.foreach_set("uv", np.asarray(light)[li].astype(np.float32).ravel())
        me.uv_layers.active = me.uv_layers["UVMap"]
    paint_verts(me, li, np.concatenate([p[3] for p in parts]))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set_from_vertices(B(np.concatenate([p[4] for p in parts])).tolist())
    me.materials.append(MAT["Rock"])
    return o


def extra():
    out = dict(Bones=[], BonesFar=[], Cloth=[], Heart=[], HeartFar=[])
    for i in range(N):
        for tag, kind, name in (("near", "Bones", "Bones_"), ("far", "BonesFar", "FarBones_")):
            k = f"{tag}/{i:02d}/"
            if k + "v" in BONES:
                out[kind].append((i, soup(f"{name}{i:02d}", [(BONES[k + "v"], BONES[k + "f"], BONES[k + "uv"], BONES[k + "c"], BONES[k + "n"])], BONES[k + "l"])))
        if GLASS[i]:
            out["Heart"].append((i, soup(f"Heart_{i:02d}", GLASS[i])))
            out["HeartFar"].append((i, soup(f"FarHeart_{i:02d}", GLASS_FAR[i])))
        if CLOTH[i]:
            out["Cloth"].append((i, soup(f"Cloth_{i:02d}", CLOTH[i])))
    out["Heart"].append((0, soup("Heart", FLESH)))
    return out


done()
globals().pop("movers", None)
