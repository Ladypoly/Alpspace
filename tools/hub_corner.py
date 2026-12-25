"""The hut's shell and its first finished corner: hearth, sofa, floor, beams and one window. Blender 5.2, headless.
blender -b --factory-startup --python tools/hub_corner.py -- [draft]   writes output/hub/corner/corner.blend
Meshes named HutCorner_* are the finished corner, HutShell_* the same work for the rest of the room, Proxy_* only for light."""
import bpy, sys, os, math, json, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_sheets as SH
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
from mathutils.bvhtree import BVHTree
T0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
CX, CY = -1.8, -6.3            # the corner reaches from the left and back wall to here
IX, IZ0, IZ1 = L.IX, L.IZ0, L.IZ1; ry = L.roof_y; FC = L.FIRE; CR, LR = .33, .195
TRUSS = (-3.6, -6.6, -9.1, -12.6); WIN = [(-11.4, 2.2), (-5.2, 2.0)]; WZ0, WZ1 = 3 * CR, 7 * CR; WC = WIN[0]
G = {}
def add(cell, p, name=None):
    G.setdefault((cell, name or p.sheet), []).append(p); return p
def cellof(x, y): return 'Corner' if x < CX and y < CY else 'Shell'
def pol(r, a, z=0, c=FC): return V(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)), z)
def quad(pts, uv=None): 
    P = Part([V(*p) for p in pts], [list(range(len(pts)))]); a, b = P.v[1] - P.v[0], P.v[-1] - P.v[0]; P.uv = [uv or [((p - P.v[0]).dot(a.normalized()), (p - P.v[0]).dot(b.normalized())) for p in P.v]]; return P
FL = ('fl_a', 'fl_b', 'fl_c', 'fl_d', 'fl_e', 'fl_f')
# ---------------------------------------------------------------------------------------------------------------- floor
def seg_d(p, a, b): a, b, p = Vector(a), Vector(b), Vector(p); t = clamp((p - a).dot(b - a) / (b - a).length_squared); return (p - a - (b - a) * t).length
def floor_tint(x, y):
    n = nz((x, y, 0), .9, 3); w = max(clamp(1.25 - seg_d((x, y), (0, -12.4), (0, -1.6)) / 1.5), clamp(1.1 - seg_d((x, y), (4.8, -11), (.4, -3)) / 1.2), .8 * clamp(1 - abs(math.hypot(x - FC[0], y - FC[1]) - 1.95) / .55) * (x > -7.4 or 0)); w = clamp(w + .25 * n)
    wall = min(9 - abs(x), y - IZ0); d = 1 - .30 * clamp(1 - wall / .8); r = math.hypot(x - FC[0], y - FC[1]); d *= 1 - .45 * clamp(1 - (r - 1.55) / .55) * (.6 + .4 * n); k = d * (1 + .20 * w + .08 * n); return (k * (1 + .01 * w), k * (1 + .03 * w), k * (1 + .10 * w))
def floor():
    for x0, x1, y0, y1, c in ((-9.12, CX, -14.7, CY, 'Corner'), (CX, 9.12, -14.7, CY, 'Shell'), (-9.12, 9.12, CY, -1.55, 'Shell')): q = quad([(x0, y0, -.006), (x1, y0, -.006), (x1, y1, -.006), (x0, y1, -.006)]); add(c, to(q, 'black', 'window', 1, ld=.03).tint(.8, a=0))
    R = rnd('floor'); x = -9.12; row = 0
    while x < 9.12:
        w = R.choice((.16, .19, .21, .24, .27)); w = min(w, 9.12 - x) if 9.12 - x - w > .1 else 9.12 - x
        if x < CX < x + w: w = CX - x if CX - x > .1 else w
        y = -14.7 + R.uniform(-2.5, 0); x1 = x + w
        while y < -1.55:
            ln = R.uniform(1.9, 4.4) if x < CX else R.uniform(3.0, 5.6); a, b = max(y, -14.7), min(y + ln, -1.55); y += ln
            if b - a < .02: continue
            reg = R.choices(FL, (5, 2, 4, 4, 1.4, 4))[0]; T = R.uniform(.80, 1.12); hu = R.uniform(-.03, .03); u0 = R.random(); fl = R.random() < .5; z = [R.uniform(-.0011, .0011) for _ in range(4)]; cuts = [a]
            near_ = x < CX + .3 and b > CY - .3; stp = 1.05 if near_ or b < CY and x < CX + .3 else 4.6
            while cuts[-1] < b - stp * 1.33: cuts.append(cuts[-1] + stp)
            cuts.append(b); ends = [a] if a <= -14.7 or x > CX + 1.5 else [a, a + .007]; cuts = ends + [c for c in cuts[1:] if c > ends[-1] + .02]
            if a < CY < b and x < CX + .3: cuts = sorted(set(cuts + [CY]))
            for c0, c1 in zip(cuts, cuts[1:]):
                if all(math.hypot(px - FC[0], py - FC[1]) < 1.36 for px in (x, x1) for py in (c0, c1)): continue
                zz = lambda i, yy: lerp(z[i], z[i + 1], (yy - a) / (b - a)); P = Part([V(x, c0, zz(0, c0)), V(x1, c0, zz(2, c0)), V(x1, c1, zz(2, c1)), V(x, c1, zz(0, c1))], [[0, 1, 2, 3]], [[(x, c0), (x1, c0), (x1, c1), (x, c1)]]); q = P3(P.v, P.f, P.uv, sheet='HutBoards', ang=.02); v0, v1 = (1, 0) if fl else (0, 1); mu = SH.TILE
                q.t = [[win(reg, u0 + c0 / mu, v0), win(reg, u0 + c0 / mu, v1), win(reg, u0 + c1 / mu, v1), win(reg, u0 + c1 / mu, v0)]]; end = c1 - c0 < .01
                q.c = [[(.05, .04, .03, 0.0)] * 4 if end else [tuple(clamp(.5 * T * h * k) for h, k in zip((1 + hu, 1, 1 - hu), floor_tint(px, py))) + (.5,) for px, py in ((x, c0), (x1, c0), (x1, c1), (x, c1))]]
                add(cellof((x + x1) / 2, (c0 + c1) / 2), q, 'Floor')
        x = x1; row += 1
# ---------------------------------------------------------------------------------------------------------------- walls
def wall_logs():
    def course(p, q, z, seed, fine, cell, ld=.9):
        """One visible log between two plan points; the room is to the right of p -> q."""
        a, b = V(*p, z), V(*q, z); side = (b - a).normalized().cross(V(0, 0, 1)); L_ = (b - a).length; ch = .040 if fine else .062
        add(cell, roundlog(a, b, LR, rnd(seed).choice(('log_a', 'log_b', 'log_b')), seed, 5 if cell == 'Corner' else 4, 2.2 if fine else 3.0 if cell == 'Corner' else 6.0, -74, 74, ld=ld, wob=.035, taper=rnd(seed + 't').choice((.97, 1.03)), bow=.006))
        c = quad([a + side * (.118 if fine else .100) + V(0, 0, CR / 2 - ch), b + side * (.118 if fine else .100) + V(0, 0, CR / 2 - ch), b + side * (.118 if fine else .100) + V(0, 0, CR / 2 + ch), a + side * (.118 if fine else .100) + V(0, 0, CR / 2 + ch)]); c.f = [c.f[0]]; add(cell, to(c, 'chink', 'strip', seed, ld=ld * .6, ang=5).tint(.92))
    for sg in (-1, 1):
        for c in range(10):
            z = c * CR + CR / 2; sp = [(IZ0 - .3, CY), (CY, IZ1 + .1)] if sg < 0 else [(IZ0 - .3, IZ1 + .1)]
            if sg < 0 and WZ0 < z < WZ1: sp = [(IZ0 - .3, WC[0] - WC[1] / 2 + .03), (WC[0] + WC[1] / 2 - .03, CY), (WIN[1][0] + 1.0 - .03, IZ1 + .1)]
            for i, (a, b) in enumerate(sp): x = sg * (IX + LR); p, q = ((x, a), (x, b)) if sg < 0 else ((x, b), (x, a)); cell = cellof(x, (a + b) / 2); course(p, q, z, f'i{sg}{c}{i}', cell == 'Corner' and z < 2.9, cell)
    for c in range(10):
        z = c * CR + CR / 2; course((9.3, IZ0 - LR), (CX, IZ0 - LR), z, f'bb{c}', False, 'Shell'); course((CX, IZ0 - LR), (-9.3, IZ0 - LR), z, f'bc{c}', z < 2.9, 'Corner')
    # gable boards over the back wall
    R = rnd('gable'); x = -9.0
    while x < 9.0:
        w = min(R.uniform(.17, .25), 9.0 - x); x1 = x + w
        if x < 0 < x1: x1 = 0
        a, b = V(x, IZ0 - .02, 3.18), V(x1, IZ0 - .02, 3.18); P = Part([a, b, V(x1, b.y, ry(x1) + .05), V(x, a.y, ry(x) + .05)], [[3, 2, 1, 0]], [[(ry(x), x), (ry(x1), x1), (3.18, x1), (3.18, x)]]); q = to(P, R.choice(('ce_a', 'ce_b')), 'strip', x, ld=.4, ang=5).tint(R.uniform(.7, .95)); add(cellof(x1, -14), q); x = x1
    for sg in (-1, 1):
        for a, b in ((IZ0, CY), (CY, IZ1)): add(cellof(sg * 8.9, (a + b) / 2), hewn([(sg * 8.955, a, .07), (sg * 8.955, b, .07)], .09, .16, 'beam_b', f'sk{sg}{a}', ld=.6, caps=(False, False), wob=.003, wane=(.008, .02)))
    for a, b in ((-8.92, CX), (CX, 8.92)): add(cellof((a + b) / 2 - .01, -14), hewn([(a, IZ0 + .045, .07), (b, IZ0 + .045, .07)], .09, .16, 'beam_b', f'skb{a}', ld=.6, caps=(False, False), wob=.003, wane=(.008, .02)))
def window(cy, w, cell):
    x = -9.2; h = WZ1 - WZ0; fine = cell == 'Corner'
    for s in (-1, 1): add(cell, hewn([(x, cy + s * (w / 2 - .005), WZ0 - .02), (x, cy + s * (w / 2 - .005), WZ1 + .02)], .54, .13, 'beam_c', f'wc{cy}{s}', up=(0, 1, 0), wane=(.01, .025), seg=.6, caps=(False, False)))
    add(cell, hewn([(x - .03, cy - w / 2 - .24, WZ1 + .05), (x - .03, cy + w / 2 + .24, WZ1 + .05)], .62, .20, 'beam_a', f'wh{cy}', wane=(.012, .045), seg=.6)); add(cell, hewn([(x + .02, cy - w / 2 - .20, WZ0 - .035), (x + .02, cy + w / 2 + .20, WZ0 - .035)], .70, .09, 'beam_c', f'ws{cy}', wane=(.012, .028), seg=.6, tint=1.05))
    # sash: outer frame, one post and two thin bars; a real window opens, so there are two leaves
    fx = x + .02; z0, z1 = WZ0 + .012, WZ1 - .06; W = w / 2 - .07; r = lambda a, b, ww, hh, s: add(cell, hewn([a, b], ww, hh, 'plank', ('sash', cy, s), up=(1, 0, 0) if abs(a[2] - b[2]) > .1 else (0, 0, 1), wane=(.004, .008), wob=.0015, seg=9, caps=(False, False), worn=1.15, tint=.62, ld=.9))
    for s in (-1, 1):
        y0, y1 = (cy - W, cy - .005) if s < 0 else (cy + .005, cy + W)
        for y in (y0 + .025, y1 - .025): r((fx, y, z0), (fx, y, z1), .05, .055, (s, y))
        for z in (z0 + .03, z1 - .03): r((fx, y0 + .04, z), (fx, y1 - .04, z), .055, .06, (s, z))
        r((fx, y0 + .04, (z0 + z1) / 2 + .12), (fx, y1 - .04, (z0 + z1) / 2 + .12), .035, .026, (s, 'm')); r((fx, (y0 + y1) / 2, z0 + .05), (fx, (y0 + y1) / 2, z1 - .05), .026, .035, (s, 'v'))
    P = Part([V(fx - .004, cy - W, z0), V(fx - .004, cy - W, z1), V(fx - .004, cy + W, z1), V(fx - .004, cy + W, z0)], [[0, 1, 2, 3]], [[(0, 0), (0, 1), (1, 1), (1, 0)]]); q = P3(P.v, P.f, P.uv, sheet='HutGlass', ang=5); q.t = [[(0, 0), (0, 1), (1, 1), (1, 0)]]; add(cell, q, 'Glass')
    if fine:      # latch
        k = to(rbox(.014, .03, .10, .004).mv(fx + .036, cy, (z0 + z1) / 2 - .05), 'iron', 'window', 1).tint(1.3, a=1); add(cell, k); add(cell, to(tube([(fx + .045, cy, (z0 + z1) / 2), (fx + .06, cy + .03, (z0 + z1) / 2 - .005), (fx + .06, cy + .10, (z0 + z1) / 2 - .02)], .007, 5), 'iron', 'window', 2).tint(1.5, a=1))
    # snow blown up on the sill outside
    d = dome(.26, w / 2 - .05, .16, 14, 2, f'ws{cy}', .10, .2).mv(x - .28, cy, WZ0 - .01); q = to(d, 'enamel', 'window', 3, ld=.5, ang=80).tint(1.25, 1.3, 1.42, a=.1); add(cell, q)
def curtains():
    cy, w = WC; x = -8.755; z1 = WZ1 + .26; q = to(tube([(x, cy - w / 2 - .42, z1), (x, cy + w / 2 + .42, z1)], .013, 8), 'iron', 'window', 5).tint(1.1, a=1); add('Corner', q)
    for s in (-1, 1):
        add('Corner', to(lathe([(.0, 0), (.022, .008), (.028, .03), (.018, .05), (0, .056)], 8).rot('X', -90 * s).mv(x, cy + s * (w / 2 + .42), z1), 'iron', 'window', 6).tint(1.2, a=1)); add('Corner', to(tube([(x, cy + s * (w / 2 + .32), z1), (-9.045, cy + s * (w / 2 + .32), z1 + .03)], .009, 5), 'iron', 'window', 7).tint(1.1, a=1))
        o = 7.3 * s; Y0, Y1 = (cy - w / 2 - .36, cy - w / 2 + .16) if s < 0 else (cy + w / 2 - .16, cy + w / 2 + .36); n = 30 if cy == WC[0] else 18; zb = WZ0 - .22; R = rnd(('cur', s).__repr__()); ph = [0]
        for _ in range(n): ph.append(ph[-1] + R.uniform(.7, 1.3))
        def f(u, v):
            i = u * n; k = min(int(i), n - 1); p = lerp(ph[k], ph[k + 1], i - k) / ph[-1]; a = 2 * math.pi * 5.5 * p; amp = lerp(.018, .046, v ** .7) * (1 + .5 * nz((p * 6, v * 1.2, o), 1)); pinch = 1 - .10 * math.sin(math.pi * min(1, v * 1.2)); yy = (Y0 + Y1) / 2 + (p - .5) * (Y1 - Y0) * pinch + .012 * math.sin(2 * a + 1); return (x + .012 + amp * math.sin(a) + .010 * nz((p * 3, v * 3, o + 9), 1), yy, lerp(z1 - .03, zb + .012 * math.sin(a * .5 + o), v))
        P = sheet(f, n, 5, flip=False); q = to(P, 'curtain', 'window', s, flipv=False, ang=80, k=1.0, ld=1.0); C = cavity(P.v, P.f); q.c = [[(clamp(.5 * (1 + 2.2 * C[i])),) * 3 + (.5,) for i in fc] for fc in q.f]; add('Corner', q)
        for k in range(6): y = lerp(Y0, Y1, (k + .5) / 6); add('Corner', to(tube([(x + .02 * math.cos(t), y, z1 - .008 + .022 * math.sin(t)) for t in [2 * math.pi * j / 5 for j in range(5)]], .0036, 3, closed=True, up=(0, 1, 0)), 'brass', 'window', k).tint(.9, a=1))
# ---------------------------------------------------------------------------------------------------------------- roof
def roof():
    y0, y1, e = L.ROOF_Z0, L.ROOF_Z1, 9.35; sl = math.cos(L.PITCH); R = rnd('roof')
    for sg in (-1, 1):
        s = 0
        while s < e / sl:
            w = min(R.uniform(.17, .25), e / sl - s); xa, xb = s * sl, (s + w) * sl; y = y0 + R.uniform(-3, 0)
            while y < y1:
                ln = R.uniform(3.2, 5.4) if sg < 0 else R.uniform(4.6, 7.6); a, b = max(y, y0), min(y + ln, y1); y += ln
                for a, b in ([(a, b)] if sg > 0 or not a < CY < b else [(a, CY), (CY, b)]):
                    P = Part([V(sg * xa, a, ry(xa)), V(sg * xa, b, ry(xa)), V(sg * xb, b, ry(xb)), V(sg * xb, a, ry(xb))], [[0, 1, 2, 3]], [[(a, s), (b, s), (b, s + w), (a, s + w)]]); n = (P.v[1] - P.v[0]).cross(P.v[3] - P.v[0])
                    if n.z > 0: P.f = [P.f[0][::-1]]; P.uv = [P.uv[0][::-1]]
                    add(cellof(sg * max(xa, 1.9), (a + b) / 2) if sg < 0 else 'Shell', to(P, R.choice(('ce_a', 'ce_b', 'ce_b')), 'strip', (s, sg, a), ld=.42, ang=5).tint(R.uniform(.66, .98)))
            s += w
    for x in (0, 3.1, 6.2, 9.05):
        for sg in ((1,) if x == 0 else (-1, 1)):
            z = ry(x) - (.2 if x == 0 else .17); s = .3 if x == 0 else .24
            for a, b in ((y0 + .15, CY), (CY, y1 - .18)): add(cellof(sg * x if x else -2, (a + b) / 2), hewn([(sg * x, a, z), (sg * x, b, z)], s, s * 1.1, 'beam_b', f'pu{x}{sg}{a}', ld=.5, seg=1.5 if sg < 0 and b <= CY else 3.2, caps=(True, True)))
    for k in range(9):
        y = -14.0 + k * 1.55
        if min(abs(y - t) for t in TRUSS) < .35: y += .45
        for sg in (-1, 1): c_ = cellof(sg * 5, y); DET[0] = 1.0 if c_ == 'Corner' else .9; add(c_, hewn([(sg * .1, y, ry(.1) - .055), (sg * 9.3, y, ry(9.3) - .055)], .12, .13 if c_ == 'Corner' else .045, 'beam_c', f'ra{k}{sg}', ld=.4, seg=4.8, caps=(False, False), tint=.85, wane=(.01, .03)))
    for i, y in enumerate(TRUSS):
        zt = 3.44; top = ry(0) - .4
        for sg in (-1, 1):
            c = cellof(sg * 5, y if i != 1 else -7); hd = lambda *a, **k: add(c, hewn(*a, **k)); f = c == 'Corner'
            hd([(sg * .02, y, zt + .05), (sg * 9.05, y, zt)], .28, .32, 'beam_a', f't{i}{sg}', bow=.02, wane=(.02, .075), wob=.012, seg=1.3 if f else 4.5, caps=(False, False)); hd([(sg * .1, y, ry(.1) - .22), (sg * 9.05, y, ry(9.05) - .22)], .24, .26, 'beam_b', f'r{i}{sg}', ld=.6, seg=2.4 if f else 5, wane=(.015, .06), caps=(False, False))
            hd([(sg * .1, y, 4.45), (sg * 4.15, y, ry(4.15) - .3)], .17, .2, 'beam_c', f's{i}{sg}', ld=.7, seg=2.2 if f else 9, caps=(False, False)); hd([(sg * 5.9, y, zt + .1), (sg * 5.9, y, ry(5.9) - .3)], .16, .18, 'beam_c', f'q{i}{sg}', ld=.7, up=(0, 1, 0), caps=(False, False))
            for s2 in (-1, 1):
                p = to(rbox(.46, .014, .10, .003).rot('Y', sg * 28).mv(sg * 8.5, y + s2 * .150, 3.5), 'iron', 'window', i).tint(1.1, a=1); add(c, p)
                if f: [add(c, to(lathe([(.017, 0), (.013, .010), (0, .013)], 6).rot('X', -90 * s2).mv(sg * 8.5 + q, y + s2 * .157, 3.55 - q * sg * .53), 'iron', 'window', 9).tint(1.6, a=1)) for q in (-.17, .17)]
        c = 'Corner' if y < CY and i != 1 else 'Shell'; add(c, hewn([(0, y, 3.3), (0, y, top)], .24, .24, 'beam_a', f'k{i}', up=(0, 1, 0), ld=.8, end='end_beam'))
        for s2 in (-1, 1): add(c, to(rbox(.13, .014, .62, .003).mv(0, y + s2 * .143, 3.24), 'iron', 'window', i).tint(1.1, a=1)); add(c, to(rbox(.6, .014, .12, .003).mv(0, y + s2 * .094, 4.42), 'iron', 'window', i + 5).tint(1.1, a=1))
def front():
    yf = -1.4; A = lambda *a, **k: (add('Outer', hewn(a[0], a[1], a[2], 'beam_c', *a[4:], **{'seg': 2.2, 'tint': 1.25, **k})) if a[3] == 'plank' else add('Shell', hewn(*a, **{'seg': 2.2, **k})))
    for sg in (-1, 1):
        for x in (1.77, 4.35, 6.95, 9.12): A([(sg * x, yf, -.04), (sg * x, yf, ry(x) - .08)], .34, .34, 'beam_a', f'p{x}{sg}', up=(0, 1, 0), wane=(.02, .07), caps=(False, False))
        A([(sg * 9.3, yf, 2.84), (0, yf, 2.84)], .36, .38, 'beam_a', f'hd{sg}', seg=1.5, wane=(.02, .08), caps=(False, False)); A([(sg * 6.35, yf, 4.72), (0, yf, 4.72)], .24, .24, 'beam_b', f'h2{sg}', seg=2, caps=(False, False))
        for x0, x1 in ((1.94, 4.18), (4.52, 6.78), (7.12, 8.95)):
            A([(sg * (x0 - .06), yf, .56), (sg * (x1 + .06), yf, .56)], .46, .1, 'beam_c', f'si{x0}{sg}', caps=(False, False)); A([(sg * (x0 - .06), yf, .26), (sg * (x1 + .06), yf, .26)], .26, .52, 'beam_b', f'wa{x0}{sg}', caps=(False, False), wane=(.004, .01))
            m = (x0 + x1) / 2; A([(sg * m, yf, .6), (sg * m, yf, 2.67)], .08, .08, 'plank', f'm{m}{sg}', up=(0, 1, 0), seg=9, caps=(False, False)); A([(sg * m, yf, 3.02), (sg * m, yf, min(4.62, ry(m) - .12))], .07, .07, 'plank', f'n{m}{sg}', up=(0, 1, 0), seg=9, caps=(False, False)); A([(sg * x0, yf, 2.1), (sg * x1, yf, 2.1)], .07, .07, 'plank', f'o{m}{sg}', seg=9, caps=(False, False))
        A([(sg * 1.75, yf, 2.12), (sg * 1.22, yf, 2.68)], .16, .15, 'beam_a', f'kb{sg}')
    A([(0, yf, 4.8), (0, yf, ry(0) - .3)], .22, .22, 'beam_a', 'cp', up=(0, 1, 0)); A([(-1.66, -1.375, -.075), (1.66, -1.375, -.075)], .35, .15, 'beam_c', 'sill')
# -------------------------------------------------------------------------------------------------------------- hearth
def on_arc(q, rm, a, c=FC):
    """Bend a piece that lies along x round the hearth: x runs along the circle, y points outwards."""
    def f(p): t = math.radians(a) - p.x / rm; r = rm + p.y; return V(c[0] + r * math.cos(t), c[1] + r * math.sin(t), p.z)
    n0 = q.n; old = [p.copy() for p in q.v]; q.v = [f(p) for p in q.v]
    if n0: q.n = [(lambda t: V(n.y * math.cos(t) + n.x * math.sin(t), n.y * math.sin(t) - n.x * math.cos(t), n.z))(math.radians(a) - p.x / rm) for n, p in zip(n0, old)]
    return q
def drop(q, fn):
    k = [i for i, f in enumerate(q.f) if not fn(sum((q.v[i] for i in f), Vector()) / len(f), (q.v[f[1]] - q.v[f[0]]).cross(q.v[f[2]] - q.v[f[0]]).normalized())]; q.f = [q.f[i] for i in k]; q.uv = [q.uv[i] for i in k]; q.t = [q.t[i] for i in k]; q.c = [q.c[i] for i in k]; used = sorted({i for f in q.f for i in f}); m = {a: b for b, a in enumerate(used)}; q.v = [q.v[i] for i in used]; q.f = [[m[i] for i in f] for f in q.f]; q.n = q.n and [q.n[i] for i in used]; return q
def rad(p): return math.hypot(p.x - FC[0], p.y - FC[1])
def soot(p): r = rad(p); return lerp(.22, 1, clamp((r - .60) / .30 + .18 * nz(p, 5)))
def hearth():
    R = rnd('hearth'); C = 'Corner'
    for j, (z, h, n) in enumerate(((-.03, .245, 12), (.205, .225, 13))):
        ws = [R.uniform(.75, 1.3) for _ in range(n)]; k = 360 / sum(ws); a = R.uniform(0, 30)
        for i, w in enumerate(ws):
            wa = w * k; am = a + wa / 2; a += wa; arc = math.radians(wa) * .98; q = rock(arc * 1.0, .32, h * 1.04, f'h{j}{i}', 60, 9, .05, k=.9); q = on_arc(q.mv(0, R.uniform(-.015, .025), 0), .865, am).mv(0, 0, z)
            q = drop(q, lambda c, n: rad(c) < .87 or c.z < -.005); q.shade(lambda p: lerp(.55, 1, clamp((p.z + .02) / .10)) if j == 0 else 1.0); add(C, q)
    ws = [R.uniform(.8, 1.25) for _ in range(10)]; k = 360 / sum(ws); a = 10
    for i, w in enumerate(ws):
        wa = w * k; am = a + wa / 2; a += wa; d = R.uniform(.47, .53); q = rock(math.radians(wa) * .90 - .008, d, .105, f'cap{i}', 72, 7, .035, reg='stone_a' if i % 3 else 'stone_b', k=.95, cut_in=(.86, 1.0), square=9, tint=R.uniform(.86, 1.14)); q = on_arc(q, .90, am).mv(0, 0, .412 + R.uniform(0, .008)); q = drop(q, lambda c, n: n.z < -.6 and .72 < rad(c) < 1.08); q.shade(soot); add(C, q)
    for s, r0, z0, z1, t in ((1, .925, 0, .43, .42), (-1, .665, .28, .45, .06)):      # mortar behind the stones, sooty brick inside
        for i in range(20):
            a, b = i * 18, i * 18 + 18; P = [pol(r0, a, z0), pol(r0, b, z0), pol(r0, b, z1), pol(r0, a, z1)]; q = quad(P if s > 0 else [P[1], P[0], P[3], P[2]]); add(C, to(q, 'mortar', 'window', (i, s), ld=.6, ang=60).tint(t))
    # ash bed with embers
    n = 22; rr = (0, .16, .32, .48, .665); P = Part([V(FC[0], FC[1], .385)])
    for r in rr[1:]: P.v += [pol(r, 360 * i / n, .385 - .17 * (r / .665) ** 2 * .5 + .035 * nz((r * 5 * math.cos(i * 6.283 / n), r * 5 * math.sin(i * 6.283 / n), 2), 1.4)) for i in range(n)]
    P.f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n] for k in range(3) for i in range(n)]; P.uv = [[(P.v[i].x - FC[0], P.v[i].y - FC[1]) for i in f] for f in P.f]; q = P3(P.v, P.f, P.uv, sheet='HutStone', ang=80); q.t = [[win('ash', .5 + u / 1.36, .5 + v / 1.36) for u, v in f] for f in P.uv]; q.c = [[(.17, .17, .18, .3)] * len(f) for f in P.f]; add(C, q, 'Embers')
    for i, (a, tl, r, top) in enumerate(((18, 38, .062, .70), (92, 34, .055, .66), (165, 40, .066, .73), (238, 34, .052, .67), (300, 36, .060, .71))):
        lg = roundlog(pol(.47, a, .40), pol(-.07, a + 14, top), r, 'char', f'fl{i}', 10, .16, caps=(True, True), taper=.8, wob=.09, end='char', bow=.02).tint(.62, .60, .60); add(C, lg, 'Embers')
    add(C, roundlog(pol(.50, 55, .425), pol(.46, 212, .44), .07, 'char', 'fl9', 10, .2, caps=(True, True), taper=.9, wob=.08, end='char').tint(.62, .60, .60), 'Embers')
    r = rnd('coal')
    for i in range(9): a, d = r.uniform(0, 360), r.uniform(.12, .52); q = rock(r.uniform(.07, .12), r.uniform(.06, .09), r.uniform(.05, .08), f'co{i}', 20, 6, .1, reg='char', k=.8, tint=.8); add(C, q.rot('Z', a).mv(*pol(d, a, .345)), 'Embers')
    # flagstones let into the floor round the hearth, two staggered rings on mortar
    n = 40; P = Part([pol(r_, 360 * i / n, -.0015) for r_ in (.93, 1.66) for i in range(n)], [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]); P.uv = [[(P.v[i].x, P.v[i].y) for i in f] for f in P.f]; q = to(P, 'mortar', 'window', 1, ld=.4, k=6); add(C, q.tint(.62))
    for ring, (ra, rb, n) in enumerate(((.95, 1.27, 11), (1.275, 1.66, 15))):
        ws = [r.uniform(.72, 1.3) for _ in range(n)]; k = 360 / sum(ws); a = 4 + 13 * ring
        for i, w in enumerate(ws):
            wa = w * k; am = a + wa / 2; a += wa; ro = rb + (r.uniform(-.05, .06) if ring else 0); d = ro - ra; rm = ra + d / 2; q = rock(math.radians(wa) * rm - .012, d - .012, .05, f'fs{ring}{i}', 30, 5, .018, reg=r.choice(('stone_b', 'stone_a', 'stone_a')), cut_in=(.99, 1.10), square=16, k=1.0, tint=r.uniform(.66, .98), soften=.03); q = on_arc(q, rm, am).mv(0, 0, -.034 + r.uniform(0, .004)); q = drop(q, lambda c, n: c.z < -.002); q.shade(lambda p: lerp(.62, 1, clamp((rad(p) - 1.0) / .35))); add(C, q)
def hood():
    C = 'Corner'; pr = [(1.0, 2.0), (.985, 2.09), (.84, 2.27), (.66, 2.50), (.50, 2.72), (.385, 2.92), (.325, 3.08), (.312, 3.24)]; R = rnd('hood'); s = [0]
    for a, b in zip(pr, pr[1:]): s.append(s[-1] + math.dist(a, b))
    for k in range(8):
        a0 = 45 * k + 6; m = 4; P = Part(); w = .77; fu = R.random() < .5
        for i, (r, z) in enumerate(pr): P.v += [pol(r * (1 - .012 * math.sin(math.pi * j / m)) , a0 + 45 * j / m, z) for j in range(m + 1)]
        for i in range(len(pr) - 1):
            for j in range(m): q = [i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j]; P.f.append(q); P.uv.append([((c % (m + 1) - m / 2) / m * math.radians(45) * pr[c // (m + 1)][0], s[c // (m + 1)]) for c in q])
        q = P3(P.v, P.f, P.uv, sheet='HutStone', ang=60); q.t = [[win('copper', (lambda u: 1 - u if fu else u)(.5 + u / .80), v / s[-1] * .98 + .01) for u, v in f] for f in P.uv]; T = R.uniform(.9, 1.06); q.c = [[(.5 * T,) * 3 + (.87,)] * 4 for _ in P.f]
        q.shade(lambda p: (lambda h, n: (1 - .25 * h + .1 * n, 1 - .38 * h + .1 * n, 1 - .32 * h + .1 * n))(clamp(1 - (p.z - 2.0) / .22) * .9 + clamp((p.z - 2.7) / .5) * .5, nz(p, 3))); add(C, q)
        for i in range(len(pr) - 1):      # standing seam between two sheets
            (r0, z0), (r1, z1) = pr[i], pr[i + 1]; da = .010; h = .020; p = [pol(r0, a0 - math.degrees(da / r0), z0), pol(r0 + h, a0, z0 + h * .5), pol(r0, a0 + math.degrees(da / r0), z0), pol(r1, a0 - math.degrees(da / r1), z1), pol(r1 + h, a0, z1 + h * .5), pol(r1, a0 + math.degrees(da / r1), z1)]; P = Part(p, [[0, 1, 4, 3], [1, 2, 5, 4]], [[(s[i], 0), (s[i], .022), (s[i + 1], .022), (s[i + 1], 0)], [(s[i], .022), (s[i], .044), (s[i + 1], .044), (s[i + 1], .022)]]); add(C, to(P, 'copper', 'window', (k, i), ang=30).tint(.86, .80, .78, a=1))
    P = lathe([(.30, 3.0), (.60, 2.56), (.96, 2.10), (.985, 1.985)][::-1], 18).mv(*FC); P.f = [f[::-1] for f in P.f]; P.uv = [u[::-1] for u in P.uv]; add(C, to(P, 'black', 'window', 3, ld=.5, k=400, ang=60).tint(2.6, 2.3, 2.1, a=.25).shade(lambda p: 1 + .22 * nz(p, 2.2) + .10 * nz(p, 6)))
    add(C, to(lathe([(.978, 1.968), (1.012, 1.960), (1.030, 1.972), (1.031, 2.030), (1.016, 2.042), (.99, 2.040)], 32).mv(*FC), 'iron', 'window', 4, k=6, ang=35).tint(1.15, a=1)); zt = ry(FC[0]) + .06
    add(C, to(lathe([(.306, 3.2), (.306, zt)], 20).mv(*FC), 'iron', 'window', 5, ld=.6, k=3).tint(.95, a=.8))
    d = lathe([(0, 3.05), (.33, 3.05)][::-1], 14).mv(*FC); d.f = [f if (d.v[f[1]] - d.v[f[0]]).cross(d.v[f[2]] - d.v[f[0]]).z < 0 else f[::-1] for f in d.f]; add(C, to(d, 'black', 'window', 3, ld=.2, k=400).tint(.5, a=0))      # sooty dark up in the flue
    for z in (3.20, 3.98, zt - .16): add(C, to(lathe([(.308, z), (.330, z + .004), (.334, z + .045), (.308, z + .05)], 20).mv(*FC), 'iron', 'window', z, k=3, ld=.6, ang=30).tint(1.25, a=1))
    for a in (75, 195, 315):
        b = pol(.80, a, 2.325); t = pol(.80, a); t.z = ry(t.x) - .03; add(C, to(tube([b + V(0, 0, .10), b.lerp(t, .5), t], .010, 6, (False, False)), 'iron', 'window', a, k=4).tint(1.2, a=1)); ring = [b + V(math.cos(math.radians(a)) * .035 * math.cos(q), math.sin(math.radians(a)) * .035 * math.cos(q), .055 + .045 * math.sin(q)) for q in [2 * math.pi * j / 9 for j in range(9)]]; add(C, to(tube(ring, .008, 4, closed=True, up=(math.sin(math.radians(a)), -math.cos(math.radians(a)), 0)), 'iron', 'window', a + 1).tint(1.2, a=1)); add(C, to(lathe([(.045, 0), (.045, .010), (.016, .016), (.012, .03), (0, .032)], 8).rot('Y', 51).rot('Z', a).mv(*pol(.80, a, 2.318)), 'brass', 'window', a).tint(.7, a=1))
# ---------------------------------------------------------------------------------------------------------------- sofa
SO = L.SOFA; A0, A1, R0, R1 = SO['a0'], SO['a1'], SO['r0'], SO['r1']; NC = 7; DA = (A1 - A0) / NC
_pl = {}
def pillow(key, w, d, h, tris, pressure=2.4, side=0.0, n=26, stiff=9, bend=.18, frames=36, over=1.10):
    """Two sheets of cloth sewn at the rim (and a side strip for a mattress) and blown up like stuffing: the wrinkles along the seams
    come from the cloth itself. Flat, centred, top up."""
    if key in _pl: return _pl[key]
    R = rnd(('pl', key).__repr__()); o = R.uniform(0, 50); nx, ny = n, max(8, round(n * d / w)); ix = {}; v = []; f = []; uv = []
    def at(i, j, k): 
        e = i in (0, nx) or j in (0, ny); kk = (i, j, k if (side or not e) else 0)
        if kk not in ix:
            a, b = 2 * i / nx - 1, 2 * j / ny - 1; rim = (1 - a ** 4) * (1 - b ** 4); z = (k * (side / 2 + .02 * rim)) + .004 * nz((a * 3, b * 3, k * 9 + o), 1.3); c = -.11 * (0 if side else 1); ix[kk] = len(v); v.append(V(a * w / 2 * over * (1 - c * (1 - b * b)), b * d / 2 * over * (1 - c * (1 - a * a)), z))
        return ix[kk]
    for k in (1, -1):
        for i in range(nx):
            for j in range(ny): q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q if k > 0 else q[::-1]; f.append([at(*c, k) for c in q]); uv.append([((c[0] / nx - .5) * w * (1 if k > 0 else -1) + (0 if k > 0 else 50), (c[1] / ny - .5) * d) for c in q])
    if side:
        rim = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + [(0, j) for j in range(ny, 0, -1)]; l = 0; M = 3; rows = [[at(*c, -1) for c in rim]]
        for m in range(1, M):
            row = []
            for c in rim: p = v[at(*c, -1)].lerp(v[at(*c, 1)], m / M); row.append(len(v)); v.append(p)
            rows.append(row)
        rows.append([at(*c, 1) for c in rim]); N = len(rim)
        for i in range(N):
            s = (v[rows[0][i]] - v[rows[0][(i + 1) % N]]).length
            for m in range(M): f.append([rows[m][i], rows[m][(i + 1) % N], rows[m + 1][(i + 1) % N], rows[m + 1][i]]); uv.append([(100 + l, m * side / M), (100 + l + s, m * side / M), (100 + l + s, (m + 1) * side / M), (100 + l, (m + 1) * side / M)])
            l += s
    ob = mesh_ob('pl', v, f, uv); sim_cloth(ob, frames, pressure, 0, bend, stiff, .25, 0, quality=6)
    p = np.array([x.co for x in ob.data.vertices]); lo, hi = p.min(0), p.max(0); p = (p - (lo + hi) / 2) * (np.array([w, d, h]) / (hi - lo)); a, b = p[:, 0] / w * 2, p[:, 1] / d * 2; p[:, 2] -= np.where(p[:, 2] > 0, 1, .25) * h * .22 * np.exp(-2.2 * ((a - .15) ** 2 + (b + .1) ** 2)); ob.data.vertices.foreach_set('co', p.astype(np.float32).ravel()); ob.data.update()
    _pl[key] = thin(ob, tris); kill(ob); return _pl[key]
def unfold(uv):
    """Give every triangle that the thinning laid over another one a lightmap place of its own."""
    T_ = np.array([u[:3] for u in uv]); lo, hi = T_.min(1), T_.max(1); ar = np.abs((T_[:, 1, 0] - T_[:, 0, 0]) * (T_[:, 2, 1] - T_[:, 0, 1]) - (T_[:, 2, 0] - T_[:, 0, 0]) * (T_[:, 1, 1] - T_[:, 0, 1])); out = set(); e = 2e-5
    def over(a, b):
        for t in (a, b):
            for k in range(3):
                d = t[(k + 1) % 3] - t[k]; n = np.array((-d[1], d[0])); n = n / (np.hypot(*n) + 1e-12); x, y = a @ n, b @ n
                if x.max() <= y.min() + e or y.max() <= x.min() + e: return False
        return True
    for i in range(len(T_)):
        for j in np.nonzero((lo[i + 1:] < hi[i] - e).all(1) & (hi[i + 1:] > lo[i] + e).all(1))[0] + i + 1:
            if i not in out and j not in out and over(T_[i], T_[j]): out.add(i if ar[i] < ar[j] else int(j))
    return [[(x + 400 + 2 * i, y) for x, y in u] if i in out else u for i, u in enumerate(uv)]
def inside(t):
    """Slide a face that runs past the edge of its cloth picture back inside; clamping its corners would draw streaks."""
    lo, hi = min(t), max(t); d = -lo if lo < 0 else 1 - hi if hi > 1 else 0
    return [clamp(x + d) for x in t]
def soft_piece(data, reg, warp, seed, mirror=False, k=1.0, T=1.0, depth=2.6, ld=1.35, turn=0):
    v, f, uv, N, C = data; r = SH.R[reg]; v = [p.copy() for p in v]; N = [n.copy() for n in N]; f = [list(q) for q in f]; uv = [list(q) for q in uv]; C = list(C)
    hw = max(abs(p.x) for p in v) * 1.15 + .02
    for i, u in enumerate(uv):      # thinning can blend the two sides of a seam: such a triangle takes its place from its shape
        a = [p[0] for p in u]
        if max(a) - min(a) > 2 or any(hw < x < 50 - hw or 50 + hw < x < 99.98 for x in a): uv[i] = [(v[j].x, v[j].y) for j in f[i]]
    if mirror: v = [V(-p.x, p.y, p.z) for p in v]; N = [V(-n.x, n.y, n.z) for n in N]; f = [q[::-1] for q in f]; uv = [[(-a, b) for a, b in q][::-1] for q in uv]
    q = P3(None, None, None, sheet='HutSoft', ld=ld, ang=180); q.v = [warp(p) for p in v]; e = .004; q.n = []
    for p, n in zip(v, N):      # turn the normal with the bend
        t = n.cross(V(0, 0, 1)); t = (t if t.length > .1 else n.cross(V(1, 0, 0))).normalized(); s = n.cross(t); a, b, c = warp(p), warp(p + t * e), warp(p + s * e); m = (b - a).cross(c - a); m = m if m.length > 0 else V(0, 0, 1); q.n.append(m.normalized())
    q.f = f; q.uv = uv; us = [[(a % 50 if a > 40 else a, b) for a, b in u] for u in uv]; w = max(abs(p[0]) for u in uv for p in u if p[0] < 40) * 2; tx = []
    for u in uv:
        o = [((a - 50 if 40 < a < 90 else (a - 100) % .5 - .25 if a > 90 else a), b if a < 90 else b + .2) for a, b in u]
        if max(p[0] for p in o) - min(p[0] for p in o) > .4 and u[0][0] > 90: o = [(p[0] if p[0] > 0 else p[0] + .5, p[1]) for p in o]; m = sum(p[0] for p in o) / len(o); o = [(p[0] - m, p[1]) for p in o]      # past the wrap: centre it, or it runs off the pattern and streaks
        o = [(b, -a) for a, b in o] if turn else o; tx.append([win(reg, a, b) for a, b in zip(inside([.5 + p[0] / (r['mu'] * k) for p in o]), inside([.5 + p[1] / (r['mv'] * k) for p in o]))])
    q.uv = unfold(uv)
    q.t = tx; q.c = [[tuple(clamp(.5 * T * (1 + clamp(C[i] * depth, -.45, .25)) * h) for h in (1, 1, 1)) + (.5,) for i in g] for g in f]; return q
SOFT = Part()      # everything cushions and blankets lie against
def sofa():
    global SOFT
    C = 'Corner'; arc = lambda r, z, k=22, e=0: [pol(r, A0 - e + (A1 - A0 + 2 * e) * i / k, z) for i in range(k + 1)]; H = lambda p, w, h, reg, s, **k: add(C, hewn(p, w, h, reg, s, **k))
    H(arc(R0 + .13, .13, 14), .07, .15, 'plank', 'apron', wane=(.006, .02), wob=.003, tint=.62); H(arc(R0 + .06, .255, 18, .5), .10, .095, 'plank', 'rail', wane=(.012, .030), wob=.004, worn=1.35, tint=.82)
    H(arc(R1 - .05, .16, 14), .06, .30, 'plank', 'backlow', tint=.55, wob=.003, ld=.4); H(arc(R1 - .05, .62, 14, .3), .055, .46, 'plank', 'backb', wane=(.004, .010), wob=.003, tint=.70, ld=.7); H(arc(R1 - .035, .905, 18, 1.0), .19, .062, 'plank', 'top', wane=(.010, .026), wob=.004, worn=1.4, tint=.88)
    H(arc((R0 + R1) / 2, .235, 14), .78, .03, 'plank', 'deck', tint=.3, ld=.3, wane=(.002, .004), wob=0)
    for i in range(8): a = A0 + DA * i; H([pol(R0 + .10, a, -.01), pol(R0 + .10, a, .22)], .11, .11, 'beam_a', f'leg{i}', up=pol(1, a) - pol(0, a), wane=(.012, .03), seg=.15, caps=(False, False)); H([pol(R1 + .02, a, -.01), pol(R1 + .02, a, .885)], .085, .10, 'beam_a', f'post{i}', up=pol(1, a) - pol(0, a), wane=(.010, .025), seg=.4, caps=(False, False))
    for e, a in ((-1, A0 - 1.0), (1, A1 + 1.0)):
        H([pol(R0 - .02, a, .30), pol(R1 + .03, a, .30)], .09, .50, 'plank', f'arm{e}', wane=(.008, .02), seg=.3, tint=.75); H([pol(R0 - .10, a, .585), pol(R1 + .06, a, .600)], .20, .065, 'plank', f'armt{e}', wane=(.012, .030), seg=.25, worn=1.4, tint=.95); H([pol(R0 + .0, a, -.01), pol(R0 + .0, a, .56)], .12, .12, 'beam_a', f'armp{e}', up=pol(1, a) - pol(0, a), wane=(.015, .035), seg=.2, caps=(False, False))
    R = rnd('sofa'); rm = 2.86; wm = 2 * rm * math.sin(math.radians(DA / 2))
    seats = [pillow(f'seat{i}', wm, .86, .215, 240, 1.5, .13, 28, 14, .5, 26, 1.04) for i in range(2)]; backs = [pillow(f'back{i}', wm * .98, .54, .25, 240, 1.5, 0, 26, 8, .12, 34) for i in range(3)]
    for i in range(NC):
        am = A0 + DA * (i + .5); sg = R.uniform(.96, 1.0)
        def seat(p, am=am): r = rm - .02 - p.y; return pol(r, am + math.degrees(p.x / rm) * (1 - .0 * p.y), .335 + p.z)
        q = soft_piece(seats[i % 2], 'felt_red' if i in (1, 4) else 'felt', seat, i, i % 3 == 1, 1.12, R.uniform(.92, 1.06)); SOFT = SOFT + Part([p.copy() for p in q.v], q.f, q.uv); add(C, drop(q, lambda c, n: n.z < -.75))
    for i in range(NC):
        am = A0 + DA * (i + .5) + R.uniform(-.5, .5); lean = math.radians(17 + R.uniform(-3, 4)); dz = R.uniform(-.01, .012)
        def back(p, am=am, lean=lean, dz=dz):      # p.y runs up the back, p.z towards the sitter
            u, o = p.y + .27, p.z; r = 3.10 + math.sin(lean) * (u - .2) - math.cos(lean) * o; return pol(r, am - math.degrees(p.x / 3.0), .425 + dz + math.cos(lean) * u + math.sin(lean) * o)
        q = soft_piece(backs[i % 3], 'tweed', back, i + 20, i % 2 == 1, 1.12, R.uniform(.88, 1.08)); add(C, q); SOFT = SOFT + Part([p.copy() for p in q.v], q.f, q.uv)
    # loose cushions lean where someone left them
    for i, (a, reg, s, tilt) in enumerate(((126, 'nordic', .46, 10), (148, 'knit', .44, -14), (199, 'felt_red', .42, 8), (209, 'nordic', .44, -20), (251, 'plaid', .46, 16))):
        d = pillow(f'tp{i % 3}', s, s, .20, 212, 1.6, 0, 22, 7, .08, 36, 1.14); tree = BVHTree.FromPolygons([tuple(p) for p in SOFT.v], SOFT.f); M = Matrix.Rotation(math.radians(a - 90), 4, 'Z') @ Matrix.Rotation(math.radians(R.uniform(-9, 9)), 4, 'Z') @ Matrix.Rotation(math.radians(66), 4, 'X') @ Matrix.Rotation(math.radians(180 + tilt), 4, 'Z')
        pts = [M @ p for p in d[0]]; hit = lambda r, z: bool(tree.overlap(BVHTree.FromPolygons([tuple(p + pol(r, a, z)) for p in pts], d[1]))); r, z = 2.40, .80
        while r < 3.1 and not hit(r + .01, z): r += .01
        while z > .5 and not hit(r - .02, z - .01): z -= .01
        o = pol(r + .022, a, z - .022); q = soft_piece(d, reg, lambda p, M=M, o=o: M @ p + o, i + 40, i % 2 == 1, 1.0 if reg != 'knit' else .95, 1.0 if reg != 'felt_red' else .9); add(C, q); SOFT = SOFT + Part([p.copy() for p in q.v], q.f, q.uv)
def draped(key, a, wd, path, reg, tris, seed, seg=(34, 72), T=1.0, k=1.0, frames=45, shape=None, grow=-.05, bend=.35):
    """A blanket laid along a path over the sofa at angle a, let fall and settle. Returns the thinned mesh, its rim in order."""
    nu, nv = seg; o = rnd(seed).uniform(0, 30); acc = [0]
    for p, q in zip(path, path[1:]): acc.append(acc[-1] + math.dist(p, q))
    LL = acc[-1]; v = []; uv = {}
    for j in range(nv + 1):
        s = j / nv * LL; i = max(i for i in range(len(path) - 1) if acc[i] <= s + 1e-9); t = (s - acc[i]) / (acc[i + 1] - acc[i]); r, z = lerp(path[i][0], path[i + 1][0], t), lerp(path[i][1], path[i + 1][1], t)
        for i2 in range(nu + 1): u = i2 / nu - .5; w = wd * (shape(j / nv) if shape else 1); x = u * w; sk = .06 * (j / nv - .5) + .02 * nz((j * .1, o, 0), 1); v.append(pol(r, a + math.degrees((x + sk) / 2.9), z + .010 * nz((u * 6, s * 5, o), 1))); uv[len(v) - 1] = (x, s - LL / 2)
    f = [[j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i] for j in range(nv) for i in range(nu)]
    if Vector((v[f[0][1]] - v[f[0][0]])).cross(v[f[0][3]] - v[f[0][0]]).z < 0: f = [q[::-1] for q in f]
    ob = mesh_ob(key, v, f, [[uv[i] for i in q] for q in f]); hard = [p for (c, n), ps in G.items() if c == 'Corner' and n in ('HutBoards', 'HutTimber') for p in ps if any(R0 - .3 < rad(x) < R1 + .3 and x.z < 1.05 for x in p.v)]; B = Part([p.copy() for p in SOFT.v], SOFT.f)
    for p in hard: B = B + Part([x.copy() for x in p.v], p.f)
    n0 = len(B.v); B.v += [V(-9.4, -15, 0), V(-1, -15, 0), V(-1, -5, 0), V(-9.4, -5, 0)]; B.f = B.f + [[n0, n0 + 1, n0 + 2, n0 + 3]]; co = mesh_ob('col', B.v, B.f); sim_cloth(ob, frames, 0, grow, bend, 12, .35, 1.0, (co,), 9, thick=.014, selfc=False); kill(co); d = thin(ob, tris); hi = [x.co.copy() for x in ob.data.vertices]; kill(ob); rim = [hi[i] for i in range(nu + 1)], [hi[nv * (nu + 1) + i] for i in range(nu + 1)], hi, (nu, nv); return d, rim
def plain(d, reg, T=1.0, k=1.0, depth=2.4, ld=1.2, rep=None):
    """Cloth in place already: sheet UV from its own flat pattern; rep repeats a weave by mirroring inside its cell."""
    v, f, uv, N, C = d; r = SH.R[reg]; q = P3([p.copy() for p in v], [list(x) for x in f], unfold([list(x) for x in uv]), sheet='HutSoft', ld=ld, ang=180, n=[n.copy() for n in N]); lo = min(p[1] for u in uv for p in u); q.t = []
    for u in uv:
        o = []
        for a, b in u: y = (b - lo) / (r['mv'] * k); x = .5 + a / (r['mu'] * k); y = y if not rep else y / rep; o.append(win(reg, clamp(x), clamp(y)))
        q.t.append(o)
    q.c = [[(clamp(.5 * T * (1 + clamp(C[i] * depth, -.45, .22))),) * 3 + (.5,) for i in g] for g in f]; return q
def fringe(pts, down, w, reg_uv, side=1, tint=.5, ld=.6, seed=0):
    """A strip of cut-out threads or hair along a rim."""
    q = P3([], [], [], [], [], sheet='HutSoft', ld=ld, ang=80); l = 0; R = rnd(('fr', seed).__repr__())
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        n = len(q.v); da, db = down(i) * R.uniform(.85, 1.15), down(i + 1); q.v += [a, b, b + db, a + da]; s = (b - a).length; q.f.append([n, n + 1, n + 2, n + 3][::side]); q.uv.append([(l, 0), (l + s, 0), (l + s, w), (l, w)][::side]); u0 = (l / .16) % .6; u1 = u0 + s / .16; q.t.append([win('tuft', *p) for p in ((clamp(u0), .99), (clamp(u1), .99), (clamp(u1), .45), (clamp(u0), .45))][::side]); q.c.append([(tint, tint, tint, .5)] * 4); l += s
    return q
def shells(d, reg='tuft', layers=((.010, .92), (.021, 1.08)), k=.55):
    out = []
    for h, T in layers:
        v, f, uv, N, C = d; r = SH.R['fur']; q = P3([p + n * h for p, n in zip(v, N)], [list(x) for x in f], [list(x) for x in uv], sheet='HutSoft', ld=.8, ang=180, n=[n.copy() for n in N]); lo = [min(p[i] for u in uv for p in u) for i in (0, 1)]; hi = [max(p[i] for u in uv for p in u) for i in (0, 1)]; q.t = [[win('tuft', clamp((a - lo[0]) / (hi[0] - lo[0])), clamp((b - lo[1]) / (hi[1] - lo[1]))) for a, b in u] for u in uv]; q.c = [[(clamp(.5 * T * (1 + clamp(C[i] * 1.5, -.3, .2))),) * 3 + (.5,) for i in g] for g in f]; out.append(q)
    return out
def hide_shape(t): return .70 + .30 * abs(math.cos(t * math.pi)) ** 1.5 - .25 * (t > .93) - .15 * (t < .05)
def throws():
    C = 'Corner'; top = [(2.36, .40), (2.46, .475), (2.66, .50), (2.88, .53), (2.98, .66), (3.06, .86), (3.18, 1.02), (3.30, 1.03), (3.42, .97), (3.47, .72)]
    d, rim = draped('knit', 176, .66, top, 'knit', 440, 'k1', T=1.0); add(C, plain(d, 'knit', 1.0, 1.10, rep=1.75))
    for side, r in ((1, rim[0]), (-1, rim[1])): add(C, fringe(r[::2], lambda i, r=r: V(0, 0, -.075), .075, None, side, .52, seed=side), 'Fur')
    d, rim = draped('plaid', 234, .92, [(2.28, .20), (2.40, .40), (2.52, .485), (2.80, .50), (2.95, .60), (3.02, .72)], 'plaid', 460, 'p1', (46, 46), grow=-.12, bend=.2); add(C, plain(d, 'plaid', .95, 1.36))
    add(C, fringe(rim[0][::2], lambda i: V(0, 0, -.07), .07, None, 1, .34, seed=5), 'Fur')
    def pelt(d, T=1.0, lift=0.0, spin=0.0, grow=1.0):
        v, f, uv, N, C_ = d; q = P3([p + n * lift for p, n in zip(v, N)], [list(x) for x in f], [list(x) for x in uv], sheet='HutSoft', ld=.9, ang=180, n=[n.copy() for n in N]); U = [p for u in uv for p in u]; lo = [min(p[i] for p in U) for i in (0, 1)]; hi = [max(p[i] for p in U) for i in (0, 1)]; ca, sa = math.cos(spin), math.sin(spin); q.t = []
        for u in uv: q.t.append([win('fur', *(clamp(.5 + k) for k in ((x * ca - y * sa) / grow, (x * sa + y * ca) / grow))) for x, y in [((a - lo[0]) / (hi[0] - lo[0]) - .5, (b - lo[1]) / (hi[1] - lo[1]) - .5) for a, b in u]])
        q.c = [[(clamp(.5 * T * (1 + clamp(C_[i] * 1.6, -.3, .2))),) * 3 + (.5,) for i in g] for g in f]; return q
    def fur(d): [add(C, pelt(d, *a), 'Fur') for a in ((.80, .003, 0, 1.0), (.95, .013, .06, .97), (1.08, .024, -.05, .90))]
    n = 18; M = Matrix.Translation((-3.30, -11.45, .004)) @ Matrix.Rotation(math.radians(28), 4, 'Z'); v = [M @ V(1.5 * (i / n - .5), 1.15 * (j / n - .5), .014 + .022 * max(0, 1 - (2 * i / n - 1) ** 2 - (2 * j / n - 1) ** 2) + .011 * nz((i * .3, j * .3, 3), .9)) for j in range(n + 1) for i in range(n + 1)]; f = [[j * (n + 1) + i, j * (n + 1) + i + 1, (j + 1) * (n + 1) + i + 1, (j + 1) * (n + 1) + i] for j in range(n) for i in range(n)]
    ob = mesh_ob('fh', v, f, [[(1.5 * ((i % (n + 1)) / n - .5), 1.15 * ((i // (n + 1)) / n - .5)) for i in q] for q in f]); d = thin(ob, 170); kill(ob); fur(d)
# --------------------------------------------------------------------------------------------------------- lived-in things
def cup(p, a, tint, coc=True):
    q = to(lathe([(.034, 0), (.040, .006), (.044, .05), (.0445, .088), (.0455, .092), (.0405, .092), (.039, .060)], 12), 'enamel', 'window', a, ang=50, k=200).tint(*tint); h = to(tube(smooth_path([(.043, 0, .076), (.070, 0, .078), (.076, 0, .046), (.043, 0, .022)], 7), .0052, 5, (False, False), up=(0, 1, 0)), 'enamel', 'window', a + 1, k=200).tint(*tint); c = to(lathe([(.0395, .066), (0, .066)], 14), 'black', 'window', 0).tint(5.5, 2.6, 1.3, a=.8)
    for k in (q, h, c): add('Corner', k.rot('Z', a).mv(*p))
def lived():
    C = 'Corner'; I = lambda P, s, T=1.2, k=1.0, reg='iron', a=1.0, **kw: add(C, to(P, reg, 'window', s, k=k, **kw).tint(T, a=a)); R = rnd('lived')
    # trunk slice as a side table at the open end of the sofa
    p = pol(2.02, 101); lg = roundlog((p.x, p.y, .0), (p.x + .012, p.y, .425), .205, 'bark', 'st', 16, .2, caps=(False, False), taper=.95, wob=.05, up=(0, 1, 0)); add(C, lg); top = lathe([(.196, .415), (.206, .428), (.206, .452), (.196, .462), (0, .462)], 20, .02, 4).mv(p.x, p.y); q = P3(top.v, top.f, top.uv, sheet='HutTimber', ang=40); q.t = [[win('end_log', .5 + (top.v[i].x - p.x) / .47, .5 + (top.v[i].y - p.y) / .47) for i in f] for f in top.f]; q.c = [[(.5, .47, .44, .9)] * len(f) for f in top.f]; add(C, q)
    cup((p.x + .09, p.y + .06, .462), 40, (.98, .97, .95)); cup((p.x - .10, p.y - .055, .462), 200, (.98, .24, .20)); cup(pol(1.02, 152, .513), 250, (.30, .52, .95))
    b = Part([V(-.085, -.06, 0), V(.085, -.06, 0), V(.085, .06, 0), V(-.085, .06, 0)]);
    def book(x, y, z, a, w, d, h, T):
        M = rbox(w, d, h, .003); q = to(M, 'paper', 'window', a, k=1).tint(.95); lo = P3(M.v, M.f, M.uv, sheet='HutProps', ang=30); lo.t = q.t; lo.c = q.c
        for i, f in enumerate(M.f):
            c = [M.v[j] for j in f]; nrm = (c[1] - c[0]).cross(c[2] - c[0]).normalized()
            if abs(nrm.z) > .5 or nrm.x < -.5: lo.t[i] = [win('book', clamp(.55 + (q_.x + w / 2) / w * .43) if nrm.z > .5 else .2, clamp(.02 + (q_.y + d / 2) / d * .96)) for q_ in c]; lo.c[i] = [T] * len(f)
        add(C, lo.rot('Z', a).mv(x, y, z))
    book(-9.0 + .03, WC[0] - .82, WZ0 + .012, 82, .16, .22, .032, (.5, .5, .5, .5)); book(-9.0 + .04, WC[0] - .81, WZ0 + .044, 70, .15, .21, .026, (.25, .5, .62, .5)); book(-9.0 + .035, WC[0] - .82, WZ0 + .070, 96, .14, .20, .022, (.9, .75, .4, .5))
    # piste map left open on the sofa's wooden back
    m = pol(R1 - .04, 189, .938); mp = sheet(lambda u, v: ((u - .5) * .17, (v - .5) * .25, .003 + .010 * abs(((v * 4) % 1) - .5)), 1, 8); q = P3(mp.v, mp.f, mp.uv, sheet='HutProps', ang=10); q.t = [[win('map', .2 + .5 * (mp.v[i].y / .25 + .5), .2 + .55 * (mp.v[i].x / .17 + .5)) for i in f] for f in mp.f]; q.c = [[(.5, .5, .5, .5)] * 4 for _ in mp.f]; add(C, q.rot('Z', 189).mv(*m))
    # kettle on the hearth
    k = pol(.93, 318, .515); K = [to(lathe([(.075, 0), (.098, .012), (.112, .05), (.106, .10), (.078, .135), (.055, .142), (.050, .150), (.028, .158), (.012, .164), (.014, .178), (0, .184)], 16), 'iron', 'window', 1, k=2, ang=50), to(tube(smooth_path([(.095, 0, .06), (.15, 0, .085), (.165, 0, .125), (.19, 0, .145)], 6), lambda t: .020 - .010 * t, 7, (False, True), up=(0, 1, 0)), 'iron', 'window', 2), to(tube(smooth_path([(-.085, 0, .125), (-.10, 0, .20), (0, 0, .262), (.10, 0, .20), (.085, 0, .125)], 10), .0055, 5, (False, False), up=(0, 1, 0)), 'iron', 'window', 3)]; [add(C, x.tint(1.0, a=.95).rot('Z', 205).mv(*k)) for x in K]
    # poker and shovel on a forged stand
    s = pol(1.36, 262); I(lathe([(.10, 0), (.105, .008), (.05, .018), (.012, .03), (.010, .70), (.018, .72), (0, .745)], 10).mv(*s), 1, k=3); I(tube([(s.x - .10, s.y, .62), (s.x + .10, s.y, .62)], .006, 5), 2); 
    for i, x in enumerate((-.09, .09)): I(tube([(s.x + x, s.y + .012, .70), (s.x + x, s.y + .012, .40), (s.x + x * 1.05, s.y + .02, .09)], .0065, 5), 3 + i); I(lathe([(0, 0), (.012, .01), (.014, .05), (.010, .10), (0, .11)], 7).mv(s.x + x, s.y + .012, .69), 5, .95, reg='brass')
    I(rbox(.085, .012, .12, .004).mv(s.x + .094, s.y + .024, .03), 7)
    # firewood in a forged cradle by the wall
    y0, y1 = -8.82, -7.02
    for yy in (y0 + .1, y1 - .1): I(tube(smooth_path([(-8.86, yy, .02), (-8.86, yy, .70), (-8.80, yy, .74)], 5), .011, 6), yy); I(tube(smooth_path([(-8.44, yy, .02), (-8.40, yy, .55), (-8.33, yy, .60)], 5), .011, 6), yy + 1)
    for yy in (y0 + .1, y1 - .1): I(tube([(-8.90, yy, .05), (-8.38, yy, .05)], .011, 6), yy + 2)
    for x in (-8.80, -8.48): I(tube([(x, y0, .062), (x, y1, .062)], .011, 6), x)
    r = rnd('fw'); rows = [(0, 11), (1, 10), (2, 11), (3, 8)]
    for j, n in rows:
        for i in range(n):
            y = lerp(y0 + .12, y1 - .12, (i + .5 + .25 * (j % 2)) / (n + .3)); z = .126 + j * .092 + r.uniform(-.008, .008); R_ = r.uniform(.074, .092); a0 = r.uniform(0, 360); kind = r.choice((2, 2, 3, 0)); x0, x1 = -8.86 + r.uniform(-.01, .02), -8.42 + r.uniform(-.045, .045)
            if kind == 0: q = roundlog((x0, y, z), (x1, y, z), R_ * .85, 'bark', f'fw{j}{i}', 9, .5, caps=(False, True), wob=.05); add(C, q.tint(1.1)); continue
            sp = 180 if kind == 2 else 110; m = 4; an = [math.radians(a0 + sp * t / m) for t in range(m + 1)]; ce = (.0, .0); ring = [(R_ * math.cos(t), R_ * math.sin(t)) for t in an] + [(0, 0)]; cxy = (sum(p[0] for p in ring) / len(ring), sum(p[1] for p in ring) / len(ring)); ring = [(p[0] - cxy[0], p[1] - cxy[1]) for p in ring]; N = len(ring); P = Part([V(x0, y + p, z + q) for p, q in ring] + [V(x1, y + p + r.uniform(-.006, .006), z + q + r.uniform(-.006, .006)) for p, q in ring])
            bark = Part(P.v, [[t, t + N, t + 1 + N, t + 1][::-1] for t in range(m)], [[(0, t * .05), (.44, t * .05), (.44, t * .05 + .05), (0, t * .05 + .05)][::-1] for t in range(m)]); spl = Part(P.v, [[m, m + N, m + 1 + N, m + 1][::-1], [m + 1, m + 1 + N, N, 0][::-1]], [[(0, 1), (.44, 1), (.44, 1 + R_), (0, 1 + R_)][::-1], [(0, 1 + R_), (.44, 1 + R_), (.44, 1 + 2 * R_), (0, 1 + 2 * R_)][::-1]]); cap = Part(P.v, [[N + t for t in range(N)]], [[(p[0], p[1] + 3) for p in ring]])
            for pt, reg, T in ((bark, 'bark', 1.1), (spl, 'split', r.uniform(.72, .95)), (cap, 'end_log', r.uniform(.8, 1.0))):
                if (pt.v[pt.f[0][1]] - pt.v[pt.f[0][0]]).cross(pt.v[pt.f[0][2]] - pt.v[pt.f[0][0]]).dot(sum((pt.v[k_] for k_ in pt.f[0]), Vector()) / len(pt.f[0]) - V((x0 + x1) / 2, y, z)) < 0: pt.f = [f[::-1] for f in pt.f]; pt.uv = [u[::-1] for u in pt.uv]
                q = to(Part([p_.copy() for p_ in pt.v], pt.f, pt.uv), reg, 'window', (i, j), ang=40, k=1 if reg != 'end_log' else 1.0, ld=.9).tint(T, a=.3); used = drop(q, lambda c, n: False); add(C, used)
    # framed prints on the left wall
    for i, (y, z, t) in enumerate(((-6.95, 1.74, 1), (-7.92, 1.66, 3), (-8.90, 1.76, 2))):
        w, h, b, x = .66, .935, .05, -8.955 - .021 * (i == 2); P = quad([(x, y - w / 2, z - h / 2), (x, y + w / 2, z - h / 2), (x, y + w / 2, z + h / 2), (x, y - w / 2, z + h / 2)]); q = P3(P.v, P.f, P.uv, sheet='HutProps', ang=5); q.t = [[win(f'poster{t}', *u) for u in ((0, 0), (1, 0), (1, 1), (0, 1))]]; q.c = [[(.5, .5, .5, .5)] * 4]
        n = (q.v[1] - q.v[0]).cross(q.v[2] - q.v[0]); q.f = q.f if n.x > 0 else [q.f[0][::-1]]
        if n.x <= 0: q.uv = [q.uv[0][::-1]]; q.t = [q.t[0][::-1]]
        mir = q.v[q.f[0][0]].y, q.t[0]; add(C, q)
        for s in (-1, 1): add(C, hewn([(x - .012, y - w / 2 - b, z + s * (h / 2 + b / 2)), (x - .012, y + w / 2 + b, z + s * (h / 2 + b / 2))], .055, b, 'plank', f'fr{i}{s}', wane=(.004, .010), wob=.001, seg=9, tint=.62)); add(C, hewn([(x - .012, y + s * (w / 2 + b / 2), z - h / 2), (x - .012, y + s * (w / 2 + b / 2), z + h / 2)], b, .052, 'plank', f'fv{i}{s}', up=(1, 0, 0), wane=(.004, .010), wob=.001, seg=9, tint=.6, caps=(False, False)))
    # old wooden skis crossed on the back wall
    from hub_props import board
    for s in (-1, 1):
        b = board(1.95, .082, .017, ski=True); b.uv = [[(v, u) for u, v in q] for q in b.uv]; q = to(b, 'plank', 'window', s, ang=50, ld=1.0).tint(1.35, .42, .50, a=.62); q = q.rot('X', 90).rot('Y', s * 31).rot('Z', 180).mv(-6.45, -14.583 + s * .014, 1.72); add(C, q); d = V(math.sin(math.radians(-s * 31)), 0, math.cos(math.radians(31)))
        for t in (-.05, .09): c = V(-6.45, -14.558 + s * .014, 1.72) + d * t; I(rbox(.10, .022, .028, .005).rot('Y', s * 31).mv(c.x, c.y, c.z), t, .9)
    # lantern with a candle on the window sill
    l = V(-9.0 + .04, WC[0] + .70, WZ0 + .012); I(rbox(.13, .13, .02, .004).mv(*l), 1, 1.0); I(rbox(.12, .12, .012, .003).mv(l.x, l.y, l.z + .20), 2, 1.0); I(lathe([(.075, .212), (.03, .262), (.012, .268), (0, .27)], 4).rot('Z', 45).mv(*l), 3, 1.0, ang=20)
    for a in (-1, 1):
        for b in (-1, 1): I(rbox(.010, .010, .19, .002).mv(l.x + a * .055, l.y + b * .055, l.z + .015), 4, 1.0)
    I(tube([(l.x + .03 * math.cos(t), l.y, l.z + .29 + .03 * math.sin(t)) for t in [2 * math.pi * j / 8 for j in range(8)]], .0035, 4, closed=True, up=(0, 1, 0)), 5); add(C, to(lathe([(.024, .02), (.024, .105), (.018, .11), (0, .104)], 10).mv(*l), 'enamel', 'window', 5).tint(1.15, 1.08, .92)); add(C, to(lathe([(.0, .108), (.007, .118), (.006, .132), (0, .152)], 6).mv(*l), 'bulb', 'window', 1), 'Bulbs')
def strings():
    for a, b, sg, n in L.STRINGS_IN:
        P = [V(p[0], p[2], p[1]) for p in L.catenary(a, b, sg, 2 * n + 3)]; c = cellof(min(a[0], b[0]) + 1, a[2] if a[2] != -6.6 else -7); f = c == 'Corner'
        add(c, to(tube(P[::2], .0055, 3, (False, False)), 'black', 'window', 1, k=40, ld=.25).tint(1.2, a=.3))
        for p in P[2:-1:2]:
            add(c, to(lathe([(.017, -.045), (.018, -.005), (.010, .008)] if f else [(.018, -.045), (.012, .008)], 6 if f else 4).mv(*p), 'brass', 'window', 2, ld=.5).tint(.5, a=1)); add(c, to(lathe([(0, -.136), (.027, -.118), (.029, -.086), (.016, -.045)] if f else [(0, -.136), (.031, -.100), (.016, -.045)], 6 if f else 4).mv(*p), 'bulb', 'window', 3, ld=.4, ang=80), 'Bulbs')
def fx():
    """Quads in the x, z plane; uv 'lm' holds each corner's offset from the quad's centre, so the shader can turn it to the eye.
    tint r: 0 flame, .25 spark, .5 halo, .75 dust; g phase, b strength."""
    Q = P3([], [], [], [], [], sheet='HutFire', ang=5); R = rnd('fx')
    def card(c, w, h, kind, ph, st, cell=None, foot=False):
        n = len(Q.v); of = [(-w / 2, 0 if foot else -h / 2), (w / 2, 0 if foot else -h / 2), (w / 2, h if foot else h / 2), (-w / 2, h if foot else h / 2)]; Q.v += [V(c[0] + a, c[1], c[2] + b) for a, b in of]; Q.f.append([n, n + 1, n + 2, n + 3]); Q.uv.append(of); Q.c.append([(kind, ph, st, 1)] * 4); u0, u1 = (0, 1) if cell is None else (cell / 4, cell / 4 + .25); Q.t.append([(u0, 0), (u1, 0), (u1, 1), (u0, 1)])
    x, y = FC; card((x, y, 1.0), 2.3, 2.3, .5, 0, .20)
    card((x + .10, y - .12, .38), .50, .72, 0, .33, 1, 1, True); card((x - .12, y + .10, .38), .46, .66, 0, .66, 1, 2, True); card((x - .02, y + .02, .40), .62, .98, 0, 0, 1, 0, True)
    for i in range(16): a = R.uniform(0, 6.28); d = R.uniform(0, .24); card((x + d * math.cos(a), y + d * math.sin(a), R.uniform(.9, 1.7)), .010, .016, .25, i / 16, R.uniform(.6, 1))
    for a, b, sg, n in L.STRINGS_IN:
        if a[2] != -3.6 and min(a[0], b[0]) < -1:
            for p in L.catenary(a, b, sg, n + 2)[1:-1]: card((p[0], p[2], p[1] - .095), .34, .34, .5, .5, .30)
    card((-8.96, -10.7, .99 + .14), .30, .30, .5, .2, .30)
    for i in range(34): t = R.uniform(.4, 4.2); z0 = R.uniform(-5.9, -5.0) if i % 2 else R.uniform(-12.2, -11.1); card((-8.9 + .74 * t, z0 - .57 * t, max(.15, R.uniform(1.1, 2.1) - .36 * t)), .009, .009, .75, i / 34, R.uniform(.4, 1))
    add('Corner', Q, 'Fx')
def proxies():
    q = lambda P, reg, T, k=1.0: add('Proxy', to(P, reg, 'window', 1, ld=.15, k=k).tint(T))
    c = L.TABLE; q(lathe([(.62, 0), (.36, .30), (.62, .60), (1.25, .70), (1.25, .82), (0, .82)], 20).mv(*c), 'mortar', .9, 9); q(bx(.70, 5.0, .95).mv(6.02, -11.1, 0), 'mortar', .6, 9); q(bx(.45, 5.0, 2.4).mv(8.72, -11.1, 0), 'mortar', .6, 9); q(bx(3.2, .08, 1.95).mv(-2.75, -14.52, .88), 'black', 1.5, 9); q(bx(2.7, .08, 1.95).mv(2.45, -14.52, .88), 'black', 1.5, 9)
    # what the outside of the hut will be: keeps the sun off the backs of the inner logs and boards
    k = lambda pts: add('Proxy', to(quad(pts), 'black', 'window', 1, ld=.02, k=99))
    for sg in (-1, 1):
        k([(0, -15.02, -.4), (sg * 9.42, -15.02, -.4), (sg * 9.42, -15.02, ry(9.42) + .1), (0, -15.02, ry(0) + .1)]); k([(sg * .0, -16, ry(0) + .14), (sg * 9.5, -16, ry(9.5) + .14), (sg * 9.5, .9, ry(9.5) + .14), (0, .9, ry(0) + .14)])
        for a, b in ((-15.02, -12.62), (-10.18, -6.32), (-4.08, -1.2)) if sg < 0 else ((-15.02, -1.2),): k([(sg * 9.42, a, -.4), (sg * 9.42, b, -.4), (sg * 9.42, b, 3.2), (sg * 9.42, a, 3.2)])
        if sg < 0: [k([(-9.42, a, z0), (-9.42, b, z0), (-9.42, b, z1), (-9.42, a, z1)]) for a, b in ((-12.62, -10.18), (-6.32, -4.08)) for z0, z1 in ((-.4, .93), (2.44, 3.2))]
    s = Part([V(-60, -60, -.35), V(60, -60, -.35), V(60, 60, -.35), V(-60, 60, -.35)], [[0, 1, 2, 3]], [[(0, 0), (1, 0), (1, 1), (0, 1)]]); add('Snow', to(s, 'enamel', 'window', 1).tint(1.2, 1.28, 1.45), 'Snow')
    for cx, w in ((-2.75, 3.2), (2.45, 2.7)):
        for s_ in (-1, 1): add('Proxy', hewn([(cx - w / 2 - .06, -14.46, 1.86 + s_ * .98), (cx + w / 2 + .06, -14.46, 1.86 + s_ * .98)], .09, .10, 'beam_a', ('bf', cx, s_), wob=.003, ld=.1)); add('Proxy', hewn([(cx + s_ * w / 2, -14.46, .93), (cx + s_ * w / 2, -14.46, 2.80)], .10, .08, 'beam_a', ('bv', cx, s_), up=(0, 1, 0), wob=.003, ld=.1))
def skin():
    """Plain shell round the inside, only for the inside bake: keeps sun and sky off the backs of the inner logs and boards."""
    # what the outside of the hut will be: keeps the sun off the backs of the inner logs and boards
    k = lambda pts: add('Skin', to(quad(pts), 'black', 'window', 1, ld=.02, k=99))
    for sg in (-1, 1):
        k([(0, -15.02, -.4), (sg * 9.42, -15.02, -.4), (sg * 9.42, -15.02, ry(9.42) + .1), (0, -15.02, ry(0) + .1)]); k([(sg * .0, -16, ry(0) + .14), (sg * 9.5, -16, ry(9.5) + .14), (sg * 9.5, .9, ry(9.5) + .14), (0, .9, ry(0) + .14)])
        for a, b in ((-15.02, -12.62), (-10.18, -6.32), (-4.08, -1.2)) if sg < 0 else ((-15.02, -1.2),): k([(sg * 9.42, a, -.4), (sg * 9.42, b, -.4), (sg * 9.42, b, 3.2), (sg * 9.42, a, 3.2)])
        if sg < 0: [k([(-9.42, a, z0), (-9.42, b, z0), (-9.42, b, z1), (-9.42, a, z1)]) for a, b in ((-12.62, -10.18), (-6.32, -4.08)) for z0, z1 in ((-.4, .93), (2.44, 3.2))]
# ---------------------------------------------------------------------------------------------------------------- build
if __name__ == '__main__':
    for fn in (floor, wall_logs, roof, front, hearth, hood, sofa, throws, curtains, lived, strings, fx, proxies): t = time.time(); fn(); print('built', fn.__name__, '%.1fs' % (time.time() - t), flush=True)
    window(*WC, 'Corner'); window(*WIN[1], 'Shell')
    N = {'HutTimber': 'Timber', 'HutBoards': 'Boards', 'HutStone': 'Stone', 'HutSoft': 'Soft', 'HutProps': 'Props', 'Floor': 'Floor'}; MAT = {'Floor': 'HutBoards', 'Embers': 'HutEmbers', 'Bulbs': 'HutBulbs', 'Fur': 'HutFur', 'Glass': 'HutGlass', 'Fx': 'HutFire', 'Snow': 'HutStone'}; coll = bpy.context.scene.collection; tot = {}
    for (cell, sh), parts in sorted(G.items()):
        m = MAT.get(sh, sh); mat = bpy.data.materials.get(m) or bpy.data.materials.new(m); o = finish(('Proxy_' if cell in ('Proxy', 'Snow') else f'Hut{cell}_') + N.get(sh, sh), parts, coll, mat); o.data.calc_loop_triangles(); tot[o.name] = len(o.data.loop_triangles); o['cell'] = 'Fx' if sh == 'Fx' else cell
    c = sum(v for k, v in tot.items() if k.startswith('HutCorner')); s = sum(v for k, v in tot.items() if k.startswith('HutShell')); print('TRIANGLES', json.dumps(tot)); print('corner', c, 'shell', s)
    # lightmap layout: corner and shell each fill one square, every piece at its own size
    for cell in ('Corner', 'Shell', 'Proxy', 'Snow'):
        obs = [o for o in bpy.data.objects if o.get('cell') == cell]
        bpy.ops.object.select_all(action='DESELECT')
        for o in obs: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['lm']
        bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(udim_source='CLOSEST_UDIM', rotate=True, rotate_method='CARDINAL', scale=True, merge_overlap=False, margin_method='FRACTION', margin=6.0 / 2048, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(L.WORK, 'corner', 'corner.blend'), compress=True); print('saved %.0fs' % (time.time() - T0))
