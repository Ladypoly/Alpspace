"""The specials: how the body moves in them, written as functions and baked into numbers for the seats (RideBuild.Ubers). The board and the props are the shader's (AlpUber.hlsl, read here through
uber_hlsl.py), so feet that stand on the board follow it wherever it goes. python tools/uber_moves.py checks that nothing passes through the board and writes Assets/Alpspace/Ride/uber_moves.json
Unity axes: x right, y up, z ahead, seen from the point the ride turns about; the deck hangs .85 under it. Turns of the whole rider are not in here, they stand in page/src/tricks.ts.
The hips never move: the app holds them on the seat. All else goes round them. In a headset the head and the hands are the player's own: a pose has to work without its arms."""
import json, math, sys
import numpy as np
import uber_hlsl as U
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; OUT = ROOT / "Assets/Alpspace/Ride/uber_moves.json"; STEPS = 24  # pictures a move, evenly over its time

# --- small vectors, turns as (x, y, z, w) like Unity ---
add = lambda a, b: tuple(p + q for p, q in zip(a, b)); sub = lambda a, b: tuple(p - q for p, q in zip(a, b)); mul = lambda a, k: tuple(p * k for p in a); dot = lambda a, b: sum(p * q for p, q in zip(a, b)); size = lambda a: math.sqrt(dot(a, a))
cross = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]); mix = lambda a, b, t: tuple(p + (q - p) * t for p, q in zip(a, b)); norm = lambda a: mul(a, 1 / (size(a) or 1))
def times(a, b): x1, y1, z1, w1 = a; x2, y2, z2, w2 = b; return (w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2)
def turn(q, v): u = q[:3]; t = mul(cross(u, v), 2); return add(add(v, mul(t, q[3])), cross(u, t))
def about(axis, deg): h = math.radians(deg) / 2; return (*mul(norm(axis), math.sin(h)), math.cos(h))
def euler(x, y, z): return times(times(about((0, 1, 0), y), about((1, 0, 0), x)), about((0, 0, 1), z))  # Unity's order
def slerp(a, b, t):
    d = dot(a, b); b = b if d > 0 else mul(b, -1); d = min(1, abs(d)); w = math.acos(d)
    return norm(mix(a, b, t)) if w < 1e-3 else norm(add(mul(a, math.sin((1 - t) * w) / math.sin(w)), mul(b, math.sin(t * w) / math.sin(w))))
soft = lambda t: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, t))); span = lambda s, a, b: soft((s - a) / (b - a)); pi = math.pi
def over(a, by, b, u): return add(add(mul(a, (1 - u) ** 2), mul(by, 2 * u * (1 - u))), mul(b, u * u))  # from a to b in a bow
def hold(s, a=.2, b=.8): return span(s, 0, a) * (1 - span(s, b, 1))  # in, there, and out again

# --- how they ride (RideBuild.Board, RideBuild.Skis), feet by where they stand on the deck ---
DECK = .85; STILL = (0, 0, 0, 1)
RIDE = {
    "board": dict(pelvis=(-.10, -.03, -.02), hips=euler(0, 58, 0), chest=(.02, .45, .10), feet=[(0, .05, .27), (0, .05, -.27)], toes=[euler(0, 72, 0), euler(0, 96, 0)], knees=[(.32, -.35, .34), (.34, -.35, -.26)], hands=[(.18, .16, .62), (.30, .20, -.46)], palms=[euler(0, 10, 0), euler(0, 110, 0)], yaw=58),
    "skis": dict(pelvis=(0, -.05, -.12), hips=STILL, chest=(0, .42, .10), feet=[(-.12, .05, -.02), (.12, .05, -.02)], toes=[STILL, STILL], knees=[(-.13, -.35, .4), (.13, -.35, .4)], hands=[(-.36, .08, .38), (.36, .08, .38)], palms=[euler(0, 15, 0), euler(0, -15, 0)], yaw=0),
}
def deck(gear, m, s, points): return U.board(points, m, s, skis=float(gear == "skis")) - (0, DECK, 0)  # points of the board, from the hips' point
class Frame:
    """One moment: the board as the shader has it, and the body. Starts as the riding pose with the feet on the deck, wherever that is."""
    def __init__(f, gear, m, s):
        r = RIDE[gear]; f.r, f.gear, f.m, f.s, f.vr = r, gear, m, s, False; f.pelvis = r["pelvis"]; f.hips = r["hips"]; f.chest = r["chest"]; f.hands = list(r["hands"]); f.palms = list(r["palms"]); f.knees = list(r["knees"])
        f.feet = [f.on(p) for p in r["feet"]]; f.toes = [times(f.tilt(p), q) for p, q in zip(r["feet"], r["toes"])]; a = math.radians(r["yaw"]); f.fwd = (math.sin(a), 0, math.cos(a)); f.side = (math.cos(a), 0, -math.sin(a))
    def tilt(f, p):  # how the board stands at that point of it
        o, x, z = (np.array(k) for k in (f.on(p), f.on(add(p, (.02, 0, 0))), f.on(add(p, (0, 0, .02))))); z = (z - o) / np.linalg.norm(z - o); x = x - o; x -= z * (x @ z); x /= np.linalg.norm(x); y = np.cross(z, x); m = np.stack([x, y, z], 1); w = math.sqrt(max(0, 1 + m[0, 0] + m[1, 1] + m[2, 2])) / 2
        if w > .05: return ((m[2, 1] - m[1, 2]) / (4 * w), (m[0, 2] - m[2, 0]) / (4 * w), (m[1, 0] - m[0, 1]) / (4 * w), w)
        return about((0, 0, 1), 180)
    def on(f, p): return tuple(deck(f.gear, f.m, f.s, [p])[0])
    def body(f, ahead, up, right): return add(f.pelvis, add(add(mul(f.fwd, ahead), (0, up, 0)), mul(f.side, right)))  # from the hips, the way the body faces
    def lean(f, w, ahead, up, right=0): f.chest = mix(f.chest, f.body(ahead, up, right), w)
    def hand(f, w, i, p, q=None): f.hands[i] = mix(f.hands[i], p, w); f.palms[i] = slerp(f.palms[i], q or f.r["hips"], w)
    def foot(f, w, i, p, q): f.feet[i] = mix(f.feet[i], p, w); f.toes[i] = slerp(f.toes[i], q, w)
    def loose(f, s, i, k, high=-.66): f.foot(span(s, 0, .06) * (1 - span(s, .94, 1)), i, f.body(.06, high, .11 * k), f.r["toes"][i])  # out of the bindings, before the board goes anywhere
    def knee(f, w, i, p): f.knees[i] = mix(f.knees[i], p, w)
    def face(f, w, deg): f.hips = slerp(f.r["hips"], euler(0, deg, 0), w)
SIDES = ((0, -1), (1, 1))  # left, right

def ahead(f, w): f.face(w, 0); f.fwd, f.side = norm(mix(f.fwd, (0, 0, 1), w)), norm(mix(f.side, (1, 0, 0), w))  # the whole body turns to where the ride goes
def yeti(gear, s):  # knees in the face, arms round them: the ball needs the room
    w = hold(s, .20, .82); f = Frame(gear, 1, s); f.lean(w, .30, .31)
    for i, k in SIDES: f.knee(w, i, f.body(.50, .45, .17 * k)); f.hand(w, i, f.body(.44, .02, .09 * k), times(f.r["hips"], euler(25, -60 * k, 0)))
    return f
def cowbell(gear, s):  # hanging in the yoke with the arms wide, long and stiff; the legs go after the bell and never get there
    f = Frame(gear, 2, s); v = span(s, 0, .06) * (1 - span(s, .94, 1)); w = hold(s, .10, .92); ahead(f, w); f.lean(w, .0, .49); a = float(U.ENV["BellSwing"](s, 0.)); go = 58 * math.sin(a); f.chest = add(f.chest, (0, 0, .14 * math.sin(a) * w))
    for i, k in SIDES: q = euler(go + 9 * k * math.sin(a * 2), 0, 0); f.foot(v, i, add(f.pelvis, turn(q, (.12 * k, -.76, .02))), times(q, euler(38, 0, 0))); f.knee(v, i, add(f.pelvis, turn(q, (.12 * k, -.35, .6)))); f.hand(w, i, f.body(.02, .62, .50 * k), euler(-55, 60 * k, 0))
    return f
def fondue(gear, s):  # sitting in the air like a frog with the pot between the feet, both hands on the fork
    f = Frame(gear, 3, s); v = span(s, 0, .07) * (1 - span(s, .93, 1)); w = hold(s, .20, .84); ahead(f, w); f.lean(w, .10 + .05 * math.sin(s * 40) * w, .43)
    for i, k in SIDES: f.foot(v, i, f.body(.20 + .10 * w, -.66 + .12 * w, (.12 + .33 * w) * k), euler(5, 42 * k * w, 0)); f.knee(v, i, f.body(.35, .12, (.12 + .75 * w) * k)); f.hand(hold(s, .24, .72), i, f.on((.13 * k, 0, -.24 - .16 * i)), euler(-20, -30 * k, 0))
    return f
def cable(gear, s):  # sitting on the plank, pedalling as if that drove it, holding on to the ropes
    f = Frame(gear, 4, s); v = span(s, 0, .07) * (1 - span(s, .93, 1)); w = hold(s, .10, .90); ahead(f, w); f.lean(w, -.02, .46); go = span(s, .16, .30) * (1 - span(s, .74, .84)); a = 2 * pi * 4 * s
    for i, k in SIDES:
        p = a + i * pi; f.foot(v, i, f.body(.34 + .17 * math.cos(p) * go, -.50 + .17 * math.sin(p) * go, .12 * k), euler(20 + 25 * math.sin(p) * go, 0, 0)); f.knee(v, i, f.body(.9, .25, .14 * k)); f.hand(hold(s, .24, .78), i, f.body(.04, .56, .335 * k), euler(-60, 0, 0))
    return f
def alphorn(gear, s):  # leaning back as if in a deck chair, the horn between the knees; every toot kicks the feet up
    f = Frame(gear, 7, s); w = hold(s, .20, .84); ahead(f, w); f.lean(w, -.13, .45); v = span(s, 0, .08) * (1 - span(s, .92, 1)); toot = max(math.exp(-((s - .47) / .05) ** 2), math.exp(-((s - .71) / .05) ** 2))
    for i, k in SIDES:
        f.foot(v, i, f.body(.10 + .52 * w + .06 * toot, -.70 + .22 * w + .42 * toot, (.12 + .15 * w) * k), euler(-35 * w - 30 * toot, 18 * k * w, 0)); f.knee(v, i, f.body(.5, .2, (.14 + .25 * w) * k)); f.hand(hold(s, .24, .78), i, (-.08 * (gear == "board") + .13 * k, .40 - .03 * i, .28 + .07 * i), euler(0, -50 * k, 0))
    return f
def avalanche(gear, s):  # a lumberjack on a log that gets faster and faster
    f = Frame(gear, 5, s); v = span(s, 0, .07) * (1 - span(s, .93, 1)); w = hold(s, .14, .88); ahead(f, w); f.lean(w, .04 + .10 * math.sin(s * 9), .46); go = span(s, .08, .22) * (1 - span(s, .82, .92)); a = 8 * pi * float(U.ENV["RunTurn"](s))
    for i, k in SIDES:
        p = a + i * pi; f.foot(v, i, f.body(-.34 * math.sin(p) * go, -.60 + .22 * max(0, -math.cos(p)) * go, .11 * k), euler((-10 - 45 * math.sin(p) * max(0, 1 - math.cos(p)) * .5) * go, 0, 0)); f.knee(v, i, f.body(.7, -.05, .13 * k))
        f.hand(w, i, f.body(.10 + .16 * math.sin(p), .42 + .12 * math.cos(p * .5 + i), .46 * k), euler(-30, 40 * k, 0))
    return f
def edelweiss(gear, s):  # the splits, arms up
    f = Frame(gear, 6, s); v = hold(s, .14, .88); l = span(s, 0, .06) * (1 - span(s, .94, 1)); w = hold(s, .2, .8); f.lean(w, .04, .47)
    for i, k in SIDES:
        on = 1 - 2 * i; f.foot(l, i, f.body(.05, -.62, .12 * k) if gear == "skis" else add(f.pelvis, (.06, -.62, .22 * on)), f.r["toes"][i]); f.foot(v, i, add(f.pelvis, (.04, -.17, .76 * on)), euler(0, 90, 0) if gear == "board" else euler(-20 if on > 0 else 50, 0, 0)); f.knee(v, i, add(f.pelvis, (.12, .25, .40 * on)))
        f.hand(w, i, f.body(-.04, .60, .56 * k), times(f.r["hips"], euler(-65, 35 * k, 0)))
    return f
def storm(gear, s):  # a flag in the wind of it: both legs stream out behind and flap
    f = Frame(gear, 8, s); v = span(s, 0, .06) * (1 - span(s, .94, 1)); w = hold(s, .16, .84); ahead(f, w); f.lean(w, .30, .36)
    for i, k in SIDES:
        flap = math.sin(s * 34 - .9) ; f.foot(v, i, f.body(.02 - .74 * w, -.62 + .52 * w + .17 * flap * w, .11 * k), euler(72 * w, 0, 0)); f.knee(v, i, f.body(.4 - .78 * w, -.35 + (.05 + .5 * math.sin(s * 34)) * w, .12 * k)); f.hand(w, i, f.body(.22, .52 + .06 * k * math.sin(s * 30), .50 * k), euler(-20, 0, 0))
    return f
MOVES = {1: ("Yeti Roll", yeti), 2: ("Cowbell Spin", cowbell), 3: ("Fondue Flip", fondue), 4: ("Cable Car", cable), 5: ("Avalanche", avalanche), 6: ("Edelweiss", edelweiss), 7: ("Alphorn", alphorn), 8: ("Summit Storm", storm)}

# --- the sled for three (RideGraph.Places, RideBuild.SledSeat). Its seats themselves move a little in these: SHIFT, the same sums as in the graph ---
PLACES = ((0, -.47, .10), (0, -.26, -.555), (0, 0, -1.13))
SIT = (dict(chest=(0, .42, -.05), foot=(.075, -.61, .83), toes=-55, knee=(.25, -.12, .50), hand=(.10, -.18, .345), palm=(0, -15, 0)), dict(chest=(0, .42, .05), foot=(.232, -.80, -.06), toes=0, knee=(.30, -.20, -.10), hand=(.22, -.30, -.44), palm=(25, 0, 0)), dict(chest=(0, .42, .10), foot=(.2035, -.7835, -1.06), toes=0, knee=(.21, -.38, -.80), hand=(.09, .135, -.985), palm=(0, 0, 0)))
SHIFT = {9: ((0, .22, 0), (0, .16, 0), (0, .06, 0)), 10: ((0, .24, -.05), (0, .26, -.50), (0, .20, -1.02))}
SHIFTS = {9: (0, .16, .80, .94), 10: (.02, .28, .735, .92)}  # when they go there and back
def shift(m, place, s): a, b, c, d = SHIFTS[m]; return mul(SHIFT[m][place], span(s, a, b) * (1 - span(s, c, d)))
class Seat(Frame):
    """one of the three on the sled. All of it is seen from the hips, which go with the seat"""
    def __init__(f, place, m, s):
        q = SIT[place]; o = PLACES[place]; both = lambda v: [sub((v[0] * k, v[1], v[2]), o) for _, k in SIDES]; f.place, f.m, f.s, f.vr, f.gear = place, m, s, False, "sled"; f.at = add(o, shift(m, place, s)); f.pelvis = (0, 0, 0); f.hips = STILL; f.chest = q["chest"]; f.feet, f.knees, f.hands = both(q["foot"]), both(q["knee"]), both(q["hand"])
        f.toes = [euler(q["toes"], 0, 0)] * 2; f.palms = [euler(q["palm"][0], q["palm"][1] * k, 0) for _, k in SIDES]; f.r = dict(hips=STILL); f.fwd, f.side = (0, 0, 1), (1, 0, 0)
def trip(place, s):  # as if nothing had happened: legs up, a cup in the right hand
    f = Seat(place, 9, s); w = span(s, 0, .15) * (1 - span(s, .80, .94)); sip = math.exp(-((s - .70 - .05 * place) / .07) ** 2); f.lean(w, (-.16, -.05, -.05)[place], .44)
    for i, k in SIDES:
        if place == 0: f.foot(w, i, (.07 * k, -.02 + .05 * k * math.sin(s * 22), .74), euler(-60, 0, 0)); f.knee(w, i, (.12 * k, .4, .35))  # stretched out, the ankles rocking
        else: f.foot(w, i, (-.13 * k, -.05 - .07 * i, .24 + .07 * i), euler(20, -70 * k, 0)); f.knee(w, i, (.62 * k, .12, .32))  # cross-legged
        f.hand(w, i, mix((.24, .20, .26), (.10, .52, .24), sip) if k > 0 else (-.30, .04, .20), euler(0, -20 * k, 0))
    return f
def flag(place, s):  # flat out in the wind, one hanging on to the other
    f = Seat(place, 10, s); w = span(s, 0, .24) * (1 - span(s, .752, .92)); beat = s * 34 - 1.1 * place; f.lean(w, .40, .26 + .03 * math.sin(beat))
    for i, k in SIDES:
        f.foot(w, i, (.10 * k, .04 + .17 * math.sin(beat - 1.3), -.79), euler(78, 0, 0)); f.knee(w, i, (.12 * k, -.55 + .45 * math.sin(beat - .6), -.42)); f.hand(w, i, (.09 * k + .07 * (place == 0), .20, .95) if place == 0 else (.12 * k, .06, .60), euler(0, 0, 0))
    return f
SLED = {9: ("Coffee Trip", trip), 10: ("Family Flag", flag)}

# --- the reference robot of the SDK, to see and to check it: metres ---
THIGH, SHIN, SOLE, HIP, NECK, ARM, FORE = .406, .421, .082, .086, .503, .29, .252
def bend(a, goal, hint, one, two):
    d = sub(goal, a); far = min(one + two - 1e-4, max(abs(one - two) + .12, size(d))); d = norm(d); h = sub(hint, a); h = sub(h, mul(d, dot(h, d))); h = norm(h) if size(h) > 1e-4 else (0, 0, 1)
    along = (one * one + far * far - two * two) / (2 * far); return add(a, add(mul(d, along), mul(h, math.sqrt(max(0, one * one - along * along))))), add(a, mul(d, far))
def headset(f):  # what others see of a player in VR: the body stands up under the player's own head and looks ahead, the hands hang down. Legs, hips and the board are left to tell the move
    f.chest = add(f.pelvis, (0, .46, .03)); f.hands = [add(f.pelvis, (.27 * k, .02, .12)) for _, k in SIDES]; f.palms = [STILL, STILL]; f.vr = True; return f
def figure(f):
    """joints of the rider: what is drawn and what is checked"""
    up = norm(sub(f.chest, f.pelvis)); right = (1, 0, 0) if f.vr else turn(f.hips, (1, 0, 0)); right = norm(sub(right, mul(up, dot(right, up)))); ahead = cross(right, up); j = {"hips": f.pelvis, "neck": add(f.pelvis, mul(up, NECK)), "ahead": ahead, "right": right, "up": up}
    j["head"] = add(add(j["neck"], mul(up, .16)), mul(ahead, .05))
    for i, k in SIDES:
        hip = add(f.pelvis, turn(f.hips, (HIP * k, 0, 0))); ankle = add(f.feet[i], turn(f.toes[i], (0, SOLE, 0))); knee, foot = bend(hip, ankle, f.knees[i], THIGH, SHIN); short = size(sub(ankle, foot))
        shoulder = add(j["neck"], add(mul(right, .167 * k), mul(up, -.036))); down = add(shoulder, add(add(mul(up, -.4), mul(right, .35 * k)), mul(ahead, -.25))); elbow, hand = bend(shoulder, f.hands[i], down, ARM, FORE)
        j[i] = dict(hip=hip, knee=knee, ankle=foot, short=short, shoulder=shoulder, elbow=elbow, hand=hand, reach=size(sub(hand, f.hands[i])), toes=f.toes[i])
    return j
def numbers(f): return [round(v, 4) for part in (f.hips, f.chest, f.feet[0], f.toes[0], f.feet[1], f.toes[1], f.knees[0], f.knees[1], f.hands[0], f.palms[0], f.hands[1], f.palms[1]) for v in part]
def gears(): return tuple(RIDE)

SKIN = {g: np.array([(x + dx, y, z) for x in at for dx in np.linspace(-w, w, 5) for z in np.linspace(-l, l, 41) for y in (0., .02)]) for g, at, w, l in (("board", (0,), .15, .78), ("skis", (-.12, .12), .05, .86))}  # points all over it
def close(p, q, skin):
    """how near a limb from p to q comes to the board: metres"""
    p, d = np.array(p), np.array(sub(q, p)); t = np.clip((skin - p) @ d / max(d @ d, 1e-9), 0, 1); return float(np.linalg.norm(skin - p - t[:, None] * d, axis=1).min())
def check():
    """nothing through the board, no leg longer than it is; on the way out and back as well"""
    bad = []
    for num, (name, move) in MOVES.items():
        for gear, vr in [(g, q) for g in gears() for q in (False, True)]:
            for n in range(97):
                s = n / 96; f = move(gear, s); f = headset(f) if vr else f; j = figure(f); skin = deck(gear, num, s, SKIN[gear]); parts = [("body", j["hips"], j["neck"], .12), ("head", j["head"], j["head"], .125)]
                for i, _ in SIDES: q = j[i]; parts += [(f"thigh {i}", q["hip"], q["knee"], .06), (f"shin {i}", q["knee"], mix(q["knee"], q["ankle"], .85), .045), *([] if vr else [(f"arm {i}", q["shoulder"], q["elbow"], .035), (f"forearm {i}", q["elbow"], mix(q["elbow"], q["hand"], .7), .03)])]
                for part, p, q, thick in parts:
                    d = close(p, q, skin) - thick
                    if d < -.005: bad.append((name, gear + (" in VR" if vr else ""), part, round(s, 2), round(d, 3)))
                for i, _ in SIDES:
                    if j[i]["short"] > .035: bad.append((name, gear + (" in VR" if vr else ""), f"leg {i} too short by", round(s, 2), round(-j[i]["short"], 3)))
                    if not vr and .3 < s < .7 and j[i]["reach"] > .09: bad.append((name, gear + (" in VR" if vr else ""), f"arm {i} too short by", round(s, 2), round(-j[i]["reach"], 3)))
    seen = {}
    for name, gear, part, s, d in bad: k = (name, gear, part); a = seen.setdefault(k, [s, s, d]); a[1] = s; a[2] = min(a[2], d)
    return [f"{k[0]}, {k[1]}: {k[2]}  {-v[2]:.3f} m, from {v[0]} to {v[1]}" for k, v in seen.items()]
def check_sled():
    """nobody touches the sled while it is away from under them, nor each other"""
    bad = {}; skin = np.load(ROOT.parent / "sled.npy")[::3] if (ROOT.parent / "sled.npy").exists() else None
    for num, (name, move) in SLED.items():
        for vr in (False, True):
            for n in range(97):
                s = n / 96; rows = []
                for place in range(3):
                    f = move(place, s); f = headset(f) if vr else f; j = figure(f); P = lambda v: np.array(add(v, f.at)); q = [("body", P(j["hips"]), P(j["neck"]), .12), ("head", P(j["head"]), P(j["head"]), .125)]
                    for i, _ in SIDES: l = j[i]; q += [(f"thigh {i}", P(l["hip"]), P(l["knee"]), .06), (f"shin {i}", P(l["knee"]), P(l["ankle"]), .045)]
                    rows.append(q)
                note = lambda *k: bad.setdefault((name + (" in VR" if vr else ""), *k), [s, s, 0])
                if .13 < s < (.81 if num == 10 else .83) and skin is not None:  # after that they sit down on it
                    for own in (0., 1.):
                        here = U.board(skin, num, s, own=own) - (0, DECK, 0)
                        for place, q in enumerate(rows):
                            for part, a, b, thick in q:
                                d = close(tuple(a), tuple(b), here) - thick
                                if d < 0: v = note(part + f" of {place} in the sled"); v[1] = s; v[2] = min(v[2], d)
                if .2 < s < .8:
                    for x, y in ((0, 1), (1, 2), (0, 2)):
                        for pa, a, b, ta in rows[x]:
                            for pb, c, d_, tb in rows[y]:
                                u = np.linspace(0, 1, 9)[:, None]; g = np.linalg.norm((a + (b - a) * u)[:, None] - (c + (d_ - c) * u)[None], axis=2).min() - ta - tb
                                if g < -.02: v = note(f"{pa} of {x} in {pb} of {y}"); v[1] = s; v[2] = min(v[2], g)
    return [f"{' '.join(map(str, k))}: {-v[2]:.3f} m, from {v[0]:.2f} to {v[1]:.2f}" for k, v in bad.items()]
def bake():
    all_ = {g: {} for g in gears()}
    for num, (name, move) in MOVES.items():
        for g in gears():
            frames = [move(g, i / STEPS) for i in range(STEPS + 1)]; rest = numbers(Frame(g, num, 0)); assert all(all(abs(a - b) < 2e-3 or abs(a + b) < 2e-3 for a, b in zip(rest, numbers(f))) for f in (frames[0], frames[-1])), name
            all_[g][num] = [numbers(f) for f in frames]
    all_["sled"] = {num: [[numbers(move(place, i / STEPS)) for i in range(STEPS + 1)] for place in range(3)] for num, (_, move) in SLED.items()}
    return {"steps": STEPS, "shift": {m: [SHIFTS[m], *SHIFT[m]] for m in SHIFT}, "pelvis": {g: RIDE[g]["pelvis"] for g in gears()}, **all_}
if __name__ == "__main__":
    wrong = ([] if "sled" in sys.argv else check()) + check_sled(); print("\n".join(wrong) or "nothing passes through anything")
    if "-n" not in sys.argv: OUT.write_text(json.dumps(bake(), separators=(",", ":")), encoding="utf-8", newline="\n"); print(OUT.name, OUT.stat().st_size, "bytes")
