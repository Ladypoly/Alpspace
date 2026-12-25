"""The winners' podium on the terrace: three steps of hewn posts and boards, medals and numbers on their fronts, a gate of logs behind with
the word on top, a name board over each place, three numbered stumps beside it. Used by hub_hut.py; places and sizes in hub_layout.py.
Built facing -y with x to the viewer's right, then turned to look down -x."""
import math
import hub_corner as K, hub_layout as L, hub_room as RM, hub_yard as Y
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
from hub_room import put, I, H, Z, planks, WHITE, RED, NAVY
from hub_yard import PT, heap, rod, BLK
GOLD, SILVER, BRONZE = (1.50, 1.02, .30), (1.25, 1.30, 1.40), (1.15, .58, .28)
METAL = {1: (GOLD, RED), 2: (SILVER, NAVY), 3: (BRONZE, (.10, .34, .24))}
NAMES_Z, BEAM_Z, BACK = 2.68, 3.22, .82      # name boards (their middle), crossbeam, how far behind the middle the gate stands
def numeral(c, h, x, y, z, T, d=.012): f, s = word(c, h, d, .06 * h); PT((f + s).mv(x, y, z - h / 2), T, 1, .5)
def medal(x, z, r, place, y):
    """A round medal with a raised rim and its number, hanging on two bands of ribbon."""
    T, rib = METAL[place]
    for s in (-1, 1): a = V(x + s * r * .95, y + .004, z + r * 1.95); b = V(x + s * r * .10, y + .002, z + r * .72); w = V(r * .30, 0, 0); q = Part([a - w, a + w, b + w, b - w], [[0, 3, 2, 1]]).boxuv(); n = (q.v[3] - q.v[0]).cross(q.v[2] - q.v[0]); q = q if n.y < 0 else Part(q.v, [[0, 1, 2, 3]]).boxuv(); PT(q, rib, 2, .15)
    I(lathe([(r, 0), (r, .016), (r * .90, .024), (r * .84, .017), (0, .017)], 24.0).rot('X', 90).mv(x, y, z), place, T, reg='metal', a=.86, ang=35, k=.8)
    numeral(str(place), r * 1.02, x, y - .024, z, NAVY, .008)
def step(place, cx, w, h):
    d = L.POD_D; f = -d / 2; s = ('pod', place)
    for a in (-1, 1):
        for b in (-1, 1): Z(cx + a * (w / 2 - .06), b * (d / 2 - .06), -.03, h - .05, .12, .12, (s, a, b), 'beam_a', caps=(False, False), wane=(.012, .03), tint=.95)
    n = 3 if h > .5 else 2
    for b, T in ((-1, .80), (1, .55)): planks((cx - w / 2 + .05, b * (d / 2 - .045), h / 2 - .03), (cx + w / 2 - .05, b * (d / 2 - .045), h / 2 - .03), h - .05, n, .045, (s, 'f', b), (0, 0, 1), up=(0, 1, 0), tint=T, worn=1.3, caps=(False, False), seg=9)
    for a in (-1, 1): planks((cx + a * (w / 2 - .045), -d / 2 + .05, h / 2 - .03), (cx + a * (w / 2 - .045), d / 2 - .05, h / 2 - .03), h - .05, n, .045, (s, 's', a), (0, 0, 1), up=(1, 0, 0), tint=.66, caps=(False, False), seg=9)
    planks((cx - w / 2 - .01, -.012, h - .028), (cx + w / 2 + .01, -.012, h - .028), d + .05, 5, .056, (s, 't'), (0, 1, 0), tint=1.05, worn=1.5, wane=(.006, .014), seg=.5)
    r = {1: .150, 2: .105, 3: .070}[place]; medal(cx, {1: .26, 2: .155, 3: .108}[place], r, place, f - .004)
    heap(cx + .05 * place - .1, d / 2 - .09, h - .006, w / 2 - .06, .085, .065, f'pdt{place}', 11)      # snow blown against the back edge
def sign(cx, z, w, h, s):
    """A dark painted board in a light frame; the page writes the name on it."""
    y = BACK - .10; H([(cx - w / 2, y, z), (cx + w / 2, y, z)], .035, h, s, tint=.30, wane=(.002, .004), wob=0, seg=9)
    for b in (-1, 1): H([(cx - w / 2 - .02, y - .012, z + b * h / 2), (cx + w / 2 + .02, y - .012, z + b * h / 2)], .050, .040, (s, b), tint=1.05, worn=1.4, seg=9)
def build():
    RM.CELL[0] = 'Yard'
    for place, cx, w, h in L.POD_STEPS: step(place, cx, w, h)
    # the gate behind: two logs on cross feet, braces, a beam, the word, snow
    X = 1.62
    for a in (-1, 1):
        put(roundlog((a * X, BACK, -.05), (a * X, BACK, BEAM_Z - .02), .105, 'log_b', f'pp{a}', 9, 1.4, up=(0, 1, 0), taper=.92, ld=.8)); H([(a * X, BACK - .42, .06), (a * X, BACK + .42, .06)], .15, .14, ('pf', a), 'beam_b', wane=(.02, .05))
        H([(a * X, BACK, BEAM_Z - .62), (a * (X - .50), BACK, BEAM_Z - .06)], .08, .10, ('pb', a), 'beam_c', caps=(False, False)); heap(a * X, BACK + .30, -.01, .34, .26, .15, f'ph{a}', 9); heap(a * (X - .05), BACK - .36, -.01, .24, .16, .07, f'pi{a}', 8)
        RM.lantern(a * X, BACK - .30, 2.02, 1.15); rod([(a * X, BACK, 2.52), (a * X, BACK - .30, 2.52), (a * X, BACK - .30, 2.36)], .011, a, 4)
        # a flag of the house on each side
        put(to(tube([(a * (X + .16), BACK + .05, BEAM_Z - .55), (a * (X + .26), BACK + .05, BEAM_Z + 1.05)], .020, 5, (False, True), up=(0, 1, 0)), 'plank', 'window', a, ld=.6).tint(1.2)); I(bx(.24, .06, .03).mv(a * (X + .12), BACK + .05, BEAM_Z - .40), a, 1.0); I(bx(.16, .06, .03).mv(a * (X + .12), BACK + .05, BEAM_Z - .08), a, 1.0)
        fw, fh = .92, .54
        for sd in (-1, 1):
            nx = 6; P = sheet(lambda u, v: (a * (X + .235 + fw * u - .03 * (1 - v)), BACK + .05 + .06 * math.sin(u * 6 + v) * u ** .6 + sd * .005, BEAM_Z + .46 + fh * v - .05 * u * u), nx, 2); q = P3(P.v, P.f, P.uv, sheet='HutProps', ang=80, ld=.6); uv = [(i / nx, j / 2) for i in range(nx + 1) for j in range(3)]
            q.t = [[win('flag', uv[i][0] if sd * a < 0 else 1 - uv[i][0], uv[i][1]) for i in f] for f in q.f]; q.c = [[(.5, .5, .5, .8 * uv[i][0]) for i in f] for f in q.f]; f = q.f[0]; n = (q.v[f[1]] - q.v[f[0]]).cross(q.v[f[2]] - q.v[f[0]]); (n.y * sd < 0) and RM.flip(q); put(q, 'Sway')
    H([(-X - .28, BACK, BEAM_Z + .06), (X + .28, BACK, BEAM_Z + .06)], .20, .20, 'pbeam', 'beam_a', wane=(.015, .05), ld=.9, seg=1.0)
    f, s = word('WINNERS', .36, .06, .025, .10); f2, s2 = solid2d([[(-1.18, -.05), (1.18, -.05), (1.10, .44), (-1.10, .44)]], 0, .05, .012); PT((f2 + s2).mv(0, BACK - .10, BEAM_Z + .17), (.075, .13, .29), 3, .4); PT(f.mv(0, BACK - .16, BEAM_Z + .185), (1.00, .72, .16), 1, .5); PT(s.mv(0, BACK - .16, BEAM_Z + .185), (.62, .16, .10), 2, .5, ld=.5)
    heap(0, BACK + .02, BEAM_Z + .60, 1.05, .07, .09, 'pw', 12); [heap(a * 1.52, BACK, BEAM_Z + .15, .32, .10, .10, f'pv{a}', 9) for a in (-1, 1)]
    # name boards on chains, one over each place, the winner's a little higher
    for place, cx, w, h in L.POD_STEPS:
        z = NAMES_Z + (.10 if place == 1 else -.02); sign(cx, z, .84, .20, ('pn', place))
        for a in (-1, 1): rod([(cx + a * .34, BACK - .10, z + .09), (cx + a * .34, BACK - .07, BEAM_Z - .02)], .007, a, 3, 1.1)
    # stumps for fourth to sixth, each with a number and a little name board on a stake
    for place, cx, fwd, h in L.POD_LOGS:
        y = -fwd; put(roundlog((cx, y, -.03), (cx, y, h), .34, 'bark', f'pl{place}', 16, 9, up=(0, 1, 0), wob=.05, taper=.97)); top = lathe([(.325, h - .012), (.33, h + .006), (.315, h + .015), (0, h + .015)], 18, .02, place).mv(cx, y); q = P3(top.v, top.f, top.uv, sheet='HutTimber', ang=40); q.t = [[win('end_log', .5 + (top.v[i].x - cx) / .70, .5 + (top.v[i].y - y) / .70) for i in f] for f in top.f]; q.c = [[(.52, .48, .43, .6)] * len(f) for f in top.f]; put(q)
        yy = y + .46; H([(cx, yy, -.04), (cx, yy, .92)], .06, .05, ('ps', place), up=(0, 1, 0), tint=.7, caps=(False, True)); H([(cx - .34, yy - .035, .80), (cx + .34, yy - .035, .80)], .030, .17, ('pq', place), tint=.30, wane=(.002, .004), wob=0, seg=9); H([(cx - .36, yy - .045, .705), (cx + .36, yy - .045, .705)], .05, .035, ('pr', place), tint=1.05, worn=1.4, seg=9)
        E = lathe([(.085, 0), (.085, .014), (.076, .020), (0, .020)], 16.0).rot('X', 90).mv(cx - .34, yy - .050, .80); PT(E, (.92, .90, .84), place, .5); numeral(str(place), .095, cx - .34, yy - .072, .80, NAVY, .004); heap(cx + .10, yy + .04, -.01, .20, .13, .08, f'pk{place}', 8)
def podium():
    n0 = {k: len(v) for k, v in K.G.items()}; build(); M = Matrix.Translation((L.PODIUM[0], L.PODIUM[1], .012)) @ Matrix.Rotation(math.radians(-90), 4, 'Z')
    for k, v in K.G.items():
        for p in v[n0.get(k, 0):]: p.x(M)
