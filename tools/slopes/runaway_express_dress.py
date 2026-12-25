"""Runaway Express: cuttings with trains in them, two timber trestles over the gorge, wagons to ride on, a stone viaduct, a lined tunnel, the station. Run by slope_build.py inside its own names."""
import ast
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
src = (ROOT / "tools/village_sets.py").read_text(encoding="utf-8").replace(") % 5 else 1)", ") % 5 else 0)").replace("[2]], 1)", "[2]], 0)")  # this sheet's second picture is the departure board
if "ICICLE" not in globals():
    ICICLE = (.70, .86, 1.0)
for q in ast.parse(src).body:
    if isinstance(q, (ast.ClassDef, ast.FunctionDef)) and q.name in ("facing", "Masonry", "viaduct", "train"):
        exec(compile(ast.Module([q], []), "village_sets.py", "exec"))
SR = vc.S
g_ = np.random.default_rng(23)
STEEL, RUST, WOOD, REDL, GRN = (.42, .43, .47), (.50, .27, .18), (.78, .70, .62), (1.0, .10, .06), (.1, 1.0, .35)
deck = {d["id"]: d for d in SR.DECKS}
TRAIN = train()
LONG = 66.0


def rails(g, a, b, up=(0, 1, 0), gauge=.72, sleepers=True, step=1.1):
    """Two rails on their sleepers, from a to b."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = (b - a) / np.linalg.norm(b - a)
    s = np.cross([0, 1.0, 0], t)
    s = s / np.linalg.norm(s)
    for q in (-1, 1):
        g.beam(a + s * q * gauge + [0, .16, 0], b + s * q * gauge + [0, .16, 0], .09, .16, "steel", (.62, .60, .60), bevel=0)
    if sleepers:
        for k in np.arange(.6, np.linalg.norm(b - a), step):
            c = a + t * k
            g.beam(c - s * 1.3 + [0, .02, 0], c + s * 1.3 + [0, .02, 0], .26, .16, "beam", (.55, .46, .40), bevel=0)


def portal(g, w, c, out, half=2.9, high=5.6, wide=None, deep=10.0, top=2.0):
    """A stone tunnel mouth in a wall of rock; it looks along `out`, c is the middle of the track."""
    out = np.asarray(out, float) / np.linalg.norm(out)
    A = np.cross([0, 1.0, 0], out)
    m = Masonry(g, c, A, out)
    wide = wide or half + 2.4
    sp = high - half
    m.wall(-wide, wide, -1, math.ceil(high + top), 0, 1, ((0, half, sp),), tint=(1.03, 1.0, .98))
    m.barrel(0, half, sp, -deep, 0, 14, foot=lambda _: -.6, tint=(.16, .16, .18), ring=.8, out=.2)
    turn_to(g, [m.P(-half, -1, -deep + .3), m.P(half, -1, -deep + .3), m.P(half, high, -deep + .3), m.P(-half, high, -deep + .3)], out, "steel", (.01, .01, .012))
    g.beam(m.P(-wide - .3, math.ceil(high + top) + .2, .1), m.P(wide + .3, math.ceil(high + top) + .2, .1), .8, .6, "stone", (1.12, 1.1, 1.05), bevel=0)
    g.soft_slab(m.P(0, math.ceil(high + top) + .4, -1.4), (2 * wide + .8, .9, 3.8), np.stack([A, [0, 1.0, 0], out], 1), (6, 3), .3, seed=int(c[2]))
    for q in (-1, 1):  # a lamp on each side
        p = m.P(q * (half + 1.0), 3.4, .25)
        shine(g, [p + A * a + [0, b, 0] for a, b in ((-.2, -.3), (.2, -.3), (.2, .3), (-.2, .3))], out)


def signal(z, u, go=False, h=4.6):
    """A signal mast with its two round lamps."""
    p = X3(z, u)
    g = props[chunk(z)]
    g.tube([p - [0, .6, 0], p + [0, h, 0]], .10, 6, "steel", (.85, .85, .85))
    g.box(p + [0, h - .6, -.05], (.62, 1.5, .16), "steel", (.04, .04, .05), None, 0)
    for y, t, on in ((.0, REDL, not go), (-.7, GRN, go)):
        c = p + [0, h - .3 + y, -.15]
        a = np.linspace(0, 2 * np.pi, 9)[:-1]
        q = [c + [math.cos(k) * .2, math.sin(k) * .2, 0] for k in a]
        if on:
            for i in range(0, 6, 2):
                shine(g, [q[0], q[i + 1], q[i + 2], q[(i + 3) % 8]], (0, 0, -1), t)
        else:
            turn_to(g, q, (0, 0, -1), "steel", (.12, .12, .13))
    g.soft_slab(p + [0, h + .2, -.05], (.8, .22, .4), None, (2, 2), .06, seed=int(z))
    busy.append((p[0], p[2], 1.5))


def cutting(c, tracks, name, speed=21.0, depth=4.9):
    """A railway cutting right across the way: walls of stone, a tunnel at both ends, and trains that run through it all the time."""
    near, far = walk(c, 60)
    near, far = np.array(near), np.array(far)
    zm, x0 = float(np.median((near[:, 2] + far[:, 2]) / 2)), float(vc.centre(c["z"]))
    mid = np.abs(near[:, 0] - x0) < 26
    y = float(far[mid, 1].min()) - depth  # rails: the train's roof stays a metre under the lower edge
    i = chunk(zm)
    g, w = props[i], walls[i]
    e = float(min(near[:, 0].max() - x0, x0 - near[:, 0].min())) - 5.0  # where the tunnels begin
    for line, other, s in ((near, far, 1), (far, near, -1)):
        for a, b in zip(line[:-1], line[1:]):
            if np.linalg.norm((b - a)[[0, 2]]) > 9:
                continue
            la, lb = a + [0, .05, 0], b + [0, .05, 0]
            n = max(1, int(math.ceil((max(la[1], lb[1]) - y) / 2.0)))
            for k in range(n):
                ta, tb = k / n, (k + 1) / n
                q = [a * [1, 0, 1] + [0, la[1] + (y - .4 - la[1]) * tb, s * .5 * tb], b * [1, 0, 1] + [0, lb[1] + (y - .4 - lb[1]) * tb, s * .5 * tb],
                     b * [1, 0, 1] + [0, lb[1] + (y - .4 - lb[1]) * ta, s * .5 * ta], a * [1, 0, 1] + [0, la[1] + (y - .4 - la[1]) * ta, s * .5 * ta]]
                turn_to(g, q, (0, 0, s), "stone", (.92 - .1 * (k % 2), .90 - .1 * (k % 2), .90), q[1] - q[0])
            g.beam(la + [0, .02, s * .05], lb + [0, .02, s * .05], .7, .45, "stone", (1.1, 1.08, 1.04), bevel=0)
    half = float(np.median(far[:, 2] - near[:, 2])) / 2
    turn_to(g, [[x0 - e - 8, y, zm - half - 1], [x0 + e + 8, y, zm - half - 1], [x0 + e + 8, y, zm + half + 1], [x0 - e - 8, y, zm + half + 1]], (0, 1, 0), "snow", (.80, .83, .90))
    for k, (dz, way) in enumerate(tracks):
        z = zm + dz
        rails(g, [x0 - e, y + .02, z], [x0 + e, y + .02, z], step=1.4)
        for q in (-1, 1):
            portal(g, w, np.array([x0 + q * e, y, z]), (-q, 0, 0), wide=4.4 if len(tracks) == 1 else abs(dz) if False else 4.3, top=1 + max(0, math.ceil(float(vc.rim(x0 + q * (e + 1), z)) - y - 6)))
        gap = 16.0 + 14 * k
        runs(f"{name}{k}", TRAIN, [x0, y + .30, z], 0 if way > 0 else 180, -e - 1.5, e + 1.5, LONG, round((2 * e + 3 + LONG + gap) / speed, 2), gap)
    for q in (-1, 1):  # what is left of the hole beside the tunnel mouths is closed by rough stone
        for s, line in ((-1, near), (1, far)):
            top = float(vc.rim(x0 + q * (e + 1), zm)) + .4
            z_in, z_out = zm + s * (abs(tracks[0][0]) + 4.0), zm + s * (half + 1.2)
            if (z_out - z_in) * s > .2:
                turn_to(g, [[x0 + q * e, y - .5, z_in], [x0 + q * e, y - .5, z_out], [x0 + q * e, top, z_out], [x0 + q * e, top, z_in]], (-q, 0, 0), "stone", (.8, .8, .82))
    zl = c["z"]
    for u in (-40, -21, 21, 40):
        signal(zl - 3.0, u, go=u in (-21, 21), h=4.2)


cutting(vc.CRACKS[0], ((0, 1),), "Goods")
cutting(vc.CRACKS[1], ((-4.4, 1), (4.4, -1)), "Double")
cutting(vc.CRACKS[3], ((-4.6, -1), (4.6, 1)), "Express", speed=27.0)

# ---- the gorge and its two bridges -----------------------------------------------------------
gorge = vc.CRACKS[2]
abyss(gorge, .15, 62, seed=81, step=3.2)


def trestle(path, w, step=13.0, foot=46.0, tint=WOOD, lay=True):
    """A timber trestle: leaning legs, cross braces, a deck of beams. path(z) is the middle of its road, w half its width."""
    z0, z1 = gorge["z0"] + 2, gorge["z1"] - 2
    n = int(round((z1 - z0) / step))
    zz = np.linspace(z0, z1, n + 1)
    for k, z in enumerate(zz):
        p = path(z)
        g = props[chunk(z)]
        m = abs(z - (z0 + z1) / 2) / ((z1 - z0) / 2)
        d = foot * max(.12, 1 - m ** 3)
        s0, s1 = w * .82, w * .82 + d * .11
        for q in (-1, 1):
            g.beam(p + [q * s0, 0, 0], p + [q * s1, -d, 0], .5, .5, "beam", tint, bevel=0)
            if w > 4:
                g.beam(p + [q * s0 * .36, 0, 0], p + [q * s1 * .36, -d, 0], .42, .42, "beam", tint, bevel=0)
        lv = np.arange(0, d + .1, 8.0)
        for y0, y1 in zip(lv[:-1], lv[1:]):
            a0, a1 = w * .82 + y0 * .11, w * .82 + y1 * .11
            g.beam(p + [-a0, -y0, 0], p + [a1, -y1, 0], .2, .3, "beam", tuple(np.array(tint) * .85), bevel=0)
            g.beam(p + [a0, -y0, 0], p + [-a1, -y1, 0], .2, .3, "beam", tuple(np.array(tint) * .85), bevel=0)
            g.beam(p + [-a1 - .4, -y1, 0], p + [a1 + .4, -y1, 0], .4, .4, "beam", tint, bevel=0)
            if k < n and y0 % 16 == 0:
                r = path(zz[k + 1])
                for q in (-1, 1):
                    g.beam(p + [q * a1, -y1, 0], r + [q * a1, -y1 + (0 if y1 < 9 else 0), 0], .26, .34, "beam", tuple(np.array(tint) * .9), bevel=0)
        g.beam(p + [-w - .5, -.25, 0], p + [w + .5, -.25, 0], .6, .6, "beam", tint, bevel=0)
        if k < n:
            r = path(zz[k + 1])
            for q in (-1, 1):  # the long beams with their struts
                g.beam(p + [q * w * .84, -.55, 0], r + [q * w * .84, -.55, 0], .5, .8, "beam", tint, bevel=0)
                for a, b in ((p, r), (r, p)):
                    g.beam(a + [q * w * .85, -5.0, 0], a + (b - a) * .42 + [q * w * .84, -.8, 0], .26, .32, "beam", tuple(np.array(tint) * .9), bevel=0)
    return zz


v = deck["viaduct"]
slab(v, .5, strip="snow", side="beam", under="beam", edge=(.8, .74, .68))
vy = lambda z: np.array([float(vc.centre(z)) + float(v["u"](z)), float(v["y"](z)) - .55, z])
trestle(vy, v["w"])
for z in np.arange(v["z0"] + 6, v["z1"] - 4, 5.2):  # its railing, half drifted in
    g, b = props[chunk(z)], min(z + 5.2, v["z1"] - 4)
    for q in (-1, 1):
        e = lambda s, h: vy(s) + [q * (v["w"] + .1), h + .55, 0]
        g.beam(e(z, .4), e(z, 2.75), .22, .22, "beam", WOOD, bevel=0)
        g.beam(e(z, 2.6), e(b, 2.6), .16, .24, "beam", WOOD, bevel=0)
        turn_to(walls[chunk(z)], [e(z, 1.0), e(b, 1.0), e(b, 3.6), e(z, 3.6)], (-q, 0, 0), "stone")
for q in (-1, 1):  # old rails still show between the drifts
    for a in np.arange(v["z0"] + 14, v["z1"] - 20, 34):
        props[chunk(a)].beam(vy(a) + [q * .72, .60, 0], vy(a + 17) + [q * .72, .60, 0], .09, .16, "steel", RUST, bevel=0)

TU = 12.0
zz = np.arange(gorge["z0"], gorge["z1"], .5)
free = [z for z in zz if all(float(vc.pit(float(vc.centre(z)) + TU + q, z)) > 1.5 for q in (-3.4, 0, 3.4))]
z0, z1 = free[0] + .6, free[-1] - .6
a0, a1 = float(vc.rim(float(vc.centre(z0)) + TU, z0)) - 4.8, float(vc.rim(float(vc.centre(z1)) + TU, z1)) - 4.8
tx = lambda z: float(np.interp(z, (z0, z1), (float(vc.centre(z0)) + TU, float(vc.centre(z1)) + TU)))
ty = lambda z: np.array([tx(z), float(np.interp(z, (z0, z1), (a0, a1))), z])
trestle(lambda z: ty(z) - [0, .3, 0], 2.6, foot=42, tint=(.70, .62, .56))
for a in np.arange(z0, z1, 24.0):
    b = min(a + 24, z1)
    g = props[chunk(a)]
    rails(g, ty(a), ty(b), step=1.3)
    turn_to(g, [ty(a) + [-1.7, -.12, 0], ty(b) + [-1.7, -.12, 0], ty(b) + [1.7, -.12, 0], ty(a) + [1.7, -.12, 0]], (0, 1, 0), "beam", (.6, .52, .46))
A, Z = ty(z0), ty(z1)
flat = np.linalg.norm((Z - A)[[0, 2]])
pitch, run_ = math.degrees(math.atan2(A[1] - Z[1], flat)), float(np.linalg.norm(Z - A))
for c, s, top in ((A, 1, 1), (Z, -1, 1)):
    portal(props[chunk(c[2])], walls[chunk(c[2])], c - [0, .2, 0], np.array([Z[0] - A[0], 0, Z[2] - A[2]]) * s, wide=4.6, top=top, deep=9)
runs("Racer", TRAIN, A + [0, .28, 0], math.degrees(math.atan2(-(Z[2] - A[2]), Z[0] - A[0])), -1.5, run_ + 1.5, LONG, round((run_ + LONG + 45) / 27.0, 2), 42, pitch)


# ---- wagons to ride on ---------------------------------------------------------------------
def wagons(d, tint, seed=0):
    """Two rows of goods wagons stand side by side in the snow, their roofs one drifted road."""
    slab(d, .35, strip="snow", side="snow")
    r = np.random.default_rng(seed)
    z0, z1 = d["z0"] + 5, d["z1"] - .3
    n = max(2, int(round((z1 - z0) / 11.5)))
    e = lambda z, q, y: np.array([float(vc.centre(z)) + float(d["u"](z)) + q, float(d["y"](z)) + y, z])
    for k in range(n):
        a, b = z0 + (z1 - z0) * k / n + .35, z0 + (z1 - z0) * (k + 1) / n - .35
        for row in (-1, 1):
            t = np.array(tint[int(r.integers(0, len(tint)))]) * r.uniform(.85, 1.1)
            i = chunk((a + b) / 2)
            g, w = props[i], walls[i]
            qi, qo = row * .15, row * (d["w"] - .1)
            for q, s in ((qo, row), (qi, -row)):
                f = [e(a, q, -3.0), e(b, q, -3.0), e(b, q, -.3), e(a, q, -.3)]
                turn_to(g, f, (s, 0, 0), "planks", t, f[3] - f[0])
                if s == row:
                    turn_to(w, f, (s, 0, 0), "stone")
                    for z in np.linspace(a, b, 7):  # steel ribs, a sliding door between them
                        g.beam(e(z, q + s * .05, -3.0), e(z, q + s * .05, -.3), .12, .14, "steel", tuple(t * .55), bevel=0)
                    m = (a + b) / 2
                    c = [e(m - 1.3, q + s * .12, -2.9), e(m + 1.3, q + s * .12, -2.9), e(m + 1.3, q + s * .12, -.5), e(m - 1.3, q + s * .12, -.5)]
                    turn_to(g, c, (s, 0, 0), "planks", t * .72, c[1] - c[0])
                    g.beam(c[2] + [s * .05, .12, 1.2], c[3] + [s * .05, .12, 0], .08, .1, "steel", STEEL, bevel=0)
                    g.beam((c[0] + c[3]) / 2 + [s * .08, .2, .3], (c[0] + c[3]) / 2 + [s * .08, -.3, .3], .06, .06, "steel", STEEL, bevel=0)
            for z, s in ((a, -1), (b, 1)):
                f = [e(z, qi, -3.0), e(z, qo, -3.0), e(z, qo, -.3), e(z, qi, -.3)]
                turn_to(g, f, (0, 0, s), "planks", t * .9, f[3] - f[0])
                turn_to(w, f, (0, 0, s), "stone")
                for q in (.3, .7):  # buffers
                    p = e(z, qi + (qo - qi) * q, -2.75)
                    g.tube([p, p + [0, 0, s * .32]], .17, 7, "steel", STEEL)
            c = (qi + qo) / 2
            if gy(e(b, c, 0)[0], b) < e(b, c, -3.2)[1]:  # what stands free shows its frame and wheels
                g.beam(e(a, c, -3.1), e(b, c, -3.1), 1.9, .3, "steel", (.12, .12, .13), bevel=0)
                for z in (a + 1.5, a + 3.1, b - 3.1, b - 1.5):
                    p = e(z, c, -3.65)
                    for q in (-.75, .75):
                        g.tube([p + [q - .06, 0, 0], p + [q + .06, 0, 0]], .46, 12, "steel", (.20, .17, .16))
                    g.beam(p - [.8, 0, 0], p + [.8, 0, 0], .12, .12, "steel", STEEL, bevel=0)
    for q in np.linspace(-.8, .8, 5):  # the last roof's edge is lit
        p = e(z1 + .32, q * d["w"], -.18)
        shine(props[chunk(z1)], [p + [-.3, -.12, .02], p + [.3, -.12, .02], p + [.3, .12, .02], p + [-.3, .12, .02]], (0, 0, 1), REDL)
    for z in np.arange(d["z0"], d["z1"] + 6, 7):
        busy.append((*e(z, 0, 0)[[0, 2]], d["w"] + 4))


PAINT = ((.62, .18, .13), (.44, .26, .17), (.24, .33, .42), (.30, .36, .24), (.68, .46, .18))
for k, n in enumerate(("wagon_a", "wagon_b", "wagon_c", "wagon_d", "wagon_e")):
    wagons(deck[n], PAINT, 31 + k)


def tipped(z, u, yaw, roll, tint):
    """A wagon that has come off the rails."""
    p = X3(z, u, .4)
    R = rot_y(yaw) @ np.array([[math.cos(math.radians(roll)), -math.sin(math.radians(roll)), 0], [math.sin(math.radians(roll)), math.cos(math.radians(roll)), 0], [0, 0, 1.0]])
    i = chunk(z)
    g = props[i]
    P = lambda *q: p + R @ np.array(q, float)
    for s in (-1, 1):
        for f, o in (([P(s * 1.5, 0, -5.6), P(s * 1.5, 0, 5.6), P(s * 1.5, 2.8, 5.6), P(s * 1.5, 2.8, -5.6)], R[:, 0] * s), ([P(-1.5, 0, s * 5.6), P(1.5, 0, s * 5.6), P(1.5, 2.8, s * 5.6), P(-1.5, 2.8, s * 5.6)], R[:, 2] * s)):
            turn_to(g, f, o, "planks", tint, f[3] - f[0])
        for a in np.linspace(-5.6, 5.6, 8):
            g.beam(P(s * 1.55, 0, a), P(s * 1.55, 2.8, a), .12, .12, "steel", tuple(np.array(tint) * .55), bevel=0)
        for a in (-4.2, -2.6, 2.6, 4.2):
            g.tube([P(s * .7, -.45, a), P(s * .82, -.45, a)], .46, 12, "steel", (.22, .18, .16))
    turn_to(g, [P(-1.7, 2.85, -5.8), P(1.7, 2.85, -5.8), P(1.7, 2.85, 5.8), P(-1.7, 2.85, 5.8)], R[:, 1], "steel", STEEL)
    turn_to(g, [P(-1.5, 0, -5.6), P(1.5, 0, -5.6), P(1.5, 0, 5.6), P(-1.5, 0, 5.6)], -R[:, 1], "steel", (.12, .12, .13))
    walls[i].box(P(0, 1.4, 0), (3.0, 2.8, 11.2), "stone", (1, 1, 1), R, 0)
    g.soft_slab(P(-1.0 * np.sign(roll), 2.7, 0) + [0, .1, 0], (2.4, .5, 9), rot_y(yaw), (3, 5), .3, seed=int(z))
    busy.append((p[0], p[2], 8))


for z, u, yaw, roll, k in ((416, -37, 24, 38, 0), (524, 34, -30, -52, 2), (566, 20, 70, 16, 4), (1150, -38, 14, 30, 3), (1312, -36, 40, -44, 1), (1340, 30, -20, 58, 0), (1610, -36, 60, 26, 2)):
    tipped(z, u, yaw, roll, PAINT[k])

# ---- the tunnel, and the viaduct high over the way ---------------------------------------------
road = {r["id"]: r for r in SR.roads}
tube_hall(road["tunnel"], 1142, 1296, 9.8, 8.8, lining="stone", low=(.80, .78, .78), high=(.58, .57, .60), ribs=(.40, .26, .18), mouth="stone", sign=False)
viaduct(334.0, 31.0, 24.0, -48.0, 40.0)
m = MOVERS[-1]
MOVING[m["name"]] = TRAIN
m.update(travel=round(m["hi"] - m["lo"] + LONG + 14, 2), period=11.0)

# ---- along the line -------------------------------------------------------------------------
last = None
for z in np.arange(250, 1750, 38.0):  # telegraph poles on the left shoulder
    if 590 < z < 640 or 840 < z < 1060 or 1442 < z < 1490:
        last = None
        continue
    u = -float(vc.floor_w(z)) - 5
    p, g = X3(z, u), props[chunk(z)]
    q = p + [g_.uniform(-.3, .3), 7.4, g_.uniform(-.3, .3)]
    g.tube([p - [0, 1, 0], q], .13, 6, "beam", (.62, .52, .44))
    arms = []
    for y in (0, -.8):
        g.beam(q + [-1.1, y - .4, 0], q + [1.1, y - .4, 0], .12, .14, "beam", (.62, .52, .44), bevel=0)
        for s in (-1, 1):
            arms.append(q + [s * 1.0, y - .22, 0])
            g.box(arms[-1], (.1, .2, .1), "steel", WHT, None, 0)
    if last:
        for a, b in zip(last, arms):
            t = np.linspace(0, 1, 7)[:, None]
            g.tube(a + (b - a) * t - [0, 1, 0] * (4 * t * (1 - t) * 1.3), .022, 3, "steel", DRK, cap=False)
    last = arms
    busy.append((p[0], p[2], 2.0))


def water_tower(z, u):
    p, g = X3(z, u, -.6), props[chunk(z)]
    for q in range(6):
        a = q * math.pi / 3
        g.beam(p + [2.6 * math.cos(a), 0, 2.6 * math.sin(a)], p + [2.1 * math.cos(a), 7.4, 2.1 * math.sin(a)], .3, .3, "beam", WOOD, bevel=0)
        b = a + math.pi / 3
        g.beam(p + [2.5 * math.cos(a), 1.4, 2.5 * math.sin(a)], p + [2.2 * math.cos(b), 6.2, 2.2 * math.sin(b)], .12, .16, "beam", WOOD, bevel=0)
    g.lathe([(2.9, 7.4), (3.0, 7.6), (3.0, 11.6), (2.9, 11.7)], p, 16, "planks", (.70, .42, .30))
    for y in (8.2, 9.6, 11.0):
        g.lathe([(3.04, y), (3.1, y + .06), (3.04, y + .14)], p, 16, "steel", DRK)
    g.lathe([(3.4, 11.6), (3.2, 12.2), (1.6, 13.4), (0, 14.0)], p, 16, "snow", WHT)
    g.tube([p + [-2.8, 8.0, 0], p + [-4.6, 7.6, 0], p + [-5.0, 5.4, 0]], .22, 8, "steel", DRK)
    walls[chunk(z)].box(p + [0, 6, 0], (5, 12, 5), "stone", (1, 1, 1), None, 0)
    busy.append((p[0], p[2], 5))


water_tower(500, -4 + 40)
water_tower(1100, -36)
water_tower(1550, 38)
for z, u, go in ((342, -10, 1), (350, 12, 0), (512, -14, 1), (1086, -8, 0), (1120, 34, 1), (1380, 24, 1), (1530, -24, 0), (1670, 24, 1)):
    signal(z, u, bool(go))
for z in np.arange(1520, 1750, 23):  # snow fences lead to the station
    for s in (-1, 1):
        u, g = s * (float(vc.floor_w(z)) - 6), props[chunk(z)]
        for k in range(5):
            p = X3(z + k * 1.8, u + g_.uniform(-.1, .1))
            g.beam(p - [0, .5, 0], p + [0, 1.5, 0], .12, .3, "beam", (.8, .5, .36), bevel=0)
        g.beam(X3(z - .4, u, 1.1), X3(z + 7.6, u, 1.1), .08, .16, "beam", (.8, .5, .36), bevel=0)

# ---- the station: riders finish under its great roof ------------------------------------------------
F = vc.FINISH
x0, zs, ze, HW = float(vc.centre(F + 40)), F + 26, F + 84, 30.0
base = lambda z: gy(x0, z)
rib = lambda z, t: np.array([x0 - math.cos(t) * HW, base(F + 40) + 2.2 + math.sin(t) * 17.0, z])
th = np.linspace(0, np.pi, 17)
zr = np.linspace(zs, ze, 7)
for i, z in enumerate(zr):
    g = props[chunk(z)]
    for a, b in zip(th[:-1], th[1:]):
        g.beam(rib(z, a), rib(z, b), .5, .8, "steel", (.16, .34, .30), up=(0, 0, 1), bevel=0)
        if i < len(zr) - 1:
            q = [rib(z, a), rib(zr[i + 1], a), rib(zr[i + 1], b), rib(z, b)]
            mid = np.mean(q, 0)
            o = mid - [x0, base(F + 40) + 2, mid[2]]
            k = list(th).index(a)
            if k in (5, 6, 9, 10):  # bands of glass
                turn_to(g, q, -o, "steel", (.30, .44, .52)), turn_to(g, q, o, "steel", (.44, .58, .66))
            else:
                turn_to(g, q, -o, "planks", (.62, .50, .42), q[1] - q[0]), turn_to(g, q, o, "snow")
    for s in (-1, 1):
        p = np.array([x0 + s * HW, base(z) - 1, z])
        g.beam(p, p + [0, base(F + 40) + 3.4 - p[1], 0], 1.0, 1.0, "stone", (1, .98, .96), bevel=0)
        walls[chunk(z)].box(p + [0, 4, 0], (1.4, 9, 1.4), "stone", (1, 1, 1), None, 0)
        h = rib(z, .22 if s < 0 else np.pi - .22) - [0, 1.2, 0]
        g.tube([h + [0, 1.2, 0], h], .05, 4, "steel", DRK, cap=False)
        g.lathe([(.5, 0), (.34, .3), (.05, .42)], h, 9, "steel", (.16, .34, .30))
        shine(g, [h + [-.34, .02, -.34], h + [.34, .02, -.34], h + [.34, .02, .34], h + [-.34, .02, .34]], (0, -1, 0))
        LAMPS.append([*h.round(2).tolist(), 14, 22, 2])
# its front: a fan of steel and glass, the clock and the departure board
g, z = props[chunk(zs)], zs - .1
c = rib(z, np.pi / 2) - [0, 8.2, 0]
for a in th[2:-2:2]:
    g.beam(c + (rib(z, a) - c) * .34, rib(z, a), .26, .3, "steel", (.16, .34, .30), up=(0, 0, 1), bevel=0)
r = np.linspace(0, 2 * np.pi, 25)
ring = lambda a, k: c + [math.cos(a) * k, math.sin(a) * k, 0]
for a, b in zip(r[:-1], r[1:]):
    g.beam(ring(a, 3.1), ring(b, 3.1), .5, .5, "steel", YEL, up=(0, 0, 1), bevel=0)
    for s in (-1, 1):
        shine(g, [c + [0, 0, s * .1], ring(a, 3.0) + [0, 0, s * .1], ring((a + b) / 2, 3.0) + [0, 0, s * .1], ring(b, 3.0) + [0, 0, s * .1]], (0, 0, s), (1, .95, .86))
for a in np.arange(12) * np.pi / 6:
    g.beam(ring(a, 2.35) - [0, 0, .2], ring(a, 2.8) - [0, 0, .2], .16, .08, "steel", (.05, .05, .06), up=(0, 0, 1), bevel=0)
for a, k in ((np.pi / 2 - .52, 1.5), (np.pi / 2 - 2.6, 2.3)):
    g.beam(c - [0, 0, .24], ring(a, k) - [0, 0, .24], .2, .08, "steel", (.05, .05, .06), up=(0, 0, 1), bevel=0)
o = np.array([x0 + 13, base(zs) + 6.4, zs + 14])
g = props[chunk(zs + 14)]
g.box(o, (7.4, 7.4, .5), "steel", (.05, .05, .06), None, 0)
show(g, [o + p for p in ((-3.4, -3.4, -.3), (3.4, -3.4, -.3), (3.4, 3.4, -.3), (-3.4, 3.4, -.3))], (0, 0, -1), 1)
for q in (-2.6, 2.6):
    g.tube([o + [q, 3.7, 0], o + [q, 11.5, 0]], .07, 4, "steel", DRK, cap=False)
for s in (-1, 1):  # platforms, and a train that waits at one of them
    for a in np.arange(zs + 2, ze, 12.0):
        b = min(a + 12, ze)
        g, y = props[chunk(a)], base((a + b) / 2)
        g.box([x0 + s * 21.5, y + .1, (a + b) / 2], (6.0, 1.9, b - a), "stone", (1, .98, .95), None, 0)
        walls[chunk(a)].box([x0 + s * 21.5, y + .1, (a + b) / 2], (6.0, 1.9, b - a), "stone", (1, 1, 1), None, 0)
        g.beam([x0 + s * 18.7, y + 1.08, a], [x0 + s * 18.7, y + 1.08, b], .4, .04, "steel", YEL, bevel=0)
        p = np.array([x0 + s * 22, y + 1.05, a + 6])  # a bench
        for h, d_, t in ((.45, 0, 0), (.75, .24 * s, 1), (.98, .28 * s, 1)):
            g.box(p + [d_, h, 0], (.44 if not t else .06, .06 if not t else .17, 2.0), "planks", (.62, .30, .18), None, 0)
        for q in (-.8, .8):
            g.box(p + [0, .22, q], (.4, .44, .07), "steel", DRK, None, 0)


runs("Waiting", TRAIN, [x0 - 14.6, base(F + 60) + .1, ze - 3], -90, 0, .01, .01, 5000, 0)
for z in np.arange(zs, ze + 1, 8):
    for u in (-30, -15, 0, 15, 30):
        busy.append((x0 + u, z, 9))


def ground_colour(x, z, u, col, ice):
    """Soot lies along the lines."""
    k = np.zeros_like(np.asarray(z, float))
    for a in (215, 606, 1464):
        k = np.maximum(k, np.exp(-((z - a) / 14) ** 2))
    k = np.clip(k * (.45 + noise(x, z, 7, 80) * .6), 0, 1)
    return col * (1 - .20 * k[..., None]) + np.array([.42, .40, .40]) * .20 * k[..., None]


done()
