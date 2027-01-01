"""Alpspace hub: the one place for positions and sizes. Unity hub-local metres (x right, y up, z forward).
Pure Python. Run as a script it writes Assets/Alpspace/Hub/hub_layout.json."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_flow as FL
ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT = os.path.join(ROOT, 'Assets', 'Alpspace', 'Hub'); WORK = os.path.join(ROOT, 'output', 'hub')

# --- building -------------------------------------------------------------------------------------------------------
IX, IZ0, IZ1 = 7.7, -13.2, -1.6          # interior half width, back, front
OX, OZ0, OZ1 = 8.1, -13.6, -1.2          # outer wall faces
DOOR_W, DOOR_H = 3.2, 2.65
WALL_H, PITCH = 2.97, math.radians(28)    # wall top at the inner face of the side walls, roof pitch
def roof_y(x): return WALL_H + (IX - abs(x)) * math.tan(PITCH)      # underside of the roof boards
EAVE_X, ROOF_Z0, ROOF_Z1 = 9.2, -14.6, 0.9
DX, DZ0, DZ1 = 10.0, -1.2, 11.0          # terrace deck half width, back, front
FIRE = (-4.1, -9.1)      # room made smaller by hub_snug.py: it moves the models, the numbers here are where they stand since
TABLE = (0.0, -7.2); TABLE_R, TABLE_H = 1.25, 0.82      # the round table under the chandelier, where one sits together
MAP, MAP_YAW = (4.5, 6.4), 40      # the table with the mountains: out on the terrace, on the way from the door to the gondola. Turn clockwise from above; who chooses stands on its hut side and looks over it at the gondola
STOOLS = [(round(1.62 * math.cos(math.radians(54 + 72 * k)), 3), round(1.62 * math.sin(math.radians(54 + 72 * k)), 3)) for k in range(5)]      # stumps round TABLE, from its middle
def at_map(x, z):
    """From the map table's own axes (z away from who stands at its controls) -> hut-local (x, z)."""
    q = FL.turn(x, z, MAP_YAW); return MAP[0] + q[0], MAP[1] + q[1]
# the three gates are gone since the mode is set at the table; hub_flow.py still knows where they stood (hub_tableout.py takes them out)
GATES = {'gateRace': -6.0, 'gateTricks': 0.0, 'gateFreeride': 6.0}; GATE_Z = 8.6      # as hub_yard.py models them, like PODIUM below; where they stand now: hub_flow.py
LESSON, LESSON_YAW, LESSON_W = (9.20, 3.05), 97, 3.30      # the big board that teaches riding and tricks, in the gap of the fence left of the hut; read from the hut's side. Clockwise from above
BOWL = (-6.9, 3.0); CABLE = (12.1, 2.6); DOCK, DOCK_Y = (13.6, 13.4), .12      # CABLE: where hub_yard.py models the station; DOCK: where it stands since the hut lies on its cliff (hub_bowl.py moves it), middle of the walk-in gondola, its door to -x
CAP = (0.0, -2.0, 24.0)

def sstep(a, b, v):
    t = min(1.0, max(0.0, (v - a) / (b - a))); return t * t * (3 - 2 * t)
def r_eff(x, z):
    """Distance measure of the summit cap: a circle behind, a rounded rectangle with a straight front edge."""
    if z < -2: 
        return math.hypot(x, z + 2)
    k = sstep(-2, 10, z); w = 10.0 * k
    return 24 * math.hypot(max(abs(x) - w, 0) / (24 - w), (z + 2) / 24)
def snow_y(x, z, detail=True):
    if z >= 11: h = -0.02 - 0.58 * (z - 11) / 11
    else: h = -0.25 + 0.23 * sstep(8.5, 11, z)
    side = sstep(8.5, 13.5, abs(x)); back = 1 - sstep(3, 13, z)
    m = max(side, back)
    if detail:
        n = 0.5 * math.sin(0.55 * x + 1.3 + 0.8 * math.sin(0.31 * z)) + 0.5 * math.sin(0.47 * z - 0.6 + 0.9 * math.sin(0.27 * x + 2))
        h += 0.13 * n * m * (1 - sstep(20, 22, z) * (1 - side))
    d = r_eff(x, z) - 21.5
    if d > 0: h -= (0.09 * d * d) * m
    return h

def catenary(a, b, sag, n):
    return [tuple(a[i] + (b[i] - a[i]) * t - (sag * 4 * t * (1 - t) if i == 1 else 0) for i in range(3)) for t in [k / (n - 1) for k in range(n)]]
# string lights: (start, end, sag, bulbs)
_t = 2.87
STRINGS_IN = [((-7.5, _t, -3.4), (0, _t + .12, -3.4), .42, 11), ((0, _t + .12, -3.4), (7.5, _t, -3.4), .42, 11),
              ((-7.5, _t, -6.4), (-1.875, _t + .1, -6.4), .38, 8), ((1.875, _t + .1, -6.4), (7.5, _t, -6.4), .38, 8),
              ((0, _t + .12, -11.95), (7.5, _t, -11.95), .42, 11), ((-7.5, _t, -11.95), (0, _t + .12, -11.95), .42, 11)]
STRINGS_OUT = [((-8.4, 3.02, -1.0), (-9.75, 3.05, 5.2), .5, 9), ((-9.75, 3.05, 5.2), (-9.75, 3.05, 10.7), .45, 8),      # on the right the string ends at its post: the big board stands where it ran on to the eave
               ((9.75, 3.05, 5.2), (9.75, 3.05, 10.7), .45, 8)]

def box(cx, cz, w, d, y0, y1, rot=0, name=''): return dict(c=[round(cx, 3), round((y0 + y1) / 2, 3), round(cz, 3)], s=[round(w, 3), round(y1 - y0, 3), round(d, 3)], rotY=round(rot, 2), name=name)
def arc_boxes(c, r0, r1, a0, a1, n, y0, y1, name):
    out = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * (i + .5) / n); rm = (r0 + r1) / 2; w = 2 * r1 * math.sin(math.radians((a1 - a0) / n / 2))
        out.append(box(c[0] + rm * math.cos(a), c[1] + rm * math.sin(a), r1 - r0, w * .96, y0, y1, -math.degrees(a), name))
    return out
SOFA = dict(r0=2.45, r1=3.35, a0=118, a1=262)      # degrees, counter-clockwise from +x in the x,z plane
def fence_path():
    """Rope fence round the rim, and an unseen wall above it (solids): from the lane's left front corner round the back to the right front corner."""
    left = [(-10.6, 21.7), (-10.8, 19.2)]
    pts = []
    for i in range(0, 27):
        a = math.radians(122 + (418 - 122) * i / 26); dx, dz = math.cos(a), math.sin(a); r = 5.0
        while r_eff(r * dx, -2 + r * dz) < 20.6: r += .05
        pts.append((r * dx, -2 + r * dz))
    return left + pts + [(10.8, 19.2), (10.6, 21.7)]

def solids():
    s = []; H = WALL_H
    s += [box(-7.9, -7.4, .44, 12.4, 0, H, 0, 'wall_left'), box(7.9, -7.4, .44, 12.4, 0, H, 0, 'wall_right'), box(0, -13.4, 16.2, .44, 0, 5.0, 0, 'wall_back')]
    w = OX - DOOR_W / 2
    s += [box(sg * (DOOR_W / 2 + w / 2), -1.4, w, .4, 0, 4.5, 0, 'wall_front') for sg in (-1, 1)] + [box(0, -1.4, DOOR_W, .4, DOOR_H, 4.5, 0, 'door_head')]
    s += [box(*FIRE, 2.2, 1.9, 0, .62, 0, 'fireplace'), box(*FIRE, 1.9, 2.2, 0, .62, 0, 'fireplace'), box(*FIRE, 1.6, 1.6, 1.95, 3.4, 0, 'hood')]
    s += arc_boxes(FIRE, SOFA['r0'], SOFA['r1'], SOFA['a0'], SOFA['a1'], 7, 0, .46, 'sofa_seat') + arc_boxes(FIRE, SOFA['r1'] - .28, SOFA['r1'], SOFA['a0'], SOFA['a1'], 7, .46, .92, 'sofa_back')
    s += [box(*TABLE, 2.4, 1.0, 0, TABLE_H, a, 'map_table') for a in (0, 90)] + [box(*TABLE, 2.3, 1.0, 0, TABLE_H, a, 'map_table') for a in (45, 135)]
    s += [box(4.7, -10.65, .7, 5.0, 0, .95, 0, 'bar'), box(6.05, -12.9, 2.0, .5, 0, .95, 0, 'bar_return'), box(7.42, -10.65, .5, 5.0, 0, 2.3, 0, 'back_bar')]
    s += [box(7.49, -4.45, .42, 5.1, 0, 2.3, 0, 'rack'), box(0, -12.95, 2.0, .35, .95, 2.3, 0, 'trophies')]
    s += [box(-5.5, -4.2, .8, .8, 0, .95, 0, 'barrel_table')]
    t = -math.degrees(math.atan2(SHOW_R[1], SHOW_R[0])); s += [box(show(r, 0)[0], show(r, 0)[2], .13, .13, 0, 2.62, t, 'show_post') for r in (-SHOW_POST, SHOW_POST)] + [box(*SHOW, .55, .55, 0, .16, a, 'show_drum') for a in (0, 45)]
    s += [box(TABLE[0] + x, TABLE[1] + z, .46, .46, 0, .44, a, 'round_stool') for x, z in STOOLS for a in (0, 45)]
    s += [box(*MAP, 2.4, 1.0, 0, TABLE_H, MAP_YAW + a, 'map_table_out') for a in (0, 90)] + [box(*MAP, 2.3, 1.0, 0, TABLE_H, MAP_YAW + a, 'map_table_out') for a in (45, 135)]
    s += [box(*at_map(a * 1.33, .30), .14, .14, -.3, 2.3, MAP_YAW, 'table_post') for a in (-1, 1)]      # hub_table.py's frame over the map
    s += [box(*LESSON, LESSON_W + .2, .16, -.7, 2.9, LESSON_YAW, 'lesson')]      # hub_lesson.py
    # terrace rails, open at the gondola and along the whole front
    import hub_terrace      # its rail, seats and lookout, and the old left rail with the way out to it
    s += hub_terrace.solids() + [box(9.9, .2, .16, 2.6, 0, 1.05, 0, 'rail'), box(9.9, 7.3, .16, 7.2, 0, 1.05, 0, 'rail')]
    s += [box(sg * 9.9, 11.0, .34, .34, 0, 2.0, 0, 'rail_post') for sg in (-1, 1)]
    s += [box(*BOWL, 1.05, 1.05, 0, .62, a, 'fire_bowl') for a in (0, 45)]
    s += arc_boxes(BOWL, 1.75, 2.38, 125, 235, 3, 0, .46, 'bowl_bench')
    s += [box(5.6, .123, 2.0, .60, 0, .46, 0, 'bench'), box(-3.4, -.55, 1.0, .7, 0, .95, 8, 'crates'), box(8.7, -.4, 1.1, .8, 0, 1.0, -6, 'crates')]
    # cable car: station platform rails, mast, docked gondola
    s += [box(DOCK[0] - .95, DOCK[1] - 2.57, 1.4, 1.2, -.4, 5.0, 0, 'mast')]
    d, y = DOCK, DOCK_Y      # the gondola's walls, benches and roof; doors are shut by the page (AL_DockShut) while none stands here
    s += [box(d[0], d[1] + sg * 1.6, 4.7, .2, y - .3, y + 2.8, 0, 'dock_side') for sg in (-1, 1)] + [box(d[0] + 2.35, d[1], .2, 3.3, y - .3, y + 2.8, 0, 'dock_front'), box(d[0], d[1], 4.8, 3.3, y + 2.62, y + 2.9, 0, 'dock_roof')]
    s += [box(d[0] - 2.33, d[1] + sg * 1.22, .16, .66, y - .3, y + 2.8, 0, 'dock_jamb') for sg in (-1, 1)] + [box(d[0] + .12, d[1] + sg * 1.24, 2.55, .48, y, y + .5, 0, 'dock_bench') for sg in (-1, 1)]
    s += [box(d[0] - 3.3, d[1] + sg * 1.06, 1.6, .08, y - .2, y + 1.0, 0, 'dock_rail') for sg in (-1, 1)] + [box(d[0] - 3.3, d[1] + 1.85, .3, 1.9, -.3, 2.6, -30, 'dock_sign')]
    # what the second hut brought: long table and its benches, jukebox, drying rack, benches, trough, bell and gong
    for x, z, sx, sz, y1, n in ((4.1, -5.9, 3.4, .7, .8, 'long_table'), (4.1, -6.6, 3.1, .60, .45, 'long_bench'), (4.1, -5.2, 3.1, .60, .45, 'long_bench'), (-7.42, -2.66, .5, .9, 1.56, 'jukebox'), (-3.15, -1.98, 1.75, .5, 1.52, 'drying_rack'),
                                (4.37, -2.053, 2.1, .59, .45, 'window_bench'), (7.46, -7.575, .38, 1.1, .45, 'coat_bench'), ): s.append(box(x, z, sx, sz, 0, y1, 0, n))
    s += [box(*FL.at(k), sx, sz, 0, y1, FL.MOVES[k][2], n) for k, sx, sz, y1, n in (('trough', .6, 1.7, .64, 'snow_trough'), ('bell', 1.1, .3, 2.1, 'bell_frame'), ('gong', 1.2, .3, 2.0, 'gong_frame'))]
    f = fence_path()
    for a, b in zip(f, f[1:]):
        if a[0] + b[0] < -20 and a[1] > -20 or a[1] > 17 and a[0] < 0: continue      # over the cliff the way is free: whoever jumps lands on a board (AL_PadOut). Under the trick ramp's flight the wall is only half as high
        L = math.dist(a, b); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); y = snow_y(*m)
        s.append(box(*m, .12, L, y - .8, y + (15 if m[0] < -5 and m[1] < -18 else 30), math.degrees(math.atan2(b[0] - a[0], b[1] - a[1])), 'rim_fence'))
    return s

# riding gear on the rack: (name, height of centre, z, width, length, spacing). Twelve designs, each turns on its own upright rod between ledge and shelf
RACK_Z = (-6.93, -4.45, -1.97); LEDGE = .12      # posts of the rack; top of the ledge
GEAR_X = 7.42
GEAR = [(f'gear{k}', 1.12, round((-2.235 if k < 6 else -4.715) - .39 * (k % 6), 3), .32, 1.78, .39) for k in range(12)]
PIC_X = (-6.92, -4.76); PIC_LAMP = (-12.96, 2.56)      # picture lamps on the back wall: x, then depth and height
CASE_LAMPS = ((2.335, -12.935), (1.922, -12.945), (1.503, -12.935)); CASE_X = (-.52, 0, .52)      # lamp strips under the boards of the trophy cabinet: height and depth, then the places of the light
RACK_LAMPS = (-5.69, -4.45, -3.21)      # along the rack
def RACK_LAMP(z): return (6.67, z, 2.64)      # middle of a shade's mouth (x, z, height)
# show frame left of the rack: like a small carved lift gate, a board turns between its posts
SHOW = (6.05, -2.35); SHOW_F = (-.40 / math.hypot(.40, .92), -.92 / math.hypot(.40, .92)); SHOW_R = (-SHOW_F[1], SHOW_F[0])      # centre, front, and to the right for one who stands before it (x, z)
SHOW_POST, SHOW_HEAD, SHOW_PAD = .60, (1.18, .38, 2.34, .085), (1.02, .085)      # posts out from the centre; slate field: width, height, height of its middle, in front of the centre; paddles: height, in front
def show(r, y, f=0): return (SHOW[0] + SHOW_R[0] * r + SHOW_F[0] * f, y, SHOW[1] + SHOW_R[1] * r + SHOW_F[1] * f)

# the winners' podium on the terrace, its front to the hut's door side (-x). Steps: (place, sideways, width, height), sideways along -z
PODIUM = (8.05, 5.0); POD_D = .94
POD_STEPS = ((1, 0.0, .98, .62), (2, -.97, .94, .42), (3, .97, .94, .28))
POD_LOGS = ((4, -2.02, .02, .15), (5, 2.02, .02, .13), (6, -2.72, -.42, .11))      # (place, sideways, forward, height) of the three stumps beside it
def podium_spots():
    out = [(p, 0, h, -s) for p, s, w, h in POD_STEPS] + [(p, -f, h + .015, -s) for p, s, f, h in POD_LOGS]
    return sorted((p, q[0], h, q[1]) for p, dx, h, dz in out for q in [FL.at('podium', dx, dz)])

def layout():
    V = lambda *a: [round(float(v), 3) for v in a]
    FW, BK, LT, RT = V(0, 0, 1), V(0, 0, -1), V(-1, 0, 0), V(1, 0, 0)
    def facing(x, z, k): q = FL.turn(x, z, FL.MOVES[k][2]); return V(q[0], 0, q[1])
    bulbs = lambda S: [dict(start=V(*a), end=V(*b), sag=s, bulbs=[V(*p) for p in catenary(a, b, s, n + 2)[1:-1]]) for a, b, s, n in S]
    L = {
        'about': 'Alpspace hub sockets. Unity hub-local metres, Y up, +Z out of the door towards the slope. Written by tools/hub_layout.py.',
        'version': 1,
        'spawn': dict(position=V(0, 0, -11.2), forward=FW, clearRadius=1.5),
        'door': dict(position=V(0, 0, -1.4), forward=FW, width=DOOR_W, height=DOOR_H),
        'mapTable': dict(position=V(MAP[0], TABLE_H, MAP[1]), yaw=MAP_YAW, forward=V(*(lambda q: (q[0], 0, q[1]))(FL.turn(0, -1, MAP_YAW))), topHeight=TABLE_H, radius=TABLE_R),
        'roundTable': dict(stools=[V(TABLE[0] + x, .465, TABLE[1] + z) for x, z in STOOLS], position=V(TABLE[0], TABLE_H, TABLE[1]), topHeight=TABLE_H, radius=TABLE_R),
        'specialsBoard': dict(position=V(-2.63, 1.85, -13.02), forward=FW, width=3.0, height=1.7),
        'leaderboard': dict(position=V(2.33, 1.85, -13.02), forward=FW, width=2.4, height=1.7),
        'trophyShelf': dict(position=V(0, 1.12, -12.96), forward=FW, width=1.9, height=1.3, depth=.32),
        'rackSnowboard': dict(position=V(7.32, 1.15, -5.6), forward=LT, width=2.4, height=2.0),
        'rackSkis': dict(position=V(7.32, 1.15, -3.1), forward=LT, width=2.0, height=2.0),
        'gearMounts': [dict(name=n, position=V(GEAR_X, y, z), forward=LT, spacing=s) for n, y, z, w, l, s in GEAR],
        'gearShow': dict(position=V(SHOW[0], 0, SHOW[1]), forward=V(SHOW_F[0], 0, SHOW_F[1]), header=dict(position=V(*show(0, SHOW_HEAD[2], SHOW_HEAD[3])), forward=V(SHOW_F[0], 0, SHOW_F[1]), width=SHOW_HEAD[0], height=SHOW_HEAD[1]),
                         **{n: dict(position=V(*show(sg * SHOW_POST, *SHOW_PAD)), forward=V(SHOW_F[0], 0, SHOW_F[1]), radius=.13) for n, sg in (('paddleBoard', -1), ('paddleSkis', 1))}),
        'fire': dict(position=V(FIRE[0], .55, FIRE[1]), radius=.55),
        'fireBowl': dict(position=V(BOWL[0], .62, BOWL[1]), radius=.38),
        'chimneyTop': dict(position=V(FIRE[0], 8.53, FIRE[1])),
        'cableCar': dict(position=V(DOCK[0] - 3.3, DOCK_Y, DOCK[1]), forward=RT, gondola=V(DOCK[0], DOCK_Y, DOCK[1]), doorWidth=1.74),
        'slopeStart': dict(position=V(0, -.6, 22), forward=FW, width=17.0),
        'stringLights': bulbs(STRINGS_IN) + bulbs(STRINGS_OUT),
        'summitFrontEdge': [V(x, snow_y(x, 22), 22) for x in range(-22, 23, 2)],
        'podium': [dict(place=p, position=V(x, y, z), forward=facing(-1, 0, 'podium')) for p, x, y, z in podium_spots()],
        'solids': solids()}
    return L

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    t = json.dumps(layout(), indent=1)
    import re
    t = re.sub(r'\[\s+([^\[\]{}]*?)\s+\]', lambda m: '[' + re.sub(r'\s+', ' ', m.group(1)) + ']', t)
    open(os.path.join(OUT, 'hub_layout.json'), 'w', encoding='utf-8').write(t + '\n'); print('layout written', len(t))
