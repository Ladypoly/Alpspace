"""What was sculpted for the long way down from the teeth to the village: the plaited nest and its broken shells, the frozen flames of the last breath with the hunters in them, the serpent on the wall, the shell in the wood, the young dragon.
Called by dragon_bones.py; the same solids, the same marks of time. Names that begin with loose_ are not bones: dragon_long.py sets them up as crystal."""
import math
import numpy as np
import dragon_bones as DB
from dragon_bones import Bone, unit, G, ground, centre, SR, vc, head
DK = {d["id"]: d for d in SR.DECKS}
on = lambda d, z, q=0.0, up=0.0: np.array([centre(z) + float(d["u"](z)) + q * d["w"], float(d["y"](z)) + up, z])  # on a deck: q -1 to 1 across it


def cup(b, c, R, open_, seed, thick=.10, wide=.55, long=1.12):
    """What is left of an egg: a shell with a torn rim. open_: the way its mouth looks; wide: how much is gone."""
    q, o, c = np.random.default_rng(seed), unit(open_), np.asarray(c, float)
    s = unit(np.cross(o, (.2, 1, .1)))
    n = np.cross(o, s)
    e = o * R * (long - 1)
    b.rod(c - e, c + e, R, R, R * .97, R * .97, s, .05)
    b.rod(c - e * .9, c + e, R * (1 - thick), R * (1 - thick), R * (.97 - thick), R * (.97 - thick), s, .05, op=-1)
    b.rod(c + o * R * (1.75 - wide), c + o * R * 3, R * 1.3, R * 1.3, R * 1.3, R * 1.3, s, .05, op=-1, cap=.5)
    for k in range(9):  # bites out of the rim
        a = k * 2 * math.pi / 9 + q.uniform(-.25, .25)
        p = c + (s * math.cos(a) + n * math.sin(a)) * R * .97 + o * R * (.80 - wide + q.uniform(-.15, .22))
        r = R * q.uniform(.16, .36)
        b.rod(p, p + o * R * .5, r, r * q.uniform(.6, 1.2), r * 1.3, r, s, .04, op=-1)


def tongues(b, z0, z1, u, low, high, seed, step=5.4, lean=1.0, thick=1.0):
    """A sheet of fire that froze as it stood: tongues that grow out of one foot and all blow down the hill."""
    q = np.random.default_rng(seed)
    n = max(2, int((z1 - z0) / 6))
    zz = np.linspace(z0, z1, n + 1)
    b.curve([G(z, u + .5 * math.sin(z * .21 + seed), .1) for z in zz], np.full(n + 1, .85 * thick) * np.r_[.4, np.ones(n - 1), .5], np.full(n + 1, 1.5), (1, 0, 0), .8, n * 2)
    z = z0 + 1
    while z < z1 - 1:
        h = q.uniform(low, high) * (.75 + .35 * math.sin(z * .13 + seed))
        w, f = q.uniform(-.9, .9), h * q.uniform(.62, 1.0) * lean
        P = [G(z, u, -.4), G(z + f * .16, u + w * .4, h * .30), G(z + f * .48, u - w * .5, h * .62), G(z + f * .80, u + w * .7, h * .86), G(z + f * 1.12, u + w * 1.3, h * 1.0)]
        for k in range(1, 5):  # measured from its own foot, not from the snow it leans over
            P[k][1] = P[0][1] + .4 + (P[k][1] - ground(P[k][0], P[k][2])) - .22 * (P[k][2] - P[0][2])
        r = h * .13 * thick
        b.curve(P, [r * 1.0, r * .80, r * .62, r * .36, .05], [r * 2.6, r * 2.0, r * 1.5, r * .8, .05], (1, 0, 0), .7, 9)
        if q.random() < .6:  # a small one splits off
            a = P[2]
            b.curve([a, a + [w * .8, h * .16, f * .10], a + [w * 1.6, h * .24, f * .34]], [r * .5, r * .34, .04], [r * 1.1, r * .6, .04], (1, 0, 0), .4, 4)
        z += step * q.uniform(.75, 1.3)


def man(b, o, yaw, pose, k=1.15):
    """A hunter as the breath caught him: a hood, a cloak blown forward, one arm out."""
    a = math.radians(yaw)
    f, s, u = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)]), np.array([0, 1.0, 0])
    P = lambda x, y, z: np.asarray(o, float) + (s * x + u * y + f * z) * k
    d = pose  # how far he leans forward
    b.curve([P(0, .85, -.1), P(0, 1.25, .1 * d), P(0, 1.55, .25 * d)], [.24, .30, .20], [.18, .22, .16], s, .12, 4)
    b.curve([P(0, 1.60, .28 * d), P(0, 1.86, .36 * d + .04)], [.15, .15], [.17, .17], s, .08, 2)
    b.curve([P(.0, 1.62, .1 * d), P(.05, 1.2, -.28), P(.1, .7, -.25 + .5 * d), P(.0, .30, .35 * d)], [.24, .42, .50, .34], [.12, .14, .12, .06], s, .15, 6)
    for q, z in ((-1, .75), (1, -.70)):
        b.curve([P(q * .14, .9, 0), P(q * .17, .50, z * .45 + .12), P(q * .16, .02, z * .9)], [.15, .12, .09], None, s, .08, 4)
        b.rod(P(q * .16, .02, z * .9), P(q * .16, .0, z * .9 + .24), .09, .07, .08, .05, s, .04)
    b.curve([P(.28, 1.48, .2 * d), P(.42, 1.42, .55 * d), P(.38, 1.60, .95 * d)], [.10, .085, .06], None, u, .08, 4)
    b.curve([P(-.28, 1.45, .15 * d), P(-.46, 1.12, .05), P(-.40, .92, .38)], [.10, .085, .06], None, u, .08, 4)


def more():
    B = []
    # ---- the nest: trunks as thick as houses, plaited by something with claws; they have long turned to stone
    d = DK["rim"]
    cuts = np.linspace(1586, 1878, 6)
    for i, (a, e) in enumerate(zip(cuts[:-1], cuts[1:])):
        zz = np.linspace(a - 5, e + 5, 9)
        for j in range(3):
            b = Bone(f"nest_rope_{i}{j}", cell=.30, g=.9, tris=330, far=.16, group="Nest")
            t = zz / 21 + j * 2.094
            r = np.interp(zz, [1584, 1620, 1840, 1880], [1.0, 1.9, 1.8, 1.0])
            b.curve([on(d, z, .82 * math.cos(q), -1.25 - r_ + .55 * math.sin(q)) for z, q, r_ in zip(zz, t, r)], r, None, (1, 0, 0), .5, 12)
            B.append(b)
        for q in (-1, 1):
            b = Bone(f"nest_edge_{i}{q}", cell=.26, g=.6, tris=230, far=.16, group="Nest")
            b.curve([on(d, z, q * (1.09 + .03 * math.sin(z * .19 + q)), .1 + .3 * math.sin(z * .11 + q * 2)) for z in zz], np.interp(zz, [1584, 1600, 1860, 1882], [.6, .95, .9, .5]), None, (1, 0, 0), .4, 11)
            B.append(b)
    rnd = np.random.default_rng(12)
    for k, z in enumerate(np.arange(1626, 1846, 27.0)):
        b = Bone(f"nest_prop_{k}", cell=.30, g=.8, tris=460, far=.16, group="Nest")
        for q, run in ((-1, -14), (1, 12)):
            f = z + rnd.uniform(-10, 10)
            foot = G(f, float(d["u"](z)) + run + rnd.uniform(-2, 2), -2.0)
            top = on(d, z, q * .55, -2.6)
            b.curve([top + (top - foot) * .12, (top + foot) / 2 + [0, 1.2, 0], foot], [1.1, 1.2, 1.5], None, (0, 0, 1), .6, 6)
        B.append(b)
    for s in (-1, 1):  # the wall of the nest: trunks on both banks, in and out of each other
        for k, z in enumerate(np.arange(1478, 1916, 31.0)):
            z0, L, u0 = z + rnd.uniform(-6, 6), rnd.uniform(44, 66), rnd.uniform(64, 72)
            up, r = rnd.uniform(5, 11), rnd.uniform(1.5, 2.4)
            w = (1 if k % 2 else -1) * rnd.uniform(5, 10)
            b = Bone(f"nest_{'l' if s < 0 else 'r'}{k:02d}", cell=.34, g=1.0, worn=1.2, tris=400, far=.16, group="Nest")
            P = [G(z0 - L / 2, s * (u0 + w), rnd.uniform(-1, 3)), G(z0 - L * .15, s * (u0 + 3), up * .8), G(z0 + L * .2, s * (u0 + 5), up), G(z0 + L / 2, s * (u0 - w * .6 + 4), up * rnd.uniform(.4, 1.3))]
            b.curve(P, [r * .9, r, r * .8, r * .42], None, (0, 1, 0), .5, 12)
            t = unit(P[3] - P[2])
            b.rod(P[2], P[2] + t * 6 + [s * 2.5, 5.5, 0], r * .45, r * .45, .1, .1, (0, 0, 1), .5)  # a snapped branch
            B.append(b)
    # the great shell riders go through: whoever hatched here is long gone
    b = Bone("shell_great", cell=.30, g=.5, worn=.6, tris=2600, far=.22, group="Shell")
    a, e = G(1713, .5, 4.6), G(1745, 1.5, 4.6)
    b.rod(a, e, 14.6, 14.2, 13.4, 13.0, (1, 0, 0), .05)
    b.rod(a, e, 13.5, 13.1, 12.3, 11.9, (1, 0, 0), .05, op=-1)
    t = unit(e - a)
    b.rod(a - t * 15, a - t * 8.0, 14, 14, 13.4, 13.4, (1, 0, 0), .05, op=-1, cap=.3)
    b.rod(e + t * 7.0, e + t * 15, 12.6, 12.6, 14, 14, (1, 0, 0), .05, op=-1, cap=.3)
    for c, r0, f in ((a - t * 7.6, 12.6, -1), (e + t * 6.8, 11.6, 1)):
        for k in range(13):
            w = k * 2 * math.pi / 13 + rnd.uniform(-.2, .2)
            p, r = c + np.array([math.cos(w), 0, 0]) * r0 + np.cross(t, (1, 0, 0)) * -math.sin(w) * r0, rnd.uniform(1.2, 3.4)
            b.rod(p, p - t * f * rnd.uniform(1.0, 5.5), r, r, r * .2, r * .2, (0, 1, 0), .05, op=-1)
    for z, u, up, r in ((1744, -13.0, 8.0, 5.6), (1737, -11.5, 11.5, 3.4), (1718, 9.5, 14.5, 3.6), (1724, 6.0, 17.5, 2.6)):  # holes: the evening sun comes in from the left
        p = G(z, u, up)
        b.rod(p - [2, 0, 1], p + [2, 0, 1], r, r, r * .7, r * .8, (0, 1, 0), .05, op=-1)
    B.append(b)
    for k, (z, u, R, o, wide) in enumerate(((1588, -21, 7.6, (.5, .75, -.8), .55), (1641, 23, 6.6, (-.6, .8, -.5), .62), (1672, 70, 9.0, (-1, .55, -.4), .5), (1792, -18, 5.4, (.4, .9, -.6), .7), (1815, 66, 7.4, (-.8, .6, -.6), .55), (1532, 62, 6.6, (-.6, .7, -.8), .6), (1892, -66, 8.4, (.9, .5, -.5), .5))):
        b = Bone(f"shell_{k}", cell=.20, g=.35, worn=.5, tris=520, far=.2, group="Shell")
        cup(b, G(z, u, R * .42), R, o, 40 + k, wide=wide)
        B.append(b)
    b = Bone("nest_hollow", cell=.16, g=.35, tris=760, far=.2, group="Nest")  # the last place: twigs plaited round nothing
    for j in range(3):
        w = np.linspace(0, 2 * math.pi, 15) + j * .7
        b.curve([G(1856 + math.cos(q) * (5.6 + .5 * math.sin(3 * q + j * 2)), -16.5 + math.sin(q) * (5.0 + .5 * math.cos(3 * q + j * 2)), .25 + .35 * math.sin(4 * q + j * 2.1)) for q in w], np.full(15, .50), None, (0, 1, 0), .25, 26)
    B.append(b)
    # ---- her last breath
    for s in (-1, 1):
        for k, (a, e) in enumerate(((2584, 2646), (2682, 2738), (2774, 2830), (2866, 2932))):
            b = Bone(f"loose_glass_{'l' if s < 0 else 'r'}{k}", cell=.22, g=.5, worn=0, tris=1300, group="Loose", far=.2)
            tongues(b, a + 2 * s, e + 2 * s, s * 13.5, 4.5, 8.5, 60 + k * 7 + s)
            B.append(b)
    for k, (z, u, h) in enumerate(((2556, 47, 12), (2604, -48, 14), (2700, 48, 15), (2766, -47, 12), (2850, 49, 13), (2900, -49, 15), (2968, 47, 11), (2990, -46, 9))):
        b = Bone(f"loose_blaze_{k}", cell=.30, g=.6, worn=0, tris=720, group="Loose", far=.2)
        tongues(b, z - 11, z + 13, u, h * .55, h, 90 + k, 5.6, .8, 1.05)
        B.append(b)
    for k, (z, u) in enumerate(((2664, -27.5), (2752, 0), (2842, 27.5))):  # a lick on both sides of the edge riders jump from
        b = Bone(f"loose_lick_{k}", cell=.18, g=.4, worn=0, tris=420, group="Loose", far=.2)
        for q in (-1, 1):
            b.curve([G(z - 24, u + q * 8.0, -.5), G(z - 12, u + q * 8.9, .1), G(z - 3, u + q * 8.6, .8), G(z + 1, u + q * 8.9, 2.2), G(z + 5.5, u + q * 9.6, 5.0)], [.5, .8, .8, .55, .05], [.4, .6, .7, .6, .05], (1, 0, 0), .4, 12)
        B.append(b)
    for k, (z, u, yaw, lean) in enumerate(((2581.4, -13.8, 8, .9), (2585.5, 13.1, -14, 1.1), (2678.6, 11.9, 20, .8), (2680.4, -15.5, -8, 1.0), (2771.8, 14.6, 10, 1.1), (2771.0, -11.9, -25, .8), (2862.6, -13.2, 12, 1.0), (2866.2, 12.0, -10, .9))):
        b = Bone(f"loose_man_{k}", cell=.055, g=.05, worn=0, tris=420, group="Loose", far=.2)
        man(b, G(z, u, .05), yaw, lean)
        B.append(b)
    # ---- the serpent on the wall: its head lies on the left bank and looks up the hill, its tail winds up at the other end
    b = Bone("serpent_head", cell=.30, g=.45, worn=.5, tris=2600, far=.18, group="Serpent")
    o = G(3089, -55, 7.2)
    b.curve([on(DK["serpent"], 3142, -1.5, -1.0), G(3126, -49, 3.6), G(3108, -54, 4.8), o + [0, -.4, 3.0]], [3.3, 3.7, 3.6, 3.3], [2.9, 3.3, 3.3, 3.1], (1, 0, 0), .8, 12)
    for z, u, up in ((3130, -47.6, 7.0), (3122, -50.4, 7.6), (3114, -52.6, 8.2), (3106, -54.2, 8.8), (3098, -54.8, 9.6)):
        b.rod(G(z, u, up - 1.6), G(z + 3.5, u - .3, up + 2.6), .35, 1.6, .08, .15, (1, 0, 0), .4)
    head(b, o, (.34, -.22, -.92), 3.5)
    B.append(b)
    b = Bone("serpent_tail", cell=.26, g=.45, worn=.5, tris=900, far=.18, group="Serpent")
    e = on(DK["serpent"], 3552, 1.45, -1.0)
    b.curve([on(DK["serpent"], 3528, 1.4, -1.6), e, e + [7, 1.0, 9], e + [14, 6.0, 8], e + [15.5, 12.0, 1], e + [10.5, 14.5, -4], e + [7.5, 12.0, -3]], [2.6, 2.4, 2.0, 1.6, 1.15, .75, .15], None, (0, 1, 0), .5, 22)
    B.append(b)
    # ---- the wood: two halves of a shell with the light still in them
    for k, (z, u, o_) in enumerate(((3757, -13.5, (.75, .55, -.65)), (3766, -17.0, (.55, .85, .10)))):
        b = Bone(f"loose_shell_{k}", cell=.10, g=.12, worn=.2, tris=620, group="Loose", far=.25)
        cup(b, G(z, u, 1.1), 2.7, o_, 70 + k, .09, .72, 1.15)
        B.append(b)
    # ---- the little one, asleep no longer: it sits on the crossbeam of the gate. Feet at 0, looks along -z
    b = Bone("loose_young", cell=.10, g=.10, worn=.1, tris=1900, group="Loose", far=.22)
    b.curve([(.9, -3.6, 1.0), (1.3, -2.2, 2.2), (.7, -.6, 2.7), (.1, .6, 2.0), (0, 1.5, 1.0), (0, 2.3, .1), (0, 3.3, -.5), (-.15, 4.4, -.5), (-.2, 5.1, -1.2)], [.05, .22, .42, .70, .95, .92, .60, .44, .46], [.05, .22, .42, .72, 1.05, 1.0, .62, .46, .46], (1, 0, 0), .4, 24)
    head(b, (-.2, 5.25, -1.5), (-.25, -.30, -.92), .56)
    for q in (-1, 1):
        b.curve([(q * .75, 1.5, 1.2), (q * 1.25, 1.0, .5), (q * 1.05, .25, .9), (q * 1.05, .10, .2)], [.62, .48, .28, .22], None, (1, 0, 0), .25, 6)
        b.curve([(q * .62, 2.3, -.2), (q * .85, 1.4, -.75), (q * .75, .15, -.75), (q * .75, .06, -1.15)], [.36, .27, .19, .16], None, (1, 0, 0), .2, 6)
        b.curve([(q * .65, 3.0, .5), (q * 1.55, 4.4, 1.5), (q * 1.75, 4.9, 1.1)], [.30, .22, .12], None, (1, 0, 0), .15, 5)  # wings, half folded
        for j, (y, z) in enumerate(((1.0, 3.6), (1.9, 3.9), (2.9, 3.7))):
            b.curve([(q * 1.7, 4.8, 1.2), (q * (1.95 - .1 * j), (4.6 + y) / 2 + .5, (1.2 + z) / 2 + .5), (q * (1.35 - .1 * j), y, z)], [.13, .55, .05], [.12, .06, .04], (0, .5, .8), .3, 6)
    for j in range(9):
        y, z = np.interp(j, [0, 2, 5, 8], [4.5, 3.4, 1.9, .3]), np.interp(j, [0, 2, 5, 8], [.0, .2, 1.95, 3.1])
        b.rod((0, y, z), (0, y + .28, z + .42), .05, .22, .02, .04, (1, 0, 0), .1)
    B.append(b)
    return B
