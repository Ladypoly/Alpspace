"""The hill that is hollow: a vault with holes where the sun falls in, full of crystals that glow from within; outside on the left a shoulder one rides over. Run by moon_drop_dress.py."""
rh = np.random.default_rng(404)
hall_u = line_u([(1100, 11), (1190, 14), (1250, 18), (1320, 15), (1372, 10), (1420, 6)])
cave = Cave(1186, 1376, hall_u, lambda z: 19 + 4.0 * np.exp(-((z - 1290) / 45) ** 2), lambda z: 23 + 7 * np.exp(-((z - 1285) / 50) ** 2), 3.6, 3.3, .0, holes=((1226, .60, 11, 8), (1286, .52, 13, 10), (1336, .66, 9, 7)), seed=23, rough=.13, torn=6.0)


for q_ in (list(basalt) if isinstance(basalt, dict) else range(len(basalt))):  # the small faces are the picture's work, the net only gives the big ones
    basalt[q_] = [(*b_[:3], 70, b_[4]) if abs(b_[0][:, 2].mean() - 1280) < 110 else b_ for b_ in basalt[q_]]


def spikes(root, up, size, n, col, seed=0, spread=.95, thin=(.085, .15)):
    """A burst of long crystals with cut points. The colour's fourth number runs from 0 at the root to 1 at the tip."""
    g = np.random.default_rng(seed)
    root = np.asarray(root, float)
    M0 = frame(norm(up))
    for k in range(n):
        a, tilt = g.uniform(0, 6.28), 0.12 if k == 0 else g.uniform(.25, spread)
        d = M0 @ norm([math.cos(a) * tilt, math.sin(a) * tilt, 1])
        M, L, r = frame(d), size * (1 if k == 0 else g.uniform(.30, .82)), size * g.uniform(*thin)
        p = root + M0 @ np.array([math.cos(a), math.sin(a), 0]) * tilt * size * .20 - d * size * .08
        sides = 6
        tw = g.uniform(0, 1)
        v, c, tone = [], [], g.uniform(.72, 1.1)
        lean = M[:, 0] * g.uniform(-.5, .5) * r + M[:, 1] * g.uniform(-.5, .5) * r
        rr = [r * g.uniform(.82, 1.15) for _ in range(sides)]
        for t, s in ((0, .72), (.80, 1.0)):
            for b in range(sides):
                w = b * np.pi / 3 + tw
                y = L * t + (g.uniform(-.06, .06) * L if t else 0)
                v.append(p + d * y + (M[:, 0] * math.cos(w) + M[:, 1] * math.sin(w)) * rr[b] * s)
                c.append((*np.array(col) * tone, t))
        v.append(p + d * L + lean)
        c.append((*np.array(col) * tone, 1))
        f = []
        for b in range(sides):
            e = (b + 1) % sides
            for q in ([b, e, sides + e, sides + b], [sides + b, sides + e, 2 * sides]):
                P = np.array([v[i] for i in q])
                nn = np.cross(P[1] - P[0], P[2] - P[0])
                o = P.mean(0) - p
                f.append(q if nn @ (o - d * (o @ d)) > 0 else q[::-1])
        CRYST[chunk(root[2])].append((np.array(v), f, np.clip(np.array(c), 0, 1)))


HUES = [(.20, .72, .95), (.45, .40, 1.0), (.75, .38, .95), (.25, .90, .85)]
m_ = cave.inn.shape[1]
nz = len(cave.zc)
for k in range(74):  # out of the walls and the roof
    i, j = int(rh.integers(1, nz - 2)), int(rh.uniform(.10, .90) * (m_ - 1))
    if not cave.keep[min(i, nz - 2), min(j, m_ - 2)] or not cave.keep[i - 1, max(j - 1, 0)]:
        continue
    p = cave.inn[i, j]
    ax = cave.axis(p[None])[0]
    if p[1] < rimy(p[0], p[2]) + .5:
        continue
    d = norm(ax - p + rh.normal(0, 2.5, 3))
    free = np.linalg.norm(ax - p) - 9
    s = min(rh.uniform(3.5, 11.0), max(2.0, free))
    spikes(p - d * .6, d, s, int(rh.integers(5, 9)), HUES[int(p[2] // 34) % 4 if rh.random() < .75 else int(rh.integers(4))], k)
for k, (z, side, s) in enumerate(((1198, 1, 9), (1206, -1, 7), (1218, 1, 11), (1226, -1, 9), (1238, 1, 14), (1246, -1, 11), (1258, 1, 12), (1266, -1, 14), (1278, 1, 18), (1290, -1, 13), (1300, 1, 15), (1310, -1, 14), (1320, 1, 11), (1330, -1, 12), (1340, 1, 11), (1352, -1, 9), (1364, 1, 9))):  # and the big ones on the floor, along both sides
    w = float(np.interp(z, cave.zc, cave.W))
    u = float(hall_u(z)) + side * (w - 2.6)
    if min(abs(u - float(q(z))) for q in WAYS[1:]) < 9:
        continue
    p = X3(z, u, -.5)
    spikes(p, norm([-side * .28, 1, rh.uniform(-.2, .2)]), s, 9, HUES[(k * 3 // 4) % 4], 90 + k, .8)
    halo(p + [-side * 4.0, s * .45, 0], s * .8, tuple(np.array(HUES[(k * 3 // 4) % 4]) * .55), 0)
    LAMPS.append([*(p + [-side * 3.0, s * .4, 0]).round(2).tolist(), 30, 26, 0])
for z, a, rz, ra in ((1226, .60, 11, 8), (1286, .52, 13, 10), (1336, .66, 9, 7)):  # sun through the holes
    i = int(np.argmin(abs(cave.zc - z)))
    p = np.array([cave.ax[i] - math.cos(np.pi * a) * cave.W[i], cave.flo[i] + math.sin(np.pi * a) * cave.H[i], z])
    ray(p + sun_at(z) * 3, p - sun_at(z) * 48, ra * .8, ra * .95, (.62, .60, .58))
for k, (z, u, s) in enumerate(((1180, 41, 8), (1190, -12.5, 3.5), (1392, 38, 7), (1300, -62, 6), (1236, -44, 5), (1420, -40, 6), (1150, -40, 5), (1100, 46, 6), (870, 52, 4), (600, -46, 5), (560, 48, 4), (445, -58, 6))):  # and the first ones outside tell of it
    if min(abs(u - float(q(z))) for q in WAYS) < 7:
        continue
    spikes(X3(z, u, -.4), (rh.uniform(-.25, .25), 1, rh.uniform(-.25, .25)), s, 7, HUES[k % 4], 300 + k, .8)
    busy.append((*X3(z, u)[[0, 2]], s * .6))

# ---- the hill from outside: its shoulder ------------------------------------------------------------
d = deck["shoulder"]
slab(d, 1.0, strip="snow", side="stone", tint=(.74, .76, .80), step=4.0)
def hilltop(x, z):
    """The hill over the vault: higher than its roof everywhere, steep over both mouths, on the left never above the shoulder one rides on."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    u = x - np.interp(z, cave.zc, cave.ax)
    w, h, flo = (np.interp(z, cave.zc, q) for q in (cave.W, cave.H, cave.flo))
    n1, n2 = noise(x, z, 19, 71), noise(x, z, 7, 72)
    W1 = w + 15 + 4 * n1
    side = np.sqrt(np.clip(1 - (np.abs(u) / W1) ** 2.6, 0, 1))
    top = flo + (h + 9.5 + 5 * np.exp(-((z - 1284) / 55) ** 2) + 3.2 * n1 + 1.1 * n2) * side
    ends = smooth(cave.zc[0] - 3 + 2.5 * n2, cave.zc[0] + 15, z) * smooth(cave.zc[-1] + 3 + 2.5 * n2, cave.zc[-1] - 15, z)
    ground = vc.rim(x, z)
    y = np.maximum(ground - 1.5, ground + (top - ground) * (.62 + .38 * ends))
    a = x - vc.centre(z) - np.interp(z, np.arange(1180, 1283), d["u"](np.arange(1180.0, 1283)))  # metres right of the shoulder's middle
    lid = np.interp(np.clip(z, d["z0"], d["z1"]), np.arange(1180, 1283), d["y"](np.arange(1180.0, 1283))) - .5
    near = (z > d["z0"] - 4) & (z < d["z1"] + 110)  # past its end too: those who jump off it come down beside the hall
    lid = np.where(z > d["z1"], ground - 1.5, lid)
    return np.where(near & (a < 26), np.minimum(y, lid + np.maximum(a - 11.0, 0) * 2.6), y)


zg = np.concatenate([[1184.5], np.arange(1187, 1376, 3.0), [1377.5]])
ug = np.concatenate([np.arange(-40, 48, 3.0)])
X_ = np.interp(zg, cave.zc, cave.ax)[:, None] + ug[None]
Z_ = np.broadcast_to(zg[:, None], X_.shape)
Y_ = hilltop(X_, Z_)
SKY = []
for z, a, rz, ra in ((1226, .60, 11, 8), (1286, .52, 13, 10), (1336, .66, 9, 7)):  # the holes the sun falls through, drawn into the hill's net
    i = int(np.argmin(abs(cave.zc - z)))
    SKY.append((cave.ax[i] - math.cos(np.pi * a) * cave.W[i], z, ra + 3.0, rz + 3.0))
X_, Z_ = X_.copy(), Z_.copy()
for cx, cz, ra, rz in SKY:
    e = np.hypot((X_ - cx) / ra, (Z_ - cz) / rz)
    k = (e > .82) & (e < 1.30)
    X_[k], Z_[k] = cx + (X_[k] - cx) / e[k] * 1.02, cz + (Z_[k] - cz) / e[k] * 1.02
Y_ = hilltop(X_, Z_)
v, f = sheet(np.stack([X_, Y_, Z_], -1))
gone = np.zeros(len(v), bool)
for cx, cz, ra, rz in SKY:
    gone |= np.hypot((v[:, 0] - cx) / ra, (v[:, 2] - cz) / rz) < .95
low_ = v[:, 1] < vc.rim(v[:, 0], v[:, 2]) - 1.2
f = [q for q in f if not gone[list(q)].any() and not low_[list(q)].all()]
stone(v, toward(v, f, UP), .0, np.clip(.5 + .5 * noise(v[:, 0], v[:, 2], 12, 5), 0, 1), hard=False, angle=75)
for k, (cx, cz, ra, rz) in enumerate(SKY):  # and a shaft of rock from each down to the vault, with a lip that stands up a little
    n = 22
    w = np.linspace(0, 2 * np.pi, n + 1)
    wob = 1 + .07 * np.sin(3 * w + k) + .05 * np.sin(5 * w + 2 * k)
    P = np.zeros((n + 1, 5, 3))
    for j, s in enumerate((1.34, 1.14, 1.0, .93, .84)):
        x, z = cx + np.cos(w) * ra * s * (wob if j < 4 else 1), cz + np.sin(w) * rz * s * (wob if j < 4 else 1)
        top = hilltop(x, z)
        W_, H_, F_ = (np.interp(z, cave.zc, q) for q in (cave.W, cave.H, cave.flo))
        roof = F_ + H_ * np.sqrt(np.clip(1 - ((x - np.interp(z, cave.zc, cave.ax)) / W_) ** 2, .05, 1)) - 1.2
        y = (top - 1.2, top + .75 + .4 * np.sin(4 * w + k), top + .3, top * .45 + roof * .55, roof)[j]
        P[:, j] = np.stack([x, y, z], -1)
    vv, ff = sheet(P)
    mid = np.array([cx, 0, cz])
    out = []
    for q in ff:
        c_ = vv[list(q)]
        nn = np.cross(c_[1] - c_[0], c_[2] - c_[0])
        want = (mid - c_.mean(0)) * [1, 0, 1]
        want = want / max(np.linalg.norm(want), 1e-6) + [0, 1.2, 0]
        out.append(q if nn @ want > 0 else q[::-1])
    stone(vv, out, .0, np.tile([.7, .8, .6, .45, .35], n + 1), hard=False, angle=40)
for k, (z, u, s, kd, yw) in enumerate(((1187, -9, 1.0, "boulder_a", 20), (1185, 40, 1.5, "boulder_b", 60), (1188, 30, 1.0, "tower", 30), (1378, -14, 1.2, "boulder_a", 0), (1376, 33, 1.5, "boulder_b", 180), (1250, 50, 1.6, "boulder_a", -90), (1310, 48, 1.7, "boulder_b", -60))):  # bedrock comes out at its foot
    x = float(vc.centre(z)) + u
    if min(abs(u - float(q(z))) for q in WAYS) > 8 + 3 * s:
        put_rock(kd, x, rimy(x, z) - 1.2, z, yw, (s * (2.4 if "boul" in kd else 1), s * (2.6 if "boul" in kd else .8), s * (2.4 if "boul" in kd else 1)), hard="boul" in kd)
zz = np.arange(d["z0"], d["z1"] + 1, 4.0)
P = np.zeros((len(zz), 6, 3))
for i, z in enumerate(zz):  # snow and rock below its open side
    y = float(d["y"](z))
    for j, (o, h) in enumerate(((.985, -.25), (1.03, -.75), (1.10, -.30), (1.26, -.62), (1.40, -.85), (1.60, -1.05))):
        x = float(vc.centre(z)) + float(d["u"](z)) - o * d["w"]
        g0 = rimy(x, z)
        top = y - .15
        P[i, j] = [x + .5 * float(noise(z, j * 9.0, 7, 3)), top if j == 0 else g0 + (top - g0) * max(0, 1 + h) - (.8 if j == 5 else 0), z]
v, f = sheet(P)
stone(v, toward(v, f, UP), .0, np.repeat(.4 + .4 * noise(zz, zz * 0, 9, 8), 6), hard=True, angle=40)
