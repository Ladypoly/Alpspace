"""Whiteout City. Early: bump the big neon bowling pin, a giant ball drops off a roof, thunders down the street, knocks ten house-high pins across the run and rolls on. Late: a crane lets its wrecking ball swing right across the run, through a snowman, until the cable snaps. blender -b --factory-startup --python tools/act_city.py -- [bake] [look] [near]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from act_lib import *
ARG = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; NAME = 'City'; begin(); snow = Snow(NAME)
Z = 941.; O = np.array([17., float(snow(17, Z)), Z]); ground = lambda x, z: snow(np.asarray(x) + O[0], np.asarray(z) + O[2]) - O[1]
TRIG = np.array([3.5, 804.]); STAND = np.array([11.4, float(snow(11.4, 808)), 808]); YAW = 0.
lane = lambda x, z: abs(x + O[0] - snow.mid(z + O[2])) < 24
Rx = lambda a: Matrix.Rotation(math.radians(a), 4, 'X'); Ry = lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'); Rz = lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')

def ivory(n): return n.mix(n.mix(n.ramp(n.noise(1.2, 5.), (.3, (.74, .69, .60)), (.7, (.90, .87, .80))), (.42, .34, .27), n.ramp(n.noise(9., 9., .75), (.66, 0.), (.73, .55))), (.86, .90, .96), n.ramp(n.math('ADD', n.up(), n.math('MULTIPLY', n.noise(4.), .35)), (.98, 0.), (1.06, 1.)))
def lacquer(n): return n.mix(n.ramp(n.noise(2.), (.3, (.44, .010, .018)), (.7, (.66, .022, .030))), (.95, .45, .40), n.edge(.05))
def chrome(n): g = n.node('SeparateXYZ', 2, _0=n.node('NewGeometry', 1)); return n.ramp(n.math('ADD', n.math('MULTIPLY', g, .5), n.math('MULTIPLY', n.noise(3.), .16)), (.10, (.16, .15, .20)), (.46, (.30, .30, .38)), (.56, (.80, .80, .86)), (.80, (.58, .66, .82)), (1., (.92, .95, 1.)))
def marble(n): # the ball: night blue and violet, with veins of light
    v = n.noise(.30, 3.5, .5, n.at((1, 1, 1.4)), 2.2); c = n.ramp(v, (.28, (.006, .008, .060)), (.44, (.030, .020, .30)), (.54, (.24, .035, .52)), (.62, (.035, .10, .48)), (.76, (.008, .012, .10))); g = n.ramp(n.math('ABSOLUTE', n.math('SUBTRACT', v, .515)), (.0, 1.), (.011, .6), (.024, 0.)); return n.mix(c, (.22, .92, 1.), g), g
IVORY, RED, CHROME, MARBLE = [paint(*a) for a in (('ivory', ivory), ('lacquer', lacquer), ('chrome', chrome), ('marble', marble))]
PINK, CYAN, GOLD, HOLE, DARK = paint('pink', lambda n: ((1., .13, .46), 1.)), paint('cyan', lambda n: ((.12, .86, 1.), 1.)), paint('gold', lambda n: ((1., .66, .20), 1.)), paint('hole', lambda n: (.004, .004, .012)), paint('darkiron', lambda n: snowy(n, n.mix((.030, .030, .040), (.30, .30, .36), n.edge(.05)), .85))
PIN = [(0, 0), (.50, 0), (.56, .04), (.62, .30), (.80, .80), (.985, 1.45), (1.03, 1.78), (.99, 2.15), (.84, 2.72), (.63, 3.30), (.485, 3.72), (.43, 4.05), (.45, 4.38), (.545, 4.75), (.63, 5.08), (.635, 5.35), (.565, 5.62), (.42, 5.84), (.22, 5.97), (0, 6.01)]  # a real pin's outline, six metres high
def ring(r, h, w=.05, m=PINK, seg=22): return obj('ring', tube([(r * math.cos(a), r * math.sin(a), h) for a in np.linspace(0, 2 * math.pi, seg + 1)], w, 6, False), m)
def pin(seg, neon): # neon: glass tubes; else painted stripes
    P = [obj('body', lathe(PIN, seg), IVORY)]; w = lambda h: float(np.interp(h, [p[1] for p in PIN[1:-1]], [p[0] for p in PIN[1:-1]]))
    for h, m in ((3.83, PINK), (4.27, PINK)) + (((1.78, CYAN),) if neon else ()): P.append(ring(w(h) + .05, h, .055 if neon else .075, m if neon else RED, 22 if neon else seg))
    P.append(obj('band', lathe([(w(h) + .012, h) for h in np.linspace(3.88, 4.22, 4)], seg, False), RED))
    if neon: # a star in light on its belly, towards the rider and the other way
        for s in (1, -1): P.append(obj('star', tube([(.40 * (1 if k % 2 == 0 else .42) * math.sin(k * math.pi / 5) , 0, 0) for k in range(1)] + [((a := .46 * (1 if k % 2 == 0 else .43)) * math.sin(k * math.pi / 5), -s * (w(2.62 + a * math.cos(k * math.pi / 5)) * math.sqrt(max(0, 1 - (a * math.sin(k * math.pi / 5) / .85) ** 2)) + .05), 2.62 + a * math.cos(k * math.pi / 5)) for k in range(11)][0:11], .035, 5, False), GOLD) if False else star(s, w))
    return join('neonpin' if neon else 'pin', P)
def star(s, w):
    q = []
    for k in range(11): a = .50 * (1 if k % 2 == 0 else .43); x, z = a * math.sin(k * math.pi / 5), 2.55 + a * math.cos(k * math.pi / 5); q.append((x, -s * (math.sqrt(max(.01, w(z) ** 2 - x * x)) + .045), z))
    return obj('star', tube(q, .036, 5, False), GOLD)
def base(): # like the front of an old cinema: a drum with running bulbs, chrome, and the machine's box with its lever
    P = [obj('drum', lathe([(2.0, -.6), (2.0, .12), (1.86, .18), (1.86, .78), (2.0, .84), (2.0, 1.0), (1.55, 1.06), (1.2, 1.16), (0, 1.18)], 30, False), RED)] + [ring(r, h, .05, CHROME, 30) for r, h in ((2.0, .12), (2.0, .92), (1.24, 1.16))]
    for k in range(20): a = 2 * math.pi * (k + .5) / 20; P.append(shift(obj('bulb', lathe([(0, .13), (.07, .10), (.085, .05), (.06, 0)][::-1], 7, False), GOLD), (1.87 * math.cos(a), 1.87 * math.sin(a), .48), Rz(math.degrees(a)) @ Ry(90)))
    P += [flat(obj('box', box((.62, .9, 1.35), (-1.86, 0, .95), .09, 2), CHROME), 40), flat(obj('door', box((.06, .56, .62), (-2.17, 0, 1.1), .03, 1), RED), 40), shift(obj('pivot', lathe([(0, -.34), (.20, -.33), (.22, -.28), (.22, .28), (.20, .33), (0, .34)], 14, False), CHROME), (-1.86, 0, 1.55), Rx(90))]
    m = obj('drift', lathe([(3.6, -.6), (3.2, .02), (2.6, .20), (2.0, .30)], 26, False), paint('snowdrift', lambda n: n.ramp(n.noise(1.5), (.3, (.64, .70, .84)), (.7, (.87, .90, .97))))); [setattr(v.co, 'z', v.co.z * (1 + .5 * math.sin(v.co.x * 1.3) * math.cos(v.co.y))) for v in m.data.vertices]; return join('base', P + [m])
def lever(): return join('lever', [obj('rod', tube([(0, -.42, 0), (0, -.42, .5), (0, -.42, 1.9)], [.075, .065, .05], 10), CHROME), obj('knob', lathe([(0, 1.78), (.16, 1.84), (.26, 1.98), (.28, 2.12), (.22, 2.28), (.10, 2.37), (0, 2.38)], 14), RED), shift(obj('hub', lathe([(0, -.08), (.17, -.07), (.17, .07), (0, .08)], 12, False), CHROME), (0, -.42, 0), Rx(90))][:1] + [shift(obj('knob', lathe([(0, 1.78), (.16, 1.84), (.26, 1.98), (.28, 2.12), (.22, 2.28), (.10, 2.37), (0, 2.38)], 14), RED), (0, -.42, 0)), shift(obj('hub', lathe([(0, -.08), (.17, -.07), (.17, .07), (0, .08)], 12, False), CHROME), (0, -.42, 0), Rx(90))])
BR = 3.7
def ball():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=BR); P = [obj('sphere', bm, MARBLE)]
    for x, y in ((-.62, .5), (.62, .5), (0, -.95)): d = Vector((x, y, 3.55)).normalized(); P.append(shift(obj('hole', lathe([(.50, -.03), (.44, .035), (.0, .02)][::-1], 14, False), HOLE), d * BR, d.to_track_quat('Z', 'Y').to_matrix().to_4x4())); P.append(shift(obj('rim', tube([(.50 * math.cos(a), .50 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 15)], .05, 5, False), CHROME), d * BR, d.to_track_quat('Z', 'Y').to_matrix().to_4x4()))
    for p in P: p.data.transform(Matrix.Rotation(math.radians(70), 4, 'X'))
    return join('ball', P)
arc = lambda cx, cz, r, a0, a1, n, sx=1.: [(cx + sx * r * math.cos(math.radians(a)), cz + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n)]
LETTERS = dict(S=[arc(.75, 2.25, .72, 20, 270, 9, 1.) + arc(.75, .78, .75, 90, -160, 9)], T=[[(0, 3), (1.6, 3)], [(.8, 3), (.8, 0)]], R=[[(0, 0), (0, 3), (.8, 3)] + arc(.8, 2.2, .8, 80, -80, 6) + [(.8, 1.4), (0, 1.4)], [(.75, 1.4), (1.6, 0)]], I=[[(.2, 0), (.2, 3)]], K=[[(0, 0), (0, 3)], [(1.55, 3), (.05, 1.25)], [(.55, 1.75), (1.6, 0)]], E=[[(1.4, 3), (0, 3), (0, 0), (1.4, 0)], [(0, 1.55), (1.15, 1.55)]]); LETTERS['!'] = [[(.25, 3), (.25, 1.0)], [(.25, .30), (.25, 0)]]
WIDTH = dict(S=1.5, T=1.6, R=1.6, I=.4, K=1.6, E=1.4); WIDTH['!'] = .5
def letter(c): # a tin letter with light round it: glass before a dark tin back
    P = []
    for l in LETTERS[c]: P += [obj('glass', tube([(x * 1.5, -.22, z * 1.5) for x, z in l], .19, 6, True, 1., (0, 1, 0)), PINK if c != '!' else GOLD), flat(obj('tin', tube([(x * 1.5, .08, z * 1.5) for x, z in l], .33, 4, True, .5, (0, 1, 0)), DARK), 30)]
    return join('L' + c, P)
def frame(): # the scaffold that carries the word, with a border of blue light
    P = []; W = 23.6
    for z in (-.8, 5.3): P.append(flat(obj('rail', box((W, .22, .26), (W / 2 - .8, .42, z), .03, 1), DARK), 30))
    for k in range(9): x = -.8 + W * k / 8; P.append(flat(obj('post', box((.16, .16, 6.3), (x, .42, 2.25), .02, 1), DARK), 30)) if k % 2 == 0 else None; P.append(obj('lace', tube([(x, .42, -.8 if k % 2 else 5.3), (x + W / 8, .42, 5.3 if k % 2 else -.8)], .05, 4, False), DARK)) if k < 8 else None
    for x in (1.6, W / 2 - .8, W - 3.2): P.append(flat(obj('leg', tube([(x, .55, -14), (x, .5, 4.9)], .22, 4), DARK), 30)); P.append(obj('brace', tube([(x - 1.4, .55, -.8), (x, .55, -4.2), (x + 1.4, .55, -.8)], .09, 4, False), DARK))
    P.append(flat(obj('board', box((W - .2, .08, 5.7), (W / 2 - .8, .50, 2.33), .02, 1), DARK), 30)) # dark behind the light, so that it reads by day
    b = [(-1.0, .25, -.55), (-1.25, .25, -.3), (-1.25, .25, 5.0), (-1.0, .25, 5.25), (W - .6, .25, 5.25), (W - .35, .25, 5.0), (W - .35, .25, -.3), (W - .6, .25, -.55), (-1.0, .25, -.55)]; P.append(obj('border', tube(b, .09, 6, False, 1., (0, 1, 0)), CYAN)); return join('frame', P)
YELLOW = paint('yellow', lambda n: snowy(n, n.mix(n.mix(n.ramp(n.noise(2.4, 7.), (.3, (.62, .27, .010)), (.7, (.92, .47, .025))), (.10, .035, .015), n.ramp(n.noise(5., 9., .75), (.62, 0.), (.70, .7))), (1., .80, .42), n.math('MULTIPLY', n.edge(.06), .7)), .80)); STRIPE = paint('stripe', lambda n: n.mix((.86, .42, .02), (.016, .016, .022), n.ramp(n.math('FRACT', n.math('MULTIPLY', n.math('ADD', n.axis(0), n.axis(2)), 1.1)), (.48, 0.), (.52, 1.))))
SNOWY = paint('snowy', lambda n: n.mix(n.ramp(n.noise(1.4, 8., .65), (.3, (.60, .69, .86)), (.7, (.92, .95, 1.))), (1., 1., 1.), n.math('MULTIPLY', n.edge(.2), .6))); IRON = paint('iron', lambda n: n.mix(n.ramp(n.noise(1.8, 8., .7), (.3, (.030, .026, .030)), (.7, (.15, .10, .075))), (.55, .38, .26), n.math('MULTIPLY', n.edge(.10), .9))); CARROT = paint('carrot', lambda n: n.ramp(n.noise(4.), (.3, (.80, .20, .01)), (.7, (1., .36, .03))))
HIGH, REACH, LONG = 33., 38., 27.5 # the crane: how high its arm is, how far out the ball hangs, how long the cable
def lattice(a, b, w, bays): # four long bars and what crosses between them
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 1, 0))).normalized(); v = d.cross(u); c = [(u * i + v * j) * w for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; q = [obj('bar', tube([a + k, b + k], w * .17, 4), YELLOW) for k in c]
    for i in range(bays):
        p0, p1 = a.lerp(b, i / bays), a.lerp(b, (i + 1) / bays)
        for k in range(4): k2 = (k + 1) % 4; q.append(obj('lace', tube([p0 + c[k if i % 2 else k2], p1 + c[k2 if i % 2 else k]], w * .10, 3, False), YELLOW))
    return [flat(o, 30) for o in q]
def crane(): # its arm along x, out over the run
    P = lattice((0, 0, -2), (0, 0, HIGH + 1), 1.15, 11) + lattice((-11, 0, HIGH + 1.4), (REACH + 1, 0, HIGH + 1.4), .85, 12)
    P += [flat(obj('foot', box((7, 7, 2.2), (0, 0, .2), .2, 1), IRON), 30), flat(obj('weight', box((4.6, 2.6, 4.2), (-9.2, 0, HIGH - .6), .16, 1), STRIPE), 30), flat(obj('cabin', box((2.6, 2.4, 2.8), (2.7, -1.2, HIGH - 1.2), .2, 1), YELLOW), 30), obj('pane', box((2.1, .1, 1.5), (2.7, -2.42, HIGH - .9), .03, 1), CYAN), shift(obj('lamp', lathe([(0, -.1), (.42, 0), (.42, .5), (0, .8)], 8, False), PINK), (0, 0, HIGH + 8.1)), flat(obj('head', tube([(0, 0, HIGH + 1), (0, 0, HIGH + 8)], [.9, .25], 4), YELLOW), 30), flat(obj('trolley', box((2.4, 2.0, .7), (REACH, 0, HIGH + .3), .08, 1), IRON), 30)]
    P += [obj('stay', tube([(0, 0, HIGH + 7.6), (x, 0, HIGH + 2.2)], .09, 4, False), DARK) for x in (-10, REACH * .55, REACH * .97)] + [flat(obj('board', box((6.2, .14, 1.5), (5.2 * s_, -3.5, 1.4), .04, 1), STRIPE), 30) for s_ in (1, -1)]; return join('crane', P)
WR = 3.3
def wreck(): # the ball: its middle is the origin
    P = [obj('b', lathe([(0, -WR)] + [(WR * math.sin(a), -WR * math.cos(a)) for a in np.linspace(.22, 2.9, 13)] + [(.75, WR * 1.02), (.75, WR * 1.22), (0, WR * 1.25)], 22, False), IRON), obj('belt', lathe([(WR * .985, -.42), (WR * 1.035, -.34), (WR * 1.035, .34), (WR * .985, .42)], 22, False), STRIPE), obj('eye', tube([(.55 * math.cos(a), 0, WR * 1.25 + .45 + .55 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)], .15, 5, False), CHROME)]
    for k in range(6): a = k * math.pi / 3; P.append(shift(obj('st', lathe([(.42, 0), (.34, .22), (0, .28)], 7, False), CHROME), (WR * .82 * math.cos(a), WR * .82 * math.sin(a), WR * .55), Rz(math.degrees(a)) @ Ry(56)))
    return join('wreck', P)
def cable(): return obj('cable', tube([(0, 0, 0), (0, 0, -LONG + WR * 1.4)], .13, 5, False), DARK)
def snowman():
    P = [shift(obj('s', lathe([(0, -a)] + [(a * math.sin(q), -a * math.cos(q)) for q in np.linspace(.4, 2.8, 8)] + [(0, a)], 16, False), SNOWY), (0, 0, z)) for a, z in ((2.7, 1.9), (2.0, 5.4), (1.45, 8.1))]
    P += [shift(obj('nose', lathe([(.30, 0), (.18, .8), (0, 1.7)], 7, False), CARROT), (0, -1.35, 8.1), Rx(90)), obj('scarf', tube([(1.35 * math.cos(a), 1.35 * math.sin(a), 6.95 + .10 * math.sin(3 * a)) for a in np.linspace(0, 2 * math.pi, 15)], .34, 6, False), RED), obj('tail', tube([(.5, -1.45, 6.9), (.8, -1.9, 6.0), (.7, -2.1, 4.8)], [.34, .36, .30], 5), RED), shift(obj('hat', lathe([(1.75, -.1), (1.75, .10), (1.02, .16), (.98, 1.75), (0, 1.8)], 14, False), DARK), (0, .1, 9.2), Rx(-7)), shift(obj('band', lathe([(1.05, .2), (1.03, .55)], 14, False), PINK), (0, .1, 9.2), Rx(-7))]
    P += [shift(obj('coal', lathe([(0, -.2), (.2, 0), (0, .2)], 6, False), HOLE), c) for c in ((-.5, -1.32, 8.55), (.5, -1.32, 8.55), (0, -2.0, 5.9), (0, -2.05, 5.1), (0, -1.85, 4.4))]
    P += [obj('arm', tube([(s_ * 1.7, 0, 5.9), (s_ * 3.1, -.2, 6.9), (s_ * 3.9, -.3, 8.1)], [.14, .11, .05], 4), IRON) for s_ in (1, -1)]; return join('snowman', P)
# --- for the long run's new country: the last train, freight from the quay crane, foam hands in the stadium ---
TRAIN = paint('train', lambda n: snowy(n, n.mix(n.ramp(n.noise(1.6, 7.), (.3, (.40, .055, .025)), (.7, (.62, .10, .045))), (.80, .78, .72), n.math('MULTIPLY', n.edge(.05), .5)), .86)); PANE = paint('pane', lambda n: ((1., .80, .46), .9)); CREAM = paint('cream', lambda n: snowy(n, n.ramp(n.noise(2.2), (.3, (.60, .56, .47)), (.7, (.80, .76, .66))), .84))
def tin(name, a, b): return paint(name, lambda n: snowy(n, n.mix(n.ramp(n.noise(1.9, 8., .65), (.3, a), (.7, b)), (.30, .12, .06), n.ramp(n.noise(4.5, 9., .75), (.64, 0.), (.72, .8))), .82))
TINS = [tin('tinred', (.40, .05, .02), (.60, .10, .04)), tin('tinblue', (.04, .13, .26), (.07, .22, .40)), tin('tinamber', (.62, .28, .02), (.88, .44, .05))]
def foam(name, a, b): return paint(name, lambda n: n.mix(n.ramp(n.noise(26., 4., .7), (.3, a), (.7, b)), (.90, .93, .98), n.ramp(n.math('ADD', n.up(), n.math('MULTIPLY', n.noise(3.), .5)), (.95, 0.), (1.05, .85))))
FOAMS = [foam('foamred', (.62, .035, .03), (.80, .07, .05)), foam('foamblue', (.03, .12, .46), (.05, .20, .66))]; WHITE = paint('white', lambda n: n.ramp(n.noise(20.), (.3, (.80, .80, .80)), (.7, (.93, .93, .93))))
def traincar(): # like those of the elevated line: 17 m, a cream belt, lit windows, two bogies. Its rail height is z = 0, it drives along y
    P = [obj('hull', box((2.9, 17., 2.75), (0, 0, 2.05), .40, 3), TRAIN), obj('belt', box((2.96, 16.1, .30), (0, 0, 1.52), .03, 1), CREAM), obj('roof', box((2.3, 16.4, .5), (0, 0, 3.50), .20, 2), SNOWY), obj('frame', box((2.5, 16.2, .45), (0, 0, .62), .05, 1), DARK)]
    for k in range(7): P.append(obj('pane', box((2.98, 1.45, .82), (0, -6.3 + 2.1 * k, 2.42), .06, 1), PANE))
    for s in (1, -1):
        P += [obj('front', box((2.0, .10, .95), (0, s * 8.49, 2.50), .05, 1), PANE), obj('eye', box((.34, .12, .24), (.85, s * 8.5, 1.25), .04, 1), GOLD), obj('eye', box((.34, .12, .24), (-.85, s * 8.5, 1.25), .04, 1), GOLD), obj('bogie', box((2.2, 3.1, .5), (0, s * 5.6, .42), .06, 1), DARK)]
        for w in (-1.1, 1.1): P.append(shift(obj('axle', lathe([(0, -1.05), (.42, -1.03), (.42, -.86), (.12, -.84), (.12, .84), (.42, .86), (.42, 1.03), (0, 1.05)], 12, False), IRON), (0, s * 5.6 + w, .42), Ry(90)))
    return join('traincar', P)
def freight(k): # 12 m of ribbed tin with its doors; the origin is its middle
    L, W, H = 12., 2.44, 2.6; P = [flat(obj('tin', box((W - .12, L - .1, H - .12), (0, 0, 0), .02, 1), TINS[k]), 40)]
    for y in np.linspace(-L / 2 + .5, L / 2 - .5, 15): P.append(flat(obj('rib', box((W, .30, H - .3), (0, y, 0), .03, 1), TINS[k]), 40))
    for x in (-1, 1):
        for z in (-1, 1): P.append(flat(obj('rail', box((.16, L, .16), (x * (W / 2 - .06), 0, z * (H / 2 - .06)), .02, 1), DARK), 40))
        for y in (-1, 1): P.append(flat(obj('post', box((.18, .18, H), (x * (W / 2 - .06), y * (L / 2 - .07), 0), .02, 1), DARK), 40))
        P += [obj('bar', tube([(x * .35, -L / 2 - .03, -1.1), (x * .35, -L / 2 - .03, 1.1)], .04, 5), CHROME), obj('bar', tube([(x * .85, -L / 2 - .03, -1.1), (x * .85, -L / 2 - .03, 1.1)], .04, 5), CHROME)]
    return join(f'freight{k}', P)
def hand(k): # a fan's foam hand, one finger up; it stands on z = 0 and is 9 m tall
    F = FOAMS[k]; q = lambda size, at, turn=None: shift(obj('foam', box(size, (0, 0, 0), .34, 3), F), at, turn)
    P = [q((3.7, 1.35, 3.5), (0, 0, 3.6)), q((2.7, 1.25, 2.6), (0, 0, 1.0)), q((1.12, 1.25, 4.0), (-1.18, 0, 6.95), Ry(-3)), q((1.05, 1.5, 1.7), (-.02, -.12, 5.25)), q((1.0, 1.5, 1.6), (.96, -.12, 5.10)), q((.86, 1.4, 1.35), (1.72, -.10, 4.75), Ry(8)), q((1.0, 1.25, 2.5), (2.25, 0, 3.7), Ry(38))]
    for s in (-1, 1): P += [flat(obj('one', box((.52, .06, 2.0), (.0, s * .70, 3.45), .02, 1), WHITE), 30), flat(shift(obj('one', box((.40, .06, .95), (0, 0, 0), .02, 1), WHITE), (-.34, s * .70, 4.10), Ry(48)), 30), flat(obj('one', box((1.35, .06, .36), (.0, s * .70, 2.55), .02, 1), WHITE), 30)]
    return join(f'hand{k}', P)
P = dict(traincar=traincar(), **{f'freight{k}': freight(k) for k in range(3)}, **{f'hand{k}': hand(k) for k in range(2)}, crane=crane(), wreck=wreck(), cable=cable(), snowman=snowman(), **{f'lump{k}': flat(obj(f'lump{k}', chunk((2.6, 2.3, 2.1), 30 + k, .2, 18), SNOWY), 30) for k in range(2)}, neonpin=pin(26, True), base=base(), lever=lever(), pin=pin(12, False), ball=ball(), frame=frame(), **{'L' + c: letter(c) for c in LETTERS}); print({k: tris(o) for k, o in P.items()})
P, IM = cached(P, NAME, 'bake' in ARG, size=1024, weight=dict(traincar=.32, freight0=.26, freight1=.26, freight2=.26, hand0=.42, hand1=.42, crane=.22, wreck=.8, cable=.2, snowman=.5, lump0=.6, lump1=.6, neonpin=1., base=.8, lever=1.2, pin=.55, ball=.7, frame=.22, **{'L' + c: .30 for c in LETTERS}), ao=.7, reach=1.4)

# --- the machine: bumped, the pin reels like a tumbler and the lever is pulled ---
T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); reel = 19 * np.exp(-t * .5) * np.sin(t * 3.4) * smooth(0, .15, t); reel2 = 11 * np.exp(-t * .5) * np.sin(t * 3.4 + 1.3) * smooth(0, .15, t); T.put(P['base'], T.bones(one((0, 0, 0)))); T.put(P['neonpin'], T.bones(one((0, 1.12, 0)), 1, qmul(quat((0, 0, 1), -reel), qmul(quat((1, 0, 0), reel2), quat((0, 1, 0), 360 * smooth(0, 5, t)))))); T.put(P['lever'], T.bones(one((-1.86, 1.55, 0)), 1, quat((1, 0, 0), -108 * smooth(0, .35, t) + 108 * smooth(.9, 1.8, t)))); trigger = T

# --- the ball ---
A_ = Stage(NAME, O, TRIG, snow, 12.6, 20, mark=(1., .05, .25), lit=(1., .05, .30)); S, soft, danger = A_.S, A_.soft, A_.danger; t = S.t; OFF, LAND, HIT, END = .45, 1.55, 3.2, 11.2; w0 = lambda x, z: np.array([x - O[0], 0, z - O[2]])
roof, edge, land, hit, gone = w0(63, 848), w0(53, 850), w0(30, 864), w0(-3., 936), w0(-14, 978); top = 35 + float(np.interp(850, snow.line[:, 2], snow.line[:, 1])) - O[1]; fl = lambda p: float(ground(p[0], p[2])) + BR
k_ = [(0, [roof[0], top + BR, roof[2]]), (OFF, [edge[0], top + BR, edge[2]])]; pos = np.zeros((S.n, 3))
for i, q in enumerate(t):
    if q < OFF: a = (q / OFF) ** 2; pos[i] = np.array(k_[0][1]) * (1 - a) + np.array(k_[1][1]) * a
    elif q < LAND: a = (q - OFF) / (LAND - OFF); y0, y1 = top + BR, fl(land); h = LAND - OFF; g_ = 26.; v0 = (y1 - y0 + .5 * g_ * h * h) / h; pos[i] = edge * (1 - a) + land * a; pos[i, 1] = y0 + v0 * a * h - .5 * g_ * (a * h) ** 2
    else:
        a = (q - LAND) / (HIT - LAND); b2 = max(q - HIT, 0); zz_ = 936 + 19.5 * b2; p = land * (1 - a) + hit * a if a < 1 else w0(-3. + (A_.line(zz_, 5 * math.sin(b2 * 1.3)) + 3.) * float(smooth(0, 3., b2)), zz_); pos[i] = p; b1 = q - LAND; hop = max(0, 7.5 * b1 - 13 * b1 * b1) if b1 < .58 else max(0, 3.2 * (b1 - .58) - 13 * (b1 - .58) ** 2) if b1 < .83 else 0; pos[i, 1] = fl(p) + hop
q = np.zeros((S.n, 4)); q[0] = [0, 0, 0, 1]
for i in range(1, S.n): d = pos[i] - pos[i - 1]; d[1] = 0; l = np.linalg.norm(d); q[i] = qmul(quat(np.cross([0, 1, 0], d) if l > 1e-6 else (1, 0, 0), math.degrees(min(l / BR, 1.1))), q[i - 1])
danger.add(t, pos, BR + .4, LAND, END, 'BOWLED OVER!', .05, high=BR + .5, push=8.5, drain=.15)
m = (t >= LAND) & (t <= END); soft.path(pos[m, 0], pos[m, 2], t[m], ground, 2 * BR, 1.5, tint=(1., .05, .30), alpha=.88)
burst(soft, pos[int(END * S.fps)], END, 4, 5, 14, 12, 8); flash(soft, pos[int(END * S.fps)], END, 24, (.3, .8, 1.), .5)
S.put(P['ball'], S.bones(pos, pop(t, .05, .4, .2) * (1 - smooth(END - .05, END + .05, t)), q))
# --- ten pins: up out of the snow, and away ---
PH = 1.45; at, vel, when, axis = [], [], [], []; r = np.random.default_rng(12)
for row in range(4):
    for k in range(row + 1):
        p = w0(-3. + (k - row / 2) * 5.0, 941 + row * 4.2); d = p - hit; d[1] = 0; side = (k - row / 2) * 5 + r.uniform(-1.2, 1.2) + .4; p[1] = float(ground(p[0], p[2])) + 3 * PH - .1; at.append(p); v = np.array([side * 2.1 - 4.5 + r.uniform(-3, 3), r.uniform(16, 23) - row * 1.2, r.uniform(9, 30)]); vel.append(v); when.append(HIT - .06 + row * .10 + r.uniform(0, .05)); ax_ = np.cross([0, 1, 0], v); axis.append(ax_ / np.linalg.norm(ax_))
at, vel, when, axis = map(np.array, (at, vel, when, axis)); up = np.stack([pop(t, .35 + .09 * i, .45, .3) for i in range(10)]); b = fall(S, at, vel, when, spin=r.uniform(260, 560, 10), floor=lambda x, z: ground(x, z) + 1.3 * PH * .7, gone=10. + r.uniform(0, 1.4, 10), g=20., start=0, seen=up, axis=axis, bounce=.42)
for k in range(10): # where they come to lie they are in the way: a mark until they are there
    S.put(P['pin'], b + k, scale=PH, at=(0, -3 * PH, 0)); w_ = np.array(S.pos[b + k])[:, :3]; rest = w_[int(9.5 * S.fps)]; down = max(float(t[np.argmax(np.hypot(w_[:, 0] - rest[0], w_[:, 2] - rest[2]) < 3.)]), HIT + 1.25); danger.add(t, rest - [0, 1.3 * PH * .7, 0], 3.3, down, 10., 'PINNED!', HIT, high=2.6, push=7.5, drain=.10); soft.lay('mark', rest[[0, 2]], 6.6, HIT, down, ground, after=.3, tint=(1., .05, .25)); A_.boomed(rest - [0, 1.5, 0], down, .7, n=2, shock=False)
for k, (d, aside, down) in enumerate(((196, 1, 4.9), (232, -2, 5.9))): A_.lob(P['pin'], hit + [0, float(ground(hit[0], hit[2])) + 5, 6], A_.line(TRIG[1] + d, aside), TRIG[1] + d, down, 1.7, 4.4, 1.7, say='PINNED!', lie=2.6, rest=3.2, light=1., boom=1.5, sink=.7, fire=(1., .2, .5)) # two are thrown ahead of who pulled the lever
A_.struck(tint=(1., .2, .5)); danger.report()
# --- the word ---
sx, sz = -4., 985.; sy = 15.5; turn = quat((0, 1, 0), -4); home = w0(sx, sz) + [0, sy, 0]; SC = .92; rise = pop(t, HIT - .15, .55, .16) * (1 - smooth(9.6, 10.4, t)); b = S.bones(home + np.array([0, -20, 0]) * (1 - rise[:, None]), (rise > .02).astype(float), turn, home); S.put(P['frame'], b, scale=SC); x = 0.
for k, c in enumerate('STRIKE!'): g_ = pop(t, HIT + .34 + k * .07, .28, .5) * (1 - smooth(9.6, 10., t)); off = np.array([x * SC + .5, 0, 0]); mid = off + [WIDTH[c] * .75 * SC, 2.25 * SC, 0]; S.put(P['L' + c], S.bones(home + qrot(turn, mid) + np.array([0, -20, 0]) * (1 - rise[:, None]), g_, turn, home), scale=SC, at=off - mid); x += (WIDTH[c] + .85) * 1.5 - (.25 if c in 'T' else 0)
print('word width', round(x, 1))
# snow, glitter in neon colours, and halos
for c, t0, n, v in ((pos[int(LAND * S.fps)] - [0, BR - .4, 0], LAND, 9, 9.), (hit + [0, float(ground(hit[0], hit[2])) + 1, 0], HIT, 13, 11.)):
    for k in range(n): a = 2 * math.pi * k / n; soft.add(c + np.array([math.cos(a) * 2.5, 0, math.sin(a) * 2.5]), (math.cos(a) * v, rng.uniform(1.5, v * .8), math.sin(a) * v), t0 + rng.uniform(0, .1), rng.uniform(1.4, 2.2), 1.8, rng.uniform(5, 9), 1.8, 2., 0, 0, (.90, .93, 1.), .8)
for k in range(11): q0 = LAND + .7 + k * .09; p = np.array([np.interp(q0, t, pos[:, j]) for j in range(3)]) - [0, BR - .6, 0]; soft.add(p, (rng.uniform(-3, 3), rng.uniform(2, 4), 5), q0, 1.3, 1.6, rng.uniform(4, 6), 1.5, 2, 0, 0, (.90, .93, 1.), .7)
for k in range(24): a = rng.uniform(0, 2 * math.pi); soft.add(hit + [rng.uniform(-6, 6), 7 + float(ground(hit[0], hit[2])), 6 + rng.uniform(-5, 5)], (math.cos(a) * rng.uniform(3, 14), rng.uniform(9, 24), math.sin(a) * 9 + 5), HIT + rng.uniform(.02, .3), rng.uniform(1.6, 2.7), .75, .35, .9, 13., .05, 1., ((1., .2, .55), (.2, .85, 1.), (1., .72, .25))[k % 3], .95, 3)
for k, (c, s_, x_) in enumerate((((1., .16, .48), 15., .22), ((1., .16, .48), 17., .55), ((1., .22, .42), 14., .84))): soft.add(home + qrot(turn, np.array([x_ * 20, 2.2, .9])), (0, 0, 0), HIT + .45 + .15 * k, 4.6 - .15 * k, s_ * .6, s_, 1, 0, 0, 1., c, .42, 3, 0)
if 'near' in ARG:
    light((1., .80, .62), (.40, .50, .80), 3.2, strength=.8); g = home + [8, 0, 0]
    studio(NAME, trigger, S, soft, IM, [('t', (-5.5, 3.2, -9.5), (0, 3.4, 0), 0, 50), ('t', (4.5, 3, -7.5), (0, 3.6, 0), .5, 50), ('s', pos[int(3.0 * S.fps)] + [-9, 2, -9], pos[int(3.0 * S.fps)], 3.0, 55), ('sc', hit + [-24, 12, -30], hit + [0, 5, 8], HIT + .25, 60), ('sc', hit + [-24, 9, -34], hit + [-2, 9, 14], HIT + .8, 65), ('sc', g + [-6, -4, -30], g + [0, 1, 0], 6., 60)])
if 'look' in ARG:
    light((1., .80, .62), (.40, .50, .80), 3.0, strength=.8); R = Ride(NAME, O, trigger, STAND, YAW, S, soft, IM, snow.mid); R.pics((-1.6, .8, 1.4, 2.2, 3.0, 3.6, 4.0, 4.5, 5.1), 'city_ride.jpg')

# --- late on the run: the crane. Its ball hangs drawn back; bumped, it lets go ---
TRIG2 = np.array([-22., 4746.]); STAND2 = np.array([-51., float(snow(-51., 4822.)), 4822.]); YAW2 = 0.; O2 = np.array([-12., float(snow(-12., 4830.)), 4830.]); B_ = Stage(NAME, O2, TRIG2, snow, 12.6, 20, mark=(1., .05, .25), lit=(1., .05, .30)); C = B_.S; t = C.t; r = B_.r
GO, TURN, FAR_ = .25, 4.4, 58.; SNAP = GO + TURN * 1.75; LAST = 11.4; swing = lambda t: -FAR_ * np.cos(2 * np.pi * np.maximum(t - GO, 0) / TURN)
pivot = np.array([STAND2[0] + REACH, STAND2[1] + HIGH, STAND2[2]]) - O2; low = float(B_.ground(pivot[0], pivot[2])); DROP = pivot[1] - low - WR - .7; s_ = DROP / LONG # so long that the ball just clears the snow
T2 = Show(25, 10); tt = T2.t; T2.put(P['crane'], T2.bones(np.tile([0., 0, 0], (T2.n, 1)))); hang = quat((0, 0, 1), -FAR_ + 0 * tt); idle = np.where(tt < .02, 1., 0.) + pop(tt, 21.5, 1.); piv2 = np.tile([REACH, HIGH, 0.], (T2.n, 1)); back = np.array([-math.sin(math.radians(FAR_)), -math.cos(math.radians(FAR_)), 0.])
T2.put(P['cable'], T2.bones(piv2, idle, hang), scale=(1, s_, 1)); T2.put(P['wreck'], T2.bones(piv2 + DROP * back, idle, hang))
a = np.radians(swing(t)); on_ = pivot + DROP * np.stack([np.sin(a), -np.cos(a), 0 * a], -1); q = np.maximum(t - SNAP, 0); z = pivot[2] + 19. * q; x = pivot[0] - 10 * (1 - np.exp(-2.2 * q)); x = x + (snow.mid(z + O2[2]) + 4 * np.sin(q * 1.4) - O2[0] - x) * smooth(0, 3., q); free = np.stack([x, B_.ground(x, z) + WR + hops(q, [0, .7, 1.3, 1.8], [2.4, 1.2, .5]) + .7 * (1 - smooth(0, .4, q)), z], -1); ball_ = np.where((t < SNAP)[:, None], on_, free)
turn = np.where((t < SNAP)[:, None], quat((0, 0, 1), np.degrees(a)), rolling(ball_, WR, C.fps)); C.put(P['wreck'], C.bones(ball_, (t < LAST) * 1., turn)); loose = np.where(t < SNAP, np.degrees(a), -24 * np.sin((t - SNAP) * 3.4) * np.exp(-np.maximum(t - SNAP, 0) * .5)); C.put(P['cable'], C.bones(np.tile(pivot, (C.n, 1)), 1 - smooth(LAST, LAST + .1, t), quat((0, 0, 1), loose)), scale=(1, s_, 1))
B_.danger.add(t, ball_, WR + .5, 1.25, LAST - .05, 'WRECKED!', 0., high=WR + .5, push=8.8, drain=.15, every=.1); B_.soft.lay('track', (pivot[0], pivot[2]), 2 * DROP * math.sin(math.radians(38)), .0, SNAP, B_.ground, wide=2 * WR + .4, yaw=90, tint=(1., .05, .30), alpha=.9, n=7)
m = (t >= SNAP + .1) & (t <= LAST); B_.soft.path(ball_[m, 0], ball_[m, 2], t[m], B_.ground, 2 * WR, 1.6, tint=(1., .05, .30), alpha=.88)
passes = [GO + TURN * (.25 + .5 * k) for k in range(4)]
for q0 in passes: burst(B_.soft, [pivot[0], low + .5, pivot[2]], q0, 3, 3, 11, 7, 11, 1.5)
# two snowmen: one in the way of the first swing, one of the swing back
for k, (sx_, bang) in enumerate(((STAND2[0] + REACH + 9.5, passes[0] + .13), (STAND2[0] + REACH - 12.5, passes[1] + .17))):
    base_ = B_.on(sx_, STAND2[2]); C.put(P['snowman'], C.bones(np.tile(base_, (C.n, 1)), pop(t, .12 * k, .4, .2) * (t < bang)), scale=.82); n = 9; to = 1 if k == 0 else -1; v = np.stack([to * r.uniform(-2, 15, n), r.uniform(9, 19, n), r.uniform(-4, 17, n)], -1); at0 = base_ + np.stack([0 * v[:, 0], np.linspace(1, 8, n), 0 * v[:, 0]], -1); f = fall(C, at0, v, bang, floor=lambda x, z: B_.ground(x, z) + .7, gone=10.2 + r.uniform(0, 1, n), grow=.05, g=17.); B_.boomed(base_ + [0, 4, 0], bang, 1.2, fire=(.5, .8, 1.), n=5)
    for m in range(n):
        C.put(P[f'lump{m % 2}'], f + m, scale=r.uniform(.8, 1.5)); rest = np.array(C.pos[f + m])[int(9.8 * C.fps), :3]
        if m % 2 == 0: B_.danger.add(t, rest - [0, .7, 0], 2.5, bang + 1.6, 10., 'SNOWBALLED!', bang + .1, high=2.2, push=6.5, deep=.7); B_.soft.lay('mark', rest[[0, 2]], 6.5, bang + .1, bang + 1.6, B_.ground, after=.3, tint=(1., .05, .25))
for k, (d, aside, hit) in enumerate(((214, 2, 5.6), (224, -4, 5.8), (262, -1, 7.0))): B_.lob(P[f'lump{k % 2}'], pivot + [0, -8, 0], B_.line(TRIG2[1] + d, aside), TRIG2[1] + d, hit, 1.6, 4.4, 1.5, say='SNOWBALLED!', deep=.6, lie=2.4, trail=(.8, .9, 1.), light=1., boom=1.4, rest=3., fire=(.5, .8, 1.)) # what it knocks off up there comes down in front
B_.boomed(ball_[int(LAST * C.fps) - 1], LAST, 1.5, n=5); flash(B_.soft, pivot, SNAP, 14, (1., .8, .4), .4); B_.struck(tint=(1., .2, .5)); B_.danger.report()
if 'look' in ARG:
    light((1., .80, .62), (.40, .50, .80), 3.0, strength=.8); studio(NAME + 'B', T2, C, B_.soft, IM, [('t', (REACH * .5, 9, -46), (REACH * .42, 17, 0), 0, 60), ('s', pivot + [-14, -DROP + 6, -26], pivot + [2, -DROP + 5, 0], 1.0, 70)])
save(NAME, O, trigger, S, soft, danger, ring=[TRIG[0], float(snow(*TRIG)), TRIG[1]], at=list(STAND), yaw=YAW, word='STRIKE!', sub='You pulled the lever')
save(NAME, O2, T2, C, B_.soft, B_.danger, 'B', ring=[TRIG2[0], float(snow(*TRIG2)), TRIG2[1]], at=list(STAND2), yaw=YAW2, word='WRECKING BALL!', sub='You let the crane go', radius=9)

# === the long run's new country ===
import json as _j
def beacon(colour, tall=3.4): # what stands in the ring of an act without a machine of its own: a railwayman's lever in a drift
    T = Show(25, 10); t = T.t; one = lambda p: np.tile(np.array(p, float), (T.n, 1)); throw = 62 * smooth(.02, .30, t) * (1 - smooth(20.5, 22.5, t)) - 31
    T.put(P['base'], T.bones(one((0, 0, 0))), scale=.62); T.put(P['lever'], T.bones(one((0, .75, 0)), 1, quat((1, 0, 0), throw), one((0, 0, 0))), scale=1.2); return T
STREET = Snow(NAME); STREET.line = np.array(_j.load(open(f'{ROOT}/Assets/Alpspace/{NAME}/course.json'))['ways']['street'], float) # the course's own line runs over the roofs; these three acts are for who rides in the street
def third(ring, origin_z, seconds): # -> stage and trigger of one more act; its show's origin lies on the line at origin_z
    x = float(STREET.mid(origin_z)); O = np.array([x, float(STREET(x, origin_z)), float(origin_z)]); return Stage(NAME, O, np.array(ring, float), STREET, seconds, 20, mark=(1., .05, .25), lit=(1., .05, .30))
def done_(A, T, b, word, sub, radius=7):
    A.struck(tint=(1., .2, .5))
    if 'look' + b in ARG: light((1., .80, .62), (.40, .50, .80), 3.0, strength=.8); R = Ride(NAME, A.o, T, (A.ring[0], float(STREET(*A.ring)), A.ring[1]), 0., A.S, A.soft, IM, STREET.mid, speed=27., span=(-140, 420)); R.pics(LOOKS[b], f'city{b}_ride.jpg')
    A.danger.report(); save(NAME, A.o, T, A.S, A.soft, A.danger, b, ring=[A.ring[0], float(STREET(*A.ring)), A.ring[1]], at=[float(A.ring[0]), float(STREET(*A.ring)), float(A.ring[1])], yaw=0., word=word, sub=sub, radius=radius)

LOOKS = dict(C=(-1.5, .4, 2.2, 4., 5.4, 6.4, 7.4, 8.6, 10.), D=(-1.5, .4, 2.2, 3.4, 4.8, 6.2, 7.6, 9., 10.6), E=(-1.5, .4, 2.6, 3.6, 4.8, 6., 7.4, 9., 11.))

# --- the elevated line: the last train shakes off its snow, rolls, jumps the rails at the broken end and ploughs into the park ---
TRACK = _j.load(open(f'{ROOT}/Assets/Alpspace/{NAME}/track.json')) # x, y, z of the outer rails, written by tools/slopes/whiteout_city_more.py
tr = np.array(TRACK, float); tr = tr[tr[:, 2] < 1614]; A = third((tr[0][0] + 21., 1322.), 1640., 16.5); t = A.t; G0 = 19.; V0 = 27.; e_ = tr[-1]; d_ = (tr[-1] - tr[-6]) / np.linalg.norm(tr[-1] - tr[-6]) + np.array([-.34, 0, 0]); fly_ = [e_ + d_ * V0 * q - np.array([0, .5 * G0 * q * q, 0]) for q in np.arange(.05, 4, .05)]
air = [] # it jumps the rails to the outside: the car that hangs over the end stays where it is
for q in fly_:
    if q[1] < float(STREET(q[0], q[2])) + .3: break
    air.append(q)
land_ = air[-1]; zs = np.arange(land_[2] + 2, 1806, 2.); xs = land_[0] + (np.array([A.line(z) for z in zs]) - 11 - land_[0]) * smooth(land_[2], land_[2] + 95, zs); ground_ = np.stack([xs, np.asarray(STREET(xs, zs), float) + .15, zs], -1); road_ = np.concatenate([tr, np.array(air), ground_]) - A.o
arc_ = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(road_, axis=0), axis=1))]); hit_s = arc_[len(tr) + len(air) - 1]; gone_s = arc_[-1]; T_IN = 1.4; S0 = arc_[len(tr) - 1] - 9.; free_ = S0 + np.where(t < T_IN, 0, np.where(t < T_IN + V0 / 6.5, 3.25 * (t - T_IN) ** 2, V0 ** 2 / 13 + V0 * (t - T_IN - V0 / 6.5))); T_HIT = float(np.interp(hit_s, free_, t)); run = np.where(t < T_HIT, free_, hit_s + (gone_s - hit_s) * (1 - np.exp(-np.maximum(t - T_HIT, 0) / 1.35)))
on_road = lambda s: np.stack([np.interp(s, arc_, road_[:, k]) for k in range(3)], -1); STOP = min(T_HIT + 4.4, 15.2); firsts = []
for k in range(3):
    s = run - 18.2 * k; p = on_road(s); d = on_road(s + 5) - on_road(s - 5); d = np.where(np.linalg.norm(d, axis=1, keepdims=True) > 1e-3, d, [0, 0, 1.]); late = np.maximum(t - T_HIT - .6 * k, 0); sway = 1.6 * np.sin(t * 9 + k) * smooth(.2, T_IN, t) * (t < T_HIT) + 9 * np.sin(late * 2.6 + k * 2) * np.exp(-late * .5) * (late > 0) + (16 if k % 2 else -13) * smooth(.3, 2., late); sink = np.stack([0 * t, -4.6 * smooth(STOP - .5, STOP + .7, t), 0 * t], -1)
    turn = qmul(qmul(look(d), quat((0, 1, 0), (14 if k % 2 else -11) * smooth(.4, 2.4, late))), quat((0, 0, 1), sway)); A.S.put(P['traincar'], A.S.bones(p + sink, smooth(0, .25, t) * (t < STOP + .7), turn, light=1.3))
    A.danger.add(t, p, 3.4, T_HIT + .1 + .6 * k, STOP, 'MIND THE GAP!', T_HIT - 2.2, high=4.2, push=8.5, drain=.15); firsts.append(p)
    for q in (-6, 0, 6): burst(A.soft, p[0] + [0, 2.2, q], .02, 2, 4.6, 5, 6, 5, 1.4) # it wakes under its snow
m = (t >= T_HIT - .05) & (t <= STOP); A.soft.path(firsts[0][m, 0], firsts[0][m, 2], t[m], A.ground, 6.4, 2.2, tint=(1., .05, .30), alpha=.88)
for q in np.arange(T_IN + .4, T_HIT - .3, .55): i = int(q * 20); A.soft.add(firsts[0][i] + [3, .6, -6], (5, 4, 18), q, 1.2, 1.4, 5.5, 1.5, 3., 0, 0, (.90, .94, 1.), .7) # snow it sweeps off the deck
for q in np.arange(T_HIT, STOP - .4, .42): i = int(q * 20); burst(A.soft, firsts[0][i] + [0, .6, 6], q, 2, 3.4, 10, 9, 7, 1.6)
A.boomed(firsts[0][int(T_HIT * 20)], T_HIT, 1.9, n=6); A.boomed(firsts[1][int((T_HIT + .6) * 20)], T_HIT + .6, 1.4, n=4)
for k, (z, u, h_) in enumerate(((1392, 12, 3.4), (1448, -2, 5.0), (1508, 13, 6.6), (1590, 2, 8.2))): j = int(np.argmin(abs(tr[:, 2] - z + 24))); A.lob(P[f'lump{k % 2}'], tr[j] - A.o + [2, 2.5, 0], A.line(z, u), z, h_, 1.25, 4.0, 1.3, say='SNOWBALLED!', deep=.6, lie=1.8, trail=(.8, .9, 1.), light=1., boom=1.1, rest=2.4, fire=(.5, .8, 1.))
done_(A, beacon((1., .2, .3)), 'C', 'LAST STOP!', 'The train lets go of its bridge', 9) # wide enough for the street and for the roofs' line

# --- the harbour: the quay crane lets go of what it holds ---
mx = lambda z: float(STREET.mid(z)); LATE = 1.3; A = third((mx(3386) + 7., 3386.), 3560., 14.5 + LATE); boom_ = lambda u: np.array([mx(3488) + u, float(STREET(mx(3488) + 20, 3488)) + 40., 3488.]) - A.o
for k, (z, u, h_) in enumerate(((3478, 22, 2.5), (3512, 34, 3.6), (3548, 24, 5.0), (3592, 15, 6.4), (3636, 27, 7.8), (3694, 14, 9.3), (3742, 25, 10.8))):
    h_ += LATE # the ring stands where all three lines come together, 39 m above the first blow's old place
    yaw = [18, -34, 62, -12, 40, -58, 8][k]; fall_ = -13 - 8 * (k % 2); q = np.clip(t := A.t - (h_ - 1.5), 0, 1.5) / 1.5; turn = qmul(quat((0, 1, 0), yaw), quat((1, 0, .25), 150 * (1 - q) * (1 if k % 2 else -1) - fall_)); A.lob(P[f'freight{k % 3}'], boom_(26) if k < 3 else boom_(48) + [0, -6, 60. * (k - 2)], mx(z) + u, z, h_, 1.5, 6.4, 1.25, g=16., say='SPECIAL DELIVERY!', lie=2.8, push=8.5, drain=.15, sink=.55, boom=1.8, turn=turn, rest=5.2, lead=2.0, light=1.1, sparks=(1., .74, .35))
done_(A, beacon((.2, .6, 1.)), 'D', 'SPECIAL DELIVERY!', 'You let the crane go of its load', 9)

# --- the stadium: the wave goes round, and the snow joins in ---
A = third((mx(3906) + 5., 3906.), 4080., 15.) # the last hand is gone before the picture ends
for k, (z, hit) in enumerate(A.follow(12, 92., 282., 23., .5)):
    lane = [-16, 15, -2, -20, 9, 21, -9, 3, -17, 13, -4, 19][k]; A.poke(P[f'hand{k % 2}'], mx(z) + 6 + lane, z, max(hit, 2.4), 1.5, 3.3, 1.05, 9., say='LA OLA!', push=8., drain=.12, yaw=180 + 14 * math.sin(k * 2.3), tilt=5. * math.sin(k), wobble=9., boom=1.1, fire=((1., .25, .2), (.3, .55, 1.))[k % 2], light=1.1)
for k in range(16): # both stands throw up their snow, row after row
    z = 3992 + 15.5 * k; q = 1.2 + .52 * k
    for s_ in (-1, 1): x = mx(z) + 8 + s_ * 66; burst(A.soft, [x - A.o[0], float(np.nan_to_num(STREET(x, z), nan=float(STREET(mx(z), z)))) + 6 - A.o[1], z - A.o[2]], q, 1, 3.2, 9, 12, 3, 1.5)
done_(A, beacon((1., .8, .2)), 'E', 'LA OLA!', 'The whole stadium is up')
