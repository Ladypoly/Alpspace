"""Bake sun, sky, fire and lamps into the hub atlases with Cycles, denoise, tone map, save PNG.
Args: [res=2048] [ss=1] [spp=256] [only=HubProps,...]   needs output/hub/hub.blend"""
import bpy, sys, os, math, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
A = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:] if '=' in a) if '--' in sys.argv else {}
RES, SS, SPP = int(A.get('res', 2048)), int(A.get('ss', 1)), int(A.get('spp', 256)); ONLY = A.get('only', '').split(',') if A.get('only') else None
OUT = A.get('out', L.OUT); R = RES * SS; TMP = os.path.join(L.WORK, 'bake'); os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=os.path.join(L.WORK, 'hub.blend')); sc = bpy.context.scene

def light_scene():
    from mathutils import Vector
    def lamp(kind, name, loc, col, power, **k):
        d = bpy.data.lights.new(name, kind); d.color = col; d.energy = power
        for a, b in k.items(): setattr(d, a, b)
        o = bpy.data.objects.new(name, d); o.location = loc; sc.collection.objects.link(o); return o
    s = lamp('SUN', 'Sun', (0, 0, 20), (1.0, .66, .24), 6.4, angle=math.radians(1.3)); s.rotation_euler = Vector((.55, -.72, -.42)).to_track_quat('-Z', 'Y').to_euler()
    # sky: deep blue above, warm towards the sun, violet opposite
    w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new; K = t.links.new
    tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], sx.inputs[0])
    rz = N('ShaderNodeValToRGB'); K(sx.outputs[2], rz.inputs[0]); e = rz.color_ramp.elements; e[0].position = 0; e[0].color = (.42, .40, .72, 1); e[1].position = .45; e[1].color = (.17, .33, .90, 1); m = e.new(1.0); m.color = (.10, .24, .80, 1); lo = e.new(.12); lo.color = (.34, .42, .86, 1)
    dt = N('ShaderNodeVectorMath'); dt.operation = 'DOT_PRODUCT'; K(tc.outputs['Generated'], dt.inputs[0]); dt.inputs[1].default_value = Vector((-.55, .72, .16)).normalized()
    pw = N('ShaderNodeMath'); pw.operation = 'POWER'; mx = N('ShaderNodeMath'); mx.operation = 'MAXIMUM'; K(dt.outputs[1], mx.inputs[0]); mx.inputs[1].default_value = 0; K(mx.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 5
    mi = N('ShaderNodeMix'); mi.data_type = 'RGBA'; K(pw.outputs[0], mi.inputs[0]); K(rz.outputs[0], mi.inputs[6]); mi.inputs[7].default_value = (2.0, .95, .40, 1); bg = N('ShaderNodeBackground'); K(mi.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = 1.0; o = N('ShaderNodeOutputWorld'); K(bg.outputs[0], o.inputs[0])
    # inside: fire, lamps, soft warm fill
    F = L.FIRE; lamp('POINT', 'Fire', (F[0], F[1], .85), (1, .43, .14), 430, shadow_soft_size=.28); lamp('POINT', 'FireLow', (F[0], F[1], .58), (1, .30, .06), 120, shadow_soft_size=.2)
    for a, b, sg, n in L.STRINGS_IN:
        for p in L.catenary(a, b, sg, n + 2)[1:-1]: lamp('POINT', 'Bulb', (p[0], p[2], p[1] - .10), (1, .80, .56), 15, shadow_soft_size=.05)
    for k in range(6): t_ = math.radians(k * 60 + 15); lamp('POINT', 'Chand', (L.TABLE[0] + .82 * math.cos(t_), L.TABLE[1] + .82 * math.sin(t_), 2.9), (1, .82, .60), 40, shadow_soft_size=.06)
    for y in (-12.9, -11.1, -9.3): lamp('AREA', 'BarShelf', (7.35, y, 2.95), (1, .84, .64), 26, size=.7).rotation_euler = Vector((1.5, 0, -1.1)).to_track_quat('-Z', 'Y').to_euler()
    for x in (-2.75, 0, 2.45): o = lamp('AREA', 'Board', (x, -13.3, 3.1), (1, .78, .52), 40, size=.6); o.rotation_euler = Vector((0, -1.1, -1.3)).to_track_quat('-Z', 'Y').to_euler()
    o = lamp('AREA', 'Rack', (7.2, -4.4, 3.1), (1, .82, .62), 52, size=1.2); o.rotation_euler = Vector((1.6, 0, -1.6)).to_track_quat('-Z', 'Y').to_euler()
    o = lamp('AREA', 'Posters', (-7.4, -8.0, 3.1), (1, .78, .52), 34, size=1.6); o.rotation_euler = Vector((-1.5, 0, -1.3)).to_track_quat('-Z', 'Y').to_euler()
    for y in (-4.6, -8.1, -11.6): o = lamp('AREA', 'Fill', (0, y, 6.6), (1, .84, .68), 240, size=5); o2 = lamp('AREA', 'FillUp', (0, y, 3.9), (1, .76, .54), 200, size=6); o2.rotation_euler = (math.pi, 0, 0)
    for x in (-6, 0, 6): o = lamp('AREA', 'Win', (x, -1.75, 2.9), (.36, .56, 1), 120, size=3.4); o.rotation_euler = Vector((0, -1, -.45)).to_track_quat('-Z', 'Y').to_euler()
    # terrace: bulbs, lanterns, fire bowl, sign light on the shaded side of the gates
    for a, b, sg, n in L.STRINGS_OUT:
        for p in L.catenary(a, b, sg, n + 2)[1:-1]: lamp('POINT', 'BulbO', (p[0], p[2], p[1] - .10), (1, .55, .2), 5, shadow_soft_size=.05)
    for x in (-2.05, 2.05): lamp('POINT', 'Lantern', (x, -.95, 2.36), (1, .52, .18), 30, shadow_soft_size=.06)
    lamp('POINT', 'Bowl', (L.BOWL[0], L.BOWL[1], .95), (1, .36, .09), 130, shadow_soft_size=.2)
    for x, c in ((-6, (1, .16, .08)), (0, (1, .58, .06)), (6, (.05, .5, 1))): o = lamp('AREA', 'Gate', (x, L.GATE_Z - 1.5, 2.9), c, 26, size=1.8); o.rotation_euler = Vector((0, .9, -1.4)).to_track_quat('-Z', 'Y').to_euler()

def setup():
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.samples = SPP; c.use_adaptive_sampling = False; c.max_bounces = 6; c.diffuse_bounces = 5; c.glossy_bounces = 2; c.sample_clamp_indirect = 4; c.caustics_reflective = c.caustics_refractive = False; c.use_denoising = False
    import subprocess
    free = int(subprocess.run(['nvidia-smi', '--query-gpu=memory.free', '--format=csv,noheader,nounits'], capture_output=True, text=True).stdout.split()[0])
    if free > 6000: p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; c.device = 'GPU'
    else: c.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8
    print('device', c.device, 'free MB', free)
    b = sc.render.bake; b.margin = 10 * SS; b.margin_type = 'EXTEND'; b.use_clear = True; b.use_selected_to_active = False

def bake(kind, img, objs, spp, **k):
    for m in {s.material for o in objs for s in o.material_slots}:
        t = m.node_tree; n = t.nodes.get('BAKE') or t.nodes.new('ShaderNodeTexImage'); n.name = 'BAKE'; n.image = img; [setattr(x, 'select', False) for x in t.nodes]; n.select = True; t.nodes.active = n
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True); o.data.uv_layers.active = o.data.uv_layers['bake']
    bpy.context.view_layer.objects.active = objs[0]; sc.cycles.samples = spp; bpy.ops.object.bake(type=kind, **k)

def px(img): a = np.empty(img.size[0] * img.size[1] * 4, np.float32); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)
def denoise(col, alb, nor, name):
    """OpenImageDenoise through the compositor, guided by albedo and normal so grain and print stay crisp."""
    s = bpy.data.scenes.new('dn'); s.render.engine = 'BLENDER_WORKBENCH'; s.render.resolution_x = s.render.resolution_y = R; s.render.resolution_percentage = 100; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
    t = bpy.data.node_groups.new('dn', 'CompositorNodeTree'); s.compositing_node_group = t; t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); d = t.nodes.new('CompositorNodeDenoise'); o = t.nodes.new('NodeGroupOutput')
    for im, k in ((col, 'Image'), (alb, 'Albedo'), (nor, 'Normal')): n = t.nodes.new('CompositorNodeImage'); n.image = im; t.links.new(n.outputs[0], d.inputs[k])
    try: d.inputs['HDR'].default_value = True
    except Exception as e: print('hdr', e)
    t.links.new(d.outputs[0], o.inputs[0]); s.render.use_compositing = True; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '32'; s.render.filepath = os.path.join(TMP, name + '_dn.exr')
    bpy.ops.render.render(write_still=True, scene=s.name); r = bpy.data.images.load(s.render.filepath, check_existing=False); r.colorspace_settings.name = 'Non-Color'; a = px(r).copy(); bpy.data.images.remove(r); bpy.data.scenes.remove(s); return a
def tone(x):
    x = np.maximum(x, 0); y = np.where(x < .5, x, .5 + .5 * (1 - np.exp(-(np.maximum(x, .5) - .5) / .75))); return y
def encode(y): return np.where(y <= .0031308, 12.92 * y, 1.055 * np.power(np.maximum(y, 1e-9), 1 / 2.4) - .055)
def save(a, name):
    h = a.shape[0]
    if SS > 1: a = a.reshape(h // SS, SS, h // SS, SS, a.shape[2]).mean((1, 3))
    y = encode(tone(a[..., :3])); r = np.random.default_rng(1); y = np.clip(y + (r.random(y.shape, dtype=np.float32) - .5) / 255, 0, .985); o = np.ones((*y.shape[:2], 4), np.float32); o[..., :3] = y
    im = bpy.data.images.new(name + '_png', y.shape[1], y.shape[0]); im.pixels.foreach_set(o.ravel()); im.filepath_raw = os.path.join(OUT, name + '.png'); im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)

light_scene(); setup(); AT = {}
for o in list(sc.objects):
    if o.type != 'MESH': continue
    a = o['atlas']
    if a.startswith(('Glow', 'Fire', 'Cloth')): o.hide_render = True
    else: AT.setdefault(a, []).append(o)
if A.get('noise'): pass
def joined(a, objs):
    # one object per atlas: Blender applies the bake margin object by object and would smear it over the neighbours
    bpy.ops.object.select_all(action='DESELECT'); 
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); return [objs[0]]
for a, objs in AT.items():
    if a != 'HubInterior' and a != 'HubProps' and a != 'HubTimber': AT[a] = joined(a, objs)
RC = bpy.data.collections.new('SunIn'); sc.collection.children.link(RC)
for a in ('HubInterior', 'HubProps', 'HubTimber'):
    AT[a] = joined(a, AT[a]); a == 'HubTimber' or RC.objects.link(AT[a][0])
from mathutils import Vector
d_ = bpy.data.lights.new('SunIn', 'SUN'); d_.color = (1, .60, .22); d_.energy = 9; d_.angle = math.radians(1.6); o_ = bpy.data.objects.new('SunIn', d_); sc.collection.objects.link(o_); o_.rotation_euler = Vector((.55, -.72, -.42)).to_track_quat('-Z', 'Y').to_euler(); o_.light_linking.receiver_collection = RC
for a, objs in AT.items():
    if ONLY and a not in ONLY: continue
    t0 = time.time(); ims = {k: bpy.data.images.new(a + k, R, R, float_buffer=True, alpha=False) for k in ('col', 'alb', 'nor')}
    for i in ims.values(): i.colorspace_settings.name = 'Non-Color' if i is not ims['col'] else 'Linear Rec.709'
    sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = True
    bake('COMBINED', ims['col'], objs, SPP); t1 = time.time()
    sc.render.bake.use_pass_direct = sc.render.bake.use_pass_indirect = False; sc.render.bake.use_pass_color = True; bake('DIFFUSE', ims['alb'], objs, 16)
    sc.render.bake.normal_space = 'OBJECT'; bake('NORMAL', ims['nor'], objs, 16)
    for k, i in ims.items(): i.update()
    d = denoise(ims['col'], ims['alb'], ims['nor'], a); raw = px(ims['col'])
    print(a, 'bake %.0fs total %.0fs' % (t1 - t0, time.time() - t0), 'raw mean', raw[..., :3].mean((0, 1)).round(3), 'dn mean', d[..., :3].mean((0, 1)).round(3)); np.save(os.path.join(TMP, a + '.npy'), d[..., :3].astype(np.float16)); save(d, a)
    for i in ims.values(): bpy.data.images.remove(i)
