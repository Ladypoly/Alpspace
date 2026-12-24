"""Interior furniture and props."""
import math
import hub_layout as L
from hub_lib import *
from hub_shell import ry, TRUSS
def pol(c, r, a, z=0): return V(c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)), z)
def wedge(c, r0, r1, a0, a1, z0, z1, ch=.02, n=2, wob=.006, seed=0):
    """An arc-shaped block (flagstone, sofa plank)."""
    rm = (r0 + r1) / 2; R = rnd(seed); pts = [pol(c, rm, a0 + (a1 - a0) * i / n, (z0 + z1) / 2) for i in range(n + 1)]; w, h = r1 - r0, z1 - z0
    q = {i: [(x + R.uniform(-wob, wob), y + R.uniform(-wob, wob)) for x, y in chamf(w, h, ch)] for i in range(n + 1)}
    return sweep(pts, lambda i, t: q[i])
def mug(h=.1, r=.045, n=7):
    P = lathe([(r * .86, 0), (r, .012), (r, h), (r * .86, h), (r * .82, h * .25), (0, h * .22)], n); H = tube(smooth_path([(r * .95, 0, h * .8), (r * 1.75, 0, h * .72), (r * 1.7, 0, h * .32), (r * .95, 0, h * .2)], 4), .009, 3, (False, False), up=(0, 1, 0)); return P + H
def mug_lo(h=.1, r=.045): return lathe([(r, 0), (r, h), (r * .84, h), (0, h * .72)], 7) + tube([(r * .95, 0, h * .85), (r * 1.75, 0, h * .72), (r * 1.7, 0, h * .3), (r * .95, 0, h * .18)], .009, 3, (False, False), up=(0, 1, 0))
def bottle(h=.3, r=.04, n=7, neck=.35): return lathe([(r, 0), (r, h * (1 - neck) - .03), (r * .38, h * (1 - neck) + .03), (r * .36, h), (0, h)], n)
def handle(p0, p1, r=.012): return tube([p0, p1], r, 5)

def lounge(G):
    c = L.FIRE; R = rnd('lounge')
    G.add(lathe([(.98, 0), (.98, .43)], 20).mv(*c), 'mortar', .8)
    for r_, (z, h) in enumerate(((.0, .22), (.215, .21))):
        n = 13; a0 = R.uniform(0, 20) + r_ * 14
        for i in range(n):
            a = a0 + 360 * i / n; w = 2 * .99 * math.sin(math.pi / n) * R.uniform(.94, 1.06); G.add(faceblock(w * 1.02, h * 1.05, R.uniform(.09, .13), f'h{r_}{i}').rot('Z', a + 90).mv(*pol(c, .98, a).xy, z + h / 2), 'stone', 1.25, ang=50)
    n = 11
    for i in range(n): a = 360 / n * i + 4; G.add(wedge(c, .64, 1.13 + R.uniform(-.02, .03), a + .5, a + 360 / n - .5, .425, .505 + R.uniform(0, .012), .022, 1, .007, f'cap{i}'), 'stone', 1.35, ang=45)
    G.add(lathe([(.66, .5), (.62, .34), (.4, .29), (0, .28)], 14).mv(*c), 'ash', 1.0, ang=70)
    for i, (a, tl) in enumerate(((20, 32), (95, 30), (170, 34), (245, 30), (310, 33))):
        p = pol(c, .40, a, .33); q = pol(c, .04, a + 30, .70 + .02 * i); G.add(log(p, q, .055, .045, 7, 2, .015, .1, f'fl{i}'), 'charlog', 1.2, ang=50)
    G.add(log(pol(c, .42, 60, .36), pol(c, .4, 215, .37), .06, .055, 7, 3, .02, .1, 'fl9'), 'charlog', 1.2, ang=50)
    # hanging hood: double wall, rolled rim, flue through the roof, three rods to the truss
    zt = ry(c[0]) + .1
    G.add(lathe([(.30, 3.02), (.90, 2.10), (.93, 1.98), (.99, 1.96), (1.0, 2.02), (.97, 2.12), (.36, 3.08), (.31, 3.16), (.31, 3.22), (.35, 3.24), (.35, 3.30), (.31, 3.32), (.305, zt)], 24).mv(*c), 'copper', .85, ang=40)
    G.add(lathe([(0, 3.0), (.32, 2.98)], 14).mv(*c), 'iron', .3)
    G.add(lathe([(.46, zt - .30), (.44, zt - .26), (.305, zt - .24)], 14).mv(*c), 'iron', .6)
    for a in (75, 195, 315): p = pol(c, .82, a, 2.32); G.add(tube([p, pol(c, .72, a, ry(pol(c, .72, a).x) - .02)], .014, 4, (False, False)), 'iron', .5); G.add(lathe([(.035, -.02), (.035, .05), (.0, .07)], 6).mv(*p), 'iron', 1)
    # curved bench sofa
    S = L.SOFA; a0, a1, r0, r1 = S['a0'], S['a1'], S['r0'], S['r1']; n = 7; da = (a1 - a0) / n
    arcp = lambda r, z, k=8, e=0: [pol(c, r, a0 - e + (a1 - a0 + 2 * e) * i / k, z) for i in range(k + 1)]
    G.add(sweep(arcp((r0 + r1) / 2, .13), chamf(r1 - r0 - .1, .22, .02)), 'woodD', .9)
    G.add(sweep(arcp(r0 + .05, .235, 8, .4), chamf(.07, .11, .015)), 'wood', 1.2)
    G.add(sweep(arcp(r1 - .05, .50, 8, .4), chamf(.08, .72, .025)), 'wood', .9)
    G.add(sweep(arcp(r1 - .04, .90, 8, .8), chamf(.16, .06, .02)), 'wood', 1.2)
    for e, a in ((-1, a0 - .3), (1, a1 + .3)):   # end arms
        G.add(beam(pol(c, r0 + .02, a, .29), pol(c, r1, a, .29), .1, .58, .025, 3, .005, f'arm{e}'), 'wood', 1.1); G.add(beam(pol(c, r0 - .04, a, .6), pol(c, r1 + .02, a, .6), .17, .06, .02, 3, .005, f'armt{e}'), 'wood', 1.2)
    soft = Part()
    for i in range(n):
        am = a0 + da * (i + .5); wm = 2 * 2.86 * math.sin(math.radians(da / 2)); sag = R.uniform(.12, .3)
        q = cushion(wm * 1.02, .82, .24, f'sc{i}', 6, 4, sag, .2)
        def warp(p, am=am, k=1): r = 2.86 - p.y; return pol(c, r, am + math.degrees(p.x / 2.86), p.z + .225)
        q = q.fn(warp); soft = soft + q; G.add(q, 'fabMag' if i in (1, 4) else 'fabBlue', 1.0, ang=75)
        q = cushion(wm * .98, .52, .2, f'bc{i}', 4, 3, .1, .5).rot('X', 74 + R.uniform(-3, 3)).fn(lambda p, am=am: pol(c, 3.12 + p.y, am + math.degrees(-p.x / 3.0), p.z + .69)); q.f = [f[::-1] for f in q.f] if q.volume() < 0 else q.f
        soft = soft + q; G.add(q, 'fabBlue' if i in (1, 4) else 'fabGrey', .95, ang=75)
    from mathutils.bvhtree import BVHTree
    tree = BVHTree.FromPolygons([tuple(p) for p in soft.v], soft.f)
    for i, (a, m, s) in enumerate(((127, 'fabRed', .44), (158, 'teddy', .42), (196, 'fabYel', .42), (231, 'fabRed', .46), (252, 'fabMag', .4))):
        q = cushion(s, s, .2, f'tp{i}', 5, 5, .1, 1).rot('Z', R.uniform(-22, 22)).rot('X', 64).rot('Z', a - 90 + R.uniform(-10, 10)); hit = lambda r, z: bool(tree.overlap(BVHTree.FromPolygons([tuple(p + pol(c, r, a, z)) for p in q.v], q.f))); r, z = 2.45, .82
        while r < 3.2 and not hit(r + .01, z): r += .01
        while z > .5 and not hit(r - .015, z - .01): z -= .01
        G.add(q.mv(*pol(c, r + .012, a, z - .02)), m, 1.1, ang=75)
    # sheepskin over the back, plaid folded over the arm
    def throw(a, wd, seed, z0=.455, top=.955):
        o = rnd(seed).uniform(0, 30); path = [(2.36, .33), (2.47, .475), (2.7, .50), (2.92, .52), (3.02, .70), (3.13, .93), (3.27, .985), (3.42, .93), (3.45, .72)]
        def f(u, v):
            i = v * (len(path) - 1); k = min(int(i), len(path) - 2); t = i - k; r = path[k][0] * (1 - t) + path[k + 1][0] * t; z = path[k][1] * (1 - t) + path[k + 1][1] * t
            e = 1 - .16 * (2 * v - 1) ** 2 + .10 * nz((v * 3, o, 0), 1.3); s = (u - .5) * wd * e; return pol(c, r + .012 * nz((u * 4, v * 6, o), 1), a + math.degrees(s / 2.9), z + .02 + .016 * nz((u * 5, v * 5, o + 4), 1))
        def g(u, v):   # lie on the upholstery: pushed out of the back cushions towards the fire, lifted off the seat
            p = f(u, v); d = V(p.x - c[0], p.y - c[1], 0); r = d.length; d.normalize(); h = tree.ray_cast(V(c[0], c[1], p.z) + d * 1.9, d)[0]
            if h and p.z > .56 and r < 3.2: r = min(r, (h - V(c[0], c[1], p.z)).length - .045)
            p = V(c[0] + d.x * r, c[1] + d.y * r, p.z); h = tree.ray_cast(V(p.x, p.y, p.z + .3), V(0, 0, -1))[0]
            if h and p.z < .62: p.z = max(p.z, h.z + .045)
            return p
        q = sheet(g, 4, 10, .025); return q if q.volume() > 0 else sheet(g, 4, 10, .025, flip=True)
    G.add(throw(178, .72, 's1'), 'teddy', 1.1, ang=80); G.add(throw(215, .6, 's2'), 'plaid', 1.1, ang=80); 
    # sheepskin on the floor in front of the fire
    def hide(n=32):   # head, four legs, tail
        P = Part([V(0, 0, .045)]); r0 = lambda a: .46 + .20 * abs(math.cos(math.radians(a))) ** 2 + sum(k * math.exp(-(((a - b + 180) % 360 - 180) / w) ** 2) for b, k, w in ((38, .30, 13), (142, .30, 13), (218, .30, 13), (322, .30, 13), (0, .20, 15), (180, .12, 8))) + .03 * nz((math.cos(math.radians(a)) * 3, math.sin(math.radians(a)) * 3, 0), 1.5, 3)
        for k, z in ((.5, .042), (.9, .032), (1.0, .004)): P.v += [V(math.cos(t) * r0(a) * k, math.sin(t) * r0(a) * k * .9, z + (.008 * nz((i * .9, k * 5, 0)) if k < 1 else 0)) for i, a, t in ((i, i * 360 / n, math.radians(i * 360 / n)) for i in range(n))]
        P.f = [[0, 1 + j, 1 + (j + 1) % n] for j in range(n)] + [[1 + k * n + j, 1 + (k + 1) * n + j, 1 + (k + 1) * n + (j + 1) % n, 1 + k * n + (j + 1) % n] for k in range(2) for j in range(n)]; P.uv = [[(P.v[i].x, P.v[i].y) for i in f] for f in P.f]; return P
    G.add(hide().rot('Z', 24).mv(-3.35, -11.2, 0), 'teddy', 1.0, ang=80)
    # side table: a slice of trunk with mugs and a stack of magazines
    p = pol(c, 2.05, 104); G.add(log((p.x, p.y, 0), (p.x + .01, p.y, .44), .2, .19, 9, 2, 0, .05, 'stump', up=(0, 1, 0)), 'bark', 1, ang=50); G.add(lathe([(.25, .43), (.26, .445), (.26, .475), (.245, .485), (0, .485)], 12, .03, 2).mv(p.x, p.y), 'wood', 1.2)
    G.add(mug().mv(p.x + .1, p.y + .05, .485), 'en_red', 1.3); G.add(mug().rot('Z', 130).mv(p.x - .09, p.y - .06, .485), 'en_white', 1.3)
    # firewood stacked against the left wall
    r = rnd('wood'); y = -7.75
    for row, k in enumerate((8, 7, 6)):
        for i in range(k):
            yy = -8.55 + row * .088 + i * .176; G.add(log((-8.94, yy, .087 + row * .152), (-8.5 + r.uniform(-.03, .04), yy + r.uniform(-.01, .01), .087 + row * .152), .086, .086, 6, 1, 0, .08, r.random(), caps=(False, True)), 'bark', 1.0, ang=50)
    for yy in (-8.68, -7.22): G.add(beam((-8.72, yy, 0), (-8.72, yy, .62), .07, .4, .015, 1, 0, 1, up=(0, 1, 0)), 'iron', .6)

def bar(G):
    R = rnd('bar'); x0, x1, y0, y1 = 5.68, 6.32, -13.6, -8.6
    G.add(bx(.56, 4.9, .84).mv(6.02, -11.1, .04), 'plankR', 1.0); G.add(bx(.5, 4.8, .06).mv(6.04, -11.1, 0), 'woodD', .4)
    for y in (-13.45, -11.9, -10.3, -8.72): G.add(beam((5.72, y, 0), (5.72, y, .89), .12, .14, .02, 2, .004, f'bp{y}', up=(0, 1, 0)), 'beam', 1)
    G.add(beam((5.97, y0 - .08, .915), (5.97, y1 + .1, .915), .82, .07, .02, 9, .016, 'top'), 'wood', 1.6)
    G.add(beam((6.36, -13.38, .915), (8.5, -13.38, .915), .55, .068, .02, 4, .008, 'top2', caps=(False, True)), 'wood', 1.2); G.add(bx(2.1, .46, .84).mv(7.42, -13.38, .04), 'plankR', .8)
    G.add(tube([(5.5, y0 + .1, .2), (5.5, y1 - .1, .2)], .024, 6), 'brass', .8)
    for y in (-13.3, -11.9, -10.3, -8.9): G.add(tube([(5.5, y, .2), (5.66, y, .26)], .014, 4), 'brass', 1)
    # stools with a log seat, splayed legs and a fur pad
    for i in range(5):
        y = -13.05 + i * .98; x = 5.02 + R.uniform(-.06, .06); a = R.uniform(0, 90)
        for k in range(4): t = math.radians(a + 45 + 90 * k); G.add(tube([(x + .23 * math.cos(t), y + .23 * math.sin(t), 0), (x + .13 * math.cos(t), y + .13 * math.sin(t), .6)], .02, 5, (True, False)), 'woodD', .9)
        G.add(tube([(x + .19 * math.cos(k * .7854), y + .19 * math.sin(k * .7854), .21) for k in range(8)], .012, 3, closed=True), 'iron', .7)
        G.add(lathe([(0, .575), (.17, .575), (.19, .59), (.19, .63), (.175, .645)], 12, .02, i).mv(x, y), 'wood', 1.1, ang=45); G.add(dome(.178, .178, .05, 10, 2, i, .06, .3).mv(x, y, .64), ('teddy', 'fabRed')[i % 2], 1.2, ang=80)
    # back shelves on the right wall
    xs = 8.74; G.add(bx(.04, 4.9, 1.62).mv(8.96, -11.1, .82), 'plankD', .9)
    G.add(bx(.46, 4.9, .8).mv(8.72, -11.1, .02), 'plankR', .7); G.add(beam((8.7, -13.6, .85), (8.7, -8.6, .85), .52, .06, .015, 2, .006, 'bt'), 'wood', 1.1)
    for z in (1.36, 1.86, 2.36): G.add(beam((8.78, -13.6, z), (8.78, -8.6, z), .3, .045, .012, 2, .005, f'sh{z}'), 'wood', 1.0)
    for y in (-13.55, -11.9, -10.3, -8.65): G.add(beam((8.8, y, .86), (8.8, y, 2.5), .3, .05, .012, 1, 0, 1, up=(0, 1, 0)), 'woodD', .8)
    cols = ('g_green', 'g_amber', 'g_blue', 'g_red', 'g_amber', 'g_green', 'en_white'); mc = ('en_red', 'en_white', 'en_blue', 'en_yel', 'en_mag')
    y = -13.38
    while y < -8.8:
        if min(abs(y + 11.9), abs(y + 10.3)) > .1: G.add(bottle(R.uniform(.26, .36), R.uniform(.036, .048), 6, R.uniform(.3, .42)).mv(8.79 + R.uniform(-.03, .03), y, 1.882), cols[R.randrange(7)], 1.2)
        y += R.choice((.12, .13, .15, .28))
    y = -13.35; k = 0
    while y < -8.8:
        if min(abs(y + 11.9), abs(y + 10.3)) > .11: G.add(mug_lo(.1, .046).rot('Z', 180 + R.uniform(-50, 50)).mv(8.76, y, 1.382), mc[k % 5], 1.2); k += 1
        y += R.choice((.16, .17, .19))
    for i, y in enumerate((-13.1, -12.6, -11.2, -10.0, -9.2)): G.add(lathe([(.07, 0), (.075, .02), (.075, .13), (.055, .16), (.06, .165), (.06, .19), (0, .195)], 9).mv(8.78, y, 2.382), ('g_amber', 'en_white', 'g_red', 'g_green', 'g_amber')[i], 1)
    # cocoa urn, coffee machine, tray with mugs, cake under a dome
    u = (8.68, -9.35, .88); G.add(lathe([(.13, 0), (.15, .02), (.1, .06), (.09, .09), (.17, .14), (.185, .3), (.16, .42), (.1, .47), (.105, .49), (.05, .54), (.02, .56), (.03, .59), (0, .61)], 14).mv(*u), 'copper', 1.5); G.add(tube([(8.5, -9.35, 1.06), (8.42, -9.35, 1.06), (8.4, -9.35, 1.0)], .012, 5), 'brass', 1.5); G.add(bx(.015, .07, .015).mv(8.44, -9.35, 1.075), 'brass', 1.5)
    m = (8.68, -10.95, .88); G.add(rbox(.40, .72, .10, .02).mv(*m), 'iron', 1.3); G.add(rbox(.26, .70, .26, .03).mv(m[0] + .06, m[1], m[2] + .1), 'en_mag', 1.3); G.add(rbox(.40, .74, .09, .025).mv(m[0], m[1], m[2] + .36), 'steel', 1.4)
    for d in (-.18, .18): G.add(lathe([(.035, 0), (.04, .02), (.04, .06), (0, .06)], 8).mv(m[0] - .13, m[1] + d, m[2] + .29), 'steel', 1.4); G.add(tube([(m[0] - .13, m[1] + d, m[2] + .31), (m[0] - .3, m[1] + d, m[2] + .30)], .014, 5), 'woodD', 1.4)
    for d in (-.22, 0, .22): G.add(mug(.09, .042, 8).mv(m[0] + .02, m[1] + d, m[2] + .45), 'en_white', 1.2)
    G.add(lathe([(.16, 0), (.17, .012), (.05, .02), (.04, .09), (.18, .11), (.19, .125), (0, .125)], 12).mv(6.02, -9.15, .95), 'en_white', 1.3); G.add(lathe([(.14, 0), (.145, .06), (.13, .075), (0, .08)], 12, .02).mv(6.02, -9.15, 1.075), 'cake', 1.6)
    for i, (x, y) in enumerate(((5.85, -12.6), (6.08, -12.35), (5.8, -11.2), (5.92, -10.35), (6.1, -10.2))): G.add(mug().rot('Z', 77 * i).mv(x, y, .95), mc[i], 1.5); G.add(lathe([(.034, 0), (.0, .012)], 8).mv(x, y, 1.02), 'cocoa', 1.5)
    # hanging rail with pans and mugs over the counter
    yy0, yy1 = -12.75, -9.35; G.add(tube([(6.0, yy0, 2.35), (6.0, yy1, 2.35)], .02, 6), 'iron', .7)
    for y in (yy0 + .15, yy1 - .15): G.add(tube([(6.0, y, 2.35), (6.0, y, 3.29 if abs(y + 12.6) < .15 or abs(y + 9.1) < .45 else 3.29)], .01, 4, (False, False), up=(0, 1, 0)), 'iron', .5)
    for y in (-12.6, -9.5): G.add(beam((5.7, y, 3.28), (6.3, y, 3.28), .06, .06, .01, 1, 0, 1), 'iron', .6)
    for i in range(8):
        y = yy0 + .35 + i * .385; G.add(tube([(6.0, y, 2.38), (6.02, y, 2.34), (6.0, y, 2.27)], .005, 3, (False, False), up=(0, 1, 0)), 'iron', .6)
        if i % 3 == 1: G.add(lathe([(.10, 0), (.13, .05), (.128, .05), (.098, .006), (0, .004)], 12).rot('X', 90).mv(6.0, y, 1.98), 'copper', 1.3); G.add(bx(.022, .01, .2).mv(6.0, y, 2.09), 'iron', 1)
        else: G.add(mug_lo().rot('Y', -90).rot('Z', 90).mv(6.0, y, 2.2), mc[(i * 2) % 5], 1.3)
    # menu board on the back wall
    frame(G, (7.4, -14.40), 1.3, 1.0, 1.95, 'menu', .07)

def frame(G, p, w, h, z, art, b=.05, wall='back', dens=2.2, wood='woodD', y0=0):
    """A framed picture on the back (facing +y), left (facing +x) or right wall (facing -x). p = centre on the wall."""
    P = sheet(lambda u, v: (-w / 2 + w * u, 0, -h / 2 + h * v), 1, 1).art(lambda q: (q.x / w + .5, q.z / h + .5)); items = [(P, '=' + art, dens)]
    for s in (-1, 1): items.append((beam((-w / 2 - b, -.004, s * (h / 2 + b / 2)), (w / 2 + b, -.004, s * (h / 2 + b / 2)), .05, b, 0, 1, 0, s), wood, 1.3)); items.append((beam((s * (w / 2 + b / 2), -.004, -h / 2), (s * (w / 2 + b / 2), -.004, h / 2), b, .05, 0, 1, 0, s, up=(0, 1, 0), caps=(False, False)), wood, 1.3))
    items.append((sheet(lambda u, v: (-w / 2 + w * u, .02, -h / 2 + h * v), 1, 1, flip=True), 'woodD', .15))
    ang = dict(back=180, left=90, right=-90)[wall]
    for q, m, d in items: G.add(q.rot('Z', ang).mv(p[0], p[1], z), m, d)

def walls(G):
    R = rnd('walls')
    # empty boards for the special moves and the best runs
    def bigframe(cx, cz, w, h, word_, col):
        y = -14.44; b = .15
        G.add(sheet(lambda u, v: (cx + w / 2 - w * u, y, cz - h / 2 + h * v), 1, 1), 'slate', .55)
        for s in (-1, 1):
            G.add(beam((cx - w / 2 - b - .06, y + .03, cz + s * (h / 2 + b / 2)), (cx + w / 2 + b + .06, y + .03, cz + s * (h / 2 + b / 2)), .15, b, .025, 2, .006, f'{cx}{s}'), 'wood', 1.2)
            G.add(beam((cx + s * (w / 2 + b / 2), y + .025, cz - h / 2), (cx + s * (w / 2 + b / 2), y + .025, cz + h / 2), b, .12, .025, 1, .006, f'v{cx}{s}', up=(0, 1, 0), caps=(False, False)), 'wood', 1.2)
            for t in (-1, 1): G.add(bx(.24, .014, .12).mv(cx + s * (w / 2 + .03), y + .112, cz + t * (h / 2 + b / 2) - .06), 'iron', 1.1); [G.add(lathe([(.016, 0), (.012, .012), (0, .014)], 6).rot('X', -90).mv(cx + s * (w / 2 + .03) + q, y + .125, cz + t * (h / 2 + b / 2)), 'brass', 1.2) for q in (-.07, .07)]
        f, s = word(word_, .24, .05, .01, .12, .1); S = Matrix.Rotation(math.pi, 4, 'Z'); P0 = Matrix.Translation((cx, y + .15, cz + h / 2 + b + .055)) @ S
        G.add(f.x(P0), col, 2.0, flat=True); G.add(s.x(P0), 'p_black', 1, flat=True); G.add(beam((cx - 1.0, y + .06, cz + h / 2 + b + .035), (cx + 1.0, y + .06, cz + h / 2 + b + .035), .16, .05, .012, 2, .003, 'l'), 'woodD', 1)
    bigframe(-2.75, 1.85, 3.0, 1.7, 'SPECIALS', 'e_magenta'); bigframe(2.45, 1.85, 2.4, 1.7, 'LEADERS', 'e_yellow')
    # trophy shelf between them
    G.add(bx(1.9, .04, 1.5).mv(0, -14.5, .95), 'plankD', .9)
    for z in (1.10, 1.72): G.add(beam((-.96, -14.33, z), (.96, -14.33, z), .32, .05, .014, 3, .004, z), 'wood', 1.3)
    for x in (-.93, .93): G.add(beam((x, -14.34, .95), (x, -14.34, 2.42), .05, .3, .012, 1, 0, 1, up=(0, 1, 0)), 'wood', 1.1)
    G.add(beam((-1.0, -14.33, 2.44), (1.0, -14.33, 2.44), .36, .06, .016, 3, .004, 9), 'wood', 1.2)
    for x in (-.7, .7): G.add(beam((x, -14.42, .98), (x, -14.24, 1.08), .05, .05, .01, 1, 0, 2), 'iron', 1)
    def cup(x, z, s, m):
        k = lambda P: P.sc(s).mv(x, -14.33, z); G.add(k(rbox(.17, .17, .07, .012)), 'woodD', 1.4); G.add(k(lathe([(.065, .07), (.06, .09), (.02, .11), (.018, .17), (.05, .20), (.095, .27), (.11, .40), (.12, .41), (.105, .41), (.08, .28), (0, .24)], 10)), m, 1.8)
        for t in (-1, 1): G.add(k(tube(smooth_path([(t * .10, 0, .385), (t * .175, 0, .375), (t * .165, 0, .28), (t * .075, 0, .245)], 6), .009, 4, (False, False), up=(0, 1, 0))), m, 1.3)
    cup(-.62, 1.745, 1.0, 'silver'); cup(0, 1.745, 1.35, 'gold'); cup(.62, 1.745, .95, 'bronze')
    st = [(math.cos(math.radians(90 + i * 36)) * (.15 if i % 2 == 0 else .068), .235 + math.sin(math.radians(90 + i * 36)) * (.15 if i % 2 == 0 else .068)) for i in range(10)]; f, s = solid2d([st], -.025, .025, .012, True); k = lambda P: P.rot('Z', 180).mv(-.55, -14.33, 1.125)
    G.add(k(f + s), 'gold', 1.8, flat=True); G.add(rbox(.2, .14, .07, .012).mv(-.55, -14.33, 1.125), 'woodD', 1.4)
    G.add(rbox(.34, .13, .05, .01).mv(.02, -14.33, 1.125), 'woodD', 1.4); G.add(board(.42, .085, .012).rot('X', 90).rot('Y', 64).mv(.02, -14.33, 1.37), 'silver', 1.6)
    G.add(stone(.3, .16, .17, 'ts', .3).mv(.02, -14.33, 1.16), 'stone', 1.3, ang=50)
    for i, m in enumerate(('gold', 'silver', 'bronze')):
        x = .42 + i * .17; G.add(sheet(lambda u, v: (x + .02 - .04 * u, -14.46 + .008 * v, 1.66 - .24 * (1 - v)), 1, 1), ('p_magenta', 'p_blue', 'p_red')[i], 1.4); G.add(lathe([(.05, 0), (.052, .006), (.045, .012), (0, .010)], 10).rot('X', -90).mv(x, -14.455, 1.39), m, 1.8)
    # rack wall
    X = 8.97; y0, y1 = -6.95, -1.95
    G.add(bx(.05, y1 - y0, 2.15).mv(X - .02, (y0 + y1) / 2, .1), 'plankR', .75)
    for z in (.09, 1.42, 2.27): G.add(beam((X - .09, y0, z), (X - .09, y1, z), .1, .12, .02, 2, .005, z), 'wood', 1)
    for y in (y0 + .02, -4.42, y1 - .02): G.add(beam((X - .07, y, .05), (X - .07, y, 2.32), .12, .13, .02, 2, .004, y, up=(0, 1, 0)), 'woodD', 1)
    G.add(beam((X - .16, y0 - .05, 2.36), (X - .16, y1 + .05, 2.36), .34, .05, .014, 2, .004, 'shelf'), 'wood', 1)
    G.add(beam((X - .2, y0, .075), (X - .2, y1, .075), .22, .05, .014, 2, .003, 'foot'), 'wood', 1)
    # the riding gear itself is hung here by the game (gearMounts): only pegs beside each place and a blank label plate below
    for m in L.GEAR:
        y = m[2]
        for t in (-1, 1): q = y + t * (m[3] / 2 + .05); G.add(tube([(X - .1, q, 1.50), (X - .22, q, 1.52), (X - .235, q, 1.555)], .013, 5, (False, True)), 'brass', 1.2)
        G.add(rbox(.02, .44, .15, .004).mv(X - .30, y, .125), 'slate', 1.6); G.add(bx(.03, .30, .05).mv(X - .285, y, .09), 'iron', .8)
    # helmets with goggles on the top shelf, boots at the foot
    for i, (y, m) in enumerate(((-6.4, 'en_red'), (-5.55, 'en_yel'), (-4.75, 'en_blue'), (-3.6, 'en_mag'), (-2.7, 'en_white'))): helmet(G, (X - .17, y, 2.385), 180 + R.uniform(-25, 25), m, ('en_blue', 'en_mag', 'g_amber', 'en_yel', 'en_mag')[i])
    # posters on the left wall and beside the bar, antlers and old skis on the back wall
    for i, (y, z, t) in enumerate(((-2.95, 1.7, 0), (-7.0, 1.72, 1), (-7.95, 1.68, 3), (-8.95, 1.74, 2))): frame(G, (-8.93, y), .74, 1.05, z, f'poster{t}', .045, 'left', 2.4)
    frame(G, (4.72, -14.42), .74, 1.05, 1.75, 'poster4', .045, 'back', 2.4)
    antlers(G, (-6.35, -14.5, 2.25))
    for s in (-1, 1): G.add(board(1.75, .085, .018, ski=True).rot('X', 90).rot('Y', s * 34).rot('Z', 180).mv(-6.35, -14.42 + s * .015, 1.35), 'p_red', 1.1, ang=50)

def helmet(G, p, a, m, g):
    k = lambda P: P.sc(1, 1.18, 1).rot('Z', a - 90).mv(*p); G.add(k(lathe([(.118, 0), (.128, .02), (.128, .10), (.108, .165), (.065, .205), (0, .218)], 11)), m, 1.4, ang=60)
    G.add(k(lathe([(.134, .076), (.133, .11)], 11)), 'p_black', 1); 
    G.add(k(lathe([(.128, .055), (.155, .06), (.155, .125), (.128, .13)], 6, arc=(38, 142))), g, 1.6)

def antlers(G, p):
    G.add(solid2d([[(.0, -.22), (.14, -.1), (.17, .08), (.1, .2), (-.1, .2), (-.17, .08), (-.14, -.1)]], -.02, .03, .015)[0].rot('Z', 180).mv(p[0], p[1] + .06, p[2]), 'wood', 1.2); f, s = solid2d([[(.0, -.22), (.14, -.1), (.17, .08), (.1, .2), (-.1, .2), (-.17, .08), (-.14, -.1)]], -.02, .06, .015); G.add(s.rot('Z', 180).mv(p[0], p[1] + .06, p[2]), 'woodD', 1)
    for s in (-1, 1):
        b = smooth_path([(s * .04, .09, .06), (s * .16, .16, .2), (s * .38, .22, .38), (s * .52, .26, .66), (s * .46, .34, .92)], 8); G.add(tube([V(*p) + q for q in b], lambda t: .028 * (1 - .75 * t), 6), 'antler', 1.2)
        for i, (q, r) in enumerate(((2, (.03, .2, .05)), (3, (s * .16, .12, .2)), (5, (s * .2, .1, .16)), (6, (s * -.14, .08, .2)))): G.add(tube([V(*p) + b[q], V(*p) + b[q] + V(*r) * .55, V(*p) + b[q] + V(r[0], r[1], r[2] * 1.4)], lambda t: .018 * (1 - .85 * t), 5), 'antler', 1.1)

def board(ln, w, th, ski=False, art=False):
    """Snowboard or ski lying flat along y, base up: sidecut, rounded and raised ends."""
    n = 10; rows = []
    for i in range(n + 1):
        t = math.sin((-1 + 2 * i / n) * math.pi / 2); t = .25 * (-1 + 2 * i / n) + .75 * t; a = abs(t)
        if ski: hw = w / 2 * (.80 + .20 * a * a) * (1 if a < .86 else math.sqrt(max(0, 1 - ((a - .86) / .14) ** 2)) * .96 + .04); z = (max(0, a - .84) / .16) ** 2 * ln * (.06 if t > 0 else .018)
        else: hw = w / 2 * (.84 + .16 * a * a) * (1 if a < .78 else math.sqrt(max(0, 1 - ((a - .78) / .22) ** 2)) * .94 + .06); z = (max(0, a - .74) / .26) ** 2 * ln * .045
        rows.append((t * ln / 2, hw, z))
    P = Part(); f = []; 
    for y, hw, z in rows: P.v += [V(-hw, y, z), V(hw, y, z), V(hw * .96, y, z + th), V(-hw * .96, y, z + th)]
    ly = [0]
    for (a, _, c), (b, _, d) in zip(rows, rows[1:]): ly.append(ly[-1] + math.hypot(b - a, d - c))
    for i in range(n):
        for j in range(4): a, b = i * 4 + j, i * 4 + (j + 1) % 4; P.f.append([a, b, b + 4, a + 4][::-1]); u = {0: (P.v[a].x, P.v[b].x), 1: (9, 9 + th), 2: (P.v[a].x + 20, P.v[b].x + 20), 3: (29, 29 + th)}[j]; u2 = {0: (P.v[a + 4].x, P.v[b + 4].x), 1: (9, 9 + th), 2: (P.v[a + 4].x + 20, P.v[b + 4].x + 20), 3: (29, 29 + th)}[j]; P.uv.append([(u[0], ly[i]), (u[1], ly[i]), (u2[1], ly[i + 1]), (u2[0], ly[i + 1])][::-1])
    P.f += [[3, 2, 1, 0][::-1], [n * 4, n * 4 + 1, n * 4 + 2, n * 4 + 3][::-1]]; P.uv += [[(40, 0), (40.01, 0), (40.01, .01), (40, .01)]] * 2
    if P.volume() < 0: P.f = [q[::-1] for q in P.f]; P.uv = [q[::-1] for q in P.uv]
    if art: P.art(lambda q: (.5 + q.x / w, .5 + q.y / ln * .995))
    return P.mv(0, 0, 0)

PEAK = (.02, .16); RIDGES = (20, 100, 170, 230, 310)
def _polar(x, y):
    """Direction (untwisted, degrees) and distance from the peak, 0 at the summit and 1 at the table rim."""
    dx, dy = x - PEAK[0], y - PEAK[1]; r = math.hypot(dx, dy); t = math.atan2(dy, dx); b = PEAK[0] * math.cos(t) + PEAK[1] * math.sin(t); R = -b + math.sqrt(max(0, b * b + 1 - PEAK[0] ** 2 - PEAK[1] ** 2)); q = min(1, r / R); return math.degrees(t) - 16 * math.sin(3.2 * q), q, R
def unpolar(t, q):
    a = math.radians(t + 16 * math.sin(3.2 * q)); b = PEAK[0] * math.cos(a) + PEAK[1] * math.sin(a); R = -b + math.sqrt(b * b + 1 - PEAK[0] ** 2 - PEAK[1] ** 2); return PEAK[0] + math.cos(a) * R * q, PEAK[1] + math.sin(a) * R * q
def mountain_h(x, y):
    """Height of the table mountain (0..1): a horn with five twisting ridges, side summits on them and scooped faces between."""
    t, q, _ = _polar(x, y); g = min(abs((t - k + 180) % 360 - 180) for k in RIDGES); k = max(0, 1 - g / 30) * (.55 if 200 < t % 360 < 340 else 1); p = min(1, q / .86); h = (1 - p) ** (2.5 - 1.25 * k)
    for a, d, u, w in ((20, .44, .24, .17), (170, .48, .30, .19), (100, .40, .16, .15), (230, .30, .07, .12)): X, Y = unpolar(a, d); h += u * max(0, 1 - math.hypot(x - X, y - Y) / w)
    h *= 1 + .16 * noise.noise(V(x * 6, y * 6, 1.2)); h *= 1 - .20 * math.exp(-(run_d(x, y) / .06) ** 2); return h * max(0, 1 - q ** 8) + .015
RUN = [(.02, .13), (-.10, .02), (-.05, -.10), (.13, -.16), (.17, -.28), (.02, -.36), (-.17, -.42), (-.19, -.55), (-.02, -.63), (.10, -.72), (.06, -.84)]
_rp = None
def run_pts():
    global _rp
    if _rp is None: _rp = [(p.x, p.y) for p in smooth_path([(x, y, 0) for x, y in RUN], 44)]
    return _rp
def run_d(x, y): return min(math.hypot(x - a, y - b) for a, b in run_pts())

def maptable(G, Glow):
    c = L.TABLE; H = L.TABLE_H; R1 = 1.10; hs = .60; zt = H - .015
    T = lambda P: P.mv(c[0], c[1])
    G.add(T(lathe([(.62, 0), (.64, .05), (.56, .08), (.40, .14), (.36, .30), (.40, .48), (.62, .60), (.80, .68)], 16, .012, 2)), 'woodD', .9)
    for a in range(0, 360, 60): G.add(T(sweep(smooth_path([pol((0, 0), .98, a + 20, .0), pol((0, 0), .80, a + 20, .22), pol((0, 0), .52, a + 20, .40), pol((0, 0), .72, a + 20, .60), pol((0, 0), 1.02, a + 20, .69)], 6), chamf(.1, .11, .02))), 'wood', 1)
    G.add(T(lathe([(0, .68), (1.08, .68), (1.2, .70), (1.25, .725), (1.25, .80), (1.235, H), (1.17, H), (1.155, H - .02), (1.08, H - .02)], 40)), 'wood', 1.9, ang=35)
    G.add(T(lathe([(1.253, .735), (1.262, .74), (1.262, .775), (1.253, .78)], 40)), 'brass', .9)
    for i in range(12): a = i * 30; G.add(bx(.05 if i % 3 else .085, .016, .008).rot('Z', a).mv(*pol(c, 1.203, a).xy, H - .003), 'brass', 4)
    f = lambda x, y: mountain_h(x / R1, y / R1) * hs + zt - .012; rings = [0, .09, .18, .27, .36, .45, .55, .66, .78, .9, 1.0]; n = 36; P = Part([V(PEAK[0] * R1, PEAK[1] * R1, f(PEAK[0] * R1, PEAK[1] * R1))])
    for r in rings[1:]:
        for j in range(n): x, y = [k * R1 for k in unpolar(360 * j / n, r)]; P.v.append(V(x, y, f(x, y) if r < 1 else H - .03))
    for j in range(n): P.f.append([0, 1 + j, 1 + (j + 1) % n])
    for i in range(len(rings) - 2):
        for j in range(n): a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n; P.f.append([a, a + n, b + n, b])
    P.uv = [[(P.v[i].x * 1.25, P.v[i].y * 1.25) for i in q] for q in P.f]; G.add(T(P), 'map', 1.9, ang=28)
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(p) for p in P.v], P.f); gz = lambda x, y: (bvh.ray_cast(V(x, y, 5), V(0, 0, -1))[0] or V(0, 0, H)).z
    pts = smooth_path([(x * R1 + c[0], y * R1 + c[1], 0) for x, y in RUN], 60); W = .019; S = Part()
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, 59)] - pts[max(0, i - 1)]).normalized(); s = V(d.y, -d.x, 0) * W
        zz = max(gz(p.x + e * s.x, p.y + e * s.y) for e in (-1, -.5, 0, .5, 1)) + .008; S.v += [V(*(p - s).xy, zz), V(*(p + s).xy, zz)]
    for i in range(59): S.f.append([2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1][::-1]); S.uv.append([(.0, 0)] * 4)
    nrm = (S.v[S.f[0][1]] - S.v[S.f[0][0]]).cross(S.v[S.f[0][2]] - S.v[S.f[0][0]]); 
    if nrm.z < 0: S.f = [q[::-1] for q in S.f]
    Glow.add(S, 'Glow_MapRun')
    r = rnd('mt')     # trees, village, hub hut, gates
    k = 0
    while k < 36:
        a, d = r.uniform(0, 360), r.uniform(.45, .94) ** .8; x, y = d * R1 * math.cos(math.radians(a)), d * R1 * math.sin(math.radians(a))
        if mountain_h(x / R1, y / R1) > .26 or run_d(x / R1, y / R1) < .085: continue
        s = r.uniform(.045, .075); G.add(lathe([(s * .38, 0), (0, s)], 5).mv(x + c[0], y + c[1], gz(x + c[0], y + c[1]) - .006), 'minitree', 1); k += 1
    for i, (x, y, a) in enumerate(((-.16, -.80, 10), (-.08, -.90, 60), (.20, -.84, -20), (.27, -.74, 30), (.19, -.70, 80), (.05, .19, 0))):
        X, Y = x * R1 + c[0], y * R1 + c[1]; z = gz(X, Y) - .01; w, d, h = .055, .075, .035; q = Part([V(sx * w / 2, sy * d / 2, zz) for zz in (0, h) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [V(0, -d / 2, h * 1.9), V(0, d / 2, h * 1.9)], [[0, 1, 5, 8, 4], [2, 3, 7, 9, 6], [1, 2, 6, 5], [3, 0, 4, 7]]).boxuv()
        q2 = Part([V(-w * .68, -d * .6, h * .75), V(0, -d * .6, h * 2.05), V(w * .68, -d * .6, h * .75), V(-w * .68, d * .6, h * .75), V(0, d * .6, h * 2.05), V(w * .68, d * .6, h * .75)], [[0, 1, 4, 3][::-1], [1, 2, 5, 4][::-1], [0, 2, 1][::-1] if False else [0, 2, 1], [3, 4, 5]]).boxuv()
        q2.f = [g if (lambda n: n.z > 0 if abs(n.z) > 1e-6 else True)((q2.v[g[1]] - q2.v[g[0]]).cross(q2.v[g[2]] - q2.v[g[0]])) else g[::-1] for g in q2.f]
        G.add(q.rot('Z', a).mv(X, Y, z), 'wood', 1.3, flat=True); G.add(q2.boxuv().rot('Z', a).mv(X, Y, z), 'p_red' if i == 5 else 'snowIn', 1.3, flat=True)

def chandelier(G, Glow, Gb):
    c = L.TABLE; z = 3.12
    for i in range(3):
        a = 60 * i + 15; P = board(2.45, .095, .022, ski=True).rot('Z', a).mv(c[0], c[1], z + i * .026); G.add(P, 'wood', 1, ang=50)
    G.add(lathe([(.16, z - .05), (.17, z - .03), (.17, z + .11), (.12, z + .14), (.05, z + .3), (0, z + .3)], 12).mv(*c), 'iron', 1); G.add(lathe([(0, z - .05), (.16, z - .05)], 12).mv(*c), 'iron', .8)
    G.add(lathe([(.80, z - .03), (.83, z - .03), (.83, z), (.80, z)] + [(.80, z - .03)], 20).mv(*c), 'iron', .8)
    G.add(tube([(c[0], c[1], z + .28), (c[0], c[1], ry(0) - .3)], .018, 5, (False, False), up=(0, 1, 0)), 'iron', .4)
    for k in range(6): p = pol(c, .82, k * 60 + 15, z - .035); lantern(G, Gb, p - V(0, 0, .30)); G.add(tube([p - V(0, 0, .06), p + V(0, 0, .02)], .008, 4, (False, False), up=(0, 1, 0)), 'iron', .7)

def lantern(G, Gb, p, s=1.0):
    """Small storm lantern hanging from its ring; p = foot centre."""
    k = lambda P: P.sc(s).mv(*p); G.add(k(lathe([(0, 0), (.06, 0), (.055, .025), (.03, .035)], 6)), 'iron', 1); G.add(k(lathe([(.068, .165), (.03, .2), (.02, .235), (0, .24)], 6)), 'iron', 1); G.add(k(lathe([(0, .163), (.068, .165)], 6)), 'iron', .6)
    for i in range(4): a = math.radians(45 + 90 * i); G.add(k(bx(.008, .008, .14).mv(.052 * math.cos(a), .052 * math.sin(a), .028)), 'iron', .7)
    Gb.add(k(lathe([(.022, .035), (.04, .08), (.034, .12), (.016, .15)], 6)).art(lambda q: (.5, .1)), 'Glow_Bulbs')

def strings(G, Gb, S):
    for a, b, sag, n in S:
        p = [V(x, z, y) for x, y, z in L.catenary(a, b, sag, 9)]; G.add(tube(p, .009, 3, (False, False)), 'rubber', .35)
        for i, (x, y, z) in enumerate(L.catenary(a, b, sag, n + 2)[1:-1]):
            G.add(lathe([(.021, -.05), (.012, .004)], 5).mv(x, z, y + .004), 'rubber', .7); q = lathe([(0, -.13), (.037, -.088), (.015, -.044)], 5); q.src = [[(.5, (([0, 1, 0, 2, 0, 3, 0, 4][i % 8]) + .5) / 5)] * len(f) for f in q.f]; Gb.add(q.mv(x, z, y), 'Glow_Bulbs')

def rugs(G):
    def rnd_rug(c, r, art): G.add(lathe([(r, 0), (r, .012), (r - .012, .018), (0, .018)], 32).art(lambda q: (.5 + q.x / 2 / r, .5 + q.y / 2 / r)).mv(c[0], c[1], .003), art, 1.0 if r > 1.6 else 1.15)
    rnd_rug(L.TABLE, 2.05, '=rug_round'); rnd_rug((0, -12.2), 1.25, '=rug_spawn')
    w, l = 2.2, 2.9; G.add(sheet(lambda u, v: (w * (u - .5) + .02 * nz((u, v, 1), 3), l * (v - .5), .018), 3, 4, .016).art(lambda q: (.5 + q.x / w * .98, .5 + q.y / l * .98)).mv(0, -3.75, .003), '=rug_runner', 1.0)
    for s in (-1, 1):
        G.add(bx(w - .03, .10, .012).mv(0, -3.75 + s * (l / 2 + .045), .003), 'fringe', .9)

def nook(G):
    """Barrel table by the front window with stump stools, boombox and mugs."""
    x, y = -6.9, -3.9; R = rnd('nook')
    G.add(lathe([(.29, 0), (.31, .1), (.36, .38), (.37, .46), (.36, .55), (.31, .82), (.29, .9)], 14).mv(x, y), 'barrel', 1.1, ang=50)
    for z, r in ((.10, .315), (.27, .345), (.64, .345), (.80, .317)): G.add(lathe([(r + .001, z - .022), (r + .009, z - .02), (r + .009, z + .02), (r + .001, z + .022)], 14).mv(x, y), 'iron', .8)
    G.add(lathe([(0, .89), (.46, .89), (.475, .905), (.475, .935), (.46, .95), (0, .95)], 18, .008, 3).mv(x, y), 'wood', 1.5)
    for i, a in enumerate((15, 135, 250)):
        p = pol((x, y), 1.0, a); G.add(log((p.x, p.y, 0), (p.x, p.y, .44), .21, .2, 9, 2, .0, .05, f'st{i}', up=(0, 1, 0)), 'bark', 1, ang=50); G.add(dome(.205, .205, .075, 10, 2, f'stc{i}', .06, .4).mv(p.x, p.y, .445), ('fabMag', 'fabYel', 'teddy')[i], 1.2, ang=75)
    boombox(G, (x - .12, y + .1, .95), -145); G.add(mug().mv(x + .25, y - .12, .95), 'en_yel', 1.5); G.add(mug().rot('Z', 100).mv(x + .05, y - .3, .95), 'en_blue', 1.5)

def boombox(G, p, a):
    k = lambda P: P.rot('Z', a).mv(*p); G.add(k(rbox(.52, .15, .25, .025).mv(0, 0, .01)), 'p_black', 1.6)
    for s in (-1, 1): G.add(k(lathe([(.088, 0), (.092, .012), (.075, .016), (.03, .004), (0, .014)], 12).rot('X', 90).mv(s * .16, -.076, .12)), 'steel', 1.8); 
    G.add(k(rbox(.12, .02, .08, .006).mv(0, -.076, .05)), 'p_magenta', 1.8); G.add(k(rbox(.12, .016, .035, .004).mv(0, -.076, .165)), 'e_yellow', 1.8)
    G.add(k(tube([(-.2, 0, .255), (-.2, 0, .33), (.2, 0, .33), (.2, 0, .255)], .011, 5)), 'steel', 1.2); G.add(k(tube([(.21, .04, .25), (.33, .05, .52)], .004, 3)), 'steel', 1)
