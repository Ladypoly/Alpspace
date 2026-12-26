"""What can be pressed, thrown, toasted and drunk in the hut, one mesh each round its pivot, for Assets/Alpspace/HutPlay (placed by tools/HutPlay.cs).
These pieces live in the game scene, which is loaded before the hut, so they carry a small picture of their own, cut from the hut's sheets here.
bash tools/hub_run.sh hub_play.py"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
import hub_layout as L, hub_lib as B, hub_room as RM, hub_sheets as SH, hub_toys as TY, hub_yard as Y, hub_corner as K, hub_ware as W, hub_more as X
from hub_room import S180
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
    p = lathe([(0, -.0185), (r * .74, -.0183), (r * .92, -.0160), (r, -.0110), (r * 1.02, 0), (r, .0110), (r * .92, .0160), (r * .74, .0183), (0, .0185)], 16.0, .02 + .03 * stage, stage).rot('Y', 90); q = E_(p, (1, 1, 1), 1, a, 70)
    if stage: q = q.shade(lambda v: (lambda n: tuple(clamp(1.02 + n * k, .3, 1.5) for k in (.35, .55, .8)))(nz(v, 70, stage)))
    return [q.tint(*T)]
def stick():
    return [to(tube([(-.10, 0, 0), (.25, .008, .004), (.62, -.004, 0), (.835, 0, .002)], lambda t: .0090 - .0050 * t, 7), 'plank', 'window', 3, ang=60).tint(1.25), to(tube([(-.085, 0, 0), (.02, .001, .0005)], .0108, 7), 'tweed', 'window', 2, k=.6, ang=60).tint(1.5, .34, .26, a=.1)]
def mug(): return W.mug(RM.RED, stripe=W.LINER, inner=W.LINER)
def cocoa(): return [to(lathe([(.0412, .0010), (.0399, .0001), (.0370, -.0003), (.030, .0004), (0, .0004)], 26.0), 'black', 'window', 0).tint(5.5, 2.6, 1.3, a=.8), to(lathe([(.014, .0012), (.005, .0016), (0, .0014)], 14.0), 'white', 'window', 0, k=60).tint(.95, .74, .56, a=.4)]
def pour(): return [to(tube([(0, 0, 0), (.001, 0, -.05), (0, 0, -.115)], lambda t: .0062 - .0016 * t, 7, up=(0, 1, 0)), 'black', 'window', 0).tint(5.5, 2.6, 1.3, a=.8)]
def arrow():
    q = []; w = .032
    for i in range(3): x = .115 + .10 * i; q += flat([[(x, -w), (x + .05, 0), (x, w), (x + .042, w), (x + .092, 0), (x + .042, -w)][::-1]], .0015, .005, .001)
    q += flat([[(.42, -.052), (.52, 0), (.42, .052)]], .0015, .005, .001); return [E_(p, (1.30, .92, .16), 1, .3, 30) for p in q]
CK = X.CK; GLOBE = K.pol(2.02, 101) + V(.075, .075, .462)      # the snow globe stands on the round side table on the side of the room, the mugs behind it
def globe():
    """Turned foot with a brass band, snow inside round a small hut and three firs."""
    b = [W.wood(lathe([(.050, 0), (.054, .004), (.054, .012), (.048, .017), (.044, .026), (.047, .032), (.047, .037), (.036, .040), (0, .040)], 28.0), .55, 1), W.metal(lathe([(.0475, .0325), (.0492, .0335), (.0492, .0365), (.0475, .0375)], 28.0), 1.0)]
    b.append(W.glaze(lathe([(.0372, .040), (.0425, .052), (.0418, .0560), (.034, .0600), (.022, .0630), (.012, .0625), (0, .0640)], 22.0), (1.2, 1.25, 1.35), 1, .15, ang=80)); h = lambda P: P.mv(-.004, .002, .0615)
    b.append(W.wood(h(rbox(.026, .020, .014, .001)), .5, 2)); rf = lambda s: h(rbox(.021, .027, .0035, .001).rot('Y', s * 40).mv(s * .0072, 0, .0165)); b += [W.glaze(rf(s), (1.2, 1.25, 1.35), 3, .15) for s in (-1, 1)]; b.append(W.glaze(h(bx(.005, .0012, .008).mv(0, -.0104, .001)), (2.2, 1.3, .35), 4)); b.append(W.glaze(h(bx(.0045, .0045, .010).mv(.007, .003, .018)), (.45, .16, .12), 5))
    for x, y, s in ((.022, .006, 1.0), (-.024, -.004, .8), (.010, .021, 1.2)): b += [W.glaze(lathe([(.0085 * s, 0), (.0035 * s, .010 * s)], 9.0).mv(x, y, .058 + z * s), (.10, .26, .16), 6, .2) for z in (.002, .008, .014)] + [W.glaze(lathe([(.0052 * s, 0), (0, .010 * s)], 9.0).mv(x, y, .058 + .020 * s), (1.0, 1.1, 1.1), 7, .2)]
    return b
def glass(): return [W.glaze(lathe([(.0370, .0390)] + [(.0480 * math.sin(math.radians(t)), .0720 - .0480 * math.cos(math.radians(t))) for t in range(56, 180, 11)] + [(0, .120)], 24.0), (1, 1, 1), 1, ang=180)]
def flakes(seed):
    r = rnd(seed); P = Part()
    while len(P.f) < 72:
        p = V(r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))
        if p.length > .93 or p.z * .043 < -.012: continue
        c = p * .043; a, b = V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)).normalized(), V(r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)); b = a.cross(b).normalized(); s = r.uniform(.0009, .0016); n = len(P.v); P.v += [c + a * s, c + b * s, c - a * s, c - b * s]; P.f += [[n, n + 1, n + 2, n + 3], [n + 3, n + 2, n + 1, n]]; P.uv += [[(0, 0), (.002, 0), (.002, .002), (0, .002)]] * 2
    return [W.glaze(P, (1.6, 1.65, 1.75), 1, .1)]
def cuckoo():
    """Painted wooden bird on its perch, looking into the room (+y); it slides out of the clock."""
    b = lathe([(.0, -.030), (.0055, -.024), (.0098, -.010), (.0105, .002), (.0085, .012), (.0088, .020), (.0082, .027), (.0045, .033), (0, .0345)], 14.0).rot('X', -62); q = [W.band(W.glaze(b, (.20, .42, .66), 1, .5, ang=80), lambda r, z: None)]
    q.append(W.glaze(lathe([(.0088, 0), (.0078, .005), (0, .0085)], 12.0).rot('X', -110).mv(0, .004, -.003), (.96, .82, .55), 2, ang=80)); q.append(W.glaze(lathe([(.0032, 0), (0, .011)], 7.0).rot('X', -82).mv(0, .0345, .0125), (.95, .55, .10), 3)); q += [W.glaze(lathe([(.0017, 0), (0, .0011)], 7.0).rot('Y', 90 * s).mv(s * .0078, .0285, .0150), (.06, .06, .07), 4, .8) for s in (-1, 1)]
    q += [W.glaze(rbox(.0022, .024, .010, .0008).rot('X', 28).mv(s * .0102, -.004, -.004), (.12, .28, .48), 5) for s in (-1, 1)]; q.append(W.wood(tube([(0, .006, -.0165), (0, -.026, -.0165)], .0030, 7.0), .8)); q.append(W.wood(rbox(.020, .016, .003, .0008).mv(0, .006, -.017), .8)); return [a.x(Matrix.Scale(.8, 4)) for a in q]
def shutter():
    """The little door over the cuckoo; its hinge is at x = 0 on the left."""
    s = [[(.0, -.026), (.059, -.026), (.059, .026), (.0295, .047), (0, .026)]]; f, b = solid2d([[(x - .059, z) for x, z in s[0]]], 0, .005, .0012); q = Part([V(.059 - x, -.0052, z) for x, z in s[0]], [[0, 1, 2, 3, 4]]); q.uv = [[(v.x, v.z) for v in q.v]]
    if (q.v[1] - q.v[0]).cross(q.v[2] - q.v[0]).y > 0: q.f = [q.f[0][::-1]]; q.uv = [q.uv[0][::-1]]      # its inner side, seen when it stands open
    return [W.glaze((f + b).x(S180), (.62, .13, .10), 1, .4), W.wood(q, .8), W.metal(lathe([(.0028, 0), (.0024, .003), (0, .004)], 9.0).rot('X', -90).mv(.050, 0, .0), 1.0)]
def pendulum(): return [W.wood(tube([(0, 0, .02), (0, 0, -.135)], .0026, 6.0, up=(0, 1, 0)), .9), W.metal(lathe([(.0, -.0030), (.018, -.0025), (.0225, 0), (.018, .0035), (0, .0050)], 22.0).rot('X', -90).mv(0, .002, -.150), 1.0)]
def build():
    P = {}; T = math.radians; F = lambda p: [round(p[0], 4), round(p[2], 4), round(p[1], 4)]; J = Matrix.Translation((RM.JB['x'], RM.JB['y'], 0)) @ Matrix.Rotation(T(90), 4, 'Z')
    up = (J.to_3x3() @ (Matrix.Rotation(T(36.1), 3, 'X') @ V(0, 0, 1)))
    for (n, c, ic), x in zip((('Next', RM.RED, 'next'), ('Quieter', (.16, .42, .70), 'minus'), ('Louder', RM.YEL, 'plus')), RM.JBX): P['PlayButton' + n] = (button(c, ic), [(F(J @ RM.jb_desk(x, .095) @ V(0, 0, 0)), 0)], False)
    lt = RM.LT; spot = (lt['x1'] - .52 - 2.43, lt['y'], lt['h'] + .002); P['PlayStoneRed'] = (TY.stone(RM.RED), [(F(spot), 0)], False); P['PlayStoneBlue'] = (TY.stone(BLUE), [(F(spot), 0)], False); P['PlayArrow'] = (arrow(), [(F(spot), 0)], False)
    P['PlayBell'] = (TY.bell(), [(F((*Y.BELL, 2.005)), 0)], True); P['PlayBellRope'] = (TY.rope(), [(F((*Y.BELL, 1.700)), 0)], True); P['PlayGong'] = (TY.gong(), [(F((*Y.GONG, 1.905)), 0)], True)
    b = L.BOWL; p = K.pol(1.05, 62, .705, b); P['PlayStick'] = (stick(), [(F((p.x + .02 - .25 * math.cos(T(a)), p.y - .25 * math.sin(T(a)), p.z - .010 + .021 * i)), -a) for i, a in enumerate((205, 236, 268))], True)
    for i in range(4): P[f'PlayMallow{i}'] = (mallow(i), [], True)
    P['PlayMug'] = (mug(), [(F((5.80, y, .951)), -a) for y, a in ((-12.50, 200), (-12.34, 170), (-12.18, 215))], False); g = F(GLOBE); P['PlayGlobe'] = (globe(), [(g, 0)], False); P['PlayGlobeGlass'] = (glass(), [(g, 0)], False); P['PlayFlakes'] = (flakes(1), [(F(GLOBE + V(0, 0, .0745)), 0)], False); P['PlayFlakes2'] = (flakes(2), [(F(GLOBE + V(0, 0, .0745)), 0)], False)
    c = V(*CK); P['PlayCuckoo'] = (cuckoo(), [(F(c + V(0, .060, .128)), 0)], False); P['PlayShutter'] = (shutter(), [(F(c + V(-.0295, .1035, .124)), 0)], False); P['PlayPendulum'] = (pendulum(), [(F(c + V(0, .030, -.168)), 0)], False)
    P['PlayCocoa'] = (cocoa(), [], False); P['PlayPour'] = (pour(), [], False)
    P['about'] = dict(desk=F(up), clock=F(CK), tap=F((5.845, -12.72, .969)), mallows=F((6.02, -12.18, 1.03)), fire=F((*b, .62)), spot=F(spot), score=[F((lt['x1'] + .055, lt['y'], 1.235))], song=[F((RM.JB['x'] - .061 + .0165, RM.JB['y'], 1.80))], logs=F(K.pol(1.62, 88, .1, b))); return P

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
