"""Arches and sign boards for the slopes, each a single swept form: a curved banner with a rounded frame, posts that run into it, one cap of snow, raised letters.

Used by the slope builders through meshkit.Geo:  arch(...)  board(...).  tools/arch_build.py on its own only defines them.
"""
import math
from pathlib import Path

import numpy as np

from meshkit import STRIP, TILE_U

WINDOW = {2: (576, 704), 3: (768, 896), 4: (896, 1024)}  # px of the picture row: chequers, white on red, black on white (to be tinted)
PLAIN = (560 / 1024, 1 - 16 / 2048)  # a white square: plain paint
PITCH = .85  # m along the banner that one chevron (or two chequer squares) takes
FONT = Path(__file__).resolve().parent.parent / "Assets/ThirdParty/Anton/Anton.ttf"
V3 = lambda *q: np.array(q, float)


def loft(g, rings, strip, tints, cap=(True, True), along=None):
    """A skin over rings of the same number of points, with the texture running through. tints: one, or one per step."""
    R = [np.asarray(r, float) for r in rings]
    mid = [r.mean(0) for r in R]
    run = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(mid[:-1], mid[1:])])]) if along is None else along
    n, s0 = len(R[0]), STRIP[strip]
    seam = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(R[len(R) // 2], -1, 0) - R[len(R) // 2], axis=1))])
    v = (s0 + .06 + .88 * seam / seam[-1]) / 8
    sheet = g.chart()
    for i in range(len(R) - 1):
        tint = tints[i] if isinstance(tints, list) else tints
        for k in range(n):
            j = (k + 1) % n
            quad(g, [R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]], [(run[i] / TILE_U, v[k]), (run[i] / TILE_U, v[k + 1]), (run[i + 1] / TILE_U, v[k + 1]), (run[i + 1] / TILE_U, v[k])], tint, (mid[i] + mid[i + 1]) / 2,
                 (sheet, [(run[i], seam[k]), (run[i], seam[k + 1]), (run[i + 1], seam[k + 1]), (run[i + 1], seam[k])]))
    for on, r, m, inner in ((cap[0], R[0], mid[0], mid[1]), (cap[1], R[-1], mid[-1], mid[-2])):
        if on:
            quad(g, list(r), [((q - m)[0] / TILE_U, (s0 + .5 + .2 * np.clip((q - m)[1], -1, 1)) / 8) for q in r], tints[0] if isinstance(tints, list) else tints, inner,
                 (g.chart(), [tuple((q - m) @ e for e in flat(r)) for q in r]))


def flat(r):
    """Two directions along the plane that a ring lies in."""
    a = r[0] - r.mean(0)
    a = a / np.linalg.norm(a)
    n = np.cross(a, r[len(r) // 4] - r.mean(0))
    return a, np.cross(n / np.linalg.norm(n), a)


def quad(g, p, uv, tint, inside, light=None):
    """Adds a face that looks away from a point inside the form. light: its sheet on the lightmap and the corners there."""
    c = np.mean(p, 0)
    n = np.zeros(3)
    for a, b in zip(p, p[1:] + p[:1]):
        n += np.cross(a - c, b - c)
    if np.linalg.norm(n) < 1e-7:
        return
    if n @ (c - inside) < 0:
        p, uv = p[::-1], uv[::-1]
        light = light and (light[0], light[1][::-1])
    if light:
        g.light[len(g.f)] = light
    g.face(p, uv, tint)


def rounded(c, ax, az, w, d, r=.3):
    """A ring: an oblong with cut corners, w along ax and d along az."""
    a, b = w / 2, d / 2
    k = min(a, b) * r
    return np.array([c + ax * x + az * z for x, z in ((a, b - k), (a - k * .3, b - k * .3), (a - k, b), (k - a, b), (k * .3 - a, b - k * .3), (-a, b - k), (-a, k - b), (k * .3 - a, k * .3 - b), (k - a, -b), (a - k, -b), (a - k * .3, k * .3 - b), (a, k - b))])


def banner(g, base, up, out, high, cell, tint, turn=None, field=None, depth=.44, lip=.13, snow=.26, seed=1):
    """The board itself. base, up, out: per station the foot of the picture, the way up and the way the front looks. One picture pitch per step;
    turn[i] < 0 mirrors it, field[i] gives a plain colour instead (behind a title)."""
    n, h = len(base), depth / 2
    side = [(-lip, h * .55), (-lip * .75, h * .95), (-lip * .12, h * 1.12), (0, h * .8), (high, h * .8), (high + lip * .12, h * 1.12), (high + lip * .75, h * .95), (high + lip, h * .55)]
    sec = side + [(r, -d) for r, d in side[::-1]]
    ring = lambda i, s=1.0: np.array([base[i] + up[i] * (high / 2 + (r - high / 2) * s) + out[i] * d * s for r, d in sec])
    R = [ring(i) for i in range(n)]
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(base, axis=0), axis=1))]) / TILE_U
    m = len(sec)
    u0, u1 = (WINDOW[cell][0] + 1) / 1024, (WINDOW[cell][1] - 1) / 1024  # one whole pitch of the picture
    paint = tint if cell == 4 else (1, 1, 1)
    S = np.concatenate([[0], np.cumsum([math.dist(sec[k], sec[(k + 1) % m]) for k in range(m)])])  # round the board, unrolled
    sheet = {k: g.chart() for k in (0, 3, 3 + 8)}  # the pictures apart from the frame, whose dark underside must not run into them
    for i in range(n - 1):
        mid = (R[i].mean(0) + R[i + 1].mean(0)) / 2
        a, b = (u0, u1) if turn is None or turn[i] >= 0 else (u1, u0)
        for k in range(m):
            j = (k + 1) % m
            p = [R[i][k], R[i][j], R[i + 1][j], R[i + 1][k]]
            light = (sheet.get(k, sheet[0]), [(L[i] * TILE_U, S[k]), (L[i] * TILE_U, S[k + 1]), (L[i + 1] * TILE_U, S[k + 1]), (L[i + 1] * TILE_U, S[k])])
            if k in (3, 3 + 8) and not (field and field[i]):
                lo, hi = (.877, .998) if k == 3 else (.998, .877)
                quad(g, p, [(a, lo), (a, hi), (b, hi), (b, lo)], paint, mid, light)
            else:
                s = STRIP["steel"]
                t = field[i] if k in (3, 3 + 8) else tint
                quad(g, p, [(L[i], (s + .1 + .05 * k) / 8), (L[i], (s + .15 + .05 * k) / 8), (L[i + 1], (s + .15 + .05 * k) / 8), (L[i + 1], (s + .1 + .05 * k) / 8)], t, mid, light)
    for i, q in ((0, 1), (n - 1, n - 2)):
        # rounded ends: the frame closes in over a short step
        far = ring(i, .93) + (base[i] - base[q]) / np.linalg.norm(base[i] - base[q]) * .06
        ends = [R[i], far]
        loft(g, ends, "steel", tint, (False, False))
        end = g.chart()
        for k in range(7):  # the end is closed in strips, front to back
            j = k + 1
            quad(g, [far[k], far[j], far[m - 1 - j], far[m - 1 - k]], [(0, (STRIP["steel"] + .2) / 8), (.1, (STRIP["steel"] + .2) / 8), (.1, (STRIP["steel"] + .4) / 8), (0, (STRIP["steel"] + .4) / 8)], tint, base[q] + up[q] * high / 2,
                 (end, [sec[k], sec[j], sec[m - 1 - j], sec[m - 1 - k]]))
    if snow:
        cap(g, base + up * (high + lip * .8), up, out, h * 1.25, snow, seed)


def cap(g, base, up, out, half, thick, seed):
    """One cap of settled snow: thick in the middle, thin at the ends, its lips hanging a little unevenly."""
    n = len(base)
    r = np.random.default_rng(seed)
    soft = lambda q: np.convolve(np.pad(r.uniform(-1, 1, n), 2, "edge"), [q, 1, 1.4, 1, q], "valid") / (3.4 + 2 * q)
    a, b, c = soft(.6), soft(.5), soft(.5)
    rings = []
    for i in range(n):
        e = min(1.0, .22 + min(i, n - 1 - i) * .4)  # the ends run out
        t = thick * e * (1 + .35 * a[i])
        f, k = -.05 - .10 * e * (1 + .9 * b[i]), -.05 - .10 * e * (1 + .9 * c[i])
        sec = [(-half * .8, k - .01), (-half * 1.12, k + .03), (-half * 1.15, t * .35), (-half * .72, t * .86), (0, t), (half * .72, t * .86), (half * 1.15, t * .35), (half * 1.12, f + .03), (half * .8, f - .01)]
        rings.append([base[i] + out[i] * d + up[i] * y for d, y in sec])
    loft(g, rings, "snow", (1, 1, 1))


def letters(g, text, place, high, tint, bpy, deep=.06):
    """Raised letters. place(x, y, z) puts a point of the flat text (x to the right, y up, z towards the reader) into the world."""
    cu = bpy.data.curves.new("letters", "FONT")
    cu.body, cu.font = text, bpy.data.fonts.load(str(FONT), check_existing=True)
    cu.align_x, cu.size, cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u, cu.space_character = "CENTER", 1, deep / high / 2, .012, 0, 2, 1.06
    o = bpy.data.objects.new("letters", cu)
    bpy.context.scene.collection.objects.link(o)
    me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    v = np.array([q.co for q in me.vertices])
    v[:, 1] -= (v[:, 1].min() + v[:, 1].max()) / 2
    v *= high / np.ptp(v[:, 1])
    v[:, 2] -= v[:, 2].min()
    w = [place(*q) for q in v]
    sheet = g.chart()  # seen from the front: the rims take the light of the edge they belong to
    for f in me.polygons:
        if f.normal.z > -.9:  # the backs lie against the board
            i = list(f.vertices)[::-1]
            g.light[len(g.f)] = (sheet, [(v[k][0], v[k][1]) for k in i])
            shade = 1 if f.normal.z > .95 else .62 if f.normal.z > .3 else .28  # darker sides keep the words readable from the side
            g.face([w[k] for k in i], [PLAIN] * len(i), tuple(q * shade for q in tint))
    o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
    bpy.data.objects.remove(o)
    bpy.data.curves.remove(cu)
    return np.ptp(v[:, 0])


def arch(g, x, z, half, h, ground, cell, tint, bpy=None, title=None, back=None, ink=(1, .93, .80), plate=(.055, .06, .09), rise=1.1, high=1.7, seed=1):
    """An arch across the slope at x, z: half its width, h the clear height at the posts, ground(x, z) the snow under them. Riders come from -z."""
    y = ground(x, z)
    foot = lambda a: h - 1.0 + rise * (1 - (a / half) ** 2)
    n = 2 * max(2, round((half - .35) / PITCH))
    A = np.linspace(-half + .35, half - .35, n + 1)
    at = lambda a: V3(x + a, y + foot(a), z)

    def rise_dir(a):
        t = V3(1, -2 * rise * a / half ** 2, 0)
        return V3(-t[1], t[0], 0) / np.linalg.norm(t)
    base, up, out = np.array([at(a) for a in A]), np.array([rise_dir(a) for a in A]), np.tile(V3(0, 0, -1), (n + 1, 1))
    wide = 0
    if title:
        size = high * .66
        ways = [(title, 1)] + ([(back, -1)] if back else [])
        for text, s in ways:
            def put(tx, ty, tz, s=s):
                a = tx * s
                return at(a) + rise_dir(a) * (high / 2 + ty) + V3(0, 0, -s) * (.22 * .8 - .004 + tz)
            wide = max(wide, letters(g, text, put, size, ink, bpy))
    mid = (A[:-1] + A[1:]) / 2
    keep = math.ceil((wide / 2 + .25) / (A[1] - A[0])) * (A[1] - A[0]) if wide else 0
    banner(g, base, up, out, high, cell, tint, turn=-np.sign(mid), field=[plate if abs(a) < keep else None for a in mid] if keep else None, seed=seed)
    # posts: one form from the snow to the snow cap, wide at the foot, swelling where it holds the board
    ax, az = V3(1, 0, 0), V3(0, 0, 1)
    for s in (-1, 1):
        fx = x + s * half
        fy = ground(fx, z)
        end = foot(half - .35)  # the board's lower edge here, above y
        top = y + end + high
        P = [(fy - 1.2, .62, 1.7), (fy + .5, .58, 1.5), (fy + .62, .50, 1.34)]
        lo, hi = fy + .62, y + end - .55
        P += [(lo + (hi - lo) * q, .50 - .10 * q, 1.34 - .56 * q ** .8) for q in (.30, .42, .54, .78, 1)]
        P += [(y + end - .28, .56, .92), (y + end - .16, .60, .96), (top + .16, .60, .96), (top + .27, .54, .88), (top + .32, .36, .66)]
        lean = lambda yy: fx - s * .34 * np.clip((yy - fy) / (y + end - fy), 0, 1)
        dark, white = (.15, .155, .19), (.95, .95, .95)
        tone = [dark, dark, tint, white, tint, tint, tint, tint, dark, dark, dark, dark]
        loft(g, [rounded(V3(lean(q), q, z), ax, az, w, d, .5) for q, w, d in P], "steel", tone, (False, True))
        cx = lean(top)
        snowcap(g, V3(cx, top + .30, z), .66, 1.0, .24, seed + 7 + s)
        g.box((fx, fy + .12, z), (1.5, .8, 2.5), "stone", bevel=.14, seed=seed + s)
        drift(g, V3(fx, fy + .46, z), 1.62, 2.62, .24, seed + 3 * s)
    return wide


def snowcap(g, c, w, d, thick, seed):
    """A soft lump of snow on a post."""
    ax, az, r = V3(1, 0, 0), V3(0, 0, 1), np.random.default_rng(abs(seed))
    j = r.uniform(-.02, .02, 8)
    P = [(-.10, .90, 0), (-.08, 1.06, 1), (.02, 1.10, 2), (thick * .55, .96, 3), (thick * .88, .62, 4), (thick, .22, 5)]
    loft(g, [rounded(c + V3(j[k], y, j[k + 1]), ax, az, w * s, d * s, .9) for y, s, k in P], "snow", (1, 1, 1), (True, True))


def drift(g, c, w, d, thick, seed):
    """Snow lying round a post's foot, highest against the post."""
    ax, az = V3(1, 0, 0), V3(0, 0, 1)
    P = [(-.16, 1.0), (-.05, 1.08), (.10, 1.02), (thick * .8, .80), (thick * 1.35, .50), (thick * 1.6, .30)]
    loft(g, [rounded(c + V3(0, y, 0), ax, az, w * s, d * s, .7) for y, s in P], "snow", (1, 1, 1), (False, True))
