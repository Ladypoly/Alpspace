"""What can be pressed, thrown, toasted and drunk in the hut, one mesh each round its pivot, for Assets/Alpspace/HutPlay (placed by tools/HutPlay.cs).
These pieces live in the game scene, which is loaded before the hut, so they carry a small picture of their own, cut from the hut's sheets here.
bash tools/hub_run.sh hub_play.py"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import hub_layout as L, hub_lib as B, hub_room as RM, hub_sheets as SH, hub_toys as TY, hub_yard as Y, hub_corner as K
from hub_lib import *
from hub_hq import *
from hub_hq import P3, to
from hub_toys import M_, E_
DET[0] = .85; OUT = os.path.join(L.WORK, '..', '..', 'Assets', 'Alpspace', 'HutPlay'); os.makedirs(OUT, exist_ok=True); SIZE = 512
WHITE = RM.WHITE; BLUE = (.10, .22, .62)

def flat(loops, z0, z1, bevel=.0008):
    """2D outlines (x right, y up) as a raised sign lying on the ground plane, its face up."""
    return [p.rot('X', -90) for p in solid2d(loops, -z1, -z0, bevel)]
def button(T, icon):
    q = [E_(lathe([(.0625, -.004), (.0625, .014), (.0585, .022), (.050, .0255), (0, .0275)], 24), T, 1, .9, 40)]
    sq = lambda w, h, x=0: [(x - w, -h), (x + w, -h), (x + w, h), (x - w, h)]; plus = [(-.007, -.026), (.007, -.026), (.007, -.007), (.026, -.007), (.026, .007), (.007, .007), (.007, .026), (-.007, .026), (-.007, .007), (-.026, .007), (-.026, -.007), (-.007, -.007)]
    for l in dict(next=([(-.024, -.026), (.013, 0), (-.024, .026)], sq(.0045, .026, .021)), minus=(sq(.026, .007),), plus=(plus,))[icon]: q += [E_(p, (1.15, 1.13, 1.05), 2, .4, 30) for p in flat([l], .024, .0295)]
    m = Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Rotation(math.radians(36.1), 4, 'X'); return [p.x(m) for p in q]
def mallow(stage):
    """Marshmallow with its middle at the pivot, lying along +x; it swells a little and wrinkles as it cooks."""
    T, a = (((1.24, 1.20, 1.14), .15), ((1.22, .86, .46), .3), ((.62, .33, .15), .45), ((.085, .07, .065), .2))[stage]; r = (.0195, .0208, .0212, .0196)[stage]
    p = lathe([(0, -.0185), (r * .84, -.018), (r, -.012), (r * 1.02, 0), (r, .012), (r * .84, .018), (0, .0185)], 14, .02 + .03 * stage, stage).rot('Y', 90); q = E_(p, (1, 1, 1), 1, a, 70)
    if stage: q = q.shade(lambda v: (lambda n: tuple(clamp(1.02 + n * k, .3, 1.5) for k in (.35, .55, .8)))(nz(v, 70, stage)))
    return [q.tint(*T)]
def stick():
    return [to(tube([(-.10, 0, 0), (.25, .008, .004), (.62, -.004, 0), (.835, 0, .002)], lambda t: .0090 - .0050 * t, 7), 'plank', 'window', 3, ang=60).tint(1.25), to(tube([(-.085, 0, 0), (.02, .001, .0005)], .0108, 7), 'tweed', 'window', 2, k=.6, ang=60).tint(1.5, .34, .26, a=.1)]
def mug(): return RM.mug(Matrix.Identity(4), RM.RED, False, 16) + [E_(lathe([(.0452, .056), (.0452, .072)], 16), WHITE, 1, .5)]
def cocoa(): return [to(lathe([(.0396, 0), (.030, .0008), (0, .0004)], 16), 'black', 'window', 0).tint(5.5, 2.6, 1.3, a=.8), to(lathe([(.014, .0012), (.005, .0016), (0, .0014)], 9), 'white', 'window', 0, k=60).tint(.95, .74, .56, a=.4)]
def pour(): return [to(tube([(0, 0, 0), (.001, 0, -.05), (0, 0, -.115)], lambda t: .0062 - .0016 * t, 7, up=(0, 1, 0)), 'black', 'window', 0).tint(5.5, 2.6, 1.3, a=.8)]
def arrow():
    q = []; w = .032
    for i in range(3): x = .115 + .10 * i; q += flat([[(x, -w), (x + .05, 0), (x, w), (x + .042, w), (x + .092, 0), (x + .042, -w)][::-1]], .0015, .005, .001)
    q += flat([[(.42, -.052), (.52, 0), (.42, .052)]], .0015, .005, .001); return [E_(p, (1.30, .92, .16), 1, .3, 30) for p in q]
def build():
    P = {}; T = math.radians; F = lambda p: [round(p[0], 4), round(p[2], 4), round(p[1], 4)]; J = Matrix.Translation((RM.JB['x'], RM.JB['y'], 0)) @ Matrix.Rotation(T(90), 4, 'Z')
    up = (J.to_3x3() @ (Matrix.Rotation(T(36.1), 3, 'X') @ V(0, 0, 1)))
    for (n, c, ic), x in zip((('Next', RM.RED, 'next'), ('Quieter', (.16, .42, .70), 'minus'), ('Louder', RM.YEL, 'plus')), RM.JBX): P['PlayButton' + n] = (button(c, ic), [(F(J @ RM.jb_desk(x, .095) @ V(0, 0, 0)), 0)], False)
    lt = RM.LT; spot = (lt['x1'] - .52 - 2.43, lt['y'], lt['h'] + .002); P['PlayStoneRed'] = (TY.stone(RM.RED), [(F(spot), 0)], False); P['PlayStoneBlue'] = (TY.stone(BLUE), [(F(spot), 0)], False); P['PlayArrow'] = (arrow(), [(F(spot), 0)], False)
    P['PlayBell'] = (TY.bell(), [(F((*Y.BELL, 2.005)), 0)], True); P['PlayBellRope'] = (TY.rope(), [(F((*Y.BELL, 1.700)), 0)], True); P['PlayGong'] = (TY.gong(), [(F((*Y.GONG, 1.905)), 0)], True)
    b = L.BOWL; p = K.pol(1.05, 62, .705, b); P['PlayStick'] = (stick(), [(F((p.x + .02 - .25 * math.cos(T(a)), p.y - .25 * math.sin(T(a)), p.z - .010 + .021 * i)), -a) for i, a in enumerate((205, 236, 268))], True)
    for i in range(4): P[f'PlayMallow{i}'] = (mallow(i), [], True)
    P['PlayMug'] = (mug(), [(F((5.80, y, .951)), -a) for y, a in ((-12.50, 200), (-12.34, 170), (-12.18, 215))], False); P['PlayCocoa'] = (cocoa(), [], False); P['PlayPour'] = (pour(), [], False)
    P['about'] = dict(desk=F(up), tap=F((5.845, -12.72, .969)), mallows=F((6.02, -12.18, 1.03)), fire=F((*b, .62)), spot=F(spot), score=[F((lt['x1'] + .055, lt['y'], 1.235))], song=[F((RM.JB['x'] - .061 + .0165, RM.JB['y'], 1.80))], logs=F(K.pol(1.62, 88, .1, b))); return P

def crop(px, u0, v0, u1, v1, w, h):
    """A patch of a sheet (v from the bottom, may run over the edge), averaged down to w x h."""
    H, W = px.shape[:2]; k = 6; x = ((u0 + (u1 - u0) * (np.arange(w * k) + .5) / (w * k)) * W).astype(int) % W; y = np.clip(((v0 + (v1 - v0) * (np.arange(h * k) + .5) / (h * k)) * H).astype(int), 0, H - 1)
    return px[np.ix_(y, x)].reshape(h, k, w, k, 4).mean((1, 3))
def atlas(parts):
    sheets = {}; boxes = []; PAD = 2
    for p in parts:
        if p.sheet not in sheets:
            im = bpy.data.images.load(os.path.join(L.WORK, '..', '..', 'Assets', 'Alpspace', 'Hub', 'Textures', p.sheet + '.png')); im.alpha_mode = 'CHANNEL_PACKED'; a = np.empty(len(im.pixels), np.float32); im.pixels.foreach_get(a); sheets[p.sheet] = a.reshape(im.size[1], im.size[0], 4)
        t = np.array([q for f in p.t for q in f]); a, b = t.min(0), t.max(0); d = max((max(v[i] for v in p.v) - min(v[i] for v in p.v)) for i in range(3)); big = clamp(d * 640, 18, 170); W = max((b - a).max(), 1e-5)
        w, h = (max(4, round(big * q / W)) for q in (b - a)); boxes.append([h, w, p, a, np.maximum(b - a, 1e-5)])
    img = np.zeros((SIZE, SIZE, 4), np.float32); x = y = row = 0; used = 0
    for h, w, p, a, s in sorted(boxes, key=lambda e: (-e[0], -e[1])):
        W, H = w + 2 * PAD, h + 2 * PAD
        if x + W > SIZE: x = 0; y += row; row = 0
        assert y + H <= SIZE, f'the picture is full: {y + H}'
        e = s / (w, h) * PAD; img[y:y + H, x:x + W] = crop(sheets[p.sheet], a[0] - e[0], a[1] - e[1], a[0] + s[0] + e[0], a[1] + s[1] + e[1], W, H)
        o = np.array((x + PAD, y + PAD)); p.t = [[tuple((o + (np.array(q) - a) / s * (w, h)) / SIZE) for q in f] for f in p.t]; p.sheet = 'HutPlay'; x += W; row = max(row, H); used += W * H
    im = bpy.data.images.new('HutPlay', SIZE, SIZE, alpha=True); im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(img.ravel()); im.filepath_raw = os.path.join(OUT, 'HutPlay.png'); im.file_format = 'PNG'; im.save(); print('PICTURE', SIZE, f'filled {used / SIZE ** 2:.0%}, height {y + row}')

if __name__ == '__main__':
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    P = build(); about = P.pop('about'); atlas([p for ps, _, _ in P.values() for p in ps]); mat = bpy.data.materials.new('HutPlay'); obs = []
    for n, (ps, at, od) in P.items():
        o = finish(n, ps, bpy.context.scene.collection, mat); o.data.uv_layers.remove(o.data.uv_layers['lm']); o.data.calc_loop_triangles(); obs.append(o); print(n, len(o.data.loop_triangles), 'triangles', [round(q, 3) for q in o.dimensions])
    B.export_fbx(obs, os.path.join(OUT, 'HutPlay.fbx')); json.dump(dict(about='Pieces of the hut that are played with: where they stand (Unity, hut-local metres, turn about Y) and whether outdoors. Written by tools/hub_play.py', points=about, pieces=[dict(name=n, outdoors=od, places=[dict(position=p, rotY=round(a, 1)) for p, a in at]) for n, (_, at, od) in P.items()]), open(os.path.join(OUT, 'hut_play.json'), 'w', newline='\n'), indent=1)
    for i, o in enumerate(obs): o['cell'] = 'Toy'; o.location = (.35 * (i % 5), -.35 * (i // 5), .0) if o.dimensions.length < .4 else (1.8 + .7 * (i % 5), -.35 * (i // 5), .5)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(L.WORK, 'corner', 'play.blend')); print('SUM', sum(len(o.data.loop_triangles) for o in obs))
