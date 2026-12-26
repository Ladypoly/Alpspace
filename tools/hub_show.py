"""Pictures of the hut corner shaded the way AlpHut.shader does it: colour sheet x tint x detail x lightmap, plus the box corrected room
reflection. blender -b --factory-startup --python tools/hub_show.py -- [do=bake,cube,view] [res=2048] [spp=128] [views=a,b] [w=1280] [out=name] [tag=lm_] [lights=file]"""
import bpy, sys, os, math, json, subprocess, time
import numpy as np
from mathutils import Vector, Matrix
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L, hub_sheets as SH
A = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a) if '--' in sys.argv else {}
DO = A.get('do', 'bake,cube,view').split(','); RES = int(A.get('res', 2048)); SPP = int(A.get('spp', 128)); W = int(A.get('w', 1280)); D = os.path.join(L.WORK, 'corner'); LM = os.path.join(D, 'lm'); os.makedirs(LM, exist_ok=True)
UNI = 'unity' in A      # unity=1: the light and the pictures the game has now
HUB = os.path.join(L.ROOT, 'Assets', 'Alpspace', 'Hub') if UNI else os.path.join(L.WORK, 'deliver', 'Assets', 'Alpspace', 'Hub'); TX = A.get('tx') or os.path.join(HUB, 'Textures'); J = json.load(open(A.get('lights') or os.path.join(HUB, 'hub_lights.json')))
UB = lambda p: Vector((p[0], p[2], p[1])); CUBE_P = Vector((-3.2, -8.1, 1.7)); BMIN, BMAX = Vector((-9.0, -14.6, 0)), Vector((9.0, -1.5, 5.6))
bpy.ops.wm.open_mainfile(filepath=os.path.join(D, A.get('blend', 'hut.blend'))); sc = bpy.context.scene
free = int(subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()[0])
sc.render.engine = 'CYCLES'; c = sc.cycles; c.use_adaptive_sampling = False; c.use_denoising = False
if free > 5000: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; c.device = 'GPU'
print('device', c.device, 'free MB', free)
CELL = {}
if A.get('do') == 'bake': [bpy.data.objects.remove(o) for o in [o for o in sc.objects if o.name.endswith('_Wet')]]      # wet spots share the floor's place in the lightmap
FX_SRC = next((o for o in sc.objects if o.name.endswith('_Fx')), None)
if FX_SRC: FX_SRC.hide_render = True
for o in sc.objects: o.hide_render = o.hide_render or o.name.endswith('_Far')      # the coarse copies of hub_fine.py
for cell in ('Corner', 'Room', 'Fine', 'Yard', 'Skin', 'All', 'Toy'):
    obs = [o for o in sc.objects if o.type == 'MESH' and o.get('space') == cell and o != FX_SRC and not o.name.endswith('_Far')]
    if not obs: continue
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]; bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    CELL[cell] = obs[0]
def ground():      # stands for the slope's snow
    if 'slope' in A: return slope()
    me = bpy.data.meshes.new('gr'); me.from_pydata([(-90, 21.9, -.62), (90, 21.9, -.62), (90, 150, -40), (-90, 150, -40)] if CELL.get('Yard') else [(-60, -60, -.35), (60, -60, -.35), (60, 60, -.35), (-60, 60, -.35)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('Ground', me); sc.collection.objects.link(o); m = bpy.data.materials.new('GroundM'); m.use_nodes = True; me.materials.append(m); return o
def img(path, data=False): i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; i.alpha_mode = 'CHANNEL_PACKED'; return i
SHEET = {'HutTimber': 'HutTimber', 'HutBoards': 'HutBoards', 'HutStone': 'HutStone', 'HutSoft': 'HutSoft', 'HutProps': 'HutProps', 'HutEmbers': 'HutStone', 'HutBulbs': 'HutStone', 'HutFur': 'HutSoft', 'HutCloth': 'HutProps', 'HutSnow': 'HutSnow'}
DET = {'HutTimber': (0, 10, .9), 'HutBoards': (0, 10, .9), 'HutStone': (2, 13, .9), 'HutSoft': (1, 9, .8), 'HutFur': (1, 4, 0), 'HutProps': (2, 3, 0), 'HutEmbers': (2, 5, 0), 'HutBulbs': (2, 5, 0), 'HutCloth': (1, 14, .5), 'HutSnow': (2, 1, 0)}
class T:
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear()
    def n(s, k, **a): x = s.t.nodes.new(k); [setattr(x, i, v) for i, v in a.items()]; return x
    def put(s, v, i):
        if hasattr(v, 'links'): s.t.links.new(v, i)
        elif i.type in ('VECTOR', 'RGBA') and not hasattr(v, '__len__'): i.default_value = (v, v, v, 1)[:len(i.default_value)]
        else: i.default_value = v
    def m(s, op, *a): x = s.n('ShaderNodeMath', operation=op); [s.put(v, x.inputs[i]) for i, v in enumerate(a)]; return x.outputs[0]
    def v(s, op, *a): x = s.n('ShaderNodeVectorMath', operation=op); [s.put(v, x.inputs[i]) for i, v in enumerate(a)]; return x.outputs[1] if op in ('DOT_PRODUCT', 'LENGTH') else x.outputs[0]
    def sc(s, a, k): x = s.n('ShaderNodeVectorMath', operation='SCALE'); s.put(a, x.inputs[0]); s.put(k, x.inputs[3]); return x.outputs[0]
    def mix(s, a, b, t): x = s.n('ShaderNodeMix', data_type='VECTOR'); s.put(t, x.inputs[0]); s.put(a, x.inputs[4]); s.put(b, x.inputs[5]); return x.outputs[1]
    def tex(s, image, uv, k=1, clamp=False): u = s.n('ShaderNodeUVMap', uv_map=uv).outputs[0]; u = s.sc(u, k) if k != 1 else u; x = s.n('ShaderNodeTexImage', image=image); x.extension = 'EXTEND' if clamp else 'REPEAT'; s.t.links.new(u, x.inputs[0]); return x.outputs[0], x.outputs[1]
    def split(s, v): x = s.n('ShaderNodeSeparateXYZ'); s.t.links.new(v, x.inputs[0]); return x.outputs
    def out(s, sh): o = s.n('ShaderNodeOutputMaterial'); s.t.links.new(sh, o.inputs[0])
def surface(t, name):
    """albedo, smoothness, metal, alpha: the first half of AlpHut.shader."""
    name = name.replace('Out', '').replace('Toy', '')
    col, a = t.tex(img(os.path.join(TX, SHEET[name] + '.png')), 'tex'); at = t.n('ShaderNodeVertexColor', layer_name='tint'); ch, k, amt = DET[name]; alb = t.sc(t.v('MULTIPLY', col, at.outputs[0]), 2.0)
    d, da = t.tex(img(os.path.join(TX, 'HutDetail.png'), True), 'tex', k); s = t.split(d); dv = (s[0], s[1], s[2], da)[ch]; me_ = t.m('MAXIMUM', t.m('SUBTRACT', t.m('MULTIPLY', at.outputs[1], 2), 1), 0); me_ = t.m('MAXIMUM', me_, t.m('MINIMUM', t.m('MAXIMUM', t.m('SUBTRACT', t.m('MULTIPLY', a, 4), 2), 0), 1)); dv = t.m('ADD', t.m('MULTIPLY', dv, t.m('SUBTRACT', 1, me_)), t.m('MULTIPLY', t.m('ADD', .35, t.m('MULTIPLY', da, .3)), me_)) if name == 'HutStone' else dv
    metal = t.m('MAXIMUM', t.m('SUBTRACT', t.m('MULTIPLY', at.outputs[1], 2), 1), 0); sm = t.m('MULTIPLY', a, t.m('MINIMUM', t.m('MULTIPLY', at.outputs[1], 2), 1))
    if amt: f = t.m('ADD', 1 - amt, t.m('MULTIPLY', dv, 2 * amt)); alb = t.sc(alb, f); sm = t.m('MULTIPLY', sm, t.m('ADD', .6, t.m('MULTIPLY', dv, .8)))
    if name == 'HutSnow': return col, a, 0, None
    if name == 'HutCloth': return alb, .1, 0, t.m('GREATER_THAN', a, .4)
    if name == 'HutSoft': return alb, .12, 0, None
    if name == 'HutFur': return alb, 0, 0, t.m('GREATER_THAN', a, .4)
    return alb, sm, metal, None
def glow(t, name, alb):
    if name == 'HutBulbs': return t.sc(alb, 1.7)
    x = t.split(alb); return t.sc(alb, t.m('MULTIPLY', t.m('MINIMUM', t.m('MAXIMUM', t.m('MULTIPLY', t.m('SUBTRACT', t.m('SUBTRACT', x[0], t.m('MULTIPLY', x[2], 2.2)), .10), 6), 0), 1), 5.5))
def cut(t, sh, alpha):
    if alpha is None: return sh
    x = t.n('ShaderNodeMixShader'); t.put(alpha, x.inputs[0]); t.t.links.new(t.n('ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); t.t.links.new(sh, x.inputs[2]); return x.outputs[0]
def mats_bake():
    for m in bpy.data.materials:
        if not m.name.startswith('Hut'): continue
        t = T(m)
        if m.name in ('HutGlass', 'HutFire'): t.out(t.n('ShaderNodeBsdfTransparent').outputs[0]); t.n('ShaderNodeTexImage', name='BAKE'); continue
        alb, sm, me, al = surface(t, m.name); b = t.n('ShaderNodeBsdfDiffuse'); t.put(alb, b.inputs[0]); sh = b.outputs[0]
        if m.name == 'HutBulbs': x = t.n('ShaderNodeLightPath'); y = t.n('ShaderNodeMixShader'); t.put(x.outputs['Is Shadow Ray'], y.inputs[0]); t.t.links.new(sh, y.inputs[1]); t.t.links.new(t.n('ShaderNodeBsdfTransparent').outputs[0], y.inputs[2]); sh = y.outputs[0]
        t.out(cut(t, sh, al)); t.n('ShaderNodeTexImage', name='BAKE')
def light(out=False):
    [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type == 'LIGHT']
    X = J['outside'] if out else J; s = X['sun']; sky = X['sky']; d = bpy.data.lights.new('Sun', 'SUN'); d.color = s['color']; d.energy = math.pi * s['strength']; d.angle = math.radians(s['shadowSpreadDegrees']) * 2; o = bpy.data.objects.new('Sun', d); sc.collection.objects.link(o); o.rotation_euler = UB(s['direction']).to_track_quat('-Z', 'Y').to_euler()
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); b.inputs[0].default_value = (*sky['color'], 1); b.inputs[1].default_value = sky['strength']; ou = next((n for n in w.node_tree.nodes if n.type == 'OUTPUT_WORLD'), None) or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(b.outputs[0], ou.inputs[0])
    for l in J['lights'] + (J['outside']['lights'] if out else []): d = bpy.data.lights.new(l['name'], 'POINT'); d.color = l['color']; d.energy = 4 * math.pi ** 2 * l['strength']; d.shadow_soft_size = l['radius']; o = bpy.data.objects.new(l['name'], d); o.location = UB(l['position']); sc.collection.objects.link(o)
def px(i): a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(i.size[1], i.size[0], 4)
def denoise(col, nor, name):
    w, h = col.size; s = bpy.data.scenes.new('dn'); s.render.engine = 'BLENDER_WORKBENCH'; s.render.resolution_x = w; s.render.resolution_y = h; s.render.resolution_percentage = 100; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
    t = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); s.compositing_node_group = t; t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); d = t.nodes.new('CompositorNodeDenoise'); o = t.nodes.new('NodeGroupOutput')
    for im, k in ((col, 'Image'), (nor, 'Normal')):
        if im: n = t.nodes.new('CompositorNodeImage'); n.image = im; t.links.new(n.outputs[0], d.inputs[k])
    t.links.new(d.outputs[0], o.inputs[0]); s.render.use_compositing = True; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = os.path.join(LM, name + '.exr'); bpy.ops.render.render(write_still=True, scene=s.name); bpy.data.scenes.remove(s)
BAKING = 0
def do_bake():
    global BAKING; BAKING = 1; mats_bake(); g = ground(); gt = T(g.data.materials[0]); gb = gt.n('ShaderNodeBsdfDiffuse'); gb.inputs[0].default_value = (.80, .84, .90, 1); gt.out(gb.outputs[0]); c.max_bounces = 8; c.diffuse_bounces = 7; c.glossy_bounces = 0; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 6; b = sc.render.bake; b.margin = 6; b.margin_type = 'EXTEND'; b.use_clear = True; b.use_selected_to_active = False; c.samples = SPP
    for cell in A.get('cells', 'Corner,Room,Yard').split(','):
        if cell not in CELL: continue
        out = cell == 'Yard'; light(out)
        for k in ('Skin', 'Yard'):
            if k in CELL: CELL[k].hide_render = (k == 'Skin') == out
        if 'Toy' in CELL: CELL['Toy'].hide_render = True
        t0 = time.time(); o = CELL[cell]; r = RES if not out else RES // int(A.get('yard', 1)); ims = []
        for k, ty in (('col', 'DIFFUSE'), ('nor', 'NORMAL')):
            i = bpy.data.images.new(cell + k, r, r, float_buffer=True, alpha=False); i.colorspace_settings.name = 'Non-Color'; ims.append(i)
            for m in bpy.data.materials:
                n = m.node_tree and m.node_tree.nodes.get('BAKE')
                if n: n.image = i; m.node_tree.nodes.active = n; n.select = True
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; o.data.uv_layers.active = o.data.uv_layers['lm']; c.samples = SPP if k == 'col' else 4
            if ty == 'DIFFUSE': b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False
            else: b.normal_space = 'OBJECT'
            bpy.ops.object.bake(type=ty); i.update()
        a = px(ims[0]); print(cell, 'light mean', a[..., :3].mean((0, 1)).round(3), 'p50 %.3f p90 %.3f p99 %.3f' % tuple(np.percentile(a[..., 1], (50, 90, 99))), '%.0fs' % (time.time() - t0), flush=True); denoise(ims[0], ims[1], A.get('tag', 'lm_') + cell); [bpy.data.images.remove(i) for i in ims]
    z = next((o for o in sc.objects if o.name.startswith('Terrain_00')), None)
    if z and 'Yard' in A.get('cells', 'Yard').split(','):      # the slope's first piece with the same light, for the seam only
        i = bpy.data.images.new('slope0', 2048, 2048, float_buffer=True, alpha=False); i.colorspace_settings.name = 'Non-Color'; n = z.data.materials[0].node_tree.nodes['BAKE']; n.image = i; z.data.materials[0].node_tree.nodes.active = n; bpy.ops.object.select_all(action='DESELECT'); z.select_set(True); bpy.context.view_layer.objects.active = z; z.data.uv_layers.active = z.data.uv_layers['Light']; c.samples = SPP; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; bpy.ops.object.bake(type='DIFFUSE'); denoise(i, None, 'lm_Slope')
    for o in [o for o in sc.objects if o.get('slope')]: bpy.data.objects.remove(o)
    BAKING = 0
def tone(t, v):      # x below .5 as it is, above it a soft shoulder
    s = t.split(v); o = []
    for x in s: hi = t.m('ADD', .5, t.m('MULTIPLY', .5, t.m('SUBTRACT', 1, t.m('EXPONENT', t.m('DIVIDE', t.m('SUBTRACT', .5, x), .75))))); g = t.m('GREATER_THAN', x, .5); o.append(t.m('ADD', t.m('MULTIPLY', hi, g), t.m('MULTIPLY', x, t.m('SUBTRACT', 1, g))))
    x = t.n('ShaderNodeCombineXYZ'); [t.put(v, x.inputs[i]) for i, v in enumerate(o)]; return x.outputs[0]
def envs():
    out = []
    for k in range(4): i = bpy.data.images.load(os.path.join(LM, f'cube{k}.exr'), check_existing=True); i.colorspace_settings.name = 'Non-Color'; out.append(i)
    return out
ROUGH = (.12, .35, .6, .85)
def mats_view(reflect=True):
    E = envs() if reflect else None
    for cell, o in CELL.items():
        o.hide_render = cell == 'Skin'
        for sl in o.material_slots:
            nm = sl.material.name.split('.')[0].split('@')[0]; key = nm + '@' + cell; m = bpy.data.materials.get(key) or bpy.data.materials.new(key); sl.material = m; t = T(m)
            if nm == 'HutGlass': glass(t); continue
            alb, sm, me, al = surface(t, nm.replace('Out', '').replace('Toy', ''))
            if cell == 'Toy': z = t.split(t.n('ShaderNodeNewGeometry').outputs['Normal'])[2]; li = t.sc((.85, .85, .92) if nm.endswith('Out') else (.46, .36, .29), t.m('ADD', .65, t.m('MULTIPLY', z, .35)))
            elif cell in ('All', 'Skin'): li = (.34, .28, .22)
            else: i = bpy.data.images.load(os.path.join(HUB, 'Light', {'Yard': 'HutOutside'}.get(cell, 'Hut' + cell) + '_final.hdr') if UNI else os.path.join(LM, f'lm_{cell}.exr'), check_existing=True); i.colorspace_settings.name = 'Non-Color'; li, _ = t.tex(i, 'lm', 1, True)
            if nm == 'HutSnow': snow(t, alb, li, sm); continue
            df = t.v('MULTIPLY', alb, li)
            if reflect:
                g = t.n('ShaderNodeNewGeometry'); N, I, P = g.outputs['Normal'], g.outputs['Incoming'], g.outputs['Position']; ndv = t.m('MAXIMUM', t.v('DOT_PRODUCT', N, I), 0); R = t.v('REFLECT', t.sc(I, -1), N); a = t.v('DIVIDE', t.v('SUBTRACT', BMAX, P), R); b = t.v('DIVIDE', t.v('SUBTRACT', BMIN, P), R); s = t.split(t.v('MAXIMUM', a, b)); k = t.m('MINIMUM', t.m('MINIMUM', s[0], s[1]), s[2]); dr = t.v('SUBTRACT', t.v('ADD', P, t.sc(R, k)), CUBE_P)
                ro = t.m('SUBTRACT', 1, sm); rs = None
                for q in range(4):
                    e = t.n('ShaderNodeTexEnvironment', image=E[q]); t.put(dr, e.inputs[0]); w = t.m('MAXIMUM', t.m('SUBTRACT', 1, t.m('ABSOLUTE', t.m('DIVIDE', t.m('SUBTRACT', ro if 0 else t.m('MINIMUM', t.m('MAXIMUM', ro, ROUGH[0]), ROUGH[3]), ROUGH[q]), .24))), 0); x = t.sc(e.outputs[0], w); rs = x if rs is None else t.v('ADD', rs, x)
                rs = SKYREF(t, R) if cell == 'Yard' or nm.endswith('Out') else rs; f0 = t.mix((.04, .04, .04), alb, me); fr = t.m('POWER', t.m('SUBTRACT', 1, ndv), 5); f = t.v('ADD', f0, t.sc(t.v('MAXIMUM', t.v('SUBTRACT', t.n('ShaderNodeCombineXYZ').outputs[0], (0, 0, 0)), (0, 0, 0)), 0)); gz = t.m('MULTIPLY', fr, t.m('MULTIPLY', sm, sm)); f = t.v('ADD', f0, t.sc(t.v('SUBTRACT', (1, 1, 1), f0), gz)); lu = t.v('DOT_PRODUCT', li, (.3, .59, .11)); oc = t.m('MINIMUM', t.m('ADD', .15, t.m('MULTIPLY', lu, 1.6)), 1); sp = t.sc(t.v('MULTIPLY', rs, f), oc); df = t.v('ADD', t.sc(df, t.m('SUBTRACT', 1, me)), sp)
                if nm in ('HutSoft', 'HutFur'): df = t.v('ADD', df, t.sc(t.v('MULTIPLY', li, alb), t.m('MULTIPLY', .55, t.m('POWER', t.m('SUBTRACT', 1, ndv), 3))))
            if nm in ('HutEmbers', 'HutBulbs'): df = t.v('ADD', df, glow(t, nm, alb))
            em = t.n('ShaderNodeEmission'); t.put(tone(t, df) if reflect else df, em.inputs[0]); t.out(cut(t, em.outputs[0], al))
def SKYREF(t, R):
    z = t.split(R)[2]; k = t.m('MINIMUM', t.m('MAXIMUM', t.m('MULTIPLY', t.m('ADD', z, .05), 3), 0), 1); c = t.mix((.74, .72, .78), (.30, .50, .86), k); return t.mix((.55, .56, .62), c, t.m('GREATER_THAN', z, 0))
def snow(t, alb, li, ice):
    '''AlpSnow.shader: wind ripples from the slope's own detail picture, in world space.'''
    g = t.n('ShaderNodeNewGeometry'); P = t.split(g.outputs['Position']); b = t.v('MULTIPLY', alb, li); im = img(os.path.join(L.ROOT, 'Assets', 'Alpspace', 'Village', 'Detail.png'), True); d = []
    for k, o in ((.21, 0), (.037, .31)): u = t.n('ShaderNodeCombineXYZ'); t.put(t.m('ADD', t.m('MULTIPLY', P[0], k), o), u.inputs[0]); t.put(t.m('ADD', t.m('MULTIPLY', P[1], k), o), u.inputs[1]); x = t.n('ShaderNodeTexImage', image=im); t.t.links.new(u.outputs[0], x.inputs[0]); d.append(t.split(x.outputs[0]))
    lum = t.v('DOT_PRODUCT', b, (.3, .5, .2)); q = t.m('ADD', t.m('MULTIPLY', t.m('SUBTRACT', d[0][0], .5), 1.15), t.m('SUBTRACT', d[1][0], .5)); q = t.m('MINIMUM', t.m('MAXIMUM', t.m('ADD', .60, t.m('MULTIPLY', q, t.m('ADD', .35, t.m('MULTIPLY', lum, .8)))), 0), 1); s = t.v('MULTIPLY', b, t.mix((.62, .74, 1.0), (1.12, 1.07, 1.0), q))
    if ice is not None and hasattr(ice, 'links'): ndv = t.m('MAXIMUM', t.v('DOT_PRODUCT', g.outputs['Normal'], g.outputs['Incoming']), 0); f = t.m('POWER', t.m('SUBTRACT', 1, ndv), 2); i = t.v('ADD', t.sc(b, t.m('ADD', .30, t.m('ADD', t.m('MULTIPLY', d[0][1], .62), t.m('MULTIPLY', d[1][1], .42)))), t.sc((.5, .62, .86), t.m('MULTIPLY', t.m('ADD', .05, t.m('MULTIPLY', f, .55)), t.m('ADD', .35, t.m('MULTIPLY', lum, .5))))); s = t.mix(s, i, ice)
    em = t.n('ShaderNodeEmission'); t.put(s, em.inputs[0]); t.out(em.outputs[0])
def slope():
    '''The real slope behind the hut, to look at the seam.'''
    with bpy.data.libraries.load(os.path.join(L.WORK, '..', 'village', 'village.blend')) as (a, b): b.objects = [n for n in a.objects if n.rsplit('_', 1)[0] in ('Terrain', 'Rocks', 'Trees') and int(n[-2:]) < 9]
    obs = [o for o in b.objects if o]; m = bpy.data.materials.new('GroundM'); m.use_nodes = True; turn = Matrix.Rotation(math.pi, 4, 'Z'); tr = bpy.data.materials.new('SlopeTrees'); t0 = bpy.data.materials.new('SlopeZero'); im = img(os.path.join(L.ROOT, 'Assets', 'Alpspace', 'Village', 'Trees.png')); view = os.path.exists(os.path.join(LM, 'lm_Slope.exr')) and BAKING == 0
    t = T(tr); col, a = t.tex(im, 'UVMap'); e = t.n('ShaderNodeEmission' if BAKING == 0 else 'ShaderNodeBsdfDiffuse'); t.put(t.sc(col, .9 if BAKING == 0 else 1), e.inputs[0]); t.out(cut(t, e.outputs[0], t.m('GREATER_THAN', a, .4)))
    t = T(t0); col, a = t.tex(img(os.path.join(L.ROOT, 'Assets', 'Alpspace', 'Village', 'Terrain_00.png')), 'UVMap')
    if view: i = bpy.data.images.load(os.path.join(LM, 'lm_Slope.exr'), check_existing=True); i.colorspace_settings.name = 'Non-Color'; li, _ = t.tex(i, 'Light', 1, True); snow(t, col, li, a)
    else: d = t.n('ShaderNodeBsdfDiffuse'); t.put(col, d.inputs[0]); t.out(d.outputs[0]); t.n('ShaderNodeTexImage', name='BAKE')
    bpy.context.view_layer.update()
    for o in obs: sc.collection.objects.link(o); o.data.materials.clear(); o.data.materials.append(tr if o.name.startswith('Trees') else t0 if o.name.startswith('Terrain_00') else m); o['slope'] = 1; o.matrix_world = turn @ o.matrix_world
    obs.sort(key=lambda o: not o.name.startswith('Terrain_01')); return obs[0]
def glass(t):
    fr = os.path.join(TX, 'HutFrost.png'); em = t.n('ShaderNodeEmission'); tr = t.n('ShaderNodeBsdfTransparent'); x = t.n('ShaderNodeMixShader')
    if os.path.exists(fr): col, a = t.tex(img(fr), 'tex'); em.inputs[0].default_value = (.80, .88, 1.0, 1); em.inputs[1].default_value = .85; t.put(t.m('ADD', t.m('MULTIPLY', a, .92), .02), x.inputs[0])
    else: x.inputs[0].default_value = .03
    t.t.links.new(tr.outputs[0], x.inputs[1]); t.t.links.new(em.outputs[0], x.inputs[2]); t.out(x.outputs[0])
def backdrop():
    """AlpSky from Alp.hlsl and a far range, so the window shows the game's own sky."""
    w = bpy.data.worlds.new('alp'); sc.world = w; t = T(w); g = t.n('ShaderNodeTexCoord').outputs['Generated']; s = t.split(g); up = s[2]; ss = lambda a, b, x: (lambda k: t.m('MULTIPLY', t.m('MULTIPLY', k, k), t.m('SUBTRACT', 3, t.m('MULTIPLY', 2, k))))(t.m('MINIMUM', t.m('MAXIMUM', t.m('DIVIDE', t.m('SUBTRACT', x, a), b - a), 0), 1))
    sun = Vector((-.5505, .7206, .4204)); c1 = t.mix((.74, .72, .78), (.30, .50, .86), ss(-.02, .24, up)); c1 = t.mix(c1, (.035, .125, .43), ss(.10, .75, up)); az = t.v('NORMALIZE', t.v('MULTIPLY', g, (1, 1, 0))); tw = t.m('ADD', t.m('MULTIPLY', t.v('DOT_PRODUCT', az, Vector((sun.x, sun.y, 0)).normalized()), .5), .5); c2 = t.mix(t.v('MULTIPLY', c1, t.mix((.66, .74, .98), (1.22, 1.02, .82), tw)), c1, ss(.05, .5, up)); q = t.m('POWER', t.m('MAXIMUM', t.v('DOT_PRODUCT', g, sun), 0), 8); c2 = t.v('ADD', c2, t.sc((1.0, .55, .24), t.m('MULTIPLY', q, .55)))
    im = img(os.path.join(L.ROOT, 'Assets', 'Alpspace', 'Village', 'Ranges.png')); az_ = t.m('MULTIPLY', t.m('ADD', t.m('ARCTAN2', s[1], s[0]), 7.0), 1 / 1.9); u = t.n('ShaderNodeCombineXYZ'); t.put(t.m('PINGPONG', az_, 1), u.inputs[0]); h = t.m('DIVIDE', t.m('ADD', up, .17), .60); t.put(t.m('ADD', 1 / 3, t.m('DIVIDE', t.m('MINIMUM', t.m('MAXIMUM', h, .01), .99), 3)), u.inputs[1]); x = t.n('ShaderNodeTexImage', image=im); t.t.links.new(u.outputs[0], x.inputs[0]); rid = t.m('MULTIPLY', x.outputs[1], t.m('LESS_THAN', h, .99)); hz = t.mix(c2, (.78, .74, .82), .5); mt = t.mix(x.outputs[0], hz, .16); b = t.n('ShaderNodeBackground'); t.put(t.mix(c2, mt, rid), b.inputs[0]); o = t.n('ShaderNodeOutputWorld'); t.t.links.new(b.outputs[0], o.inputs[0])
def do_cube():
    mats_view(False); backdrop(); flames(None); c.max_bounces = 0; c.transparent_max_bounces = 16; c.samples = 64; cam = bpy.data.cameras.new('pano'); o = bpy.data.objects.new('pano', cam); sc.collection.objects.link(o); cam.type = 'PANO'; cam.panorama_type = 'EQUIRECTANGULAR'; o.location = CUBE_P; o.rotation_euler = (math.pi / 2, 0, -math.pi / 2); sc.camera = o; r = sc.render; r.resolution_x = 1024; r.resolution_y = 512; r.resolution_percentage = 100; sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_depth = '32'; r.filepath = os.path.join(LM, 'pano.exr'); bpy.ops.render.render(write_still=True)
    i = bpy.data.images.load(r.filepath, check_existing=False); i.colorspace_settings.name = 'Non-Color'; a = px(i)[..., :3].copy(); print('cube mean', a.mean((0, 1)).round(3)); y, x = np.mgrid[0:512, 0:1024]
    def dirs(w, h): v = (np.arange(h) + .5) / h * math.pi - math.pi / 2; u = (np.arange(w) + .5) / w * 2 * math.pi; U, V = np.meshgrid(u, v); return np.stack([np.cos(V) * np.cos(U), np.cos(V) * np.sin(U), np.sin(V)], -1).reshape(-1, 3), np.cos(V).ravel()
    def shrink(a, k): h, w = a.shape[:2]; return a.reshape(h // k, k, w // k, k, 3).mean((1, 3))
    s = np.minimum(shrink(a, 4), 12); D_, WT = dirs(256, 128); src = s.reshape(-1, 3)
    for k, ro in enumerate(ROUGH):
        w, h = ((512, 256), (256, 128), (128, 64), (64, 32))[k]; O, _ = dirs(w, h); al = ro * ro; pw = 2 / al ** 2 - 2; pw = pw / 4      # Blinn lobe round the mirrored direction
        if k == 0: res = shrink(a, 2)
        else:
            res = np.empty((w * h, 3), np.float32)
            for q in range(0, w * h, 2048): z = np.maximum(O[q:q + 2048] @ D_.T, 0) ** pw * WT; res[q:q + 2048] = (z @ src) / z.sum(1, keepdims=True)
            res = res.reshape(h, w, 3)
        im = bpy.data.images.new(f'c{k}', w, h, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; b = np.ones((h, w, 4), np.float32); b[..., :3] = res; im.pixels.foreach_set(b.ravel()); im.filepath_raw = os.path.join(LM, f'cube{k}.exr'); im.file_format = 'OPEN_EXR'; im.save()
    im = bpy.data.images.new('hdr', 1024, 512, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Linear Rec.709'; b = np.ones((512, 1024, 4), np.float32); b[..., :3] = np.maximum(a, 0); im.pixels.foreach_set(b.ravel()); im.filepath_raw = os.path.join(HUB, 'Textures', 'HutRoomCube.hdr'); im.file_format = 'HDR'; im.save()
FL = []
def flames(cam):
    """HutCorner_Fx turned to the eye, coloured like AlpHutFire.shader at one moment."""
    [bpy.data.objects.remove(o) for o in FL]; FL.clear(); src = FX_SRC
    if not src: return
    src.hide_render = True; me = src.data; e = Vector(cam) if cam else CUBE_P; vs, fs, uv, kd = [], [], [], []
    for p in me.polygons:
        li = list(p.loop_indices); of = [Vector(me.uv_layers['lm'].data[i].uv) for i in li]; ce = me.vertices[p.vertices[0]].co - Vector((of[0].x, 0, of[0].y)); c = me.color_attributes['tint'].data[li[0]].color; k = round(c[0] * 4)
        if cam is None and k != 0 or (cam and k == 3 and (ce - e).length < .5): continue
        d = e - ce; d.z = 0 if k == 0 else d.z; d.normalize(); sd = Vector((-d.y, d.x, 0)).normalized(); up = Vector((0, 0, 1)) if k == 0 else d.cross(sd); n = len(vs); vs += [ce + sd * o.x + up * o.y + d * (.05 if k == 2 else 0) for o in of]; fs.append((n, n + 1, n + 2, n + 3)); uv += [me.uv_layers['tex'].data[i].uv[:] for i in li]; kd.append((k, c[2]))
    for kind, col in ((0, None), (1, (3.0, 1.3, .35)), (2, (1.0, .62, .28)), (3, (1.0, .80, .52))):
        q = [i for i, k in enumerate(kd) if k[0] == kind]
        if not q: continue
        m2 = bpy.data.meshes.new('fx'); m2.from_pydata([vs[4 * i + j] for i in q for j in range(4)], [], [tuple(range(4 * j, 4 * j + 4)) for j in range(len(q))]); u = m2.uv_layers.new(name='tex'); u.data.foreach_set('uv', np.array([uv[4 * i + j] for i in q for j in range(4)], np.float32).ravel()); ca = m2.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', np.array([(kd[i][1],) * 3 + (1,) for i in q for j in range(4)], np.float32).ravel())
        m = bpy.data.materials.get(f'Fx{kind}') or bpy.data.materials.new(f'Fx{kind}'); t = T(m); em = t.n('ShaderNodeEmission'); tr = t.n('ShaderNodeBsdfTransparent'); ad = t.n('ShaderNodeAddShader')
        if kind == 0: cl, a = t.tex(img(os.path.join(TX, 'HutFlames.png')), 'tex', 1, True); t.put(cl, em.inputs[0]); iv = t.m('SUBTRACT', 1, a); cc = t.n('ShaderNodeCombineColor'); [t.put(iv, cc.inputs[i]) for i in range(3)]; t.t.links.new(cc.outputs[0], tr.inputs[0])
        else: w = t.v('SUBTRACT', t.n('ShaderNodeUVMap', uv_map='tex').outputs[0], (.5, .5, 0)); r = t.m('MULTIPLY', t.v('LENGTH', w), 2); f = t.m('POWER', t.m('MAXIMUM', t.m('SUBTRACT', 1, r), 0), 2.2 if kind == 2 else 1.0); em.inputs[0].default_value = (*col, 1); t.put(t.m('MULTIPLY', f, t.split(t.n('ShaderNodeVertexColor', layer_name='tint').outputs[0])[0]), em.inputs[1])
        t.t.links.new(em.outputs[0], ad.inputs[0]); t.t.links.new(tr.outputs[0], ad.inputs[1]); t.out(ad.outputs[0]); m2.materials.append(m); o = bpy.data.objects.new('fx', m2); sc.collection.objects.link(o); FL.append(o)
# eye (Unity x, z, height), look-at, horizontal field of view
VIEWS = {'k_juke': ((-8.05, -2.62, 1.28), (-8.45, -2.66, 1.12), 72), 'k_cocoa': ((5.45, -12.60, 1.30), (5.85, -12.72, 1.08), 72), 'k_stones': ((5.85, -6.55, 1.10), (5.60, -6.85, .82), 72), 'k_shelf': ((7.95, -10.6, 1.62), (8.6, -10.9, 1.52), 72), 'k_trough': ((3.55, 5.2, 1.0), (3.1, 5.5, .64), 72), 'prints': ((0, -2.0, 1.6), (.6, -4.2, 0), 80), 'back2': ((0, -8, 1.6), (0, -1.5, 3.4), 80),'curt': ((-7.4, -3.6, 1.6), (-9.0, -5.3, 1.5), 70), 'jars': ((8.0, -9.7, 1.5), (8.8, -9.7, 1.38), 74), 'mach': ((5.35, -12.5, 1.25), (5.95, -12.72, 1.08), 62), 'table40': ((-.75, -8.6, 1.10), (-.25, -7.9, .86), 66), 'camp': ((-5.35, 3.9, 1.45), (-6.9, 3.0, .55), 80), 'trough': ((2.4, 4.7, 1.15), (3.05, 5.35, .55), 72), 'bell': ((-2.0, 9.2, 1.6), (-3.05, 10.05, 1.55), 72), 'race': ((-6.2, 5.2, 1.65), (-6, 8.6, 1.95), 95), 'free': ((5.6, 5.0, 1.65), (6, 8.6, 2.2), 98), 'side': ((-15.5, -2.5, 1.2), (-9.4, -7.5, 2.4), 92), 'back': ((6.5, -20.5, 1.6), (0, -14.0, 2.6), 95), 'cable': ((9.0, 3.2, 1.65), (12.4, 2.2, 2.3), 95), 'snowm': ((-10.6, 6.0, 1.6), (-13, 7.4, .7), 75), 'door': ((.9, 3.3, 1.65), (-.4, -1.2, 1.7), 92), 'juke': ((-7.9, -2.66, 1.35), (-8.93, -2.66, 1.0), 70), 'curl': ((3.5, -6.15, 1.2), (3.45, -6.9, .85), 62), 'medal': ((0, -13.75, 1.5), (0, -14.4, 1.35), 72), 'A': ((0, -2.75, 1.7), (0, -8, 1.25), 97), 'B': ((2.3, -13.3, 1.7), (-1.9, -7.6, 1.35), 97), 'C': ((-3.2, -13.0, 1.7), (2.2, -7.4, 1.25), 97), 'D': ((0, 12.6, 1.7), (0, 6, 1.95), 97), 'bar': ((3.4, -9.6, 1.6), (7.6, -11.6, 1.25), 84), 'backbar': ((6.7, -10.6, 1.6), (8.7, -11.6, 1.45), 90), 'long': ((2.1, -5.0, 1.6), (5.2, -7.4, .8), 84), 'table': ((-1.9, -5.9, 1.65), (0, -7.6, .85), 74), 'right': ((3.6, -4.2, 1.6), (8.8, -6.2, 1.2), 92), 'nookv': ((-4.2, -5.2, 1.6), (-8.6, -3.0, .95), 88), 'front': ((-2.2, -6.0, 1.6), (-2.6, -1.6, .8), 92), 'boardsv': ((0, -10.6, 1.6), (0, -14.6, 1.7), 92), 'coats': ((6.6, -7.2, 1.6), (8.9, -7.8, 1.25), 78), 'yard1': ((-7.5, 7.6, 1.7), (3.5, 1.0, 1.7), 92), 'yard2': ((8.0, 6.2, 1.7), (-6.0, 2.2, 1.3), 92), 'gates': ((1.8, 1.6, 1.7), (0, 9.0, 1.9), 100), 'seam': ((-3.0, 14.0, 1.9), (2.5, 27, -1.6), 92), 'edge': ((1.5, 31.0, .6), (0, 16, .8), 80), 'map': ((8.0, -7.6, 1.9), (9, -7.76, 2.35), 72), 'over': ((13.5, 21.0, 9.5), (0, 1, 1.8), 72), 'stand': ((-2.9, -6.45, 1.65), (-7.35, -10.9, 1.06), 86), 'sit': ((-2.95, -8.3, 1.15), (-7.6, -10.5, 1.02), 84), 'sofa': ((-7.35, -7.75, 1.15), (-6.0, -12.6, 1.05), 88), 'close_hearth': ((-4.42, -8.92, .86), (-4.78, -9.22, .60), 62), 'close_sofa': ((-7.36, -10.93, .96), (-7.74, -11.10, .70), 66), 'hide': ((-3.9, -10.4, 1.2), (-3.3, -11.4, 0), 65), 'up': ((-3.0, -7.6, 1.65), (-6.6, -12.2, 3.6), 88), 'top': ((-3.4, -6.4, 5.0), (-6.4, -10.4, .4), 80), 'window': ((-6.4, -10.2, 1.55), (-9.0, -11.5, 1.45), 70), 'floor': ((-3.4, -8.3, 1.15), (-3.9, -9.6, 0), 75)}
if 'file' in A:      # name x y z  x y z [angle], Unity hut-local metres: from where to where
    VIEWS = {}
    for l in open(os.path.join(L.ROOT, A['file'])): q = l.split(); q and VIEWS.setdefault(q[0], (UB([float(k) for k in q[1:4]]), UB([float(k) for k in q[4:7]]), float(q[7]) if len(q) > 7 else 72))
    if A.get('views', 'all') == 'all': A['views'] = ','.join(VIEWS)
def do_view():
    mats_view(); backdrop(); g = ground(); gt = T(g.data.materials[0]); snow(gt, (1, 1, 1), (.80, .72, .72), None); c.max_bounces = 0; c.transparent_max_bounces = 32; c.samples = int(A.get('aa', 48)); sc.view_settings.view_transform = 'Standard'; r = sc.render; r.resolution_x = W; r.resolution_y = W * 9 // 16; r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_depth = '8'; cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .05
    for n in A.get('views', 'stand,sit,close_hearth,close_sofa').split(','):
        e, a, f = VIEWS[n]; cam.location = e; cam.data.angle = math.radians(f); cam.rotation_euler = (Vector(a) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); flames(e); r.filepath = os.path.join(D, A.get('out', 'new') + '_' + n + '.png'); bpy.ops.render.render(write_still=True)
if 'bake' in DO: do_bake(); [bpy.data.objects.remove(o) for o in list(sc.objects) if o.type == 'LIGHT']
if 'cube' in DO: do_cube()
if 'view' in DO: do_view()
print('show done')
