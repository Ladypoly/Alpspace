"""Hut shell and exterior parts (called by hub_build.py)."""
import math, random
import hub_layout as L
from hub_lib import *
IX, IZ0, IZ1 = L.IX, L.IZ0, L.IZ1
CR = .33; LR = .195          # log course height and radius
ry = L.roof_y; TAN = math.tan(L.PITCH); SL = math.cos(L.PITCH)
TRUSS = (-3.6, -6.6, -9.1, -12.6)
WIN = {-1: [(-11.4, 2.2), (-5.2, 2.0)], 1: []}     # side windows: centre y, width; courses 3..6
WZ0, WZ1 = 3 * CR, 7 * CR

def arc(r, a0, a1, n): return [(r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
def logskin(p0, p1, z, seed, n=4, seg=1.9):
    """The visible round of one wall log; the visible side is to the right of p0->p1."""
    R = rnd(seed); a, b = V(*p0, z), V(*p1, z); ln = (b - a).length; k = max(1, round(ln / seg)); R0 = [R.uniform(.985, 1.03) for _ in range(k + 1)]; dz = [R.uniform(-.008, .008) for _ in range(k + 1)]; sh = R.uniform(-.006, .006)
    side = (b - a).normalized().cross(V(0, 0, 1))
    pts = [a.lerp(b, i / k) + V(0, 0, dz[i]) + side * sh for i in range(k + 1)]
    return sweep(pts, lambda i, t: arc(LR * R0[i], -76, 76, n), open_prof=True)

def interior(G, T):
    # floor: one sheet, sill timber in the door
    G.add(sheet(lambda u, v: (-9.12 + 18.24 * v, -14.7 + 13.15 * u, 0), 1, 1, flip=True), 'floor', 1.0)
    T.add(beam((-1.66, -1.375, -.075), (1.66, -1.375, -.075), .35, .15, .012, 2, .002, 5), 'beam', 1.3)
    # side walls
    for sg in (-1, 1):
        for c in range(10):
            z = c * CR + CR / 2; spans = [(IZ0 - .1, IZ1 + .1)]
            if WZ0 - .01 < z < WZ1:
                for cy, w in WIN[sg]:
                    spans = [q for a, b in spans for q in ((a, cy - w / 2), (cy + w / 2, b))]
                spans = [(a, b) for a, b in spans if b - a > .05]; spans.sort()
                if len(WIN[sg]) == 2: spans = [(IZ0 - .1, WIN[sg][0][0] - WIN[sg][0][1] / 2), (WIN[sg][0][0] + WIN[sg][0][1] / 2, WIN[sg][1][0] - WIN[sg][1][1] / 2), (WIN[sg][1][0] + WIN[sg][1][1] / 2, IZ1 + .1)]
            for i, (a, b) in enumerate(spans):
                x = sg * (IX + LR); p, q = ((x, a), (x, b)) if sg < 0 else ((x, b), (x, a))
                G.add(logskin(p, q, z, f'i{sg}{c}{i}', 4 if z < 2 else 3), 'logI', 1.0 if z < 2.4 else .7, ang=60)
    # back wall logs up to the tie beam, boards above
    for c in range(10):
        z = c * CR + CR / 2; G.add(logskin((9.1, IZ0 - LR), (-9.1, IZ0 - LR), z, f'b{c}', 4 if z < 2 else 3), 'logI', .95 if z < 2.4 else .65, ang=60)
    P = Part([V(-9.1, IZ0 - .02, 3.2), V(9.1, IZ0 - .02, 3.2), V(0, IZ0 - .02, ry(0) + .1)], [[0, 1, 2][::-1]], [[(0, -9.1), (0, 9.1), (4.9, 0)][::-1]]); T.add(P, 'ceil', .55)
    # skirting log foot
    for sg in (-1, 1): G.add(beam((sg * 8.97, IZ0, .06), (sg * 8.97, IZ1, .06), .1, .14, .03, 5, .004, 7 + sg), 'beam', .8)
    G.add(beam((-9, IZ0 + .03, .06), (9, IZ0 + .03, .06), .1, .14, .03, 6, .004, 9), 'beam', .8)
    # window casings, seen from both sides
    for sg in (-1, 1):
        for cy, w in WIN[sg]:
            x = sg * 9.2; h = WZ1 - WZ0; zc = (WZ0 + WZ1) / 2
            for s in (-1, 1): T.add(beam((x, cy + s * (w / 2 - .02), WZ0 - .02), (x, cy + s * (w / 2 - .02), WZ1 + .02), .54, .15, .02, 2, .004, f'c{cy}{s}', up=(0, 1, 0)), 'beam', 1)
            T.add(beam((x, cy - w / 2 - .17, WZ1 + .03), (x, cy + w / 2 + .17, WZ1 + .03), .58, .2, .025, 2, .005, f'h{cy}'), 'beam', 1)
            T.add(beam((x, cy - w / 2 - .2, WZ0 - .04), (x, cy + w / 2 + .2, WZ0 - .04), .66, .12, .02, 2, .004, f's{cy}'), 'beam', 1)
            T.add(beam((x, cy, WZ0), (x, cy, WZ1), .07, .07, 0, 1, 0, 1, up=(0, 1, 0), caps=(False, False)), 'beam', .9)
            T.add(beam((x, cy - w / 2, zc + .12), (x, cy + w / 2, zc + .12), .06, .06, 0, 1, 0, 1, caps=(False, False)), 'beam', .9)

def timber(T):
    # roof boards, underside
    e = L.EAVE_X; y0, y1 = L.ROOF_Z0, L.ROOF_Z1; w = e / SL
    for sg in (-1, 1):
        P = Part([V(0, y0, ry(0)), V(0, y1, ry(0)), V(sg * e, y1, ry(e)), V(sg * e, y0, ry(e))], [[0, 1, 2, 3] if sg > 0 else [3, 2, 1, 0]], [[(y0, 0), (y1, 0), (y1, w), (y0, w)]])
        if sg < 0: P.uv = [P.uv[0][::-1]]
        n = (P.v[P.f[0][1]] - P.v[P.f[0][0]]).cross(P.v[P.f[0][2]] - P.v[P.f[0][0]])
        if n.z > 0: P.f = [P.f[0][::-1]]; P.uv = [P.uv[0][::-1]]
        T.add(P, 'ceil', .5)
    # purlins run through both gables, ridge beam
    for i, x in enumerate((0, 3.1, 6.2, 9.05)):
        for sg in ((1,) if x == 0 else (-1, 1)):
            z = ry(x) - (.2 if x == 0 else .17); s = .3 if x == 0 else .24
            T.add(beam((sg * x, y0 + .15, z), (sg * x, y1 - .18, z), s, s * 1.15, .035, 4, .008, f'pu{x}{sg}'), 'beam', .6)
    # common rafters
    for k in range(9):
        y = -14.0 + k * 1.55
        if min(abs(y - t) for t in TRUSS) < .35: y += .45
        for sg in (-1, 1): T.add(beam((sg * .1, y, ry(.1) - .055), (sg * 10.7, y, ry(10.7) - .055), .11, .12, 0, 1, 0, 1, caps=(False, False)), 'beam', .45)
    # trusses
    for i, y in enumerate(TRUSS):
        zt = 3.44; T.add(beam((-9.05, y, zt), (9.05, y, zt), .28, .32, .04, 5, .012, f't{i}', bow=.05), 'beam', .75)
        top = ry(0) - .4
        for sg in (-1, 1):
            T.add(beam((sg * .1, y, ry(.1) - .22), (sg * 9.05, y, ry(9.05) - .22), .24, .26, .035, 3, .008, f'r{i}{sg}'), 'beam', .65)
            T.add(beam((sg * .1, y, 4.45), (sg * 4.15, y, ry(4.15) - .3), .17, .2, .025, 3, .008, f's{i}{sg}'), 'beam', .7)
            T.add(beam((sg * 5.9, y, zt + .1), (sg * 5.9, y, ry(5.9) - .3), .16, .18, .025, 2, .006, f'q{i}{sg}', up=(0, 1, 0)), 'beam', .7)
            for s2 in (-1, 1): T.add(bx(.44, .014, .1).rot('Y', sg * 28).mv(sg * 8.5, y + s2 * .147 - .007, 3.5), 'iron', 1)
        T.add(beam((0, y, 3.3), (0, y, top), .24, .24, .035, 4, .008, f'k{i}', up=(0, 1, 0)), 'beam', .75)
        for s2 in (-1, 1):
            T.add(bx(.13, .014, .62).mv(0, y + s2 * .15 - .007, 3.24), 'iron', 1.2); T.add(bx(.6, .014, .12).mv(0, y + s2 * .15 - .007, 4.42), 'iron', 1)
    # front timber frame
    yf = -1.4
    for sg in (-1, 1):
        for i, x in enumerate((1.77, 4.35, 6.95, 9.12)):
            T.add(beam((sg * x, yf, -.04), (sg * x, yf, ry(x) - .08), .34, .34, .045, 5 if x < 5 else 3, .009, f'p{i}{sg}', up=(0, 1, 0)), 'beam', 1.05)
        T.add(beam((sg * 9.3, yf, 2.84), (0, yf, 2.84), .36, .38, .05, 5, .01, f'hd{sg}', caps=(True, False)), 'beam', 1.05)
        T.add(beam((sg * 6.35, yf, 4.72), (0, yf, 4.72), .24, .24, .035, 4, .008, f'h2{sg}', caps=(True, False)), 'beam', .8)
        for x0, x1 in ((1.94, 4.18), (4.52, 6.78), (7.12, 8.95)):
            T.add(beam((sg * (x0 - .06), yf, .56), (sg * (x1 + .06), yf, .56), .46, .1, .02, 3, .004, f'si{x0}{sg}', caps=(False, False)), 'beam', 1.2)
            # inner wainscot between the posts
            P = Part([V(sg * (x0 - .06), yf - .13, -.02), V(sg * (x1 + .06), yf - .13, -.02), V(sg * (x1 + .06), yf - .13, .53), V(sg * (x0 - .06), yf - .13, .53)], [[0, 1, 2, 3]], [[(0, x0), (0, x1), (.55, x1), (.55, x0)]])
            if sg < 0: P.f = [P.f[0][::-1]]; P.uv = [P.uv[0][::-1]]
            T.add(P, 'plankD', 1)
            m = (x0 + x1) / 2; T.add(beam((sg * m, yf, .6), (sg * m, yf, 2.67), .08, .08, 0, 1, 0, 3, up=(0, 1, 0), caps=(False, False)), 'beam', 1)
            T.add(beam((sg * m, yf, 3.02), (sg * m, yf, min(4.62, ry(m) - .12)), .07, .07, 0, 1, 0, 3, up=(0, 1, 0), caps=(False, False)), 'beam', .7)
            T.add(beam((sg * x0, yf, 2.1), (sg * x1, yf, 2.1), .07, .07, 0, 1, 0, 3, caps=(False, False)), 'beam', 1)
        # knee braces by the door and outside brackets under the front purlins
        T.add(beam((sg * 1.75, yf, 2.12), (sg * 1.22, yf, 2.68), .16, .15, .025, 2, .006, f'kb{sg}'), 'beam', 1)
        for x in (3.1, 6.2, 9.05): T.add(beam((sg * x, yf + .12, ry(x) - 1.25), (sg * x, .45, ry(x) - .3), .15, .17, .025, 2, .008, f'br{x}{sg}', caps=(False, True)), 'beam', .8)
    T.add(beam((0, yf, 4.8), (0, yf, ry(0) - .3), .22, .22, .03, 3, .006, 'cp', up=(0, 1, 0)), 'beam', .7)

def exterior(W):
    R = rnd('ext')
    for sg in (-1, 1):
        for c in range(1, 10):
            z = c * CR + CR / 2; spans = [(L.OZ0 + .1, -1.45)]
            if WZ0 - .01 < z < WZ1 and WIN[sg]:
                (a, aw), (b, bw) = WIN[sg]; spans = [(L.OZ0 + .1, a - aw / 2), (a + aw / 2, b - bw / 2), (b + bw / 2, -1.45)]
            for i, (a, b) in enumerate(spans):
                x = sg * (L.OX - LR); p, q = ((x, b), (x, a)) if sg < 0 else ((x, a), (x, b)); W.add(logskin(p, q, z, f'o{sg}{c}{i}', 3, 3.5), 'logO', .42, ang=60)
        # crossing log ends at the corners
        for c in range(1, 10):
            z = c * CR + CR / 2
            if c % 2: W.add(log((sg * 9.2, -1.3, z), (sg * 9.2, -.72 + R.uniform(-.06, .06), z), LR, LR * .97, 8, 1, 0, .03, f'e{sg}{c}', caps=(False, True)), 'logO', .8, ang=50)
            W.add(log((sg * 9.2, -14.9, z), (sg * 9.2, -15.45 + R.uniform(-.06, .06), z), LR, LR, 6, 1, 0, .03, f'f{sg}{c}', caps=(False, True)), 'logO', .45, ang=50) if c % 2 == 0 else \
                W.add(log((sg * 9.1, -14.8, z), (sg * 9.75, -14.8, z), LR, LR, 6, 1, 0, .03, f'f{sg}{c}', caps=(False, True)), 'logO', .45, ang=50)
    for c in range(1, 10): W.add(logskin((-9.2, L.OZ0 + LR), (9.2, L.OZ0 + LR), c * CR + CR / 2, f'ob{c}', 3, 4.6), 'logO', .32, ang=60)
    W.add(Part([V(-9.3, L.OZ0 + .08, 3.2), V(9.3, L.OZ0 + .08, 3.2), V(0, L.OZ0 + .08, ry(0) + .1)], [[0, 1, 2]], [[(0, -9.3), (0, 9.3), (4.9, 0)]]), 'plankD', .32)
    # stone base: blocks in the front bays, bigger ones along the sides and back
    def course(p0, p1, z0, h, avg, dep, dens, seed):
        a, b = V(*p0, 0), V(*p1, 0); ln = (b - a).length; r = rnd(seed); ws = []; 
        while sum(ws) < ln - avg * .5: ws.append(avg * r.uniform(.7, 1.35))
        k = ln / sum(ws); u = 0; d = (b - a).normalized(); ang = math.degrees(math.atan2(d.y, d.x))
        for i, w in enumerate(ws):
            w *= k; W.add(faceblock(w * 1.04, h * 1.06, dep * r.uniform(.8, 1.25), f'{seed}{i}').rot('Z', ang).mv(*(a + d * (u + w / 2)).xy, z0 + h / 2), 'stone', dens, ang=50); u += w
    for sg in (-1, 1):
        for x0, x1 in ((1.94, 4.18), (4.52, 6.78), (7.12, 9.3)):
            p, q = (sg * (x0 - .06), -1.3), (sg * (x1 + .05), -1.3); p, q = (q, p) if sg > 0 else (p, q); p, q = (p, q)
            for r_, (z, h) in enumerate(((-.02, .27), (.25, .26))): course(p, q, z, h, .64, .13, 1.15, f'st{sg}{x0}{r_}')
            W.add(Part([V(*p, -.05), V(*q, -.05), V(*q, .53), V(*p, .53)], [[0, 1, 2, 3]], [[(0, 0), (x1 - x0, 0), (x1 - x0, .58), (0, .58)]]), 'mortar', .8)
        xs = sg * 9.3; p, q = ((xs, -15.0), (xs, -1.3)); p, q = (q, p) if sg < 0 else (p, q)
        for z, h in ((-.12, .56),): course(p, q, z, h, .85, .2, .5, f'ss{sg}{z}')
        W.add(Part([V(*p, -.4), V(*q, -.4), V(*q, .46), V(*p, .46)], [[0, 1, 2, 3]], [[(0, 0), (13.7, 0), (13.7, .86), (0, .86)]]), 'mortar', .4)
    # the front stones face +y: course() builds blocks facing right of p->q
    # behind the hut the wind has packed a drift against the logs
    def drift(u, v): x = -10.1 + 20.2 * u; h = .55 + .30 * nz((x * .35, 2, 0), 1, 7); y = -14.72 - 1.75 * v * (1 + .25 * nz((x * .4, 5, 0), 1, 3)); return (x, y, L.snow_y(x, y) - .06 * v + (h + .30) * (1 - v) ** 1.7 * (1 - abs(2 * u - 1) ** 9))
    q = sheet(drift, 12, 3); q = q if (q.v[q.f[0][1]] - q.v[q.f[0][0]]).cross(q.v[q.f[0][2]] - q.v[q.f[0][0]]).z > 0 else sheet(drift, 12, 3, flip=True); W.add(q, 'snow', .5, ang=80)

def roof(Rf):
    y0, y1, e = L.ROOF_Z0, L.ROOF_Z1, L.EAVE_X
    # barge boards and eave boards
    for y in (y0 - .02, y1 + .02):
        for sg in (-1, 1):
            Rf.add(beam((0, y, ry(0) - .02), (sg * (e + .1), y, ry(e + .1) - .02), .07, .38, .02, 4, .004, f'bb{y}{sg}', up=(0, 0, 1)), 'beamO', .8 if y > 0 else .4)
    for sg in (-1, 1): Rf.add(beam((sg * (e + .02), y0, ry(e) + .02), (sg * (e + .02), y1, ry(e) + .02), .06, .26, .015, 3, .004, f'eb{sg}'), 'beamO', .5)
    # snow blanket: one closed soft slab over both slopes with rounded, uneven, drooping lips
    xs = [0, .9, 2.4, 4, 5.6, 7.2, 8.7, 10, 10.75]; X = [-x for x in xs[:0:-1]] + xs; ys = [y0 + .05 + (y1 - y0 - .1) * t for t in [0, .035, .1, .19, .28, .37, .46, .55, .64, .73, .82, .9, .965, 1]]
    o = 17.3; P = Part(); I = {}
    nxs = [-3, -2, -1] + list(range(len(X))) + [len(X), len(X) + 1, len(X) + 2]; nys = [-3, -2, -1] + list(range(len(ys))) + [len(ys), len(ys) + 1, len(ys) + 2]
    lip = {1: (.16, .8), 2: (.2, .32), 3: (.02, .0)}      # out from the edge, share of the thickness
    for i in nxs:
        for j in nys:
            ci = min(max(i, 0), len(X) - 1); cj = min(max(j, 0), len(ys) - 1); ei = abs(i - ci); ej = abs(j - cj)
            if ei and ej and ei != ej: k = max(ei, ej)
            else: k = max(ei, ej)
            x, y = X[ci], ys[cj]; n = nz((x, y, 0), .33, o); th = .46 + .16 * n + .1 * nz((x, y, 3), .9, o)
            sx = (1 if i > ci else -1) if ei else 0; sy = (1 if j > cj else -1) if ej else 0
            out, share = lip[k] if k else (0, 1); m = 1 + .9 * nz((x * (sx == 0), y * (sy == 0), 7), .8, o)
            q = math.sqrt(.5) if sx and sy else 1
            X2 = x + sx * (out * m + .1) * q; Y2 = y + sy * (out * m + .1) * q
            base = ry(0) - abs(X2) * TAN + .06; base = ry(0) + .06 - math.sqrt(X2 * X2 + .35) * TAN + .08
            droop = .16 * m if k == 2 else (.02 if k == 3 else 0)
            z = base + th * share - droop * (1 if sx or sy else 0); I[(i, j)] = len(P.v); P.v.append(V(X2, Y2, z))
    ar = {}
    for a, i in enumerate(nxs[:-1]):
        for b, j in enumerate(nys[:-1]):
            i2, j2 = nxs[a + 1], nys[b + 1]; f = [I[(i, j)], I[(i2, j)], I[(i2, j2)], I[(i, j2)]]; P.f.append(f)
            def uv(i, j):
                p = P.v[I[(i, j)]]; ex = max(0, -i, i - len(X) + 1); ey = max(0, -j, j - len(ys) + 1)
                return ((p.x / SL if not ex else (abs(X[0]) / SL + [0, .32, .7, .95][ex]) * (1 if p.x > 0 else -1)), (p.y if not ey else (ys[0] - [0, .32, .7, .95][ey] if j < 0 else ys[-1] + [0, .32, .7, .95][ey])))
            P.uv.append([uv(i, j), uv(i2, j), uv(i2, j2), uv(i, j2)])
    Rf.add(P, 'snow', .36, ang=80)
    # icicles: clusters along the eaves and the front gable
    r = rnd('ice')
    for sg in (-1, 1):
        y = -14.5
        while y < .7:
            l = r.choice((.18, .25, .3, .42, .6, .75)) * r.uniform(.8, 1.1); x = e + .06; Rf.add(icicle(l, .035 + l * .045, 5 if l > .55 else 4, r.random()).mv(sg * x, y, ry(x) - .04), 'ice', 1, ang=70)
            y += r.choice((.13, .17, .22, .3, 1.1, 1.7)) if y < -2 else r.choice((.12, .16, .2, .5))
    x = -7.6
    while x < 7.7:
        l = r.choice((.16, .22, .3, .45, .62)) * r.uniform(.8, 1.15); Rf.add(icicle(l, .03 + l * .045, 5 if l > .55 else 4, r.random()).mv(x, y1 + .1, ry(x) - .17), 'ice', 1, ang=70); x += r.choice((.13, .17, .24, .6, 1.0, 1.5))
    # chimney with cap stones, hat and snow
    cx, cy = L.FIRE; R2 = rnd('chim')
    Rf.add(beam((cx, cy, 5.0), (cx, cy, 8.75), 1.12, 1.12, .12, 7, .035, 'ch', up=(0, 1, 0)), 'stonewall', .75, ang=50)
    Rf.add(rbox(1.42, 1.42, .16, .04, 3, .015).mv(cx, cy, 8.7), 'stone', .8)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): Rf.add(bx(.16, .16, .36).mv(cx + a * .45, cy + b * .45, 8.84), 'stone', .7)
    Rf.add(rbox(1.35, 1.35, .09, .03, 4, .01).mv(cx, cy, 9.2), 'stone', .8); Rf.add(dome(.72, .72, .3, 12, 3, 'cs', .1).mv(cx, cy, 9.27), 'snow', .7, ang=80)
    Rf.add(dome(1.25, 1.0, .5, 12, 3, 'cs2', .14, dx=.0).rot('Y', -28).mv(cx - .1, cy, ry(cx) + .42), 'snow', .5, ang=80)

def logo(Lg):
    """ALPSPACE over the door, facing +y, with a mountain plate behind."""
    S = Matrix.Rotation(math.pi, 4, 'Z'); yb = 1.42
    h = 1.42; W = text_width('ALPSPACE', .09) * h
    bend = lambda x, z: (x * (1 + .03 * z / h), (z - .0) * (1 + .26 * (1 - (x / (W / 2)) ** 2)) - .055 * (x / 2) ** 2 + .1)
    # mountain plate
    pk = [(-4.9, .95), (-3.5, 2.05), (-2.95, 1.75), (-1.75, 2.85), (-1.25, 2.5), (.15, 3.75), (1.05, 2.85), (1.5, 3.05), (2.6, 2.0), (3.15, 2.3), (4.9, .95), (4.55, .35), (-4.55, .35)][::-1]
    f, s = solid2d([pk], 0, .16, .03, True); T = lambda P, y: P.x(Matrix.Translation((0, y, 3.95)) @ S)
    Lg.add(T(f, yb - .2), 'p_navy', .9, flat=True); Lg.add(T(s, yb - .2), 'p_navy', .6, ang=30)
    caps = [[(.15, 3.66), (-.62, 2.98), (-.42, 2.86), (-.2, 3.05), (.1, 2.72), (.36, 3.02), (.62, 2.86), (.84, 2.98)], [(-1.75, 2.77), (-2.38, 2.17), (-2.1, 2.1), (-1.88, 2.3), (-1.62, 2.12), (-1.32, 2.44)], [(2.6 - 1.1, 2.97), (1.18, 2.84), (1.42, 2.62), (1.66, 2.78), (1.98, 2.52)], [(-3.5, 1.98), (-4.0, 1.58), (-3.7, 1.5), (-3.45, 1.66), (-3.1, 1.72)], [(3.15, 2.22), (2.78, 2.04), (3.0, 1.82), (3.3, 1.94), (3.62, 1.8)]]
    for c in caps:
        a = sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c))); c = c if a > 0 else c[::-1]; f, s = solid2d([c], 0, .06, .012); Lg.add(T(f + s, yb - .14), 'p_white', .9, flat=True)
    # letters: dark outline plate, white body, magenta face
    x0 = -text_width('ALPSPACE', .09) / 2
    for ch in 'ALPSPACE':
        w, o, ho = GL[ch]; m = lambda p: bend((p[0] + x0 + .1 * (p[1] - .5)) * h, p[1] * h)
        f, s = solid2d([[m(p) for p in inset(o, -.055)]], 0, .14, .02, True); Lg.add(T(f, yb), 'p_black', 1, flat=True); Lg.add(T(s, yb), 'p_magenta', .8, ang=30)
        f, s = solid2d([[m(p) for p in l] for l in [o] + ho], 0, .24, .035); Lg.add(T(f, yb + .22), 'e_magenta', 1.6, flat=True); Lg.add(T(s, yb + .22), 'e_pink', 1.2, flat=True)
        x0 += w + .09
    # steel frame that carries it from the front purlins
    for z in (4.45, 5.35): Lg.add(tube([(-4.6 + (z > 5) * .6, yb - .43, z), (4.6 - (z > 5) * .6, yb - .43, z)], .045, 6), 'steelD', .6)
    for x in (-3.1, 3.1): Lg.add(beam((x, .5, ry(3.1) - .5), (x, yb - .3, ry(3.1) - .95), .08, .1, .015, 1, 0, 1), 'steelD', .7); Lg.add(beam((x, yb - .43, 4.35), (x, yb - .43, 6.0), .08, .08, .015, 1, 0, 1, up=(0, 1, 0)), 'steelD', .7)
    for x in (-3.1, 0, 3.1):
        for z in (4.45, 5.35): Lg.add(bx(.12, .16, .07).mv(x, yb - .37, z - .035), 'steelD', .7)
    r = rnd('ls')
    for x, z, w in ((-3.3, 5.75, .3), (.15, 7.6, .2), (3.25, 6.0, .3)): Lg.add(dome(w, .16, .13, 8, 2, x).mv(x, yb - .28, z), 'snow', .8, ang=80)
