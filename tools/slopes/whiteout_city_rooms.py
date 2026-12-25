"""The rooms behind the buried city's windows: eight furnished rooms, modelled and lit here, seen from the window. The City shader looks into them with the right perspective.
blender -b --factory-startup --python tools/slopes/whiteout_city_rooms.py   writes Assets/Alpspace/City/Rooms.png, 4 x 2 rooms.
Every room fills a cube of 2 x 2 x 2 (stretched from its real size); the eye stands one room's width before the window, so the far wall is half as large as the opening."""
import math
import random
import sys
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / "output/city/rooms"
TMP.mkdir(parents=True, exist_ok=True)
N = 512
W, H, D = 4.0, 3.2, 5.0  # a real room; x right, y into the room, z up, origin at the middle of the window's sill line on the floor


def start():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising, s.cycles.max_bounces = 96, True, 6
    s.render.resolution_x = s.render.resolution_y = N
    s.view_settings.view_transform = "Standard"
    c = bpy.data.cameras.new("c")
    c.sensor_width = c.sensor_height = 36
    c.angle = 2 * math.atan(.5)
    o = bpy.data.objects.new("c", c)
    s.collection.objects.link(o)
    s.camera = o
    o.rotation_euler = (math.pi / 2, 0, 0)
    o.location = (0, -2, 1)  # the cube runs x -1..1, y 0..2, z 0..2
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .6, .9, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = .35
    return s


MATS = {}


def mat(col, glow=0, rough=.6):
    k = (tuple(col), glow, rough)
    if k not in MATS or MATS[k].name not in bpy.data.materials:
        m = bpy.data.materials.new("m")
        m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (*col, 1)
        b.inputs["Roughness"].default_value = rough
        if glow:
            b.inputs["Emission Color"].default_value = (*col, 1)
            b.inputs["Emission Strength"].default_value = glow
        MATS[k] = m
    return MATS[k]


SQ = Matrix.Diagonal((2 / W, 2 / D, 2 / H, 1))


def put(o, col, glow=0, bevel=.02, rough=.6):
    o.data.materials.append(mat(col, glow, rough))
    if bevel:
        b = o.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 2
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    me.transform(SQ @ o.matrix_world)
    q = bpy.data.objects.new("p", me)
    bpy.context.scene.collection.objects.link(q)
    bpy.data.objects.remove(o)
    return q


def box(x, y, z, sx, sy, sz, col, glow=0, turn=0, bevel=.02, rough=.6):
    """Middle of its foot at x, y, z."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z + sz / 2), rotation=(0, 0, math.radians(turn)))
    o = bpy.context.object
    o.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bpy.context.view_layer.update()
    return put(o, col, glow, min(bevel, min(sx, sy, sz) * .3), rough)


def cyl(x, y, z, r, h, col, glow=0, r2=None, n=20):
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z + h / 2))
    return put(bpy.context.object, col, glow, 0)


def ball(x, y, z, r, col, squash=1.0):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y, z))
    bpy.ops.object.shade_smooth()
    bpy.context.object.scale = (1, 1, squash)
    bpy.context.view_layer.update()
    return put(bpy.context.object, col, 0, 0)


def shell(wall, floor, ceil=(.75, .74, .72), base=(.3, .28, .26)):
    t = .1
    box(0, D / 2, -t, W + .2, D, t, floor, bevel=0)
    box(0, D / 2, H, W + .2, D, t, ceil, bevel=0)
    box(0, D + t / 2, 0, W + .2, t, H, wall, bevel=0)
    for s in (-1, 1):
        box(s * (W / 2 + t / 2), D / 2, 0, t, D, H, tuple(c * .93 for c in wall), bevel=0)
        box(s * (W / 2 - .02), D / 2, 0, .04, D, .12, base, bevel=0)
    box(0, D - .02, 0, W, .04, .12, base, bevel=0)


def lamp(x, y, z, power, col=(1, .78, .52), r=.25):
    l = bpy.data.lights.new("l", "POINT")
    l.energy, l.color, l.shadow_soft_size = power * .16, col, r * .5
    o = bpy.data.objects.new("l", l)
    o.location = (x * 2 / W, y * 2 / D, z * 2 / H)
    bpy.context.scene.collection.objects.link(o)


def chair(x, y, col, turn=0, office=False):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    P = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    box(*P(0, 0), .44, .46, .46, .07, col, turn=turn)
    box(*P(0, .22), .55, .42, .06, .5, col, turn=turn)
    if office:
        cyl(x, y, .08, .035, .38, (.1, .1, .11))
        for a in range(5):
            box(x + .14 * math.cos(a * 1.257), y + .14 * math.sin(a * 1.257), .04, .28, .04, .04, (.1, .1, .11), turn=a * 72)
    else:
        for a in (-.18, .18):
            for b in (-.18, .18):
                box(*P(a, b), 0, .04, .04, .44, (.25, .16, .10), turn=turn)


def desk(x, y, turn=0, top=(.62, .46, .30), screen=True):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    P = lambda a, b: (x + a * c - b * s, y + a * s + b * c)
    box(*P(0, 0), .72, 1.4, .7, .04, top, turn=turn)
    for a in (-.65, .65):
        box(*P(a, 0), 0, .05, .6, .72, (.55, .56, .58), turn=turn)
    box(*P(.42, .05), .12, .38, .5, .58, (.7, .71, .72), turn=turn)
    if screen:
        box(*P(-.1, .12), .76, .2, .16, .02, (.06, .06, .07), turn=turn)
        box(*P(-.1, .15), .78, .04, .04, .14, (.06, .06, .07), turn=turn)
        box(*P(-.1, .13), .90, .58, .03, .36, (.05, .05, .06), turn=turn)
        box(*P(-.1, .11), .92, .54, .012, .32, (.25, .52, .85), 1.1, turn=turn, bevel=0)
        box(*P(-.1, -.15), .76, .42, .14, .02, (.12, .12, .13), turn=turn)
    box(*P(.45, -.05), .76, .22, .30, .05 + .05 * random.random(), (.9, .88, .82), turn=turn + 8)


def books(x, y, z, wide, turn=0, side=False):
    a = -wide / 2
    while a < wide / 2 - .05:
        w, h = random.uniform(.03, .07), random.uniform(.18, .27)
        col = random.choice(((.55, .12, .10), (.12, .25, .42), (.75, .62, .35), (.16, .32, .22), (.85, .82, .75), (.30, .20, .30)))
        box(x + (0 if side else a), y + (a if side else 0), z, *((.17, w) if side else (w, .17)), h, col, bevel=.004)
        a += w + (.002 if random.random() < .85 else random.uniform(.05, .3))


def shelf(x, y, wide=1.6, rows=5, side=False, col=(.34, .21, .12)):
    d = (.3, wide) if side else (wide, .3)
    for k in range(rows + 1):
        box(x, y, .08 + k * .4, *d, .035, col)
        if k < rows:
            books(x, y, .115 + k * .4, wide - .12, side=side)
    for s in (-1, 1):
        box(x + (0 if side else s * wide / 2), y + (s * wide / 2 if side else 0), 0, *((.3, .035) if side else (.035, .3)), .1 + rows * .4, col)


def picture(x, z, w, h, cols, side=0, y=None):
    if side:
        X = side * (W / 2 - .03)
        box(X, y, z, .04, w, h, (.1, .08, .07))
        box(X - side * .025, y, z + .04, .01, w - .08, h - .08, cols[0], bevel=0)
        box(X - side * .032, y, z + .04, .01, w - .08, h * .35, cols[1], bevel=0)
    else:
        box(x, D - .03, z, w, .04, h, (.1, .08, .07))
        box(x, D - .055, z + .04, w - .08, .01, h - .08, cols[0], bevel=0)
        box(x, D - .062, z + .04, w - .08, .01, h * .35, cols[1], bevel=0)


def door(x, side=0, y=0, col=(.42, .28, .18)):
    if side:
        box(side * (W / 2 - .02), y, 0, .05, 1.02, 2.12, (.8, .78, .74))
        box(side * (W / 2 - .045), y, 0, .05, .9, 2.05, col)
        ball(side * (W / 2 - .1), y - .36, 1.0, .035, (.8, .65, .3))
    else:
        box(x, D - .02, 0, 1.02, .05, 2.12, (.8, .78, .74))
        box(x, D - .045, 0, .9, .05, 2.05, col)
        ball(x + .36, D - .1, 1.0, .035, (.8, .65, .3))


def plant(x, y, h=1.2):
    cyl(x, y, 0, .16, .34, (.65, .33, .20), r2=.21)
    for k in range(16):
        a, t = random.uniform(0, 6.28), random.uniform(.25, 1)
        ball(x + math.cos(a) * .26 * t, y + math.sin(a) * .26 * t, .4 + h * random.uniform(.15, .9), random.uniform(.07, .15), (.10, random.uniform(.26, .40), .12), .6)


def panels(col=(1, .93, .80), glow=6):
    for x in (-1, 1):
        for y in (1.2, 3.4):
            box(x, y, H - .04, 1.1, .5, .03, col, glow, bevel=0)


def office():
    shell((.72, .72, .70), (.20, .24, .30))
    panels()
    desk(-1.1, 1.7, 0), chair(-1.1, 1.05, (.10, .12, .16), 200, True)
    desk(1.1, 1.9, 0), chair(1.2, 1.2, (.55, .14, .10), 170, True)
    desk(-1.1, 3.6, 0), chair(-1.0, 2.95, (.10, .12, .16), 160, True)
    box(0, 2.6, 0, .06, 3.0, 1.35, (.30, .42, .55))
    shelf(1.0, D - .2, 1.7, 5, col=(.6, .6, .62))
    door(-1.2)
    picture(0, 1.55, .8, .6, ((.9, .45, .15), (.2, .25, .4)), side=1, y=3.4)
    plant(1.65, .6)


def meeting():
    shell((.60, .66, .70), (.32, .24, .17))
    box(0, 2.6, .72, 1.3, 3.0, .06, (.45, .28, .15))
    for y in (1.6, 3.6):
        box(0, y, 0, .5, .12, .72, (.2, .2, .22))
    for k in range(4):
        for s in (-1, 1):
            chair(s * 1.0, 1.4 + k * .8, (.75, .36, .10), 90 * -s + random.uniform(-14, 14), False)
    box(0, D - .04, .9, 2.4, .05, 1.35, (.95, .95, .95))
    for a, b, w, c in ((-.7, 1.9, .7, (.8, .2, .15)), (-.6, 1.65, .9, (.15, .3, .7)), (.5, 1.4, .6, (.15, .5, .3)), (-.4, 1.4, .5, (.1, .1, .1))):
        box(a, D - .07, b, w, .01, .035, c, bevel=0)
    for y in (1.6, 2.6, 3.6):
        cyl(0, y, 2.15, .24, .2, (.95, .55, .15), r2=.07)
        cyl(0, y, 2.13, .16, .02, (1, .85, .6), 14)
        cyl(0, y, 2.35, .01, .85, (.05, .05, .05))
        lamp(0, y, 2.0, 34)
    lamp(0, 1, 2.9, 40, (1, .9, .8))
    plant(-1.6, 4.5, 1.5)


def living():
    shell((.62, .38, .26), (.36, .22, .12), base=(.75, .72, .66))
    box(0, 2.4, .005, 2.8, 2.2, .02, (.60, .18, .14))
    box(0, 2.4, .012, 2.3, 1.7, .02, (.82, .66, .44))
    box(-.2, 4.1, .12, 2.2, .9, .34, (.12, .30, .34), bevel=.08), box(-.2, 4.5, .3, 2.2, .24, .62, (.12, .30, .34), bevel=.08)
    for s in (-1.35, .95):
        box(s, 4.1, .12, .24, .9, .52, (.11, .27, .31), bevel=.08)
    box(-.7, 4.2, .5, .42, .16, .40, (.92, .66, .20), turn=10, bevel=.06), box(.4, 4.2, .5, .42, .16, .40, (.85, .35, .20), turn=-12, bevel=.06)
    box(0, 2.5, .36, 1.1, .6, .05, (.35, .20, .11)), box(-.45, 2.5, 0, .06, .5, .36, (.3, .17, .1)), box(.45, 2.5, 0, .06, .5, .36, (.3, .17, .1))
    cyl(.2, 2.5, .41, .05, .10, (.9, .9, .92)), box(-.2, 2.5, .41, .3, .2, .03, (.2, .4, .6), turn=20)
    cyl(1.55, 4.3, 0, .14, .03, (.1, .1, .1)), cyl(1.55, 4.3, 0, .015, 1.5, (.1, .1, .1)), cyl(1.55, 4.3, 1.42, .26, .34, (1, .82, .55), 2.2, r2=.16)
    lamp(1.5, 4.0, 1.6, 55), lamp(-1.5, 1.5, 2.6, 45), lamp(.4, 2.6, 2.7, 70)
    shelf(-1.8, 2.2, 1.5, 5, True)
    picture(-.6, 1.55, .9, .65, ((.85, .72, .45), (.25, .40, .30))), picture(.55, 1.65, .55, .7, ((.2, .35, .5), (.8, .5, .3)))
    box(1.75, 1.8, .0, .42, 1.3, .5, (.4, .25, .14)), box(1.72, 1.8, .55, .06, 1.1, .65, (.03, .03, .04), rough=.2)
    plant(-1.6, .6, 1.4)


def kitchen():
    shell((.80, .78, .66), (.52, .50, .46))
    for k in range(3):
        for j in range(5):
            if (k + j) % 2:
                box(-1.6 + j * .8, .8 + k * 1.6, .003, .78, .78, .01, (.20, .22, .26), bevel=0)
    box(0, D - .32, 0, 3.8, .6, .86, (.22, .42, .40)), box(0, D - .33, .86, 3.86, .66, .05, (.85, .83, .78))
    for k in range(6):
        box(-1.58 + k * .63, D - .64, .10, .58, .02, .70, (.25, .47, .45)), box(-1.35 + k * .63, D - .67, .66, .12, .02, .02, (.8, .7, .4))
        if k != 3:
            box(-1.58 + k * .63, D - .18, 1.55, .60, .34, .75, (.25, .47, .45))
    box(.32, D - .25, 1.75, .62, .45, .35, (.75, .76, .78)), box(.32, D - .35, .91, .56, .5, .02, (.05, .05, .06))
    cyl(.2, D - .38, .93, .12, .16, (.8, .2, .12))
    box(1.62, 3.3, 0, .7, .75, 1.95, (.86, .87, .88), rough=.3), box(1.25, 3.05, 1.0, .03, .03, .6, (.5, .5, .5))
    cyl(-.5, 2.2, .72, .62, .04, (.70, .52, .32), n=32), cyl(-.5, 2.2, 0, .05, .72, (.3, .3, .3))
    chair(-1.2, 2.3, (.90, .75, .25), 80), chair(.25, 2.2, (.90, .75, .25), -95), chair(-.5, 1.4, (.90, .75, .25), 175)
    cyl(-.5, 2.2, .76, .14, .06, (.85, .4, .15), r2=.2)
    cyl(-.5, 2.2, 1.95, .28, .22, (.8, .2, .12), r2=.06), cyl(-.5, 2.2, 1.93, .2, .02, (1, .85, .6), 14), cyl(-.5, 2.2, 2.15, .01, 1.05, (.05, .05, .05))
    lamp(-.5, 2.2, 1.8, 90), lamp(.8, 3.6, 2.9, 90, (1, .88, .72)), lamp(-.6, 1.0, 2.8, 40)


def bedroom():
    shell((.38, .44, .56), (.42, .30, .20), base=(.8, .8, .8))
    box(.3, 3.7, .15, 1.8, 2.1, .3, (.35, .22, .13)), box(.3, 3.65, .42, 1.75, 2.0, .22, (.92, .90, .86), bevel=.08), box(.3, 3.25, .56, 1.84, 1.35, .14, (.78, .30, .24), bevel=.06)
    box(.3, 4.85, .2, 2.0, .1, 1.05, (.35, .22, .13))
    for s in (-.12, .75):
        box(s, 4.5, .62, .68, .4, .16, (.95, .94, .92), bevel=.07)
    for s in (-1.0, 1.55):
        box(s, 4.6, 0, .45, .42, .5, (.38, .24, .14)), cyl(s, 4.6, .5, .06, .22, (.8, .75, .6)), cyl(s, 4.6, .7, .17, .22, (1, .80, .52), 2.6, r2=.11), lamp(s, 4.3, .95, 26)
    box(-1.62, 2.5, 0, .6, 1.5, 2.2, (.55, .40, .26)), box(-1.31, 2.5, .05, .02, .02, 2.1, (.2, .13, .08))
    picture(.3, 1.6, 1.3, .7, ((.9, .82, .68), (.25, .42, .55)))
    box(0, 1.6, .005, 2.2, 1.4, .02, (.85, .83, .78)), box(1.3, .9, 0, .6, .6, .42, (.7, .5, .2), bevel=.1)
    lamp(0, 1.8, 2.8, 70)


def stairs():
    shell((.68, .66, .60), (.40, .40, .40))
    for k in range(9):
        box(1.0, 1.0 + k * .36, k * .18, 1.7, .37, .18, (.55, .54, .52), bevel=.01)
        cyl(.18, 1.0 + k * .36, .18 + k * .18, .015, .9, (.75, .18, .10))
    for k in range(18):
        ball(.18, 1.0 + k * .18, 1.08 + k * .09, .035, (.75, .18, .10))
    box(1.0, 4.6, 1.62, 1.7, .8, .16, (.55, .54, .52))
    door(-1.0, col=(.70, .16, .10)), box(-1.0, D - .1, 2.25, .55, .06, .22, (.15, .9, .35), 2.5)
    cyl(-1.75, 3.3, .7, .09, .5, (.8, .1, .08)), box(-1.94, 3.3, 1.6, .02, .5, .7, (.9, .85, .3))
    for y in (1.2, 3.6):
        box(-.6, y, H - .06, .16, 1.2, .05, (.92, .97, 1), 7, bevel=0)
    lamp(-.6, 2.4, 2.8, 90, (.9, .95, 1))


def drifted():
    """The avalanche came in here: snow over everything, one lamp still on."""
    shell((.58, .56, .54), (.35, .33, .30))
    random.seed(8)
    for k in range(60):
        t = random.random() ** 1.3
        ball(random.uniform(-2, 2), t * 4.6, .1, random.uniform(.5, .95) * (1.25 - t), (.90, .94, 1.0), 1.0 - .45 * t)
    desk(-.7, 3.5, 24), chair(1.0, 4.0, (.10, .12, .16), 40, True), shelf(1.0, D - .2, 1.6, 5, col=(.5, .5, .52))
    box(1.2, 2.2, .7, 1.4, .06, 1.0, (.30, .42, .55), turn=30)
    door(-1.2)
    box(-1, 3.2, H - .05, 1.1, .5, .03, (1, .93, .8), 6, bevel=0), box(.9, 2.2, H - .5, 1.1, .5, .03, (.9, .9, .9), turn=12, bevel=0)
    lamp(-1, 3.2, 2.8, 50, (1, .85, .65))


def studio():
    shell((.82, .74, .58), (.45, .32, .20))
    for s in (-1.3, .1, 1.35):
        cyl(s, D - .5, 0, .24, .02, (.2, .2, .2))
    box(-1.0, 4.4, 0, .04, .04, 1.7, (.5, .33, .18), turn=10), box(-.5, 4.4, 0, .04, .04, 1.7, (.5, .33, .18)), box(-.75, 4.3, .8, .95, .05, .85, (.93, .92, .88)), box(-.8, 4.26, .95, .55, .01, .35, (.85, .32, .16), bevel=0), box(-.6, 4.25, 1.2, .4, .01, .25, (.15, .35, .6), bevel=0)
    box(1.1, 3.6, .8, 1.5, .8, .06, (.55, .38, .22)), box(.5, 3.6, 0, .08, .7, .8, (.45, .3, .17)), box(1.7, 3.6, 0, .08, .7, .8, (.45, .3, .17))
    for k in range(9):
        cyl(.55 + k * .13, 3.5 + .1 * (k % 3), .86, .045, random.uniform(.08, .2), random.choice(((.8, .2, .1), (.1, .4, .7), (.9, .7, .15), (.2, .55, .3))))
    chair(1.0, 2.8, (.85, .82, .75), 170)
    shelf(-1.8, 2.0, 1.5, 4, True), plant(1.6, 1.0, 1.7), plant(-1.55, 3.4, 1.0), plant(1.7, D - .5, 1.5)
    picture(0, 1.5, .7, .9, ((.95, .6, .2), (.6, .15, .2)), side=1, y=2.4), picture(.4, 1.6, .6, .8, ((.2, .5, .5), (.9, .8, .5))), picture(1.2, 1.7, .5, .6, ((.9, .85, .8), (.2, .2, .3)))
    for a in np.linspace(-1.8, 1.8, 12):
        z = 2.75 + .1 * a * a
        ball(a, 3.0, z - .3, .05, (1, .8, .5)), box(a, 3.0, z - .36, .05, .05, .05, (1, .75, .4), 22)
    lamp(0, 2.9, 2.5, 100), lamp(0, 1.2, 2.7, 60)


ROOMS = (office, living, kitchen, meeting, bedroom, stairs, drifted, studio)
if "--join" not in sys.argv:
    for k, f in enumerate(ROOMS):
        random.seed(k + 3)
        s = start()
        try:
            pr = bpy.context.preferences.addons["cycles"].preferences
            pr.compute_device_type = "OPTIX"
            pr.get_devices()
            for d in pr.devices:
                d.use = d.type == "OPTIX"
            s.cycles.device = "GPU"
        except Exception:
            pass
        MATS.clear()
        f()
        if f in (office,):
            lamp(-.8, 1.6, 2.6, 60, (1, .92, .82)), lamp(.8, 3.2, 2.6, 60, (1, .92, .82))
        s.render.filepath = str(TMP / f"{k}.png")
        bpy.ops.render.render(write_still=True)
