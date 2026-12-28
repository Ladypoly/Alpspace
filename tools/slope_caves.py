"""What every mountain's dress can use: sheets of lava and water, vaults of stone and ice, crystals, and the extra meshes they end up in.
Run by a *_dress.py inside slope_build.py's own names. Three more meshes per section: Basalt (world-projected stone and ice, lightmapped),
Lava (glows by itself; blue 1 is spring water), Steam (cards the shader turns to the eye)."""
basalt, lava, steam = ({i: [] for i in range(N)} for _ in range(3))
WAYS = [vc.way(k) for k in vc.WAYS]
smooth, noise = vc.smooth, vc.noise


def snow_at(x, z):
    """Height of the finished, decimated snow."""
    h = bvh.ray_cast(Vector(B((x, 400.0, z))), Vector((0, 0, -1)), 3000)[0]
    return h.z if h else gy(x, z)


def at(z, u, up=0.0):
    x = float(vc.centre(z)) + u
    return np.array([x, gy(x, z) + up, z])


def toward(v, f, want):
    """Turns all faces together so that they look the wanted way: want(centres) gives a direction for each."""
    v = np.asarray(v, float)
    a, b, c = (v[[q[k] for q in f]] for k in range(3))
    n = np.cross(b - a, c - a)
    return f if (n * want((a + b + c) / 3)).sum() > 0 else [q[::-1] for q in f]


def sheet(P):
    """Vertices and quads of a grid of points."""
    n, m = P.shape[:2]
    k = np.arange(n * m).reshape(n, m)
    return P.reshape(-1, 3), np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4).tolist()

UP = lambda c: np.tile([0.0, 1, 0], (len(c), 1))

def flow(P, along, across, edge, speed=1.0, water=0.0, want=UP):
    """A sheet of lava. along: metres from its source; across: -1 to 1; edge: 1 at the bank, where it has a crust. It is cut at the section borders."""
    v, f = sheet(P)
    f = toward(v, f, want)
    n, m = P.shape[:2]
    uv = np.stack([np.broadcast_to(across, (n, m)), np.broadcast_to(np.asarray(along)[:, None], (n, m))], -1).reshape(-1, 2)
    col = np.zeros((n * m, 4))
    col[:, 0], col[:, 1], col[:, 2], col[:, 3] = np.broadcast_to(edge, (n, m)).ravel(), speed, water, 1
    ck = np.array([chunk(v[list(q), 2].mean()) for q in f])
    for i in set(ck.tolist()):
        lava[i].append((v, [q for q, c in zip(f, ck) if c == i], uv, col))

CAVES = []  # z0, z1, u(z), half width: nothing grows under a roof

def covered(x, z):
    return any(c[0] - 6 < z < c[1] + 6 and abs(x - float(vc.centre(z)) - float(c[2](z))) < c[3] + 7 for c in CAVES)


def stone(v, f, ice=0.0, tone=None, hard=True, angle=50):
    """Puts a mesh into the stone of its sections and into what a board can touch."""
    v = np.asarray(v, float)
    tone = np.full(len(v), .5) if tone is None else tone
    mid = np.array([v[s, 2].mean() for s in f])
    for i in sorted({chunk(q) for q in mid}):
        part = [s for s, q in zip(f, mid) if chunk(q) == i]
        basalt[i].append((v, part, tone, angle, ice))
        add(solid if hard else shade_only, ZB + i * CH + 50, v, np.array([(s[0], s[e], s[e + 1]) for s in part for e in range(1, len(s) - 1)]))


class Cave:
    """A rough vault over the way: thick, torn at both mouths, open to the sky where it has holes. Its foot sinks into the sides of the valley."""

    def __init__(self, z0, z1, u, w, h, thick, cell, ice, holes=(), seed=1, rough=.10, ribs=0.0, torn=5.0, lift=0.0, skirt=0.0):
        self.ice, self.u = ice, u
        n = int((z1 - z0) / cell) + 1
        zc = self.zc = np.linspace(z0, z1, n)
        self.W = W = np.broadcast_to(w(zc) if callable(w) else w, n).astype(float)
        self.H = H = np.broadcast_to(h(zc) if callable(h) else h, n).astype(float)
        ax = self.ax = vc.centre(zc) + u(zc)
        flo = getattr(vc, "rim", vc.terrain)(ax, zc)
        k = max(1, int(24 / cell)) | 1
        flo = self.flo = np.convolve(np.pad(flo, k // 2, "edge"), np.ones(k) / k, "valid") + lift
        m = int(math.pi * 1.2 * (W.max() + H.max()) / 2 / cell) + 1
        a = np.linspace(-.13, 1.13, m) * np.pi
        A, Q = np.meshgrid(a, zc)
        arc = A * W.mean()
        big = max(8.0, W.mean() * .42)
        end = np.exp(-((zc - z0) / (cell * 3)) ** 2) + np.exp(-((zc - z1) / (cell * 3)) ** 2)
        rib = 1 - ribs * np.maximum(0, np.cos((zc - z0) * 2 * np.pi / 46)) ** 6

        def shell(t, b, s):
            r = 1 + rough * noise(arc, Q, big, s) + rough * .7 * noise(arc, Q, big * .42, s + 1) + (rough * .35 * noise(arc, Q, big * .17, s + 2) if t == 0 else 0)
            r = r * (rib[:, None] if t == 0 else 1)
            Wq, Hq, axq, floq = (np.interp(Qh, zc, q) for q in (W, H, ax, flo))
            s = seed * 10  # both walls are torn along one line, else the rim between them twists and shows its back
            tz = (torn * noise(arc, Q * 0 + s, big * .5, s + 3) + torn * .5 * noise(arc, Q * 0, big * .2, s + 4)) * end[:, None]
            deep = np.where(Ah > np.pi, 1 + skirt, 1)  # over a drop the right foot reaches down to the ground below
            return np.stack([axq - np.cos(np.minimum(Ah, np.pi)) * (Wq + t) * r, floq + np.sin(Ah) * deep * (Hq + t * b) * r, Qh + tz], -1) if skirt else np.stack([axq - np.cos(Ah) * (Wq + t) * r, floq + np.sin(Ah) * (Hq + t * b) * r, Qh + tz], -1)
        hole, Ah, Qh = np.zeros(A.shape, bool), A.copy(), Q.copy()
        for hz, ha, rz, ra in holes:
            wob = 1 + .22 * noise(arc, Q, rz * .8, seed + 30) + .10 * noise(arc, Q, rz * .3, seed + 31)
            dz, da = (Q - hz) / rz, (A - np.pi * ha) * W[:, None] / ra
            d = np.hypot(dz, da) / wob
            inside = d < 1
            hole |= inside
            near = np.zeros_like(inside)
            for i_, j_ in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                near |= np.roll(np.roll(inside, i_, 0), j_, 1)
            rim = near & ~inside
            Qh = np.where(rim, hz + (Q - hz) / d, Qh)
            Ah = np.where(rim, np.pi * ha + (A - np.pi * ha) / d, Ah)
        inn, out = self.inn, _ = shell(0, 1, seed * 10), shell(thick, 1.0, seed * 10 + 5)
        for q in (inn, out):  # torn mouths never fold back over themselves: from the middle outwards every ring lies beyond the one before
            for i in range(n // 2 + 1, n):
                q[i, :, 2] = np.maximum(q[i, :, 2], q[i - 1, :, 2] + .15 * cell)
            for i in range(n // 2 - 1, -1, -1):
                q[i, :, 2] = np.minimum(q[i, :, 2], q[i + 1, :, 2] - .15 * cell)
        away = np.stack([inn[..., 0] - ax[:, None], inn[..., 1] - flo[:, None], np.zeros((n, m))], -1)
        away /= np.linalg.norm(away, axis=-1, keepdims=True) + 1e-9
        out = out + away * np.maximum(0, thick * .55 - ((out - inn) * away).sum(-1, keepdims=True))  # the outer wall stays outside the inner one, else both are seen from behind
        self.out, self.thick, self.cell, self.seed = out, thick, cell, seed
        P = np.concatenate([inn.reshape(-1, 3), out.reshape(-1, 3)])
        up = P[:, 1] - getattr(vc, "rim", vc.terrain)(P[:, 0], P[:, 2])
        nm = n * m
        K = np.arange(nm).reshape(n, m)
        keep = self.keep = ~(hole[:-1, :-1] | hole[1:, 1:] | hole[1:, :-1] | hole[:-1, 1:])
        cells = np.stack([K[:-1, :-1], K[1:, :-1], K[1:, 1:], K[:-1, 1:]], -1)
        ins = cells[keep & (up[cells].max(-1) > -2.0)].tolist()
        outs = (cells[keep & (up[cells + nm].max(-1) > -2.0)] + nm).tolist()
        f = toward(P, ins, lambda p: self.axis(p) - p) + toward(P, outs, lambda p: p - self.axis(p))
        turned = bool(ins) and f[0] != ins[0]
        for row, d in ((0, -1.0), (n - 1, 1.0)):
            f += toward(P, [[K[row, j], K[row, j + 1], K[row, j + 1] + nm, K[row, j] + nm] for j in range(m - 1) if up[[K[row, j], K[row, j + 1]]].max() > -2], lambda p: np.tile([0, 0, d], (len(p), 1)))
        for hz, ha, rz, ra in holes:
            i0 = int(np.argmin(abs(zc - hz)))
            c = np.array([ax[i0] - math.cos(np.pi * ha) * W[i0], flo[i0] + math.sin(np.pi * ha) * H[i0], hz])
            for i in range(n - 1):
                for j in range(m - 1):
                    if keep[i, j] or np.linalg.norm(inn[i, j] - c) > max(rz, ra) * 1.7:
                        continue
                    for (p, q), (a_, b_) in (((K[i, j], K[i + 1, j]), (i, j - 1)), ((K[i, j + 1], K[i + 1, j + 1]), (i, j + 1)), ((K[i, j], K[i, j + 1]), (i - 1, j)), ((K[i + 1, j], K[i + 1, j + 1]), (i + 1, j))):
                        if 0 <= a_ < n - 1 and 0 <= b_ < m - 1 and keep[a_, b_]:
                            loop = [K[a_, b_], K[a_ + 1, b_], K[a_ + 1, b_ + 1], K[a_, b_ + 1]][::-1 if turned else 1]
                            on = loop[(loop.index(p) + 1) % 4] == q  # the edge of a hole runs against the inner wall it ends, so it can only look into the hole
                            f.append([q, p, p + nm, q + nm] if on else [p, q, q + nm, p + nm])
        used = np.unique(np.concatenate([np.ravel(s) for s in f]))
        new = np.full(len(P), -1)
        new[used] = np.arange(len(used))
        v = P[used]
        stone(v, [[int(new[q]) for q in s] for s in f], ice, .5 + .5 * noise(v[:, 0] + v[:, 1], v[:, 2], 9, seed), angle=50 if ice else 24)
        CAVES.append((z0, z1, u, float(W.max()) + thick))
        self.g = np.random.default_rng(seed)

    def axis(self, p):
        """A point of the way's own axis beside each point, low in the cave."""
        return np.stack([np.interp(p[:, 2], self.zc, self.ax), np.interp(p[:, 2], self.zc, self.flo + self.H * .3), p[:, 2]], 1)

    def roof(self, x, z):
        """Height of the vault over a place."""
        i = int(np.argmin(abs(self.zc - z)))
        r = self.inn[i]
        top = r[r[:, 1] > self.flo[i]]
        j = int(np.argmin(abs(top[:, 0] - x)))
        return float(top[j, 1])

    def veins(self, count, wide, water=0.0, steps=9, lo=.12):
        """Light that shines through the vault."""
        n, m = self.inn.shape[:2]
        g = self.g
        for _ in range(count):
            fi, fj, h, path = float(g.integers(2, n - 3)), g.uniform(lo, 1 - lo) * (m - 1), g.uniform(-3, 3), []
            for s in range(steps):
                i0, j0 = int(np.clip(fi, 0, n - 2)), int(np.clip(fj, 0, m - 2))
                if not self.keep[i0, j0]:
                    break
                ti, tj = fi - i0, fj - j0
                p = (self.inn[i0, j0] * (1 - ti) + self.inn[i0 + 1, j0] * ti) * (1 - tj) + (self.inn[i0, j0 + 1] * (1 - ti) + self.inn[i0 + 1, j0 + 1] * ti) * tj
                d = self.axis(p[None])[0] - p
                path.append(p + d / np.linalg.norm(d) * .22)
                h += g.normal(0, .55)
                fi, fj = np.clip(fi + math.cos(h) * .5, 1, n - 2), np.clip(fj + math.sin(h) * .5, 1, m - 3)
            if len(path) < 5:
                continue
            p = np.array(path)
            q = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])  # a soft line through the points, then a little torn
            tt = np.linspace(0, len(p) - 1.001, (len(p) - 1) * 3 + 1)
            k0, fr = tt.astype(int), (tt % 1)[:, None]
            a0, a1, a2, a3 = q[k0], q[k0 + 1], q[k0 + 2], q[k0 + 3]
            p = .5 * (2 * a1 + (a2 - a0) * fr + (2 * a0 - 5 * a1 + 4 * a2 - a3) * fr ** 2 + (3 * a1 - a0 - 3 * a2 + a3) * fr ** 3)
            p += g.normal(0, wide * .35, p.shape)
            d = np.gradient(p, axis=0)
            s = np.cross(d, self.axis(p) - p)
            s /= np.linalg.norm(s, axis=1, keepdims=True) + 1e-9
            w = wide * g.uniform(.6, 1.3) * np.sin(np.pi * np.linspace(.04, .96, len(p))) ** .6 * g.uniform(.55, 1.25, len(p))
            flow(p[:, None] + s[:, None] * (np.array([-1.0, 0, 1]) * w[:, None])[..., None], np.arange(len(p)) * .8, np.array([-1.0, 0, 1]), np.array([1.0, 0, 1]), .3, water, want=lambda q: self.axis(q) - q)

    def hang(self, count, long, r, room=15.0, lo=.2):
        """What grows down from the roof: broken basalt columns, or icicles in the ice."""
        n, m = self.inn.shape[:2]
        g = self.g
        taken = set()  # never two in one place: their faces would lie in each other
        hung = []  # where every single one hangs: under a steep roof two bunches can still meet
        for _ in range(count):
            i, j = int(g.integers(1, n - 1)), int(g.uniform(lo, 1 - lo) * (m - 1))
            if (i, j) in taken:
                continue
            if not self.keep[min(i, n - 2), min(j, m - 2)] or not self.keep[max(i - 1, 0), max(j - 1, 0)]:
                continue
            c = self.inn[i, j]
            free = c[1] - gy(c[0], c[2]) - room
            if free < 2:
                continue
            taken |= {(i + a, j + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
            v, f, tone, others = [], [], [], np.array(hung).reshape(-1, 2)
            spots = [(0.0, 0.0)] + [(1.75 * r * math.cos(q), 1.75 * r * math.sin(q)) for q in np.arange(6) * np.pi / 3 + .52] + [(3.7 * r * math.cos(q), 3.7 * r * math.sin(q)) for q in g.uniform(0, 3) + np.array([0, 2.6])]
            for e, (dx, dz) in enumerate(spots):
                L = min(free, long * g.uniform(.35, 1.0) * (1.25 if e == 0 else .9 if e < 7 else .5))
                if L < .8 or (len(others) and np.hypot(*(others - (c[0] + dx, c[2] + dz)).T).min() < 2.3 * r):
                    continue
                hung.append((c[0] + dx, c[2] + dz))
                q, top, t = c + [dx, 0, dz], 3.0 + 2.5 * r, g.uniform(0, 1)
                rows = [(top, 1.12), (-L * .5, .5), (-L, .02)] if self.ice else [(top, 1.0), (-L, 1.0), (-L - .14, .86)]
                k0 = len(v)
                for y, s in rows:
                    v += [q + [math.cos(b) * r * s, y, math.sin(b) * r * s] for b in np.arange(6) * np.pi / 3 + (.4 if e > 6 else 0)]
                tone += [t] * (6 * len(rows))
                for a in range(len(rows) - 1):
                    f += [[k0 + a * 6 + b, k0 + a * 6 + (b + 1) % 6, k0 + a * 6 + 6 + (b + 1) % 6, k0 + a * 6 + 6 + b] for b in range(6)]
                if not self.ice:  # a spike ends in a point
                    f.append([k0 + (len(rows) - 1) * 6 + b for b in range(6)])
            if f:
                v = np.array(v)
                stone(v, outward(v, f), self.ice, np.array(tone), hard=False)

    def pillar(self, z, u, r, seed=0):
        """Holds up the roof: a stand of melted stone, or a waterfall frozen on its way down."""
        g = np.random.default_rng(seed + int(z))
        x = float(vc.centre(z)) + u
        y0, y1 = gy(x, z) - 2.5, self.roof(x, z) + 2.5
        rows, sides = 11, 14
        th = np.arange(sides) * 2 * np.pi / sides
        flute = 1 + (.13 * np.sin(5 * th + seed) + .09 * np.sin(3 * th + 2 * seed) + g.normal(0, .05, sides) if self.ice else .16 * np.sin(4 * th + seed) + g.normal(0, .07, sides))
        t = np.linspace(0, 1, rows)
        wide = r * (1 + 1.0 * np.maximum(0, 1 - t / .32) ** 2 + 1.7 * np.maximum(0, (t - .62) / .38) ** 2)
        P = np.zeros((rows, sides, 3))
        lean = np.stack([noise(t * 30, t * 0 + seed, 14, 3), noise(t * 30, t * 0 + seed, 14, 4)], 1) * r * .5
        for k in range(rows):
            tw = th + t[k] * (.0 if self.ice else .5)
            q = wide[k] * flute * (1 + g.normal(0, .03, sides))
            P[k] = np.stack([x + lean[k, 0] + np.cos(tw) * q, np.full(sides, y0 + (y1 - y0) * t[k]), z + lean[k, 1] + np.sin(tw) * q], 1)
        K = np.arange(rows * sides).reshape(rows, sides)
        f = [[int(K[a, b]), int(K[a, (b + 1) % sides]), int(K[a + 1, (b + 1) % sides]), int(K[a + 1, b])] for a in range(rows - 1) for b in range(sides)]
        v = P.reshape(-1, 3)
        stone(v, outward(v, f), self.ice, np.repeat(t, sides) * .4 + g.uniform(0, .5))
        busy.append((x, z, r * 2.5))

    def pour(self, z, u, r, foot=None, seed=0):
        """Lava that falls through the roof."""
        g = np.random.default_rng(seed + int(z) + 5)
        x = float(vc.centre(z)) + u
        y0 = gy(x, z) + .2 if foot is None else foot
        near = self.inn[(np.hypot(self.inn[..., 0] - x, self.inn[..., 2] - z) < 7 + r) & (self.inn[..., 1] > y0 + 8)]
        y1 = float(near[:, 1].max()) + 1.0
        for k in range(3):  # one thick stream and two thin ones that find their way back to it
            rr, off, turn = r * (1, .42, .30)[k], (0, 1.45, 1.75)[k] * r, seed + k * 2.6
            rows, sides = 15, (10, 7, 7)[k]
            t = np.linspace(0, 1, rows)[::-1]
            th = np.linspace(0, 2 * np.pi, sides + 1)
            shape = 1 + .22 * np.sin(2 * th + seed + k) + .10 * np.sin(5 * th)
            wide = rr * (.74 + .20 * t + .10 * np.sin(t * 9 + seed + k) + 1.0 * np.maximum(0, 1 - t / .12) ** 1.5 + .45 * np.maximum(0, (t - .90) / .10) ** 1.5)
            ox, oz = x + np.cos(turn) * off * smooth(.02, .55, t), z + np.sin(turn) * off * smooth(.02, .55, t)
            P = np.stack([np.stack([a_ + np.cos(th + .5 * q) * w * shape * 1.3, np.full(sides + 1, y0 + (y1 - y0) * q), b_ + np.sin(th + .5 * q) * w * shape], 1) for q, w, a_, b_ in zip(t, wide, ox, oz)])
            if foot is None:  # its foot lies on the snow all round, also where the hill falls away under it
                down = np.array([[float(gy(px, pz)) for px, pz in zip(row[:, 0], row[:, 2])] for row in P[-3:]]) - y0
                P[-3:, :, 1] += (down - .2) * np.array([.35, .8, 1.0])[:, None] - np.array([0, 0, .35])[:, None]
            mid = np.stack([np.repeat(ox, sides + 1), P[..., 1].ravel(), np.repeat(oz, sides + 1)], 1)
            flow(P, (1 - t) * (y1 - y0) / 2.5, np.linspace(-1, 1, sides + 1) * 5 * (1, .5, .4)[k], np.abs(np.sin(th * 1.5)) * .30, 5.0, want=lambda p: (p - np.stack([np.interp(p[:, 1], P[::-1, 0, 1], ox[::-1]), p[:, 1], np.interp(p[:, 1], P[::-1, 0, 1], oz[::-1])], 1)) * [1, 0, 1])
        for q in (.12, .5, .86) if y1 - y0 > 22 else (.2, .75):
            POURS.append([x, y0 + (y1 - y0) * q, float(z), 2.1 if r > 1.7 else 1.1, 60 if r > 1.7 else 36, 1])
        plume([x, y0 - .5, z], 9 + r * 2, r * 3.2, .5, seed)
        return x, y0


def outward(v, f):
    """Turns every face away from the middle of the loose part it belongs to."""
    v = np.asarray(v, float)
    root = np.arange(len(v))

    def find(a):
        while root[a] != a:
            root[a] = root[root[a]]
            a = root[a]
        return a
    for s in f:
        for q in s[1:]:
            root[find(q)] = find(s[0])
    part = np.array([find(a) for a in range(len(v))])
    mid = {k: v[part == k].mean(0) for k in np.unique(part)}
    done = []
    for s in f:
        p = v[s]
        n = np.cross(p[1] - p[0], p[2] - p[0]) + (np.cross(p[2] - p[0], p[3] - p[0]) if len(s) > 3 else 0)
        c = p.mean(0) - mid[part[s[0]]]
        if len(s) < 6:  # a side looks away from the upright axis, a cap away from the middle
            c = c * [1, 0, 1]
        done.append(s if (n * c).sum() > 0 else s[::-1])
    return done


def crystals(z, u, size, lean=0.0, seed=0, n=8, clear=9.0):
    """A burst of ice: six-sided spikes round one root."""
    g = np.random.default_rng(seed + int(z * 3 + u))
    x = float(vc.centre(z)) + u
    if min(abs(u - float(f(z))) for f in WAYS) < clear + size * .3:
        return
    root = np.array([x, gy(x, z) - .8, z])
    v, f, tone = [], [], []
    for k in range(n):
        a, tilt = g.uniform(0, 6.28), (0 if k == 0 else g.uniform(.25, .95))
        d = np.array([math.cos(a) * tilt + lean, 1.0, math.sin(a) * tilt])
        d /= np.linalg.norm(d)
        M, L, r = frame(d), size * (1 if k == 0 else g.uniform(.35, .85)), size * g.uniform(.09, .15)
        p = root + [math.cos(a) * tilt * size * .22, 0, math.sin(a) * tilt * size * .22]
        k0 = len(v)
        for y, s in ((0, .8), (L * .74, 1.0), (L, .04)):
            v += [p + M[:, 2] * y + (M[:, 0] * math.cos(b) + M[:, 1] * math.sin(b)) * r * s for b in np.arange(6) * np.pi / 3]
        tone += [g.uniform(.4, 1)] * 18
        for e in range(2):
            for b in range(6):
                s = [k0 + e * 6 + b, k0 + e * 6 + (b + 1) % 6, k0 + e * 6 + 6 + (b + 1) % 6, k0 + e * 6 + 6 + b]
                q = np.array([v[i] for i in s])
                nn = np.cross(q[1] - q[0], q[2] - q[0])
                c = q.mean(0) - p
                f.append(s if (nn * (c - d * (c @ d))).sum() > 0 else s[::-1])
    stone(np.array(v), f, 1.0, np.array(tone))
    busy.append((x, z, size * .5))

line_u = lambda pts: vc.pchip([p[0] for p in pts], [p[1] for p in pts])
middle = lambda z: np.asarray(z, float) * 0

def join(name, parts, fill):
    v, f, o_ = [], [], 0
    for p in parts:
        used = sorted({q for s in p[1] for q in s})
        new = {q: i + o_ for i, q in enumerate(used)}
        v.append(np.asarray(p[0])[used])
        f += [tuple(new[q] for q in s) for s in p[1]]
        fill.append([np.asarray(q)[used] if isinstance(q, np.ndarray) else q for q in p[2:]])
        o_ += len(used)
    o = new_object(name, np.concatenate(v), f)
    me = o.data
    li = np.empty(len(me.loops), int)
    me.loops.foreach_get("vertex_index", li)
    return o, me, li


def paint_verts(me, li, rgba):
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.clip(rgba, 0, 1)[li].astype(np.float32).ravel())
    me.color_attributes.active_color = ca


def extra():
    out = dict(Basalt=[], Lava=[], Steam=[])
    for i in range(N):
        if basalt[i]:
            fill = []
            o, me, li = join(f"Basalt_{i:02d}", basalt[i], fill)
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.set_sharp_from_angle(angle=math.radians(max(q[1] for q in fill)))
            tone = np.concatenate([q[0] for q in fill])
            co = np.array([(-q.co.x, q.co.z, -q.co.y) for q in me.vertices])
            foot = np.clip(1 - (co[:, 1] - getattr(vc, "rim", vc.terrain)(co[:, 0], co[:, 2])) / 1.2, 0, 1)
            me.uv_layers.new(name="UVMap")
            ice = np.concatenate([np.full(len(q[0]), q[2] if len(q) > 2 else 0.0) for q in fill])
            paint_verts(me, li, np.stack([tone, foot * (1 - ice), ice, tone * 0 + 1], 1))
            me.uv_layers.new(name="Light")
            me.uv_layers.active = me.uv_layers["Light"]
            only(o)
            bpy.ops.object.mode_set(mode="EDIT")
            bpy.ops.mesh.select_all(action="SELECT")
            bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.008, area_weight=0, correct_aspect=False, scale_to_bounds=False)
            bpy.ops.object.mode_set(mode="OBJECT")
            me.uv_layers.active = me.uv_layers["UVMap"]
            me.materials.append(MAT["Rock"])
            out["Basalt"].append((i, o))
        if lava[i]:
            fill = []
            o, me, li = join(f"Lava_{i:02d}", lava[i], fill)
            me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
            me.uv_layers.new(name="UVMap").data.foreach_set("uv", np.concatenate([q[0] for q in fill])[li].astype(np.float32).ravel())
            paint_verts(me, li, np.concatenate([q[1] for q in fill]))
            me.materials.append(MAT["Lava"])
            out["Lava"].append((i, o))
        if steam[i]:
            fill = []
            o, me, li = join(f"Steam_{i:02d}", steam[i], fill)
            for k, n in ((0, "UVMap"), (1, "Size")):
                me.uv_layers.new(name=n).data.foreach_set("uv", np.concatenate([q[k] for q in fill])[li].astype(np.float32).ravel())
            a = np.concatenate([q[2] for q in fill])
            paint_verts(me, li, np.stack([a, a, a, a * 0 + 1], 1))
            out["Steam"].append((i, o))
    return {k: v for k, v in out.items() if v} | (dict(Movers=movers()) if "movers" in globals() else {})
