"""The Frozen Wave: two great curls of ice, smaller breakers along the way, a freighter broken in two, its boxes in the snow, a harbour with a lighthouse. Run by slope_build.py inside its own names."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
SR = vc.S
road = {r["id"]: r for r in SR.roads}
deck = {d["id"]: d for d in SR.DECKS}
g_ = np.random.default_rng(17)
STEEL, REDL = (.42, .43, .47), (1.0, .10, .06)
HULL, KEEL, CREAM = (.13, .25, .36), (.56, .15, .11), (.93, .92, .88)
fbm = lambda a, b, s, k: noise(a, b, s, k) + .5 * noise(a, b, s * .45, k + 1) + .25 * noise(a, b, s * .2, k + 2)


def curl(z0, z1, u, W, H, reach, foot, side=1, cell=2.4, seed=0, ice=1.0, hard=True, lean=None, drops=1.0):
    """A wave at the moment it breaks: a hollow face, a back that runs out into the hill, a lip that hangs over the way. side 1: it rises on the left and breaks to the right.
    u, W, H, reach (how far round the lip has come, in half circles) may follow z."""
    n = max(6, int((z1 - z0) / cell) + 1)
    zc = np.linspace(z0, z1, n)
    F = lambda q: np.broadcast_to(q(zc) if callable(q) else q, n).astype(float)
    U, Wz, Hz, R = F(u), F(W), F(H), F(reach)
    ax = vc.centre(zc) + U
    flo = vc.rim(ax, zc)
    k = max(1, int(20 / cell)) | 1
    flo = np.convolve(np.pad(flo, k // 2, "edge"), np.ones(k) / k, "valid") if n > k else flo
    m = max(9, int(math.pi * .9 * (Wz.max() + Hz.max()) / 2 / cell) + 1)
    t = np.linspace(0, 1, m)
    T, Q = np.meshgrid(t, zc)
    A = -.12 * np.pi + T * (R[:, None] + .12) * np.pi
    arc = T * m * cell
    flute = .035 * np.sin(arc * .0 + Q * .9 + 1.6 * noise(Q, arc, 9, seed + 7)) * smooth(.15, .6, T)  # the water ran up the face in threads
    inn_r = 1 + .05 * fbm(arc, Q, max(5, cell * 4), seed) + flute
    thick = (.9 + foot * (1 - T) ** 1.5) * np.minimum(1, Hz[:, None] / 14)
    ragged = 1.3 * fbm(Q, Q * 0, 5, seed + 20) * smooth(.8, 1, T) * np.minimum(1, Hz[:, None] / 12)
    A2 = A + ragged / np.maximum(Wz[:, None], 4)
    edge = np.maximum(0, T - .72) / .28
    drop = edge ** 2 * Hz[:, None] * .10  # the lip already falls
    P = lambda r, th: np.stack([ax[:, None] - side * np.cos(A2) * (Wz[:, None] + th) * r, flo[:, None] + np.sin(A2) * (Hz[:, None] + th) * r - drop, Q + 0], -1)
    out_r = 1 + .06 * fbm(arc, Q, max(7, cell * 5), seed + 40)
    least = .75 * np.minimum(1, Hz[:, None] / 14)  # the two skins never cross, or the bake goes black where one pokes through
    for X in (Wz[:, None], Hz[:, None]):
        out_r = np.maximum(out_r, (inn_r * X + least) / (X + thick))
    I, O = P(inn_r, 0), P(out_r, thick)
    V = np.concatenate([I.reshape(-1, 3), O.reshape(-1, 3)])
    nm = n * m
    K = np.arange(nm).reshape(n, m)
    up = V[:, 1] - vc.rim(V[:, 0], V[:, 2])
    cells = np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1).reshape(-1, 4)
    ctr = lambda p: np.stack([np.interp(p[:, 2], zc, ax), np.interp(p[:, 2], zc, flo + Hz * .35), p[:, 2]], -1)
    f = toward(V, cells[up[cells].max(-1) > -1.5].tolist(), lambda p: ctr(p) - p) + toward(V, (cells + nm)[up[cells + nm].max(-1) > -1.5].tolist(), lambda p: p - ctr(p))
    f += toward(V, [[K[i, -1], K[i + 1, -1], K[i + 1, -1] + nm, K[i, -1] + nm] for i in range(n - 1)], lambda p: np.tile([side * .8, -.6, 0], (len(p), 1)))
    for row, d in ((0, -1.0), (n - 1, 1.0)):
        f += toward(V, [[K[row, j], K[row, j + 1], K[row, j + 1] + nm, K[row, j] + nm] for j in range(m - 1)], lambda p: np.tile([0, 0, d], (len(p), 1)))
    tone = np.concatenate([np.clip(.32 + .5 * T + 5 * flute, 0, 1).ravel(), np.clip(.45 + .55 * T, 0, 1).ravel()])
    stone(V, f, ice, tone, hard=hard, angle=52)
    r = np.random.default_rng(seed + 90)  # drops and fingers of spray, frozen as they left the lip
    for _ in range(int((z1 - z0) / 2.6 * drops)):
        q = r.uniform(.04, .96) * (n - 1)
        i = int(q)
        p = I[i, -1] + (I[i + 1, -1] - I[i, -1]) * (q - i)
        s = Hz[i] / 26
        if s < .15:
            continue
        L, w = r.uniform(1.2, 5.2) * s, r.uniform(.22, .55) * s + .08
        d = np.array([side * r.uniform(.15, .9), -1.0, r.uniform(-.2, .3)])
        d /= np.linalg.norm(d)
        a = np.arange(5) * 2 * np.pi / 5
        c0 = p - d * w * 1.5
        ring = [c0 + np.array([math.cos(k) * w, 0, math.sin(k) * w]) for k in a]
        mid = [c0 + d * L * .45 + np.array([math.cos(k) * w * .62, 0, math.sin(k) * w * .62]) + [side * .1 * L, 0, 0] for k in a]
        tip = c0 + d * L + np.array([side * .32 * L, .12 * L, 0])
        v = np.array(ring + mid + [tip])
        fs = [[k, (k + 1) % 5, 5 + (k + 1) % 5, 5 + k] for k in range(5)] + [[5 + k, 5 + (k + 1) % 5, 10] for k in range(5)]
        stone(v, toward(v, fs, lambda x, c=np.mean(v, 0): x - c), ice, np.full(11, .9), hard=False, angle=60)
    for i in range(0, n, max(1, int(8 / cell))):
        busy.append((ax[i] - side * Wz[i], zc[i], foot + 6))
    CURLS.append((z0, z1, u, Wz.max()))
    return ax, flo


CURLS = []


def turned(yaw, pitch=0.0, roll=0.0):
    a, b = math.radians(pitch), math.radians(roll)
    return rot_y(yaw) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1.0]])


hump = lambda z0, z1, p=.6: lambda z: np.clip(np.sin(np.pi * np.clip((z - z0) / (z1 - z0), 0, 1)), 0, 1) ** p

# ---- the great wave: riders go through it -------------------------------------------------
s1 = hump(306, 650)
curl(306, 650, road["barrel"]["u"], lambda z: 17 + 10 * s1(z), lambda z: 7 + 25 * s1(z), lambda z: .40 + .42 * s1(z), 13, 1, 2.6, seed=5)
for z in range(350, 620, 44):
    lamp(z, float(road["barrel"]["u"](z)) - 9, 12, 26, 52)
# ---- the second, the other way round ------------------------------------------------------
s2 = hump(1140, 1312)
curl(1140, 1312, road["green"]["u"], lambda z: 13 + 7 * s2(z), lambda z: 6 + 16 * s2(z), lambda z: .42 + .42 * s2(z), 10, -1, 2.3, seed=8)
for z in range(1170, 1300, 36):
    lamp(z, float(road["green"]["u"](z)) + 6, 8, 20, 40)
# ---- small ones all along the coast --------------------------------------------------------
k = 0
for a, b, step in ((64, 300, 44), (664, 730, 40), (905, 1010, 44), (1056, 1130, 36), (1318, 1370, 40), (1405, 1560, 42)):
    for z in np.arange(a, b, step):
        for side in (1, -1):  # they break toward the way
            L, h = g_.uniform(26, 44), g_.uniform(4.5, 9.5)
            z0, z1 = z + g_.uniform(-6, 6), 0
            z1 = z0 + L
            u = -side * (float(vc.floor_w(z0 + L / 2)) + g_.uniform(-9, -3))
            if any(min(abs(u - float(f(q))) for f in WAYS) < h * .8 + 6 for q in (z0, z0 + L / 2, z1)) or any(float(vc.pit(float(vc.centre(q)) + u + e, q)) > .1 for q in np.linspace(z0, z1, 9) for e in (-8, 0, 8)):
                continue
            q = hump(z0 - 1, z1 + 1, .7)
            k += 1
            curl(z0, z1, lambda z, u=u: np.full(np.shape(z), u), lambda z, h=h, q=q: h * (.35 + .45 * q(z)), lambda z, h=h, q=q: h * (.15 + .85 * q(z)), lambda z, q=q: .42 + .36 * q(z), 6, side, 2.0, seed=100 + k * 7, hard=True, drops=.5)

for c, q in zip(vc.CRACKS, (61, 67, 73)):
    abyss(c, .85, 34, seed=q)
    for e in (-24, 24):
        lamp(c["z"] + c["w"] / 2, e, -9, 12, 30)
for n, i in (("fallen_lip", 3), ("swell", 4)):
    span(deck[n], 4.6, 1.0, 1.2, seed=70 + i)
for i, r in enumerate(COURSE["rails"]):
    if r["kind"] == "ice":
        ice_edge(r, seed=i)


print("breakers", k)
# ---- the freighter ----------------------------------------------------------------------
def shell(P, out, tint, seed=0, strip="steel", solid_=True, both=True, torn=0.0):
    """Plates of steel over a grid of points [along z][around]; the ends are torn. tint: one colour per strip around."""
    P = np.array(P, float)
    if torn:
        j = np.arange(P.shape[1])
        for r, s in ((0, 1), (-1, -1)):
            P[r, :, 2] += s * torn * (noise(j * 1.0, j * 0.0, 1.6, seed + r) + .4 * (-1.0) ** j)
    for i in range(P.shape[0] - 1):
        g, w = props[chunk(P[i, 0, 2])], walls[chunk(P[i, 0, 2])]
        for j in range(P.shape[1] - 1):
            q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]
            o = np.asarray(out(np.mean(q, 0)), float)
            t = np.array(tint[j]) * (.9 + .14 * ((i * 7 + j * 3) % 5) / 4)
            turn_to(g, q, o, strip, tuple(t), q[1] - q[0])
            if both:
                turn_to(g, [p - o / np.linalg.norm(o) * .22 for p in q], -o, strip, tuple(t * .45 + np.array([.10, .07, .05])), q[1] - q[0])
            if solid_:
                turn_to(w, q, o, "stone"), turn_to(w, q, -o, "stone")
    return P


R_ = road["hull"]
z0, z1, BW, TOP = 778.0, 926.0, 11.6, 11.5
zz = np.linspace(z0, z1, 19)
mid = lambda z: np.array([float(vc.centre(z)) + float(R_["u"](z)), float(vc.rim(float(vc.centre(z)) + float(R_["u"](z)), z)), z])
M = np.array([mid(z) for z in zz])
sm = np.convolve(np.pad(M[:, 1], 3, "edge"), np.ones(7) / 7, "valid")
tilt = np.linspace(-.17, -.10, len(zz))  # she lies on her side a little
sec = [(-BW * .90, -3.0), (-BW * .97, 1.2), (-BW, 4.6), (-BW * 1.03, 8.0), (-BW * 1.06, TOP), (-BW * 1.06, TOP + 1.3)]
fine = lambda q, n: [tuple(np.array([np.interp(t, range(len(q)), [e[a] for e in q]) for a in (0, 1)])) for t in np.linspace(0, len(q) - 1, n)]
sec = fine(sec, 11)
for s in (-1, 1):
    P = [[[M[i, 0] - s * x * math.cos(tilt[i]), sm[i] + y - s * x * math.sin(tilt[i]), z] for x, y in sec] for i, z in enumerate(zz)]
    shell(P, lambda p, s=s: (s, .05, 0), (KEEL, KEEL, KEEL, KEEL, HULL, HULL, HULL, HULL, CREAM, CREAM), seed=3 + s, torn=3.4)
at = lambda i, x, y: np.array([M[i, 0] + x * math.cos(tilt[i]), sm[i] + y + x * math.sin(tilt[i]), zz[i]])
for i in range(len(zz)):  # frames of the hold
    g = props[chunk(zz[i])]
    for s in (-1, 1):
        g.beam(at(i, s * BW * .93, -2.6), at(i, s * BW * 1.0, TOP - .4), .34, .7, "steel", (.40, .24, .17), up=(0, 0, 1), bevel=0)
    g.beam(at(i, -BW, TOP - .5), at(i, BW, TOP - .5), .34, .9, "steel", (.40, .24, .17), up=(0, 0, 1), bevel=0)
HATCH = {4, 5, 9, 10, 14, 15}
for i in range(len(zz) - 1):  # its deck, with three open hatches the light falls through
    g, w = props[chunk(zz[i])], walls[chunk(zz[i])]
    for a, b in ((-1.05, -.55), (-.55, .55), (.55, 1.05)):
        if i in HATCH and a == -.55:
            continue
        q = [at(i, a * BW, TOP), at(i + 1, a * BW, TOP), at(i + 1, b * BW, TOP), at(i, b * BW, TOP)]
        turn_to(g, [p + [0, .12, 0] for p in q], (0, 1, 0), "snow")
        turn_to(g, [p - [0, .12, 0] for p in q], (0, -1, 0), "steel", (.30, .20, .16), q[1] - q[0])
        turn_to(w, q, (0, 1, 0), "stone"), turn_to(w, q, (0, -1, 0), "stone")
    if i in HATCH:
        for s in (-1, 1):
            g.beam(at(i, s * .55 * BW, TOP + .5), at(i + 1, s * .55 * BW, TOP + .5), .3, 1.2, "steel", (.52, .30, .16), bevel=0)
    if i % 3 == 1:  # work lamps in the hold
        for s in (-1, 1):
            p = at(i, s * BW * .82, TOP - 1.4)
            shine(g, [p + q for q in ([-.5, 0, -.3], [.5, 0, -.3], [.5, 0, .3], [-.5, 0, .3])], (0, -1, 0))
        LAMPS.append([*at(i, 0, TOP - 2.4).round(2).tolist(), 12, 26, 2])
for z in zz[::2]:
    busy.append((mid(z)[0], z, 18))


def house(c, w, d, floors, tint=CREAM):
    """A ship's bridge: storeys that step back, bands of windows, the wings of the bridge on top."""
    g, h = props[chunk(c[2])], walls[chunk(c[2])]
    y = 0.0
    for k in range(floors):
        a, b = w - k * 1.1, d - k * .9
        o = c + [0, y + 1.4, 0]
        g.box(o, (a, 2.8, b), "steel", tint, None, .06)
        h.box(o, (a, 2.8, b), "stone", (1, 1, 1), None, 0)
        g.box(c + [0, y + 2.86, 0], (a + .5, .16, b + .5), "snow", WHT, None, 0)
        n = int(a / 1.5)
        for s in (-1, 1):
            for j in range(n):
                p = o + [(j - (n - 1) / 2) * 1.5, .25, s * (b / 2 + .04)]
                f = [p + q for q in ([-.45, -.45, 0], [.45, -.45, 0], [.45, .45, 0], [-.45, .45, 0])]
                shine(g, f, (0, 0, s)) if (j * 5 + k * 3) % 4 else turn_to(g, f, (0, 0, s), "steel", (.05, .08, .10))
        y += 2.9
    o = c + [0, y + .9, 0]
    g.box(o, (w + 3.4, 1.8, d * .5), "steel", tint, None, .06)
    for s in (-1, 1):
        q = [o + [x, yy, s * (d * .25 + .04)] for x, yy in ((-w / 2 - 1.4, -.1), (w / 2 + 1.4, -.1), (w / 2 + 1.4, .7), (-w / 2 - 1.4, .7))]
        turn_to(g, q, (0, 0, s), "steel", (.06, .14, .18))
    g.box(o + [0, 1.0, 0], (w + 3.8, .22, d * .5 + .5), "snow", WHT, None, 0)
    g.tube([o + [0, 1, 0], o + [0, 8, 0]], .16, 6, "steel", CREAM)
    g.beam(o + [-2.4, 5.4, 0], o + [2.4, 5.4, 0], .16, .16, "steel", CREAM, bevel=0)
    g.beam(o + [-1.4, 7.2, 0], o + [1.4, 7.2, 0], .3, .4, "steel", REDL, bevel=0)
    return o


i = 2
top = house(at(i, 0, TOP), 13, 9, 3)
f = at(i, 0, TOP) + [0, 0, 11]
g = props[chunk(f[2])]
g.lathe([(2.2, 0), (2.0, 6.2)], f, 14, "steel", KEEL), g.lathe([(2.06, 3.4), (2.04, 4.8)], f, 14, "steel", CREAM), g.lathe([(2.1, 6.2), (1.7, 6.3), (1.6, 5.4)], f, 14, "steel", DRK)
for i in (7, 12):  # derricks lean over the hatches
    p, g = at(i, 0, TOP), props[chunk(zz[i])]
    g.tube([p, p + [0, 13, 0]], .42, 8, "steel", (.75, .52, .16))
    for s in (-1, 1):
        e = p + [s * 7.5, 9.0, 6]
        g.beam(p + [0, 1.4, 0], e, .34, .34, "steel", (.75, .52, .16), bevel=0)
        g.tube([p + [0, 12.8, 0], e], .05, 3, "steel", DRK, cap=False), g.tube([e, e - [0, 5, 0]], .05, 3, "steel", DRK, cap=False)

def prow(z, u, yaw, pitch, roll, L=46.0, half=8.5, D=13.0):
    """Her bow stands up out of the snow: frames, plates, forecastle, rail, anchor, name."""
    p, R, g, w = X3(z, u, -4), turned(yaw, -pitch, roll), props[chunk(z)], walls[chunk(z)]
    P = lambda q: p + R @ np.array(q, float)
    n, m = 12, 9
    t = np.linspace(0, 1, n)
    F = np.zeros((2, n, m, 3))
    for i, k in enumerate(t):
        wide = half * (1 - max(0, (k - .35) / .65) ** 2.3) + .12
        for j, v in enumerate(np.linspace(0, 1, m)):  # keel to deck: full amidships, sharp and flared forward
            sharp = np.clip((k - .3) / .7, 0, 1)
            x = wide * ((1 - (1 - v) ** 3.2) * (1 - sharp) + (.10 + .90 * v ** 1.25) * sharp)
            rise = D * .50 * max(0, (k - .72) / .28) ** 2.0 * (1 - v)
            for s_ in (0, 1):
                F[s_, i, j] = P([(2 * s_ - 1) * x, v * D + rise + 1.6 * k ** 2 * v, k * L + 3.5 * v * k ** 3])
    for s_ in (0, 1):
        o = R[:, 0] * (2 * s_ - 1)
        for i in range(n - 1):
            for j in range(m - 1):
                q = [F[s_, i, j], F[s_, i + 1, j], F[s_, i + 1, j + 1], F[s_, i, j + 1]]
                c = KEEL if j < 3 else CREAM if j == 3 or j == 7 else HULL
                c = tuple(np.array(c) * (.9 + .16 * ((i * 5 + j * 3) % 4) / 3))
                turn_to(g, q, o, "steel", c, q[1] - q[0]), turn_to(w, q, o, "stone")
            a, b = F[s_, i, -1], F[s_, i + 1, -1]
            g.beam(a, b, .34, .3, "steel", CREAM, bevel=0)
            for h in (.6, 1.15):
                g.beam(a + R[:, 1] * h, b + R[:, 1] * h, .07, .07, "steel", CREAM, bevel=0)
            g.beam(a, a + R[:, 1] * 1.15, .08, .08, "steel", CREAM, bevel=0)
        q = [F[s_, i, j] + o * .16 for i, j in ((5, 4), (9, 4), (9, 7), (5, 7))]
        o2 = np.cross(q[1] - q[0], q[3] - q[0])
        o2 *= np.sign(o2 @ o) / np.linalg.norm(o2)
        out_ = max(float((F[s_, i, j] - q[0]) @ o2) for i in range(5, 10) for j in range(4, 8))
        show(g, [e + o2 * (max(out_, 0) + .08) for e in q], o2, 1)
        c = (F[s_, 10, 5] + F[s_, 10, 6]) / 2 + o * .2  # the anchor in its pocket
        g.beam(c, c - R[:, 1] * 2.6, .24, .24, "steel", DRK, bevel=0)
        for e in (-1, 1):
            g.beam(c - R[:, 1] * 2.6, c - R[:, 1] * 1.8 + R[:, 2] * e * 1.0, .28, .28, "steel", DRK, bevel=0)
    for i in range(n - 1):
        q = [F[0, i, -1], F[0, i + 1, -1], F[1, i + 1, -1], F[1, i, -1]]
        turn_to(g, q, R[:, 1], "planks", (.56, .44, .36), q[1] - q[0]), turn_to(w, q, R[:, 1], "stone")
    m0 = P([0, D + .6, L * .52])
    g.tube([m0, m0 + R[:, 1] * 12], .3, 8, "steel", (.75, .52, .16))
    g.beam(m0 + R[:, 1] * 9 - R[:, 0] * 3, m0 + R[:, 1] * 9 + R[:, 0] * 3, .22, .22, "steel", (.75, .52, .16), bevel=0)
    for e in (P([0, D + 1.8, L]), P([-half * .9, D, L * .2]), P([half * .9, D, L * .2])):
        g.tube([m0 + R[:, 1] * 11.6, e], .05, 3, "steel", DRK, cap=False)
    g.box(P([0, D + .9, L * .72]), (2.6, 1.6, 2.4), "steel", (.52, .30, .16), R, .1)
    for i in (2, 5, 8):  # snow has blown onto her
        c = (F[0, i, -1] + F[1, i, -1]) / 2
        g.soft_slab(c + R[:, 1] * .1, (half * (1.3 if i < 8 else .8), .8, 8), R, (4, 5), .4, seed=i)
    for k in np.linspace(0, 1, 5):
        c = P([0, 0, k * L])
        busy.append((c[0], c[2], 13))


prow(676, 45, -32, 30, 9)

# the bow half: a leaning deck to launch from
d = deck["ship_deck"]
slab(d, .4, strip="snow", side="steel", tint=(1, 1, 1))
dz = np.linspace(d["z0"] + 2, d["z1"] - .2, 15)
P0 = lambda z: np.array([float(vc.centre(z)) + float(d["u"](z)), float(d["y"](z)), z])
taper = lambda z: d["w"] * (1.0 + .10 * (z - d["z0"]) / (d["z1"] - d["z0"]))
for s in (-1, 1):
    P = []
    for z in dz:
        c, w, h = P0(z), taper(z), float(d["y"](z)) - gy(float(vc.centre(z)) + float(d["u"](z)), z)
        P.append([c + [s * w * a, b, 0] for a, b in ((.55, -max(h, 1) - 1.5), (.86, -max(h * .62, .9)), (.97, -max(h * .3, .5)), (1.02, -.1), (1.05, 1.5))])
    P = shell(P, lambda p, s=s: (s, -.1, 0), (KEEL, KEEL, HULL, CREAM), seed=13 + s)
    for i in range(0, len(dz) - 1):
        props[chunk(dz[i])].beam(P[i, -1], P[i + 1, -1], .36, .2, "steel", (.52, .30, .16), bevel=0)
z = dz[-1]  # torn open: ribs and three decks show
c, g, h = P0(z), props[chunk(z)], float(d["y"](z)) - gy(P0(z)[0], z)
turn_to(g, [c + [-d["w"] * .95, -.4, -1.2], c + [d["w"] * .95, -.4, -1.2], c + [d["w"] * .5, -h - 1, -1.2], c + [-d["w"] * .5, -h - 1, -1.2]], (0, 0, 1), "steel", (.03, .03, .035))
turn_to(walls[chunk(z)], [c + [-d["w"], -.4, 0], c + [d["w"], -.4, 0], c + [d["w"] * .6, -h - 1, 0], c + [-d["w"] * .6, -h - 1, 0]], (0, 0, 1), "stone")
for y in (.33, .66):
    g.beam(c + [-d["w"] * .86, -h * y, -.3], c + [d["w"] * .86, -h * y, -.3], 1.6, .22, "steel", (.36, .22, .16), bevel=0)
for x in np.linspace(-.8, .8, 7):
    g.beam(c + [d["w"] * x, -.3, -.4], c + [d["w"] * x * .6, -h - .5, -.4], .22, .4, "steel", (.44, .26, .18), bevel=0)
    p = c + [d["w"] * x, .0, .24]
    shine(g, [p + q for q in ([-.3, -.14, 0], [.3, -.14, 0], [.3, .12, 0], [-.3, .12, 0])], (0, 0, 1), REDL)
for z in np.arange(d["z0"], d["z1"] + 8, 8):
    busy.append((*P0(z)[[0, 2]], 14))


# ---- its load --------------------------------------------------------------------------------
PAINT = ((.62, .18, .13), (.16, .34, .48), (.78, .45, .12), (.20, .42, .30), (.72, .70, .66), (.42, .20, .34))


def crate(p, R, tint, L=12.0, solid_=True, snow_=True):
    """A shipping container: ribbed sides, doors with their bars, corner posts."""
    g, w = props[chunk(p[2])], walls[chunk(p[2])]
    W, H = 2.5, 2.7
    P = lambda *q: p + R @ np.array(q, float)
    t = np.array(tint)
    g.box(P(0, H / 2, 0), (W - .12, H - .1, L - .1), "steel", tint, R, 0)
    for s in (-1, 1):
        for a in np.linspace(-L / 2 + .5, L / 2 - .5, 9):
            g.beam(P(s * (W / 2 - .03), .15, a), P(s * (W / 2 - .03), H - .12, a), .55, .10, "steel", tuple(t * 1.12), up=R[:, 0], bevel=0)
        for e in (-1, 1):
            g.beam(P(s * (W / 2 - .06), 0, e * (L / 2 - .06)), P(s * (W / 2 - .06), H, e * (L / 2 - .06)), .18, .18, "steel", tuple(t * .6), up=R[:, 0], bevel=0)
        for y in (.06, H - .06):
            g.beam(P(s * (W / 2 - .04), y, -L / 2), P(s * (W / 2 - .04), y, L / 2), .16, .16, "steel", tuple(t * .7), up=R[:, 0], bevel=0)
    for x in (-.8, -.35, .35, .8):
        g.tube([P(x, .15, L / 2 + .04), P(x, H - .15, L / 2 + .04)], .035, 4, "steel", STEEL, cap=False)
    if snow_ and R[1, 1] > .8:
        g.soft_slab(P(0, H + .1, 0), (W - .1, .4, L - .3), R, (2, 6), .2, seed=int(abs(p[0] * 7 + p[2])))
    if solid_:
        w.box(P(0, H / 2, 0), (W, H, L), "stone", (1, 1, 1), R, 0)


d = deck["boxes"]  # five side by side, one drifted roof
slab(d, .3, strip="snow", side="snow")
P0 = lambda z, x, y: np.array([float(vc.centre(z)) + float(d["u"](z)) + x, float(d["y"](z)) + y, z])
n = max(2, int(round((d["z1"] - d["z0"] - 4) / 12.2)))
for k in range(n):
    a, b = d["z1"] - 12.2 * (k + 1) + .2, d["z1"] - 12.2 * k
    pit_ = math.degrees(math.atan2(P0(a, 0, 0)[1] - P0(b, 0, 0)[1], b - a))
    for x in np.arange(-2, 3) * 2.54:
        for lv in (0, 1):
            p = (P0(a, x, -.3) + P0(b, x, -.3)) / 2 - [0, 2.72 * (lv + 1), 0]
            if p[1] + 2.7 > gy(p[0], b) - .2 and (lv == 0 or abs(x) > 5 or k == 0):
                crate(p, turned(0, pit_), PAINT[int(g_.integers(0, 6))], solid_=lv == 0 or k == 0, snow_=False)
for z in np.arange(d["z0"], d["z1"] + 6, 6):
    busy.append((*P0(z, 0, 0)[[0, 2]], 11))
for z, u, yaw, p, r in ((712, -36, 30, 12, 8), (716, -31, -14, 4, -6), (752, 43, 20, 24, 0), (868, 8, 62, 6, -4), (905, -44, 15, -30, 0), (930, 32, -38, 8, 12), (938, 38, 12, 0, 88), (946, 30, 80, 4, 0), (958, -36, -52, 14, 0),
                        (776, 42, 60, 4, 6), (980, 40, 25, -14, 6), (1068, 34, -20, 30, 0), (1092, -36, 48, 5, 18), (1500, -36, 66, 6, 0)):
    if min(math.hypot(u - float(f(q)), q - z) for f in WAYS for q in (z - 6, z, z + 6)) > 8.5:
        q = X3(z, u, -.5)
        crate(q, turned(yaw, p, r), PAINT[int(g_.integers(0, 6))])
        busy.append((q[0], q[2], 8))


# ---- small boats, thrown about --------------------------------------------------------------------
def boat(z, u, yaw, roll, tint, L=9.0):
    """A fishing boat: a hull drawn from its frames, a wheelhouse, a mast."""
    p, R, g = X3(z, u, .3), turned(yaw, -6, roll), props[chunk(z)]
    P = lambda *q: p + R @ np.array(q, float)
    t = np.linspace(-1, 1, 9)
    half = 1.7 * np.sqrt(np.clip(1 - np.maximum(0, t) ** 2.4, 0, 1)) * (1 - .16 * np.maximum(0, -t))
    sheer = 1.55 + .75 * np.maximum(0, t) ** 2 + .18 * t ** 2
    F = np.array([[P(s * half[i] * a, sheer[i] * b, t[i] * L / 2 + (.5 * b if i == 8 else 0)) for s, a, b in ((-1, 1, 1), (-1, .86, .5), (-1, .3, .05), (1, .3, .05), (1, .86, .5), (1, 1, 1))] for i in range(9)])
    c = P(0, 1.1, 0)
    for i in range(8):
        for j in range(5):
            q = [F[i, j], F[i + 1, j], F[i + 1, j + 1], F[i, j + 1]]
            turn_to(g, q, np.mean(q, 0) - c, "planks", tint if j in (0, 4) else (.62, .16, .12), q[1] - q[0])
        for j in (0, 5):
            g.beam(F[i, j], F[i + 1, j], .16, .16, "planks", CREAM, bevel=0)
        turn_to(g, [F[i, 0] - R[:, 1] * .4, F[i + 1, 0] - R[:, 1] * .4, F[i + 1, 5] - R[:, 1] * .4, F[i, 5] - R[:, 1] * .4], R[:, 1], "snow")
    turn_to(g, list(F[0]), -R[:, 2], "planks", tint)
    g.box(P(0, 2.3, -1.4), (1.9, 2.2, 2.4), "planks", CREAM, R, .04)
    g.box(P(0, 3.5, -1.4), (2.3, .2, 2.9), "snow", WHT, R, 0)
    for s in (-1, 1):
        shine(g, [P(a, b, -1.4 + s * 1.24) for a, b in ((-.7, 2.3), (.7, 2.3), (.7, 3.0), (-.7, 3.0))], R[:, 2] * s)
    g.tube([P(0, 1.2, .8), P(0, 6.4, .6)], .08, 6, "beam", (.7, .56, .42))
    g.beam(P(0, 2.4, .8), P(0, 4.6, 3.4), .1, .1, "beam", (.7, .56, .42), bevel=0)
    walls[chunk(z)].box(P(0, 1.2, 0), (3.0, 2.6, L * .86), "stone", (1, 1, 1), R, 0)
    busy.append((p[0], p[2], 7))


for z, u, yaw, roll, t in ((262, 34, 40, 24, (.16, .34, .48)), (660, -40, -60, -30, (.78, .45, .12)), (1000, -42, 20, 18, (.20, .42, .30)), (1106, 36, 110, -20, (.62, .18, .13)), (1330, -40, -24, 26, (.16, .34, .48)), (1470, 38, 60, -16, (.78, .45, .12))):
    boat(z, u, yaw, roll, t)

# ---- the harbour ----------------------------------------------------------------------------------
F_ = vc.FINISH
p = X3(F_ + 70, 26, -1)
g = props[chunk(p[2])]
g.lathe([(7.5, 0), (7.2, 2.4), (6.4, 2.6)], p, 18, "stone", (1, .98, .95))
r_ = lambda y: 4.4 - 1.9 * (y / 26)
for k in range(6):
    a, b = k * 26 / 6, (k + 1) * 26 / 6
    g.lathe([(r_(a), 2.4 + a), (r_(b), 2.4 + b)], p, 18, "stone", (.95, .95, .93) if k % 2 else (.72, .13, .10))
for y, a in ((7, .4), (13, 1.1), (19, .2)):
    c = p + [-math.sin(a) * (r_(y) + .06), 2.4 + y, -math.cos(a) * (r_(y) + .06)]
    e, o = np.array([-math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, -math.cos(a)])
    shine(g, [c + e * x + [0, h, 0] for x, h in ((-.4, -.6), (.4, -.6), (.4, .6), (-.4, .6))], o)
c = p + [0, 28.4, 0]
g.lathe([(2.4, -.8), (3.7, 0), (3.7, .3), (2.2, .3)], c, 18, "steel", DRK)
for a in np.arange(12) * np.pi / 6:
    e = np.array([math.cos(a), 0, math.sin(a)])
    g.beam(c + e * 3.5 + [0, .3, 0], c + e * 3.5 + [0, 1.4, 0], .07, .07, "steel", DRK, bevel=0)
    g.beam(c + e * 1.9 + [0, .3, 0], c + e * 1.9 + [0, 3.4, 0], .12, .12, "steel", DRK, bevel=0)
    e2 = np.array([math.cos(a + np.pi / 6), 0, math.sin(a + np.pi / 6)])
    g.beam(c + e * 3.5 + [0, 1.4, 0], c + e2 * 3.5 + [0, 1.4, 0], .07, .07, "steel", DRK, bevel=0)
    shine(g, [c + e * 1.2 + [0, .6, 0], c + e2 * 1.2 + [0, .6, 0], c + e2 * 1.2 + [0, 3.0, 0], c + e * 1.2 + [0, 3.0, 0]], e + e2)
g.lathe([(2.6, 3.3), (2.3, 3.7), (.9, 5.0), (.15, 5.4), (.1, 6.6)], c, 16, "steel", (.72, .13, .10))
LAMPS.append([*(c + [0, 2, 0]).round(2).tolist(), 40, 70, 2])
walls[chunk(p[2])].box(p + [0, 6, 0], (10, 14, 10), "stone", (1, 1, 1), None, 0)
busy.append((p[0], p[2], 11))
for s in (-1, 1):  # two piers reach out from the shore, boats beside them
    for a in np.arange(F_ + 24, F_ + 66, 6.0):
        u = s * 40
        q, e = X3(a, u, .9), X3(a + 6, u, .9)
        g = props[chunk(a)]
        for x in np.arange(-1.5, 1.6, .75):
            g.beam(q + [x, 0, 0], e + [x, 0, 0], .68, .14, "planks", (.70, .58, .46), bevel=0)
        for x in (-1.7, 1.7):
            g.tube([q + [x, -2, 0], q + [x, 1.0, 0]], .2, 7, "beam", (.56, .45, .36))
            g.lathe([(.26, .95), (.24, 1.2), (0, 1.3)], q + [x, 0, 0], 7, "snow", WHT)
        walls[chunk(a)].box((q + e) / 2 - [0, .5, 0], (3.6, 1.2, 6.1), "stone", (1, 1, 1), None, 0)
    lp = X3(F_ + 26, s * 40, .9)
    boat(F_ + 42, s * 47, 8 * s, 6 * s, (.16, .34, .48) if s > 0 else (.62, .18, .13))
    for a in (F_ + 30, F_ + 54):
        q, g = X3(a, s * 38.2, .9), props[chunk(a)]
        g.tube([q, q + [0, 3.8, 0], q + [s * .5, 4.2, 0]], .07, 5, "steel", DRK)
        shine(g, [q + [s * .5 + x, 4.1, y] for x, y in ((-.24, -.24), (.24, -.24), (.24, .24), (-.24, .24))], (0, -1, 0))
        LAMPS.append([*(q + [s * .5, 3.9, 0]).round(2).tolist(), 9, 18, 2])


def ground_colour(x, z, u, col, ice):
    """Green light inside the waves, lines of foam all over the frozen sea."""
    k = np.max([smooth(c[0], c[0] + 40, z) * (1 - smooth(c[1] - 40, c[1], z)) * smooth(c[3] + 8, c[3] - 8, np.abs(u - c[2](z))) for c in CURLS[:2]], 0)
    f = np.abs(noise(x * .5, z, 11, 201) + .5 * noise(x * .7, z, 4.5, 202))
    foam = np.clip(1 - f * 6, 0, 1) * (1 - k * .5)
    col = col * (1 - k[..., None]) + col * np.array([.60, .92, .96]) * k[..., None]
    sea = col * np.array([.84, .95, 1.0])
    return sea + (col * 1.04 - sea) * np.clip(foam, 0, 1)[..., None]


done()
