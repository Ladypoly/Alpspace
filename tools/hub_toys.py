"""The hut's moving pieces, each a mesh of its own round its pivot: decoration that hangs or lies about, and the shapes of the stones, bell, rope and gong that tools/hub_play.py makes playable. Used by hub_hut.py.
build() gives name -> (parts, place, turn in degrees, outdoors). Not static, no lightmap: their light is a pair of colours in the material."""
import math
import hub_corner as K, hub_layout as L, hub_room as RM, hub_yard as Y
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
WHITE, RED, NAVY, BLK, YEL = RM.WHITE, RM.RED, RM.NAVY, RM.BLK, RM.YEL
def M_(P, s=1, T=1.0, reg='brass', a=.95, ang=45, k=1.0): T = T if isinstance(T, tuple) else (T,) * 3; return to(P, reg, 'window', s, ang=ang, k=k).tint(*T, a=a)
def E_(P, T, s=1, a=.6, ang=45): return to(P, 'enamel', 'window', s, k=60, ang=ang).tint(*T, a=a)
def stone(T):
    """Small table curling stone, 11 cm across: polished granite, painted cap, brass handle. Pivot under its middle."""
    r = .054; q = to(lathe([(r * .80, 0), (r, .014), (r * .94, .029), (r * .60, .036)], 16), 'enamel', 'window', 3, k=14, ang=70).tint(.42, .43, .46, a=.95); return [q, E_(lathe([(r * .62, .0355), (r * .54, .042), (0, .0425)], 10.0), T, 1, .8, 50), M_(tube(smooth_path([(0, 0, .040), (0, 0, .054), (.012, 0, .060), (.040, 0, .058)], 6), .0048, 5), 1)]
def snowball():
    q = to(lathe([(.0480 * math.sin(math.pi * i / 8), -.0480 * math.cos(math.pi * i / 8)) for i in range(9)], 16.0).fn(lambda p: p * (1 + .05 * nz(p, 24, 4) + .022 * nz(p, 70, 9))), 'white', 'window', 3, k=30, ang=90).tint(1.20, 1.24, 1.32, a=.1); return [q]
def bell():
    """Summit bell, pivot at the bolt it hangs from."""
    b = [(.150, -.300), (.156, -.290), (.128, -.245), (.108, -.170), (.098, -.105), (.070, -.070), (.022, -.060), (.020, -.02), (0, -.015)]; q = M_(lathe(b, 26.0), 1, (1.22, .86, .62), ang=60, a=.92); inn = M_(lathe([(0, -.085), (.082, -.115), (.110, -.24), (.150, -.300)], 16.0), 2, .45); return [q, inn, M_(tube([(0, 0, -.08), (0, 0, -.27)], .008, 5, (False, False), up=(0, 1, 0)), 1, 1.0, 'iron'), M_(lathe([(0, -.318), (.026, -.300), (.022, -.268), (0, -.262)], 8), 1, 1.0, 'iron')]
def rope():
    """Bell rope, pivot at its upper end; knot and tassel at hand height."""
    f = lambda P, T=1.0: to(P, 'tweed', 'window', 1, k=.5, ang=70).tint(1.5 * T, 1.2 * T, .85 * T); return [f(tube([(0, 0, 0), (.004, .003, -.35), (0, 0, -.72)], .009, 6, (False, False), up=(0, 1, 0))), f(lathe([(0, -.765), (.022, -.752), (.026, -.735), (.020, -.716), (.008, -.708)], 8), .9), f(lathe([(.030, -.86), (.018, -.78), (.008, -.760)], 8), 1.05), f(lathe([(0, -.86), (.030, -.86)], 8), .5)]
def gong():
    """Bronze disc with a beaten boss, pivot on the line its two cords hang from."""
    z = -.42; d = lambda s: lathe([(.335, 0), (.332, .020), (.318, .026), (.13, .020), (.112, .046), (0, .058)] if s > 0 else [(.335, 0), (.320, .016), (0, .012)], 30.0).rot('X', 90 * s).mv(0, 0, z); q = [M_(d(1), 1, (1.0, .86, .72), ang=35, k=1.6), M_(d(-1), 2, (.8, .70, .60), ang=35, k=1.6)]; return q + [M_(tube([(s * .17, 0, 0), (s * .165, 0, z + .285)], .006, 4, (False, False), up=(0, 1, 0)), 1, .8, 'black', .2) for s in (-1, 1)]
def log(s): r = (.062, .055, .068)[s]; return [roundlog((-.21, 0, 0), (.21, 0, 0), r, 'bark', f'tl{s}', 9, .25, caps=(True, True), wob=.06, end='end_log')]
def medal(T, rib):
    """Medal on its ribbon, pivot at the hook."""
    q = to(sheet(lambda u, v: ((u - .5) * .034, -.004 - .003 * v, -.15 * v), 1, 1, .0015), 'enamel', 'window', 1, k=60).tint(*rib, a=.1); return [q] + [M_(lathe([(.032, 0), (.0285, .0036), (0, .0032)], 22.0).rot('X', 90 * s).mv(0, -.0065, -.178), s + 2, tuple(1.25 * c for c in T), k=.8, a=.80, reg='metal') for s in (1, -1)] + [M_(Part([V(x, -.0104, z - .178) for x, z in ((-.021, -.011), (-.005, .012), (.003, .001), (.009, .007), (.021, -.011))], [[0, 4, 2, 1], [2, 4, 3]]).boxuv(), 5, tuple(.36 * c for c in T), k=.8, a=.6, reg='metal')]
def build():
    """name -> (parts, places [(x, y, z, turn in degrees)], outdoors). Pieces that look alike share one mesh and stand in several places."""
    T = {}
    for i, (n, c, r) in enumerate((('Gold', (1.32, .92, .30), RED), ('Silver', (1.20, 1.24, 1.30), NAVY), ('Bronze', (1.05, .56, .30), (.14, .34, .24)))): T[f'HutToyMedal{n}'] = (medal(c, r), [(-.32 + .32 * i, -14.385, 1.455, 180)], False)
    tx, ty = Y.TROUGH; T['HutToySnowball'] = (snowball(), [(tx + a, ty + b, .58 + c, 70 * i) for i, (a, b, c) in enumerate(((-.05, -.50, .012), (.06, -.30, .012), (-.03, .10, .018), (.07, .42, .010)))], True)
    bx_, by = L.BOWL
    q = K.pol(1.62, 88, 0, (bx_, by)); T['HutToyLog'] = (log(0), [(q.x, q.y + d, z, 4 * i - 3 + 180 * (i == 1)) for i, (d, z) in enumerate(((-.075, .062), (.065, .056), (-.005, .165)))], True)
    return T
