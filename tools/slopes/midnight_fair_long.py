# The long country of Midnight Fair, z 1460 to 5460: run by midnight_fair_dress.py inside its own names, after the flume and before the big top.
# The Stampede, the Pinball Table, the Tin Ducks, the Puppet Stage, the Tunnel of Love, the House of Cards, the Claw, the Popcorn Slide, the Mirror Maze, the Great Cannon.
from midnight_fair_giants import *  # noqa

BIG, MISSED = [(1849, 4, 9), (3637, 4, 9), (5197, 3, 9)], []  # the first three: rings and triggers of the acts C, D and E (tools/act_fair.py)
#  # what stands on the run down here (z, u, radius); what found no place
rl = np.random.default_rng(28); deg = math.degrees
YAW_IN = lambda u, a=55: -a if u < 0 else a  # turned so that its front looks up the hill and in to the run
fl = lambda z: float(vc.floor_w(z))


def near_other(z, u, r, gap=1.5):
    x = cx(z) + u; return any((x - bx) ** 2 + (z - bz) ** 2 < (r + br + gap) ** 2 for bx, bz, br in busy) or any(math.hypot(z - a, u - b) < r + c + gap for a, b, c in BIG)


def seek(z, u, r, room=3.5, reach=14, gap=1.5, name="?"):
    """The free place nearest to (z, u) for something of radius r that no way comes closer to than room."""
    best = None
    for dz in np.arange(-reach, reach + .1, 2.0):
        for du in np.arange(-reach * .6, reach * .6 + .1, 1.5):
            c = math.hypot(dz, du * 1.4)
            if (best is None or c < best[0]) and not on_way(z + dz, u + du, r, room) and not near_other(z + dz, u + du, r, gap): best = (c, z + dz, u + du)
    if best is None: MISSED.append((name, int(z), int(u))); return None
    BIG.append((best[1], best[2], r)); return best[1], best[2]


def lean_wall(z0, u0, z1, u1, h=5.0, side=1):
    """A solid that turns a rider aside: from (z0, u0) down to (z1, u1), leaning away from the run. side: +1 the run lies to its left."""
    n = max(2, int(math.hypot(z1 - z0, u1 - u0) / 8)); q = [(z0 + (z1 - z0) * t, u0 + (u1 - u0) * t) for t in lin(0, 1, n + 1)]
    for (za, ua), (zb, ub) in zip(q[:-1], q[1:]):
        a, b = P0(za, ua, -.8), P0(zb, ub, -.8); a1, b1 = P0(za, ua + side * h * .30, h), P0(zb, ub + side * h * .30, h); f = [a, b, b1, a1]; N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(min(za, zb)).poly(f if N_[0] * side < 0 else f[::-1], "stone")


def run_board(z0, u0, z1, u1):
    """Where a board laid from (z0, u0) to (z1, u1) stands: its middle, the turn that lays its x along it, its length and the height of the snow under it."""
    a, b = np.array([cx(z0) + u0, 0, z0]), np.array([cx(z1) + u1, 0, z1]); m = (a + b) / 2; L = np.linalg.norm(b - a); d = (b - a) / L; R = np.column_stack([d, [0, 1, 0], np.cross(d, [0, 1, 0])]); return m, R, L, lambda x: gy(*(m + d * x)[[0, 2]])


def tunnel(path, hw, hh, strip="night", tint=(1.5, 1.45, 1.9), step=4.4, thick=2.0, shell_=True, fold=True, kind="b", arch=.72):
    """A way under the snow: a vault inside, a hump of snow over it. Returns its rings."""
    z = lin(path[0][0], path[-1][0], max(3, int((path[-1][0] - path[0][0]) / step) + 1)); u = np.interp(z, [q[0] for q in path], [q[1] for q in path]); y = np.array([gy(cx(a) + b, a) for a, b in zip(z, u)]); n = len(z) - 1
    A = lambda a, h, m=13: [(a * math.cos(t), h * abs(math.sin(t)) ** arch) for t in np.radians(lin(0, 180, m))]
    inn = np.array([[[cx(a) + b + x, c - .9 + yy, a] for x, yy in A(hw, hh)] for a, b, c in zip(z, u, y)]); out = np.array([[[cx(a) + b + x, c - .9 + yy, a] for x, yy in A(hw + thick + .4 * math.sin(a * .21), hh + thick * .7 + .4 * math.sin(a * .13 + 1))] for a, b, c in zip(z, u, y)])
    for e in (0, -1): out[:, e, 1] = [min(p[1], gy(p[0], p[2]) - 1) for p in out[:, e]]
    leant = out.copy(); leant[:, 0, 0] += 2.4; leant[:, -1, 0] -= 2.4
    for e in (0, -1): leant[:, e, 1] = [gy(p[0], p[2]) - .4 for p in leant[:, e]]
    for i in range(0, n, 7):
        j = min(i + 7, n); g = K(z[(i + j) // 2], kind)
        with g.only(NEAR | MID | FAR): g.skin(inn[i:j + 1].transpose(1, 0, 2), strip, tint, u=(np.arange(j - i + 1) + i) * step / 4, flip=False, fold=fold)
        if shell_: K(z[(i + j) // 2], "s").skin(out[i:j + 1].transpose(1, 0, 2), "snow", flip=True)
    for i in range(n):
        for k in range(0, 12, 2):
            f = [inn[i][k], inn[i][k + 2], inn[i + 1][k + 2], inn[i + 1][k]]; c = np.mean(f, 0); N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(z[i]).poly(f if N_ @ (np.array([cx(z[i]) + u[i], y[i] + 3, z[i]]) - c) > 0 else f[::-1], "stone")
            if shell_: f = [leant[i][k], leant[i][k + 2], leant[i + 1][k + 2], leant[i + 1][k]]; c = np.mean(f, 0); N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(z[i]).poly(f if N_ @ (c - np.array([cx(z[i]) + u[i], y[i], z[i]])) > 0 else f[::-1], "stone")
        busy.append((cx(z[i]) + u[i], z[i], hw + thick + 2))
    if shell_:  # its two mouths: a ring from the vault to the hump
        for e, fl_ in ((0, False), (-1, True)): K(z[e], "b").skin([inn[e], inn[e] * .5 + out[e] * .5, out[e]], "carve", u=lin(0, 5, 13), flip=fl_, both=True)
    return z, u, y, inn, out


def strew(z0, z1, step, make, r=1.1, room=2.0, solid=True, yaw=None):
    """Small things close beside the ways, now left, now right: they show how fast one goes. Never on a way, never where a jump lands."""
    n = 0
    for k, z in enumerate(np.arange(z0, z1, step)):
        w = WAYS[k % 3]; u = float(w(z)) + (1 if (k // 3 + k) % 2 else -1) * rl.uniform(r + room + 1.2, r + room + 5.0)
        if abs(u) > fl(z) + 2 or on_way(z, u, r, room) or near_other(z, u, r, .4) or (abs(u) < 26 and any(q["z"] - 1 < z < q["z"] + 46 for q in SR.STEPS)): continue
        with K(z).at(P0(z, u), rl.uniform(-28, 28) if yaw is None else yaw, (rl.uniform(-3, 9), rl.uniform(-6, 6))) as g: make(g, k)
        drift(K(z), 2.6 * r, 1.7 * r, .42, k, P0(z - .9 * r, u, -.05))
        BIG.append((z, u, r)); n += 1
        if solid: solid_drum(z, u, r, 2.0)
    say("strewn", make.__name__, n)


def glow(z, u, col, s=2.0, reach=16, h=4.0): K(z).pool(P0(z, u, h), col, s, reach)


# ---- 1. through the fair's back wall: a hole as round as the moon ---------------------------------------------------
ZF = 1484.0; TINT_F = (.60, .24, .22)
g = K(ZF, "l"); y_ = lambda x: gy(cx(ZF) + x, ZF)
with g.at((cx(ZF), 0, ZF)): torn_fence(g, -20, 20, y_, lambda x: 29.0 - y_(x) + y_(0), (0, y_(0) + 8.5, 18.6), 1.18, TINT_F); [g.pool((x, y_(0) + 10, -8), WARM, 2.2, 30) for x in (-13, 13)]
for s in (-1, 1):
    m, R, L, gd = run_board(1452, s * 50, ZF, s * 20.4) if s < 0 else run_board(ZF, s * 20.4, 1452, s * 50); g = K(1466, "l")
    with g.at(m, R=R): torn_fence(g, -L / 2, L / 2, gd, lambda x, s=s, L=L: 28.0 if x * s < -L * .30 else 17.0 - 5.0 * (x * s) / L, None, 1.18, TINT_F, 5 + s); g.row([(x, gd(x) + 6.5 + .8 * math.sin(x * .7), -.3) for x in lin(-L / 2 + 1, L / 2 - 1, 30)], 1.3, None, .12, 1, colours=[AMBER, ROSE, AQUA], far=1)
    lean_wall(1452, s * 49, ZF + 1, s * 19.4, 9, s); BIG.append((1468, s * 35, 15)); glow(1458, s * 33, AMBER, 2.4, 22, 7)
for k, (z, u, yaw) in enumerate(((1494, -24, 20), (1497, 25, -35), (1504, -30, 70))):  # what the moon broke out of it lies about
    with K(z).at(P0(z, u, .15), yaw, (86, 0)) as g: [g.slab([(x - .5, -2.4), (x + .5, -2.0), (x + .45, 2.2), (x - .1, 2.9), (x - .5, 2.1)], .13, "planks", TINT_F, TINT_F, .02, z=.2 * j) for j, x in enumerate((-1.3, 0, 1.2))]

# ---- 2. the Stampede: the carousel's horses run along both crests -----------------------------------------------------
COATS = [(.92, .88, .82), (.36, .22, .16), (.72, .46, .24), (.80, .80, .88), (.90, .72, .52), (.20, .17, .20)]
last = {}; herd = 0
for s in (-1, 1):
    z = 1508.0 + (4 if s > 0 else 0); k = 0
    while z < 1846:
        big = rl.uniform(3.5, 4.5); u = s * (fl(z) + rl.uniform(-1.0, 5.0)); up = .42 * big * (1 + math.sin(k * 1.9 + s))
        with K(z).at(P0(z, u, up), 180 + s * rl.uniform(-4, 12), (rl.uniform(-13, 11), rl.uniform(-4, 4)), scale=big) as g:
            horse(g, COATS[(k + (s > 0) * 2) % 6], [REDP, TEALP, BLUEP, PLUMP, YELP][k % 5], [(1, 1, 1), (1.0, .85, .6), (.9, .9, 1.0)][k % 3], seed=k); g.pipe([(0, .50, 0), (0, 1.0, 0)], .05, 6, "gold", twist=2.0); g.pipe([(0, 1.5, 0), (0, 3.0, 0)], .05, 6, "gold", twist=2.0); g.pipe([(0, 3.0, 0), (.06, 3.16, 0)], [.05, .01], 6, "gold")
        for e in (-1, 1): drift(K(z), 5.6, 2.3, 1.4, k + e, P0(z - 4.3, u + e * 1.6, -.1), 90)  # snow flies up behind the hooves
        rein = P0(z, u, up + 1.85 * big)
        if s in last and z - last[s][2] < 34: chain(K(z - 6), last[s], rein, 1.5, ((AMBER, WARM, AQUA, WARM), (AQUA, WARM, AMBER, WARM))[s > 0], .85, .11)
        last[s] = rein; busy.append((cx(z) + u, z, 5.0)); herd += 1; k += 1
        if k % 2: glow(z, u - s * 7, (AMBER, AQUA)[(k // 2) % 2], 2.0, 18, 5)
        z += rl.uniform(13.5, 19.5) + (15 if k % 5 == 0 else 0)
for z, u in ((1586, 33), (1668, -34), (1742, 33), (1820, -36)):  # two of them run down in the valley itself
    p = seek(z, u, 3.6, 3.0, 14, name="horse")
    if p:
        with K(p[0]).at(P0(*p, .3), 180 + (10 if u < 0 else -10), (-12, 0), scale=3.6) as g: horse(g, COATS[int(z) % 6], REDP, seed=3); g.pipe([(0, 1.5, 0), (0, 2.9, 0)], .05, 6, "gold", twist=2.0)
        solid_drum(*p, 2.0, 5)
say("horses", herd)

strew(1530, 1846, 11, pole_bit, .5, 2.2, False)

# ---- 3. the Pinball Table ------------------------------------------------------------------------------------------------
ZS = 1861.0; hy_ = max(gy(cx(ZS) + u, ZS) for u in (-12, 0, 12)) + 11.5; g = K(ZS, "l")
with g.at((cx(ZS), hy_, ZS)): score_board(g, 47, 11)
for s in (-1, 1): solid_drum(ZS + 1.4, s * 21.4, 1.0, 12); BIG.append((ZS + 1.4, s * 21.4, 1.6))
for s in (-1, 1):  # the rim: a rubber band on gilded collars round the whole table, painted boards below it, a crest of snow on it that a rider can grind. What is drawn and what is solid are the same points
    z = np.concatenate([lin(1884, 1930, 7), lin(1930, 2110, 26)[1:], lin(2110, 2166, 9)[1:]]); u = np.array([s * (30 + (a - 1884) * 28 / 46 if a < 1930 else 58.0 if a <= 2110 else 58.0 - (a - 2110) * .46) for a in z]); q = np.array([P0(a, b, 1.5) for a, b in zip(z, u)])
    for e in (0, -1): q[e][1] -= 2.25  # both ends run into the snow
    keen = (z >= 1929.9) & (z <= 2110.1)  # sharp on the straight only: the funnels are round on top, or a grind would end in a flipper or up the bank
    cap = np.array([[p + [o, h, 0] for p, h in zip(q, H_)] for o, H_ in ((-.50, np.full(len(z), .32)), (-.25, np.where(keen, .56, .50)), (0, np.where(keen, .80, .56)), (.25, np.where(keen, .56, .50)), (.50, np.full(len(z), .32)))])
    feet = {o: np.array([[p[0] + o, min(gy(p[0] + o, p[2]) - .35, p[1] - .6), p[2]] for p in q]) for o in (-1.05, 1.05)}
    boards = {o: np.array([(c := (.32 + .35) / (.32 - (f[1] - p[1]))) * f + (1 - c) * k for f, k, p in zip(feet[o], cap[0 if o < 0 else 4], q)]) for o in feet}  # where the boards end below the band, on the same slant
    for i in range(0, len(z) - 1, 7):
        w = slice(i, i + 8); Q = q[w]; g = K(Q[:, 2].mean()); g.pipe(Q, .55, 8, "canvas", (.90, .16, .10), False); g.skin([c[w] for c in cap], "snow", W1, both=True); g.row(Q + [-s * .5, .42, 0], 1.0, None, .13, 1, colours=[AMBER, AQUA, ROSE], far=1); glow(Q[3][2], (Q[3][0] - cx(Q[3][2])) - s * 6, (AMBER, AQUA, ROSE)[(i // 7) % 3], 2.2, 20, 4.5)
        for o in feet: g.skin([feet[o][w], boards[o][w], boards[o][w] - [math.copysign(.20, o), -.04, 0]], "panel", W1, both=True)
        for p in Q[:-1]: g.turn([(.58, p[1] - .6), (.60, p[1] - .4), (.60, p[1] + .2), (.48, p[1] + .30), (0, p[1] + .32)], 9, "gold", W1, (p[0], 0, p[2]))
    ring_ = np.array([feet[-1.05], *cap, feet[1.05]])
    for i in range(len(z) - 1):
        core = (q[i] + q[i + 1]) / 2 - [0, .5, 0]
        for k in range(len(ring_) - 1): f = [ring_[k][i], ring_[k + 1][i], ring_[k + 1][i + 1], ring_[k][i + 1]]; N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(min(z[i], z[i + 1])).poly(f if N_ @ (np.mean(f, 0) - core) > 0 else f[::-1], "stone")
PLACES = dict(bumpers=[])  # what the acts have to know: tools/act_fair.py
CAPS = [(REDP, AMBER), (TEALP, AQUA), (PLUMP, ROSE), (BLUEP, AQUA), ((.86, .40, .05), AMBER), (GREENP, MINT)]
for k, (z, u, r) in enumerate(((1934, 12, 4.4), (1968, -14, 4.8), (2000, 21, 4.2), (2006, -20, 4.0), (2040, 9, 4.6), (2072, -20, 4.4), (2076, 20, 4.2), (1946, -20, 3.4), (2106, 24, 3.2))):
    p = seek(z, u, r * 1.1, 2.2, 14, name="bumper")
    if p:
        PLACES["bumpers"].append([float(p[0]), float(p[1]), r])
        with round_stand(*p, r, 5) as g: mushroom(g, r, *CAPS[k % 6], seed=k)
for s in (-1, 1):
    p = seek(2132, s * 19, 3.2, 2.0, 10, name="slingshot")
    if p:
        with stand(*p, 0, 5, 9, 2.5, plinth=False, lean=(17, 0)) as g: slingshot(g, -s)
    z, u = 2172.0, s * 33.5  # the flippers beside the way out, their tips down and in
    with K(z).at(P0(z, u, .25), 0, (17, 0)) as g, g.at((0, 0, 0), -s * 18): flipper(g, 11.5, s, REDP)
    lean_wall(2160, s * 36, 2184, s * 23, 2.0, s); BIG.append((2172, s * 29, 8)); glow(2164, s * 26, ROSE, 2.2, 18)
z = 1916.0; u = 66.0; g = K(z)
with g.at(P0(z, u, 3.0), 0, (17, 0)): coil(g, 2.2, 15)
drift(g, 14, 6, 2.0, 4, P0(z + 4, u, -.2), 90); glow(z, u - 6, AMBER, 2.2, 18)

for f in WAYS:  # lamps set in the table's floor, down both sides of each way
    for s in (-1, 1):
        p = [P0(z, float(f(z)) + s * 5.6, .10) for z in np.arange(1892, 2126, 3.0)]; p = [a for a in p if not near_other(a[2], a[0] - cx(a[2]), .4, .2)]
        for k, a in enumerate(p): K(a[2]).lamp(a, (AMBER, AQUA, ROSE)[(k // 6) % 3], .13, 1, (k / 6) % 1, NEAR | (MID if k % 2 == 0 else 0) | (FAR if k % 6 == 0 else 0))
for s in (-1, 1):  # banks of drop targets in front of the rim, one of them down
    for b, z0 in enumerate((1952, 2020, 2088)):
        for j in range(5):
            z = z0 + 3.3 * j; u = s * 54.5
            if on_way(z, u, 1.6, 3.0): continue
            with K(z).at(P0(z, u, -.3 if (j + b) % 5 != 3 else -2.6), s * 90) as g: g.slab([(-1.4, 0), (1.4, 0), (1.4, 4.1), (1.0, 4.6), (-1.0, 4.6), (-1.4, 4.1)], .4, "panel", ((1.0, .55, .5), (.5, .9, 1.0), (1.0, .85, .45))[b], REDP, .08, edge_strip="gold"); g.row([(-1.15, .7, -.08), (-1.15, 4.0, -.08), (1.15, 4.0, -.08), (1.15, .7, -.08)], .8, (AMBER, AQUA, ROSE)[b], .08, 1)
        glow(z0 + 7, s * 47, (AMBER, AQUA, ROSE)[b], 2.4, 18, 3.5)
strew(1890, 2150, 9, pin, .75, 2.2)

# ---- 4. the Tin Ducks ------------------------------------------------------------------------------------------------------
def duck_row(z, spans, size, tint, seed, wave=(.06, .30, .52)):
    for a, b in spans:
        if b - a < 3: continue
        m, R, L, gd = run_board(z, a, z, b); g = K(z)
        with g.at(m, R=np.eye(3)): wave_board(g, -L / 2, L / 2, gd, 1.7 * size / 1.6, wave, seed)
        n = max(1, int(L / (4.6 * size))); mir = 1 if int(z / 80) % 2 else -1
        for k in range(n):
            u = a + (b - a) * (k + .5) / n; dead = (k + seed) % 4 == 3
            with K(z).at(P0(z, u, 1.5 * size) + [0, 0, .55], 0, (72 if dead else 0, rl.uniform(-3, 3))) as g: tin_duck(g, size, tint if k % 3 else CREAM, mir, k % 2 == 0)
        solid_box(z, (a + b) / 2, 0, b - a, 1.4, 3.2)
# gaps: eight metres to either side of each way
ROWS = [(2340, 1.5, LEMON), (2422, 1.7, (.98, .46, .10)), (2504, 1.9, LEMON), (2566, 2.0, (.30, .66, .80))]
for i, (z, size, tint) in enumerate(ROWS):
    ways_ = sorted(float(f(z)) for f in WAYS); lo, hi = -fl(z) - 1, 23.0 if z < 2540 else fl(z) + 1; edge = [lo] + sum([[w - 8.6, w + 8.6] for w in ways_], []) + [hi]; spans = [(edge[k], edge[k + 1]) for k in range(0, len(edge), 2)]; spans = [(max(a, lo), min(b, hi)) for a, b in spans]
    if z == 2566: spans = [(a, b) for a, b in spans if abs((a + b) / 2) > 10]  # the last row: the moon has been here, the middle is gone
    duck_row(z, spans, size, tint, i)
for i, z in enumerate(np.arange(2320, 2580, 26.0)):  # the gallery's shelves up on the left, row over row
    for lv in range(2):
        u = -(fl(z) + 6 + 9 * lv); g = K(z)
        with g.at((cx(z) + u, 0, z), -72): wave_board(g, -10, 10, lambda x, z=z, u=u: gy(cx(z) + u, z) - .4, 1.8, (.05, .24 + .06 * lv, .44), i + lv)
        for e in (-1, 1):
            d = rot_y(-72) @ np.array([e * 4.6, 0, .6])
            with g.at(P0(z, u, 1.6 + .2 * lv) + d, -72, (0, rl.uniform(-4, 4))): tin_duck(g, 1.25, (LEMON, CREAM, (.98, .46, .10))[(i + lv + (e > 0)) % 3], -1, (i + e) % 3 == 0)
    if i % 2 == 0: glow(z, -fl(z) + 4, (AMBER, AQUA)[i // 2 % 2], 2.2, 20, 5)
for z in (2352, 2398, 2446, 2494):  # behind the counter: pop guns, prizes
    with K(z).at(P0(z, 49.5, .2), -38, scale=2.0) as g: popgun(g)
    solid_drum(z, 49.5, 1.0, 3, n=6); glow(z, 41, WARM, 2.0, 17, 4.5)
for k, z in enumerate((2330, 2376, 2422, 2470, 2516, 2552)):
    with stand(z, fl(z) + 9, 58, 5.4, 3.6, 3.4) as g: stall(g, (8, 10, 1)[k % 3], 5.0, 3.2, ("bears", "ducks")[k % 2], ("roof", "stripeb")[k % 2], (REDP, TEALP, BLUEP)[k % 3], 60 + k, (WARM, AMBER)[k % 2])
awning(RAILS["counter_top"]["points"])

strew(2200, 2330, 12, target, .7, 2.2, False, 0); strew(2350, 2600, 13, target, .7, 2.2, False, 0)
for k, z in enumerate((2292, 2392, 2476, 2540, 2602)):  # lamps over the gallery from side to side
    ends = [seek(z, s * (fl(z) - 2), .5, 3.0, 12, .6, "gallery mast") for s in (-1, 1)]
    if all(ends):
        a, b = [P0(*e) for e in ends]
        for c, e in zip((a, b), ends): K(c[2]).turn([(.34, c[1] - 1), (.30, c[1] + .5), (.16, c[1] + 1.0), (.13, c[1] + 11.6), (.28, c[1] + 11.8), (0, c[1] + 12.5)], 8, "stripeb", W1, (c[0], 0, c[2]), flute=BARLEY(2, .1)); solid_drum(*e, .35, 5, n=5)
        chain(K(z), a + [0, 11.7, 0], b + [0, 11.7, 0], 2.6, ((AMBER, WARM, AQUA, WARM), (LEMON, WARM, ROSE, WARM))[k % 2], 1.1, .12); glow(z, 0, (WARM, AQUA)[k % 2], 2.2, 26, 7)

# ---- 5. the Puppet Stage ------------------------------------------------------------------------------------------------------
ZP = 2654.0; y0 = gy(cx(ZP), ZP); g = K(ZP, "l")
with g.at((cx(ZP), y0, ZP)): proscenium(g, 32.0, 25.0, lambda x: gy(cx(ZP) + x, ZP) - y0)
for s in (-1, 1):
    y = min(gy(cx(ZP) + s * 30, ZP), gy(cx(ZP) + s * 21, ZP));
    with K(ZP + 3, "l").at((cx(ZP), y - .2, ZP + 2.2)) as g: drape(g, s * 31.0, s * 6.0, 0, y0 + 22.4 - y, (.70, .05, .07), 11, .9, hem=.40)
    solid_drum(ZP, s * 32, 3.2, 10, turn=-s); solid_box(ZP + 2.2, s * 26, 0, 10, 1.0, 4); BIG.append((ZP, s * 28, 6)); glow(ZP - 9, s * 24, WARM, 2.6, 26, 8)
WINGS = [(2690, 11, "hills", (.05, .22, .30)), (2716, 13, "fir", (.04, .28, .22)), (2742, 12, "hills", (.10, .16, .36)), (2768, 15, "fir", (.06, .22, .30)), (2794, 13, "hills", (.20, .12, .34)), (2822, 16, "fir", (.12, .16, .34))]
for k, (z, h, what, tint) in enumerate(WINGS):
    for s in (-1, 1):
        u = s * (fl(z) + 4.5); g = K(z)
        with g.at(P0(z, u), -s * 12):
            if what == "hills": flat(g, hills(17, h, 15, k + 3 * s + 9, -4), tint, GOLDP, lamps=(AQUA, VIOL)[k % 4 > 1])
            else:
                for j, (dx, hh) in enumerate(((-4.4, h * .8), (1.2, h), (6.2, h * .72))): flat(g, [(x + dx, y) for x, y in paper_fir(hh * .52, hh)], tuple(np.array(tint) * (.8 + .2 * j)), GOLDP, z=.5 * j, lamps=(MINT if j == 1 else None))
        if k % 2 == s % 2: glow(z - 6, s * (fl(z) - 6), (VIOL, AQUA, ROSE)[k % 3], 2.4, 20, 5)
for k, z in enumerate((2706, 2762, 2826)):  # cloths over the stage, each on a bar between two masts
    a, b = [P0(z, s * (fl(z) + 1.5), 0) for s in (-1, 1)]; h = max(a[1], b[1], gy(cx(z), z)) + 19.5; g = K(z, "l")
    for p in (a, b): g.turn([(.75, p[1] - 1.5), (.75, p[1] + 1), (.42, p[1] + 1.6), (.36, h + .6), (.6, h + 1), (0, h + 1.4)], 9, "canvas", CREAM, (p[0], 0, p[2]), flute=BARLEY(2, .1)); solid_drum(z, p[0] - cx(z), .8, 6, n=6)
    g.pipe([[a[0], h, z], [b[0], h, z]], .30, 7, "gold"); X = lin(a[0], b[0], 57); w_ = np.array([3.2 + 1.5 * math.cos((x - cx(z)) * .42 + k) + .4 * math.sin(x * 1.3) for x in X])
    with g.lit(.12): g.skin([[(x, h - q, z + .10 * math.sin(x * 1.7)) for x, q in zip(X, w_)], [(x, h, z) for x in X]], ("night", "canvas", "night")[k], ((2, 1.9, 2.4), (.22, .20, .48), (2.2, 1.6, 2.2))[k], u=lin(0, 12, 57), both=True, flip=True)
    g.row([(x, h - q - .1, z - .15) for x, q in zip(X, w_)], 1.1, (AQUA, WARM, VIOL)[k], .13, 1, far=1); g.pool((cx(z), h - 7, z - 4), (AQUA, WARM, VIOL)[k], 3.0, 34)
for i, a in enumerate(np.arange(-40, 41, 2.6)):  # footlights along the lip
    q = next(q for q in SR.STEPS if q["z"] == 2900); z = float(SR.lip(q, a)) - 1.1
    if all(abs(a - float(f(z))) > 1.6 for f in WAYS):
        with K(z).at(P0(z, a, .02), 180) as g: shell(g, (AMBER, WARM, ROSE)[i % 3])
ZB_ = 2872.0; HB = (0, gy(cx(ZB_), ZB_) + 8.0, 17.0); g = K(ZB_, "l")
with g.at((cx(ZB_), 0, ZB_)): backdrop(g, 47, HB[1] + 26, HB, gy(cx(ZB_), ZB_) - 5)
for s in (-1, 1):
    lean_wall(2838, s * 44, ZB_ + 1, s * 16.5, 9, s); BIG.append((2856, s * 32, 14)); glow(2850, s * 22, VIOL, 2.6, 26, 7)
    m, R, L, gd = run_board(2838, s * 45, ZB_ - 1, s * 17.4) if s < 0 else run_board(ZB_ - 1, s * 17.4, 2838, s * 45)
    with K(2856).at([m[0], gd(0), m[2]], R=R) as g: flat(g, [(-L / 2, gd(-L / 2) - gd(0) - 2), (L / 2, gd(L / 2) - gd(0) - 2)] + [(x, gd(x) - gd(0) + 5.2 + 2.2 * math.sin(x * .33 + 1) + 1.0 * math.sin(x * .9)) for x in lin(L / 2, -L / 2, 19)], (.09, .11, .30), GOLDP, lamps=AQUA, props=False)
    p = P0(ZB_, s * 48); K(ZB_, "l").turn([(1.0, p[1] - 2), (1.0, p[1] + 1), (.6, p[1] + 1.6), (.5, HB[1] + 26), (0, HB[1] + 27.4)], 10, "stripeb", W1, (p[0], 0, ZB_))
z, u = 2893.0, 23.0; p = P0(z, u, 3.4); g = K(z, "l")  # the jester, still on its strings
with g.at(p, 16, (3, 0)): tips = [g.world(q) for q in puppet(g, 21.0)]
g.pool(p + [-5, 12, -9], WARM, 2.8, 26); g.pool(p + [6, 8, 9], ROSE, 2.0, 24); top_ = p[1] + 33
for s in (-1, 1):
    q = P0(z, s * 46); g.turn([(1.5, q[1] - 2.5), (1.5, q[1] + 1.2), (.85, q[1] + 2)] + [(.70, y) for y in lin(q[1] + 2.4, top_, 9)] + [(1.2, top_ + .8), (0, top_ + 2.6)], 10, "roof", W1, (q[0], 0, z), flute=BARLEY(2, .1)); solid_drum(z, s * 46, 1.6, 8)
A_, B__ = np.array([cx(z) - 46, top_, z]), np.array([cx(z) + 46, top_, z]); g.pipe([A_, (A_ + B__) / 2 + [0, 1.6, 0], B__], .62, 9, "beam", (.86, .58, .40)); g.pipe([A_ + [0, .7, 0], (A_ + B__) / 2 + [0, 2.3, 0], B__ + [0, .7, 0]], .5, 6, "snow", W1, flat=.6); g.row([A_ + (B__ - A_) * t + [0, 1.6 * (1 - (2 * t - 1) ** 2) - .8, -.3] for t in lin(0, 1, 40)], 1.6, WARM, .14, 1, far=1)
c = p + [0, 30.0, 0]
for d in ((7.5, 0, 0), (0, 0, 4.5)): g.pipe([c - d, c + np.array(d)], .34, 7, "beam", (.80, .50, .30))
g.pipe([c, [c[0], top_ + 1.0, c[2]]], .12, 5, "steel", TIN)
for q, d in zip(tips, ((-7.2, 0, 0), (7.2, 0, 0), (0, 0, -4.2), (0, 0, 4.2), (-2.4, 0, 0), (2.4, 0, 0))): g.pipe([q, c + np.array(d)], .055, 4, "canvas", CREAM, False)
k = 0
for s in (-1, 1):  # the audience, looking up at the stage
    for row in range(3):
        for z in np.arange(2926 + 5 * row, 3044, 13.5):
            u = s * (fl(z) + 3 + 7.5 * row); size = rl.uniform(5.2, 6.8); g = K(z)
            with g.at(P0(z, u, -.3), YAW_IN(u, 30) + rl.uniform(-10, 10), (rl.uniform(-3, 3), rl.uniform(-4, 4))):
                if row == 0: big_bear(g, size, [(.60, .34, .16), (.86, .80, .74), (.80, .42, .50), (.44, .52, .72)][k % 4], (.92, .80, .62), (REDP, TEALP, YELP)[k % 3], rl.uniform(-12, 12)); drift(g, 6, 3, 1.1, k, (0, -.1, -1.6)); g.turn([(size * .20, size * .93), (size * .16, size * .99), (0, size * 1.03)], 8, "snow")
                else: bear(g, size, [(.42, .26, .16), (.66, .52, .40), (.52, .30, .36)][k % 3], ribbon=(REDP, BLUEP, YELP)[k % 3], arms=True)
            k += 1
        if row == 0: [glow(z, s * (fl(z) - 5), (AMBER, ROSE)[int(z) % 2], 2.2, 20, 5) for z in (2940, 2972, 3004, 3036)]

strew(2672, 2836, 12, paper_star, .8, 2.2, False, 0)

# ---- 6. the Tunnel of Love: two canals that draw a heart ----------------------------------------------------------------------------
for ci, s in ((3, -1), (4, 1)):
    z, u, y, inn, out = tunnel(vc.CEILINGS[ci]["path"], 9.9, 11.4, "canvas", (.30, .06, .16), fold=False)
    for i in range(1, len(z) - 1, 3):
        col = (ROSE, WARM, VIOL)[(i // 3) % 3]; g = K(z[i]); mid = inn[i].mean(0); q = [p + (mid - p) * .04 for p in inn[i]]; g.pipe(q, .24, 6, "gold", W1, False); g.row([p + (mid - p) * .03 for p in q], .9, col, .10, 1, far=2); g.pool([cx(z[i]) + u[i], y[i] + 6.5, z[i]], col, 2.2, 16)
        with g.at([cx(z[i]) + u[i], y[i] + 9.0, z[i]]): lantern(g, .62, (ROSE, WARM)[i % 2])
    for e in (0, -1):  # a heart round either mouth
        zz = z[e] + (-.9 if e == 0 else .9)
        with K(zz, "l").at([cx(zz) + u[e], y[e], zz], (0 if e == 0 else 180)) as g: heart_rib(g, 12.2, 15.0, -1.0); g.pool((0, 7, -6), ROSE, 2.6, 24)
with K(3084, "l").at([cx(3084), gy(cx(3084), 3084), 3084]) as g: heart_rib(g, 33, 28, -1.6, (ROSE, WARM, WARM), .74); g.pool((0, 14, -8), ROSE, 3.0, 40)
for s in (-1, 1): BIG.append((3084, s * 14.5, 3)); BIG.append((3084, s * 24, 4))
SWANS = [(3128, -42, 30), (3140, 45, -24), (3222, 21, 150), (3252, -24, -160), (3340, -46, 20), (3352, 47, -30), (3408, -30, 60), (3420, 31, -70)]
for k, (z, u, yaw) in enumerate(SWANS):
    p = seek(z, u, 3.6, 2.5, 12, name="swan")
    if p:
        with K(p[0]).at(P0(*p, .25), yaw, (rl.uniform(3, 9), rl.uniform(-7, 7)), scale=1.7) as g: swan(g, (.96, .95, .98) if k % 4 != 2 else (.98, .74, .80))
        solid_drum(*p, 3.0, 3.4); foot(K(p[0]), *p, 5.0, 8.0, yaw)
p = seek(3288, 17, 5.4, 2.0, 16, name="pavilion")
if p:
    with round_stand(*p, 4.6, 6, "l") as g: pavilion(g)
prev = None
for k, z in enumerate(np.arange(3112, 3466, 25.0)):  # lanterns on strings over the garden
    ends = []
    for s in (-1, 1):
        q = seek(z, s * (17 if 3150 < z < 3360 else fl(z) - 4), .4, 2.6, 12, .5, "lantern mast")
        if q: c = P0(*q); K(q[0]).turn([(.26, c[1] - 1), (.22, c[1] + .5), (.12, c[1] + .9), (.10, c[1] + 9.2), (.2, c[1] + 9.4), (0, c[1] + 9.9)], 7, "canvas", (1.0, .60, .70), (c[0], 0, c[2])); solid_drum(*q, .35, 5, n=5); ends.append(c + [0, 9.2, 0])
    if len(ends) == 2:
        a, b = ends; n = max(3, int(np.linalg.norm(b - a) / 5)); L_ = sag(a, b, min(2.4, .06 * np.linalg.norm(b - a)), n); K(z).pipe(L_, .03, 3, "steel", (.12, .06, .08), False)
        for i, q in enumerate(L_[1:-1]):
            with K(z).at(q - [0, .75, 0], i * 40): lantern(K(z), .5, (ROSE, WARM)[(i + k) % 2], ((1.0, .36, .52), (1.0, .74, .50))[(i + k) % 2])
        K(z).pool((a + b) / 2 - [0, 3.5, 0], (ROSE, WARM)[k % 2], 2.3, 20)
for k, (z, s) in enumerate([(z, s) for z in np.arange(3100, 3460, 40.0) for s in (-1, 1)]):  # hearts cut out of hedges, up on the banks
    u = s * (fl(z) + 7); c = heart(4.4, 24); lo = min(y for _, y in c)
    with K(z).at(P0(z, u, 1.2), YAW_IN(u, 40)) as g: g.slab([(x, y - lo) for x, y in c], 1.5, "canvas", (.05, .22, .14), (.05, .18, .12), .3); g.pipe([(0, -2.5, .7), (0, 2.0, .7)], .4, 7, "beam", (.4, .28, .2)); T_ = [(x, y - lo) for x, y in c if y > 1.4 and abs(x) > .2]; g.row([(x * .9, (y - lo) * .92 + .3, -.12) for x, y in c], .9, (ROSE, WARM)[k % 2], .11, 1, closed=True); [g.pillow([[(e * x, y, zz) for x, y in ((.7, 6.35), (1.7, 7.0), (2.9, 6.95), (3.9, 6.1))] for zz in (.1, 1.3)], .34, .1, seed=k) for e in (-1, 1)]

# ---- 7. the House of Cards --------------------------------------------------------------------------------------------------------------
for s in (-1, 1):  # two court cards lean on each other over the way in
    z = 3492.0; y = gy(cx(z) + s * 18, z); g = K(z, "l")
    with g.at([cx(z) + s * 32.6, y + 1.0, z + (.7 if s > 0 else 0)], 0, (0, s * 33)): card(g, 24, 38, 0 if s < 0 else 2, court=(3 if s < 0 else 2), back=(REDP, BLUEP)[s > 0])
    foot(K(z), z + 1, s * 35, 28, 9, 0, top=y + 3.2, far=True); drift(K(z), 26, 9, 3.4, 5 + s, P0(z - 3.5, s * 36, -.2)); lean_wall(3476, s * 50, z + 1, s * 21, 6, s); BIG.append((z, s * 33, 13)); glow(z - 9, s * 13, (ROSE, VIOL)[s > 0], 3.0, 30, 9); glow(z - 12, s * 30, WARM, 2.8, 30, 10)
STANDS = [(3560, 60), (3604, -66), (3668, 64), (3722, -62), (3786, 62), (3838, -60)]
for k, (z, u) in enumerate(STANDS):
    y, fall = level(z, u, YAW_IN(u, 52), 24, 7); g = K(z, "l")
    if z == 3722: PLACES["cards"] = [float(cx(z) + u), float(y), float(z), float(YAW_IN(u, 52))]; foot(g, z, u, 29, 8.5, YAW_IN(u, 52), top=y - .3, far=True); continue  # this one comes down: act HOUSE OF CARDS puts it here
    with g.at([cx(z) + u, y - .3, z], YAW_IN(u, 52)): h_ = card_tower(g, 3 + k % 2, 6.6, 9.4, k); g.poly([(-15, .05, -4.5), (-15, .05, 4.5), (15, .05, 4.5), (15, .05, -4.5)], "canvas", (1, .95, .86))
    foot(g, z, u, 29, 8.5, YAW_IN(u, 52), top=y - .3, far=True); glow(z - 5, math.copysign(abs(u) - 18, u), (ROSE, VIOL, WARM)[k % 3], 2.8, 26, 8)
for i, q in enumerate(q for q in SR.STEPS if 3550 < q["z"] < 3810):  # a card stands at either end of every shingle
    for s, a in ((-1, q["a"]), (1, q["b"])):
        z = float(SR.lip(q, np.clip(a, -20, 20)))
        p = seek(z - 4, max(min(a, 21), -20) + s * 1.5, 2.5, 2.4, 14, .5, "shingle card")
        if p:
            with K(p[0]).at(P0(*p, -.4), s * 38, (6, s * 5)) as g: card(g, 4.6, 6.6, (i + (s > 0) * 2) % 4, (1, 2, 3, 5, 7)[i % 5], None, (TEALP, REDP)[i % 2])
            solid_drum(*p, 1.2, 4)
for k, z in enumerate(np.arange(3536, 3780, 15.0)):  # the court stands along the lane under it
    u0 = float(WAYS[2](z)); u = max(u0 + 13.5, 47.0)
    with K(z).at(P0(z, u, -.5), 46, (rl.uniform(3, 9), rl.uniform(-3, 3))) as g: card(g, 8.4, 12, k % 4, court=k % 4, back=(REDP, BLUEP, PLUMP)[k % 3])
    solid_box(z, u, 46, 8, .8, 5)
    if k % 2 == 0: glow(z, u0 + 3, (ROSE, WARM, VIOL)[k // 2 % 3], 2.0, 16, 5)
d = deck["card"]; e = deck_snow(d)
for k, z in enumerate(np.arange(d["z0"] + 16, d["z1"], 8.4)):  # cards carry it, two and two
    h = float(e(z, 0)[1]) - gy(e(z, 0)[0], z) - .7
    for q in (-.62, .0, .62):
        c = e(z, q); hh = c[1] - gy(c[0], z) - .55
        if hh > 1.0:
            for s in (-1, 1):
                with K(z).at([c[0] + s * hh * .26, gy(c[0], z) - .4, z], 90 * s, (15, 0)) as g: card(g, 5.4, (hh + .5) / math.cos(math.radians(15)), (k + int(q * 3)) % 4, 1, None, (REDP, BLUEP)[k % 2], snow=False)
track(RAILS["card_edge"]["points"], posts=4.4, lamps=[ROSE, VIOL])
for k, z in enumerate(np.arange(3520, 3876, 42.0)): glow(z, -14 if k % 2 else 0, (WARM, ROSE, VIOL)[k % 3], 2.0, 20, 6)

strew(3506, 3900, 12, chips, 1.6, 3.0)

# ---- 8. the Claw: inside the prize machine ------------------------------------------------------------------------------------------------
HZ = lin(3930, 4270, 11); HW = 50.0; HALL_H = 27.0; base_ = [gy(cx(z), z) for z in HZ]; ROOF = lambda a, h0: h0 + 7.0 * math.cos(a * math.pi / 2) ** .8
for i, (z, y) in enumerate(zip(HZ, base_)):
    g = K(z, "l")
    for s in (-1, 1):
        q = P0(z, s * HW); g.turn([(1.7, q[1] - 2.5), (1.7, q[1] + .8), (1.1, q[1] + 1.4), (.9, y + HALL_H * .9), (1.6, y + HALL_H), (1.3, y + HALL_H + 1.2)], 10, "gold", (.95, .85, .70), (q[0], 0, z)); g.row([(q[0] - s * 1.15, yy, z - .3) for yy in lin(q[1] + 2.5, y + HALL_H - 1.5, 18)], 1.2, None, .14, 1, colours=[ROSE, WARM, VIOL], far=1)
    P_ = [(cx(z) + a * HW, ROOF(a, y + HALL_H), z) for a in lin(-1, 1, 15)]; g.pipe(P_, .72, 7, "gold", (.95, .85, .70), False); g.row([np.array(p) - [0, .95, 0] for p in P_], 1.7, (ROSE, WARM, VIOL)[i % 3], .15, 1, far=1); g.pool((cx(z), y + HALL_H - 3, z), (WARM, ROSE, VIOL)[i % 3], 3.2, 44)
    if i < 10:
        z1, y1 = HZ[i + 1], base_[i + 1]; g = K((z + z1) / 2, "l"); lat = lin(-1, 1, 9)
        for a in lat[1:-1]: g.pipe([(cx(z) + a * HW, ROOF(a, y + HALL_H) + .3, z), (cx(z1) + a * HW, ROOF(a, y1 + HALL_H) + .3, z1)], .24, 5, "steel", TIN, False)
        K((z + z1) / 2, "s").skin([[(cx(zz) + a * HW, ROOF(a, yy + HALL_H) + .75 + .35 * math.sin(a * 9 + zz), zz) for a in lin(-1, 1, 15)] for zz, yy in zip(lin(z, z1, 5), lin(y, y1, 5))], "snow", flip=True)
        with g.lit(.10): g.skin([[(cx(zz) + a * HW, ROOF(a, yy + HALL_H) + .35, zz) for a in lin(-1, 1, 15)] for zz, yy in ((z, y), (z1, y1))], "canvas", (.24, .20, .46))
        for s in (-1, 1):  # the glass is out of its sides: a low painted wall, a bar half way up, snow on both
            A, B__ = P0(z, s * HW), P0(z1, s * HW); up = np.array([0, 1.0, 0]); g.skin([[A - up * 1.5, B__ - up * 1.5], [A + up * 4.2, B__ + up * 4.2]], "panel", (.95, .8, 1.0), u=lin(0, 8, 2), both=True, flip=s < 0); g.pipe([A + up * 4.3, B__ + up * 4.3], .34, 6, "gold", W1, False); g.pipe([A + up * 4.7, B__ + up * 4.7], .3, 5, "snow", W1, False, flat=.6); g.pipe([A + up * 14, B__ + up * 14], .20, 5, "steel", TIN, False)
            f = [A - up, B__ - up, B__ + up * 14, A + up * 14]; N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(z).poly(f if N_[0] * s < 0 else f[::-1], "stone")
for zf, yf, sg in ((HZ[0], base_[0], -1), (HZ[-1], base_[-1], 1)):  # its two fronts
    X = lin(-1, 1, 27); low = np.array([[cx(zf) + x * (HW + 1), ROOF(x, yf + HALL_H) - 4.6 + 1.0 * abs(math.sin(x * math.pi * 5)), zf + sg * 1.0] for x in X]); top = np.array([[cx(zf) + x * (HW + 1), ROOF(x, yf + HALL_H) + 2.4 + 2.5 * max(0, math.cos(x * math.pi / 2)) ** 5, zf + sg * 1.0] for x in X]); g = K(zf, "l")
    for (a, b), st, n in zip(((0, .2), (.2, .8), (.8, 1)), ("bead", "siding", "carve"), (18, 12, 18)): g.skin([low * (1 - a) + top * a, low * (1 - b) + top * b], st, (.26, .05, .30) if st == "siding" else W1, u=lin(0, n, 27), both=True, flip=sg < 0)
    g.pillow([[top[k] + [0, 0, d_] for k in range(27)] for d_ in (-.5, .5)], .5, .3, seed=4); g.row(low + [0, .5, sg * .3], 1.0, None, .15, 1, colours=[ROSE, WARM, VIOL], far=1); g.row(top + [0, -.5, sg * .3], 1.0, WARM, .15, 1, far=1)
    if sg < 0:
        with g.at((cx(zf), (low[13][1] + top[13][1]) / 2, zf - 1.5)): full_moon(g, 2.7)
        for e, cell in ((-13, 1), (13, 3), (-26, 2), (26, 1)):
            with g.at((cx(zf) + e, ROOF(e / HW, yf + HALL_H) - .9, zf - 1.35)): roundel(g, cell, 2.0, (0, 0, 0), False)
        for x in (-30, -10, 10, 30): g.pool((cx(zf) + x, yf + HALL_H - 6, zf - 8), ROSE, 2.8, 34)
ZC = 4146.0; yc = gy(cx(ZC), ZC) + 17.5; g = K(ZC, "l")
with g.at((cx(ZC), yc, ZC)): claw(g, 7.0, True, 6.0)
i = int(np.argmin(np.abs(HZ - ZC))); g.box((cx(ZC), yc + 7 * 2.1 + 6.4, ZC), (2 * HW - 3, 1.2, 1.6), "steel", (.7, .7, .8)); g.box((cx(ZC), yc + 7 * 2.1 + 5.6, ZC), (5, 1.4, 3.4), "canvas", (.95, .62, .06))
z, u, y, inn, out = tunnel(vc.CEILINGS[6]["path"], 9.1, 8.9, "panel", (.80, .60, .85), fold=True)
for i in range(1, len(z) - 1, 3):
    col = (VIOL, ROSE, AQUA)[(i // 3) % 3]; g = K(z[i]); mid = inn[i].mean(0); q = [p + (mid - p) * .04 for p in inn[i]]; g.pipe(q, .22, 6, "steel", TIN, False); g.row([p + (mid - p) * .03 for p in q], .9, col, .10, 1, far=2); g.pool([cx(z[i]) + u[i], y[i] + 5.5, z[i]], col, 2.0, 15)
k = 0
for z in np.arange(3944, 4262, 8.5):  # the prizes: heaps of plush along both walls, single ones between the ways
    for s in (-1, 1):
        size = rl.uniform(6.5, 11.5); u = s * rl.uniform(HW - 7, HW - 4)
        if not on_way(z, u, size * .42, 1.5) and not near_other(z, u, size * .30, -1.5):
            with K(z).at(P0(z, u, -.4), YAW_IN(u, 62) + rl.uniform(-20, 20), (rl.uniform(-8, 8), rl.uniform(-12, 12))) as g: plush(g, k, size, rl)
            busy.append((cx(z) + u, z, size * .38)); solid_drum(z, u, size * .34, size * .6); k += 1
for z, u in ((3972, -14), (4010, 15), (4046, -16), (4090, 14), (4128, -16), (4170, 12), (4196, -13), (4218, 25), (4222, -27)):
    size = rl.uniform(5.0, 7.5); p = seek(z, u, size * .42, 2.4, 14, name="plush")
    if p:
        with K(p[0]).at(P0(*p, -.3), rl.uniform(-50, 50), (rl.uniform(-6, 6), rl.uniform(-8, 8))) as g: plush(g, k, size, rl); drift(g, size, 2.6, .8, k, (0, 0, -size * .35))
        solid_drum(*p, size * .36, size * .6); k += 1
for s in (-1, 1):  # gilded chutes that lead to the prize flap
    m, R, L, gd = run_board(4226, s * 47, 4272, s * 17.6) if s < 0 else run_board(4272, s * 17.6, 4226, s * 47); g = K(4250)
    with g.at([m[0], 0, m[2]], R=R): X = lin(-L / 2, L / 2, 9); g.skin([[(x, gd(x) - 1, 0) for x in X], [(x, gd(x) + 4.5, .8) for x in X]], "panel", (1, .85, 1), u=lin(0, 7, 9), both=True, flip=False); g.pipe([(x, gd(x) + 4.6, .8) for x in X], .4, 7, "gold", W1); g.row([(x, gd(x) + 4.0, .3) for x in X], 1.0, None, .13, 1, colours=[ROSE, WARM], far=1)
    lean_wall(4226, s * 46.5, 4273, s * 17, 6, s); BIG.append((4250, s * 33, 14)); solid_drum(4274, s * 19, 2.0, 9)
zf = 4274.0; y = gy(cx(zf), zf); g = K(zf, "l")  # the flap itself: a frame, and leather tongues hanging down from it
for s in (-1, 1): q = P0(zf, s * 18.4); g.turn([(1.9, q[1] - 2), (1.9, q[1] + 1), (1.3, q[1] + 1.6), (1.2, y + 16), (2.0, y + 17), (0, y + 18.5)], 12, "stripeb", W1, (q[0], 0, zf))
g.box((cx(zf), y + 15.5, zf), (38, 2.6, 1.6), "carve", W1); g.row([(cx(zf) + x, y + 14.2, zf - .95) for x in lin(-17, 17, 30)], 1.1, WARM, .14, 1, far=1); g.pool((cx(zf), y + 10, zf - 5), WARM, 3.0, 28)
for x in np.arange(-16, 16.1, 2.0): g.skin([[(cx(zf) + x + dx, y + 14.4 - h, zf + .6 + .5 * h * math.sin(x * 1.3) * .12) for dx in (-.9, .9)] for h in (4.2 + .8 * math.sin(x), 2.0, 0)], "canvas", (.36, .06, .10), both=True, smooth=False)

strew(3950, 4256, 10, capsule, 1.1, 2.2)

# ---- 9. the Popcorn Slide -------------------------------------------------------------------------------------------------------------------
zb, ub = 4454.0, -48.0; y, fall = level(zb, ub, 0, 16, 24); g = K(zb, "l")
with g.at([cx(zb) + ub, y + 3.2, zb], 24, (13, 9)): popcorn_box(g, 19.0, 30.0)
solid_box(zb, ub, 24, 17, 28, 12); BIG.append((zb, ub, 15)); foot(g, zb, ub, 21, 30, 24); [drift(g, L_, W_, h_, k, P0(zb + a, ub + b, -.3), w_) for k, (a, b, L_, W_, h_, w_) in enumerate(((-15, 4, 26, 12, 4.2, 24), (2, 13, 30, 9, 3.4, -66), (18, 8, 22, 9, 2.6, 24)))]; glow(zb + 22, ub + 16, AMBER, 3.0, 26, 8); glow(zb - 14, ub + 16, WARM, 2.6, 24, 7)
n = 0
for k in range(620):  # what has run out of it: thick at its mouth, thinner down the hill
    t = rl.random() ** 1.6; z = 4462 + 200 * t; u = -38 + 78 * t * rl.random() + rl.uniform(-13, 13); size = rl.uniform(1.0, 3.2) * (1.15 - .5 * t)
    if abs(u) > fl(z) + 6 or on_way(z, u, size * .8, 2.6) or (abs(u) < 26 + size and any(q["z"] - 1 < z < q["z"] + 46 for q in SR.STEPS)) or near_other(z, u, size * .5, -.2): continue
    with K(z).at(P0(z, u, -.15 * size), rl.uniform(0, 360), (rl.uniform(-20, 20), rl.uniform(-20, 20))) as g: kernel(g, size, k % 9)
    busy.append((cx(z) + u, z, size * .7)); n += 1
    if size > 1.6: solid_drum(z, u, size * .8, size * .9, n=6)
say("popcorn", n)
for k, z in enumerate(np.arange(4330, 4706, 17.0)):  # candyfloss trees instead of firs
    for s in (-1, 1):
        u = s * (fl(z) + rl.uniform(2, 13)); h = rl.uniform(9, 16)
        if not near_other(z, u, 3.0, .5) and not on_way(z, u, 2.5, 3):
            with K(z).at(P0(z, u)) as g: floss(g, h, (PINK, (.55, .72, .98), (1.0, .82, .46), LILAC)[(k + (s > 0)) % 4], k); g.pool((0, h * .55, -h * .42), (ROSE, AQUA, AMBER, VIOL)[(k + (s > 0)) % 4], 1.6, 16)
            busy.append((cx(z) + u, z, 2.5))
for z, u in ((4500, 12), (4536, -15), (4576, 13), (4622, 28), (4634, -30), (4672, 26)):
    if any(q["z"] - 1 < z < q["z"] + 46 for q in SR.STEPS): u = math.copysign(max(abs(u), 40), u)
    p = seek(z, u, 1.8, 2.4, 14, name="floss")
    if p:
        with round_stand(*p, 1.0, 5) as g: floss(g, 8.5, (PINK, (.55, .72, .98), LILAC)[int(z) % 3], int(z)); g.pool((0, 5, -3.4), (ROSE, AQUA, VIOL)[int(z) % 3], 1.6, 15)

# ---- 10. the Mirror Maze -----------------------------------------------------------------------------------------------------------------------
n = 0
for k, z in enumerate(np.arange(4724, 5056, 9.0)):
    w_ = sorted(float(f(z)) for f in WAYS)
    for j, (u, face) in enumerate(((w_[0] - 13.5, 1), ((w_[0] + w_[1]) / 2, 0), ((w_[1] + w_[2]) / 2, 0), (w_[2] + 13.5, -1))):
        if (k + j) % 4 == 3 or (face and k % 2): continue  # gaps to change lanes through
        h = 7.0 + 2.6 * math.sin(k * 1.7 + j) ** 2; yaw = (38 if (k + j) % 2 else -38) if not face else -44 * face
        if on_way(z, u, 1.2, 4.2) or near_other(z, u, 1.6, .4): continue
        with K(z).at(P0(z, u, -.35), yaw, (rl.uniform(-2, 3), rl.uniform(-3, 3))) as g: mirror(g, h * .52, h, (.55 * math.sin(k * 2.3 + j), .50 + .20 * math.sin(k * 1.1 + 2 * j)), .10 * ((k + j) % 3 == 0), k + j)
        solid_box(z, u, yaw, h * .5, .7, 4.5); drift(K(z), h * .6, 2.6, .9, k + j, P0(z - .9, u, -.1), yaw); n += 1
        if (k + j) % 3 == 0: glow(z - 4, u, (VIOL, WARM, AQUA)[(k + j) // 3 % 3], 2.0, 17, 4)
say("mirrors", n)
for k, z in enumerate((4716.0, 5062.0)):  # the way in and the way out: a great glass on either side, a string of lamps between them
    for s in (-1, 1):
        with K(z, "l").at(P0(z, s * (fl(z) - 1), -.5), YAW_IN(s, 30)) as g: mirror(g, 11, 20, (.3 * s, .66), .0, k)
        solid_box(z, s * (fl(z) - 1), YAW_IN(s, 30), 10, 1.4, 7)
    chain(K(z, "l"), P0(z, -fl(z) + 1, 19), P0(z, fl(z) - 1, 19), 3.0, (VIOL, WARM, AQUA, WARM), 1.3, .16); glow(z, 0, VIOL, 3.0, 40, 13)

# ---- 11. the Great Cannon ------------------------------------------------------------------------------------------------------------------------
za, zb = 5330.0, 5394.0; a, b = P0(za, 0), P0(zb, 0); d_ = b - a; L = float(np.linalg.norm(d_)); R = frame(d_, (0, 1, 0)); R = R if R[0, 0] > 0 else R @ np.diag([-1, -1, 1]); sag_ = max(abs(gy(cx(z), z) - (a[1] + (b[1] - a[1]) * (z - za) / (zb - za))) for z in lin(za, zb, 12)); say("cannon, ground off its axis by", round(sag_, 2))
g = K((za + zb) / 2, "l")
with g.at(a, R=R): cannon_shell(g, 15.4, 13.6, L, 10.5); g.pool((0, 9, -9), AMBER, 3.0, 34); g.pool((0, 10, L + 8), WARM, 2.6, 34)
z, u, y, inn, out = tunnel([(za + .4, 0), (zb - .4, 0)], 10.6, 12.0, "canvas", (.13, .09, .10), 4.2, 1.6, False, False)
for i in range(1, len(z) - 1, 2):
    g = K(z[i]); mid = inn[i].mean(0); q = [p + (mid - p) * .04 for p in inn[i]]; g.pipe(q, .30, 6, "gold", (.9, .7, .5), False); g.row([p + (mid - p) * .04 for p in q], 1.0, (AMBER, ROSE)[i % 4 == 1], .12, 1, far=2); g.pool([cx(z[i]), y[i] + 6, z[i]], (AMBER, ROSE)[i % 4 == 1], 2.2, 17)
for s in (-1, 1):  # round it on the outside: leaning walls, so that nobody ends up on top; its wheels
    for i in range(len(z) - 1): q0, q1 = z[i], z[i + 1]; f = [P0(q0, s * 18.4, -.6), P0(q1, s * 18.4, -.6), P0(q1, s * 14.0, 9), P0(q0, s * 14.0, 9)]; N_ = np.cross(np.subtract(f[1], f[0]), np.subtract(f[3], f[0])); wall(q0).poly(f if N_[0] * s > 0 else f[::-1], "stone")
    m = P0(5356, s * 16.2);
    with K(5356, "l").at([m[0], a[1] + (b[1] - a[1]) * (5356 - za) / (zb - za) + 3.0, 5356]) as g: wheel_big(g, 9.2, REDP)
    solid_drum(5327, s * 13.4, 2.2, 8, turn=s * .6); BIG.append((5360, s * 13, 9)); foot(K(5362, "l"), 5362, s * 15.6, 5, 62, 0, top=gy(cx(5362) + s * 15.6, 5362) + 1.4, far=True)
p = np.array(RAILS["fuse"]["points"]); g = K(p[:, 2].mean()); n = len(p)  # the fuse: a tarred rope on iron forks, burning from its upper end
for i in range(0, n - 1, 12): Q = p[i:i + 13]; K(Q[:, 2].mean()).pipe(Q - [0, .13, 0], .15, 7, "canvas", (.55, .40, .26), i + 13 >= n or i == 0, twist=.7)
L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
for q in np.arange(1.2, L_[-1], 4.2):
    c = np.array([np.interp(q, L_, p[:, k]) for k in range(3)]); y = gy(c[0], c[2]); K(c[2]).turn([(.16, y - .6), (.10, y + .1), (.07, c[1] - .5), (.16, c[1] - .35), (.05, c[1] - .28)], 7, "steel", DARKP, (c[0], 0, c[2])); K(c[2]).lamp(c - [.0, .32, .0], (AMBER, ROSE)[int(q) % 2], .09, 1, (q / 12) % 1, 7)
c = p[0] - [0, .1, .4]; K(c[2]).lamp(c, (1.0, .62, .20), .42, 0, 0, 7); glow(p[0][2], 0, AMBER, 2.4, 14, 1.8)
d = deck["crates"]; e = deck_snow(d)
for z in np.arange(d["z0"] + 14, d["z1"] - 1, 5.0):  # powder crates carry the planks
    for q in (-.70, .0, .70):
        c = e(z, q); low_ = gy(c[0], z); hh = c[1] - .62 - low_; m = max(1, int(round(hh / 2.6)))
        if hh > 1.0:
            for j in range(m):
                with K(z).at([c[0], low_ - .25 + j * (hh + .25) / m, z], rl.uniform(-5, 5)) as g, g.at(scale=(hh + .25) / m / 2.5): crate(g, 2.5, tuple(np.array((.92, .70, .46)) * rl.uniform(.8, 1.15)), j == 0 and q != 0, int(z))
for k, (z, u) in enumerate(((5128, -26), (5150, 28), (5178, -30), (5210, 16), (5232, -12), (5262, 14), (5300, -11), (5296, 15), (5420, 2), (5424, -33))):
    if k % 2:
        q = seek(z, u, 4.2, 2.4, 14, name="shot")
        if q:
            with stand(*q, 0, 7, 7, 4, plinth=False) as g: shot_pile(g, 1.25, 3)
    else:
        q = seek(z, u, 2.8, 2.4, 14, name="crates")
        if q:
            with stand(*q, rl.uniform(-30, 30), 5, 3, 4) as g: crate(g, 2.4)
            with K(q[0]).at(P0(q[0], q[1] + 2.5, .1), 24) as g: crate(g, 2.0, (.80, .58, .40), seed=3)
for k, z in enumerate(np.arange(5104, 5452, 29.0)):  # stable lanterns on hooks along both sides, brass guns up on the banks
    for s in (-1, 1):
        q = seek(z, s * (fl(z) - 3), .5, 3, 10, .5, "torch")
        if q:
            with K(q[0]).at(P0(*q), 0 if s < 0 else 180) as g: lamp_post(g, 6.4, DARKP, colour=(AMBER, WARM)[k % 2]); solid_drum(*q, .35, 5, n=5)
            glow(q[0], q[1] - s * 6, (AMBER, ROSE)[k % 3 == 2], 2.0, 18, 4.5)

for k, z in enumerate(np.arange(5092, 5316, 18.0)):  # the guns of the salute line the run down to the great one
    for s in (-1, 1):
        q = seek(z, s * min(fl(z) - 6, 34 - .05 * (z - 5092)), 2.6, 3.0, 12, .8, "gun")
        if q:
            with K(q[0]).at(P0(*q, .05), 62 * s) as g: salute_gun(g, (REDP, BLUEP)[k % 2], k)
            solid_drum(*q, 1.8, 3); drift(K(q[0]), 5, 2.6, .8, k, P0(q[0] - 2.0, q[1], -.1))

for id_ in ("rein", "wire_l", "footlight", "swan_rail", "scoop"):  # the rails of steel down here
    p = np.array(RAILS[id_]["points"]); L_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); tint = dict(rein=REDP, wire_l=TEALP, footlight=PLUMP, swan_rail=(.95, .42, .60), scoop=YELP)[id_]; cols = dict(rein=[AMBER, WARM], wire_l=[AQUA, AMBER], footlight=[VIOL, WARM], swan_rail=[ROSE, WARM], scoop=[AMBER, ROSE])[id_]; k = max(1, len(p) // 14)
    for i in range(0, len(p) - 1, 14): Q = p[i:i + 15]; g = K(Q[:, 2].mean()); g.pipe(Q - [0, .07, 0], .08, 8, "gold", (1.1, 1.0, .9), i == 0 or i + 15 >= len(p)); g.pipe(Q - [0, .5, 0] * np.clip((Q[:, 1] - [gy(a, b) for a, _, b in Q])[:, None], 0, 1), .045, 5, "steel", tint, False); g.row(Q + [-.13, -.16, 0], .9, None, .07, 1, colours=cols); g.pool(Q[len(Q) // 2] + [0, 2, 0], cols[0], 1.3, 14)
    for q in np.arange(.8, L_[-1], 2.6): c = np.array([np.interp(q, L_, p[:, k]) for k in range(3)]); y = gy(c[0], c[2]); h = c[1] - y; K(c[2]).turn([(.10, -.5), (.10, h * .2), (.14, h * .28), (.07, h * .4), (.06, h * .75), (.12, h * .85), (.05, h - .08)], 7, "beam", tint, (c[0], y, c[2]))
d = deck["flipper"]; e = deck_snow(d)
for z in np.arange(d["z0"] + 12, d["z1"], 6.0): trestle(z, [e(z, q)[0] for q in (-.9, 0, .9)], e(z, 0)[1] - .55, (.60, .20, .18), brace=3.0)
busy.extend((cx(z) + u, z, r + 2) for z, u, r in BIG)
say("found no place", MISSED)
(OUT / "places.json").write_text(json.dumps(PLACES))
