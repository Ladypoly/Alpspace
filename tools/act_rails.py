"""Runaway Express: late: throw the old signal to clear, and a lost train breaks out of the mountainside, thunders down the left half of the run on rails that lay themselves, leaps over it and dives into the other side. Early: knock out the stakes of a log pile, and the logs come down broadside. Between them three small ones: the bell of the avalanche men, the hand car that crosses the broken trestle, the shift whistle of the roundhouse. blender -b --factory-startup --python tools/act_rails.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'Rails'; begin(); snow = Snow(NAME)
Z = 4790.; O = np.array([0., float(snow(0, Z)), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([-29., 4612.]); STAND = np.array([-37.5, float(snow(-37.5, 4614)), 4614]); YAW = 0.

def iron(n): return n.mix(n.ramp(n.noise(7., 7., .65), (.32, (.030, .032, .038)), (.56, (.075, .070, .068)), (.70, (.20, .085, .035))), (.42, .40, .38), n.edge(.04))
def lattice(n): return snowy(n, iron(n), .80)
def red(n): return n.mix(n.mix(n.ramp(n.noise(3.), (.3, (.42, .018, .012)), (.7, (.62, .035, .022))), (.16, .05, .03), n.ramp(n.noise(6., 8., .7), (.62, 0.), (.70, .8))), (.80, .35, .28), n.edge(.04))
def white(n): return n.mix(n.ramp(n.noise(3.), (.3, (.66, .64, .58)), (.7, (.84, .82, .76))), (.22, .11, .05), n.ramp(n.noise(6., 8., .7), (.62, 0.), (.72, .8)))
def brass(n): return n.mix(n.ramp(n.noise(5.), (.3, (.42, .22, .05)), (.7, (.78, .48, .13))), (1., .80, .42), n.edge(.04))
def stone(n):
    a = n.at((1, 1, 1)); v = n.node('TexVoronoi', 0, dict(feature='DISTANCE_TO_EDGE'), Vector=a, Scale=1.7); return snowy(n, n.mix(n.ramp(n.noise(4.), (.3, (.12, .115, .12)), (.7, (.32, .29, .27))), (.045, .04, .04), n.ramp(v, (.02, 1.), (.07, 0.))), .66)
def rock(n): return snowy(n, n.mix(n.ramp(n.noise(1.6, 8., .65), (.28, (.050, .046, .050)), (.55, (.16, .135, .125)), (.75, (.33, .27, .23))), (.50, .44, .40), n.math('MULTIPLY', n.edge(.12), .6)), .60)
IRON, LATT, RED, WHITE, BRASS, STONE, ROCK = [paint(*a) for a in (('iron', iron), ('lattice', lattice), ('red', red), ('white', white), ('brass', brass), ('stone', stone), ('rock', rock))]
LRED, LGREEN, LAMP, DARK = paint('lred', lambda n: ((1., .10, .05), 1.)), paint('lgreen', lambda n: ((.12, 1., .42), 1.)), paint('lamp', lambda n: ((1., .72, .34), 1.)), paint('dark', lambda n: (.004, .004, .006))

H = 8.6
def mast(): # a lattice mast with its lamp, a ladder and the lever frame
    P = []; w = lambda h: .62 - .034 * h
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P.append(flat(obj('leg', tube([(a * w(0) / 2, b * w(0) / 2, .3), (a * w(H) / 2, b * w(H) / 2, H)], .055, 4, True), LATT), 30))
    n = 11
    for k in range(n):
        h0, h1 = .5 + (H - .7) * k / n, .5 + (H - .7) * (k + 1) / n
        for f in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; a, b = c[f], c[(f + 1) % 4]; a, b = (a, b) if (k + f) % 2 else (b, a); P.append(obj('lace', tube([(a[0] * w(h0) / 2, a[1] * w(h0) / 2, h0), (b[0] * w(h1) / 2, b[1] * w(h1) / 2, h1)], .024, 3, False), LATT))
    P += [flat(obj('cap', box((.60, .60, .12), (0, 0, H + .02), .02), LATT), 30), obj('fin', lathe([(.16, H + .08), (.20, H + .2), (.09, H + .34), (.13, H + .46), (.17, H + .60), (.10, H + .76), (0, H + 1.05)], 12), BRASS)]
    P += [flat(obj('foot', box((1.9, 1.9, .9), (0, 0, .1), .10, 2), STONE), 30), flat(obj('foot2', box((1.35, 1.35, .5), (0, 0, .7), .08, 2), STONE), 30)]
    for s in (-.17, .17): P.append(obj('rail', tube([(s, .52, .6), (s, .36, H - .8)], .022, 4, False), IRON))
    for k in range(15): h = 1. + k * .48; y = np.interp(h, [.6, H - .8], [.52, .36]); P.append(obj('rung', tube([(-.17, y, h), (.17, y, h)], .016, 4, False), IRON))
    P += [flat(obj('house', box((.34, .30, .46), (.62, -.02, 7.15), .03), IRON), 30), obj('hood', lathe([(.27, 7.38), (.20, 7.46), (.07, 7.58), (.07, 7.68), (0, 7.70)], 10), IRON), obj('lens', lathe([(0, -.05), (.10, -.03), (.125, .0)], 12, False), LAMP)]; shift(P[-1], (.62, -.19, 7.15), Matrix.Rotation(math.pi / 2, 4, 'X')); shift(P[-2], (.62, -.02, 0))
    P += [flat(obj('frame', box((.16, .9, .95), (-.95 + q, -.75, 1.05), .03), IRON), 30) for q in (0, .46)] + [obj('quad', tube([(-.72, -.75 + .62 * math.sin(a), 1.35 + .62 * math.cos(a)) for a in np.linspace(-1.25, 1.25, 11)], .05, 6), BRASS), obj('wire', tube([(-.45, -.3, 1.2), (-.32, .0, 7.2), (.1, -.33, 7.55)], .016, 4, False), IRON)]
    for q in (.5, 1.): P.append(flat(obj('plate', box((.46, .05, .22), (-.72, -1.22, .65 + q * .42), .02), WHITE if q < 1 else BRASS), 30))
    m = obj('drift', lathe([(2.9, -.5), (2.5, .02), (1.8, .26), (.9, .42), (0, .5)], 22), paint('snowdrift', lambda n: n.ramp(n.noise(1.5), (.3, (.62, .70, .82)), (.7, (.86, .90, .96)))))
    for v in m.data.vertices: v.co.z *= 1 + .5 * math.sin(v.co.x * 1.7) * math.cos(v.co.y * 1.3)
    return join('mast', P + [m])
def arm(): # red with a white band, a round end, and the two glasses that slide before the lamp. Turns about its own origin; reaches to +x
    P = []; bar = [(.15, -.19), (3.1, -.21)] + [(3.52 + .44 * math.cos(a), .0 + .44 * math.sin(a)) for a in np.linspace(-2.6, 2.6, 17)] + [(3.1, .21), (.15, .19)]; P.append(flat(obj('bar', plate(bar, .07, .022), RED), 30)); P.append(flat(obj('band', plate([(1.1, -.13), (2.9, -.14), (2.9, .14), (1.1, .13)], .10, .02), WHITE), 30)); P.append(obj('eye', shift(obj('e', lathe([(.27, -.052), (.27, .052)], 18), WHITE), (0, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'X')).data, None) if False else shift(obj('eye', lathe([(.0, -.055), (.25, -.055), (.25, .055), (0, .055)], 18, False), WHITE), (3.52, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'X')))
    for x, z, m in ((.52, -.40, LRED), (.18, -.66, LGREEN)):
        P.append(shift(obj('rim', lathe([(.17, -.05), (.215, -.05), (.215, .05), (.17, .05)], 16, False), IRON), (x, 0, z), Matrix.Rotation(math.pi / 2, 4, 'X'))); P.append(shift(obj('glass', lathe([(.0, -.045), (.12, -.03), (.175, .0), (.12, .03), (0, .045)], 16, False), m), (x, 0, z), Matrix.Rotation(math.pi / 2, 4, 'X')))
    P += [flat(obj('spec', plate([(-.16, -.16), (.16, -.16), (.40, -.30), (.34, -.62), (.10, -.52), (-.10, -.55)], .05, .015), IRON), 30), shift(obj('hub', lathe([(0, -.17), (.10, -.16), (.13, -.08), (.13, .08), (.10, .16), (0, .17)], 12, False), BRASS), (0, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'X'))]
    return join('arm', P)
def lever(): # one man high, with the round weight, half red and half white
    P = [obj('bar', tube([(0, 0, 0), (0, 0, 1.2), (0, 0, 2.25)], [.055, .05, .042], 8), IRON), obj('grip', lathe([(.0, 2.2), (.055, 2.22), (.07, 2.45), (.055, 2.68), (0, 2.72)], 10), BRASS)]
    for s, m in ((1, RED), (-1, WHITE)):
        bm = lathe([(0, -.12), (.33, -.12), (.36, -.08), (.36, .08), (.33, .12), (0, .12)], 22, False); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x * s < 0], context='FACES'); P.append(flat(shift(obj('weight', bm, m), (0, 0, 1.25), Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Rotation(math.pi / 2, 4, 'Z')), 40))
    return join('lever', P)
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')
BARK = paint('bark', lambda n: n.mix(n.ramp(n.noise(5., 9., .72, n.at((.35, 2.2, 2.2))), (.28, (.040, .022, .014)), (.55, (.17, .095, .055)), (.75, (.33, .21, .13))), (.62, .44, .28), n.math('MULTIPLY', n.edge(.05), .6))); CUT = paint('cut', lambda n: n.mix((.92, .62, .30), (.55, .27, .09), n.ramp(n.math('SINE', n.math('MULTIPLY', n.node('VectorMath', 1, dict(operation='LENGTH'), _0=n.at((0, 1, 1))), 34.)), (.2, 0.), (.9, 1.)))); PLANK = paint('plank', lambda n: snowy(n, n.ramp(n.noise(4., 7., .6, n.at((2.5, .5, 2.5))), (.3, (.085, .050, .030)), (.7, (.30, .19, .11))), .72))
LR, LL = .95, 9. # a log: how thick, how long
def log():
    r = np.random.default_rng(3); xs = np.linspace(-LL / 2, LL / 2, 6); P = [obj('bark', tube([(x, .06 * math.sin(x), .05 * math.cos(x * 1.3)) for x in xs], [LR * (1.04 - .02 * k) for k in range(6)], 14, False), BARK)]
    for s_ in (1, -1): e = lathe([(LR * .99, 0), (LR * .55, .03), (0, .04)], 14, False); P.append(shift(obj('end', e, CUT), (s_ * LL / 2, .06 * math.sin(s_ * LL / 2), .05 * math.cos(LL * .65)), Ry(90 * s_)))
    for x, a, l in ((-2.6, 40, .5), (1.1, 200, .65), (3.0, 300, .45)): P.append(shift(obj('stub', lathe([(.24, 0), (.19, LR + l), (0, LR + l + .02)], 7, False), BARK), (x, 0, 0), Rx(a)))
    return join('log', P)
def split(): # what a log leaves
    return join('split', [obj('b', tube([(-1.6, 0, 0), (0, .1, .06), (1.5, 0, 0)], [.55, .62, .4], 6), BARK), obj('c', tube([(-1.75, .14, .12), (0, .22, .2), (1.7, .12, .1)], [.40, .46, .2], 5), CUT)])
SLOPE = math.radians(15); skidh = lambda y: 3.4 - math.tan(SLOPE) * (y + 5) # the beams the logs lie on, along the run
def skid():
    P = []
    for x in (-2.7, 2.7):
        P.append(flat(obj('beam', tube([(x, -6.2, skidh(-6.2) - .3), (x, 5.2, skidh(5.2) - .3)], .30, 4), PLANK), 30))
        for y in (-5.4, -1.6, 2.2): P += [flat(obj('leg', tube([(x + k, y, -.6), (x, y, skidh(y) - .3)], .19, 4, False), PLANK), 30) for k in (-.9, .9)]
        P.append(flat(obj('brace', tube([(x, -5.4, .4), (x, 2.0, skidh(2.2) - .5)], .13, 4, False), PLANK), 30))
    P += [flat(obj('tie', tube([(-3.4, y, h), (3.4, y, h)], .16, 4), PLANK), 30) for y, h in ((-5.4, 1.2), (2.2, .7), (-1.6, 1.5))]
    P += [flat(obj('post', tube([(-5.6, 3.4, -.4), (-5.6, 3.4, 5.2)], .16, 6), PLANK), 30), flat(obj('sign', box((3.4, .16, 1.7), (-5.6, 3.25, 5.3), .06, 1), WHITE), 30), flat(obj('rimt', box((3.6, .2, .16), (-5.6, 3.25, 6.2), .03, 1), RED), 30), flat(obj('rimb', box((3.6, .2, .16), (-5.6, 3.25, 4.4), .03, 1), RED), 30)] + [shift(obj('ring', lathe([(.50, 0), (.34, .05), (0, .06)], 12, False), CUT), (-5.6 + dx, 3.14, 5.3 + dz), Rx(90)) for dx, dz in ((-.58, -.3), (.58, -.3), (0, .52))]
    m = obj('drift', lathe([(6.2, -.6), (5.0, .05), (3., .34), (0, .5)], 20), bpy.data.materials['snowdrift'])
    for v in m.data.vertices: v.co.z *= 1 + .4 * math.sin(v.co.x * .9) * math.cos(v.co.y * .7)
    return join('skid', P + [m])
def stake(): return join('stake', [flat(obj('s', tube([(0, 0, -.3), (0, 0, 3.7)], [.24, .19], 6), RED), 30), flat(obj('b', tube([(0, 0, 2.4), (0, 0, 3.0)], [.235, .225], 6), WHITE), 30)])
PIECE = 8.
def piece(): # of the rails that lay themselves, along the way it lies
    P = [flat(obj('rail', tube([(x, -PIECE / 2, .16), (x, PIECE / 2, .16)], .15, 4), IRON), 30) for x in (-.78, .78)]; return join('piece', P + [flat(obj('tie', tube([(-1.75, y, -.10), (1.75, y, -.10)], .24, 4), PLANK), 30) for y in (-3., -1., 1., 3.)])
def mouth(): # a hole torn into the mountain: black inside, broken rock all round. Looks along +x
    P = [shift(obj('hole', lathe([(3.3, 0), (2.4, .10), (0, .18)], 14, False), DARK), (0, 0, 0), Matrix.Rotation(math.pi / 2, 4, 'Y'))]; r = np.random.default_rng(5); n = 11
    for k in range(n): a = 2 * math.pi * k / n; s = r.uniform(1.5, 2.6); P.append(shift(flat(obj('r', chunk((s * 1.5, s * 1.15, s), 60 + k, .3, 13), ROCK), 25), (r.uniform(-.5, .5), 3.75 * math.cos(a), 3.75 * math.sin(a)), Matrix.Rotation(-a, 4, 'X') @ Matrix.Rotation(r.uniform(-.5, .5), 4, 'Y')))
    for y in (-.75, .75): P.append(obj('rail', tube([(-2, y, -1.75), (1.6, y, -1.8), (3.4, y * 1.05, -2.3 + .3 * y), (4.6, y * 1.4, -3.5 + .8 * y)], .085, 5), IRON))
    for x in (.4, 1.6, 2.8): P.append(flat(obj('sleeper', box((.28, 2.5, .2), (x, 0, -2.02 - .10 * max(0, x - 1.6) ** 2), .03, 1, Matrix.Rotation(r.uniform(-.2, .2), 4, 'Z')), paint(f'w{x}', lambda n: snowy(n, n.ramp(n.noise(5., 6., .6, n.at((1, .1, 1))), (.3, (.03, .02, .014)), (.7, (.14, .09, .055))), .7))), 30))
    return join('mouth', P)
# --- three small ones on the long way between ---
SNOW = paint('lump', lambda n: n.ramp(n.noise(2.2, 6., .6), (.3, (.60, .69, .82)), (.7, (.90, .93, .97))))
def belfry(): # four posts under a little roof, with a drift round its feet
    P = [flat(obj('post', tube([(x * 1.05, y * 1.05, -.6), (x * .72, y * .72, 4.3)], .12, 4), PLANK), 30) for x in (-1, 1) for y in (-1, 1)] + [flat(obj('beam', tube([(-1.1, y, 4.2), (1.1, y, 4.2)], .11, 4), PLANK), 30) for y in (-.72, 0, .72)] + [flat(obj('low', tube([(x, -.98, .9), (x, .98, .9)], .08, 4), PLANK), 30) for x in (-.98, .98)]
    for s in (-1, 1): P.append(flat(shift(obj('roof', box((1.75, 2.5, .10), (0, 0, 0), .02, 1), PLANK), (s * .68, 0, 4.86), Ry(s * 38)), 30)); P.append(flat(shift(obj('lid', box((1.8, 2.6, .24), (0, 0, .16), .10, 2), SNOW), (s * .68, 0, 4.86), Ry(s * 38)), 50))
    m = obj('drift', lathe([(2.7, -.5), (2.2, .02), (1.4, .26), (0, .36)], 18), bpy.data.materials['snowdrift']); return join('belfry', P + [m])
def bell(): return join('bell', [obj('b', lathe([(.10, 0), (.24, -.06), (.31, -.30), (.38, -.62), (.54, -.86), (.56, -.94), (.48, -.94), (.33, -.62), (.0, -.20)], 22, False), BRASS), obj('c', lathe([(0, -1.12), (.09, -1.06), (.09, -.96), (.03, -.88), (.03, -.3), (0, -.3)], 8, False), IRON), flat(obj('y', box((.9, .16, .16), (0, 0, .06), .03, 1), PLANK), 30)])
def car(): # a hand car: planks on four wheels, the crew's crate, a lantern
    P = [flat(obj('deck', box((1.9, 2.7, .14), (0, 0, .78), .02, 1), PLANK), 30)] + [flat(obj('sill', box((.16, 2.9, .22), (x, 0, .60), .02, 1), RED), 30) for x in (-.72, .72)] + [flat(obj('stand', tube([(x, y, .84), (0, 0, 1.72)], .055, 5), IRON), 30) for x in (-.34, .34) for y in (-.5, .5)]
    P += [flat(obj('crate', box((.7, .55, .5), (.45, -.98, 1.1), .03, 1), WHITE), 30), obj('lamp', lathe([(0, .86), (.13, .86), (.14, .92), (.11, .96), (.11, 1.2), (.15, 1.24), (.05, 1.36), (0, 1.38)], 10), LAMP)]; shift(P[-1], (-.62, 1.05, 0)); return join('car', P)
def wheel(): return shift(join('wheel', [obj('w', lathe([(0, -.05), (.28, -.05), (.30, -.02), (.40, -.03), (.40, .05), (.44, .05), (.44, .08), (0, .08)], 18, False), IRON), obj('h', lathe([(.07, -.09), (.07, .11), (0, .11)], 8, False), BRASS)]), (0, 0, 0), Ry(90))
def pump(): return join('pump', [flat(obj('b', tube([(0, -1.25, 0), (0, 0, .10), (0, 1.25, 0)], .055, 5), IRON), 30)] + [obj('g', tube([(-.52, y, 0), (.52, y, 0)], .045, 6), RED) for y in (-1.25, 1.25)])
def pipe(): # a standpipe with a brass whistle, its valve and a board
    P = [obj('p', lathe([(.26, -.4), (.26, .5), (.17, .56), (.15, 2.9), (.20, 2.94), (.20, 3.04), (.10, 3.08), (.09, 3.3)], 12), IRON), obj('w', lathe([(.09, 3.3), (.22, 3.34), (.22, 3.46), (.12, 3.50), (.12, 3.58), (.24, 3.62), (.25, 4.25), (.17, 4.40), (.05, 4.44), (.05, 4.56), (0, 4.58)], 16), BRASS)] + [flat(obj('b', box((1.9, .10, .8), (0, -.24, 1.75), .03, 1), RED), 30), flat(obj('b2', box((1.6, .06, .5), (0, -.30, 1.75), .02, 1), WHITE), 30)]
    P.append(obj('drift', lathe([(2.4, -.5), (1.9, .02), (1.1, .24), (0, .34)], 16), bpy.data.materials['snowdrift'])); return join('pipe', P)
def valve(): return join('valve', [shift(obj('r', tube([(.34 * math.cos(a), 0, .34 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 15)], .035, 5, False), RED), (0, 0, 0))] + [obj('s', tube([(-.33 * math.cos(a), 0, -.33 * math.sin(a)), (.33 * math.cos(a), 0, .33 * math.sin(a))], .028, 4, False), RED) for a in (0, 1.05, 2.1)] + [obj('ax', tube([(0, -.05, 0), (0, .35, 0)], .04, 6), BRASS)])
P = dict(mast=mast(), belfry=belfry(), bell=bell(), car=car(), wheel=wheel(), pump=pump(), pipe=pipe(), valve=valve(), lump=flat(obj('lump', chunk((2.0, 1.7, 1.5), 91, .22, 12), SNOW), 40), arm=arm(), lever=lever(), log=log(), split=split(), skid=skid(), stake=stake(), piece=piece(), mouth=mouth(), **{f'rock{k}': flat(obj(f'rock{k}', chunk((2.2, 1.8, 1.6), 80 + k, .3, 15), ROCK), 25) for k in range(4)}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(log=1.1, split=.6, skid=.45, stake=.7, piece=.6, mast=.75, arm=1.3, lever=1., mouth=.55, belfry=.5, bell=1., car=.9, wheel=1., pump=1., pipe=.8, valve=1., lump=.6, **{f'rock{k}': .7 for k in range(4)}), ao=.75, reach=1.2); im2 = bpy.data.images.load(f'{ROOT}/Assets/Alpspace/Rails/Train.png'); im2.alpha_mode = 'CHANNEL_PACKED'; SECOND[0] = im2

# --- the signal: 0 the lever goes over, the arm jumps up to clear; near 24 it falls back ---
trigger = Show(25, 10); t = trigger.t; go = np.where(t < 20, 1 - np.exp(-t * 5.5) * np.cos(t * 13), np.exp(-(t - 23.3).clip(0) * 6) * np.cos((t - 23.3).clip(0) * 15)); still = trigger.bones(np.zeros((trigger.n, 3))); one = lambda p: np.tile(np.array(p, float), (trigger.n, 1))
trigger.put(P['mast'], still); trigger.put(P['arm'], trigger.bones(one((.10, 7.55, -.42)), 1, quat((0, 0, 1), 45 * go))); trigger.put(P['lever'], trigger.bones(one((-.72, 1.05, -.75)), 1, quat((1, 0, 0), 38 - 76 * np.clip(go, 0, 1.03))))

# --- the train ---
A_ = Stage(NAME, O, TRIG, snow, 12.6, 20, mark=(1., .12, .0), lit=(1., .16, .0)); S, soft, danger = A_.S, A_.soft, A_.danger; t = S.t; T0, PACE = 1.55, 41.
pts = np.array([(-125, 4700), (-86, 4714), (-62, 4726), (-44, 4743), (-32, 4766), (-26, 4792), (-20, 4816), (-10, 4840)], float); k_ = np.r_[0, np.cumsum(np.hypot(*np.diff(pts, axis=0).T))]; run_ = np.arange(0, k_[-1], .5); xz = np.stack([curve(k_, pts[:, 0], run_), curve(k_, pts[:, 1], run_)], -1); iA = int(np.argmax(xz[:, 0] > -78)); gy = np.asarray(ground(xz[:, 0] - O[0], xz[:, 1] - O[2]), float); gy[:iA + 12] = gy[iA + 12]
gy = np.array([gy[max(0, i - 8):i + 9].max() for i in range(len(gy))]); gy = np.convolve(np.pad(gy, 12, 'edge'), np.ones(25) / 25, 'valid') + .30; land_ = np.column_stack([xz[:, 0] - O[0], gy, xz[:, 1] - O[2]]) # over the snow
A, L_ = land_[iA], land_[-1]; bx, bz = 80., 4912.; B = np.array([bx, float(ground(bx, bz - O[2])) + 1.5, bz - O[2]]); w0_ = xz[-1] - xz[-20]; w0_ = w0_ / np.linalg.norm(w0_); FLY = float(np.hypot(B[0] - L_[0], B[2] - L_[2])) * 1.06 / PACE; G_ = 9.5
u = np.linspace(0, 1, 260); h0, h1 = np.array([w0_[0], w0_[1]]) * PACE * FLY, np.array([1., .62]) / math.hypot(1, .62) * PACE * FLY; a3 = lambda p, m0, m1, q: (2 * u ** 3 - 3 * u ** 2 + 1) * p + (u ** 3 - 2 * u ** 2 + u) * m0 + (-2 * u ** 3 + 3 * u ** 2) * q + (u ** 3 - u ** 2) * m1; air = np.stack([a3(L_[0], h0[0], h1[0], B[0]), L_[1] + (B[1] - L_[1]) * u + .5 * G_ * FLY ** 2 * u * (1 - u), a3(L_[2], h0[1], h1[1], B[2])], -1); d_ = air[-1] - air[-2]; d_ /= np.linalg.norm(d_); path = np.concatenate([land_, air[1:], air[-1] + d_ * np.arange(1, 90)[:, None]])
far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; at = lambda d: np.stack([np.interp(d, far, path[:, k]) for k in range(3)], -1); s0, sL, s1 = far[iA], far[len(land_) - 1], far[len(land_) + 258]; speed = PACE; nose = s0 + (t - T0) * speed; TL, T1 = T0 + (sL - s0) / speed, T0 + (s1 - s0) / speed
over = at(np.linspace(sL + 14, s1 - 25, 60)); i_, j_ = [np.clip(((c - g_[0]) / 2).round().astype(int), 0, len(g_) - 1) for c, g_ in ((xz[iA:, 1], snow.z), (xz[iA:, 0], snow.x))]; stand_ = [np.nanmax(np.stack([(snow.top - snow.h)[i_, np.clip(j_ + q, 0, len(snow.x) - 1)] for q in (-1, 0, 1)]), 0)][0]; print('in its way:', [(round(float(a)), round(float(b)), round(float(h), 1)) for (a, b), h in zip(xz[iA:], stand_) if h > .8][::4])
print('train: leaps at', round(TL, 1), 'in at', round(T1, 1), 'lowest over the run', round(float((over[:, 1] - ground(over[:, 0], over[:, 2])).min()), 1), 'highest', round(float((over[:, 1] - ground(over[:, 0], over[:, 2])).max()), 1))
def train_mesh():
    was = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f'{ROOT}/Assets/Alpspace/Rails/RailsTrain_express_mid.fbx'); o = next(q for q in bpy.data.objects if q not in was and q.type == 'MESH'); me = o.data; k = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['Kind'].data.foreach_get('uv', k); vi = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); x = np.abs(co.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T)[:, 0]; g = o.vertex_groups.new(name='thin'); still = np.ones(len(me.vertices), bool); still[vi[np.round(k[::2]) > 0]] = False; g.add(np.where(still & (x < 13.75))[0].tolist(), 1., 'REPLACE'); modify(o, 'DECIMATE', ratio=.72, vertex_group='thin'); me = o.data  # seen for a moment only
    me.calc_loop_triangles(); L = len(me.loops)
    def get(what, name, n, m=L): a = np.empty(m * n, 'f'); what.foreach_get(name, a); return a.reshape(m, n).astype(float)
    W = np.array(o.matrix_world); co = get(me.vertices, 'co', 3, len(me.vertices)) @ W[:3, :3].T + W[:3, 3]; vi = np.empty(L, 'i'); me.loops.foreach_get('vertex_index', vi); nn = get(me.corner_normals, 'vector', 3) @ np.linalg.inv(W[:3, :3]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); nn[(~np.isfinite(nn)).any(1) | (np.abs(nn).sum(1) < .5)] = (0, 0, 1); uv, turn, kind = [get(me.uv_layers[k].data, 'uv', 2) for k in ('UVMap', 'Turn', 'Kind')]; ca = me.color_attributes['Col']; col = get(ca.data, 'color', 4)[vi] if ca.domain == 'POINT' else get(ca.data, 'color', 4); tt = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('loops', tt); v = co[vi]; bpy.data.objects.remove(o)
    return v[:, [0, 2, 1]] * [-1, 1, -1], nn[:, [0, 2, 1]] * [-1, 1, -1], uv, col[:, :3], turn, kind, tt.reshape(-1, 3)[:, ::-1]  # as Unity has it: x ahead, y up, z across
v, n, uv, col, turn, kind, tri = train_mesh(); print('train', len(tri), 'tris, wheels at', v[:, 1].min().round(2), 'top', v[:, 1].max().round(2)); hid = np.round(np.unique(kind[:, 0])); mid = -v[tri].mean(1)[:, 0];  # nobody comes nearer than 17 m: the smallest faces go
cars = [(-1., 13.75), (13.75, 21.1), (21.1, 36.4), (36.4, 51.7)]
print('kinds', hid, 'kind.y', {int(k): np.unique(np.round(kind[np.round(kind[:, 0]) == k, 1], 2))[:6].tolist() for k in hid})
here = ((nose > s0 - 20) & (nose < s1 + 62)).astype(float)
for ci, (a, b) in enumerate(cars):
    m = (mid >= a) & (mid < b); use, inv = np.unique(tri[m], return_inverse=True); V, N_, K, C = v[use], n[use], kind[use], turn[use]; half = (a + b) / 2; front, back = at(nose - max(a, 0) - 2), at(nose - b + 2); q = look(front - back); sway = quat((0, 0, 1), (3.5 * np.sin(t * 5 + ci * 1.4) + (0, -5, 7, -8)[ci] * smooth(T0, T1, nose * 0 + t))); q = qmul(q, sway); p = (front + back) / 2; Q = qmul(q, quat((0, 1, 0), -90))  # ahead is z on the path
    print('car', ci, int(m.sum()), 'tris', (-V[:, 0]).min().round(2), (-V[:, 0]).max().round(2)); pivot = np.array([-half, 0, 0]); body = S.bones(p - qrot(Q, np.tile(pivot, (S.n, 1))), here, Q, p); bone = np.zeros((len(V), 4)); bone[:, 0] = bone[:, 1] = body; base = np.array(S.pos[body])[:, :3]; roll = lambda r: -(nose * .5) / r
    kk = np.round(K[:, 0]).astype(int); wheels = {}
    for i in np.where((kk == 1) | (kk == 4))[0]: wheels.setdefault((kk[i] == 4 and V[i, 2] < 0, round(C[i, 0], 1), round(C[i, 1], 1), round(max(K[i, 1], .05), 2)), []).append(i)
    if len(wheels) > 14: print('wheels', len(wheels), list(wheels)[:20])
    for (side, x, y, r), ids in wheels.items():
        w = quat((0, 0, 1), np.degrees(roll(r) + (math.pi / 2 if side else 0))); c0 = np.array([C[ids, 0].mean(), C[ids, 1].mean(), 0]);  QQ = qmul(Q, w); k = S.bones(base + qrot(Q, np.tile(c0, (S.n, 1))), here, QQ, p); V[ids] -= c0;  # it spins fast: its own middle must be the bone's
        bone[ids, 0] = bone[ids, 1] = k
    for side in (0, 1):
        for y in np.unique(np.round(K[kk > 1][:, 1], 2)) if (kk > 1).any() else ():
            ids = np.where((kk > 1) & (kk != 4) & ((V[:, 2] < 0) == bool(side)) & (np.abs(K[:, 1] - y) < .006))[0]
            if not len(ids): continue
            an = roll(.92) + (math.pi / 2 if side else 0); off = np.stack([np.cos(an) * y, np.sin(an) * y, 0 * an], -1); flat_ = off * [1, 0, 0]; k2, k3 = S.bones(base + qrot(Q, off), here, Q, p), S.bones(base + qrot(Q, flat_), here, Q, p); g = kk[ids]; wgt = np.where(g == 2, 0., np.where(g == 5, 1 - np.clip((C[ids, 0] + 3.27 - V[ids, 0]) / 3.27, 0, 1), 1.)); bone[ids, 0] = k2; bone[ids, 1] = k3; bone[ids, 2] = wgt
    S.raw(V, N_, uv[use], col[use], inv.reshape(-1, 3), bone, 1)
# the mountains open, and close again
def tear(p, side, t0, end, seed, n, power):
    r = np.random.default_rng(seed); g = pop(t, t0, .28, .25) * (1 - smooth(end, end + 1.2, t)); S.put(P['mouth'], S.bones(p + np.array([side * .9, 0, 0]), g * 1.12, quat((0, 1, 0), 22 if side > 0 else 205)))
    v = np.stack([side * r.uniform(3, 17, n) * power, r.uniform(1, 12, n) * power, r.normal(0, 6, n)], -1); b = fall(S, p + np.stack([np.full(n, side * 1.), r.uniform(-2.5, 3, n), r.uniform(-3, 3, n)], -1), v, t0 + r.uniform(0, .2, n), floor=ground, gone=end - .4 + r.uniform(0, .8, n), lane=lambda x, z: abs(x + O[0] - snow.mid(z + O[2])) < 26)
    for k in range(n): S.put(P[f'rock{k % 4}'], b + k, scale=r.uniform(.35, 1.05) if k > 3 else 1.3)
tear(A + [0, 1.9, 0], 1, T0 - .2, 10.2, 3, 18, 1.); tear(B + [0, 1.5, 0], -1, T1 - .12, 11., 4, 14, .85)
for p, side, t0, n_ in ((A, 1, T0 - .2, 15), (B, -1, T1 - .1, 14)):
    for k in range(n_): a = rng.uniform(0, 2 * math.pi); far_ = k % 3; soft.add(p + [side * 1.5, 1.8 * math.sin(a), 2.4 * math.cos(a)], (side * rng.uniform(4, 17) * (1.2 if far_ == 0 else .6), rng.uniform(1, 9) + 3 * math.sin(a), rng.uniform(-8, 8)), t0 + rng.uniform(0, .3), rng.uniform(2.2, 3.6), 2.8, rng.uniform(9, 15), 1.3, 2.2, 0, 0, (.93, .92, .95) if k % 4 else (.62, .55, .52), .9)
stack = lambda tt, along, up: at(np.interp(tt, t, nose) - along) + [0, up, 0]
for k in range(24): tt = T0 + .15 + k * (T1 - T0) / 24; p = stack(tt, 3.1, 4.9); d = (at(np.interp(tt, t, nose) + 1) - at(np.interp(tt, t, nose) - 1)) / 2; soft.add(p, d * speed * .30 + [0, 5.5, rng.uniform(-1, 1)], tt, rng.uniform(1.7, 2.4), 1.5, rng.uniform(6, 8.5), 1.6, -1.5, 0, 0, (.97, .93, .90) if k % 3 else (.60, .56, .56), .85)
# --- the rails lay themselves before it, on a lit track; sparks and snow under the wheels ---
n_ = int((sL - s0 - 4) / PIECE); ends = s0 + 4 + PIECE * (np.arange(n_) + .5); there = .12 + .05 * np.arange(n_)
for d, t0 in zip(ends, there): c = at(d); q = look(at(d + 3) - at(d - 3)); up = pop(t, t0, .3, .3) * (1 - smooth(9.6 + t0, 10.4 + t0, t)); S.put(P['piece'], S.bones(c + np.stack([0 * t, -.22 + 2.6 * np.sin(np.pi * np.clip((t - t0) / .34, 0, 1)), 0 * t], -1), up, q))
d = np.arange(s0 + 3, sL - 3, 1.); w_ = at(d); soft.path(w_[:, 0], w_[:, 2], T0 + (d - s0) / speed, A_.ground, 8., None, 52 / speed + .3, A_.lit, .90, .08)
for k in range(7): d = nose - 3.6 - 7.6 * k; on_ = t[(d > s0 + 9) & (d < sL)]; danger.add(t, at(d) + [0, 1.2, 0], 4.1, max(1.45, float(on_[0])), float(on_[-1]), 'WRONG TRACK!', .15, high=5.4, push=8.8, drain=.15, every=.2)
for k in range(9): q = T0 + .5 + k * .42; d = s0 + (q - T0) * speed - 6; side = 1 if k % 2 else -1; e = at(d + 1) - at(d - 1); f = np.array([e[2], 0, -e[0]]) / np.hypot(e[0], e[2]) * side; [soft.add(at(d) + f * 2., f * 9 + [0, 7, 0] + e * 3, q, 1.5, 2.6, 9., 1.3, 4., 0, 0, (.93, .96, 1.), .85) for _ in (0,) if d < sL]
flash(soft, A + [6, 4, 3], T0 - .15, 34, (1., .70, .30), .5); soft.lay('shock', (A[0] + 14, A[2] + 9), 18, T0 - .1, T0 + .7, A_.ground, tint=(1., .72, .35)); flash(soft, B + [-6, 4, 0], T1 - .1, 34, (1., .70, .30), .5)
# the hole goes on throwing rocks at whoever comes after
r = np.random.default_rng(12)
for k, (z, aside, hit) in enumerate(((4700, 8, 3.5), (4728, -6, 4.5), (4714, 15, 5.2), (4810, -14, 4.9), (4776, -12, 6.9), (4794, 9, 7.7), (4868, -1, 6.4))): A_.lob(P[f'rock{k % 4}'], A + [3, 4, 2], A_.line(z, aside), z, hit, 1.75, 4.4, 2.8 if k in (3, 6) else r.uniform(1.5, 1.9), say='ROCKED!', lie=2.3 if k in (3, 6) else 1.6, trail=(.62, .55, .52), light=1., boom=1.1, fire=(1., .62, .25))
A_.struck(tint=(1., .5, .2)); danger.report()
# --- early on the run: the log pile ---
TRIG2 = np.array([-12., 318.]); STAND2 = np.array([-25., float(snow(-25., 329.)), 329.]); YAW2 = 14.; O2 = np.array([4., float(snow(4., 430.)), 430.]); B_ = Stage(NAME, O2, TRIG2, snow, 12., 20, mark=(1., .12, .0), lit=(1., .16, .0)); C = B_.S; r = B_.r
T2 = Show(25, 10); tt = T2.t; one2 = lambda p: np.tile(np.array(p, float), (T2.n, 1)); T2.put(P['skid'], T2.bones(one2((0, 0, 0)))); fallen = pop(tt, 0, .4, .2) * (1 - smooth(22.6, 23.4, tt))
for x in (-2.7, 2.7): T2.put(P['stake'], T2.bones(one2((x, skidh(4.4) - .2, 4.4)), 1., quat((1, 0, 0), 12 + 96 * fallen)))
for k, (y, row, wait) in enumerate(((2.9, 0, 0), (1., 0, .15), (-.9, 0, .3), (-2.8, 0, .55), (-4.7, 0, .9), (1.95, 1, .22), (.05, 1, .42), (-1.85, 1, .75), (-3.75, 1, 1.1), (1., 2, .5), (-.9, 2, .95))):
    go_ = 9 * np.maximum(tt - wait, 0) ** 1.6; q = np.minimum(y + go_, 5.4); high_ = LR + row * 1.68 * (1 - smooth(wait, wait + .5, tt)); T2.put(P['log'], T2.bones(np.stack([.12 * (k % 3 - 1) + 0 * tt, skidh(q) + high_, q], -1), np.where(y + go_ < 5.4, 1., 0.) + pop(tt, 21. + .12 * k, .5), quat((1, 0, 0), np.degrees(go_ / LR) + 70 * k)))
y_ = math.radians(YAW2); out = STAND2 + np.array([math.sin(y_) * 5.6, 2.4, math.cos(y_) * 5.6]) - O2
for k, (lane, t0, pace) in enumerate(zip((-4, 14, -18, 6, 22, -10, 2, 15), (.10, .32, .55, 1.0, 1.6, 2.3, 3.0, 3.8), (26, 25, 24, 20, 19, 18.5, 18, 18))):
    pos, end = B_.roller(P['log'], LR, lane, t0, out, 362 + 3 * (k % 3), pace, 556 - 6 * (k % 4), 10. + .1 * k, 'LOGGED!', wide=LL + 1, weave=2., hop=.8, real=False, shatter=[P['split']], puffs_=k % 2 == 0, rush=6.)
    v_ = np.gradient(pos, axis=0); v_[:, 1] = 0; v_ /= np.maximum(np.linalg.norm(v_, axis=1, keepdims=True), 1e-6); side = np.stack([v_[:, 2], 0 * v_[:, 0], -v_[:, 0]], -1)
    for a in (-3.1, 0., 3.1): B_.danger.add(C.t, pos + side * a, 1.9, max(1.25, t0 + .95), end, 'LOGGED!', 0., high=LR + .5, push=8., drain=.12, every=.3)
flash(B_.soft, out, .05, 20, (1., .72, .3), .45); burst(B_.soft, out - np.array([0, 2, 0]), .1, 5, 4, 12, 7, 8, 1.6); B_.struck(tint=(1., .5, .2)); B_.danger.report()

# --- the three small ones ---
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'slopes')); import runaway_express as E
cx, base = lambda z: float(E.centre(z)), lambda z: float(E.base(z)); deck = {d['id']: d for d in E.DECKS}; bay = lambda z: np.array([cx(z) + 6.4, float(deck['gallery']['y'](z)) + .5, z]); COLD = (.72, .86, 1.); PUFF = (.95, .97, 1.)
def side_of(z, u): x = cx(z) + u; return np.array([x, float(snow(x, z)), z])
# the bell of the avalanche men: the snow comes off the gallery's roof, bay after bay, as fast as a rider goes
TRIG3 = np.array([cx(1424) - 1., 1424.]); STAND3 = side_of(1427, 18.); O3 = np.array([cx(1600), float(snow(cx(1600), 1600)), 1600.]); G_3 = Stage(NAME, O3, TRIG3, snow, 12., 20, mark=(1., .12, .0), lit=(1., .16, .0)); r = G_3.r
T3 = Show(25, 10); tt = T3.t; hold_ = lambda p, T=None: np.tile(np.array(p, float), ((T or T3).n, 1)); T3.put(P['belfry'], T3.bones(hold_((0, 0, 0)))); T3.put(P['bell'], T3.bones(hold_((0, 3.95, 0)), 1, quat((1, 0, 0), 52 * np.sin(tt * 6.2) * np.exp(-tt / 5.5) * smooth(0, .25, tt))))
for k, z in enumerate(np.arange(1492, 1742, 9.6)):
    t0 = .7 + (z - 1492) / 33.; a = bay(z) - O3
    G_3.soft.add(a, (-3.4, .8, 6), t0, 1.7, 3.0, 8.0, .5, 8., .05, 0, PUFF, .95); G_3.soft.add(a + [-1., -1.4, 3], (-4.6, 0, 7), t0 + .12, 1.9, 2.4, 9.0, .6, 6.5, .04, 0, PUFF, .9)
    if k % 2 == 0: f = np.array([a[0] - 3.4, 0, a[2] + 7]); f[1] = float(G_3.ground(f[0], f[2])) + .6; burst(G_3.soft, f, t0 + 1.05, 3, 3.4, 9., 5, 6, 1.8, alpha=.85)
for k, (z, u) in enumerate(((1530, -3), (1562, -11), (1592, 0), (1626, -8), (1656, -15), (1688, -2), (1722, -9))): G_3.lob(P['lump'], bay(z - 7) - O3, cx(z) + u, z, max(3.0, 1.9 + (z - 1492) / 33.), 1.15, 3.4, r.uniform(1.0, 1.35), 13., say='SNOWED IN!', lie=1.5, push=6.5, drain=.08, fire=COLD, boom=.6, light=1.)
G_3.struck(12, tint=(1., .8, .45)); G_3.danger.report()
# the hand car: it takes the trestle, hops over the gap and stops in the snow behind it
TRIG4 = np.array([cx(2460) - 12., 2460.]); STAND4 = side_of(2462, -24.); O4 = np.array([cx(2700) - 12, float(snow(cx(2700) - 12, 2700)), 2700.]); H_ = Stage(NAME, O4, TRIG4, snow, 17., 20, mark=(1., .12, .0), lit=(1., .16, .0)); S4 = H_.S; t4 = S4.t
T4 = Show(25, 10); tt = T4.t; go4 = np.where(tt < 20, 1 - np.exp(-tt * 5.5) * np.cos(tt * 13), np.exp(-(tt - 23.3).clip(0) * 6)); T4.put(P['lever'], T4.bones(hold_((0, .1, 0), T4), 1, quat((1, 0, 0), 38 - 76 * np.clip(go4, 0, 1.03)))); T4.put(P['stake'], T4.bones(hold_((1.2, -.8, .3), T4)))
za = np.arange(2500, 2716.1, 2.); up_ = np.array([max(float(deck['trestle_a']['y'](z)) if z > 2536 else -1e9, float(snow(cx(z) + float(deck['trestle_a']['u'](max(z, 2534.1))), z)) + .05) for z in za]); one_ = np.stack([[cx(z) + float(deck['trestle_a']['u'](max(z, 2534.1))) for z in za], up_, za], -1)
zb = np.arange(2734, 2852, 2.); two_ = np.stack([[cx(z) + float(deck['trestle_b']['u'](z)) for z in zb], [float(deck['trestle_b']['y'](z)) for z in zb], zb], -1); k_ = np.linspace(0, 1, 12)[1:-1, None]; hop_ = one_[-1] + (two_[0] - one_[-1]) * k_ + [0, 1, 0] * (4 * 2.2 * k_ * (1 - k_))
zc = np.arange(2856, 2912, 3.); xe = cx(2851) + float(deck['trestle_b']['u'](2851)); down_ = np.array([[xe + .02 * (z - 2851), max(float(snow(xe, z)) + .05, two_[-1][1] + 1.5 - .5 * .055 * (z - 2851) ** 2 * .5), z] for z in zc])
road = np.concatenate([one_, hop_, two_, down_]); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(road, axis=0), axis=1))]; going = 6 + 34. * np.clip(t4 - .3, 0, None) - 34. * .4 * (1 - np.exp(-np.clip(t4 - .3, 0, None) / .4)); dist = np.minimum(going, s_[-1] - 1); near_ = s_[-1] - 1 - 26; dist = np.where(going > near_, near_ + 26 * (1 - np.exp(-(going - near_).clip(0) / 26)), going)
q4 = np.stack([np.interp(dist, s_, road[:, k]) for k in range(3)], -1) - O4; ah = np.stack([np.interp(np.minimum(dist + 1.5, s_[-1]), s_, road[:, k]) - np.interp(np.maximum(dist - 1.5, 0), s_, road[:, k]) for k in range(3)], -1); Q4 = look(ah); seen4 = pop(t4, 0, .35) * (1 - smooth(15.7, 16.6, t4)); S4.put(P['car'], S4.bones(q4, seen4, Q4)); roll4 = quat((1, 0, 0), np.degrees(dist / .42))
for x in (-.86, .86):
    for z in (-.95, .95): S4.put(P['wheel'], S4.bones(q4 + qrot(Q4, np.tile([x, .42, z], (S4.n, 1))), seen4, qmul(Q4, roll4), q4))
S4.put(P['pump'], S4.bones(q4 + qrot(Q4, np.tile([0, 1.74, 0], (S4.n, 1))), seen4, qmul(Q4, quat((1, 0, 0), 17 * np.sin(dist * .62) * (1 - smooth(11.5, 12.5, t4)))), q4))
for z_, n_, w_ in ((2536, 3, 2.), (2735, 4, 2.6), (2866, 5, 3.)): i = int(np.argmax(q4[:, 2] + O4[2] > z_)); burst(H_.soft, q4[i], t4[i], n_, w_, 6., 4.5, 4.5, 1.4, alpha=.8)
for k in range(18): i = min(int((1.2 + k * .55) * 20), S4.n - 1); H_.soft.add(q4[i] + [0, .3, -1.2], (0, 2.0, 4), t4[i], .9, .8, 2.6, 1., 1., 0, 0, PUFF, .6)
for k in range(8): i = int(np.argmax(q4[:, 2] + O4[2] > 2734.5)); H_.soft.add(q4[i] + [.8 * (-1) ** k, .3, 0], (rng.uniform(-3, 3), rng.uniform(2, 5), 10 + rng.uniform(-4, 4)), t4[i], .6, .30, .10, .8, 14., .08, 1., (1., .72, .30), 1., 3)
when4 = lambda z: float(t4[int(np.argmax(q4[:, 2] + O4[2] > z))]); in4 = when4(2866); print('hand car at the gap %.1f, in the snow %.1f, stands at z %.0f from %.1f' % (when4(2734.5), in4, q4[-1, 2] + O4[2], float(t4[int(np.argmax(dist > dist[-1] - 1))])))
c4 = q4[int(np.argmax(q4[:, 2] + O4[2] > 2870))]; H_.soft.lay('mark', (c4[0], c4[2]), 7.5, in4 - 1.6, in4, H_.ground, after=.05, tint=H_.mark)
H_.danger.add(t4, q4 + [0, .9, 0], 1.7, 1.4, 14.4, 'HAND CARRED!', .15, high=2.4, push=6., drain=.06); H_.struck(12, tint=(1., .8, .45)); H_.danger.report()
# the shift whistle: engine after engine blows off its steam, last of all across the way through the shed
TRIG5 = np.array([cx(3604) - 9., 3604.]); STAND5 = side_of(3606, -22.); O5 = np.array([cx(3740), float(snow(cx(3740), 3740)), 3740.]); W_ = Stage(NAME, O5, TRIG5, snow, 13., 20, mark=(1., .12, .0), lit=(1., .16, .0)); S5 = W_.S; r = W_.r
T5 = Show(25, 10); tt = T5.t; T5.put(P['pipe'], T5.bones(hold_((0, 0, 0), T5))); T5.put(P['valve'], T5.bones(hold_((.42, 1.2, -.32), T5), 1, quat((0, 0, 1), 420 * smooth(0, .7, tt) * (1 - smooth(22, 23.5, tt)))))
w5 = STAND5 + [0, 3.9, 0] - O5
for k in range(5): W_.soft.add(w5, (r.uniform(-1, 1), 8, r.uniform(-1, 1)), .05 + k * .22, 1.4, .7, 3.4, 1.2, -1., 0, 0, PUFF, .8)
HOT = (1., .95, .90)
for z, u, h, t0 in ((3702, 9, 5.2, .8), (3786, 15.8, 5.0, 2.6), (3828, -38, 5., 6.9), (3828, -28, 5., 7.4), (3828, -18, 5., 7.9)):
    a = np.array([cx(z) + u, float(snow(cx(z) + u, z)) + h, z]) - O5; back = z > 3820
    for k in range(4): W_.soft.add(a + [0, .3 * k, 0], (r.uniform(-1.5, 1.5), r.uniform(6, 9), r.uniform(4, 8) if back else -2), t0 + .28 * k, 2.3, 2.2, 8.0, 1.2, -1.2, 0, .04, HOT, .85)
    for k in range(4): W_.soft.add(a, (r.uniform(-2.5, 2.5), r.uniform(5, 9), r.uniform(-2, 2)), t0 + .1 * k, .9, .26, .08, .6, 9., .07, 1., (1., .66, .24), 1., 3)
for k, (z, s) in enumerate(((3796, -1), (3806, 1), (3816, -1), (3824, 1))):
    t0 = 4.6 + .8 * k; a = np.array([cx(z) + (-10.4 if s < 0 else 8.4), float(snow(cx(z), z)) + 1.5, z]) - O5
    for j in range(5): W_.soft.add(a, ((13 if s < 0 else -13), r.uniform(.2, 1.6), r.uniform(-.5, 1.5)), t0 + .16 * j, 1.1, 1.2, 4.6, 1.6, -.8, .05, .04, HOT, .9)
    c5 = a + [(4.4 if s < 0 else -4.4), 0, 0]; W_.soft.lay('mark', (c5[0], c5[2]), 8.4, t0 - 1.5, t0, W_.ground, after=.05, tint=W_.mark); W_.danger.add(S5.t, c5 - [0, 1.5, 0], 3.2, t0, t0 + .9, 'STEAMED!', t0 - 1.5, high=3.6, push=(5.5 if s < 0 else -5.5, 0), drain=.06)
S5.put(P['lump'], S5.bones(np.tile(w5 - [0, 60, 0], (S5.n, 1)), .01)); W_.struck(12, tint=(1., .8, .45)); W_.danger.report()
SMALL = (('C', T3, G_3, O3, TRIG3, STAND3, 0., 11, 'AVALANCHE!', 'You rang the bell of the avalanche men'), ('D', T4, H_, O4, TRIG4, STAND4, 0., 6, 'HAND CAR!', 'You set the points for the hand car'), ('E', T5, W_, O5, TRIG5, STAND5, 10., 6, 'NIGHT SHIFT!', 'You blew the whistle of the roundhouse'))
if 'small' in ARG:
    light((1., .72, .42), (.42, .50, .78), 3.0, strength=.8)
    for b, T, Q, o, tr, st, yw, *_ in SMALL:
        was = set(bpy.data.objects); R = Ride(NAME, o, T, st, yw, Q.S, Q.soft, IM, snow.mid, z0=tr[1], span=(-300, 260)); R.pics((-1., .6, 1.8, 3., 4.2, 5.4, 6.6, 8., 9.2), f'small_{b}.jpg'); studio(NAME + b, T, Q.S, Q.soft, IM, [('t', (5, 3, -8), (0, 2, 0), .5, 45)])
        for o_ in set(bpy.data.objects) - was: bpy.data.objects.remove(o_)  # or the next one is seen from under this one's mountain
if 'near' in ARG:
    light((1., .72, .42), (.42, .50, .78), 3.4, strength=.8); tm = 4.2; c = at(np.interp(tm, t, nose) - 14)
    studio(NAME, trigger, S, soft, IM, [('sc', c + [34, 6, 22], c, tm, 60), ('sc', A + [44, 9, 26], A + [6, 1, 4], T0 + .55, 60), ('sc', L_ + [40, 4, -30], L_ + [20, 8, 10], TL + .7, 70), ('sc', B + [-32, 9, -32], B + [-4, 2, 0], T1 + .45, 60)]); studio(NAME + 'B', T2, C, B_.soft, IM, [('t', (9, 5, 13), (0, 3, 0), 0, 50), ('t', (-12, 5, 9), (0, 3, 0), .4, 50), ('sc', B_.on(6, 350, 5), B_.on(3, 400, 1), 2.4, 75), ('sc', B_.on(6, 420, 5), B_.on(3, 460, 1), 4.4, 75)])
if 'look' in ARG:
    light((1., .72, .42), (.42, .50, .78), 3.0, strength=.8); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-1., .8, 1.8, 2.6, 3.4, 4.4, 5.4, 6.6, 7.8), 'rails_ride.jpg'); R = Ride(NAME, O2, T2, STAND2, YAW2, C, B_.soft, IM, snow.mid, z0=TRIG2[1]); R.pics((-1.2, .4, 1.2, 2.2, 3.4, 4.6), 'logs_ride.jpg')
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, second='Assets/Alpspace/Rails/Train.png', word='MIND THE TRAIN!', sub='You set the signal to clear')
save(NAME, O2, T2, C, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='TIMBER!', sub='You knocked out the stakes of the log pile', radius=11)
for b, T, Q, o, tr, st, yw, wide_, word, sub in SMALL: save(NAME, o, T, Q.S, Q.soft, Q.danger, b, ring=[float(tr[0]), float(snow(*tr)), float(tr[1])], at=list(map(float, st)), yaw=yw, word=word, sub=sub, radius=wide_)
