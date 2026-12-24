"""Render what players see: baked textures through emission only, back faces culled. Args: dir=output/hub/r1 [views=a,b] [w=1280] [cull=0]"""
import bpy, sys, os, math
import numpy as np
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hub_layout as L
A = dict(a.split('=') for a in sys.argv[sys.argv.index('--') + 1:]) if '--' in sys.argv else {}
D = os.path.join(L.ROOT, A.get('dir', 'output/hub/r0')); os.makedirs(D, exist_ok=True); W = int(A.get('w', 1280)); TEXD = A.get('tex', L.OUT)
bpy.ops.wm.open_mainfile(filepath=os.path.join(L.WORK, 'hub.blend')); sc = bpy.context.scene
def tree(name): m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree
def unlit(name, tex=None, uv='bake', col=(1, 0, 1), k=1.0, cull=True, fire=False):
    m, t = tree('U_' + name); N = t.nodes.new; e = N('ShaderNodeEmission'); o = N('ShaderNodeOutputMaterial'); e.inputs[1].default_value = k
    if tex and os.path.exists(tex): i = N('ShaderNodeTexImage'); i.image = bpy.data.images.load(tex, check_existing=True); u = N('ShaderNodeUVMap'); u.uv_map = uv; t.links.new(u.outputs[0], i.inputs[0]); t.links.new(i.outputs[0], e.inputs[0])
    else: e.inputs[0].default_value = (*col, 1)
    g = N('ShaderNodeNewGeometry'); tr = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); t.links.new(g.outputs['Backfacing'], x.inputs[0]); t.links.new(e.outputs[0], x.inputs[1]); t.links.new(tr.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs[0])
    if fire and tex and os.path.exists(tex): y = N('ShaderNodeMixShader'); t.links.new(i.outputs[1], y.inputs[0]); t.links.new(tr.outputs[0], y.inputs[1]); t.links.new(e.outputs[0], y.inputs[2]); t.links.new(y.outputs[0], x.inputs[1])
    return m
for o in list(sc.objects):
    if o.type != 'MESH': continue
    a = o['atlas']; anim = a.startswith(('Glow', 'Fire', 'Cloth')); m = unlit(a, os.path.join(TEXD, a + '.png'), 'src' if anim else 'bake', fire=a.startswith('Fire')); o.data.materials.clear(); o.data.materials.append(m)
    o.data.polygons.foreach_set('material_index', [0] * len(o.data.polygons))
# stand-in sky with far ranges and a sea of clouds
w = bpy.data.worlds.new('P'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N = t.nodes.new; K = t.links.new
def mth(op, a, b=0.0): n = N('ShaderNodeMath'); n.operation = op; [K(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return n.outputs[0]
tc = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); K(tc.outputs['Generated'], s.inputs[0]); r = N('ShaderNodeValToRGB'); K(mth('ADD', s.outputs[2], .3), r.inputs[0]); e = r.color_ramp.elements
hx = lambda h: tuple((int(h[i:i + 2], 16) / 255) ** 2.2 for i in (0, 2, 4)) + (1,)
e[0].position = 0; e[0].color = hx('7F86C4'); e[1].position = 1; e[1].color = hx('1B2F6B')
for p, c in ((.24, 'B9A3C8'), (.31, 'FFB27A'), (.40, 'E8A3A0'), (.55, '7E88C8'), (.8, '2C468F')): q = e.new(p); q.color = hx(c)
no = N('ShaderNodeTexNoise'); sc2 = N('ShaderNodeVectorMath'); sc2.operation = 'MULTIPLY'; sc2.inputs[1].default_value = (1, 1, .15); K(tc.outputs['Generated'], sc2.inputs[0]); K(sc2.outputs[0], no.inputs['Vector']); no.inputs['Scale'].default_value = 5; no.inputs['Detail'].default_value = 9; rid = mth('LESS_THAN', s.outputs[2], mth('SUBTRACT', mth('MULTIPLY', no.outputs[0], .42), .16)); up = mth('GREATER_THAN', s.outputs[2], -.05)
mm = N('ShaderNodeMix'); mm.data_type = 'RGBA'; K(mth('MULTIPLY', rid, up), mm.inputs[0]); K(r.outputs[0], mm.inputs[6]); mm.inputs[7].default_value = hx('6C7FBF'); bg = N('ShaderNodeBackground'); K(mm.outputs[2], bg.inputs[0]); ow = N('ShaderNodeOutputWorld'); K(bg.outputs[0], ow.inputs[0])
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.cycles.samples = 12; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.transparent_max_bounces = 16
if A.get('gpu', '1') == '1': p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]; sc.cycles.device = 'GPU'
sc.view_settings.view_transform = 'Standard'; sc.render.resolution_x = W; sc.render.resolution_y = W * 9 // 16; sc.render.resolution_percentage = 100
E = 1.65   # views: eye (x, z, height), look-at (x, z, height), horizontal field of view
VIEWS = {
 'corner_stand': ((-2.9, -6.45, 1.65), (-7.35, -10.9, 1.06), 86), 'corner_sit': ((-2.95, -8.3, 1.15), (-7.6, -10.5, 1.02), 84),
 'a_spawn': ((0, -12.2, E), (0, 5, 1.7), 92), 'b_lounge': ((-1.4, -6.6, E), (-7.4, -11.2, 1.1), 85), 'c_bar': ((2.6, -8.2, E), (8.2, -12.4, 1.2), 85), 'd_boards': ((.4, -9.6, E), (-.3, -14.6, 1.75), 90),
 'e_rack': ((4.6, -6.2, E), (9, -4.0, 1.25), 85), 'f_maptable': ((-.9, -10.2, E), (.15, -7.4, .95), 70), 'g_door_out': ((0, -.6, E), (0, 9, 2.1), 95), 'h_gates': ((-1.5, 2.6, E), (.6, 9, 2.4), 95),
 'i_hut_front': ((2.5, 14.5, E - .2), (-.4, -2, 3.6), 85), 'j_terrace_left': ((-1.0, 1.2, E), (-8.6, 4.2, 1.0), 85), 'k_cablecar': ((3.4, 3.8, E), (12, 1.6, 2.2), 85), 'l_slope_view': ((-3.2, 6.4, E), (3, 22, .2), 90),
 'm_nook': ((-3.2, -6.0, E), (-8.6, -3.2, 1.2), 85), 'n_lookup': ((1.5, -4.4, E), (-2.5, -12, 4.6), 95), 'x_over_front': ((-20, 34, 17), (0, -2, 1.5), 60), 'y_over_back': ((27, -26, 15), (0, -3, 1.5), 60), 'z_side': ((-25, 6, 6), (0, -4, 2.5), 60),
 'p_seat': ((-7.6, -8.6, 1.15), (0, -6.6, 1.6), 90), 'q_gate_race': ((-5.4, 5.0, E), (-6, 8.6, 2.6), 80), 'r_gate_free': ((5.4, 5.0, E), (6, 8.6, 2.6), 80), 's_gate_back': ((0, 18, 1.2), (0, 6, 2.4), 85)}
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .05; cam.data.clip_end = 500
for n, (e, a, f) in VIEWS.items():
    if A.get('views') and n not in A['views'].split(',') and n[0] + ('' if n[1] == '_' else '!') not in A['views'].split(','): continue
    cam.location = e; cam.data.angle = math.radians(f); cam.rotation_euler = (Vector(a) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = os.path.join(D, n + '.png'); sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
print('views done', D)
