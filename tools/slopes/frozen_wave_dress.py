"""The Frozen Wave: a storm sea frozen while it broke. The two great waves riders go through, breakers and swells along the way and on the skyline, chasms of green ice, ridges to ride;
the ship is in frozen_wave_ship.py, the harbour in frozen_wave_harbour.py, the long middle in frozen_wave_long.py. K: how far the finale has moved down. Run by frozen_wave_build.py inside the builder's own names.
Everything of ice is a grid of points: it knows its place on the picture (metres along the crest and up the face), its light sheet, and how thick the ice behind it is."""
exec(compile((ROOT / "tools/slope_caves.py").read_text(encoding="utf-8"), "slope_caves.py", "exec"))
exec(compile((ROOT / "tools/slopes/wild_kit.py").read_text(encoding="utf-8"), "wild_kit.py", "exec"))
LAMP_UV = (.7535, .8765)  # on this mountain's own sheet
SR = vc.S
K_, TOWARDS = vc.K, vc.CUT
moved_ = lambda z: z + K_ * (z > TOWARDS)  # numbers of the old finale
road = {r["id"]: r for r in SR.roads}
deck = {d["id"]: d for d in SR.DECKS}
FLAGS += [(.90, .12, .08), (.96, .74, .10), (.06, .22, .62), (.94, .94, .90)]
g_ = np.random.default_rng(17)
ICE = {i: [] for i in range(N)}  # pieces of one section: points, uv in metres, colour, normals, sheet, big
LACE = {i: [] for i in range(N)}  # the torn edge: points, uv, colour, normals
SPRAY = []  # drops that hang in the air: x, y, z, size
SUNV = np.array([-.5505, .4204, .7206])  # where the sun stands in this mountain's sky
_sun = Vector(B(SUNV)).normalized()
fbm = lambda a, b, s, k: noise(a, b, s, k) + .5 * noise(a, b, s * .45, k + 1) + .25 * noise(a, b, s * .2, k + 2)
ridge = lambda a, b, s, k: 1 - np.clip(np.abs(noise(a, b, s, k)) * 2.4, 0, 1)  # 1 along wandering lines, 0 between them
rim = lambda x, z: np.asarray(vc.rim(np.asarray(x, float), np.asarray(z, float)), float)
floor_ = lambda x, z: rim(x, z)


def open_sky(p):
    """1 where the sun gets past the mountain itself."""
    q = B(np.asarray(p, float).reshape(-1, 3))
    return np.array([bvh.ray_cast(Vector(v) + _sun * .8, _sun, 700)[0] is None for v in q], float).reshape(np.shape(p)[:-1])


def grid_normals(P, closed=False):
    a, b = np.gradient(P, axis=0), np.gradient(P, axis=1)
    if closed:
        b = np.roll(P, -1, 1) - np.roll(P, 1, 1)
        b[:, 0] = b[:, -1] = P[:, 1] - P[:, -2]
    n = np.cross(a, b)
    return n / (np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9)


def ice(P, uv, thick, foam, sun=1.0, out=None, hard=True, big=True, keep=None, closed=False):
    """One sheet of ice. P: points [along][across]; uv: metres; out(points): which way it looks. It is cut at the borders of the sections; the light runs on across them."""
    P = np.asarray(P, float)
    n, m = P.shape[:2]
    nr = grid_normals(P, closed)
    if (nr * out(P)).sum() < 0:
        nr, flip = -nr, True
    else:
        flip = False
    f3 = lambda q: np.broadcast_to(np.asarray(q, float), (n, m))
    along = np.array([0, 0, 1.0]) - nr * nr[..., 2:3]
    along /= np.linalg.norm(along, axis=-1, keepdims=True) + 1e-9
    up = np.cross(nr, along)
    dv = np.gradient(P, axis=1) * np.sign(np.gradient(uv[..., 1], axis=1))[..., None]
    left = ((up * dv).sum(-1) > 0) * 1.0
    left = np.broadcast_to((left.mean() > .5) * 1.0, (n, m)) if min(n, m) < 4 else left
    col = np.clip(np.stack([f3(thick), f3(foam), f3(sun), left], -1), 0, 1)
    K = np.arange(n * m).reshape(n, m)
    Q = np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1)
    ok = np.ones(Q.shape[:2], bool) if keep is None else keep
    # sheet of light: metres along and across, straightened
    s = np.concatenate([np.zeros((1, m)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=-1), 0)]).mean(1)
    t = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1).mean(0)
    L = np.stack(np.meshgrid(s, t, indexing="ij"), -1)
    cz = P[:, :, 2].reshape(-1)[Q].mean(-1)
    ck = np.clip((cz - ZB) // CH, 0, N - 1).astype(int)
    for i in np.unique(ck[ok]):
        q = Q[ok & (ck == i)]
        used, inv = np.unique(q, return_inverse=True)
        l_ = L.reshape(-1, 2)[used]
        l_ = l_ - l_.min(0)
        q = inv.reshape(-1, 4)
        ICE[i].append((P.reshape(-1, 3)[used], q[:, ::-1] if flip else q, uv.reshape(-1, 2)[used] / 16, col.reshape(-1, 4)[used], nr.reshape(-1, 3)[used], l_, big))
        k_ = q[:, ::-1] if flip else q  # riders feel the side they see
        tri = np.concatenate([k_[:, [0, 1, 2]], k_[:, [0, 2, 3]]])
        add(solid if hard else shade_only, ZB + i * CH + 50, P.reshape(-1, 3)[used], tri)
    return nr


def horn(p, d, L, r, bend=(0, 0, 0), thick=.15, foam=.8, sun=1.0, sides=5, rows=4, uv0=(0, 0), fat=.0, tip=.03, hard=False, big=False):
    """A finger of water: it leaves p along d, thins and bends."""
    d = np.asarray(d, float) / np.linalg.norm(d)
    M, t = frame(d, (0, 0, 1) if abs(d[1]) > .7 else (0, 1, 0)), np.linspace(0, 1, rows)
    a = np.linspace(0, 2 * np.pi, sides + 1)
    c = np.asarray(p, float) + d * (t * L)[:, None] + np.asarray(bend, float) * (t ** 2)[:, None] * L
    w = r * ((1 - t) ** .8 * (1 - tip) + tip + fat * np.exp(-((t - .82) / .12) ** 2))
    P = c[:, None] + (M[:, 0] * np.cos(a)[:, None] * 1.25 + M[:, 1] * np.sin(a)[:, None])[None] * w[:, None, None]
    uv = np.stack(np.broadcast_arrays(uv0[0] + a[None] * r * 2, uv0[1] + (t * L)[:, None]), -1)
    ice(P, uv, thick, foam, sun, lambda q: q - c[:, None], hard=hard, big=big, closed=True)
    return c


def lumps(v, r, seed):
    """A drop, a little out of round."""
    n = np.linspace(0, np.pi, 4)
    a = np.linspace(0, 2 * np.pi, 6)
    s = 1 + .16 * np.sin(a * 2 + seed)
    P = np.asarray(v) + r * np.stack(np.broadcast_arrays(np.sin(n)[:, None] * np.cos(a) * s, np.cos(n)[:, None] * 1.2, np.sin(n)[:, None] * np.sin(a) * s), -1)
    ice(P, np.stack(np.broadcast_arrays(a[None] * r, n[:, None] * r), -1), .1, .7, 1.0, lambda q: q - np.asarray(v), hard=False, big=False)


hump = lambda z0, z1, p=.6: lambda z: np.clip(np.sin(np.pi * np.clip((z - z0) / (z1 - z0), 0, 1)), 0, 1) ** p
CURLS = []


EDGES_ = []  # crest lines a rider can grind, for the count at the end


def sharp_crest(O, lo, hi, seed=0, lift=.24, least=.45, drop=.32):
    """The skin of a frozen wave drawn up into one clean edge along its highest line: what is drawn is what a board lands on, so tools/EdgeBuild.cs finds it and it grinds like a rail.
    O: points [down the hill][across]; the highest line lies between the columns lo and hi. The edge runs even, never below the ice under it, and melts into the wave at both ends.
    Returns the new skin (two columns more), a function that brings any other [n][m] sheet along, and the column of the edge; or nothing if the wave is too short."""
    O = np.asarray(O, float)
    n, m = O.shape[:2]
    at = lo + O[:, lo:hi, 1].argmax(1).astype(float)
    rows = np.arange(n)
    raw = O[rows, at.astype(int)]
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(raw[:, [0, 2]], axis=0), axis=1))])
    high = raw[:, 1] - rim(raw[:, 0], raw[:, 2])
    ok = np.flatnonzero(high > least)
    if len(ok) < 5 or s[ok[-1]] - s[ok[0]] < 11:
        return None
    g = lambda r: (lambda w: w / w.sum(1, keepdims=True))(np.exp(-.5 * ((s[:, None] - s[None]) / r) ** 2))
    at = np.clip(g(3.0) @ at, lo, hi - 1)
    j0 = int(np.clip(round(float(np.median(at))), max(lo, 1), min(hi - 1, m - 2)))
    at = np.clip(at, .55, m - 1.55)

    def pick(a, c):
        c = np.clip(c, 0, m - 1)
        e = np.minimum(c.astype(int), m - 2)
        w = (c - e)
        r = np.arange(n)[:, None] if c.ndim > 1 else np.arange(n)
        w = w[..., None] if a.ndim > 2 else w
        return a[r, e] * (1 - w) + a[r, e + 1] * w

    line = pick(O, at)
    step = np.linalg.norm(pick(O, at + .5) - pick(O, at - .5), axis=1) + 1e-6
    side_ = np.minimum(.5, .30 / step)
    col = np.arange(m)
    new = np.concatenate([col[None, :j0] * (at / j0)[:, None], (at - side_)[:, None], at[:, None], (at + side_)[:, None], at[:, None] + (col[None, j0 + 1:] - j0) * ((m - 1 - at) / (m - 1 - j0))[:, None]], 1)
    new[:, j0 - 1] = np.minimum(new[:, j0 - 1], new[:, j0] - .02) if j0 > 1 else new[:, j0 - 1]
    new[:, j0 + 3] = np.maximum(new[:, j0 + 3], new[:, j0 + 2] + .02) if j0 + 3 < m + 1 else new[:, j0 + 3]
    G = pick(O, new)
    c = j0 + 1
    lin = line[:1] + (line[-1:] - line[:1]) * (s / s[-1])[:, None]  # smoothed without pulling in its ends
    p = lin + g(2.6) @ (line - lin)
    top = np.maximum(raw[:, 1], line[:, 1])
    y = np.where(np.abs(s[:, None] - s[None]) < 1.6, top[None], -1e9).max(1)
    ly = y[0] + (y[-1] - y[0]) * s / s[-1]
    y = ly + g(2.6) @ (y - ly)
    p[:, 1] = y + lift + min(.5, max(0.0, float((top - y).max())))
    f = smooth(s[ok[0]] - .3, s[ok[0]] + 2.4, s) * (1 - smooth(s[ok[-1]] - 2.4, s[ok[-1]] + .3, s))
    by = (p - line) * f[:, None]
    for e in range(m + 2):  # the ice beside it comes along, less and less
        w = (1, 1, .6, .25)[abs(e - c)] if abs(e - c) < 4 else 0
        if w and 0 < e < m + 1:
            G[:, e] += by * w
    for e in (c - 2, c - 1, c + 1, c + 2):
        if 0 < e < m + 1:
            G[:, e, 1] = np.minimum(G[:, e, 1], G[:, c, 1] - drop * f)
    EDGES_.append(G[f > .5, c])
    return G, lambda a: pick(np.broadcast_to(np.asarray(a, float), (n, m)), new), c


def wave(z0, z1, u, W, H, reach, side=1, cell=1.7, seed=0, claws=1.0, hard=True, back=1.7, lace=True, spray=1.0, ribs=1.0, skew=None, rough=1.0, clear=None, mark=None):
    """Water at the moment it breaks. side 1: it stands on the left and throws itself to the right.
    u: its middle (the way, for one that is ridden through), W, H: half width and height of the hollow, reach: how far round it has come in half circles; under .5 it is still a swell. All may follow z.
    The face is an almond, the lip is thrown and falls, thin as a hand at its edge; the back runs out long into the hill."""
    r_ = np.random.default_rng(seed + 90)
    n = max(7, int((z1 - z0) / cell) + 1)
    zc = np.linspace(z0, z1, n)
    F = lambda q: np.broadcast_to(q(zc) if callable(q) else q, n).astype(float)
    U, Wz, Hz, R = F(u), F(W), F(H), F(reach)
    ax = vc.centre(zc) + U
    k = max(1, int(22 / cell)) | 1
    flo = rim(ax, zc)
    flo = np.convolve(np.pad(flo, k // 2, "edge"), np.ones(k) / k, "valid") if n > k else flo
    size = (Hz / 26)[:, None]
    # ---- the face
    m = max(9, int(2.2 * (Wz.max() + Hz.max()) / 2 / cell * 1.15) + 1)
    s = np.linspace(0, 1, m) ** .92
    S_, Z_ = np.meshgrid(s, zc)
    run = np.cumsum(np.ones((n, m)) * cell, 1)
    # claws: where the wandering ribs of the face reach the edge it runs out into fingers
    wob = 2.2 * noise(run, Z_, 13, seed + 2) * S_
    rib = (.62 * ridge(Z_ + wob, run * .16, 6.2, seed + 3) + .38 * ridge(Z_ + wob, run * .22, 2.9, seed + 4)) ** 1.3
    tongue = (rib[:, -1] ** 1.4 * 1.0 + .8 * np.clip(noise(zc, zc * 0, 15, seed + 6), 0, 1)) * claws
    thrown = smooth(.40, .62, R)[:, None]
    A0 = -.10 * np.pi
    A = A0 + S_ * (R[:, None] * np.pi - A0) + (S_ ** 6) * (tongue[:, None] * 2.6 * size / np.maximum(Wz[:, None], 3)) * thrown

    def prof(A):
        """Hollow: up to the crest a leaning ellipse, past it water in free fall."""
        w = np.clip((A - .5 * np.pi) / (.5 * np.pi), 0, 2)
        xi = np.where(A < .5 * np.pi, -np.cos(A) * Wz[:, None], Wz[:, None] * 1.12 * w)
        y = np.where(A < .5 * np.pi, np.sin(A) * Hz[:, None], Hz[:, None] * (1 - .16 * w - .52 * w ** 2))
        lean = .10 * Wz[:, None] * np.clip(y / Hz[:, None], 0, 1) ** 2 * thrown
        return xi + lean, y
    xi, y = prof(A)
    deep = (.16 * np.minimum(1, size + .15) + .62 * smooth(.25, .9, S_) * size) * ribs  # threads stand out more and more towards the lip
    e = np.gradient(xi, axis=1), np.gradient(y, axis=1)
    l_ = np.hypot(*e) + 1e-6
    nx, ny = e[1] / l_, -e[0] / l_  # into the hollow
    bulge = rough * (.9 * noise(run, Z_, 17, seed + 8) + .35 * noise(run, Z_, 6.5, seed + 9)) * np.minimum(1.2, size + .12) * smooth(0, .15, S_)
    xi, y = xi + nx * (rib * deep + bulge), y + ny * (rib * deep + bulge)
    fall = r_.uniform(-.2, .2)
    drift = (.10 + .05 * noise(zc, zc * 0, 30, seed + 5))[:, None] * Hz[:, None] * S_ ** 3 * thrown + fall * S_ ** 8  # the lip runs ahead down the line
    X = lambda xi, y, d: np.stack([ax[:, None] + side * xi, flo[:, None] + y, Z_[:, :1] * 0 + zc[:, None] + d], -1)
    I = X(xi, y, drift)
    up_face = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(I, axis=1), axis=-1), 1)], 1)
    uv = np.stack([np.broadcast_to(zc[:, None], (n, m)), up_face + seed * 3.1], -1)
    thick_ = np.clip((1 - S_) ** 1.15 * 1.08 + .02, 0, 1) * np.clip(size ** .55, .22, 1) + .10 * (1 - thrown)
    foam_ = .12 + .85 * smooth(.86, 1.0, S_) * thrown + .30 * smooth(.16, .0, S_) + .22 * rib * smooth(.35, .9, S_) + .22 * np.clip(noise(Z_, run, 26, seed + 12), 0, 1) + .5 * (1 - thrown) * smooth(.8, 1, S_)
    far_ = not spray  # one of the skyline: seen from afar, so its foam is broad and its ribs are deep
    if far_:
        foam_ = foam_ + (.62 * smooth(.50, .92, S_) * (.35 + .9 * rib) + .30 * smooth(.45, .75, rib) * smooth(.15, .6, S_)) * smooth(.2, .7, size)
    if mark:  # something hangs in the ice
        thick_, foam_ = mark(Z_, y, np.broadcast_to(thick_, (n, m)), np.broadcast_to(foam_, (n, m)))
    # does the sun stand on its other side
    p = I - np.stack([side * nx, ny, nx * 0], -1) * (2.5 + 3 * thick_)[..., None]
    st = (slice(None, None, 3), slice(None, None, 3))
    o = open_sky(p[st])
    shine_ = np.array([np.interp(np.arange(m), np.arange(m)[::3], q) for q in o])
    shine_ = np.array([np.interp(np.arange(n), np.arange(n)[::3], q) for q in shine_.T]).T
    axis = np.stack([ax, flo + Hz * .42, zc], -1)
    above = I[..., 1] - rim(I[..., 0], I[..., 2])
    vis = lambda a: np.maximum.reduce([a[:-1, :-1], a[1:, :-1], a[1:, 1:], a[:-1, 1:]]) > -.8
    ice(I, uv, thick_, foam_, shine_, lambda q: axis[:, None] - q, hard=hard, keep=vis(above))
    # ---- the back: from the lip up over the crest, then a long slope into the hill
    q = np.linspace(0, 1, max(8, int(m * .55)))
    Ab = np.minimum(.44 * np.pi, R * np.pi * .86)
    Ao = A[:, -1:] + (Ab[:, None] - A[:, -1:]) * q
    xo, yo = prof(Ao)
    e = np.gradient(xo, axis=1), np.gradient(yo, axis=1)
    l_ = np.hypot(*e) + 1e-6
    ox, oy = e[1] / l_, -e[0] / l_
    zz = np.broadcast_to(zc[:, None], xo.shape)
    ro = .5 * ridge(zz + 2 * noise(q * 20, zz, 9, seed + 2), q * 3, 5.5, seed + 13)
    th = (.10 + (.3 + 1.9 * q ** 1.3) * np.minimum(1.1, size + .1)) + (ro * .55 + .45 * noise(zz, q * 30, 8, seed + 14)) * size * smooth(0, .3, q)
    flip = np.sign((ox * (xo - 0) + oy * (yo - Hz[:, None] * .4)).mean())
    xo, yo = xo + flip * ox * th, yo + flip * oy * th
    t = np.linspace(0, 1, max(5, int(back * Hz.max() / cell / 1.6)))[1:]
    xb, yb = xo[:, -1:], yo[:, -1:]
    D = back * np.maximum(Hz[:, None], 3)
    xs = xb - D * t
    wx = ax[:, None] + side * xs
    g_rel = rim(wx, np.broadcast_to(zc[:, None], wx.shape)) - flo[:, None] - 1.6
    ys = yb * (1 - t) ** 1.25 * (1 + .10 * noise(xs, np.broadcast_to(zc[:, None], xs.shape), 13, seed + 15))
    ys = np.maximum(ys, g_rel * smooth(.55, 1, t) + ys * (1 - smooth(.55, 1, t)))
    ys[:, -1] = g_rel[:, -1]
    xo, yo = np.concatenate([xo, xs], 1), np.concatenate([yo, ys], 1)
    d_o = np.concatenate([drift[:, -1:] * (1 - q) ** 2.4, np.zeros((n, len(t)))], 1)
    O = X(xo, yo, d_o)
    O[:, 0] = I[:, -1]
    qo = np.concatenate([q, 1 + t])
    if hard and spray and Hz.max() < 19:  # one can jump onto its low upper end and grind it all the way
        edge_ = sharp_crest(O, 0, len(q) + 1, seed + 60)
        if edge_:
            O, qo = edge_[0], edge_[1](qo)
    dist = np.concatenate([np.zeros((n, 1)), np.cumsum(np.linalg.norm(np.diff(O, axis=1), axis=-1), 1)], 1)
    tk = np.clip(np.broadcast_to(.05 + .30 * np.clip(qo, 0, 1) + .6 * np.clip(qo - 1, 0, 1), dist.shape) * np.clip(size ** .5, .25, 1), 0, 1)
    fo = np.broadcast_to(.95 - .55 * smooth(.05, .8, qo) - .15 * smooth(1, 1.6, qo), dist.shape) + .25 * noise(zz[:, :1] + 0 * dist, dist, 9, seed + 16)
    above = O[..., 1] - rim(O[..., 0], O[..., 2])
    low = axis - np.array([0, 60.0, 0]) * .2
    ice(O, np.stack([np.broadcast_to(zc[:, None], dist.shape), seed * 3.1 - dist], -1), tk, fo, open_sky(O[::4, ::4]).mean(), lambda p_: p_ - low[:, None], hard=hard, keep=vis(above))
    # ---- both ends, where the ice shows how thick it is
    for row in (0, n - 1):
        if Hz[row] < 1.2 and R[row] < .5:
            continue
        a = I[row]
        b = np.stack([np.interp(np.linspace(0, 1, m), np.linspace(0, 1, O.shape[1]), O[row, ::-1, k]) for k in range(3)], -1)
        mid = a * .5 + b * .5 + np.array([0, 0, (-1 if row == 0 else 1) * .8]) * np.minimum(1, np.linalg.norm(a - b, axis=1) / 3)[:, None] * (1 + noise(up_face[row], up_face[row] * 0, 5, seed + 17))[:, None]
        E = np.stack([a, mid, b])
        d_ = np.concatenate([[0], np.linalg.norm(a - mid, axis=1).mean()[None], np.linalg.norm(a - b, axis=1).mean()[None]])
        ice(E, np.stack(np.broadcast_arrays(d_[:, None], up_face[row]), -1), .55, .35, .8, lambda q, s_=(-1.0 if row == 0 else 1.0): np.zeros_like(q) + [0, 0, s_], hard=hard)
    # ---- what flies off the edge
    tip, tan = I[:, -1], I[:, -1] - I[:, -3]
    tan /= np.linalg.norm(tan, axis=1, keepdims=True) + 1e-9
    if claws and spray:  # not for those on the skyline
        z = z0 + 1.5
        while z < z1 - 1.5:
            j = int((z - z0) / (z1 - z0) * (n - 1))
            sc = float(size[j, 0]) ** .7 * float(thrown[j, 0])
            z += r_.uniform(1.3, 3.4) * max(cell / 1.7, .8)
            if sc < .16 or rib[j, -1] < .30 and r_.random() < .6:
                continue
            L, w = r_.uniform(1.6, 5.0) * sc, r_.uniform(.20, .46) * sc + .05
            d = tan[j] + np.array([side * r_.uniform(-.1, .5), -r_.uniform(.0, .5), r_.uniform(-.2, .55)])
            bend = np.array([-side * r_.uniform(.1, .55), -r_.uniform(.1, .6), r_.uniform(-.1, .3)])
            kw = dict(uv0=(z * 1.0, up_face[j, -1]), sun=float(shine_[j, -1]))
            c = horn(tip[j] - tan[j] * w * 2.2, d, L, w, bend, **kw)
            for _ in range(int(r_.integers(1, 3))):  # it splits, and splits again
                q0 = c[int(r_.integers(1, 3))]
                horn(q0, d + r_.normal(0, .55, 3), L * r_.uniform(.35, .7), w * r_.uniform(.4, .62), bend * r_.uniform(.6, 1.8), rows=3, sides=4, **kw)
            for _ in range(int(r_.integers(1, 5))):
                lumps(c[-1] + (d / np.linalg.norm(d) + bend * .8) * r_.uniform(.15, 1.6) * L * .8 + r_.normal(0, .28, 3) * L * .5, r_.uniform(.05, .19) * (sc + .2), seed)
    if far_ and Hz.max() > 8:  # its crest is broken: teeth, tilted blocks, and rubble that came down before it froze
        z = z0 + 4
        while z < z1 - 4:
            j = int((z - z0) / (z1 - z0) * (n - 1))
            h = float(Hz[j])
            z += r_.uniform(.26, .62) * max(h, 9)
            if h < 5:
                continue
            for _ in range(int(r_.integers(1, 3))):
                L = h * r_.uniform(.11, .34)
                d = tan[j] * r_.uniform(.2, 1.0) + np.array([side * r_.uniform(-.3, .5), r_.uniform(.1, 1.1), r_.uniform(-.7, .7)])
                p = tip[j] + (O[j, min(3, O.shape[1] - 1)] - tip[j]) * r_.uniform(0, .9) + [0, -L * .18, r_.uniform(-2, 2)]
                horn(p, d, L, L * r_.uniform(.16, .30), (-side * r_.uniform(0, .3), -r_.uniform(0, .45), 0), .16, .62, sun=float(shine_[j, -1]), sides=4, rows=3, tip=r_.choice([.04, .35]), uv0=(z, 0), big=True)
            if r_.random() < .55:
                L, a = h * r_.uniform(.10, .22), I[j, int(m * .06)] + [side * r_.uniform(0, .5) * h, 0, r_.uniform(-3, 3)]
                a[1] = float(rim(a[0], a[2])) - L * .25
                horn(a, (r_.uniform(-.8, .8), r_.uniform(.25, 1.0), r_.uniform(-.8, .8)), L, L * r_.uniform(.28, .42), (0, 0, 0), .5, .35, sides=4, rows=2, tip=.72, uv0=(z, 3), big=True)
    if lace:  # a torn veil that hangs from the edge
        rows = np.linspace(0, 1, 5)
        hang = (1.6 + 2.6 * np.clip(noise(zc, zc * 0, 11, seed + 21) + .35, 0, 1)) * size[:, 0] * thrown[:, 0]
        V = tip[:, None] - tan[:, None] * .05 + (tan[:, None] * rows[:, None] + np.array([0, -.42, .10]) * (rows ** 2)[:, None]) * hang[:, None, None]
        V[..., 0] += side * .25 * noise(V[..., 2], V[..., 1], 3.0, seed + 22) * rows
        for i in range(N):
            cz = (zc[:-1] + zc[1:]) / 2
            c_ = np.flatnonzero((np.clip((cz - ZB) // CH, 0, N - 1) == i) & (hang[:-1] > .35))
            if len(c_):
                K = np.arange(n * 5).reshape(n, 5)
                q = np.concatenate([np.stack([K[c_, j], K[c_ + 1, j], K[c_ + 1, j + 1], K[c_, j + 1]], 1) for j in range(4)])
                nr = grid_normals(V)
                col = np.stack([np.broadcast_to(rows, (n, 5)), np.broadcast_to(shine_[:, -1:], (n, 5)), np.zeros((n, 5)), np.ones((n, 5))], -1)
                uvl = np.stack([np.broadcast_to(zc[:, None], (n, 5)) / 9, up_face[:, -1:] / 9 + rows * hang[:, None] / 9], -1)
                LACE[i].append((V.reshape(-1, 3), q, uvl.reshape(-1, 2), col.reshape(-1, 4), nr.reshape(-1, 3)))
    for _ in range(int((z1 - z0) * 3.2 * spray)):  # and dust of ice that stayed in the air under it
        j = int(r_.integers(0, n))
        sc = float(size[j, 0] * thrown[j, 0])
        if sc > .1:
            far = r_.exponential(.45)
            q = tip[j] + tan[j] * far * 9 * sc + np.array([side * r_.normal(.2, .6), -r_.exponential(.55) * 7 * far - r_.normal(0, .6), r_.normal(.5, 1.4)]) * sc * 1.5
            SPRAY.append([*q, r_.uniform(.02, .07) * (1 + 1.6 * (r_.random() < .10)) * (.6 + sc)])
    for i in range(0, n, max(1, int(8 / cell))):
        busy.append((ax[i] - side * Wz[i], zc[i], 5 + .4 * Hz[i]))
    CURLS.append((z0, z1, u, Wz.max(), Hz.max(), side))
    return I, O


def turned(yaw, pitch=0.0, roll=0.0):
    a, b = math.radians(pitch), math.radians(roll)
    return rot_y(yaw) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]) @ np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1.0]])


# ---- the great wave: it stands up out of the sea, throws itself over the way and breaks ----------
rise = lambda z: smooth(292, 380, z) * (1 - .55 * smooth(590, 668, z))
wave(292, 668, road["barrel"]["u"], lambda z: 15 + 13 * rise(z), lambda z: 5 + 28 * rise(z), lambda z: .30 + .53 * smooth(300, 372, z) - .16 * smooth(610, 668, z), 1, 2.35, seed=5, back=2.1)
for z in range(356, 640, 40):  # daylight that soaks through the crest
    lamp(z, float(road["barrel"]["u"](z)) - 11, 15, 30, 46)
    lamp(z + 20, float(road["barrel"]["u"](z)) + 3, 24, 16, 34)
# ---- the second, the other way round ------------------------------------------------------
rise2 = lambda z: smooth(1134, 1178, z) * (1 - .5 * smooth(1276, 1322, z))
wave(1134, 1322, road["green"]["u"], lambda z: 12 + 9 * rise2(z), lambda z: 4 + 20 * rise2(z), lambda z: .32 + .51 * smooth(1138, 1180, z) - .14 * smooth(1290, 1322, z), -1, 1.95, seed=8, back=1.9)
for z in range(1172, 1306, 34):
    lamp(z, float(road["green"]["u"](z)) + 8, 11, 24, 36)

# ---- breakers along both sides: each one a wave of its own, caught at another moment ----------------
near_way = lambda z, u, room: any(abs(u - float(f(z))) < room for f in WAYS)
HOLD = [(292, 668, -80, 0), (1134, 1322, 0, 80), (640, 960, -60, -16), (755, 905, 14, 60), (2430, 2890, -130, -40), (2430, 2890, 40, 130), (3030, 3710, -130, -20), (3030, 3710, 20, 130), (4330, 4630, 10, 130),
        (4260, 4445, -130, -40), (4560, 4750, -130, -40), (4255, 4350, 40, 130), (4630, 4765, 40, 130)]  # the great waves' and the ship's own ground
SMALL = (  # z0, length, where its hollow lies, height, how far it has come, side
    (52, 74, -36, 9, .74, 1), (70, 92, 38, 12, .80, -1), (138, 40, -40, 7, .60, 1), (188, 98, -46, 15, .80, 1), (196, 84, 47, 13, .78, -1), (286, 74, 52, 14, .70, -1),
    (392, 96, 58, 16, .78, -1), (505, 84, 50, 13, .80, -1), (596, 78, 55, 15, .72, -1), (672, 70, -50, 13, .78, 1), (676, 64, 58, 12, .64, -1),
    (905, 74, 56, 15, .80, -1), (925, 80, -52, 14, .80, 1), (1046, 84, -48, 17, .82, 1), (1050, 76, 50, 15, .78, -1), (1150, 92, -56, 16, .76, 1), (1250, 70, -54, 13, .80, 1),
    (1326, 44, 46, 12, .62, -1), (1328, 42, -44, 12, .66, 1), *((a + K_, *q) for a, *q in ((1326, 44, 46, 12, .62, -1), (1328, 42, -44, 12, .66, 1), (1398, 90, -50, 17, .82, 1), (1402, 86, 52, 16, .80, -1), (1500, 74, -54, 14, .78, 1), (1496, 80, 56, 15, .80, -1))))
for k, (a, L, u, h, r, side) in enumerate(SMALL):
    q = hump(a - 3, a + L + 3, .62)
    lean = g_.uniform(-.07, .07)
    wave(a, a + L, lambda z, u=u, a=a, L=L, lean=lean: u + lean * (np.asarray(z, float) - a - L / 2), lambda z, h=h, q=q: h * (.45 + .45 * q(z)), lambda z, h=h, q=q: h * (.12 + .88 * q(z)), lambda z, r=r, q=q: .34 + (r - .34) * q(z) ** .8, side, 2.9, seed=100 + k * 7, back=2.4, spray=.35)
# ---- the chop between them: knee to man high crests beside the lines, and splashes that froze as they stood up
g_c = np.random.default_rng(23)
on_deck = lambda z, u, room: any(d["z0"] - 14 < z < d["z1"] + 14 and abs(u - float(d["u"](min(max(z, d["z0"]), d["z1"])))) < d["w"] + room for d in deck.values())
free = lambda z, u, room, L=0: not any(near_way(q, u, room) or on_deck(q, u, room * .6) for q in (z - L / 2, z, z + L / 2)) and not any(abs(z - e["lip"]) < 34 or -4 < z - e["lip"] < 26 for e in vc.CRACKS) and not (640 < z < 905 and abs(u) < 60)
n_c = 0
for z in np.concatenate([np.arange(66, 1330, 13.0), np.arange(1360, 1830, 34.0), np.arange(4830, 1560 + K_, 13.0)]):  # the middle has its own
    for _ in range(6):
        u, L, h = g_c.uniform(9, 40) * g_c.choice([-1, 1]), g_c.uniform(9, 19), g_c.uniform(1.3, 2.9)
        if free(z, u, 7.0 + h * .9, L) and free(z, u - np.sign(-u) * 2.2 * h, 5.5 + h * .5, L):  # its back runs out long, that must stay off the lines too
            side = 1 if u < 0 else -1
            q = hump(z - L / 2 - 1, z + L / 2 + 1, .7)
            wave(z - L / 2, z + L / 2, lambda zq, u=u, z=z, t=g_c.uniform(-.25, .25): u + t * (np.asarray(zq, float) - z), lambda zq, h=h, q=q: h * (.35 + .5 * q(zq)), lambda zq, h=h, q=q: h * (.12 + .88 * q(zq)), lambda zq, q=q, r=g_c.uniform(.6, .84): .34 + (r - .34) * q(zq), side, 1.45, seed=900 + n_c * 3, claws=.7, back=2.4, lace=False, spray=.15, rough=.8)
            n_c += 1
            break
n_s = 0
for z in np.concatenate([np.arange(80, 1330, 31.0), np.arange(1400, 1560, 31.0) + K_]):  # a drop as big as a cart fell in, and the crown it threw stands
    for _ in range(8):
        u = g_c.uniform(8, 38) * g_c.choice([-1, 1])
        if free(z, u, 7.0):
            c, r0, h = X3(z, u, -.3), g_c.uniform(.9, 1.9), g_c.uniform(1.6, 4.2)
            for e in range(int(6 + r0 * 4)):
                a = e * 2.4 + g_c.uniform(-.3, .3)
                o = np.array([math.cos(a), 0, math.sin(a)])
                L = h * g_c.uniform(.35, 1.0)
                t = horn(c + o * r0 * g_c.uniform(.3, 1), o * g_c.uniform(.15, .55) + [0, 1.0, 0], L, .10 + .11 * L, o * g_c.uniform(.0, .5) - [0, g_c.uniform(0, .35), 0], uv0=(z + e, u), thick=.12, foam=.75, sun=1.0, rows=4, sides=5)
                if L > 1.6:
                    lumps(t[-1] + o * .3 + [0, .35, 0], g_c.uniform(.06, .16), n_s)
            n_s += 1
            break
say("chop", n_c, "splashes", n_s)
# ---- and the sea behind them: high swells one after another, up to the skyline ------------------------
k = 0
for side in (1, -1):
    for row, (u0, h0, step) in enumerate(((88, 17, 92), (128, 25, 128), (172, 33, 170))):
        z = -40.0 + row * 37 + (0 if side > 0 else 50)
        while z < END - 40:
            L, h, k = step * g_.uniform(1.0, 1.45), h0 * g_.uniform(.75, 1.25), k + 1
            z1 = min(z + L, END + 10)
            u, r, q = -side * (u0 + g_.uniform(-9, 9)), g_.choice([.56, .74, .80, .86]), hump(z - 6, z1 + 6, .7)
            if not (row == 0 and any(a - 10 < (z + z1) / 2 < b + 10 and lo < u + side * h0 < hi for a, b, lo, hi in HOLD)):
                wave(z, z1, lambda zq, u=u, z=z, s=g_.uniform(-.12, .12): u + s * (np.asarray(zq, float) - z), lambda zq, h=h, q=q: h * (.5 + .3 * q(zq)), lambda zq, h=h, q=q, w=g_.uniform(.10, .24), f=g_.uniform(.05, .11): h * (.08 + .92 * q(zq)) * (1 + w * np.sin(np.asarray(zq, float) * f)), lambda zq, r=r, q=q: .32 + (r - .32) * q(zq) ** .7, side,
                     (4.8, 6.8, 9.0)[row], seed=400 + k * 5, claws=.55, hard=False, back=2.2, lace=False, spray=0, ribs=2.6, rough=1.7)
            z += L * g_.uniform(.72, .9)
say("waves", len(CURLS), "ice faces", sum(len(p[1]) for s in ICE.values() for p in s) * 2)


# ---- chasms, ridden ice ------------------------------------------------------------------
def chasm(c, deep=34.0, seed=0, step=2.2):
    """Both walls of a crack: snow on the edge, green ice under it in ledges and flutes, black water far down."""
    n = max(8, int((c["b"] - c["a"]) / step))
    near, far = walk(c, n)
    if len(near) > 3:  # both ends run together under the snow, so nothing stays open there
        for at, to in ((0, 1), (-1, -2)):
            m, n_ = (near[at] + far[at]) / 2, (near[to] + far[to]) / 2
            m = m + (m - n_) / np.linalg.norm(m - n_) * 1.5 - [0, .7, 0]
            near.insert(0, m) if at == 0 else near.append(m)
            far.insert(0, m) if at == 0 else far.append(m)
    for k in range(len(near) - 1):
        if np.linalg.norm((near[k + 1] - near[k])[[0, 2]]) < step * 4:
            q = [near[k], near[k + 1], far[k + 1], far[k]]
            mid = np.mean(q, 0) * [1, 0, 1]
            turn_to(props[chunk(near[k][2])], [mid + (p * [1, 0, 1] - mid) * 1.08 + [0, p[1] - deep + 1.5, 0] for p in q], (0, 1, 0), "steel", (.0, .004, .006))
    for sd, (line, other) in enumerate(((near, far), (far, near))):
        P, Q = np.array(line), np.array(other)
        into = (Q - P) * [1, 0, 1]
        wide = np.linalg.norm(into, axis=1, keepdims=True)
        into /= wide + 1e-6
        into[0], into[-1] = into[1], into[-2]
        rows = np.array([.0, .5, 1.4, 2.8, 4.6, 7.0, 10.0, 14.0, 20.0, deep])
        t = np.arange(len(P)) * step
        T, Y_ = np.meshgrid(t, rows)
        out = .22 + (1.0 * noise(T, Y_, 6.5, seed + sd) + .5 * ridge(T, Y_ * .15, 3.4, seed + 3 + sd)) * np.minimum(1, Y_ / 2.5) + .7 * smooth(.3, 1.0, Y_) * np.exp(-Y_ / 5) + .8 * ridge(T * .2, Y_, 5, seed + 9) * smooth(2, 5, Y_)
        out = np.minimum(np.maximum(out, .12), wide[:, 0] * .30)
        S_ = P[None] + into[None] * out[..., None] - np.stack([Y_ * 0, Y_ - .06 * (Y_ == 0), Y_ * 0], -1)
        ice(S_, np.stack([T, -Y_ + seed], -1), np.clip(.05 + Y_ / 15, 0, 1), np.clip(.85 - Y_ / 5, .10, 1), np.clip(.75 - Y_ / 12, 0, 1), lambda p, i=into: np.broadcast_to(i[None], p.shape), hard=False)


for k_, c in enumerate(vc.CRACKS):
    chasm(c, seed=61 + k_ * 3, step=2.2 if c["b"] - c["a"] > 20 else 1.5)
    lamp(c["z"] + c["w"] / 2, (c["a"] + c["b"]) / 2, -6, 14, 26)


def bridge(d, belly=5.0, thin=1.3, step=2.2, seed=0, root=(.35, .75)):
    """A tongue of ice to ride up: snow on top, green and fluted at its sides, carried by a thick root and thin where it ends in the air."""
    zz = np.linspace(d["z0"], d["z1"], int((d["z1"] - d["z0"]) / step) + 1)
    q = np.linspace(-1, 1, 9)
    top = np.stack([np.stack([vc.centre(z) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + SR.deck_bank(d, q, z), np.full(9, z)], -1) for z in zz])
    for i in range(len(zz) - 1):
        for j in range(8):
            f = [top[i, j], top[i + 1, j], top[i + 1, j + 1], top[i, j + 1]]
            0 < j < 7 and turn_to(props[chunk(zz[i])], f, (0, 1, 0), "snow", (.98, 1, 1), f[1] - f[0]), turn_to(walls[chunk(zz[i])], f, (0, 1, 0), "stone")
    for sd in (-1, 1):  # both its sides stand up as small waves of clear ice, snow on their crowns
        s = np.linspace(0, 1, 6)
        z_ = np.linspace(d["z0"], d["z1"], int((d["z1"] - d["z0"]) / 1.5) + 1)
        a = np.clip((z_ - d["z0"]) / 12, 0, 1)[:, None]
        T, Q = np.broadcast_to(z_[:, None], (len(z_), 6)), 1 - (.25 * (1 - s))
        rb = ridge(T + 1.5 * noise(T, Q * 9, 11, seed + 4), Q * 2, 2.6, seed + 5)
        x = np.array([[float(d["u"](z)) for z in z_]]).T + sd * (Q * d["w"] + rb * .22 * s ** 2)
        y = np.array([float(d["y"](z)) + SR.deck_bank(d, Q, z) for z in z_]) - rb * .10 * (s > 0)
        tall = (.55 + .75 * np.clip(noise(z_, z_ * 0, 13, seed + 6) + .4, 0, 1.2) + .30 * rb[:, -1])[:, None] * a
        X_ = np.concatenate([x, x[:, -1:] + sd * np.array([.02, .30, .95, 1.75]) + sd * .2 * rb[:, -1:]], 1)
        Y_ = np.concatenate([y, y[:, -1:] + tall * np.array([.62, 1.0, .72, -.9])], 1)
        P_ = np.stack([vc.centre(z_)[:, None] + X_, Y_, np.broadcast_to(z_[:, None], X_.shape)], -1)
        v_ = np.concatenate([np.zeros((len(z_), 1)), np.cumsum(np.linalg.norm(np.diff(P_, axis=1), axis=-1), 1)], 1)
        th_ = np.array([.8, .72, .6, .46, .32, .20, .10, .10, .25, .5])[None] * np.ones((len(z_), 1))
        fo_ = np.array([.55, .30, .16, .16, .22, .34, .75, .9, .7, .4])[None] + .25 * np.pad(rb, ((0, 0), (0, 4)), "edge")
        mid_ = np.stack([vc.centre(z_) + np.array([float(d["u"](z)) for z in z_]), P_[:, 0, 1] + 5, z_], -1)
        ice(P_, np.stack([np.broadcast_to(z_[:, None], v_.shape), v_ + seed], -1), th_, fo_, .95, lambda p, m_=mid_: m_[:, None] - p, hard=False)
    m = 23
    t = np.linspace(-1, 1, m)
    k = np.clip((zz - d["z0"]) / (d["z1"] - d["z0"]), 0, 1)
    P = np.zeros((len(zz) + 1, m, 3))
    for i, z in enumerate(zz):
        g0 = float(rim(vc.centre(z) + float(d["u"](z)), z))
        y, foot = float(d["y"](z)), 0
        high = max(y - g0, .3)
        deep_ = (thin + .3 * high) * (1 - k[i]) ** .5 + .35 + (high + 2.2) * (1 - smooth(*root, k[i]))
        w = d["w"] + .25 + .5 * ridge(t * 14 + z * .8, z + t * 0, 3.4, seed) + .3 * noise(z + t * 0, t * 9, 6, seed + 1)
        bank = float(SR.deck_bank(d, 1.0, z))
        a = np.pi * (t * .5 + .5)
        P[i] = np.stack([vc.centre(z) + float(d["u"](z)) - np.cos(a) * w * (1 - .12 * np.sin(a)), y + bank * (1 - np.sin(a)) ** 3 - .03 - deep_ * np.sin(a) ** .55 * (1 + .18 * noise(t * 12, z + t * 0, 5, seed + 2)), z + .9 * np.sin(a) * k[i] * ridge(t * 12, t * 0, 3, seed + 3)], -1)
    P[-1] = P[-2] * .25 + (np.array([P[-2][:, 0].mean(), float(d["y"](zz[-1])) - .25, zz[-1]])) * .75
    c = np.concatenate([P[:-1].mean(1), P[-2:-1].mean(1) - [0, 0, 2]]) + [0, 2.0, 0]
    arc = np.concatenate([np.zeros((len(P), 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=-1), 1)], 1)
    along = np.concatenate([zz, [zz[-1] + 4]])
    kk = np.concatenate([k, [1]])[:, None]
    ice(P, np.stack([np.broadcast_to(along[:, None], arc.shape), np.minimum(arc, arc[:, -1:] - arc)], -1), np.clip(.95 - .75 * kk ** .8, .1, 1) * (1 - .5 * np.abs(t)), .18 + .5 * np.abs(t) ** 4 + .3 * kk, .9, lambda p: p - c[:, None])
    r_ = np.random.default_rng(seed)
    for e in np.linspace(-.95, .95, 17):  # the end runs out into claws
        p = P[-2][int((e + 1) / 2 * (m - 1))]
        horn(p + [0, .2, -.3], (e * .4, -.25 + r_.uniform(-.3, .2), 1), r_.uniform(1.0, 3.4), r_.uniform(.18, .36), (0, -.6, .1), uv0=(e * 9, 0))
    for z in np.arange(d["z0"], d["z1"], 7):
        busy.append((float(vc.centre(z)) + float(d["u"](z)), z, d["w"] + 3))


bridge(deck["fallen_lip"], seed=73)
bridge(deck["swell"], seed=74)


def hip(d, seed=0):
    """A small wave that stands on a ramp: snow up its back, its sides run out into the ramp, clear ice and claws where it breaks off."""
    on = deck[d["on"]]
    zz = np.linspace(d["z0"], d["z1"], 11)
    q = np.array([-1.0, -.7, -.36, 0, .36, .7, 1.0])
    base = lambda x, z: float(SR.deck_y(on, np.clip(x - vc.centre(z), float(on["u"](z)) - on["w"] + .02, float(on["u"](z)) + on["w"] - .02), z))
    G, side_ = [], np.array([1.0, .74, .48, .22])
    fall = 1 - smooth(0, 1, side_)
    round_ = 1 - .30 * np.abs(q) ** 2.2  # a back like a wave's: highest in the middle
    for i, z in enumerate(zz):
        s_ = i / 10
        cx_, y = vc.centre(z) + float(d["u"](z)), float(d["y"](z))
        h = max(0.0, y - base(cx_, z))
        wing = (.25 + .60 * h) * (1 + .30 * float(noise(z, 0.0, 3.1, seed + 3)))  # steep sides: there the clear ice shows
        w = d["w"] * (.50 + .50 * float(smooth(0, .5, s_)))  # it begins as a narrow tongue
        wl, wr = (w + .38 * float(ridge(z * 1.0, e_, 1.9, seed + 4 + e_)) * min(h, 1) for e_ in (0.0, 1.0))
        xs = np.concatenate([cx_ - wl - wing * side_, cx_ + q * np.where(q < 0, wl, wr), cx_ + wr + wing * side_[::-1]])
        g0 = np.array([base(x, z) for x in xs])
        k_ = np.concatenate([fall * round_[0], round_, fall[::-1] * round_[-1]])
        rag = .15 * ridge(xs * 1.0, np.full(15, z), 1.3, seed + 8) * (1 - float(smooth(.05, .45, s_)))  # it grows out of the snow, no straight step
        across = np.abs((xs - cx_) / (w + wing))
        G.append(np.stack([xs, g0 + (y - g0) * k_ - rag - .07 * (k_ < .01), z - 1.7 * across ** 2.4 * s_ ** 3], -1))
    G = np.array(G)
    G[0, :, 1] = [base(x, zz[0]) - .10 for x in G[0, :, 0]]
    G[0, :, 2] -= .5
    G[-1, 1:-1, 2] += .70 * ridge(G[-1, 1:-1, 0] * 1.0, np.zeros(13), 1.5, seed + 6) - .15  # the edge broke off unevenly
    for i in range(10):
        for j in range(14):
            turn_to(walls[chunk(zz[i])], [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]], (0, 1, 0), "stone")
    far_ = np.concatenate([np.zeros((11, 1)), np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=-1), 1)], 1)
    ice(G, np.stack([np.broadcast_to(zz[:, None], far_.shape), far_], -1), np.broadcast_to(.10 + .22 * (1 - np.linspace(0, 1, 11))[:, None], (11, 15)), .34, 1.0, lambda p: np.zeros_like(p) + [0, 1.0, 0], hard=False)
    t, rows = np.linspace(0, 1, 25), np.linspace(0, 1, 6)  # the broken face, hollow under its lip
    e = np.stack([np.interp(t, np.linspace(0, 1, 15), G[-1][:, k]) for k in range(3)], -1)
    low_ = np.array([base(p[0], min(p[2], on["z1"])) for p in e]) - .15
    h = np.maximum(e[:, 1] - low_, .05)
    rb = ridge(t * 11, t * 0, 1.1, seed)
    P = np.stack([np.stack([e[:, 0], e[:, 1] + .03 - h * r, e[:, 2] + (.55 * (1 - r) ** 3 - .85 * np.sin(np.pi * r) + .35 * r) * np.minimum(h, 1.6) + .16 * rb * np.sin(np.pi * r)], -1) for r in rows], 1)
    ice(P, np.stack(np.broadcast_arrays((t * 9)[:, None], (1 - rows)[None] * 2.4), -1), np.broadcast_to(.08 + .7 * rows, (25, 6)), np.broadcast_to(.8 - .7 * rows, (25, 6)), .95, lambda p: np.zeros_like(p) + [0, 0, 1.0], hard=False)
    r_ = np.random.default_rng(seed)
    for k in range(4, 21):
        if h[k] < .7:
            continue
        horn(e[k] + [0, -.06, .15 * h[k]], (r_.uniform(-.25, .25), r_.uniform(-.65, -.3), 1), r_.uniform(.7, 1.6), r_.uniform(.13, .22), (0, -.6, 0), uv0=(k, 0), rows=3, sides=4)


for k_, d_ in enumerate(q for q in deck.values() if "on" in q):
    hip(d_, 300 + k_)


def drifts(d, until=.5, step=2.4):
    """Snow the wind packed against a ramp: it closes the way in and the sides as far as they are low."""
    q = np.linspace(-1, 1, 9)
    row = lambda z: np.stack([vc.centre(z) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + SR.deck_bank(d, q, z), np.full(9, z)], -1)
    def lay(P, solid_):
        for i in range(P.shape[0] - 1):
            for j in range(P.shape[1] - 1):
                f = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]
                turn_to(props[chunk(P[i, j, 2])], f, (0, 1, 0), "snow", (.98, 1, 1), np.array([0, 0, 1.0]), (P[i, j, 0] * .13, P[i, j, 2] * .13))
                if solid_:
                    turn_to(walls[chunk(P[i, j, 2])], f, (0, 1, 0), "stone")
    a, R = row(d["z0"]), []
    long = 2.0 + 3.2 * (a[:, 1] - rim(a[:, 0], a[:, 2])).clip(0)
    for t in np.linspace(0, 1, 5):
        p = a - np.array([0, 0, 1.0]) * (long * t)[:, None]
        p[:, 0] += q ** 3 * 1.5 * t
        g = rim(p[:, 0], p[:, 2])
        p[:, 1] = g - .12 * t + (a[:, 1] - rim(a[:, 0], a[:, 2])) * (1 - smooth(0, 1, t))
        R.append(p)
    lay(np.array(R), True)
    for j in (0, 8):
        sd = np.sign(q[j])
        R = []
        for z in np.arange(d["z0"], d["z0"] + (d["z1"] - d["z0"]) * until, step):
            e = row(z)[j]
            h = max(0.0, e[1] - float(rim(e[0], z)))
            k = 1 - smooth(until * .55, until, (z - d["z0"]) / (d["z1"] - d["z0"]))
            w = min(1.2 + 1.5 * h, 3.0) * (1 + .22 * float(noise(z, 0.0, 9, 5 + j)))
            R.append([])
            for t in np.linspace(0, 1, 5):
                x = e[0] + sd * w * t
                g = float(rim(x, z))
                R[-1].append((x, g - .15 * t - (1 - k) * 1.5 * t + (e[1] - .03 - float(rim(e[0], z))) * (1 - t) ** 1.7 * (k if t else 1), z))
        R.insert(0, [(x + sd * .4, float(rim(x + sd * .4, z - 2.6)) - .15, z - 2.6) for x, y, z in R[0]])  # it begins at the ground, not as an open end
        lay(np.array(R), False)


for d_ in deck.values():
    "on" in d_ or drifts(d_, .42 if d_["kind"] == "ice" else .2)


def crest_rail(r, wide=.55, seed=0):
    """A rail of ice: the sharp crest of a small wave that stands under it."""
    p = np.asarray(r["points"], float)
    s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    s = np.linspace(0, s0[-1], int(s0[-1] / 1.6))
    p = np.stack([np.interp(s, s0, p[:, k]) for k in range(3)], 1)
    d = np.gradient(p, axis=0) * [1, 0, 1]
    side = np.stack([d[:, 2], d[:, 0] * 0, -d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    prof = [(-1.5, 1.0), (-.95, .72), (-.58, .42), (-.30, .16), (-.12, .02), (.12, .02), (.16, .20), (.10, .45), (.28, .75), (.8, 1.0)]
    up = np.maximum(.4, p[:, 1] - rim(p[:, 0], p[:, 2]))
    P = np.stack([p + side * (a * (wide + up * .6) * (1 + .3 * noise(s, s * 0 + a * 9, 4, seed) * (abs(a) > .2)))[:, None] - np.array([0, 1.0, 0]) * (b * (up + .5))[:, None] for a, b in prof], 1)
    b_ = np.array([q[1] for q in prof])
    ice(P, np.stack(np.broadcast_arrays(s[:, None], -b_ * 3.0), -1), .10 + .7 * b_, .75 - .6 * b_ + .3 * ridge(s, s * 0, 4, seed)[:, None], .8, lambda q: np.zeros_like(q) + [0, 1.0, 0], hard=False)


for i, r in enumerate(COURSE["rails"]):
    if r["kind"] == "ice":
        crest_rail(r, seed=i)


def icicles(line, count, long, seed=0, r=.07):
    """Icicles along an edge given as points."""
    p, g = np.asarray(line, float), np.random.default_rng(seed)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    for q in g.uniform(0, s[-1], count):
        c = np.array([np.interp(q, s, p[:, k]) for k in range(3)])
        L = long * g.uniform(.25, 1) * (1.7 if g.random() < .2 else 1)
        props[chunk(c[2])].lathe([(0, -L), (r * .5 + L * .018, -L * .45), (r + L * .045, .10)] if L > .9 else [(0, -L), (r + L * .045, .10)], c, 4, "snow", ICICLE)


for part_ in ("ship", "harbour", "long"):
    exec(compile((ROOT / f"tools/slopes/frozen_wave_{part_}.py").read_text(encoding="utf-8"), f"frozen_wave_{part_}.py", "exec")) if part_ != "long" or not __import__("os").environ.get("WAVE_TRY") else exec(compile((ROOT / "output/long_wave/try_long.py").read_text(encoding="utf-8"), "try_long.py", "exec"))


def ground_colour(x, z, u, col, ic):
    """Snow over frozen sea: green light inside the waves, a web of old foam, and dark ice swept clean in the troughs."""
    k = np.max([smooth(c[0], c[0] + 40, z) * (1 - smooth(c[1] - 40, c[1], z)) * smooth(c[3] + 8, c[3] - 10, np.abs(u - c[2](z))) for c in CURLS[:2]], 0)
    f = np.abs(noise(x * .55 + 3 * noise(x, z, 30, 207), z, 12, 201) + .5 * noise(x * .7, z, 4.5, 202))
    foam = np.clip(1 - f * 5, 0, 1) * smooth(-.15, .35, noise(x, z, 34, 203))
    # the wind blew slantwise over it: long ridges of packed snow, and between them the sea looks through
    along, over = x * .46 + z * .89, x * .89 - z * .46
    ridges = noise(along * .16, over + 1.4 * noise(x, z, 17, 211), 1.9, 212) * .6 + noise(along * .13, over, 5.5, 213) * .55
    gap = noise(along * .20 + 40, over + 3 * noise(x, z, 26, 214), 8.5, 215)
    swept = (1 - .85 * smooth(735, 760, z) * smooth(925, 900, z)) * smooth(.52, .74, gap + .30 * noise(along * .25, over, 1.7, 216) - .22 * ridges) * smooth(16, 60, z) * smooth(1640 + K_, 1560 + K_, z)
    old = np.clip(np.abs(col - 1).sum(-1) * 3, 0, 1) * (ic < .02)  # painted edges stay
    ic[...] = np.maximum(ic, swept * .80 * (1 - old))
    halo = smooth(.18, .46, gap) * (1 - old)  # thin snow round the ice lets some green through
    snow = (1 - old[..., None]) + col * old[..., None]
    snow = snow * np.array([.95, .985, 1.0]) * (1 - .05 * foam[..., None]) * (1 + .055 * np.clip(ridges, -1, 1))[..., None] * (1 - halo[..., None] * np.array([.26, .09, .08]))
    snow = snow * (1 - k[..., None] * np.array([.13, .02, .03]))
    out = snow * (1 - ic[..., None]) + (ICE_TINT * (.7 + .5 * foam[..., None]) + np.array([.10, .15, .15]) * foam[..., None]) * ic[..., None]
    p = np.clip((np.abs(col - np.array(PAINT)).sum(-1) < .9) * 1.0, 0, 1)[..., None]  # painted edges stay as painted
    return out * (1 - p) + col * p


# a fishing boat that the wave carried up onto the ramp and froze into its wall
_ground = X3
for z_, dx_, yaw_, tint_ in ((408, 7.6, 24, (.20, .42, .52)), (1246, -8.0, -28, (.68, .24, .17))):
    on_ = next(q for q in deck.values() if "on" not in q and q["kind"] == "ice" and q["z0"] < z_ < q["z1"])
    X3 = lambda z, u, up=0.0, o_=on_: np.array([vc.centre(z) + u, float(o_["y"](min(z, o_["z1"]))) + up - .35, z])
    smack(z_, float(on_["u"](z_)) + dx_, yaw_, -9, -34 * np.sign(dx_), tint_, L=9.0, mast_=False)
X3 = _ground

# ---- into meshes ----------------------------------------------------------------------------------
def light_sheets(sizes, room=1.0):
    """Lays rectangles (metres) into the unit square, upright ones turned; returns scale and corners. Two pixels of a 512 map between them."""
    gap, wh = .0045, np.maximum(np.array(sizes, float), .05)
    turn = wh[:, 1] > wh[:, 0]
    wh[turn] = wh[turn][:, ::-1]
    order = np.argsort(-wh[:, 1])

    def lay(k):
        at, x, y, row = np.zeros((len(wh), 2)), 0.0, 0.0, 0.0
        for i in order:
            w, h = min(wh[i, 0] * k, 1 - 2 * gap) + 2 * gap, max(wh[i, 1] * k, .004) + 2 * gap
            if x + w > 1:
                x, y, row = 0.0, y + row, 0.0
            at[i] = x + gap, y + gap
            x, row = x + w, max(row, h)
        return y + row, at
    lo, hi = 0.0, 1.0
    for _ in range(34):
        k = (lo + hi) / 2
        lo, hi = (k, hi) if lay(k)[0] <= 1 else (lo, k)
    return lo, lay(lo)[1], turn, wh


def soup(name, parts, light=False):
    """Joins pieces into one mesh with its own normals."""
    o_, F = 0, []
    for p in parts:
        F.append(p[1] + o_)
        o_ += len(p[0])
    F = np.concatenate(F)
    o = new_object(name, np.concatenate([p[0] for p in parts]), F.tolist())
    me = o.data
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([p[2] for p in parts])[li].astype(np.float32).ravel())
    if light:
        k, at, turn, wh = light_sheets([np.ptp(p[5], axis=0) for p in parts])
        L = []
        for p, a, t, s in zip(parts, at, turn, wh):
            q = p[5][:, ::-1] if t else p[5]
            L.append(np.clip(a + q * np.minimum(k, (1 - .009) / s[0]), 0, 1))
        me.uv_layers.new(name="Light").data.foreach_set("uv", np.concatenate(L)[li].astype(np.float32).ravel())
        me.uv_layers.active = me.uv_layers["UVMap"]
    paint_verts(me, li, np.concatenate([p[3] for p in parts]))
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.normals_split_custom_set_from_vertices(B(np.concatenate([p[4] for p in parts])).tolist())
    me.materials.append(MAT["Rock"])
    return o


def extra():
    out = dict(Basalt=[], Lace=[])
    for i in range(N):
        if ICE[i]:
            out["Basalt"].append((i, soup(f"Basalt_{i:02d}", ICE[i], True)))
            big = [p for p in ICE[i] if p[6]]
            q = soup(f"BigIce_{i:02d}", big or ICE[i], False)  # what is left of it far away; it takes the same light, so the same sheets
            lay = light_sheets([np.ptp(p[5], axis=0) for p in ICE[i]])
            uv, k = [], 0
            for p, a, t, s in zip(ICE[i], lay[1], lay[2], lay[3]):
                if p[6] or not big:
                    uv.append(np.clip(a + (p[5][:, ::-1] if t else p[5]) * np.minimum(lay[0], .991 / s[0]), 0, 1))
            li = np.empty(len(q.data.loops), int)
            q.data.loops.foreach_get("vertex_index", li)
            q.data.uv_layers.new(name="Light").data.foreach_set("uv", np.concatenate(uv)[li].astype(np.float32).ravel())
        if LACE[i]:
            out["Lace"].append((i, soup(f"Lace_{i:02d}", LACE[i])))
        if CLOTH.get(i):
            out.setdefault("Cloth", []).append((i, soup(f"Cloth_{i:02d}", CLOTH[i])))
    np.save(WORK / "spray.npy", np.array(SPRAY, np.float32))
    np.array(SPRAY, "<f4").tofile(OUT / "Spray.bytes")
    return out


CLOTH = globals().get("CLOTH", {})
done()
globals().pop("movers", None)
