"""What the yard got after the map table moved out: the big board TRICK SCHOOL in the gap of the fence between the hut and the gondola, with the keys for how one steers under its lessons; the trodden ramp of
snow up to the gondola, where before only its collider was; the heap with snowballs behind the second fort, which had gone with a gate; snow on the frame over the map. The low news board behind the
table leaves, and so do the gate, ropes and signs of the free ride. Edits HutYard.fbx, always from the copy in output/v4/was; the places for words and keys go to lesson.json (Unity axes, hut metres).
bash tools/hub_run.sh hub_lesson.py"""
import json, math, os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix, Vector
import hub_layout as L
from hub_lib import V, rbox, lathe, nz, solid2d, text_width, word
X0, X1 = 7.9, 9.5      # the ramp: where it leaves the snow, where the gondola's platform begins (hub_collision.py uses it as well)
W, H, MID = 3.20, 1.72, 1.90      # the board's face, and its middle above the snow
RED, GOLD, BLUE, FIR, NIGHT, CREAM = (.86, .10, .08), (.98, .66, .10), (.10, .40, .86), (.05, .36, .30), (.055, .075, .13), (.98, .93, .82)
KEY_W, KEY_H = .28, .26      # like the keys at the table, so the same glowing frame fits


def main():
    import hub_fort as FT, hub_wear as WR
    from hub_hq import hewn, to, finish, roundlog
    base = os.path.join(L.ROOT, 'output', 'v4', 'was', 'HutYard.fbx'); bpy.ops.wm.read_factory_settings(use_empty=True); yard = FT.read(base); outer = FT.read(os.path.join(L.OUT, 'HutOuter.fbx')); new = {}
    def put(q, M=None): new.setdefault(q.sheet[3:], []).append(q.x(M) if M else q); return q
    count = lambda: {n: sum(len(f.vertices) - 2 for f in o.data.polygons) for n, o in yard.items()}; was = count()
    from mathutils.bvhtree import BVHTree; v, f = [], []
    for o in [o for n, o in {**yard, **outer}.items() if 'Snow' in n and not n.endswith('_Far')]: n = len(v); v += [tuple(q.co) for q in o.data.vertices]; f += [[n + i for i in q.vertices] for q in o.data.polygons]
    tree = BVHTree.FromPolygons(v, f)
    def ground(x, y, top=.35, none=None): at = tree.ray_cast(Vector((x, y, top)), Vector((0, 0, -1)), 6)[0]; return at.z if at else L.snow_y(x, y) if none is None else none
    # --- the news board behind the table goes
    c, s = math.cos(math.radians(L.MAP_YAW)), math.sin(math.radians(L.MAP_YAW))
    def news(x, y, z): dx, dy = x - L.MAP[0], y - L.MAP[1]; return abs(dx * c - dy * s) < 1.45 and abs(dx * s + dy * c - 1.80) < .40 and z < 2.2
    for n, o in yard.items(): k = WR.drop(o, news); k and print('[lesson] news board out of', n, k)
    # --- the last string of lights, from the post to the eave, would run through the new board
    for n, o in yard.items(): k = WR.drop(o, lambda x, y, z: 8.3 < x < 9.78 and -1.1 < y < 5.22 and 2.45 < z < 3.08 and (y < 5.0 or x < 9.80)); k and print('[lesson] string of lights out of', n, k)
    # --- the gate of the free ride, its mat, the ropes with pennants and the two signs go: one rides off on whatever one lays into the snow (page/src/lay.ts)
    def sign(x, y, cx, cy, yaw, w): a = math.radians(yaw); dx, dy = x - cx, y - cy; return abs(dx * math.cos(a) - dy * math.sin(a)) < w and abs(dx * math.sin(a) + dy * math.cos(a)) < .34
    def start(x, y, z):
        if abs(x + .7) < 2.75 and abs(y - 18.2) < 1.35 and not (x < -2 and y < 17.85): return True
        if sign(x, y, 2.85, 17.65, 14, 1.2) or sign(x, y, 10.1, 17.95, 22, 1.0): return True
        return abs(x) < 10.75 and abs(y - 18.2) < .115 and z < .9
    for n, o in yard.items(): k = WR.drop(o, start); k and print('[lesson] gate, ropes and signs out of', n, k)
    # --- the heap behind the second fort. Its skin comes with the inside out: turned
    FT.new.clear(); FT.heap(*FT.HEAPS[1], 1); skin = max((p for q in FT.new.values() for p in q), key=lambda p: max(v.z for v in p.v) - min(v.z for v in p.v))
    if sum(n.z for n in skin.n) < 0:
        skin.f = [f[::-1] for f in skin.f]; skin.uv = [u[::-1] for u in skin.uv]; skin.c = [c[::-1] for c in skin.c]; skin.n = [-n for n in skin.n]; print('[lesson] heap turned')
        if skin.src: skin.src = [u[::-1] for u in skin.src]
    [new.setdefault(k, []).extend(q) for k, q in FT.new.items()]; FT.new.clear()
    # --- the ramp: trodden in the middle, its sides run out into the snow
    ss = FT.ss; ym, wide, y0, y1 = L.DOCK[1], 1.14, L.DOCK[1] - 2.05, L.DOCK[1] + 2.05
    def ramp(u, w):
        x, y = X0 - .45 + (X1 + .03 - X0 + .45) * u, y0 + (y1 - y0) * w; g = ground(x, y, .02); k = max(0, min(1, (x - X0) / (X1 - X0))); up = L.snow_y(X0, ym) * (1 - k) + (L.DOCK_Y - .004) * k; edge = abs(y - ym) + .10 * nz((x * 1.3, y * .7, 3), 1, 4); side = 1 - ss(wide, wide + .85, edge)
        step = .012 * nz((x * 5, y * 5, 1), 1, 2) - .016 * math.exp(-((abs(y - ym) - .34) / .17) ** 2) * (1 + .5 * math.sin(x * 9 + (y > ym) * 2)); lip = .035 * math.exp(-((edge - wide) / .16) ** 2); start = ss(X0 - .45, X0 + .10, x)
        return x, y, g + max(0, up - g + step * (1 - ss(.93, 1, u)) + lip * k ** .5) * side * start + .010 * side * start - .035 * (1 - side * start)
    q = FT.snowy(ramp, 60, 70, 620, 'ramp', .8); up = sum(n.z for n in q.n) > 0
    if not up: raise SystemExit('the ramp looks down')
    q.ld = .5; put(q)      # the light on the ramp is soft: half the places on the light map do
    # --- the board
    lx, ly = L.LESSON; gs = [ground(lx + dx * math.cos(math.radians(-L.LESSON_YAW)), ly + dx * math.sin(math.radians(-L.LESSON_YAW)), 1) for dx in (-1.7, -1, 0, 1, 1.7)]; g = max(gs[1:4]); print('[lesson] snow at the board', [round(q, 2) for q in gs], [round(ground(lx + d, ly, 1), 2) for d in (-.6, -.3, 0, .3, .6, .9, 1.2)])
    M = Matrix.Translation((lx, ly, g)) @ Matrix.Rotation(math.radians(-L.LESSON_YAW), 4, 'Z'); face = M @ Matrix.Translation((0, 0, MID)); PX = W / 2 + .115; places = {}
    def hw(pts, a, b, q, reg='beam_a', at=M, **k): return put(hewn([V(*p) for p in pts], a, b, reg, f'ls{q}', **{**dict(ld=.75, wane=(.008, .022), wob=.004, seg=.55), **k}), at)
    def metal(q, seed, T=(1.15, .92, .66), reg='brass', a=.95): return put(to(q, reg, 'window', seed, k=.6, ang=40).tint(*T, a=a), face)
    def paint(q, T, seed, a=.9, ang=40): return put(to(q, 'enamel', 'window', seed, k=60, ang=ang).tint(*T, a=a), face)
    def box(w, h, r, n=4): return [((w / 2 - r) * (1 if a in (0, 3) else -1) + r * math.cos((a + i / n) * math.pi / 2), (h / 2 - r) * (1 if a < 2 else -1) + r * math.sin((a + i / n) * math.pi / 2)) for a in range(4) for i in range(n + 1)]
    def field(name, x, z, w, h, out=.012): q = face @ Vector((x, -out - .006, z)); places[name] = dict(at=[round(q.x, 4), round(q.z, 4), round(q.y, 4)], yaw=L.LESSON_YAW, w=w, h=h)
    top = MID + H / 2
    def low(x, y): q = M @ Vector((x, y, 0)); return ground(q.x, q.y, .5) - g
    for a in (-1, 1):
        foot, back = low(a * PX, .06), low(a * PX, .46); print('[lesson] post', a, round(foot, 2), round(back, 2))
        put(roundlog((a * PX, .06, foot - .7), (a * PX, .06, top + .42), .105, 'log_a', f'lp{a}', 14, .5, up=(0, 1, 0), caps=(False, True), wob=.02, taper=.94), M); back > -.8 and hw([(a * PX, .46, back - .4), (a * PX, .10, MID + .30)], .10, .10, f'st{a}', up=(0, 1, 0))      # braced from behind
        put(FT.snowy(lambda u, w, a=a: mound(u, w, a * PX, .06, .42, .36, .19, a, foot), 24, 8, 90, f'lm{a}', .8, wrap=True), M); put(FT.snowy(lambda u, w, a=a: mound(u, w, a * PX, .06, .115, .115, .085, a + 4, top + .405), 14, 6, 44, f'lt{a}', .8, wrap=True), M)
    n = 8; bh = (H + .10) / n
    for i in range(n): hw([(-PX, .070, -H / 2 - .05 + bh * (i + .5)), (0, .070, -H / 2 - .05 + bh * (i + .5)), (PX, .070, -H / 2 - .05 + bh * (i + .5))], .045, bh - .004, f'b{i}', ('beam_b', 'beam_c')[i % 2], at=face, wane=(.003, .009), wob=.002, caps=(False, False), seg=.8)
    for a in (-1, 1): hw([(-PX - .16, .020, a * (H / 2 + .055)), (0, .020, a * (H / 2 + .058)), (PX + .16, .020, a * (H / 2 + .055))], .150, .110, f'r{a}', 'beam_b', at=face)
    for q in solid2d([box(W + .03, H + .004, .03), box(W - .012, H - .036, .02)[::-1]], -.014, .044, .005): metal(q, 5)
    for q in solid2d([box(W, H - .03, .02)], 0, .048, 0): paint(q, NIGHT, 6, .45)
    for a in (-1, 1):
        for b in (-1, 1):
            metal(rbox(.17, .008, .085, .002).mv(a * PX, -.058, b * (H / 2 + .055) - .0425), 7 + a + 3 * b, (.8, .8, .8), 'iron', .9)
            for d in (-.06, .06): metal(lathe([(.011, 0), (.010, .004), (.005, .008), (0, .0085)], 9).rot('X', 90).mv(a * PX + d, -.061, b * (H / 2 + .055)), 9, (.8, .8, .8), 'iron', .9)
    # the name on a plank of its own over the board
    z = H / 2 + .29; out = [(-1.18, -.17), (1.18, -.17), (1.27, .0), (1.18, .17), (-1.18, .17), (-1.27, .0)]
    def coat(q, T, s, a=.45): return put(to(q, 'white', 'window', s, k=40, ld=.7, ang=25).tint(*T, a=a), face)
    for q in solid2d([out], -.030, .030, .012): coat(q.mv(0, 0, z), (.075, .13, .29), 3)
    LH = .20; a, b = text_width('TRICK', .10) * LH, text_width('SCHOOL', .10) * LH; gap = .13
    for t, x in (('TRICK', -(a + b + gap) / 2 + a / 2), ('SCHOOL', (a + b + gap) / 2 - b / 2)): f, sd = word(t, LH, .030, .012, .10); coat(f.mv(x, -.058, z - LH / 2), (1.00, .72, .16), 1); coat(sd.mv(x, -.058, z - LH / 2), (.62, .16, .10), 2)
    for a in (-.85, .85): hw([(a, .045, H / 2 + .02), (a, .045, z + .13)], .06, .08, f'h{a}', at=face, up=(0, 1, 0), wane=(.004, .01))
    def cap(L_, y, z, d, h, k): return lambda u, w: (lambda a, e, b: (a * L_, y + d * e * (1 + .2 * nz((a * 4, 0, 0), 1.7, k)) * math.cos(b), z + max(-.012, h * e * math.sin(b) * (1 + .4 * nz((a * 5, 1, 0), 1.3, k)))))(-1 + 2 * u, (1 - abs(-1 + 2 * u) ** 8) ** .5, -2 * math.pi * w)
    paints = [q for p in new.values() for q in p if q.sheet[3:] == 'Stone']
    for q in paints: q.ld = .5
    put(FT.snowy(cap(1.17, 0, z + .165, .055, .060, 5), 34, 12, 170, 'lc1', .8), face)
    for a in (-1, 1): put(FT.snowy(cap(.20, .02, H / 2 + .108, .070, .050, 8 + a), 14, 10, 60, f'lc{a}', .8), face @ Matrix.Translation((a * 1.49, 0, 0)))
    # three columns of lessons over a row of keys
    row = -H / 2 + .235; split = row + .215
    for x in (-.535, .535):
        for q in solid2d([box(.008, H - .62, .003)], -.006, .002, .002): metal(q.mv(x, 0, .235 - .02), 12)
    for q in solid2d([box(W - .10, .008, .003)], -.006, .002, .002): metal(q.mv(0, 0, split), 12)
    for i in range(3): field(f'text{i}', (i - 1) * 1.07, (split + H / 2) / 2 - .008, 1.00, H / 2 - split - .06)
    def key(x, T, seed, name):
        for q in solid2d([box(KEY_W + .026, KEY_H + .026, .046), box(KEY_W - .004, KEY_H - .004, .036)[::-1]], -.020, .002, .004): metal(q.mv(x, 0, row), seed)
        for q in solid2d([box(KEY_W, KEY_H, .036)], -.034, .002, .016): paint(q.mv(x, 0, row), T, seed + 1, .95, 62)
        field(name, x, row, KEY_W, KEY_H, .034)
    field('steer', -1.335, row, .44, .30); [key(-.925 + .34 * i, T, 20 + 2 * i, f'body{i}') for i, T in enumerate((RED, GOLD, BLUE))]; field('how', .33, row, .78, .30); key(.90, FIR, 28, 'steady'); field('view', 1.32, row, .46, .30)
    # snow on the frame over the map (tools/hub_table.py)
    T = Matrix.Translation((*L.MAP, 0)) @ Matrix.Rotation(math.radians(-L.MAP_YAW), 4, 'Z'); put(FT.snowy(cap(1.36, .222, 2.252, .066, .050, 3), 40, 12, 190, 'tc', .8), T)
    for a in (-1, 1): put(FT.snowy(lambda u, w, a=a: mound(u, w, a * 1.33, .30, .28, .26, .13, a + 9, ground(*L.at_map(a * 1.33, .30)) + .01), 22, 7, 70, f'tm{a}', .8, wrap=True), T)
    made = {f'HutYard_{sh}': finish('new_' + sh, ps, bpy.context.scene.collection, bpy.data.materials.new('x')) for sh, ps in new.items()}; WR.DENS = 62 / 2048; WR.bring({**yard, **outer}, made)
    import hub_lib as B; B.export_fbx(sorted(yard.values(), key=lambda o: o.name), os.path.join(L.OUT, 'HutYard.fbx')); now = count(); print('[lesson] triangles', {n: (was[n], now[n]) for n in now if was[n] != now[n]})
    json.dump(dict(note='tools/hub_lesson.py: places on the board TRICK SCHOOL, hut metres (x, height, z), yaw clockwise from above', **places), open(os.path.join(L.OUT, 'lesson.json'), 'w'), indent=1)


def mound(u, v, x, y, rx, ry, h, s, z=0.0):
    a = -2 * math.pi * u; q = v * (1 + .16 * nz((math.cos(a) * 1.3, math.sin(a) * 1.3, s), 1, 2)); return x + rx * q * math.cos(a), y + ry * q * math.sin(a), z + h * (1 - v * v) ** 1.4 - .02 * v


if __name__ == '__main__': main()
