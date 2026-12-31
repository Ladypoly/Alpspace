"""The props of the specials, one mesh a move, all with one material (AlpUber.shader): modelled here, moved by AlpUber.hlsl, which also says what the numbers on each point mean.
Colours are linear and go on the points, alpha is how much they shine. MESHES[move]() -> points, triangles, colours, uv0 (kind, t), uv1, uv2"""
import math, random
import numpy as np
pi = math.pi
class Mesh:
    def __init__(m): m.p, m.t, m.c, m.a, m.b, m.d, m.n = [], [], [], [], [], [], []
    def add(m, points, tris, colour, kind=0, t=0, pivot=(0, 0, 0), seed=0, normals=None, out=None, inside=False):  # colour, t: one for all or one a point
        q = np.asarray(points, float); k = np.asarray(tris); q = q - q.mean(0); face = np.cross(q[k[:, 1]] - q[k[:, 0]], q[k[:, 2]] - q[k[:, 0]]); say = face.sum(0) @ np.asarray(out, float) if out is not None else (face * q[k[:, 0]]).sum()  # triangles turn clockwise seen from outside, as Unity wants
        if normals is None and (say < 0) != inside: tris = [(a, c, b) for a, b, c in tris]
        e = len(m.p); n = len(points); many = lambda v, one: v if isinstance(v, list) else [v] * n
        m.p += [tuple(map(float, q)) for q in points]; m.t += [(e + i, e + j, e + k) for i, j, k in tris]; m.c += many(colour, 1); ts = many(t, 1); m.a += [(kind, q) for q in ts]; m.b += [(pivot[0], pivot[1])] * n; m.d += [(pivot[2], seed)] * n; m.n += normals or [None] * n; return e
    def done(m):
        """arrays, and normals: smooth where faces meet at less than 50 degrees, a second point where the edge is sharper"""
        p = np.asarray(m.p, float); t = [list(k) for k in m.t]; f = np.array([np.cross(p[b] - p[a], p[c] - p[a]) for a, b, c in t]); unit = f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-20); at = {}; src = []; out = []
        for i, k in enumerate(t):
            for q in range(3): at.setdefault(k[q], []).append((i, q))
        for v, uses in sorted(at.items()):
            if m.n[v] is not None: groups = [(np.asarray(m.n[v]), uses)]
            else:
                groups = []
                for i, q in uses:
                    g = next((g for g in groups if any(unit[i] @ unit[j] > .643 for j, _ in g)), None)
                    if g: g.append((i, q))
                    else: groups.append([(i, q)])
                groups = [(sum(f[i] for i, _ in g), g) for g in groups]
            for n, g in groups:
                src.append(v); out.append(n / max(np.linalg.norm(n), 1e-20))
                for i, q in g: t[i][q] = len(src) - 1
        return (p[src], np.array(t), *(np.asarray(k, float)[src] for k in (m.c, m.a, m.b, m.d)), np.array(out))
def shade(c, k, shine=None): return (c[0] * k, c[1] * k, c[2] * k, c[3] if shine is None else shine)
def rot(axis, a):
    x, y, z = np.asarray(axis, float) / np.linalg.norm(axis); c, s = math.cos(a), math.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])
def frame(d, up=(0, 1, 0)):
    d = np.asarray(d, float); d /= np.linalg.norm(d); u = np.asarray(up, float); u = u if abs(d @ u) < .95 else np.array([1., 0, 0]); x = np.cross(u, d); x /= np.linalg.norm(x); return x, np.cross(d, x), d
def grid(rows, close=True, caps=(False, False)):
    """triangles over rings of equally many points: rows of points going along, each ring counter-clockwise seen from the front (looking back along the way)"""
    n = len(rows[0]); pts = [q for r in rows for q in r]; tri = []
    for i in range(len(rows) - 1):
        for k in range(n if close else n - 1): a, b, c, d = i * n + k, i * n + (k + 1) % n, (i + 1) * n + k, (i + 1) * n + (k + 1) % n; tri += [(a, c, b), (b, c, d)]
    if caps[0]: tri += [(0, k, k + 1) for k in range(1, n - 1)]
    if caps[1]: e = (len(rows) - 1) * n; tri += [(e, e + k + 1, e + k) for k in range(1, n - 1)]
    return pts, tri
def tube(path, radii, sides=6, caps=(True, True), twist=0, flat=1.):
    rows = []; path = [np.asarray(q, float) for q in path]; x0 = None
    for i, q in enumerate(path):
        d = path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]; x, y, d = frame(d) if x0 is None else (lambda dd: (lambda xx: (xx, np.cross(dd, xx), dd))((x0 - dd * (x0 @ dd)) / np.linalg.norm(x0 - dd * (x0 @ dd))))(d / np.linalg.norm(d)); x0 = x
        rows.append([q + (x * math.cos(2 * pi * k / sides + twist * i) + y * math.sin(2 * pi * k / sides + twist * i) * flat) * radii[i] for k in range(sides)])
    return grid(rows, caps=caps)
def lathe(profile, sides=16):  # (r, z) going on; round z, the outside where the way goes forward along z
    return grid([[(r * math.cos(2 * pi * k / sides), r * math.sin(2 * pi * k / sides), z) for k in range(sides)] for r, z in profile])
def ico(n):
    g = (1 + 5 ** .5) / 2; v = [np.array(q, float) / math.sqrt(1 + g * g) for q in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]
    f = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(n):
        mid = {}; new = []
        def half(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: q = v[a] + v[b]; v.append(q / np.linalg.norm(q)); mid[k] = len(v) - 1
            return mid[k]
        for a, b, c in f: p, q, r = half(a, b), half(b, c), half(c, a); new += [(a, p, r), (b, q, p), (c, r, q), (p, q, r)]
        f = new
    return v, [(a, c, b) for a, b, c in f]
def fib(n, turn=0): return [np.array([math.cos(k * 2.399963 + turn) * math.sqrt(1 - y * y), y, math.sin(k * 2.399963 + turn) * math.sqrt(1 - y * y)]) for k in range(n) for y in [1 - 2 * (k + .5) / n]]
def lumps(d, seed=0, much=.06): return 1 + much * (math.sin(d[0] * 5.1 + seed) * math.cos(d[1] * 4.3 - seed * 2) + .7 * math.sin(d[2] * 7.3 + d[0] * 3.1 + seed * 3) + .4 * math.sin(d[1] * 11 + d[2] * 9 + seed))
def plate(outline, x0, x1, bevel=.012):
    """an outline in (z, y), counter-clockwise, as a plate from x0 to x1 with broken edges"""
    q = [np.array(k, float) for k in outline]; mid = sum(q) / len(q); inner = [k + (mid - k) / np.linalg.norm(mid - k) * bevel for k in q]; at = lambda ring, x: [(x, k[1], k[0]) for k in ring]
    return grid([at(inner, x0), at(q, x0 + bevel), at(q, x1 - bevel), at(inner, x1)], caps=(True, True))
def slab(w, h, l, round_=.05, bevel=.012):  # lying flat, its corners round: x, y, z whole sizes
    pts = [(sx * (w / 2 - round_) + math.cos(a) * round_, sz * (l / 2 - round_) + math.sin(a) * round_) for sx, sz, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for a in (a0, a0 + pi / 4, a0 + pi / 2)]
    ring = lambda y, k: [(x - math.copysign(k, x), y, z - math.copysign(k, z)) for x, z in pts]; return grid([ring(h / 2, bevel), ring(h / 2 - bevel, 0), ring(-h / 2 + bevel, 0), ring(-h / 2, bevel)], caps=(True, True))

SNOW, ICE = (.88, .92, .98, .15), (.50, .62, .78, .1); WOOD, DARK = (.56, .33, .15, .25), (.045, .032, .028, .1); STEEL, RUBBER, RED, BRASS = (.42, .46, .52, .9), (.05, .055, .065, .3), (.62, .05, .035, .6), (.85, .52, .12, 1.); ROPE = (.50, .36, .18, .05)
def yeti():
    m = Mesh(); rnd = random.Random(4); R = .66; parts = [q * R for q in fib(30)]; near = lambda q: min(range(30), key=lambda i: float(np.linalg.norm(parts[i] - q))); seeds = [rnd.random() for _ in parts]
    v, f = ico(2); by = {}
    for a, b, c in f: by.setdefault(near((v[a] + v[b] + v[c]) / 3 * R), []).append((a, b, c))
    for k, tri in by.items():
        ids = sorted({i for t in tri for i in t}); m.add([v[i] * R * lumps(v[i], 1, .05) for i in ids], [tuple(ids.index(i) for i in t) for t in tri], [shade(ICE, .75 + .25 * v[i][1]) for i in ids], 0, 0, parts[k], seeds[k])
    face = np.array([0, .10, .995]); face /= np.linalg.norm(face)
    for n, d in enumerate(fib(430, 1.)):  # the shag: soft locks lying over each other, bent down, each running out into three thin ends. Lit like one round soft body, so no lock looks like a piece of paper
        front = d @ face
        if front > .80: continue
        d = d + np.array([rnd.uniform(-.05, .05) for _ in range(3)]); d /= np.linalg.norm(d); down = np.array([rnd.uniform(-.35, .35), -1., rnd.uniform(-.35, .35)]); lie = down - d * (down @ d); lie = lie / (np.linalg.norm(lie) + .15); lie /= max(np.linalg.norm(lie), .6); side = np.cross(d, lie); side /= np.linalg.norm(side) + 1e-9
        long = rnd.uniform(.26, .46) * (1.12 if front > .62 else 1); wide = rnd.uniform(.062, .088); k = near(d * R); tint = rnd.uniform(.90, 1.06); lift = rnd.uniform(.12, .24); rows = []; col = []; ts = []; ns = []
        def put(t, w, up=0.):
            mid = d * (R * .94 + lift * math.sin(min(1, t * 1.15) * pi * .62) - .16 * t * t * t + up - abs(w) ** 2 * .9) + lie * long * t + side * w; rows.append(mid); ns.append(d * .8 + mid / np.linalg.norm(mid) * .6 + side * w * 3.5 + lie * .25 * t); c = max(0, 1 - t * 1.02) ** 1.15; col.append(tuple((np.array(ICE) * .55 * c + np.array(SNOW) * (1 - c)) * tint)); ts.append(t); return len(rows) - 1
        r0 = [put(0, w * wide) for w in (-.8, .8)]; r1 = [put(.34, w * wide, .02 * (w == 0)) for w in (-1., 0, 1.)]; r2 = [put(.70, w * wide, .012 * (w == 0)) for w in (-.80, 0, .80)]; tips = [put(e, w * wide) for w, e in ((-.62, .92 + .22 * rnd.random()), (.50, .92 + .22 * rnd.random()))]
        tri = [(r0[0], r1[0], r1[1]), (r0[0], r1[1], r0[1]), (r0[1], r1[1], r1[2]), (r1[0], r2[0], r2[1]), (r1[0], r2[1], r1[1]), (r1[1], r2[1], r2[2]), (r1[1], r2[2], r1[2]), (r2[0], tips[0], r2[1]), (r2[1], tips[1], r2[2])]
        m.add(rows, tri, col, 1, ts, parts[k], seeds[k], normals=ns)
    for d in fib(1050, 2.):  # and fine short hair on the upper half, which only the rider sees, from close by: there the big locks would look like paper
        if d[1] < .06: continue
        d = d + np.array([rnd.uniform(-.03, .03) for _ in range(3)]); d /= np.linalg.norm(d); lie = np.array([d[0] + rnd.uniform(-.5, .5), -.25, d[2] + rnd.uniform(-.5, .5)]); lie -= d * (lie @ d); lie /= np.linalg.norm(lie) + 1e-6; side = np.cross(d, lie); reach, w = rnd.uniform(.12, .21), rnd.uniform(.010, .016); k = near(d * R); tint = rnd.uniform(.94, 1.05)
        rows = [d * R * .97 - side * w, d * R * .97 + side * w, d * (R + reach * .42) + lie * reach * .30 - side * w * .75, d * (R + reach * .42) + lie * reach * .30 + side * w * .75, d * (R + reach * .52) + lie * reach]; g = [.0, .0, .6, .6, 1.]
        m.add(rows, [(0, 1, 3), (0, 3, 2), (2, 3, 4)], [tuple((np.array(ICE) * .72 * (1 - q) + np.array(SNOW) * q) * tint) for q in g], 3, [0, 0, .4, .4, .8], parts[k], seeds[k], normals=[d] * 5)
    k = near(face * R); x, y, z = frame(face); piv, seed = parts[k], seeds[k]; put = lambda px, py, pz: x * px + y * py + z * pz
    def dome(cx, cy, cz, rx, ry, rz, colour, n=10, rings=4, edge=None):  # a cushion looking out of the face
        rows = [[put(cx + rx * math.cos(2 * pi * q / n) * math.sin(b), cy + ry * math.sin(2 * pi * q / n) * math.sin(b), cz + rz * math.cos(b)) for q in range(n)] for b in [pi / 2 * (rings - i) / rings for i in range(rings)]]; pts, tri = grid(rows); e = len(pts); pts.append(put(cx, cy, cz + rz)); tri += [(e - n + q, e, e - n + (q + 1) % n) for q in range(n)]
        m.add(pts, tri, [edge or colour] * n + [colour] * (e + 1 - n), 2, 0, piv, seed)
    skin = (.10, .24, .46, .3); dome(0, 0, R * .62, .54, .47, .23, skin, 14, 4, shade(skin, .5))
    for q in (-1, 1): dome(q * .20, .17, .69, .190, .215, .135, (.95, .95, .92, .9), 12, 4); dome(q * .165, .14, .797, .078, .094, .045, (.015, .015, .02, 1.), 8, 2)
    dome(0, -.215, .695, .34, .185, .055, (.09, .012, .016, .5), 14, 2, (.03, .05, .10, .2)); dome(0, -.300, .727, .17, .072, .03, (.72, .16, .17, .6), 10, 2)  # a mouth wide open, and a tongue
    for px, py, s in ((-.20, -.110, -1.5), (.20, -.110, -1.5), (-.065, -.070, -.9), (.065, -.070, -.9), (-.14, -.355, 1.1), (.14, -.355, 1.1)):
        rows = [[put(px + .032 * k * math.cos(2 * pi * q / 5), py + s * h, .735 + .022 * k * math.sin(2 * pi * q / 5)) for q in range(5)] for h, k in ((0, 1.), (.05, .7))]; rows = rows if s > 0 else [r[::-1] for r in rows]; pts, tri = grid(rows); pts.append(put(px, py + s * .095, .74)); tri += [(5 + q, 10, 5 + (q + 1) % 5) for q in range(5)]; tri = [(a, c, b) for a, b, c in tri]; m.add(pts, tri, (.93, .90, .80, .6), 2, 0, piv, seed)
    for q in (-1, 1):  # horns, a ram's
        root = np.array([q * .33, .50, .30]); k = near(root); path = [root + np.array([q * (.20 * t + .10 * math.sin(t * 3)), .30 * t - .10 * t * t, .05 * t + .10 * t * t]) for t in (0, .2, .4, .6, .8, 1)]; pts, tri = tube(path, [.095, .088, .075, .056, .034, .006], 7); m.add(pts, tri, [shade((.50, .36, .22, .5), .55 + .45 * (i // 7 % 2) + .08 * (i // 7)) for i in range(len(pts))], 2, 0, parts[k], seeds[k])
    return m.done()
def cable():
    m = Mesh(); n = 46; path = [(0, 0, 7.5 * math.copysign(abs(2 * i / n - 1) ** 1.25, 2 * i / n - 1)) for i in range(n + 1)]; rad = [.003 + .031 * (1 - max(0, abs(z) / 7.5 - .25) / .75) ** .8 for _, _, z in path]
    pts, tri = tube(path, rad, 6, twist=.75); m.add(pts, tri, [shade((.16, .18, .21, .8), 1.5 if k % 6 % 2 else .8) for k in range(len(pts))], 0, [q[2] / 15 + .5 for q in pts])  # steel, wound; so thin at both ends that nobody sees where it stops
    wheel = [(.028, -.034), (.098, -.036), (.140, -.034), (.146, -.028), (.142, -.020), (.108, -.008), (.108, .008), (.142, .020), (.146, .028), (.140, .034), (.098, .036), (.028, .034)]
    for z in (-.25, .25):  # they run on top of the rope, the rope in the groove
        pts, tri = lathe(wheel, 18); pts = [(c + .0, a + .143, b + z) for a, b, c in pts]; tri = [(a, b, c) for a, b, c in tri]; col = []
        for i in range(len(pts)): row, k = divmod(i, 18); col.append(shade(STEEL, .9) if row in (0, 1, 10, 11) and k % 6 < 4 else shade(STEEL, .45) if row in (0, 1, 10, 11) else RUBBER if row in (4, 5, 6, 7) else RED)
        m.add(pts, tri, col, 1, 0, (0, .143, z), z)
        pts, tri = tube([(-.075, .143, z), (-.066, .143, z), (.062, .143, z), (.072, .143, z)], [.022, .030, .030, .022], 8); m.add(pts, tri, STEEL, 2)
    for x0, x1 in ((.040, .058), (-.058, -.040)):  # two cheeks hold the wheels and go down on both sides of the rope
        pts, tri = plate([(-.31, .135), (-.29, .185), (-.21, .185), (-.13, .10), (.13, .10), (.21, .185), (.29, .185), (.31, .135), (.12, -.08), (.085, -.20), (-.085, -.20), (-.12, -.08)][::-1], x0, x1, .006); m.add(pts, tri, [shade(RED, 1 if q[1] > -.05 else .8) for q in pts], 2)
    pts, tri = slab(.24, .024, .34, .04, .006); m.add([(x, y - .206, z) for x, y, z in pts], tri, STEEL, 2)  # its foot, on the yoke
    for x in (-.085, .085):
        for z in (-.11, .11): pts, tri = tube([(x, -.195, z), (x, -.182, z), (x, -.176, z)], [.020, .020, .012], 6); m.add(pts, tri, shade(STEEL, .6), 2)
    pts, tri = slab(.80, .034, .085, .03, .008); m.add([(x, y + 1.880, z) for x, y, z in pts], tri, [shade(RED, .9) for q in pts], 3)  # the yoke across the board's belly, from which the seat hangs
    for q in (-1, 1):  # the seat: a plank on two ropes, a knot under it and a ring at the top
        for z in (-.0,):
            path = [(q * .335, 1.875, 0), (q * .335, 1.80, 0), (q * .338, 1.4, .004), (q * .338, 1.0, -.004), (q * .335, .735, 0), (q * .335, .648, 0), (q * .335, .628, 0), (q * .335, .590, 0)]
            pts, tri = tube(path, [.018, .015, .015, .015, .015, .015, .034, .020], 6, twist=.8); m.add(pts, tri, [shade(ROPE, 1.1 if k % 6 % 2 else .65) for k in range(len(pts))], 3)
        pts, tri = lathe([(.022, -.016), (.040, -.016), (.044, 0), (.040, .016), (.022, .016), (.016, 0), (.022, -.016)], 10); m.add([(q * .335 + a, c + .728, b) for a, b, c in pts], [(a, c, b) for a, b, c in tri], STEEL, 3)
    pts, tri = slab(.78, .048, .27, .05, .012); m.add([(x, y + .688, z + .06) for x, y, z in pts], tri, [shade(WOOD, .82 + .30 * (.5 + .5 * math.sin(q[2] * 55 + q[0] * 3))) for q in pts], 3)
    return m.done()
def horn():
    import uber_hlsl as U; wide = lambda u: float(U.ENV["HornWide"](u, .2, 0.)); m = Mesh()
    e = wide(1.); sides = 24
    def along(rows, colours, kind=0):  # rows of (u, r, z): turned round the horn at u, z beside it
        pts, tri = lathe([(r, z) for _, r, z in rows], sides); m.add(pts, tri, [colours[i // sides] for i in range(len(pts))], kind, [rows[i // sides][0] for i in range(len(pts))])
    light, honey = shade(WOOD, 1.35), shade(WOOD, 1.0)
    along([(.855, wide(.855) + .010, 0), (.86, wide(.86) + .036, 0), (.88, wide(.88) + .038, 0), (.92, wide(.92) + .032, 0), (.96, wide(.96) + .032, 0), (1., e + .034, 0), (1., e + .058, .07), (1., e + .108, .15), (1., e + .168, .200), (1., e + .182, .220), (1., e + .168, .238), (1., e + .142, .224), (1., e + .078, .14), (1., e + .012, .03), (.97, wide(.97) - .05, 0), (.93, .02, 0)],
        [RED, RED, light, light, honey, honey, light, light, RED, RED, RED, shade(WOOD, .9), shade(WOOD, .55), shade(WOOD, .26), DARK, DARK])  # the wooden bell: it holds the round nose of the board
    along([(.004, .012, -.115), (.004, .044, -.120), (.004, .048, -.106), (.004, .034, -.07), (.004, .030, -.02), (.004, .040, 0), (.012, wide(.012) + .030, 0), (.03, wide(.03) + .034, 0), (.115, wide(.115) + .032, 0), (.125, wide(.125) + .008, 0)], [BRASS] * 6 + [honey, light, honey, RED])  # the mouthpiece, and the wood behind it
    for u in (.21, .38, .56, .74):  # wound with cane, as the old ones are
        w = wide(u); r = w + .025; pts, tri = lathe([(r - .002, -.060), (r + .014, -.052), (r + .008, -.034), (r + .016, -.018), (r + .009, 0), (r + .016, .018), (r + .008, .034), (r + .014, .052), (r - .002, .060)], 14); m.add(pts, tri, [shade((.20, .10, .045, .4), 1.5 if i // 14 % 2 else .7) for i in range(len(pts))], 1, u)
    for which in (0, 1):  # a ring of snow, lumpy, thick enough to be seen from the valley
        n, k = 22, 7; rows = []; piv = []
        for i in range(n): a = 2 * pi * i / n; c = np.array([math.cos(a), math.sin(a), 0]); rows.append([c + (c * math.cos(2 * pi * q / k) + np.array([0, 0, 1.]) * math.sin(2 * pi * q / k)) * .125 * (1 + .22 * math.sin(i * 2.4 + which * 3) + .16 * math.sin(q * 2.1 + i * 1.7)) for q in range(k)]); piv.append(c)
        pts, tri = grid(rows + [rows[0]]); e0 = m.add(pts, tri, [shade(SNOW, .80 + .2 * (math.cos(2 * pi * (i % k) / k) + 1) / 2) for i in range(len(pts))], 2, float(which))
        for i in range(len(pts)): c = piv[(i // k) % n]; m.b[e0 + i] = (c[0], c[1])
    return m.done()
def spin(rows, sides, m, colours, kind=0, **k):  # turned about y: rows of (r, y), the outside where the way goes up
    pts, tri = lathe([(r, y) for r, y in rows], sides); return m.add([(a, c, b) for a, b, c in pts], [(a, c, b) for a, b, c in tri], [colours[i // sides] for i in range(len(pts))], kind, **k)
def boxy(rows, corner, n=5):  # rings with round corners: (half x, half z, y) going up
    out = []
    for w, d, y in rows:
        r = min(corner, w * .9, d * .9); out.append([(sx * (w - r) + math.cos(a0 + b * pi / 2 / (n - 1)) * r, y, sz * (d - r) + math.sin(a0 + b * pi / 2 / (n - 1)) * r) for sx, sz, a0 in ((1, 1, 0), (-1, 1, pi / 2), (-1, -1, pi), (1, -1, 3 * pi / 2)) for b in range(n)])
    pts, tri = grid(out); return pts, [(a, c, b) for a, b, c in tri]
def cowbell():
    m = Mesh(); gold, lit, deep = (.62, .34, .075, .95), (.86, .54, .16, 1.), (.10, .05, .018, .3); k = 20
    rows = [(.170, .222, -.70), (.196, .258, -.712), (.214, .278, -.70), (.212, .276, -.675), (.196, .256, -.655), (.180, .235, -.55), (.160, .205, -.40), (.140, .175, -.26), (.124, .150, -.17), (.095, .115, -.125), (.03, .04, -.115)]
    pts, tri = boxy(rows, .085); m.add(pts, tri, [(shade(gold, .5), lit, lit, gold, shade(gold, .8), gold, gold, lit, gold, shade(gold, .85), gold)[i // k] for i in range(len(pts))])
    inside = [(.03, .04, -.150), (.108, .134, -.19), (.144, .188, -.40), (.170, .222, -.70)]; pts, tri = boxy(inside, .075); m.add(pts, tri, [(deep, deep, deep, shade(gold, .35))[i // k] for i in range(len(pts))], inside=True)
    for q in (-1, 1):  # a seam with rivets down each narrow side, and a flower pressed into each broad one
        for y, z in ((-.62, .238), (-.50, .222), (-.38, .200), (-.26, .175)):
            v, f = ico(0); m.add([(a * .016, b * .016 + y, c * .012 + z * q) for a, b, c in v], f, lit)
        for n in range(6):
            a = n * pi / 3; v, f = ico(0); m.add([(q * (.172 + (-.42 - (-.42 + .062 * math.sin(a))) * -.10 + x * .012), -.42 + .062 * math.sin(a) + y * .034, .062 * math.cos(a) + z * .034) for x, y, z in v], f, lit)
        v, f = ico(0); m.add([(q * .174 + x * .018, -.42 + y * .030, z * .030) for x, y, z in v], f, (.62, .05, .035, .6))
    pts, tri = tube([(0, -.13, -.075), (0, -.085, -.080), (0, -.060, -.045), (0, -.055, 0), (0, -.060, .045), (0, -.085, .080), (0, -.13, .075)], [.018] * 7, 7); m.add(pts, tri, shade(STEEL, .8))
    leather, thread = (.16, .055, .022, .35), (.80, .66, .36, .2); path = [(-.05, -.068), (-.150, -.052), (-.186, -.012), (-.182, .044), (-.120, .062), (0, .066), (.120, .062), (.182, .044), (.186, -.012), (.150, -.052), (.05, -.068), (0, -.070)]
    outer = []; inner = []
    for i, (x, y) in enumerate(path): a, b = path[i - 1], path[(i + 1) % len(path)]; d = np.array([b[0] - a[0], b[1] - a[1]]); d /= np.linalg.norm(d); nx, ny = -d[1], d[0]; outer.append((x + nx * .006, y + ny * .006)); inner.append((x - nx * .006, y - ny * .006))
    rings = []
    for (ox, oy), (ix, iy) in zip(outer, inner): rings.append([(ox, oy, -.075), (ox, oy, -.055), (ox, oy, .055), (ox, oy, .075), (ix, iy, .075), (ix, iy, -.075)])
    pts, tri = grid(rings + [rings[0]]); vol = sum(np.dot(np.cross(np.array(pts[a]), np.array(pts[b])), np.array(pts[c])) for a, b, c in tri); tri = tri if vol < 0 else [(a, c, b) for a, b, c in tri]
    m.add(pts, tri, [thread if i % 6 in (0, 3) else leather for i in range(len(pts))])
    pts, tri = tube([(0, -.16, 0), (0, -.40, 0), (0, -.60, 0), (0, -.655, 0), (0, -.70, 0), (0, -.76, 0), (0, -.80, 0), (0, -.815, 0)], [.014, .014, .018, .05, .072, .072, .045, .01], 10); m.add(pts, tri, [shade(STEEL, .55 if i // 10 < 2 else .8) for i in range(len(pts))], 1)
    for i, (x, y, z) in enumerate(m.p):
        if y < -.115: m.p[i] = (x * 1.32, (y + .06) * 1.32 - .06, z * 1.32)  # a big one
        elif y < -.07: m.p[i] = (x, y - .01, z)
    return m.done()
def fondue():
    m = Mesh(); red, cream, cheese, crust = (.56, .035, .022, .9), (.86, .80, .66, .8), (.92, .58, .10, .7), (.42, .19, .055, .1)
    spin([(.02, -.150), (.19, -.150), (.235, -.120), (.285, -.03), (.300, .06), (.296, .15), (.312, .175), (.312, .200), (.296, .212), (.276, .200), (.270, .150)], 26, m, [shade(red, .5), shade(red, .6), red, red, red, shade(red, 1.2), cream, cream, cream, cream, shade(cream, .6)])
    n = 26; rows = [[((r + .010 * math.sin(k * 5 * 2 * pi / n) * (j == 0)) * math.cos(2 * pi * k / n), y, (r + .010 * math.sin(k * 5 * 2 * pi / n) * (j == 0)) * math.sin(2 * pi * k / n)) for k in range(n)] for j, (r, y) in enumerate(((.272, .162), (.18, .172), (.09, .170), (.01, .172)))]; pts, tri = grid(rows); m.add(pts, tri, out=(0, 1, 0), colour=[shade(cheese, (.80, 1., 1.06, 1.1)[i // n]) for i in range(len(pts))])
    for a, w, long in ((.6, .036, .20), (2.0, .028, .13), (3.3, .040, .24), (4.4, .026, .10), (5.5, .034, .17)):  # it has boiled over
        c, s = math.cos(a), math.sin(a); r = lambda y: .306 if y > .13 else .300 - max(0, .06 - y) * .17 + .004; path = [(c * .262, .172, s * .262), (c * .292, .214, s * .292), (c * .318, .196, s * .318)] + [(c * (r(y) + .010), y, s * (r(y) + .010)) for y in (.195 - long * .5, .195 - long * .85, .195 - long)]; pts, tri = tube(path, [w * .9, w, w, w * .75, w * .95, w * .4], 7, flat=.55); m.add(pts, tri, cheese)
    pts, tri = tube([(.27, .12, 0), (.36, .135, 0), (.46, .155, 0), (.54, .17, 0), (.57, .175, 0)], [.040, .030, .032, .036, .015], 8, flat=.7); m.add(pts, tri, shade(red, .9))  # its one handle
    for i, (a, long) in enumerate(((3.5, 1.9), (2.75, 1.55), (3.14, 2.2), (2.35, 1.25), (3.95, 1.4))):
        n = 14; ring = [(math.cos(k * 2 * pi / 5) * .030, math.sin(k * 2 * pi / 5) * .030, 0) for k in range(5)]; pts, tri = grid([ring] * n, caps=(True, True)); m.add(pts, tri, cheese, 1, [1 - (j // 5) / (n - 1) for j in range(len(pts))][::-1], (a, long, 0), i / 5, normals=[np.array(q, float) / .030 for q in pts])
    for i in range(6):
        a = i * 1.047; n = 9; ring = [(math.cos(k * 2 * pi / 5) * .018, 0, math.sin(k * 2 * pi / 5) * .018) for k in range(5)]; pts, tri = grid([ring] * n, caps=(True, True)); m.add(pts, [(a_, c, b) for a_, b, c in tri], cheese, 2, [(j // 5) / (n - 1) for j in range(len(pts))], (.10 * math.cos(a), .10 * math.sin(a), 0), i / 6, normals=[np.array(q, float) / .018 for q in pts])
    pts, tri = tube([(0, 0, .60), (0, 0, .64), (0, 0, .74), (0, 0, .82), (0, 0, .86), (0, 0, .875)], [.03, .082, .080, .060, .050, .02], 12, flat=.62); m.add(pts, tri, [(WOOD, shade(WOOD, 1.3), shade(WOOD, 1.2), WOOD, STEEL, STEEL)[i // 12] for i in range(len(pts))], 3)
    for x in (-.058, 0, .058): pts, tri = tube([(x * .4, 0, .855), (x, 0, .895), (x, 0, .98), (x, 0, 1.08), (x, .004, 1.13)], [.011, .013, .012, .010, .002], 7); m.add(pts, tri, STEEL, 3)
    pts, tri = slab(.15, .10, .11, .028, .02); rnd = random.Random(2); m.add([(x * (1 + rnd.uniform(-.05, .05)), y, z + 1.03) for x, y, z in pts], tri, [crust if y > 0 else (.86, .60, .28, .1) for x, y, z in pts], 3)
    return m.done()
def lump(r, seed, n=1): v, f = ico(n); return [q * r * lumps(q, seed, .16) for q in v], f, [shade(SNOW, .74 + .26 * (q[1] * .5 + .5)) for q in v]
def avalanche():
    m = Mesh(); boot, sole, cuff, lace = (.030, .034, .045, .5), (.55, .56, .58, .2), (.62, .05, .035, .3), (.75, .62, .15, .3)
    for n in range(4):  # four boots a side, hanging down from the hub, toes ahead
        for q in (-1, 1):
            t = (n + (.5 if q > 0 else 0)) * 2 * pi / 4; X = q * .12
            rows = [[(X + w * math.cos(a), y + h * math.sin(a), z) for a in [2 * pi * k / 8 for k in range(8)]] for z, w, y, h in ((-.075, .020, .010, .020), (-.066, .040, .008, .036), (-.02, .046, .010, .042), (.05, .046, .000, .034), (.12, .046, -.008, .027), (.160, .030, -.012, .018), (.168, .010, -.014, .008))]
            pts, tri = grid(rows, caps=(True, True)); pts = [(x, max(y, -.030), z) for x, y, z in pts]; m.add(pts, tri, [sole if y < -.024 else boot for x, y, z in pts], 0, t)
            pts, tri = tube([(X, .02, -.024), (X, .08, -.026), (X, .125, -.030), (X, .150, -.032), (X, .152, -.032)], [.040, .042, .043, .050, .030], 8); m.add(pts, tri, [boot if i // 8 < 2 else cuff for i in range(len(pts))], 0, t)
            pts, tri = slab(.074, .014, .024, .006, .004); m.add([(x + X, y + .036, z + .052) for x, y, z in pts], tri, lace, 0, t)
            arc = [(X, .335 - (.335 + .02 * k) * math.cos(k * .115), -.05 - (.335 + .02 * k) * math.sin(k * .115)) for k in range(9)]; pts, tri = tube(arc, [.034, .034, .031, .027, .022, .017, .012, .007, .002], 6); m.add(pts, tri, [shade(SNOW, .92 - .02 * (i // 6)) for i in range(len(pts))], 0, t)  # the wind behind each heel
    for q in (-1, 1):  # sawn wood: bark, and rings
        z = q * .70; rows = [(.148, z - q * .10), (.156, z - q * .06), (.152, z - q * .01), (.140, z + q * .012), (.104, z + q * .014), (.100, z + q * .014), (.066, z + q * .015), (.062, z + q * .015), (.030, z + q * .016), (.004, z + q * .016)]; bark, pale, ring = (.13, .065, .03, .1), (.74, .50, .26, .2), (.45, .24, .10, .2)
        pts, tri = lathe(rows, 16); m.add(pts, tri if q > 0 else [(a, c, b) for a, b, c in tri], [(bark, bark, bark, pale, pale, ring, pale, ring, pale, ring)[i // 16] for i in range(len(pts))], 2)
    rnd = random.Random(9)
    for n, (x, y, z, r) in enumerate(((-.05, -.62, -1.00, .30), (.52, -.48, -1.35, .24), (-.58, -.40, -1.45, .26), (.12, -.05, -1.62, .36), (-.42, .18, -1.95, .20), (.55, .12, -2.05, .28), (-.10, .42, -2.35, .22), (.26, -.55, -2.20, .30), (-.60, -.45, -2.45, .24), (.05, -.10, -2.80, .20), (.70, -.20, -1.70, .12), (-.78, .05, -1.75, .13))):
        p, f, c = lump(r, n * 1.7, 2 if r > .23 else 1); m.add(p, f, c, 1, 0, (x, y, z), (n * .37) % 1)
    return m.done()
def edelweiss():
    m = Mesh(); wool, vein, green, felt, leaf = (.92, .93, .86, .1), (.70, .76, .66, .1), (.22, .33, .20, .1), (.80, .82, .74, .1), (.72, .76, .68, .1)  # felt all round: green undersides made another plant of it
    def petal(long, wide, turn, lift, kind=0):  # pointed, felted, folded along its middle
        rows = []; col = []
        for u in (0, .10, .25, .42, .60, .76, .90, 1.):
            w = wide * (math.sin(pi * min(1, .14 + u * .86) ** .85)) if u < 1 else .004; z = .10 + (long - .10) * u; y = lift - .05 * u * u
            rows.append([(-w, y + .020, z), (-w * .55, y + .034, z), (0, y + .016, z), (w * .55, y + .034, z), (w, y + .020, z), (w * .5, y - .010, z), (0, y - .018, z), (-w * .5, y - .010, z)]); col += [shade(wool, .92), wool, vein if u < .8 else wool, wool, shade(wool, .92)] + ([green, leaf, green] if u < .2 else [leaf, felt, leaf])
        pts, tri = grid(rows, caps=(True, True)); vol = sum(np.dot(np.cross(np.array(pts[a]), np.array(pts[b])), np.array(pts[c])) for a, b, c in tri); m.add(pts, tri if vol < 0 else [(a, c, b) for a, b, c in tri], col, kind, turn)
    for n in range(1, 8):
        if n != 4: petal(.97 if n % 2 == 0 else .88, .165, n * pi / 4 if n < 4 else (n - 8) * pi / 4, .012 + .012 * (n % 3))
    for n in range(7): a = n * 2 * pi / 7; r = .088; spin([(.044, .045), (.050, .075), (.046, .100), (.028, .118), (.004, .122)], 9, m, [shade((.80, .50, .05, .2), k) for k in (.45, .8, 1.05, 1.25, 1.35)], 1); e = 45; m.p[-e:] = [(x + r * math.cos(a), y, z + r * math.sin(a)) for x, y, z in m.p[-e:]]
    spin([(.060, .050), (.064, .090), (.056, .120), (.034, .142), (.004, .148)], 10, m, [shade((.88, .60, .08, .2), k) for k in (.45, .8, 1.05, 1.25, 1.35)], 1)
    spin([(.150, .040), (.158, .052), (.146, .062), (.02, .066)], 18, m, [green, shade(wool, .9), shade(wool, .8), vein], 1)
    return m.done()
def storm():
    m = Mesh(); rnd = random.Random(5)
    for n in range(6):  # bands of driven snow, thick in the middle, thin to the ends
        N = 30; rows = []; ts = []; col = []; wide = (.145, .10, .16, .12, .145, .10)[n]
        for i in range(N):
            t = i / (N - 1); k = math.sin(pi * t) ** .55 if 0 < t < 1 else 0; k = max(k, .12); w = wide * k * (.55 + .75 * t); d = .022 * k * (.6 + .7 * t); rows.append([(-d, 0, 0), (0, -w, 0), (d, 0, 0), (0, w, 0)]); ts += [t] * 4; c = shade(SNOW, .80 + .20 * math.sin(i * .9 + n) ** 2); col += [shade(ICE, 1.15), shade(c, .82), c, SNOW]
        pts, tri = grid(rows); m.add(pts, [(a, c, b) for a, b, c in tri], col, 0, ts, (n * 2 * pi / 6 + (n % 2) * .3, 0, 0), n / 6, normals=[np.array(q, float) for q in ((-1, -.2, 0), (0, -1, 0), (1, .2, 0), (0, 1, 0))] * N)
    for n, (a, y, r, k) in enumerate(((.4, .5, .72, .075), (1.9, 1.1, .92, .09), (3.0, .25, .60, .06), (4.1, .85, .86, .10), (5.4, 1.45, 1.02, .07), (2.5, 1.55, 1.00, .055))): p, f, c = lump(k, n, 1); m.add(p, f, c, 1, 0, (a, y, r), n / 6)
    e = len(m.p)
    for lo, hi, r in ((-.10, .04, .13), (0, .12, .105), (.09, .21, .075)): spin([(.01, lo + .01), (r, lo), (r * .55, (lo + hi) / 2), (.006, hi)], 9, m, [(.01, .035, .025, .1), (.03, .13, .08, .1), (.02, .10, .07, .1), (.40, .52, .52, .1)], 1, pivot=(5.0, .95, .95), seed=.5)
    spin([(.02, -.19), (.024, -.09)], 6, m, [(.16, .08, .035, .1)] * 2, 1, pivot=(5.0, .95, .95), seed=.5)  # a small fir it has pulled up on the way
    return m.done()
BROWN, RED = (.16, .062, .022, .9), (.60, .03, .025, .5)
CUPS = ((.30, .85 - .47 + .22 + .16, .10 + .32), (.31, .85 - .26 + .16 + .18, -.555 + .30), (.31, .85 + .06 + .18, -1.13 + .30))  # to the right of each of the three, as high as a hand would hold it (uber_moves.trip)
def coffee():
    m = Mesh()
    for n, at in enumerate(CUPS):
        piv = np.array(at); wall = [(.003, -.115), (.050, -.115), (.062, -.10), (.088, -.05), (.100, .02), (.106, .10), (.112, .115), (.098, .115), (.088, .05), (.070, -.05), (.003, -.075)]
        stripe = [(.93, .93, .90, .9), (.93, .93, .90, .9), (.93, .93, .90, .9), RED, RED, (.93, .93, .90, .9), (.93, .93, .90, .9), (.93, .93, .90, .9), (.55, .55, .53, .5), (.40, .40, .38, .3), (.30, .30, .28, .3)]
        spin(wall, 14, m, stripe, 0, pivot=piv, seed=float(n)); spin([(.003, -.150), (.085, -.150), (.165, -.122), (.170, -.112), (.085, -.132), (.003, -.132)], 16, m, [(.80, .80, .78, .7), (.80, .80, .78, .7), RED, RED, (.93, .93, .90, .9), (.93, .93, .90, .9)], 0, pivot=piv, seed=float(n))
        pts, tri = tube([np.array([.095 + .075 * math.sin(q), -.005 + .062 * math.cos(q), 0.]) for q in np.linspace(.15, pi - .15, 8)], [.015] * 8, 6); m.add(pts, tri, (.93, .93, .90, .9), 0, 0, piv, float(n))
        v, f = ico(2); m.add([q * .094 for q in v], f, [shade(BROWN, .8 + .5 * max(0, q[1])) for q in v], 1, 0, piv, float(n))
    return m.done()
def scarf():  # knitted ribs along it, broad stripes across, both ends in threads
    m = Mesh(); W, rows, ribs = .15, 66, 10; rib = [(-1 + 2 * i / ribs, .013 if i % 2 else .005) for i in range(ribs + 1)]; ring = [(x * W, y) for x, y in rib] + [(x * W, -y) for x, y in rib[::-1]]; n = len(ring); pts = []; col = []; ts = []
    for r in range(rows + 1):
        t = r / rows; band = int(t * 26) % 4; c = [RED, (.90, .87, .78, .3), RED, (.05, .12, .30, .4)][band]
        for x, y in ring: pts.append((x, y, 0)); col.append(shade(c, .80 + 14 * abs(y))); ts.append(t)
    tri = [q for r in range(rows) for k in range(n) for a, b, c_, d in [(r * n + k, r * n + (k + 1) % n, (r + 1) * n + (k + 1) % n, (r + 1) * n + k)] for q in ((a, b, c_), (a, c_, d))]
    nor = [(0, 1. if k % n <= ribs else -1., 0) for k in range(len(pts))]; m.add(pts, tri, col, 0, ts, normals=nor)
    for k in range(9): x = (-1 + 2 * (k + .5) / 9) * W; q = [(x - .007, 0, 0), (x + .007, 0, 0), (x + .012, .004, .13), (x - .012, .004, .13)]; m.add(q, [(0, 1, 2), (0, 2, 3)], shade(RED if k % 2 else (.90, .87, .78, .3), .9), 1, 1., normals=[(0, 1, 0)] * 4)
    return m.done()
MESHES = {1: yeti, 2: cowbell, 3: fondue, 4: cable, 5: avalanche, 6: edelweiss, 7: horn, 8: storm, 9: coffee, 10: scarf}
def save(path):  # for RideBuild.Props: how many, then for each move its number, points, triangles, and the numbers themselves
    with open(path, "wb") as o:
        np.array([len(MESHES)], "<i4").tofile(o)
        for k, f in MESHES.items():
            p, t, c, a, b, d, n = f(); np.array([k, len(p), len(t)], "<i4").tofile(o); np.concatenate([p, n, c, a, b, d], 1).astype("<f4").tofile(o); t.astype("<i4").tofile(o); print(k, f.__name__, len(p), "points", len(t), "triangles")
if __name__ == "__main__":  # python tools/uber_props.py writes output/uber_props.bin, RideBuild makes the meshes of it
    from pathlib import Path
    save(Path(__file__).resolve().parents[1] / "output/uber_props.bin")
