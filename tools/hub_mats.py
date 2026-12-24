"""Cycles source materials for the bake: CC0 Poly Haven textures plus procedural layers, and our own printed art."""
import bpy, os
import hub_layout as L
TEX = os.path.join(L.WORK, 'dl', 'tex'); ART = os.path.join(L.WORK, 'art')
def srgb(h): h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(((x + .055) / 1.055) ** 2.4 if x > .04045 else x / 12.92 for x in c)

class N:
    """Tiny node-graph helper."""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.m = m; s.out = s.n('ShaderNodeOutputMaterial')
    def n(s, k, inp=None, **kw):
        x = s.t.nodes.new(k)
        for a, b in kw.items(): setattr(x, a, b)
        for a, b in (inp or {}).items(): s.set(x.inputs[a], b)
        return x
    def set(s, sock, v):
        if hasattr(v, 'is_output') or hasattr(v, 'links'): s.t.links.new(v, sock)
        elif sock.type == 'RGBA' and len(v) == 3: sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(s, op, a, b=0.0, c=0.0, clamp=False): x = s.n('ShaderNodeMath', operation=op, use_clamp=clamp); s.set(x.inputs[0], a); s.set(x.inputs[1], b); s.set(x.inputs[2], c); return x.outputs[0]
    def mix(s, f, a, b, mode='MIX'): x = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode, clamp_factor=True); s.set(x.inputs[0], f); s.set(x.inputs[6], a); s.set(x.inputs[7], b); return x.outputs[2]
    def rng(s, v, a, b, c=0.0, d=1.0, t='SMOOTHSTEP'): x = s.n('ShaderNodeMapRange', interpolation_type=t); [s.set(x.inputs[i], q) for i, q in enumerate((v, a, b, c, d))]; return x.outputs[0]
    def xyz(s, x=0.0, y=0.0, z=0.0): return s.n('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0]
    def sep(s, v): x = s.n('ShaderNodeSeparateXYZ', {0: v}); return x.outputs
    def noise(s, v, scale, det=4, rough=.55): return s.n('ShaderNodeTexNoise', {'Vector': v, 'Scale': scale, 'Detail': det, 'Roughness': rough}).outputs[0]
    def white(s, v): return s.n('ShaderNodeTexWhiteNoise', {'Vector': v}, noise_dimensions='3D').outputs
    def img(s, path, v, non=False, box=False, ext='REPEAT'):
        x = s.n('ShaderNodeTexImage', {'Vector': v}, extension=ext, interpolation='Cubic'); im = bpy.data.images.load(path, check_existing=True)
        if non: im.colorspace_settings.name = 'Non-Color'
        x.image = im
        if box: x.projection = 'BOX'; x.projection_blend = .25
        return x.outputs[0]
    def scale(s, v, k): x = s.n('ShaderNodeVectorMath', {0: v}, operation='SCALE'); s.set(x.inputs[3], k); return x.outputs[0]
    def add(s, a, b): return s.n('ShaderNodeVectorMath', {0: a, 1: b}, operation='ADD').outputs[0]
    def bump(s, h, strength=.5, dist=.01, nrm=None):
        d = {'Height': h, 'Strength': strength, 'Distance': dist}
        if nrm: d['Normal'] = nrm
        return s.n('ShaderNodeBump', d).outputs[0]
    def uv(s): return s.n('ShaderNodeUVMap', uv_map='src').outputs[0]
    def part(s): return s.n('ShaderNodeSeparateColor', {0: s.n('ShaderNodeAttribute', attribute_name='part').outputs[0]}).outputs
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs[0]
    def bevel(s, r=.012): return s.n('ShaderNodeBevel', {'Radius': r}, samples=6).outputs[0]
    def ao(s, d=.15): return s.n('ShaderNodeAmbientOcclusion', {'Distance': d}, samples=8).outputs[1]
    def edge(s, r=.02):
        """1 on convex edges."""
        a = s.n('ShaderNodeVectorMath', {0: s.bevel(r), 1: s.n('ShaderNodeNewGeometry').outputs[1]}, operation='DOT_PRODUCT').outputs[1]; return s.rng(a, .995, .90)
    def finish(s, col, nrm=None, gloss=0.0, rough=.4, gcol=(1, 1, 1), emit=None, dirt=.55, dist=.12, dirtcol=(.03, .02, .015)):
        if dirt:
            k = s.rng(s.ao(dist), .25, .95, 0, 1, 'LINEAR'); col = s.mix(s.math('MULTIPLY', s.math('SUBTRACT', 1, k), dirt), col, s.mix(.75, col, dirtcol))
        d = {'Color': col}; 
        if nrm: d['Normal'] = nrm
        sh = s.n('ShaderNodeBsdfDiffuse', d).outputs[0]
        if gloss:
            g = {'Color': gcol, 'Roughness': rough}
            if nrm: g['Normal'] = nrm
            sh = s.n('ShaderNodeMixShader', {0: gloss, 1: sh, 2: s.n('ShaderNodeBsdfAnisotropic', g).outputs[0]}).outputs[0]
        if emit is not None: sh = s.n('ShaderNodeAddShader', {0: sh, 1: s.n('ShaderNodeEmission', {'Color': emit[0], 'Strength': emit[1]}).outputs[0]}).outputs[0]
        s.t.links.new(sh, s.out.inputs[0])

class Mats:
    def __init__(s): s.c = {}
    def get(s, name):
        if name not in s.c: m = bpy.data.materials.new('S_' + name); s.c[name] = m; s.make(N(m), name)
        return s.c[name]
    def make(s, n, name):
        if name[0] == '=': return art(n, name[1:])
        f, a = TABLE.get(name, (flat, dict(col='FF00FF'))); f(n, **a)

# grain of the source photo: along U ('u') or V ('v'); size in metres of one repeat along the image axes
GR = {'rough_wood': ('v', 1.5), 'wood_table_worn': ('u', 1.3), 'hinoki_planks': ('u', 1.89), 'wood_cabinet_worn_long': ('v', 1.0), 'raw_plank_wall': ('u', 1.87), 'weathered_brown_planks': ('u', 1.8), 'wood_floor_worn': ('u', 2.0), 'pine_bark': ('v', 1.0)}
def wtex(n, tex, u, v, k=1.0):
    g, sz = GR[tex]; a, b = n.math('DIVIDE', u, sz * k), n.math('DIVIDE', v, sz * k); vec = n.xyz(a, b) if g == 'u' else n.xyz(b, a)
    return n.img(f'{TEX}/{tex}_diff.jpg', vec), n.img(f'{TEX}/{tex}_disp.jpg', vec, True)
def grade(n, col, tint, sat=1.0, val=1.0, base=None):
    """Pull a photo towards a wanted colour: luminance contrast from the photo, hue from the tint."""
    bw = n.n('ShaderNodeRGBToBW', {0: col}).outputs[0]
    r = n.math('DIVIDE', bw, base or .2); g = n.mix(1.0, srgb(tint), n.n('ShaderNodeCombineColor', {0: r, 1: r, 2: r}).outputs[0], 'MULTIPLY')
    return n.mix(1 - sat, g, n.mix(1.0, col, (val, val, val), 'MULTIPLY')) if sat < 1 else g
def wood(n, tex='rough_wood', tint='8A5530', base=.17, sat=.85, k=1.0, var=.35, bump=.6, bd=.008, wear=.35, snow=0, gloss=.0):
    u, v, _ = n.sep(n.uv()); p = n.part(); c, h = wtex(n, tex, u, v, k); c = grade(n, c, tint, sat, 1.0, base)
    c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {i: n.rng(p[j], 0, 1, 1 - var * w, 1 + var * w, 'LINEAR') for i, j, w in ((0, 0, .8), (1, 0, 1), (2, 1, 1.1))}).outputs[0], 'MULTIPLY')
    big = n.noise(n.xyz(n.math('MULTIPLY', u, .5), v), 1.6, 3); c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {i: n.rng(big, .25, .75, .72, 1.22, 'LINEAR') for i in range(3)}).outputs[0], 'MULTIPLY')
    if wear: c = n.mix(n.math('MULTIPLY', n.edge(.025), n.rng(n.noise(n.pos(), 9), .35, .65, .25, wear + .3)), c, n.mix(.55, c, srgb('E8B27A')))
    nr = n.bump(h, bump, bd, n.bevel(.015))
    if snow: c, nr = dust(n, c, nr, snow)
    n.finish(c, nr, gloss, .45)
def dust(n, c, nr, amt):
    z = n.sep(n.n('ShaderNodeNewGeometry').outputs[1])[2]; m = n.rng(n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(n.pos(), 2.5, 5), .5), 1.1)), .95 - amt, 1.08 - amt); return n.mix(m, c, (.86, .9, .97)), nr
def planks(n, tex='wood_table_worn', w=.16, ln=2.4, tint='9A6234', base=.09, sat=.9, k=1.0, var=.5, gap=.006, bump=.5, dark=.12, icy=0, wear=0, snow=0, gloss=0.0, bd=.006):
    """Boards laid along u with random lengths, a groove between them, their own piece of grain and tone."""
    u, v, _ = n.sep(n.uv()); r = n.math('FLOOR', n.math('DIVIDE', v, w)); off = n.white(n.xyz(r, 3.3))[0]; q = n.math('ADD', n.math('DIVIDE', u, ln), n.math('MULTIPLY', off, 7.0)); cidx = n.math('FLOOR', q)
    R = n.n('ShaderNodeSeparateColor', {0: n.white(n.xyz(r, cidx, 1.7))[1]}).outputs
    c, h = wtex(n, tex, n.math('ADD', u, n.math('MULTIPLY', R[0], 9.0)), n.math('ADD', v, n.math('MULTIPLY', R[1], 9.0)), k); c = grade(n, c, tint, sat, 1.0, base)
    c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {i: n.rng(R[j], 0, 1, 1 - var * a, 1 + var * a, 'LINEAR') for i, j, a in ((0, 2, .7), (1, 2, .9), (2, 0, 1.0))}).outputs[0], 'MULTIPLY')
    fv = n.math('FRACT', n.math('DIVIDE', v, w)); fu = n.math('FRACT', q); dv = n.math('MULTIPLY', n.math('MINIMUM', fv, n.math('SUBTRACT', 1, fv)), w); du = n.math('MULTIPLY', n.math('MINIMUM', fu, n.math('SUBTRACT', 1, fu)), ln); d = n.math('MINIMUM', dv, du)
    g = n.rng(d, gap * .4, gap * 1.4); c = n.mix(g, n.mix(1.0, c, (dark, dark * .85, dark * .7), 'MULTIPLY'), c); soft = n.rng(d, 0, .022, .78, 1); c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {i: soft for i in range(3)}).outputs[0], 'MULTIPLY')
    big = n.noise(n.xyz(n.math('MULTIPLY', u, .4), n.math('MULTIPLY', v, .4)), 1.3, 4); c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {i: n.rng(big, .25, .75, .8, 1.18, 'LINEAR') for i in range(3)}).outputs[0], 'MULTIPLY')
    ht = n.math('ADD', n.math('MULTIPLY', h, .35), n.math('ADD', n.rng(d, 0, gap * 2.2), n.math('MULTIPLY', R[1], .25))); nr = n.bump(ht, bump, bd)
    if wear:      # walked-on polish in the middle of the room
        x, y, _ = n.sep(n.pos()); m = n.rng(n.math('ADD', n.math('ABSOLUTE', x), n.math('MULTIPLY', n.noise(n.pos(), .8), 2.5)), 1.2, 4.2, wear, 0); c = n.mix(m, c, n.mix(.5, c, srgb('C08A56')))
    if icy:       # trodden snow and frost on the deck, thicker at the edges
        x, y, _ = n.sep(n.pos()); e = n.math('MAXIMUM', n.rng(n.math('ABSOLUTE', x), 7.6, 10), n.rng(y, 8.6, 11.0)); nn = n.noise(n.pos(), .9, 7, .62); m = n.rng(n.math('ADD', nn, n.math('MULTIPLY', e, .42)), .60, .80); m = n.math('MULTIPLY', m, n.rng(d, 0, .014, .55, 1)); c = n.mix(n.math('MULTIPLY', m, icy), c, (.80, .85, .94)); f = n.rng(n.noise(n.pos(), 2.2, 8, .7), .5, .8, 0, .28); c = n.mix(f, c, (.62, .70, .82))
    if snow: c, nr = dust(n, c, nr, snow)
    n.finish(c, nr, gloss, .4)
def stone(n, tex='rock_boulder_dry', tint='8C857E', base=.35, sat=.75, sz=1.1, bump=.8, bd=.03, snow=0, var=.35, warm=.5):
    p = n.part(); v = n.add(n.scale(n.pos(), 1 / sz), n.scale(n.xyz(p[0], p[1], p[0]), 9)); c = n.img(f'{TEX}/{tex}_diff.jpg', v, box=True); h = n.img(f'{TEX}/{tex}_disp.jpg', v, True, True); c = grade(n, c, tint, sat, 1.0, base)
    c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {0: n.rng(p[0], 0, 1, 1 - var, 1 + var, 'LINEAR'), 1: n.rng(p[0], 0, 1, 1 - var, 1 + var * .92, 'LINEAR'), 2: n.rng(p[1], 0, 1, 1 - var * 1.1, 1 + var * .85, 'LINEAR')}).outputs[0], 'MULTIPLY')
    c = n.mix(n.math('MULTIPLY', n.edge(.03), .4), c, n.mix(.5, c, (.75, .70, .62))); nr = n.bump(h, bump, bd, n.bevel(.03))
    if snow: c, nr = dust(n, c, nr, snow)
    n.finish(c, nr, dirt=.7, dist=.15)
def stonewall(n):
    u, v, _ = n.sep(n.uv()); j = n.noise(n.pos(), 3.0, 2); u2 = n.math('ADD', u, n.math('MULTIPLY', j, .12)); v2 = n.math('ADD', v, n.math('MULTIPLY', n.noise(n.pos(), 2.3, 2), .14)); w, ln = .27, .5
    r = n.math('FLOOR', n.math('DIVIDE', u2, w)); q = n.math('ADD', n.math('DIVIDE', v2, ln), n.math('MULTIPLY', n.white(n.xyz(r, 1.1))[0], 5)); R = n.n('ShaderNodeSeparateColor', {0: n.white(n.xyz(r, n.math('FLOOR', q), 4.4))[1]}).outputs
    fu, fv = n.math('FRACT', n.math('DIVIDE', u2, w)), n.math('FRACT', q); d = n.math('MINIMUM', n.math('MULTIPLY', n.math('MINIMUM', fu, n.math('SUBTRACT', 1, fu)), w), n.math('MULTIPLY', n.math('MINIMUM', fv, n.math('SUBTRACT', 1, fv)), ln))
    vec = n.add(n.scale(n.pos(), .9), n.scale(n.xyz(R[0], R[1], R[2]), 5)); c = grade(n, n.img(f'{TEX}/rock_boulder_dry_diff.jpg', vec, box=True), '8C857E', .7, 1, .35); c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {0: n.rng(R[2], 0, 1, .6, 1.35, 'LINEAR'), 1: n.rng(R[2], 0, 1, .6, 1.3, 'LINEAR'), 2: n.rng(R[0], 0, 1, .6, 1.25, 'LINEAR')}).outputs[0], 'MULTIPLY')
    m = n.rng(d, .008, .03); c = n.mix(m, (.10, .085, .07), c); h = n.math('ADD', n.rng(d, 0, .07), n.math('MULTIPLY', n.img(f'{TEX}/rock_boulder_dry_disp.jpg', vec, True, True), .4)); nr = n.bump(h, .9, .05); c, nr = dust(n, c, nr, .12); n.finish(c, nr)
def flat(n, col='888888', bump=0, gloss=0, rough=.4, dirt=.5, nscale=8, vary=.12, emit=0):
    c = srgb(col); q = n.noise(n.pos(), nscale, 5); c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {i: n.rng(q, .3, .7, 1 - vary, 1 + vary, 'LINEAR') for i in range(3)}).outputs[0], 'MULTIPLY'); n.finish(c, n.bump(q, bump, .01, n.bevel(.01)) if bump else n.bevel(.01), gloss, rough, dirt=dirt, emit=(c, emit) if emit else None)
def metal(n, col='888888', gloss=.7, rough=.42, dark=.5, tex='metal_plate_02'):
    v = n.scale(n.add(n.pos(), n.scale(n.xyz(n.part()[0], n.part()[1]), 7)), 1.1); t = n.n('ShaderNodeRGBToBW', {0: n.img(f'{TEX}/{tex}_diff.jpg', v, box=True)}).outputs[0]; k = n.rng(t, .03, .30, dark, 1.15, 'LINEAR'); c = n.mix(1.0, srgb(col), n.n('ShaderNodeCombineColor', {0: k, 1: k, 2: k}).outputs[0], 'MULTIPLY'); c = n.mix(n.math('MULTIPLY', n.edge(.012), .5), c, n.mix(.5, c, (.9, .85, .8))); n.finish(c, n.bump(t, .15, .004, n.bevel(.012)), gloss, rough, c, dirt=.5, dist=.08)
def paint(n, col, wear=.6, gloss=.05, chip='2A2622'):
    p = n.pos(); e = n.edge(.02); q = n.noise(p, 11, 6, .65); m = n.math('MULTIPLY', n.rng(n.math('ADD', q, n.math('MULTIPLY', e, .22)), .66, .72), wear); big = n.noise(p, 1.4, 4); c = n.mix(1.0, srgb(col), n.n('ShaderNodeCombineColor', {i: n.rng(big, .3, .7, .84, 1.12, 'LINEAR') for i in range(3)}).outputs[0], 'MULTIPLY'); c = n.mix(n.math('MULTIPLY', e, .35), c, n.mix(.35, c, (1, 1, 1))); c = n.mix(m, c, srgb(chip)); n.finish(c, n.bump(q, .08, .004, n.bevel(.015)), gloss, .35, dirt=.45)
def neon(n, col, s=.75, deep=None):
    """A lit sign face: saturated colour, a touch brighter in the middle of the stroke."""
    a = n.ao(.10); q = n.noise(n.pos(), 5, 3); c = srgb(col); e = n.mix(n.rng(q, .3, .7, 0, .25), c, n.mix(.18, c, (1, 1, 1))); n.finish(n.mix(.2, c, (0, 0, 0)), None, emit=(e, s), dirt=0)
def fabric(n, tex, col=None, sz=.35, bump=.5, bd=.006, base=.3, sat=1.0, var=.12, fuzz=0):
    u, v, _ = n.sep(n.uv()); k = {'fabric_pattern_07': 'diff', }.get(tex, 'diff'); vec = n.xyz(n.math('DIVIDE', u, sz), n.math('DIVIDE', v, sz)); c = n.img(f'{TEX}/{tex}_diff.jpg', vec); hp = f'{TEX}/{tex}_disp.jpg'; h = n.img(hp, vec, True) if os.path.exists(hp) else n.n('ShaderNodeRGBToBW', {0: c}).outputs[0]
    if col: c = grade(n, c, col, sat, 1, base)
    q = n.noise(n.pos(), 6, 5); k = {i: n.rng(q, .3, .7, 1 - var, 1 + var, 'LINEAR') for i in range(3)}; c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', k).outputs[0], 'MULTIPLY'); nr = n.bump(h, bump, bd)
    if fuzz: nr = n.bump(n.noise(n.pos(), 38, 6, .7), .9, .02, nr)
    n.finish(c, nr, dirt=.75, dist=.10)
def snow(n, cap=False, room=False):
    p = n.pos(); a = n.noise(p, 1.1, 5, .5); b = n.noise(p, 7, 6, .6); h = n.math('ADD', n.math('MULTIPLY', a, .55), n.math('MULTIPLY', b, .10)); c = (.90, .915, .94)
    if cap:
        x, y, z = n.sep(p); w = n.math('ADD', x, n.math('MULTIPLY', n.math('SINE', n.math('ADD', n.math('MULTIPLY', y, .42), 1.0)), 1.5))
        tr = None   # board and ski tracks curving down the lane, footprints round the deck
        for off, wd, f in ((-5.4, .15, 1.0), (-1.7, .07, .8), (-1.45, .07, .8), (2.6, .15, 1.2), (6.2, .07, .9), (6.45, .07, .9)):
            w2 = n.math('ADD', x, n.math('MULTIPLY', n.math('SINE', n.math('ADD', n.math('MULTIPLY', y, .5 * f), off)), .9)); d = n.math('ABSOLUTE', n.math('SUBTRACT', w2, off)); t = n.math('SUBTRACT', n.rng(d, wd * .5, wd * 1.0, 1, 0), n.math('MULTIPLY', n.rng(n.math('ABSOLUTE', n.math('SUBTRACT', d, wd * 1.5)), 0, wd * .9, 1, 0), .5)); tr = t if tr is None else n.math('MAXIMUM', tr, t) if False else n.math('ADD', tr, t)
        fade = n.math('MULTIPLY', n.rng(y, 10.7, 12.5), n.rng(n.math('ABSOLUTE', x), 9.2, 10.5, 1, 0)); g = n.math('MULTIPLY', n.math('SINE', n.math('MULTIPLY', x, 26.0)), .05); wind = n.math('SINE', n.math('ADD', n.math('MULTIPLY', n.math('ADD', n.math('MULTIPLY', x, .8), y), 3.2), n.math('MULTIPLY', a, 14)))
        h = n.math('ADD', n.math('MULTIPLY', h, 1.0), n.math('ADD', n.math('MULTIPLY', n.math('SUBTRACT', g, n.math('MULTIPLY', tr, .30)), fade), n.math('MULTIPLY', n.math('MULTIPLY', wind, .05), n.math('SUBTRACT', 1, fade))))
        nr = n.bump(h, 1.0, .16)
    else: nr = n.bump(h, .7, .06)
    n.finish(c, nr, dirt=0, emit=(srgb('7F9BDB'), .015))
def rope(n): flat(n, 'C9A36B')
def fir(n):
    p = n.pos(); z = n.sep(n.n('ShaderNodeNewGeometry').outputs[1])[2]; m = n.rng(n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(p, 5, 5), .5), 1.1)), .36, .60); c = n.mix(m, n.mix(n.noise(p, 9), srgb('0E2A22'), srgb('2B5A3C')), (.88, .905, .94)); n.finish(c, n.bump(n.noise(p, 12, 6), .8, .05), dirt=.6, dist=.3)
def mapmat(n):
    p = n.pos(); z = n.sep(p)[2]; nz_ = n.sep(n.n('ShaderNodeNewGeometry').outputs[1])[2]; H = L.TABLE_H; q = n.noise(p, 14, 7, .6); zz = n.math('ADD', z, n.math('MULTIPLY', n.math('SUBTRACT', q, .5), .14)); c = n.mix(n.rng(zz, H + .02, H + .14), srgb('2F6A55'), srgb('9FB7D9')); c = n.mix(n.rng(zz, H + .11, H + .20), c, (.88, .91, .96)); c = n.mix(n.math('MULTIPLY', n.rng(n.math('ADD', nz_, n.math('MULTIPLY', n.math('SUBTRACT', q, .5), .5)), .72, .60), .92), c, srgb('4B4A62')); st = n.math('ABSOLUTE', n.math('SUBTRACT', n.math('FRACT', n.math('MULTIPLY', z, 25)), .5)); c = n.mix(n.rng(st, .06, .02, 0, .35), c, srgb('3E5C9A')); n.finish(c, n.bump(n.noise(p, 40, 6), .6, .012), dirt=.6, dist=.08, dirtcol=(.05, .07, .14), emit=(c, .10))
def art(n, name):
    v = n.uv(); path = f'{ART}/{name}.png'; c = n.img(path, v, ext='REPEAT' if name == 'checker' else 'EXTEND'); p = n.pos()
    if name.startswith('rug'): w = n.noise(n.scale(p, 1), 60, 3); c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {i: n.rng(w, .3, .7, .72, 1.12, 'LINEAR') for i in range(3)}).outputs[0], 'MULTIPLY'); n.finish(c, n.bump(w, .7, .01), dirt=.3)
    elif name.startswith('pad') : q = n.noise(p, 6, 8, .7); c = n.mix(n.rng(q, .60, .70, 0, .55), c, srgb('5A6070')); fr = n.rng(n.noise(p, 1.6, 7, .65), .58, .78, 0, .7); c = n.mix(fr, c, (.80, .85, .93)); n.finish(c, n.bump(q, .2, .004), .04, .4, dirt=.3)
    elif name.startswith('poster') or name == 'menu': q = n.noise(p, 3, 6); c = n.mix(1.0, c, n.n('ShaderNodeCombineColor', {0: n.rng(q, .3, .7, .86, 1.04), 1: n.rng(q, .3, .7, .82, 1.02), 2: n.rng(q, .3, .7, .74, .98)}).outputs[0], 'MULTIPLY'); n.finish(c, n.bump(q, .1, .01), dirt=.25, emit=(c, .05))
    else: q = n.noise(p, 14, 7, .7); c = n.mix(n.rng(q, .66, .72, 0, .5), c, (.7, .7, .7)); n.finish(c, n.bevel(.006), .08, .3, dirt=.4)

W, P = wood, planks
TABLE = {
 'floor': (P, dict(tex='wood_floor_worn', w=.21, ln=2.9, tint='866044', base=.17, sat=.8, k=1.35, var=.42, gap=.006, wear=.35, bump=.55, dark=.10, gloss=.03)),
 'ceil': (P, dict(tex='hinoki_planks', w=.24, ln=4.2, tint='94704F', base=.33, sat=.85, k=1.4, var=.34, gap=.008, bump=.5)),
 'deck': (P, dict(tex='weathered_brown_planks', w=.19, ln=3.3, tint='94806E', base=.11, sat=.8, k=1.25, var=.32, gap=.009, icy=.92, bump=.6)),
 'plankD': (P, dict(tex='wood_cabinet_worn_long', w=.17, ln=2.6, tint='54321F', base=.075, sat=.8, var=.3)), 'plankR': (P, dict(tex='wood_cabinet_worn_long', w=.15, ln=1.9, tint='7C4A28', base=.075, sat=.75, var=.55)),
 'logI': (W, dict(tint='96694A', base=.17, sat=.92, var=.22, k=1.5, bump=.65, wear=.15)), 'logO': (W, dict(tint='6B4430', base=.17, sat=.8, var=.25, k=1.5, bump=.7, wear=.15, snow=.05)),
 'beam': (W, dict(tint='5C4030', base=.17, sat=.92, var=.2, k=1.25, bump=.7, wear=.45)), 'beamO': (W, dict(tint='5A3A29', base=.17, sat=.8, var=.25, k=1.2, bump=.7, wear=.45, snow=.05)),
 'wood': (W, dict(tex='wood_table_worn', tint='A56A38', base=.055, sat=.8, var=.22, k=.9, bump=.35, bd=.003, wear=.5, gloss=.035)), 'woodD': (W, dict(tex='wood_table_worn', tint='573420', base=.055, sat=.8, var=.2, k=.8, bump=.35, bd=.003, wear=.5, gloss=.03)),
 'barrel': (P, dict(tex='wood_table_worn', w=.13, ln=30, tint='8A5630', base=.055, var=.3, gap=.004)), 'bark': (W, dict(tex='pine_bark', tint='6B4A35', base=.14, sat=.6, bump=1, bd=.02, wear=0, var=.25)), 'charlog': (W, dict(tex='pine_bark', tint='2A1A14', base=.14, sat=.9, bump=1, bd=.015, wear=0)),
 'stone': (stone, dict(snow=0)), 'rock': (stone, dict(tex='rock_face_03', tint='6A625F', base=.16, snow=.42, sz=1.6)), 'rocksnow': (stone, dict(tex='rock_face_03', tint='5C5658', base=.16, snow=.42, sz=2.6, bd=.12)), 'mortar': (flat, dict(col='3A302A', bump=.6)), 'stonewall': (stonewall, {}), 'concrete': (flat, dict(col='9A9691', bump=.4, vary=.2)),
 'ash': (flat, dict(col='3A3431', bump=1, nscale=30, vary=.5)), 'snow': (snow, {}), 'snowCap': (snow, dict(cap=True)), 'snowIn': (flat, dict(col='F2F5FC', dirt=.3)), 'ice': (flat, dict(col='BFDDF5', gloss=.25, rough=.2, dirt=0, emit=.10, vary=.1)),
 'iron': (metal, dict(col='4A4644', gloss=.45, rough=.5)), 'steelD': (metal, dict(col='4C5260', gloss=.35, rough=.45)), 'steel': (metal, dict(col='C9CDD4', gloss=.6)), 'copper': (metal, dict(col='E08A55', gloss=.62, rough=.45, dark=.45)), 'brass': (metal, dict(col='E2AE55', gloss=.6)), 'gold': (metal, dict(col='FFC74A', gloss=.55, dark=.8)), 'silver': (metal, dict(col='DCE3EC', gloss=.55, dark=.8)), 'bronze': (metal, dict(col='C97F45', gloss=.55, dark=.8)),
 'p_red': (paint, dict(col='E8301F')), 'p_yellow': (paint, dict(col='FFB914')), 'p_blue': (paint, dict(col='1A9FE8')), 'p_magenta': (paint, dict(col='F0408F')), 'p_white': (paint, dict(col='F4F1EA', wear=.35)), 'p_black': (paint, dict(col='1A1D2C', wear=.25, chip='6A6A70')), 'p_navy': (paint, dict(col='1C3275', wear=.3)), 'p_orange': (paint, dict(col='FF7A1F', wear=.3)),
 'e_red': (neon, dict(col='FF3D2E')), 'e_yellow': (neon, dict(col='FFC21A')), 'e_blue': (neon, dict(col='35BFFF')), 'e_magenta': (neon, dict(col='FF4FA0', s=.62)), 'e_pink': (neon, dict(col='FFD9EA', s=.12)), 'e_white': (neon, dict(col='FFF3E2', s=.7)), 'e_star': (neon, dict(col='FFC21A', s=.28)),
 'fabBlue': (fabric, dict(tex='poly_wool_herringbone', col='2C4C86', base=.19)), 'fabMag': (fabric, dict(tex='poly_wool_herringbone', col='B8336E', base=.19)), 'fabGrey': (fabric, dict(tex='poly_wool_herringbone', col='8D8A8C', base=.19)), 'fabYel': (fabric, dict(tex='poly_wool_herringbone', col='D99A2B', base=.19)), 'fabRed': (fabric, dict(tex='fabric_pattern_07', sz=.42)), 'plaid': (fabric, dict(tex='wool_boucle', sz=.36)), 'teddy': (fabric, dict(tex='curly_teddy_natural', col='EADCC4', base=.72, sz=.45, bump=1, bd=.02, sat=.8, fuzz=1)), 'leather': (fabric, dict(tex='brown_leather', sz=.4)),
 'g_green': (flat, dict(col='2F7A4A', gloss=.08, rough=.2, emit=.06)), 'g_amber': (flat, dict(col='D9822B', gloss=.08, rough=.2, emit=.10)), 'g_blue': (flat, dict(col='2F6DB5', gloss=.08, rough=.2, emit=.08)), 'g_red': (flat, dict(col='B5322F', gloss=.08, rough=.2, emit=.06)),
 'en_red': (flat, dict(col='D8362A', gloss=.10, rough=.25, vary=.05)), 'en_white': (flat, dict(col='F2EDE2', gloss=.08, rough=.25, vary=.05)), 'en_blue': (flat, dict(col='2C7FC4', gloss=.10, rough=.25, vary=.05)), 'en_yel': (flat, dict(col='F2B12E', gloss=.10, rough=.25, vary=.05)), 'en_mag': (flat, dict(col='E2458C', gloss=.10, rough=.25, vary=.05)),
 'fringe': (planks, dict(tex='wood_table_worn', w=.03, ln=3, tint='D8C8A8', base=.055, var=.2, gap=.008, dark=.05)),
 'cake': (flat, dict(col='6B3A22', bump=.6)), 'cocoa': (flat, dict(col='4A2516')), 'slate': (flat, dict(col='1B2440', bump=.1, vary=.18, nscale=3)), 'rubber': (flat, dict(col='1B1B1E')), 'antler': (flat, dict(col='C9AE86', bump=.4, vary=.25)), 'rope': (rope, {}), 'fir': (fir, {}), 'minitree': (flat, dict(col='2C6B4C', emit=.05)), 'map': (mapmat, {}), 'window': (metal, dict(col='243A66', gloss=.6, rough=.12, dark=.9)),
}
