"""Crockery, jars, pans and other small round things of the hut, modelled as they are made: foot, wall with a thickness, rolled rim, handles that
grow out of the body. Every function returns pieces standing on z = 0 round the z axis; hub_room.py, hub_corner.py and hub_play.py put them in place.
Sides are given as fractions (24.0), so the hut's own coarseness (DET) does not touch them. far=True is for shelves behind the bar."""
import math
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
def path(pts, n):
    """Smooth line through points with exactly n points."""
    P = [Vector(p) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; m = len(P) - 3; out = []
    for k in range(n): t = k / (n - 1) * m; i = min(int(t), m - 1); t -= i; a, b, c, d = P[i:i + 4]; out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out
def glaze(P, T, s=1, a=.55, k=60, ld=1.0, ang=52): return to(P, 'enamel', 'window', s, k=k, ld=ld, ang=ang).tint(*T, a=a)
def metal(P, T=1.0, s=1, reg='brass', a=.95, k=1.0, ld=.9, ang=52): T = T if isinstance(T, tuple) else (T, T, T); return to(P, reg, 'window', s, k=k, ld=ld, ang=ang).tint(*T, a=a)
def wood(P, T=1.0, s=1, a=None, ld=1.0, ang=50): return to(P, 'plank', 'window', s, ld=ld, ang=ang).tint(T, a=a)
def band(q, fn):
    """Paint by height and distance: fn(r, z) of a face's middle gives its tint or None."""
    for i, f in enumerate(q.f):
        c = sum((q.v[j] for j in f), Vector()) / len(f); T = fn(math.hypot(c.x, c.y), c.z)
        if T: a = q.c[i][0][3]; q.c[i] = [(.5 * T[0], .5 * T[1], .5 * T[2], a)] * len(f)
    return q
def strap(pts, w, th, n=12, sides=8.0, flare=1.7):
    """A handle: an oval band that widens where it is pressed onto the wall."""
    N = int(sides); pt = path(pts, n)
    def pf(i, t): e = max(0, 1 - min(t, 1 - t) / .16) ** 2; k = 1 + (flare - 1) * e; return [(th / 2 * (1 + .45 * (k - 1)) * math.cos(2 * math.pi * j / N), w / 2 * k * math.sin(2 * math.pi * j / N)) for j in range(N)]
    return sweep(pt, pf, up=(0, 1, 0), caps=(False, False))
LINER = (.98, .96, .92)
def mug(T, drink=False, far=False, sides=None, stripe=None, inner=None, s=3, ld=1.5):
    """Enamelled mug, 9 cm across and high, handle towards +x."""
    n = float(sides or (16 if far else 26)); R = [(.0325, 0), (.0372, .0040), (.0412, .0145), (.0440, .0450), (.0452, .0850), (.0449, .0902), (.0434, .0920), (.0418, .0900), (.0409, .0800)] if not far else [(.0335, 0), (.0400, .0080), (.0442, .0480), (.0452, .0890), (.0434, .0920), (.0412, .0880)]
    if stripe: R = R[:3] + [(.0440, .0450), (.04455, .0560), (.0449, .0720), (.0452, .0850)] + R[5:]
    R += [(.0404, .0672)] if drink else [(.0397, .0350), (.0360, .0110), (.0270, .0062), (0, .0055)] if not far else [(.0385, .012), (0, .008)]
    q = glaze(lathe(R, n), T, s, k=200, ld=ld)
    if stripe: q = band(q, lambda r, z: stripe if .056 < z < .072 and r > .043 else None)
    if inner: q = band(q, lambda r, z: inner if r < .0412 and z > .003 or z < .0063 and r < .02 else None)
    h = glaze(strap([(.0440, 0, .0750), (.0550, 0, .0795), (.0700, 0, .0755), (.0770, 0, .0580), (.0710, 0, .0370), (.0560, 0, .0240), (.0402, 0, .0190)], .0125, .0072, 7 if far else 12, 5.0 if far else 8.0, 1.35), T, s + 1, k=200, ld=ld, ang=80); out = [q, h]
    if drink: out.append(to(lathe([(.0404, .0676), (.0391, .0660), (.0370, .0655), (0, .0655)], n), 'black', 'window', 0, ang=80, ld=ld).tint(5.5, 2.6, 1.3, a=.8))      # the drink climbs a little at the wall
    return out
def plate(r=.10, T=LINER, rim=None, n=24.0, ld=1.0):
    q = glaze(lathe([(r * .52, 0), (r * .57, .0008), (r * .62, .0042), (r * .95, .0128), (r, .0150), (r * .992, .0172), (r * .955, .0170), (r * .62, .0066), (0, .0056)], n), T, 2, ld=ld); return [band(q, lambda p, z: rim if p > r * .945 else None) if rim else q]
def bowl(r, h, T, inner=None, n=22.0, foot=.5, ld=1.0):
    q = glaze(lathe([(r * foot, 0), (r * (foot + .03), h * .07), (r * .80, h * .32), (r * .95, h * .66), (r, h * .95), (r * .985, h), (r * .955, h * .97), (r * .90, h * .66), (r * .74, h * .33), (r * .40, h * .17), (0, h * .14)], n), T, 5, ld=ld); return [band(q, lambda p, z: inner if (p < r * .93 and z > h * .30 and p / r < .60 + .36 * z / h) or (p < r * .45 and z > h * .10) else None) if inner else q]
CORK = (.66, .46, .28)
def bottle(h, r, T, s, a=.62, cork=True, n=11.0, ld=1.0):
    q = glaze(lathe([(r * .92, 0), (r, h * .02), (r, h * .55), (r * .86, h * .65), (r * .50, h * .765), (r * .34, h * .935), (r * .43, h * .942), (r * .43, h * .975), (r * .25, h * .980)], n), T, s, a, ld=ld)
    c = glaze(lathe([(r * .27, h * .965), (r * .30, h * 1.035), (r * .24, h * 1.05), (0, h * 1.052)], 7.0), CORK, s, .12, ld=.6) if cork else metal(lathe([(r * .47, h * .925), (r * .47, h * .985), (r * .40, h * 1.0), (0, h * 1.004)], 11.0), .95, s, ld=.6); return [q, c]
def jar(h, r, T, s, lid='brass', n=15.0, ld=1.2, glass=False):
    q = glaze(lathe([(r * .94, 0), (r, h * .03), (r, h * .75), (r * .96, h * .815), (r * .87, h * .885)], n), T, s, .6, ld=ld)
    if lid == 'cork': return [q, glaze(lathe([(r * .80, h * .86), (r * .84, h * .975), (r * .78, h), (0, h * 1.003)], n), CORK, s, .12, ld=ld)]
    return [q, metal(lathe([(r * .90, h * .872), (r * .935, h * .880), (r * .935, h * .968), (r * .89, h * .995), (0, h)], n), 1.0, s, lid, .95 if lid == 'brass' else .7, ld=ld)]
def tin(r, h, T, s=1, n=13.0, ld=1.0):
    return [glaze(lathe([(r * .98, 0), (r, h * .02), (r, h * .80), (r * 1.025, h * .805), (r * 1.025, h * .965), (r * .98, h), (0, h * .99)], n), T, s, .6, ld=ld)]
def jug(h, T, s, n=16.0, ld=1.0):
    """Stoneware jug, spout towards -x, handle towards +x."""
    P = lathe([(h * .23, 0), (h * .27, h * .02), (h * .325, h * .16), (h * .345, h * .34), (h * .31, h * .52), (h * .225, h * .70), (h * .195, h * .80), (h * .215, h * .92), (h * .245, h * .985), (h * .235, h), (h * .215, h * .985), (h * .175, h * .82), (h * .17, h * .70)], n)
    def lip(p): k = clamp((p.z / h - .84) / .16) ** 1.5 * clamp((-p.x / max(math.hypot(p.x, p.y), 1e-6) - .72) / .28) ** 1.2; return V(p.x - h * .11 * k, p.y * (1 - .15 * k), p.z + h * .015 * k)
    return [band(glaze(P.fn(lip), T, s, ang=62, ld=ld), lambda r, z: tuple(c * .72 for c in T) if h * .52 < z < h * .60 and r > h * .22 else None), glaze(strap([(h * .185, 0, h * .90), (h * .33, 0, h * .955), (h * .47, 0, h * .84), (h * .475, 0, h * .60), (h * .33, 0, h * .44)], h * .085, h * .05, 9, 6.0, 1.5), T, s + 1, ang=62, ld=ld)]
def pot(r, h, T, n=20.0, ld=1.0):
    """Copper pot with a rolled rim and two riveted brass handles on +y and -y."""
    out = [metal(lathe([(r * .86, 0), (r * .95, h * .02), (r, h * .09), (r * 1.005, h * .90), (r * 1.035, h * .955), (r * 1.05, h * .985), (r * 1.035, h * 1.01), (r * 1.005, h), (r * .975, h * .93), (r * .965, h * .12), (r * .90, h * .06), (0, h * .05)], n), T, 1, 'metal', .94, ld=ld)]
    for s in (-1, 1):
        w = r * .34; z = h * .74; y = s * r; out.append(metal(tube(path([(-w, y * .985, z - .012), (-w, y + s * r * .16, z), (-w * .72, y + s * r * .36, z + .010), (w * .72, y + s * r * .36, z + .010), (w, y + s * r * .16, z), (w, y * .985, z - .012)], 9), .0055, 5.0, (False, False)), 1.1, 2, ld=ld, ang=70))
        for x in (-w, w): out.append(metal(bx(.018, .006, .030).mv(x, y * 1.0, z - .028), 1.1, 3, ld=ld))
    return out
