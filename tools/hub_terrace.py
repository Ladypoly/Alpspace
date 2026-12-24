"""Terrace, mode gates, cable car, summit snow, trees."""
import math
import hub_layout as L
from hub_lib import *
from hub_shell import ry
from hub_props import pol, wedge, mug, lantern, board, boombox
S180 = Matrix.Rotation(math.pi, 4, 'Z')

def deck(D):
    x, y0, y1 = L.DX, L.DZ0, L.DZ1
    # boards run across; the edge board and joist faces show at the sides
    D.add(Part([V(-x, y0, 0), V(x, y0, 0), V(x, y1, 0), V(-x, y1, 0)], [[0, 1, 2, 3]], [[(-x, y0), (x, y0), (x, y1), (-x, y1)]]), 'deck', 1.0)
    for sg in (-1, 1): D.add(beam((sg * (x + .03), y0 + .02, -.17), (sg * (x + .03), y1, -.17), .07, .34, .015, 4, .004, f'dk{sg}'), 'beamO', .6)
    D.add(beam((-x - .06, y1 + .03, -.17), (x + .06, y1 + .03, -.17), .07, .33, .015, 6, .004, 'dkf'), 'beamO', .5)
    for sg in (-1, 1): D.add(Part([V(sg * 9.4, y0 + .005, -.3), V(sg * x, y0 + .005, -.3), V(sg * x, y0 + .005, 0), V(sg * 9.4, y0 + .005, 0)], [[0, 1, 2, 3] if sg > 0 else [3, 2, 1, 0]], [[(0, 0), (.6, 0), (.6, .3), (0, .3)]]), 'beamO', .5)
    # gondola step
    cy = L.CABLE[1]; D.add(rbox(1.36, 1.8, .16, .02).mv(10.68, cy, -.158), 'deck', .9)
    for s in (-1, 1): D.add(beam((10.05, cy + s * .86, 1.02), (11.3, cy + s * .86, 1.02), .07, .06, .015, 1, 0, s), 'steelD', 1); D.add(beam((11.25, cy + s * .86, -.6), (11.25, cy + s * .86, 1.0), .07, .07, .015, 1, 0, s, up=(0, 1, 0)), 'steelD', 1); D.add(beam((10.1, cy + s * .86, .55), (11.25, cy + s * .86, .55), .035, .035, .0, 1, 0, s), 'steelD', 1)
    # soft snow lying over the front edge and in the corners
    def rag(p0, p1, wd, h, seed, dens=.9):
        a, b = V(*p0, 0), V(*p1, 0); n = max(4, int((b - a).length / .8)); d = (b - a).normalized(); s = V(-d.y, d.x, 0); o = rnd(seed).uniform(0, 50)
        def f(u, v):
            q = a.lerp(b, u); e = math.sin(math.pi * u) ** .35 if 0 < u < 1 else .0; w = wd * (.35 + .65 * e) * (1 + .55 * nz((u * (b - a).length * .5, 0, o), 1)); t = 2 * v - 1; z = h * max(0, 1 - abs(t) ** 2.6) * e * (1 + .4 * nz((u * (b - a).length, t, o), .8)) + (.004 if abs(t) < 1 else -.012); return q + s * (t * w / 2) + V(0, 0, z)
        P = sheet(f, n, 4); n_ = (P.v[P.f[8][1]] - P.v[P.f[8][0]]).cross(P.v[P.f[8][2]] - P.v[P.f[8][0]])
        if n_.z < 0: P = sheet(f, n, 4, flip=True)
        D.add(P, 'snow', dens, ang=80)
    rag((-9.7, .3), (-9.7, 10.8), .75, .17, 'r1'); rag((9.7, 3.7), (9.7, 10.8), .75, .18, 'r2'); rag((9.72, -1.0), (9.72, 1.4), .5, .12, 'r3')
    rag((-9.3, -1.0), (-4.2, -1.02), .5, .15, 'r4'); rag((4.6, -1.02), (9.2, -1.0), .45, .13, 'r5')
    rag((-9.4, 10.3), (-8.3, 9.9), 1.0, .2, 'r8'); rag((8.4, 10.0), (9.5, 10.4), 1.0, .2, 'r9')

def rails(D, Gb):
    x = 9.9; R = rnd('rail')
    def run(sg, y0, y1):
        n = max(1, round((y1 - y0) / 1.6)); ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
        for y in ys: D.add(beam((sg * x, y, -.05), (sg * x, y, 1.02), .14, .14, .025, 1, .004, f'{sg}{y}', up=(0, 1, 0)), 'beamO', .9)
        D.add(log((sg * x, y0 - .15, 1.02), (sg * x, y1 + .15, 1.02), .075, .068, 7, 2 * n, .01, .06, f'tr{sg}{y0}'), 'logO', 1, ang=60)
        for a, b in zip(ys, ys[1:]):
            D.add(beam((sg * x, a + .05, .16), (sg * x, b - .05, .9), .05, .09, 0, 1, 0, 1, caps=(False, False)), 'beamO', .9); D.add(beam((sg * (x + .045), a + .05, .9), (sg * (x + .045), b - .05, .16), .05, .09, 0, 1, 0, 1, caps=(False, False)), 'beamO', .8)
            m = (a + b) / 2 + R.uniform(-.1, .1); w = (b - a) * R.uniform(.55, .85); D.add(dome(.095, w / 2, R.uniform(.06, .11), 10, 2, f's{a}{sg}', .12, .3).mv(sg * x, m, 1.075), 'snow', .9, ang=80)
    run(-1, -.95, 10.85); run(1, -.95, 1.45); run(1, 3.75, 10.85)
    for sg in (-1, 1):
        for y in (5.2, 10.7):
            D.add(log((sg * 9.75, y, -.05), (sg * 9.75, y, 3.15), .085, .065, 8, 3, .02, .05, f'sp{sg}{y}', up=(0, 1, 0)), 'logO', .9, ang=60); D.add(dome(.12, .12, .1, 8, 2, y, .1, .3).mv(sg * 9.75, y, 3.13), 'snow', .9, ang=80)
        # wall lanterns beside the door
        p = V(sg * 2.05, -1.12, 2.28); D.add(beam(p + V(0, -.12, .32), p + V(0, .22, .32), .035, .05, .008, 1, 0, 1), 'iron', 1); D.add(tube([p + V(0, -.1, .12), p + V(0, .1, .3)], .012, 4, (False, False)), 'iron', 1); lantern(D, Gb, p + V(0, .14, -.02), 1.35); D.add(tube([p + V(0, .14, .28), p + V(0, .14, .33)], .008, 4, (False, False), up=(0, 1, 0)), 'iron', 1)

def halo(Gs, pts, r, col, closed=False, n=4):
    q = tube(pts, r, n, closed=closed, up=(0, 1, .01)); u = {'red': .1, 'yellow': .3, 'blue': .5, 'magenta': .7, 'warm': .9}[col]; Gs.add(q.art(lambda p: (u, .5)), 'Glow_Signs')

def gates(Gt, Gs):
    y = L.GATE_Z
    # RACE: raked start-gate pylons, banner beam, crossed chequered flags -------------------------------------------
    cx = L.GATES['gateRace']; T = lambda P: P.mv(cx, y, 0); rk = .13
    for s in (-1, 1):
        x0 = s * 1.80; o = [(x0 - .36, 0), (x0 + .36, 0), (x0 + .30 + 3.0 * rk, 3.0), (x0 - .22 + 3.0 * rk, 3.0)]
        f, b = solid2d([o], -.32, .32, .05, True); Gt.add(T(f + b), 'p_red', 1, flat=True)
        o2 = [(x0 - .2 + rk * .5, .5), (x0 + .2 + rk * .5, .5), (x0 + .17 + rk * 2.5, 2.5), (x0 - .1 + rk * 2.5, 2.5)]
        f, b = solid2d([o2], -.36, -.31, .015); Gt.add(T(f).art(lambda q: ((q.x) / .75, q.z / .5)), '=checker', 1.2, flat=True); Gt.add(T(b), 'p_white', .8, flat=True)
        f, b = solid2d([o2], -.36, -.31, .015); f.fn(lambda p: V(p.x, -p.y, p.z)); f.f = [q[::-1] for q in f.f]; f.uv = [q[::-1] for q in f.uv]; Gt.add(T(f).art(lambda q: (q.x / .75, q.z / .5)), '=checker', .7, flat=True)
        Gt.add(T(rbox(1.0, .95, .22, .05).mv(x0, 0, 0)), 'p_black', .9); Gt.add(T(dome(.55, .5, .16, 10, 2, f'rs{s}', .15).mv(x0 + s * .1, .42, .0)), 'snow', .9, ang=80)
        fin = [(x0 + s * .30 + 2.0 * rk, 2.1), (x0 + s * .95 + 3.4 * rk, 3.5), (x0 + s * .30 + 3 * rk, 3.0)]; fin = fin if s > 0 else fin[::-1]; f, b = solid2d([fin], -.05, .05, .015, True); Gt.add(T(f + b), 'p_white', 1, flat=True)
        halo(Gs, [V(cx + x0 - s * .36 + (.53 if s > 0 else .33) / 3 * z, y - .17, z) for z in (.23, 2.92)], .024, 'red')
    dx = 3.0 * rk; o = [(-2.55 + dx, 2.92), (2.35 + dx, 2.92), (2.62 + dx, 3.98), (-2.28 + dx, 3.98)]; f, b = solid2d([o], -.42, .36, .06, True); Gt.add(T(f + b), 'p_red', 1, flat=True)
    o = [(-2.36 + dx, 3.02), (2.27 + dx, 3.02), (2.47 + dx, 3.86), (-2.16 + dx, 3.86)]; f, b = solid2d([o], -.46, -.41, .015); Gt.add(T(f + b), 'p_black', 1, flat=True)
    f, b = word('RACE', .72, .10, .02, .14, .2); Gt.add(T(f.mv(dx + .02, -.55, 3.08)), 'e_white', 2, flat=True); Gt.add(T(b.mv(dx + .02, -.55, 3.08)), 'p_red', 1.2, flat=True)
    for x in (-1.95, 1.95): f, b = solid2d([[(x - .2, 3.12), (x + .08, 3.12), (x + .22, 3.76), (x - .06, 3.76)]], -.48, -.45, .008); Gt.add(T(f.mv(dx, 0, 0)).art(lambda q: (q.x / .55, q.z / .37)), '=checker', 1.2, flat=True)
    f, b = word('RACE', .62, .06, .02, .14, .2); 
    for q, m in ((f, 'p_white'), (b, 'p_black')): Gt.add(T(q.x(S180).mv(dx, .42, 3.14)), m, 1, flat=True)
    Gt.add(T(dome(1.2, .3, .16, 14, 2, 'rtop', .25).mv(-.7, 0, 3.96)), 'snow', .9, ang=80); Gt.add(T(dome(.7, .28, .12, 12, 2, 'rtop2', .25).mv(1.9, 0, 3.96)), 'snow', .9, ang=80)
    for s in (-1, 1):   # crossed flags: a real pole, a waving sheet with thickness
        a = s * 24; base = V(dx - s * .42, -.05 * s, 3.9); M = Matrix.Translation(base) @ Matrix.Rotation(math.radians(a), 4, 'Y')
        Gt.add(T(tube([(0, 0, 0), (0, 0, 2.05)], .035, 6).x(M)), 'p_white', 1); Gt.add(T(lathe([(0, 2.02), (.06, 2.05), (.06, 2.1), (0, 2.15)], 8).x(M)), 'gold', 1)
        fl = sheet(lambda u, v: (s * (.03 + 1.22 * u), .10 * math.sin(u * 5.2 + v * .8) * (.25 + u), 1.02 + .92 * v + .06 * math.sin(u * 4)), 7, 2, .025, flip=s > 0); Gt.add(T(fl.art(lambda q: ((q.x / 1.22 * .5 * s) * 1.6, (q.z - 1.0) / .92)).x(M)), '=checker', 1.2, ang=70)
    # TRICKS: a loop with a leaping star ------------------------------------------------------------------------------
    cx = L.GATES['gateTricks']; T2 = lambda P: P.mv(cx, y, 0); zc, rm = 1.35, 2.15; a0, a1 = -39, 219; n = 26
    arcp = lambda r, k0=a0, k1=a1, m=n, yy=0: [V(r * math.cos(math.radians(k0 + (k1 - k0) * i / m)), yy, zc + r * math.sin(math.radians(k0 + (k1 - k0) * i / m))) for i in range(m + 1)]
    def ringsec(i, t): w = .46 + .16 * math.sin(math.pi * t); d = .62 - .1 * math.sin(math.pi * t); return chamf(d, w, .09)
    ring = sweep(arcp(rm), ringsec, up=(0, 0, 1), caps=(True, True)); ring = radial(rm, zc, arcp(rm), ringsec); Gt.add(T2(ring), 'p_yellow', 1, ang=30)
    # black dashes wrapped round the loop
    for k in (-28, -12, 4, 20, 160, 176, 192, 208): q = radial(rm, zc, arcp(rm, k - 3.4, k + 3.4, 2), lambda i, t: chamf(.68, .54, .09)); Gt.add(T2(q), 'p_black', .9, ang=30)
    halo(Gs, [V(cx + q_ * math.cos(math.radians(k)), y - .13, zc + q_ * math.sin(math.radians(k))) for k in [-31 + 242 * i / 20 for i in range(21)] for q_ in (min(1.878, 1.918 - .08 * math.sin(math.pi * (k - a0) / (a1 - a0))),)], .024, 'yellow')
    for s in (-1, 1): Gt.add(T2(rbox(1.0, .95, .2, .05).mv(s * 1.75, 0, 0)), 'p_black', .9); Gt.add(T2(dome(.5, .45, .15, 10, 2, f'ts{s}', .15).mv(s * 1.95, .4, 0)), 'snow', .9, ang=80)
    # curved name board on the crown of the loop
    q = radial(2.24, zc, arcp(2.24, 48, 132, 14, -.42), lambda i, t: chamf(.14, .74, .03)); Gt.add(T2(q), 'p_black', 1, ang=30)
    hh = .52; bend = lambda x, z: ((2.02 + z) * math.sin(x / 2.24), zc + (2.02 + z) * math.cos(x / 2.24) - .03); f, b = word('TRICKS', hh, .09, .018, .14, .08, bend); Gt.add(T2(f.mv(0, -.585, 0)), 'e_yellow', 2, flat=True); Gt.add(T2(b.mv(0, -.585, 0)), 'p_orange', 1.2, flat=True)
    def star3d(R, d, cxx, zz, rot, m, m2, dens=1.2):
        P = Part([V(0, -d, 0), V(0, d, 0)]); m_ = 10
        for i in range(m_): r = R if i % 2 == 0 else R * .47; a = math.radians(90 + rot + 36 * i); P.v += [V(r * math.cos(a), -.06, r * math.sin(a)), V(r * math.cos(a), .06, r * math.sin(a))]
        for i in range(m_): a, b = 2 + 2 * i, 2 + 2 * ((i + 1) % m_); P.f += [[0, b, a], [1, a + 1, b + 1], [a, b, b + 1, a + 1]]
        P.uv = [[(P.v[i].x + (3 if k % 3 == 1 else 0), P.v[i].z) for i in q] for k, q in enumerate(P.f)]; ln = (P.v[P.f[2][0]] - P.v[P.f[2][1]]).length
        for k in range(m_): P.uv[3 * k + 2] = [(6, k * ln), (6, (k + 1) * ln), (6.12, (k + 1) * ln), (6.12, k * ln)]
        if P.volume() < 0: P.f = [q[::-1] for q in P.f]; P.uv = [q[::-1] for q in P.uv]
        Gt.add(T2(P.mv(cxx, -.05, zz)), m, dens, flat=True)
    star3d(1.12, .34, .05, 4.72, -12, 'e_star', None, 1.3); star3d(.40, .16, -1.32, 4.28, 14, 'p_magenta', None); star3d(.30, .13, 1.40, 4.32, 30, 'p_white', None)
    for x, z in ((-1.32, 3.75), (1.40, 3.7)): Gt.add(T2(tube([(x * .95, 0, z - .12), (x, -.05, z + .4)], .03, 5)), 'steelD', 1)
    Gt.add(T2(dome(.55, .3, .14, 12, 2, 'tt', .2).mv(-.62, .03, zc + 2.38)), 'snow', .9, ang=80)
    # FREERIDE: a jagged peak you walk through -------------------------------------------------------------------------
    cx = L.GATES['gateFreeride']; T3 = lambda P: P.mv(cx, y, 0)
    out = [(1.42, 0), (2.42, 0), (2.18, 1.1), (2.32, 1.55), (1.78, 2.75), (1.92, 3.1), (1.38, 4.05), (.98, 3.72), (.22, 5.2), (-.42, 4.25), (-.72, 4.42), (-1.25, 3.45), (-1.58, 3.62), (-2.05, 2.35), (-1.88, 1.9), (-2.32, .95), (-2.42, 0), (-1.42, 0), (-1.30, 2.2), (-1.02, 2.68), (1.02, 2.68), (1.30, 2.2)]
    f, b = solid2d([out], -.34, .34, .05, True); Gt.add(T3(f + b), 'p_blue', 1, flat=True)
    # facets: darker shadow sides laid on the front and back, white caps with zigzag lower edges
    shade = [[(.22, 5.08), (.02, 4.2), (.38, 3.72), (.10, 3.52), (1.20, 3.52), (.95, 3.62)], [(1.38, 3.95), (1.22, 3.52), (1.62, 3.52)], [(2.25, 1.5), (1.95, .9), (2.05, .1), (2.33, .1), (2.10, 1.08)], [(1.72, 2.7), (1.6, 1.9), (1.9, 1.3), (2.22, 1.56)], [(-1.62, 3.45), (-1.7, 2.75), (-1.25, 2.75), (-1.30, 3.35)], [(-1.95, 1.85), (-1.95, 1.0), (-1.55, .3), (-1.40, 2.0), (-1.6, 2.4)]]
    cap = [[(.22, 5.14), (-.38, 4.22), (-.60, 4.32), (-.72, 4.33), (-.52, 3.92), (-.28, 4.10), (-.05, 3.74), (.18, 4.12), (.45, 3.82), (.60, 4.36)], [(1.37, 3.97), (1.05, 3.70), (1.18, 3.52), (1.36, 3.68), (1.62, 3.52)], [(-1.57, 3.54), (-1.80, 2.92), (-1.60, 3.0), (-1.45, 2.86), (-1.26, 3.10), (-1.28, 3.40)], [(1.88, 3.02), (1.76, 2.74), (2.0, 2.2), (2.05, 2.55)]]
    def lay(c, d, m, dens=1):
        a = sum(c[i - 1][0] * c[i][1] - c[i][0] * c[i - 1][1] for i in range(len(c))); c = c if a > 0 else c[::-1]
        f, b = solid2d([c], -.34 - d, -.33, .012); Gt.add(T3(f + b), m, dens, flat=True); c2 = [(-x, z) for x, z in c][::-1]; f, b = solid2d([c2], -.34 - d, -.33, .012); Gt.add(T3((f + b).x(S180)), m, dens * .8, flat=True)
    for c in shade: lay(c, .03, 'p_navy')
    for c in cap: lay(c, .075, 'p_white')
    f, b = solid2d([[(-1.92, 2.62), (1.98, 2.62), (1.80, 3.42), (-1.74, 3.42)]], -.52, -.33, .025); Gt.add(T3(f + b), 'p_black', 1, flat=True)
    f, b = word('FREERIDE', .54, .09, .016, .11, .12); Gt.add(T3(f.mv(.02, -.61, 2.75)), 'e_blue', 2.2, flat=True); Gt.add(T3(b.mv(.02, -.61, 2.75)), 'p_white', 1, flat=True)
    halo(Gs, [V(cx + x, y - .17, z) for x, z in ((-1.415, .04), (-1.30, 2.2), (-1.02, 2.68), (1.02, 2.68), (1.30, 2.2), (1.415, .04))], .024, 'blue')
    for s in (-1, 1): Gt.add(T3(dome(.62, .55, .3, 11, 3, f'fr{s}', .2).mv(s * 2.05, .2, 0)), 'snow', .9, ang=80); Gt.add(T3(stone(.5, .42, .36, f'fs{s}').mv(s * 2.42, -.42, -.03)), 'rock', .9, ang=45)
    for (x, z, w) in ((1.60, 3.93, .16),): Gt.add(T3(dome(w, .3, .08, 8, 2, x).mv(1.38, 0, 3.98)), 'snow', .9, ang=80)
    # pads: painted steel plates set on the boards, bevelled so nobody trips
    def plate(poly, cx, art, S=2.6):
        f, s = solid2d([poly], 0, .028, .02); M = Matrix.Translation((cx, y, .028)) @ Matrix.Rotation(math.radians(-90), 4, 'X'); f = f.art(lambda q: (q.x / S + .5, q.z / S + .5)); Gt.add(f.x(M), art, 1.3, flat=True); Gt.add(s.x(M), 'steelD', .8, flat=True)
    r = 1.3; plate([(-r + .1, -r), (r - .1, -r), (r, -r + .1), (r, r - .1), (r - .1, r), (-r + .1, r), (-r, r - .1), (-r, -r + .1)], L.GATES['gateRace'], '=pad_race')
    plate([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 12)], 0, '=pad_tricks'); plate([(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in range(0, 360, 60)], L.GATES['gateFreeride'], '=pad_freeride')

def radial(rm, zc, pts, prof):
    """Sweep in the x,z plane round (0, zc): profile (depth along y, radial)."""
    c = V(0, 0, zc); N = len(pts); P = Part(); M = len(prof(0, 0)); per = [0]; q0 = prof(N // 2, .5); L_ = [0]
    for j in range(M): a, b = q0[j], q0[(j + 1) % M]; per.append(per[-1] + math.hypot(a[0] - b[0], a[1] - b[1]))
    for i, p in enumerate(pts):
        if i: L_.append(L_[-1] + (p - pts[i - 1]).length * 1.12)
        d = V(p.x, 0, p.z - zc).normalized(); P.v += [p + V(0, a, 0) + d * b for a, b in prof(i, i / (N - 1))]
    for i in range(N - 1):
        for j in range(M): a, b, c_, d = i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j; P.f.append([a, d, c_, b]); P.uv.append([(L_[i], per[j]), (L_[i + 1], per[j]), (L_[i + 1], per[j + 1]), (L_[i], per[j + 1])])
    P.f += [list(range(M)), [(N - 1) * M + j for j in range(M)][::-1]]; P.uv += [[(50 + a, b) for a, b in prof(0, 0)], [(60 - a, b) for a, b in prof(N - 1, 1)][::-1]]
    if P.volume() < 0: P.f = [f[::-1] for f in P.f]; P.uv = [u[::-1] for u in P.uv]
    return P

def props(D, Gb, Cl):
    R = rnd('tp'); bx_, by = L.BOWL
    # fire bowl on a stone ring, curved log bench
    for i in range(9): a = i * 40; D.add(wedge((bx_, by), .26, .54, a + 1, a + 39, 0, .26 + R.uniform(-.01, .02), .035, 1, .012, f'fb{i}'), 'stone', 1.1, ang=45)
    D.add(lathe([(.12, .22), (.34, .30), (.50, .44), (.545, .56), (.56, .60), (.53, .61), (.50, .55), (.32, .40), (0, .36)], 18).mv(bx_, by), 'iron', 1.2, ang=50)
    for i, a in enumerate((10, 130, 250)): D.add(log(pol((bx_, by), .33, a, .46), pol((bx_, by), .03, a + 20, .72), .045, .04, 6, 2, .01, .1, f'bl{i}'), 'charlog', 1.1, ang=50)
    for k in range(3):
        a = 143.5 + k * 36.5; pts = [pol((bx_, by), 1.975, a - 16.5 + 33 * i / 4, .42) for i in range(5)]; D.add(sweep(pts, [(.21, -.02), (.2, .035), (.15, .05), (-.15, .05), (-.2, .035), (-.21, -.02), (-.13, -.11), (.13, -.11)]), 'wood', 1.1, ang=45)
        for t in (-10, 10): p = pol((bx_, by), 1.975, a + t); D.add(log((p.x, p.y, 0), (p.x, p.y, .34), .12, .11, 7, 1, 0, .05, f'{k}{t}', up=(0, 1, 0), caps=(False, False)), 'bark', .8, ang=60)
    p = pol((bx_, by), 1.98, 148, .465); D.add(cushion(.44, .36, .08, 'bcu', 4, 4, .15, .3).rot('Z', 148).mv(p.x, p.y, .465), 'teddy', 1.1, ang=75)
    # bench by the wall
    for i in range(3): D.add(beam((4.6, -.13 + i * .155, .44), (6.6, -.13 + i * .155, .44), .14, .05, .014, 3, .004, f'bn{i}'), 'wood', 1.1)
    for x in (4.9, 6.3): D.add(beam((x, -.16, .39), (x, .22, .39), .08, .05, .01, 1, 0, 1), 'woodD', 1); [D.add(beam((x, yy, 0), (x, yy, .4), .08, .07, .012, 1, 0, 1, up=(0, 1, 0), caps=(False, False)), 'woodD', 1) for yy in (-.12, .18)]
    D.add(cushion(.42, .42, .16, 'bnc', 5, 5, .1, .9).rot('X', 66).mv(6.25, -.17, .62), 'fabRed', 1.2, ang=75)
    # crates, boombox, helmet
    def crate(x, y, z, w, d, h, a, m='plankR', st=None):
        k = lambda P: P.rot('Z', a).mv(x, y, z); D.add(k(bx(w - .05, d - .05, h - .04).mv(0, 0, .02)), m, 1.1)
        for sx in (-1, 1):
            for sy in (-1, 1): D.add(k(bx(.07, .07, h).mv(sx * (w / 2 - .03), sy * (d / 2 - .03), 0)), 'wood', 1)
        for zz in (.05, h - .05):
            for s in (-1, 1): D.add(k(bx(w - .13, .035, .09).mv(0, s * (d / 2 - .015), zz - .045)), 'wood', 1); D.add(k(bx(.035, d - .13, .09).mv(s * (w / 2 - .015), 0, zz - .045)), 'wood', 1)
        if st:
            f, b = solid2d([[(math.cos(math.radians(90 + i * 36)) * (.15 if i % 2 == 0 else .068), .5 * h + math.sin(math.radians(90 + i * 36)) * (.15 if i % 2 == 0 else .068)) for i in range(10)]], 0, .012, 0); D.add(k(f.mv(0, -d / 2 + .013, 0)).x(Matrix.Identity(4)), st, 1.4, flat=True)
    crate(-3.4, -.55, 0, .92, .62, .52, 8); crate(-3.32, -.58, .52, .62, .5, .42, -9, 'plankD'); boombox(D, (-3.32, -.56, .945), 172)
    crate(8.62, -.42, 0, .8, .7, .55, -6); crate(8.8, -.45, .55, .55, .5, .38, 12, 'plankD'); D.add(dome(.3, .27, .1, 10, 2, 'crs', .12, .3).mv(8.8, -.45, .925), 'snow', 1, ang=80)
    # shovels and brooms leaning at the wall, skis stuck in the drift
    for i, (x, m) in enumerate(((3.05, 'p_red'), (3.45, 'p_blue'))):
        k = lambda P: P.rot('X', 9 + i).rot('Y', (-3, 4)[i]).mv(x, -.80, .0); D.add(k(tube([(0, 0, .30), (0, 0, 1.36)], .017, 6)), 'wood', 1.2); D.add(k(tube([(-.07, 0, 1.37), (.07, 0, 1.37)], .018, 6)), 'p_black', 1.2)
        D.add(k(sheet(lambda u, v: ((u - .5) * (.36 - .06 * v), -.055 * (1 - (2 * u - 1) ** 2) * (.4 + v) + .02, .02 + .42 * v), 4, 3, .012)), m, 1.3, ang=60)
    # wooden sled leaning beside the shovels
    k = lambda P: P.rot('X', 76).mv(7.55, -.62, .06)
    for s in (-1, 1):
        D.add(k(sweep(smooth_path([(s * .2, -.02, .0), (s * .2, .5, .0), (s * .2, .92, .02), (s * .2, 1.12, .12), (s * .2, 1.1, .26)], 9), chamf(.035, .045, .008), up=(0, 0, 1))), 'wood', 1.2)
        for yy in (.15, .5, .85): D.add(k(beam((s * .2, yy, .02), (s * .2, yy, .19), .035, .03, .0, 1, 0, 1, up=(0, 1, 0), caps=(False, False))), 'woodD', 1)
    for i in range(5): D.add(k(beam(((i - 2) * .095, .02, .2), ((i - 2) * .095, 1.02, .2), .08, .02, .006, 1, 0, 1)), 'p_red' if i % 2 == 0 else 'wood', 1.2)
    for i, (x, y, r1, r2, m, kind) in enumerate(((-10.75, 8.8, 4, 3, '=ski0', 1), (-10.60, 8.86, 2, -5, '=ski0', 1), (-11.05, 9.5, -6, 4, '=board1', 0), (10.75, 9.0, 5, -4, '=ski2', 1), (10.62, 9.08, 3, 5, '=ski2', 1), (11.0, 9.75, -5, -3, '=board3', 0), (-10.8, 10.2, 3, -3, '=board0', 0))):
        h = 1.72 if kind else 1.5; P = board(h, .098 if kind else .28, .02, bool(kind), True).rot('X', 90).rot('Z', 180 if i % 2 else 0).rot('X', r1).rot('Y', r2); D.add(P.mv(x, y, L.snow_y(x, y) + h / 2 - .22), m, 1.5, ang=50); D.add(dome(.22, .2, .1, 9, 2, f'sk{i}', .15, .1).mv(x, y, L.snow_y(x, y) - .02), 'snow', .9, ang=80)
    # snowman with goggles, beanie and scarf
    sx, sy = -13.0, 7.2; g = L.snow_y(sx, sy); 
    for r_, z, s in ((.52, .36, 1), (.38, .98, 2), (.27, 1.44, 3)): D.add(lathe([(0, -r_)] + [(r_ * math.cos(math.radians(a)), r_ * math.sin(math.radians(a)) * .92) for a in range(-60, 90, 30)] + [(0, r_ * .92)], 10, .03, s).mv(sx, sy, g + z), 'snow', .8, ang=85)
    kk = lambda P: P.rot('Z', 65).mv(sx, sy, g); D.add(kk(lathe([(.275, 1.42), (.31, 1.43), (.31, 1.53), (.27, 1.54)], 8, arc=(215, 325))), 'g_amber', 1.4); D.add(kk(lathe([(.275, 1.45), (.283, 1.45), (.283, 1.51), (.27, 1.515)], 14)), 'p_black', 1); D.add(kk(lathe([(.265, 1.56), (.29, 1.57), (.285, 1.64), (.24, 1.74), (.13, 1.83), (0, 1.86)], 12, .02)), 'fabMag', 1.1, ang=70); D.add(kk(stone(.13, .13, .12, 'pom').mv(0, 0, 1.84)), 'teddy', 1, ang=80)
    D.add(kk(lathe([(.22, 1.18), (.31, 1.17), (.33, 1.23), (.29, 1.29), (.2, 1.28)], 14, .03, 5)), 'fabRed', 1.1, ang=70); D.add(kk(sheet(lambda u, v: (.13 + .14 * u + .03 * v, -.33 - .07 * v + .02 * math.sin(u * 6), 1.22 - .42 * v), 2, 3, .02)), 'fabRed', 1.1, ang=70); D.add(kk(lathe([(0, 0), (.035, 0), (0, .24)][0:3], 6).rot('X', 95).mv(0, -.25, 1.38)), 'p_orange', 1.3)
    for s in (-1, 1): D.add(kk(tube([(s * .33, 0, 1.05), (s * .62, -.05, 1.25), (s * .82, -.12, 1.52)], lambda t: .022 * (1 - .5 * t), 5)), 'bark', 1); D.add(kk(tube([(s * .66, -.06, 1.30), (s * .80, -.02, 1.32)], .009, 4)), 'bark', 1)
    # flag poles with cloth (vertex red: 0 at the pole, 1 at the free edge)
    for x, y, h, w, fh in ((-10.35, 11.35, 5.6, 1.9, 1.15), (10.35, 11.35, 5.6, 1.9, 1.15), (11.2, 20.6, 3.4, 1.2, .72), (-11.2, 20.6, 3.4, 1.2, .72)):
        z0 = L.snow_y(x, y) - .3 if abs(x) > 10 else 0; D.add(tube([(x, y, z0), (x, y, z0 + h + .3)], lambda t: .055 - .02 * t, 7, up=(0, 1, 0)), 'p_white', .5); top = z0 + h + .3; D.add(lathe([(0, -.02), (.05, 0), (.065, .05), (.05, .1), (0, .12)], 8).mv(x, y, top), 'gold', 1)
        if abs(x) > 10: D.add(dome(.4, .36, .2, 10, 2, f'fp{x}{y}', .15).mv(x, y, L.snow_y(x, y) - .02), 'snow', .8, ang=80)
        f = lambda u, v: (x + .05 + w * u, y + .09 * math.sin(u * 6.5 + v * .7) * u ** .6 - .22 * u * u, top - .12 - fh + fh * v - .10 * u * u); A = sheet(f, 8, 2); B_ = sheet(f, 8, 2, flip=True)
        for q in (A, B_): q.art(lambda p: ((p.x - x - .05) / w, 0)); 
        q = A + B_; q.src = [[((i % 27) // 3 / 8, (i % 27) % 3 / 2) for i in fc] for fc in q.f]; Cl.add(q, 'Cloth_Flags', 1, tint=0)

def cablecar(Cc):
    gx, gy = 12.35, L.CABLE[1]; mx, my = 11.4, -.1; g = L.snow_y(mx, my)
    # concrete foot, lattice-free tapered steel mast with a curved arm, bull wheel, cables
    Cc.add(beam((mx, my, g - .5), (mx, my, .35), 1.3, 1.1, .1, 2, .02, 'cf', up=(0, 1, 0)), 'concrete', .8); Cc.add(rbox(.95, .8, .08, .02).mv(mx, my, .34), 'steelD', .9)
    for a in (-1, 1):
        for b in (-1, 1): Cc.add(lathe([(.045, 0), (.045, .05), (.02, .06), (.02, .1), (0, .1)], 6).mv(mx + a * .38, my + b * .31, .42), 'steel', 1)
    path = smooth_path([(mx, my, .4), (mx + .02, my - .02, 2.4), (mx + .15, my + .05, 4.2), (gx - .12, my + .75, 5.25), (gx, gy - .2, 5.45), (gx, gy + 1.5, 5.4)], 13)
    Cc.add(sweep(path, lambda i, t: chamf(.52 - .26 * t, .58 - .26 * t, .07), up=(0, 1, .2)), 'p_magenta', 1, ang=35)
    Cc.add(dome(.2, .9, .14, 12, 2, 'arm', .1, .3).mv(gx, gy + .55, 5.56), 'snow', .8, ang=80)
    zc = 4.62; Cc.add(lathe([(0, -.05), (.52, -.03), (.60, -.07), (.70, -.07), (.645, -.02), (.645, .02), (.70, .07), (.60, .07), (.52, .03), (0, .05)], 18).mv(gx, gy + .55, zc + .1), 'p_yellow', 1, ang=35); Cc.add(tube([(gx, gy + .55, zc + .1), (gx, gy + .55, 5.35)], .08, 8, up=(0, 1, 0)), 'steelD', 1)
    for s, y0 in ((-1, .55 - .68), (1, .55 + .68)):
        a, b = V(gx - .1, gy + y0, zc + .1), V(78, gy + y0 - 16, -34); pts = [a.lerp(b, t) - V(0, 0, 9 * t * (1 - t)) for t in (0, .02, .1, .3, .6, 1)]; Cc.add(tube(pts, .028, 4), 'steelD', .25)
    # gondola: rounded cabin, window band, door seams, hanger with grip, ski rack
    cc = lambda P: P.mv(gx, gy, 0)
    def rr(w, d, r, n=3):
        o = []
        for (sx, sy, a0) in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
            for k in range(n + 1): a = math.radians(a0 + 90 * k / n); o.append((sx * (w / 2 - r) + r * math.cos(a), sy * (d / 2 - r) + r * math.sin(a)))
        return o
    prof = [(.04, .66, .72), (.10, .84, .86), (.42, .98, .97), (.95, 1.02, 1.0), (1.02, 1.02, 1.0), (1.86, .95, .94), (1.93, .93, .92), (2.12, .80, .82), (2.20, .60, .62)]; W, Dp = 1.9, 1.86
    def shell(rows, m, off=0, dens=1.0, cap=False, ang=40):
        P = Part(); per = None; hh = 0; base = rr(W, Dp, .42)
        n = len(base); per = [0]
        for j in range(n): per.append(per[-1] + math.dist(base[j], base[(j + 1) % n]))
        zz = [0]
        for k, (z, a, b) in enumerate(rows):
            P.v += [V(x * a + math.copysign(off, x), y * b + math.copysign(off, y), z) for x, y in base]
            if k: zz.append(zz[-1] + math.hypot(z - rows[k - 1][0], (a - rows[k - 1][1]) * W / 2))
        for k in range(len(rows) - 1):
            for j in range(n): a, b = k * n + j, k * n + (j + 1) % n; P.f.append([a, b, b + n, a + n]); P.uv.append([(per[j], zz[k]), (per[j + 1], zz[k]), (per[j + 1], zz[k + 1]), (per[j], zz[k + 1])])
        if cap:
            P.f += [list(range(n))[::-1], [(len(rows) - 1) * n + j for j in range(n)]]; P.uv += [[(P.v[i].x + 20, -P.v[i].y) for i in P.f[-2]], [(P.v[i].x + 30, P.v[i].y) for i in P.f[-1]]]
        Cc.add(cc(P), m, dens, ang=ang)
    shell(prof[:5], 'p_magenta', 0, 1.1); shell(prof[4:6], 'window', 0, 1.1); shell(prof[5:], 'p_white', 0, 1); P = Part([V(x * .66, y * .72, .04) for x, y in rr(W, Dp, .42)]); P.f = [list(range(len(P.v)))[::-1]]; P.uv = [[(P.v[i].x, P.v[i].y) for i in P.f[0]]]; Cc.add(cc(P), 'steelD', .4); P = Part([V(x * .60, y * .62, 2.20) for x, y in rr(W, Dp, .42)]); P.f = [list(range(len(P.v)))]; P.uv = [[(P.v[i].x, P.v[i].y) for i in P.f[0]]]; Cc.add(cc(P), 'p_white', .7)
    q0 = lambda z: next(a[1] + (b[1] - a[1]) * (z - a[0]) / (b[0] - a[0]) for a, b in zip(prof, prof[1:]) if a[0] <= z <= b[0]) * W / 2
    for s in (-1, 1):       # window posts and door frame proud of the skin
        for yy in (-.50, 0, .50): Cc.add(cc(sweep([(s * (q0(z) + .004), yy, z) for z in (.14, .42, .95, 1.93)], chamf(.05, .03, .008), up=(s, 0, 0))), 'p_white' if yy else 'p_black', 1.1)
        Cc.add(cc(beam((s * (q0(1.0) + .012), -.52, 1.0), (s * (q0(1.0) + .012), .52, 1.0), .03, .06, .008, 1, 0, 1)), 'p_white', 1.1)
    shell([(.60, .995, .985), (.70, 1.0, .99)], 'p_yellow', .008, 1); 
    Cc.add(cc(tube([(-.99, -.16, 1.18), (-1.03, -.16, 1.22), (-1.02, -.16, 1.5), (-.98, -.16, 1.54)], .014, 5)), 'steel', 1); Cc.add(cc(tube([(-.99, .16, 1.18), (-1.03, .16, 1.22), (-1.02, .16, 1.5), (-.98, .16, 1.54)], .014, 5)), 'steel', 1)
    Cc.add(cc(sweep(smooth_path([(0, .0, 2.16), (0, .0, 2.5), (-.0, -.10, 3.2), (0, -.13, 4.2), (0, -.13, 4.72)], 7), chamf(.11, .09, .02), up=(1, 0, 0))), 'steelD', 1); Cc.add(cc(rbox(.16, .5, .2, .03).mv(0, -.13, 4.62)), 'p_yellow', 1); Cc.add(cc(rbox(.6, .5, .08, .02).mv(0, 0, 2.18)), 'steelD', 1); Cc.add(cc(dome(.52, .46, .13, 12, 2, 'gr', .1, .3).mv(.05, .05, 2.23)), 'snow', .9, ang=80)
    for i in range(3): Cc.add(cc(board(1.5, .09 if i else .27, .02, bool(i), True).rot('X', 90).rot('Z', 90).mv(1.06, -.55 + i * .5, 1.02)), '=board2' if i == 0 else '=ski1', 1, ang=50)
    Cc.add(cc(tube([(1.0, -.75, .55), (1.09, -.75, .55), (1.09, .75, .55), (1.0, .75, .55)], .02, 5)), 'steel', .8)

def summit(Sn):
    """Snow cap as one sheet round the hut; contour rings of the cap's distance measure."""
    n = 58; rings = [10.4, 11.8, 13.4, 15.4, 17.6, 19.6, 21.3, 22.7, 24, 25.8, 28.6, 33]
    angs = [2 * math.pi * (i + .5) / n for i in range(n)]
    for t in (math.atan2(24, 10), math.pi - math.atan2(24, 10)): angs[min(range(n), key=lambda i: abs(angs[i] - t))] = t
    P = Part(); Q = []; idx = {}
    def pt(a, R):
        dx, dz = math.cos(a), math.sin(a); lo, hi = 0, 80
        for _ in range(40):
            m = (lo + hi) / 2
            if L.r_eff(dx * m, -2 + dz * m) < R: lo = m
            else: hi = m
        x, z = dx * lo, -2 + dz * lo; return (x, 22.0 if z > 21.98 else z)
    def h(x, z):
        y = L.snow_y(x, z); d = max(abs(x) - 10.1, z - 11.05, -15.2 - z, 0) if z > -1.3 else max(abs(x) - 9.5, -15.2 - z, 0)
        y += .32 * math.exp(-(d / .9) ** 2) * (1 if z < -1.4 else .14 if z < 10.9 else 0) + (0 if z > 21.5 else .05 * nz((x, z, 0), .9, 3) * L.sstep(9.5, 12, abs(x) + max(0, -z - 8)))
        out = max(0, L.r_eff(x, z) - 23); return y - (.35 * out * (.5 + nz((x, z, 5), .25, 8)) if out and z < 20 else 0)
    # ring 0 hugs the hut and deck outline, tucked underneath
    def hug(a, k):
        if math.sin(a) > .5: k = k + (.35 * nz((math.cos(a) * 9, 0, 1), 1.0, 5) if k > 0 else 0)
        dx, dz = math.cos(a), math.sin(a); t = 0
        while True:
            x, z = dx * t, -2 + dz * t; w = 10.0 if z > -1.2 else 9.35
            if abs(x) > w - k or z > 10.95 - k or z < -14.95 + k: return x, z
            t += .02
    rows = [[hug(a, .25) for a in angs], [hug(a, -.35) for a in angs]] + [[pt(a, R) for a in angs] for R in rings]
    # keep rings outside the outline monotonic
    for i in range(n):
        base = math.hypot(rows[1][i][0], rows[1][i][1] + 2); R1 = math.hypot(rows[-1][i][0], rows[-1][i][1] + 2); last = base
        for k in range(2, len(rows)):
            x, z = rows[k][i]; r = math.hypot(x, z + 2); left = len(rows) - 1 - k
            if r < last + .5: r = min(last + max(.5, (22 - last) / 9 if last < 20 else .5), R1); x, z = math.cos(angs[i]) * r, -2 + math.sin(angs[i]) * r; z = min(z, 22.0); rows[k][i] = (x, z)
            last = max(last, math.hypot(*[rows[k][i][0], rows[k][i][1] + 2]))
    uvr = lambda r: r if r < 23 else 23 + (r - 23) * .62
    for k, row in enumerate(rows):
        for i, (x, z) in enumerate(row): P.v.append(V(x, z, h(x, z) + (.058 * math.exp(-((z - 11.2) / .7) ** 2) if abs(x) < 10.2 and z > 10.9 else 0) if k else (-.30 if z < 10.2 else -.012)))
    def uv(i): p = P.v[i]; r = math.hypot(p.x, p.y + 2); q = uvr(r) / r; return (p.x * q, (p.y + 2) * q)
    for k in range(len(rows) - 1):
        for i in range(n):
            f = [k * n + i, (k + 1) * n + i, (k + 1) * n + (i + 1) % n, k * n + (i + 1) % n]
            if all(abs(P.v[j].y - 22) < 1e-4 for j in f[1:3]) and all(abs(P.v[j].y - 22) < 1e-4 for j in (f[0], f[3])): continue
            P.f.append(f); P.uv.append([uv(j) for j in f])
    # tucked lip under the straight front edge
    e = sorted({(round(p.x, 4), round(p.z, 4)) for p in P.v if abs(p.y - 22) < 1e-4 and p.z > -7}); 
    for a, b in zip(e, e[1:]):
        k = len(P.v); P.v += [V(a[0], 22, a[1]), V(b[0], 22, b[1]), V(b[0], 21.8, b[1] - 1.1), V(a[0], 21.8, a[1] - 1.1)]; P.f.append([k + 1, k, k + 3, k + 2]); P.uv.append([(b[0], 27.0), (a[0], 27.0), (a[0], 27.5), (b[0], 27.5)])
    Sn.add(P, 'snowCap', 1, ang=80); return P

def fence(F):
    pts = L.fence_path(); prev = None
    for i, (x, y) in enumerate(pts):
        z = L.snow_y(x, y); F.add(tube([(x, y, z - .35), (x, y, z + 1.12)], .035, 4, (False, True), up=(0, 1, 0)), 'p_orange', .6); F.add(lathe([(.05, 1.0), (.05, 1.12), (0, 1.17)], 5).mv(x, y, z), 'p_white', .7)
        if prev:
            for hh in (.55, .98): a, b = V(prev[0], prev[1], prev[2] + hh), V(x, y, z + hh); F.add(tube([a, a.lerp(b, .5) - V(0, 0, .09), b] if hh > .6 else [a, b], .013, 3, (False, False)), 'rope', .35)
        prev = (x, y, z)

def tree(F, x, y, h, seed, g=None):
    R = rnd(seed); z = (L.snow_y(x, y) if g is None else g) - .25; P = None; F.add(tube([(x, y, z - .3), (x, y, z + h * .3)], .09 * h / 4, 5, (False, False), up=(0, 1, 0)), 'bark', .4)
    tiers = 4; lean = V(R.uniform(-.05, .05), R.uniform(-.05, .05), 0)
    for t in range(tiers):
        u = t / (tiers - 1); zb = z + h * (.10 + .68 * u); r = h * .27 * (1 - u * .78); ht = h * (.36 - .08 * u); n = 8; P = Part([V(0, 0, ht)]); o = R.uniform(0, 40)
        for k, (rr, zz) in enumerate(((.45, .52), (1.0, .02), (.55, .0))):
            for j in range(n): a = 2 * math.pi * (j + .5 * t) / n; q = 1 + .30 * nz((math.cos(a), math.sin(a), t), 1.7, o) + (.10 if j % 2 else -.10) * (k in (1, 2)); P.v.append(V(r * rr * q * math.cos(a), r * rr * q * math.sin(a), ht * zz * (1 + .0 * j) - (r * .22 if k in (1, 2) and j % 2 else 0)))
        for j in range(n): P.f.append([0, 1 + j, 1 + (j + 1) % n])
        for k in range(2):
            for j in range(n): a, b = 1 + k * n + j, 1 + k * n + (j + 1) % n; P.f.append([a, a + n, b + n, b])
        P.boxuv(); P.uv = [[(p.x * 1.0 + (0 if len(f) == 3 or i < 17 else 0), p.y * 1.0) for i in f for p in (P.v[i],)] if k < 2 * n else [(P.v[i].x * .6 + 50, -P.v[i].y * .6) for i in f] for k, f in enumerate(P.f)]
        F.add(P.mv(x + lean.x * t * h * .3, y + lean.y * t * h * .3, zb), 'fir', .8, ang=70)
def outcrop(F):
    R = rnd('oc')
    for i, (a, re, s) in enumerate(((150, 22.8, 1.5), (163, 24.5, 2.2), (200, 23.5, 1.8), (232, 24, 2.4), (262, 22.8, 1.6), (300, 24, 2.3), (338, 23.3, 1.7), (12, 24.2, 2.2))):
        dx, dz = math.cos(math.radians(a)), math.sin(math.radians(a)); r = 5
        while L.r_eff(r * dx, -2 + r * dz) < re: r += .05
        for k in range(2): w = s * (1, .6)[k]; x, y = r * dx + k * R.uniform(-1, 1) * s, -2 + r * dz + k * R.uniform(.6, 1) * s * (1 if k else 0); F.add(stone(w * 1.2, w, w * 1.05, f'o{i}{k}', .3, 3 + (k == 0), 8).rot('Z', R.uniform(0, 360)).mv(x, y, L.snow_y(x, y) - w * .45), 'rocksnow', .5, ang=40)
def flank_trees(F):
    for i, (x, y, h) in enumerate(((-17.0, -9.5, 4.6), (-15.2, -13.2, 3.4), (-18.6, -5.2, 3.0), (15.6, -11.5, 4.4), (18.2, -7.0, 3.2), (-17.2, 5.6, 3.6), (17.6, 7.2, 3.9), (-9.5, -20.0, 4.0), (8.0, -20.6, 3.3))): tree(F, x, y, h, f'fir{i}')
