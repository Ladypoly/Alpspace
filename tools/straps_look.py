"""Pictures of the cable car's room as the game's shader lights it (picture x tint x baked light), from Blender.
bash tools/hub_run.sh straps_look.py <Cabin.fbx> <CabinLight.png> <out prefix> <view> [view ...]    a view: name=x,y,z,turn,tilt,fov (Unity axes, turn 0 looks along +z)   size=1000x640   mode=full|light|tex|shape   slide=0 (the shader's lamp jump) or its slope"""
import bpy, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Matrix
from hub_fort import read
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(R, 'Assets', 'Alpspace', 'Cabin'); a = sys.argv[sys.argv.index('--') + 1:]; opt = dict(q.split('=', 1) for q in a[3:]); size = opt.pop('size', '1000x640'); mode = opt.pop('mode', 'full'); slide = float(opt.pop('slide', '0')); surf = opt.pop('tex', os.path.join(D, 'Cabin.png'))
bpy.ops.wm.read_factory_settings(use_empty=True); al = read(os.path.join(R, a[0])); ob = al['Cabin_Room']; sc = bpy.context.scene
for k, o in al.items(): o.hide_render = k != 'Cabin_Room'
m = bpy.data.materials.new('m'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); sc.render.engine = 'CYCLES'; sc.cycles.shading_system = mode == 'full'; sc.cycles.device = 'CPU'
def tex(path, uv, raw, interp='Linear'):
    t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(R, path)); t.image.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; u = n.new('ShaderNodeUVMap'); u.uv_map = uv; l.new(u.outputs[0], t.inputs[0]); return t.outputs[0]
def mul(x, y, op='MULTIPLY'):
    k = n.new('ShaderNodeVectorMath'); k.operation = op; l.new(x, k.inputs[0])
    if isinstance(y, float): k.inputs[1].default_value = (y,) * 3
    else: l.new(y, k.inputs[1])
    return k.outputs[0]
c = tex(surf, ob.data.uv_layers[0].name, False); L = tex(a[1], 'Light', True); vc = n.new('ShaderNodeVertexColor'); vc.layer_name = ob.data.color_attributes[0].name
L0 = L; c = mul(mul(c, vc.outputs[0]), 1.35); L = mul(mul(L, L), 4.0)
if mode == 'light': out = L
elif mode == 'tex': out = c
else: out = mul(c, L)
if mode == 'light': out = mul(out, .5)
e = n.new('ShaderNodeEmission'); l.new(out, e.inputs[0]); e.inputs[1].default_value = 1.3 if mode == 'full' else 1
g = n.new('ShaderNodeNewGeometry'); t = n.new('ShaderNodeBsdfTransparent'); x = n.new('ShaderNodeMixShader'); l.new(g.outputs['Backfacing'], x.inputs[0]); l.new(e.outputs[0], x.inputs[1]); l.new(t.outputs[0], x.inputs[2])
if mode == 'full':
    k = n.new('ShaderNodeScript'); k.mode = 'EXTERNAL'; k.filepath = os.path.join(R, 'tools', 'straps_look.osl'); k.update() if hasattr(k, 'update') else None; bpy.context.view_layer.update()
    S = tex(os.path.join(D, 'CabinSurface.png'), ob.data.uv_layers[0].name, True); im = S.node; im.image.alpha_mode = 'CHANNEL_PACKED'; sp = n.new('ShaderNodeSeparateColor'); cb = n.new('ShaderNodeCombineColor'); nm = n.new('ShaderNodeNormalMap'); nm.uv_map = ob.data.uv_layers[0].name; l.new(S, sp.inputs[0]); l.new(im.outputs[1], cb.inputs[0]); l.new(sp.outputs[1], cb.inputs[1]); cb.inputs[2].default_value = 1; l.new(cb.outputs[0], nm.inputs[1])
    uu = n.new('ShaderNodeUVMap'); uu.uv_map = ob.data.uv_layers[0].name; sx = n.new('ShaderNodeSeparateXYZ'); l.new(uu.outputs[0], sx.inputs[0]); print('[osl]', [q.name for q in k.inputs])
    for a_, b_ in ((c, 'tint_tex'), (L0, 'light_tex'), (S, 'slope'), (nm.outputs[0], 'Nm'), (sx.outputs[1], 'uvy')): l.new(a_, k.inputs[b_])
    k.inputs['slide'].default_value = slide; l.new(k.outputs[0], x.inputs[1]); script = k
o = n.new('ShaderNodeOutputMaterial'); l.new(x.outputs[0], o.inputs[0])
if mode == 'shape':
    d = n.new('ShaderNodeBsdfDiffuse'); l.new(d.outputs[0], x.inputs[1]); s = bpy.data.objects.new('s', bpy.data.lights.new('s', 'SUN')); s.data.energy = 3; s.data.use_shadow = False; s.rotation_euler = (.9, .3, .8); sc.collection.objects.link(s)
ob.data.materials.clear(); ob.data.materials.append(m); ob.data.polygons.foreach_set('material_index', [0] * len(ob.data.polygons))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.60, .68, .80, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .9
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
for dv in pr.devices: dv.use = dv.type == 'OPTIX'
sc.cycles.device = 'GPU'; sc.cycles.shading_system = mode == 'full'; sc.cycles.device = 'CPU' if mode == 'full' else 'GPU'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 8; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0 if mode != 'shape' else 1; sc.cycles.transparent_max_bounces = 32; sc.view_settings.view_transform = 'Standard'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens_unit = 'FOV'; cam.data.clip_start = .01; cam.data.sensor_fit = 'VERTICAL'
sc.render.resolution_x, sc.render.resolution_y = map(int, size.split('x')); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
# Unity axes seen in Blender (right to left handed): x -> -x, y -> z, z -> -y
for k, v in opt.items():
    px, py, pz, turn, tilt, fov = map(float, v.split(',')); T, I = math.radians(turn), math.radians(tilt); f = (math.sin(T) * math.cos(I), -math.sin(I), math.cos(T) * math.cos(I)); r = (math.cos(T), 0, -math.sin(T))
    B = lambda q: Matrix(((-1, 0, 0), (0, 0, -1), (0, 1, 0))) @ __import__('mathutils').Vector(q); F, X = B(f), B(r); U = X.cross(F); cam.matrix_world = Matrix.Translation(B((px, py, pz))) @ Matrix((X, U, -F)).transposed().to_4x4(); cam.data.angle = math.radians(fov)
    if mode == 'full': script.inputs['eye'].default_value = (px, py, pz)
    sc.render.filepath = os.path.join(R, a[2] + '_' + k + '.jpg'); bpy.ops.render.render(write_still=True)
print('[look]', list(opt))
