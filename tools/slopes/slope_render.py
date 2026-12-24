"""Pictures of the slope drafts from a rider's eye, 1.6 m over the snow, as close to the finished look as a draft can be: the Village Run's rocks and firs, own landmarks, snow with ridges and tracks.

  blender -b --factory-startup --python-exit-code 1 --python tools/slopes/slope_render.py -- <slope id> [shot number ...] [--quick] [--cams file.json folder]

The mountain is built once, then every camera looks at it. Pictures go to output/slopes/shots/<id>_<n>.png, or into the folder given with --cams.
Also writes output/slopes/<id>.cost.json: triangles of rocks, trees and props in every 100 m piece, near and far version.
"""
import importlib
import json
import math
import sys
import time
from pathlib import Path

import bpy
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
sys.dont_write_bytecode = True
import slope_kit as K  # noqa: E402
from slope_kit import Heap, Rocks, cards, count, firs, grid_mesh, mesh, plain, skin  # noqa: E402
from slopelib import EYE, mask, noise, on_way, smooth  # noqa: E402
import arch_build as arches  # noqa: E402  the Village Run's arches, only used
from meshkit import Geo  # noqa: E402

OUT = HERE.parents[1] / "output" / "slopes"
FOV = 75  # degrees across the picture

# label, route, z of the eye, how far ahead it looks, metres added to the eye (in the air), metres to the side
SHOTS = dict(
    lantern_woods=[("Lantern Fork: three ways, 60 m before they part", "lantern", 170, 80, 0, 0), ("The fallen giant: through it, over it, or left past it", "fox", 602, 60, 0, 0),
                   ("Inside the hollow trunk", "fox", 690, 60, 0, 0), ("Off the Comet Jump, over the last glade", "fox", 1524, 130, 7, 0)],
    ember_bowl=[("Dropping into the crater: the three breaches ahead", "tooth", 93, 190, 0, 0), ("Three breaches, 45 m before they part", "tooth", 277, 100, 0, 0),
                ("Down the lava river", "tooth", 838, 100, 0, 0), ("Over the Geyser Gap", "tooth", 1728, 140, 7, 0)],
    blue_hollow=[("The Cracks: left slot, plateau, right slot", "bridge", 262, 70, 0, 0), ("Inside the Blue Hall: river floor and high ledge", "river", 676, 80, 0, 0),
                 ("Whale's Throat: tunnel, ice rib, gallery", "bridge", 1262, 90, 0, 0), ("Out of the last cave into the sun", "bridge", 1900, 90, 0, 0)],
    the_spillway=[("Dam crest ahead: chute, face or pipe", "face", 408, 80, 0, 0), ("Down the face", "face", 534, 130, 0, 0), ("Switchyard: rails across the whole floor", "face", 966, 100, 0, 0),
                  ("The Gorge: low, bridge and high road", "chute", 1282, 90, 0, 0)],
    cloudbreak_ridge=[("The Blade: the edge, the sunny bench, the shade", "blade", 196, 120, 0, 0), ("The Needles: under the arch or along the ledge", "blade", 730, 100, 0, 0),
                      ("The Cornice: rim on the right, gully on the left", "blade", 1446, 90, 0, 0), ("Cloud Leap, in the air over the landing", "blade", 1900, 230, 11, 0)],
)
# sky at the horizon, sky above, its strength; sun colour, strength, height, direction (0: from behind the start, 90: from the right); exposure; haze colour, metres until it closes
LOOKS = dict(
    lantern_woods=((.62, .40, .42), (.030, .075, .24), .85, (.50, .66, 1.0), 1.5, 32, 60, .55, (.20, .25, .42), 620),
    ember_bowl=((.20, .07, .06), (.010, .022, .065), 1.0, (.55, .70, 1.0), 2.6, 38, -60, .75, (.15, .07, .085), 700),
    blue_hollow=((.42, .66, .98), (.035, .16, .62), .85, (1.0, .93, .80), 4.4, 27, 75, -.42, (.52, .70, .93), 1100),
    the_spillway=((1.0, .46, .20), (.09, .24, .46), .85, (1.0, .70, .44), 5.2, 17, 132, -.32, (.74, .50, .46), 1050),
    cloudbreak_ridge=((1.0, .60, .48), (.07, .22, .56), .75, (1.0, .66, .42), 5.4, 13, -98, -.32, (.86, .62, .60), 1500),
)
STONE = dict(lantern_woods=(.20, .19, .20), ember_bowl=(.050, .045, .050), blue_hollow=(.22, .52, .68), the_spillway=(.15, .115, .105), cloudbreak_ridge=(.25, .22, .23))
TINT = dict(lantern_woods=(.8, .85, 1.0), ember_bowl=(.30, .27, .30), blue_hollow=(1, 1, 1), the_spillway=(1.15, .85, .70), cloudbreak_ridge=(1.0, .86, .80))
SIGNS = ((1.0, .62, .02), (.02, .55, 1.0), (1.0, .16, .06))  # the three routes: yellow disc, blue diamond, red square, so shape alone tells them apart


class World:
    """What stands on one slope."""

    def __init__(self, s, sid):
        self.s, self.sid, self.rng = s, sid, np.random.default_rng(11)
        self.heaps, self.mats, self.taken = {}, {}, []
        G = s.grid()
        self.G = G
        self.ways = {w: s.way(w) for w in s.WAYS}

    def y(self, x, z):
        return float(self.s.terrain(x, z))

    def at(self, z, u, up=0.0):
        x = float(self.s.centre(z)) + u
        return np.array([x, self.y(x, z) + up, z])

    def heap(self, name, material=None):
        if name not in self.heaps:
            self.heaps[name] = Heap()
            self.mats[name] = material or name
        return self.heaps[name]

    def lamp(self, at, col, watt, r=.4, reach=None):
        d = bpy.data.lights.new("lamp", "POINT")
        d.color, d.energy, d.shadow_soft_size = col, watt, r
        o = bpy.data.objects.new("lamp", d)
        o.location = (at[0], at[2], at[1])
        bpy.context.collection.objects.link(o)

    def off_line(self, z, u):
        """Metres from the nearest ridden line, minus the width a road or a landing needs."""
        z, u = np.asarray(z, float), np.asarray(u, float)
        d = np.min([np.abs(u - w(z)) for w in self.ways.values()], 0) - 7.0
        for r in self.s.roads:
            on = (z > r["z0"]) & (z < r["z1"])
            d = np.where(on, np.minimum(d, np.abs(u - r["u"](z)) - r["w"] - 1.0), d)
        for st in self.s.STEPS:  # nobody lands on a rock
            if "road" not in st:
                on = (z > st["z"] - 45) & (z < st["z"] + 175) & (u > st["a"] - 6) & (u < st["b"] + 6)
                d = np.where(on, -1.0, d)
        for c in self.s.CEILINGS:
            on = (z > c["z0"] - 14) & (z < c["z1"] + 20)
            d = np.where(on, np.minimum(d, np.abs(u - c["u"](z)) - c["w"] - 9), d)
        return d

    # ---- the snow ----------------------------------------------------------
    def ground(self):
        s, sid, G = self.s, self.sid, self.G
        X, Y, Z, U = (G[k] for k in ("X", "snow", "Z", "U"))
        col = np.unique(np.concatenate([np.arange(0, 85, 3), np.arange(85, 296), np.arange(296, 381, 3), [380]]))
        X, Y, Z, U = X[:, col], Y[:, col], Z[:, col], U[:, col]
        ny = 1 / np.sqrt(1 + np.gradient(Y, Z[:, 0], axis=0) ** 2 + np.gradient(Y, U[0], axis=1) ** 2)
        blur = lambda q: sum(np.roll(np.roll(q, a, 0), b, 1) * (3 - abs(a)) * (3 - abs(b)) for a in range(-2, 3) for b in range(-2, 3)) / 81
        k = np.clip((.62 - blur(ny)) / .14, 0, 1)  # steep edges that cross the grid would show teeth; the finished mesh follows them instead
        for st in s.STEPS:
            k[(Z > st["z"] - 9) & (Z < st["z"] + 9) & (U > st["a"] - 30) & (U < st["b"] + 30)] = 0
        Y = Y + (blur(blur(Y)) - Y) * k
        soft = sum(np.roll(np.roll(ny, a, 0), b, 1) for a in (-1, 0, 1) for b in (-1, 0, 1)) / 9
        grain = noise(X, Z, 7, 3) * .5 + noise(X, Z, 23, 5) * .5
        rock = smooth(0, 1, np.clip((.62 + .07 * grain - soft) / .10, 0, 1))[..., None]
        base = dict(ember_bowl=(.80, .80, .86), cloudbreak_ridge=(.86, .85, .87)).get(sid, (.83, .85, .89))
        C = np.array(base) * (1 + .045 * grain[..., None]) * (1 - rock) + np.array(STONE[sid]) * (1 + .4 * noise(X, Y, 3.1, 8)[..., None]) * rock
        near, lane, sway = np.full(X.shape, 1e9), np.zeros(X.shape), np.zeros(X.shape)
        for w in self.ways.values():  # the nearest routes share one lane, so the ribs never break off where two of them meet
            d = U - w(Z)
            near = np.minimum(near, np.abs(d))
            k = np.exp(-np.minimum(d * d / 60, 60)) + 1e-30
            lane, sway = lane + k * d, sway + k
        lane = lane / sway
        groom = np.clip((6.2 - near) / 2.0, 0, 1) * (1 - rock[..., 0])
        ice = np.clip(G["ice"][:, col], 0, 1)[..., None]
        C = C * (1 - ice) + np.array([.24, .52, .60]) * ice
        C = C * (1 - .07 * smooth(5.0, 7.5, near) * (1 - smooth(7.5, 12, near)))[..., None]  # a soft edge along the groomed way
        glow = np.zeros_like(C)
        if sid == "ember_bowl":  # soot near the crater, and cracks that glow at the foot of its walls
            w = np.abs(U) - s.floor_w(Z)
            free = smooth(2, 9, self.off_line(Z, U))
            ash = free * smooth(4, 20, w) * mask(Z, 150, 1300, 40) * (.35 + .4 * grain)
            C = C * (1 - np.clip(ash, 0, .6))[..., None]
            crack = np.exp(-((w - 4 - 3 * noise(Z, U * 0, 31, 9)) / 1.3) ** 2) * mask(Z, 150, 330, 10)
            crack = np.maximum(crack, .9 * np.exp(-((w - 6 - 4 * noise(Z, U * 0, 27, 19)) / 1.1) ** 2) * mask(Z, 1310, 2000, 30) * (noise(Z, U * 0, 55, 23) > .05))
            crack = np.clip(free * crack * (1.1 + .6 * noise(X, Z, 5, 2)), 0, 1)[..., None]
            glow = np.array([1.0, .16, .015]) * crack ** 1.4
            C = C * (1 - crack) + .02 * crack
        self.snow = K.snow("snow", glow=sid == "ember_bowl")
        grid_mesh("ground", np.stack([X, Y, Z], -1), self.snow, True, col=C, lane=lane, groom=groom, glow=glow if sid == "ember_bowl" else None)
        self.steep = [q for q in zip(X[rock[..., 0] > .85], Z[rock[..., 0] > .85], U[rock[..., 0] > .85]) if abs(q[2]) < 125]
        # the mountain beside and behind the modelled strip: the one light mesh a headset draws past 420 m
        zz = np.arange(s.Z0 - 240, s.Z1 + 3200, 40.0)
        side = plain("beside", (.7, .73, .8), .9)
        at = K._attr(side.node_tree.nodes, "col")
        side.node_tree.links.new(at.outputs["Color"], side.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
        for sgn in (-1, 1):
            uu = sgn * np.concatenate([[188], np.geomspace(215, 3200, 34)])
            UU, ZZ = np.meshgrid(uu, zz)
            zc = np.clip(ZZ, s.Z0, s.Z1)
            XX = s.centre(zc) + UU
            edge = np.interp(zc[:, 0], G["zz"], G["snow"][:, 0 if sgn < 0 else -1])[:, None]
            far = np.clip((np.abs(UU) - 190) / 900, 0, 1)
            drop = dict(cloudbreak_ridge=-560).get(sid, -20)
            ridge = 1 - np.abs(noise(XX, ZZ, 620, 31))
            y = edge + far * (drop + 420 * ridge ** 3 + 190 * noise(XX, ZZ, 310, 37) + 60 * noise(XX, ZZ, 120, 39)) + np.minimum(np.abs(UU) - 188, 60) * .25 * noise(XX, ZZ, 90, 8) - (ZZ - zc) * .1
            n1 = 1 / np.sqrt(1 + (np.gradient(y, axis=0) / 40) ** 2 + (np.gradient(y, axis=1) / np.gradient(UU, axis=1)) ** 2)
            rr = np.clip((.84 - n1 + .06 * noise(XX, ZZ, 60, 3)) / .10, 0, 1)[..., None]
            cc = np.array([.74, .77, .83]) * (1 - rr) + np.minimum(np.array(STONE[sid]) * 1.2, .5) * rr
            P = np.stack([XX, y, ZZ], -1)
            grid_mesh("beside", P[:, ::sgn], side, True, col=cc[:, ::sgn])
        zz = np.arange(s.Z1 + 38, s.Z1 + 3200, 40.0)
        UU, ZZ = np.meshgrid(np.linspace(-190, 190, 20), zz)
        edge = np.interp(UU[0], G["uu"], G["snow"][-1])
        y = edge - (ZZ - s.Z1 - 38) * .1 + np.minimum(ZZ - s.Z1 - 38, 200) * .06 * noise(UU, ZZ, 130, 5)
        grid_mesh("beyond", np.stack([float(s.centre(s.Z1)) + UU, y, ZZ], -1), plain("beyond", (.74, .77, .83), .9), True)
        # painted ranges behind everything, the picture the Village Run uses
        if sid != "lantern_woods":
            m = cards("ranges", "Ranges.png", dict(ember_bowl=(.22, .16, .20), blue_hollow=(.95, 1.0, 1.1), the_spillway=(1.0, .72, .60), cloudbreak_ridge=(1.0, .78, .74))[sid], .30, True)
            c = np.array([float(s.centre(1200)), 0, 1200.0])
            yy = float(s.base(s.FINISH)) + (0 if sid != "cloudbreak_ridge" else 120)
            V, T = [], []
            for k in range(11):
                a0, a1 = (k - 5.5) * .34, (k - 5.5) * .34 + .44
                row = k % 3
                lo, hi = 1 - (row + 1) / 3 + .005, 1 - row / 3 - .005
                p = [c + [(7000 + 60 * k) * math.sin(a), 0, (7000 + 60 * k) * math.cos(a)] for a in (a0, a1)]
                h = 7000 * .44 * .60
                V += [p[0] + [0, yy - 420, 0], p[1] + [0, yy - 420, 0], p[1] + [0, yy - 420 + h, 0], p[0] + [0, yy - 420 + h, 0]]
                T += [[0, lo], [1, lo], [1, hi], [0, hi]]
            mesh("ranges", V, np.arange(len(V)).reshape(-1, 4), m, uv=T)
        for z in np.arange(s.Z0, s.Z1, 100.0):
            count("snow", z, 4300, 900)

    # ---- marks a rider steers by -------------------------------------------
    def feather(self, foot, side, tall, m):
        """A tall flag bent by the wind."""
        x, y, z = foot
        self.heap("pole").tube([[x, y - .8, z], [x + side * .15, y + tall * .5, z], [x + side * .5, y + tall, z]], .06, 6)
        t = np.linspace(0, 1, 7)
        w = .24 * tall * np.sin(np.pi * (.14 + .86 * t)) ** .6
        L = np.stack([x + side * (.08 + .42 * t), y + tall * (.26 + .74 * t), np.full(7, z)], 1)
        P = np.stack([L, L + np.stack([side * w, -w * .12, w * .15], 1)], 1).reshape(-1, 3)
        i = np.arange(14).reshape(7, 2)
        self.heap(m).add(P, np.stack([i[:-1, 0], i[:-1, 1], i[1:, 1], i[1:, 0]], -1))
        count("props", z, 60)

    def arch(self, z, u, half, h, cell, tint, title=None, high=1.7, rise=1.1):
        """An arch of the Village Run's own kind (tools/arch_build.py). Returns the middle of the board's front."""
        x, n = float(self.s.centre(z)) + u, sum(len(f) - 2 for f in self.boards.f)
        arches.arch(self.boards, x, z, half, h, self.y, cell, tint, bpy, title, rise=rise, high=high, seed=int(z))
        self.taken.append((x, z, half + 2))
        count("props", z, sum(len(f) - 2 for f in self.boards.f) - n, 300)
        return np.array([x, self.y(x, z) + h - 1 + rise + high / 2, z - .2])

    def marks(self):
        s, sid = self.s, self.sid
        names = list(s.WAYS)
        A = np.array([[float(self.ways[w](z)) for w in names] for z in np.arange(0, s.Z1 + 1)])
        # poles with the shape of the route, wherever it runs alone; orange poles where all ride together
        for k, w in enumerate(names):
            for j, z in enumerate(np.arange(70, s.FINISH - 10, 24.0)):
                a = A[int(z)]
                alone = min(abs(a[k] - a[q]) for q in range(len(names)) if q != k) > 13
                if not alone or any(c["z0"] - 4 < z < c["z1"] + 4 and abs(a[k] - float(c["u"](z))) < c["w"] for c in s.CEILINGS) or any(d["z0"] - 6 < z < d["z1"] + 6 and abs(a[k] - float(d["u"](z))) < d["w"] + 2 for d in s.DECKS):
                    continue
                f = self.at(z, a[k] + (-7.5 if j % 2 else 7.5))
                self.signs.put(f + [0, 2.6, 0], k, .46, f - [0, 1, 0])
                count("props", z, 420, 30)
        for j, z in enumerate(np.arange(60, s.FINISH, 22.0)):
            a = A[int(z)]
            if np.ptp(a) > 13:
                continue
            for u in (a.min() - 9, a.max() + 9):
                f = self.at(z, u)
                self.heap("pole").tube([f - [0, 1, 0], f + [0, 1.5, 0]], .05, 6)
                self.heap("steel").tube([f + [0, 1.5, 0], f + [0, 2.1, 0]], .075, 6)
        for f in s.FORKS:  # one tall arch per branch, in the colour and with the shape of its route
            for m in f["marks"]:
                z, u = m[0], m[1]
                k = int(np.argmin(np.abs(A[int(z)] - u)))
                deck = [d for d in s.DECKS if d["z0"] - 20 < z < d["z1"] and abs(float(d["u"](max(z, d["z0"]))) - u) < d["w"]]
                top = self.arch(z, float(A[int(z)][k]) if abs(A[int(z)][k] - u) < 12 else u, 7.6, max(5.4, (m[2] if len(m) > 2 else 4) * .7), 4, SIGNS[k])
                self.signs.put(top - [0, 0, .20], k, 1.35)
                if sid in ("lantern_woods", "ember_bowl"):
                    self.lamp(top + [0, -1.6, -2.5], SIGNS[k], 420, .6)
        for z in s.GATES:
            a = A[int(z)]
            self.arch(z, a.mean(), max(11.0, np.ptp(a) / 2 + 9), 6.2, 3, (.92, .16, .10))
        self.arch(s.FINISH, A[int(s.FINISH)].mean(), 17, 8.0, 2, (.92, .16, .10), "FINISH", 2.6, 2.4)
        for q in range(9):
            for sg in (-1, 1):
                if q % 2 == 0:
                    self.feather(self.at(s.FINISH - 84 + q * 11, A[int(s.FINISH)].mean() + sg * 19), sg, 5.0, ("sign 0", "sign 1", "sign 2")[q % 3])
        for q, (dz, sg) in enumerate(((16, -1), (34, 1), (46, -1), (60, 1), (4, 1))):
            self.hut(self.at(min(s.FINISH + dz, s.Z1), A[int(s.FINISH)].mean() + sg * (29 + 5 * (q % 2))), -sg * 1.2)
        # lips: two painted lines and a flag at each end
        for st in s.STEPS:
            off = float(s._channel(st["road"])["u"](st["z"])) if "road" in st else 0.0
            u = np.linspace(st["a"] + 1.5, st["b"] - 1.5, 40)
            zl = s.lip(st, u)
            for back, wide in ((.15, 1.2), (2.6, .45)):
                rows = []
                for b in (back, back + wide):
                    xx = s.centre(zl - b) + u + off
                    rows.append(np.stack([xx, s.terrain(xx, zl - b) + .05, zl - b], -1))
                grid_mesh("lip", np.array(rows), self.M["pink"])
            for sg, uu in ((-1, st["a"]), (1, st["b"])):
                if abs(uu + off) < float(s.floor_w(st["z"])) + 12:
                    self.feather(self.at(float(s.lip(st, uu)) - 1, uu + off), sg, 7.5 if st.get("throw") else 5.0, "pink")
        # a pair of tall lights over every landing that the lip hides
        for z, (high, land) in self.blind.items():
            a = A[int(land)]
            for u in (a.min() - 11, a.max() + 11):
                f = self.at(land, u)
                h = min(max(high + 2, 10), 34)
                self.heap("pole").tube([f - [0, 1, 0], f + [0, h, 0]], .13, 6)
                self.heap("pink glow").gem(f + [0, h, 0], .8, 1.6)
                self.feather(f + [0, h - 8, 0], 1, 7.0, "pink")
                count("props", land, 40)
        for z, u, up in s.BELLS:
            f = self.at(z, u, up)
            self.heap("gold").bell(f, .75)

    def hut(self, at, yaw, k=1.0):
        """A small wooden hut with a snowy roof and lit windows."""
        x, y, z = at
        w, h, d = 6 * k, 3.4 * k, 5 * k
        self.heap("wood").box([x, y - 1.5, z], (w, h + 1.5, d), yaw)
        c, q = math.cos(yaw), math.sin(yaw)
        T = lambda p: np.array(p) @ np.array([[c, 0, -q], [0, 1, 0], [q, 0, c]]) + [x, y, z]
        e = d / 2 + .8
        g = w / 2 + .8
        for up, m in ((0, "wood"), (.34, "roof snow")):
            p = [T([sx * g, h - .5 + up, sz * e]) for sz in (-1, 1) for sx in (-1, 1)] + [T([0, h + 2.4 * k + up, sz * e]) for sz in (-1, 1)]
            self.heap(m).add(p, [[0, 4, 5, 2], [4, 1, 3, 5], [0, 2, 5, 4], [4, 5, 3, 1]])
            self.heap(m).add(p, [[0, 1, 4], [2, 5, 3]])
        for sz in (-1, 1):
            for sx in (-.26, .26):
                self.heap("window").add([T([sx * w - .55, 1.2, sz * (d / 2 + .03)]), T([sx * w + .55, 1.2, sz * (d / 2 + .03)]), T([sx * w + .55, 2.4, sz * (d / 2 + .03)]), T([sx * w - .55, 2.4, sz * (d / 2 + .03)])], [[0, 1, 2, 3]])
        for sx in (-1, 1):
            self.heap("window").add([T([sx * (w / 2 + .03), 1.2, -.6]), T([sx * (w / 2 + .03), 1.2, .6]), T([sx * (w / 2 + .03), 2.4, .6]), T([sx * (w / 2 + .03), 2.4, -.6])], [[0, 1, 2, 3]])
        self.lamp(T([0, 2.2, -d]), (1.0, .55, .2), 260, .5)
        self.taken.append((x, z, 6 * k))
        count("props", z, 120)

    def rails(self):
        for r in self.s.rails():
            P = np.array(r["points"])
            self.heap("wood" if r["kind"] == "log" else "steel").tube(P, .34 if r["kind"] == "log" else .12, 10)
            count("props", P[len(P) // 2, 2], len(P) * 14)
            if r["kind"] != "log":
                self.heap("rail light").tube(P - [0, .16, 0], .05, 5)
                for q in P[::5]:
                    g = self.y(q[0], q[2])
                    if q[1] - g > .3:
                        self.heap("grey").tube([[q[0], g - .5, q[2]], [q[0], q[1], q[2]]], .07, 6)

    # ---- bridges, trunks, pipes, roofs -------------------------------------
    def decks(self):
        s, sid = self.s, self.sid
        for d in s.DECKS:
            zd = np.linspace(d["z0"], d["z1"], 90)
            ud = np.linspace(-1, 1, 11)
            cx = s.centre(zd) + d["u"](zd)
            top = np.stack([cx[:, None] + ud * d["w"], d["y"](zd)[:, None] - d.get("crown", 0) * ud ** 2, np.repeat(zd[:, None], 11, 1)], -1)
            count("props", (d["z0"] + d["z1"]) / 2, 1200, 150)
            lane = np.broadcast_to(ud * d["w"], top.shape[:2])
            snow = dict(col=np.full(top.shape, .84), lane=lane, groom=np.full(top.shape[:2], .7), glow=np.zeros(top.shape) if sid == "ember_bowl" else None)
            if d["kind"] in ("log", "pipe"):
                r = d["w"] * (1.10 if d["kind"] == "log" else 1.02)
                lean = np.sqrt(1 + np.gradient(d["y"](zd), zd) ** 2)  # on a steep pitch a round body reaches higher
                body = np.stack([cx, d["y"](zd) - (r + .10) * lean, zd], 1)
                h = self.heap("bark" if d["kind"] == "log" else "pipe")
                if d["kind"] == "log":  # the trunk lies deep, broad and shallow, so it stays clear of the way beneath it
                    body[:, 1] = d["y"](zd) - (r * .5 + .30) * lean
                h.tube(body, r, 32, flat=.5 if d["kind"] == "log" else 1.0)
                if d["kind"] == "pipe":
                    for k in range(4, 90, 9):  # flanges and saddles
                        self.heap("concrete").tube(body[k:k + 2] - np.stack([lean[k:k + 2] * 0, .068 * r * lean[k:k + 2], lean[k:k + 2] * 0], 1), r * 1.07, 32)
                        g = self.y(cx[k], zd[k])
                        self.heap("concrete").box([cx[k], g - 1, zd[k]], (r * 1.5, max(1.2, body[k, 1] - g + .6), 1.6))
                    for e in (-1, 1):  # a handrail each side, so the edge is plain to see
                        p = np.stack([cx + e * d["w"] * 1.0, d["y"](zd) + .75, zd], 1)
                        self.heap("steel").tube(p, .06, 6)
                        for q in p[::5]:
                            self.heap("steel").tube([q - [0, 1.3, 0], q], .05, 5)
                else:
                    for k in range(8, 84, 9):  # broken branches
                        a = self.rng.choice((-1, 1)) * self.rng.uniform(.5, 1.3)
                        b = np.array([cx[k] + math.sin(a) * r, body[k, 1] + math.cos(a) * r * .5, zd[k]])
                        L = self.rng.uniform(1.5, 4.5)
                        if abs(math.sin(a)) * r > d["w"] * .75:
                            h.tube([b - [math.sin(a), math.cos(a), 0], b + np.array([math.sin(a), math.cos(a) * .8, .5]) * L], .5, 7, [1.2, .35])
                wide = np.clip(ud * .92, -1, 1)
                cap = np.stack([cx[:, None] + wide * d["w"] * (1 + .04 * noise(zd * 1.0, zd * 0, 4, 2)[:, None]), d["y"](zd)[:, None] - d.get("crown", 0) * wide ** 2 + .05 - .5 * np.abs(ud) ** 8, np.repeat(zd[:, None], 11, 1)], -1)
                grid_mesh("cap", cap, self.snow, True, **snow)
            else:
                m = "wood" if d["kind"] == "bridge" else "ice"
                sag = 0 if d["kind"] == "bridge" else 1
                wob = 1 + sag * .13 * noise(zd, zd * 0, 6, 5)[:, None]
                P = top.copy()
                P[..., 0] = cx[:, None] + ud * d["w"] * wob
                P[..., 1] += .05 + sag * .25 * noise(P[..., 0], P[..., 2], 5, 7) * (np.abs(ud) > .7) - .25 * np.abs(ud) ** 6
                grid_mesh("deck", P, self.snow, True, **snow)
                if d["kind"] == "bridge":
                    for k in range(0, 89, 1):  # planks under the snow
                        self.heap("wood").tube([P[k, 0] - [.5, .3, 0], P[k, -1] + [.5, -.3, 0]], .17, 5)
                    for e in (0, -1):
                        side = P[:, e] + [(-.35, .35)[e], 0, 0]
                        self.heap("wood").tube(side - [0, .75, 0], .3, 6)
                        self.heap("rope").tube(side + [0, 1.0, 0], .05, 5)
                        for k in range(0, 90, 6):
                            self.heap("wood").tube([side[k] - [0, .8, 0], side[k] + [0, 1.1, 0]], .09, 5)
                            if k % 12 == 0:
                                g = self.y(side[k, 0], side[k, 2])
                                if side[k, 1] - g > 2:
                                    self.heap("wood").tube([[side[k, 0], g - 1, side[k, 2]], side[k] - [0, .8, 0]], .28, 6)
                                if sid == "lantern_woods":
                                    self.heap("lantern").gem(side[k] + [0, 1.35, 0], .24)
                                    self.lamp(side[k] + [0, 1.6, 0], (1.0, .5, .16), 60)
                else:  # a rib of ice left standing: it narrows, then spreads into the floor
                    for e, sg in ((0, -1), (-1, 1)):
                        edge = P[:, e]
                        g = s.terrain(edge[:, 0], edge[:, 2])
                        k = np.linspace(0, 1, 9)
                        hgt = np.maximum(edge[:, 1] - g, .3)[:, None]
                        side = np.stack([edge[:, :1] - sg * (np.sin(k * np.pi) * 1.3 - k ** 3 * 2.2) * np.minimum(1, hgt / 4) + .5 * noise(np.repeat(zd[:, None], 9, 1), k * 20 + edge[:, 1:2] * 0, 3, 4), edge[:, 1:2] - k * (hgt + .8), np.repeat(zd[:, None], 9, 1)], -1)
                        grid_mesh("rib", side, self.M["ice"], True)

    def roofs(self):
        s, sid, rng = self.s, self.sid, self.rng
        for c in s.CEILINGS:
            zc = np.linspace(c["z0"], c["z1"], int((c["z1"] - c["z0"]) / 1.6) + 2)
            cx = s.centre(zc) + c["u"](zc)
            n = 57
            a = np.linspace(-.10, 1.10, n) * np.pi
            floor = s.terrain(cx, zc)
            A, Q = np.meshgrid(a, zc)
            arc = A * c["w"]
            if c["kind"] == "ice":  # scalloped by meltwater, with ribs across
                bump = 1 + .10 * noise(arc, Q, 9, 3) + .06 * np.abs(noise(arc, Q, 4.2, 6)) + .035 * np.sin(Q / 5.2 + 1.5 * noise(arc, Q, 12, 8))
            elif c["kind"] == "rock":
                bump = 1 + .12 * noise(arc, Q, 8, 3) + .09 * noise(arc, Q, 3.2, 6)
            else:
                bump = 1 + .02 * noise(arc, Q * .3, 1.2, 3) + .02 * noise(arc, Q, 5, 6)
            shell = lambda k, b: np.stack([cx[:, None] - np.cos(A) * (c["w"] + k) * b, floor[:, None] + np.sin(A) * (c["h"] + k) * b, Q], -1)
            thick = dict(ice=5.0, rock=5.0, log=.9)[c["kind"]]
            inn, out = shell(0, bump), shell(thick, 1 + .10 * noise(arc, Q, 14, 12) + .04 * noise(arc, Q, 4, 13))
            m = dict(ice="cave", rock="rock in", log="bark in")[c["kind"]]
            count("props", (c["z0"] + c["z1"]) / 2, 2600, 200)
            grid_mesh("roof in", inn[:, ::-1], self.M[m], True)
            flat = np.sin(A)
            if c["kind"] == "log":
                grid_mesh("roof out", out, self.M["bark"], True)
                keep = slice(int(n * .28), int(n * .72))
                cap = out[:, keep] + [0, .18, 0]
                if not any(d["kind"] == "log" for d in s.DECKS):
                    grid_mesh("roof cap", cap, self.snow, True, col=np.full(cap.shape, .85), lane=np.full(cap.shape[:2], 30.0), groom=np.zeros(cap.shape[:2]))
            else:
                k = np.clip((flat - .55 + .2 * noise(arc, Q, 5, 14)) / .15, 0, 1)[..., None]
                cc = np.array([.84, .86, .90]) * k + np.array(STONE[sid]) * (1 - k)
                grid_mesh("roof out", out, self.snow, True, col=cc, lane=np.full(A.shape, 30.0), groom=np.zeros(A.shape), glow=np.zeros(cc.shape) if sid == "ember_bowl" else None)
            for e in (0, -1):
                grid_mesh("mouth", np.stack([inn[e], out[e]], 1), self.M[m if c["kind"] != "ice" else "ice"], True)
            if c["kind"] == "log":  # the root plate, torn out of the ground, round the mouth; rings of light inside
                for t in np.linspace(.02, .98, 26) * np.pi + rng.normal(0, .05, 26):
                    L = rng.uniform(3, 9.5)
                    k = np.linspace(0, 1, 9)
                    r = c["w"] - .4 + k * L
                    wob = t + np.cumsum(rng.normal(0, .07, 9))
                    self.heap("bark").tube(np.stack([cx[0] - np.cos(wob) * r, floor[0] + np.sin(wob) * r, zc[0] + 1.2 - k ** 2 * rng.uniform(1, 5)], 1), rng.uniform(.6, 1.1), 7, np.linspace(1, .10, 9))
                for z in np.arange(c["z0"] + 6, c["z1"] - 2, 11.0):
                    x, f = float(s.centre(z) + c["u"](z)), None
                    f = self.y(x, z)
                    for q in (.22, .5, .78):
                        p = [x - math.cos(q * np.pi) * (c["w"] - .5), f + math.sin(q * np.pi) * (c["h"] - .5), z]
                        self.heap("lantern").gem(p, .26)
                        self.lamp(p, (1.0, .50, .15), 90, .3)
            else:
                step = max(9, c["w"] * .55)
                tint = (.42, .78, 1.0) if c["kind"] == "ice" else (1.0, .34, .08) if sid == "ember_bowl" else (1.0, .74, .50)
                for z in np.arange(c["z0"] + 5, c["z1"], step):
                    x = float(s.centre(z) + c["u"](z))
                    self.lamp((x, self.y(x, z) + c["h"] * .72, z), tint, 11 * c["w"] ** 1.6 if c["kind"] == "ice" else 600, 1.2)
            if c["kind"] == "ice":  # icicles at both mouths and along the ribs
                for e, many in ((0, 46), (-1, 46), (None, int(len(zc) * .8))):
                    for _ in range(many):
                        i = e if e is not None else rng.integers(0, len(zc))
                        j = int(np.clip(rng.normal(n / 2, n * .17), 9, n - 10))
                        p = inn[i, j]
                        room = p[1] - self.y(p[0], p[2]) - 4.0
                        L = min(rng.uniform(.6, 1.0) ** 2 * (.20 if e is not None else .12) * c["h"], room)
                        if L > .3:
                            self.heap("icicle").tube([p + [0, .4, 0], p - [0, L * .5, 0], p - [0, L, 0]], .10 + .05 * L, 6, [1.2, .6, .04])

    # ---- landmarks ---------------------------------------------------------
    def giant(self, z, u, r, h):
        """A fir as old as the valley: a trunk with roots, bare low down, whole firs for branches."""
        f = self.at(z, u)
        rng = self.rng
        k = np.linspace(0, 1, 12)
        lean = rng.normal(0, .03, 2)
        P = f + np.stack([k * h * 1.6 * lean[0], k * h * 1.6 - 2, k * h * 1.6 * lean[1]], 1)
        self.heap("bark").tube(P, r * .8, 18, np.interp(k, [0, .06, .14, 1], [1.9, 1.35, 1.0, .35]))
        for t in np.linspace(0, 2 * np.pi, 8)[:-1] + rng.uniform(0, 1):
            q = np.linspace(0, 1, 5)
            L = r * rng.uniform(1.8, 2.8)
            self.heap("bark").tube(np.stack([f[0] + np.cos(t) * q * L, f[1] + 1.8 * (1 - q) ** 2 - .6 * q, f[2] + np.sin(t) * q * L], 1), r * .34, 7, np.linspace(1, .25, 5))
        for q in np.linspace(.36, .98, 11):  # crowns: slices of the fir picture round the trunk, drooping under snow
            c = P[0] + (P[-1] - P[0]) * q
            w = r * 5.2 * (1.15 - q)
            for t in np.arange(6) / 6 * 2 * np.pi + rng.uniform(0, 1):
                self.crowns.append((c, t, w))
        count("props", z, 500, 90)
        self.taken.append((f[0], z, r * 2.5))

    def crown_mesh(self):
        if not self.crowns:
            return
        V, T = [], []
        for c, t, w in self.crowns:
            o, sd = np.array([math.cos(t), 0, math.sin(t)]), np.array([-math.sin(t), 0, math.cos(t)])
            tip = c + o * w - [0, w * .42, 0]
            k = self.rng.integers(0, 4) / 4
            wd = w * .42
            V += [c - sd * wd * .5 + [0, .4, 0], c + sd * wd * .5 + [0, .4, 0], tip + sd * wd * .35, tip - sd * wd * .35]
            T += [[k + .02, .12], [k + .23, .12], [k + .2, .80], [k + .05, .80]]
        mesh("crowns", V, np.arange(len(V)).reshape(-1, 4), self.M["firs"], uv=T)

    def towers(self):
        s, sid = self.s, self.sid
        for q, (z, u, r, h) in enumerate(s.TOWERS):
            f = self.at(z, u)
            self.taken.append((f[0], z, r * 1.8))
            if sid == "lantern_woods":
                self.giant(z, u, r, h)
            elif sid == "the_spillway" and r <= 3:
                if r == 3:
                    continue  # the piers belong to the dam
                self.crane(f, h * 1.5) if z == 400 else self.pylon(f, h)
            else:
                name = ("tower", "spire")[q % 2]
                self.rocks.put(name, f[0], z, q * 71, (r / 4.6, h / (15, 20)[q % 2], r / 4.6), .5)
                for e, (dx, dz, big) in enumerate(((.95, -.6, .30), (-.9, .7, .24), (.3, 1.1, .18))):
                    self.rocks.put(("boulder_a", "boulder_b")[(q + e) % 2], f[0] + r * dx * 1.2, z + r * dz * 1.2, q * 33 + e * 100, r * big)

    def pylon(self, f, h):
        """A lattice mast that carries the power lines."""
        g = self.heap("grey")
        for lv in np.arange(0, h, h / 6):
            w0, w1 = 1.5 * (1 - lv / h * .7), 1.5 * (1 - (lv + h / 6) / h * .7)
            c0 = [f + [sx * w0, lv, sz * w0] for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            c1 = [f + [sx * w1, lv + h / 6, sz * w1] for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for k in range(4):
                g.tube([c0[k], c1[k]], .12, 5)
                g.tube([c0[k], c1[(k + 1) % 4]], .07, 4)
        for up, w in ((.70, 6.0), (.86, 4.6), (1.0, 3.0)):
            g.tube([f + [-w, h * up, 0], f + [w, h * up, 0]], .16, 5)
            for e in (-1, 1):
                self.heap("icicle").tube([f + [e * w, h * up, 0], f + [e * w, h * up - 1.6, 0]], .16, 6)
                self.wires.setdefault((up, e), []).append(f + [e * w, h * up - 1.6, 0])
        self.heap("pink glow").gem(f + [0, h + .4, 0], .3)
        count("props", f[2], 520, 60)

    def crane(self, f, h):
        g = self.heap("steel")
        for sx in (-1.6, 1.6):
            for sz in (-1.6, 1.6):
                g.tube([f + [sx, -1, sz], f + [sx, h, sz]], .22, 6)
        for lv in np.arange(1, h, 3.2):
            for a, b in (((-1.6, -1.6), (1.6, -1.6)), ((-1.6, 1.6), (1.6, 1.6)), ((-1.6, -1.6), (-1.6, 1.6)), ((1.6, -1.6), (1.6, 1.6))):
                g.tube([f + [a[0], lv, a[1]], f + [b[0], min(lv + 3.2, h), b[1]]], .11, 5)
        g.box(f + [0, h, 0], (4.2, 3.2, 4.2))
        for e in (-.7, .7):
            g.tube([f + [e, h + 1.6, 0], f + [e - 16, h + 10, 12]], .24, 6)
            g.tube([f + [e, h + 1.6, 0], f + [e + 8, h + 2.6, -5]], .28, 6)
        for q in np.linspace(.1, .95, 9):
            g.tube([f + [-.7 - 16 * q, h + 1.6 + 8.4 * q, 12 * q], f + [.7 - 16 * q, h + 1.6 + 8.4 * q, 12 * q]], .09, 4)
        self.heap("concrete").box(f + [8, h + .6, -5], (3, 3, 3))
        self.heap("grey").tube([f + [-16, h + 10, 12], f + [-16, h * .45, 12]], .07, 5)
        self.heap("steel").box(f + [-16, h * .45 - 1.2, 12], (1.4, 1.4, 1.4))
        count("props", f[2], 700, 80)

    def dam(self):
        """The Spillway: a poured wall across the valley, piers with raised gates on its crest, walls that part the lanes down its face, a power house at its foot."""
        s = self.s
        c, d, g = self.heap("concrete"), self.heap("concrete dark"), self.heap("grey")
        z0 = 482.0
        cx = float(s.centre(z0))
        crest = float(s.base(z0))
        piers = [-62, -40, -18, 19, 43, 64]
        for k, u in enumerate(piers):
            y = self.y(cx + u, z0)
            c.box([cx + u, y - 3, z0 + 1], (4.2, crest - y + 17.5, 11))
            c.box([cx + u, crest + 14.0, z0 + 1], (5.4, .9, 12.4))
            self.heap("roof snow").box([cx + u, crest + 14.9, z0 + 1], (5.2, .5, 12.2))
        c.box([cx + 1, crest + 11.2, z0 + 3.2], (150, 1.5, 4.6))
        self.heap("roof snow").box([cx + 1, crest + 12.7, z0 + 3.2], (150, .35, 4.6))
        for e in (.9, 5.5):
            g.tube([[cx - 74, crest + 14.1, z0 + e], [cx + 76, crest + 14.1, z0 + e]], .06, 5)
        for a, b in zip(piers[:-1], piers[1:]):  # steel gates, lifted out of the way
            w = b - a - 4.4
            self.heap("gate steel").box([cx + (a + b) / 2, crest + 8.0, z0 - 1.2], (w, 3.6, .5))
            for q in np.linspace(-.42, .42, 5):
                g.box([cx + (a + b) / 2 + q * w, crest + 8.0, z0 - 1.6], (.3, 3.6, .4))
            for q in np.linspace(-.46, .46, 15):
                L = self.rng.uniform(.4, 1.7)
                p = np.array([cx + (a + b) / 2 + q * w, crest + 8.0, z0 - 1.2])
                self.heap("icicle").tube([p + [0, .2, 0], p - [0, L, 0]], .13, 6, [1.2, .05])
        for u in (-40, 43):  # gate houses
            p = np.array([cx + u, crest + 14.9, z0 + 1])
            c.box(p, (7.5, 5.5, 9))
            self.heap("copper").add([p + [sx * 4.6, 5.5, sz * 5.4] for sz in (-1, 1) for sx in (-1, 1)] + [p + [0, 9.0, sz * 3.0] for sz in (-1, 1)], [[0, 1, 4, 4], [1, 3, 5, 4], [3, 2, 5, 5], [2, 0, 4, 5]])
            for q in (-2, 0, 2):
                self.heap("window").add([p + [q - .5, 2, -4.53], p + [q + .5, 2, -4.53], p + [q + .5, 4.2, -4.53], p + [q - .5, 4.2, -4.53]], [[0, 1, 2, 3]])
        zz = np.arange(z0 + 4, 742, 6.0)
        for sg in (-1, 1):  # the wings of the wall: smooth poured concrete, a dark coping, snow on top, buttresses
            w = s.floor_w(zz) + 5
            x = s.centre(zz) + sg * w
            y = s.terrain(x, zz)
            top = np.maximum(s.base(zz) + 17 - 7 * (zz - z0) / 260, y + 2.5)
            prof = [(-1.2, y - 6, "concrete"), (0, top, "concrete"), (-.5, top, "concrete dark"), (-.5, top + .8, "concrete dark"), (0, top + .8, "roof snow"), (9, top + 1.1, "roof snow"), (9.5, y - 6, "concrete")]
            for (a, ya, _), (b, yb, m) in zip(prof[:-1], prof[1:]):
                P = np.stack([np.stack([x + sg * a, ya, zz], 1), np.stack([x + sg * b, yb, zz], 1)], 1)
                grid_mesh("wing", P if sg < 0 else P[:, ::-1], self.M[m])
            for k in range(2, len(zz), 4):
                d.box([x[k] - sg * .9, y[k] - 6, zz[k]], (1.6, top[k] - y[k] + 5.4, 1.5))
        for lane, half, a, b in ((-31, .9, 492, 706), (24, .9, 492, 700)):  # training walls between the lanes, seen from the crest as long pale lines
            zl = np.arange(a, b, 2.0)
            ul = lane * (1 - .30 * smooth(620, 706, zl))
            clear = np.min([np.abs(ul - w(zl)) for w in self.ways.values()], 0) > 6.5
            cuts = np.flatnonzero(np.diff(np.concatenate([[0], clear.astype(int), [0]])))
            for q0, q1 in zip(cuts[::2], cuts[1::2]):
                if q1 - q0 < 8:
                    continue
                z, x = zl[q0:q1], s.centre(zl[q0:q1]) + ul[q0:q1]
                low, high = np.minimum(s.terrain(x - 1, z), s.terrain(x + 1, z)) - 3, np.maximum(s.terrain(x - 1, z), s.terrain(x + 1, z))
                k = np.linspace(0, 1, len(z))
                end = np.minimum(1, np.minimum(k, 1 - k) * len(z) / 7) ** .5  # both ends sink into the snow
                high = np.convolve(np.pad(high, 3, "edge"), np.ones(7) / 7, "valid") + 1.7 * end - .3
                ring = [(-1.0, None), (-1.0, -.3), (-.7, 0), (.7, 0), (1.0, -.3), (1.0, None)]
                P = np.array([np.stack([x + e * half, low if y is None else high + y, z], 1) for e, y in ring])
                grid_mesh("training wall", P, self.M["concrete"])
                t = np.linspace(-1, 1, 7)
                P = np.array([np.stack([x + e * half * 1.12, high - .08 + .42 * (1 - e ** 4) * end + .05 * noise(z, z * 0 + e, 5, 4), z], 1) for e in t])
                grid_mesh("training snow", P, self.M["roof snow"], True)
        count("props", z0, 2200, 300)
        for z in (600, 700):
            count("props", z, 900, 120)
        for z, u, yaw, L in ((905, 82, .05, 64), (912, -84, -.05, 46)):  # power house: tall lit windows along the landing
            x = float(s.centre(z)) + u
            y = min(self.y(x, z - L / 2), self.y(x, z + L / 2)) - 2
            c.box([x, y - 14, z], (20, 38, L), yaw)
            d.box([x, y + 24, z], (21.5, 1.4, L + 1.5), yaw)
            self.heap("roof snow").box([x, y + 25.4, z], (21, .7, L + 1), yaw)
            sg = -1 if u > 0 else 1
            for k in np.arange(-L / 2 + 5, L / 2 - 3, 7.0):
                p = np.array([x + sg * 10.1, y + 9, z + k])
                self.heap("window").add([p + [0, 0, -1.6], p + [0, 0, 1.6], p + [0, 11, 1.6], p + [0, 11, -1.6]], [[0, 1, 2, 3]])
                d.box(p + [sg * .5, -8, 3.5], (1.2, 32, 1.2))
            count("props", z, 700, 80)

    def volcano(self):
        """Ember Bowl: a lava lake on both sides of the bowl, two arms of lava round the island in the river, falls over the crater wall, plumes."""
        s, rng = self.s, self.rng
        A = {r["id"]: r for r in s.roads}
        zz = np.arange(896, 1238, 1.5)
        cx = s.centre(zz)
        for sg, name in ((-1, "west_wall"), (1, "ember_run")):  # the arms run between the island and the outer roads
            r = A[name]
            on = r["u"](zz)
            inner = 17.5 + 1.5 * noise(zz, zz * 0, 14, 5)
            outer = np.maximum(np.abs(on) - r["w"] - 3.2 + 1.2 * noise(zz, zz * 0, 11, 6), inner + 2.2)
            k = smooth(900, 930, zz) * (1 - smooth(1190, 1232, zz))
            mid = (inner + outer) / 2
            half = np.minimum((outer - inner) / 2, 9.0) * k
            t = np.linspace(-1, 1, 13)
            uu = sg * (mid[:, None] + t * half[:, None])
            xx = cx[:, None] + uu
            q = s.terrain(xx, np.repeat(zz[:, None], 13, 1))
            level = np.min(q, 1, keepdims=True) + .55
            P = np.stack([xx, np.maximum(level - .25 * t ** 2, q * 0 + level - .3), np.repeat(zz[:, None], 13, 1)], -1)
            grid_mesh("lava", P, self.M["lava"], True)
            for i in range(0, len(zz), 9):
                if half[i] > 1.5:
                    self.lamp([cx[i] + sg * mid[i], level[i, 0] + 2.0, zz[i]], (1.0, .26, .04), 380 * half[i], 2.0)
            for i in range(0, len(zz), 5):  # broken crust along both banks
                for e in (inner[i] - .5, outer[i] + .4):
                    if half[i] > 1:
                        self.rocks.put(("boulder_a", "boulder_b")[i % 2], cx[i] + sg * e, zz[i], rng.uniform(0, 360), rng.uniform(.35, .7), .5)
        for z0, u0, a, b in ((228, -62, 34, 14), (238, 64, 38, 15)):  # pools in the bowl
            t, q = np.meshgrid(np.linspace(0, 2 * np.pi, 49), np.linspace(0, 1, 9))
            rr = q * (1 + .16 * np.sin(3 * t + z0) + .08 * np.sin(5 * t))
            Z = z0 + a * rr * np.cos(t)
            X = s.centre(Z) + u0 + b * rr * np.sin(t)
            y = float(np.percentile(s.terrain(X, Z), 30)) + .5
            grid_mesh("pool", np.stack([X, np.full(X.shape, y), Z], -1)[:, ::-1], self.M["lava"], True)
            for k in np.linspace(-.7, .7, 4):
                self.lamp([float(s.centre(z0)) + u0, y + 2.5, z0 + k * a], (1.0, .26, .04), 5000, 3.0)
            for t in np.linspace(0, 2 * np.pi, 24)[:-1]:
                self.rocks.put(("boulder_a", "boulder_b", "cliff_c")[rng.integers(0, 3)], float(s.centre(z0)) + u0 + (b + rng.uniform(-1, 4)) * math.sin(t), z0 + (a + rng.uniform(-1, 4)) * math.cos(t), math.degrees(t), rng.uniform(.25, 1.0) * (1 if rng.random() < .6 else .5), .5)
        for z, sg in ((205, -1), (262, 1), (300, -1), (344, 1), (350, -1)):  # falls down the crater wall into them
            w = float(s.floor_w(z))
            u = sg * np.linspace(w - 8, w + 58, 40)
            z1 = z + 5 * np.sin(np.linspace(0, 5, 40))
            half = np.linspace(3.2, 1.2, 40)
            rows = []
            for e in np.linspace(-1, 1, 5):
                zz2 = z1 + e * half
                xx = s.centre(zz2) + u
                rows.append(np.stack([xx, s.terrain(xx, zz2) + .35 - .2 * e * e, zz2], -1))
            P = np.array(rows)
            grid_mesh("fall", P if sg < 0 else P[:, ::-1], self.M["lava"], True)
            for k in (6, 18, 30):
                self.lamp(P[2, k] + [0, 3, 0], (1.0, .26, .04), 2600, 2.0)
        steam = plain("steam", (.80, .50, .42), 1.0, .16, alpha=.045)
        H = Heap()
        for z, u, tall in ((250, -96, 90), (300, 110, 80), (1652, 44, 34), (1650, -46, 34), (1756, 52, 40), (1768, -54, 40), (2050, 34, 14), (2090, -42, 14)):
            f = self.at(z, u)
            for k in np.linspace(0, 1, 30):
                w = (1.0 + 5.0 * k) * tall / 42
                H.ball(f + [rng.normal(0, .5 * w) + 6 * k * tall / 40, 1 + tall * k, rng.normal(0, .5 * w)], w * rng.uniform(.8, 1.3), 10)
            self.lamp(f + [0, 2, 0], (1.0, .30, .06), 2500, 1.0)
        H.put("steam", steam, True)
        for r, z, u in ((5, 1652, 44), (5, 1650, -46), (5, 1756, 52), (5, 1768, -54)):
            for t in np.linspace(0, 2 * np.pi, 8)[:-1]:
                self.rocks.put("boulder_b", float(s.centre(z)) + u + r * math.sin(t), z + r * math.cos(t), t * 57, .9, .3)

    def clouds(self):
        """Cloudbreak: the sea of clouds laps along both sides of the ridge and closes far off; it opens over the last landing."""
        s = self.s
        a = np.sign(np.linspace(-1, 1, 420)) * np.abs(np.linspace(-1, 1, 420)) ** 2.0 * 4600
        CX, CZ = np.meshgrid(a, np.concatenate([np.arange(-900, 0, 40.0), np.arange(0, 2700, 7.0), np.geomspace(2710, 7200, 60)]))
        zc = np.clip(CZ, s.Z0, s.Z1)
        X = s.centre(zc) + CX
        low = float(s.base(1990))
        level = np.maximum(s.base(zc) - 84 - 26 * smooth(560, 800, zc) - 30 * smooth(1000, 1200, zc), low) + 0
        puffy = lambda sc, sd: 1 - np.abs(noise(X, CZ, sc, sd))
        far = smooth(150, 900, np.hypot(CX, np.maximum(CZ - s.Z1, 0)))
        y = level + 30 * puffy(210, 3) ** 2 + 18 * puffy(80, 4) ** 2 + 9 * puffy(34, 5) ** 2 + 3 * puffy(14, 6) ** 2 - 42 + far * (95 * puffy(520, 7) ** 3 + 45 * puffy(260, 8) ** 2 - 100)
        P = np.stack([X, y, CZ], -1).reshape(-1, 3)
        cu = np.abs(CX.ravel())
        hole = np.hypot(cu / 74, (P[:, 2] - 2050) / 190) - 1 + .30 * noise(P[:, 0], P[:, 2], 60, 12)
        fade = smooth(0, .6, hole) * np.where((P[:, 2] > 1800) & (P[:, 2] < s.Z1 + 40), smooth(30, 60, cu), 1)
        q = K.sheet(*CX.shape)
        m = plain("cloud", (.80, .46, .46), 1.0, .22)
        t = m.node_tree
        b = t.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (.95, .46, .46, 1)
        t.links.new(K._attr(t.nodes, "fade").outputs["Fac"], b.inputs["Alpha"])
        mesh("clouds", P, q[(fade[q] > .01).any(1)], m, True, fade=fade)
        bpy.data.objects["clouds"].visible_shadow = False  # the valley under the clouds keeps its sun
        count("props", 2000, 6000, 6000)

    def scatter(self):
        """Rocks on the rims, boulders and young firs near the line, forest behind."""
        s, sid, rng = self.s, self.sid, self.rng
        self.rocks.thin = self.rocks_ice.thin = True
        for sg in (-1, 1):
            z = 64.0
            while z < s.Z1 - 20:
                w = float(s.floor_w(z))
                wall = float((s.wall_l if sg < 0 else s.wall_r)(z))
                k = rng.uniform(.62, 1.12)
                gorge = sid == "the_spillway" and 1290 < z < 1660
                u = sg * (w + (rng.uniform(12, 20) if gorge else rng.uniform(24, 40)))
                if wall > (4 if sid in ("lantern_woods", "blue_hollow") else 9) and not (sid == "the_spillway" and 440 < z < 980) and self.off_line(z, u) > 9 * k:
                    x = float(s.centre(z)) + u
                    yaw = float(s.yaw(z)) - sg * 90 + rng.uniform(-16, 16)
                    back = min(self.y(x + sg * 9 * k, z), self.y(x + sg * 9 * k, z + 6 * k), self.y(x + sg * 9 * k, z - 6 * k)) - self.y(x, z)
                    if back < 5 * k:  # a cliff is open behind: only against a bank; a free place gets a closed rock
                        self.rocks.put(("tower", "spire", "boulder_a", "boulder_b")[rng.integers(0, 4)], x, z, rng.uniform(0, 360), k * .6, .5)
                    elif sid == "blue_hollow" and rng.random() < .55:
                        self.rocks_ice.put("ice_b" if rng.random() < .25 else "ice_a", x, z, yaw, (k * .62, k * rng.uniform(.6, 1.0), k * .7), 1.0)
                        z += 15 * k
                    elif sid != "lantern_woods" or rng.random() < .35:
                        self.rocks.put(("cliff_a", "cliff_b", "cliff_c", "cliff_a", "cliff_c")[rng.integers(0, 5)], x, z, yaw, k * (1.25 if gorge else 1.0), 1.0)
                z += rng.uniform(19, 30) * (.8 if gorge else 1.15 if sid != "lantern_woods" else 1.5)
        if sid == "cloudbreak_ridge":  # teeth along both edges of the Blade
            for z in np.arange(196, 540, 9.0):
                for sg in (-1, 1):
                    if rng.random() < .7:
                        u = sg * (float(s.floor_w(z)) + rng.uniform(4.5, 8))
                        if self.off_line(z, u) > -1.0:
                            self.rocks.put(("spire", "tower", "boulder_a", "boulder_b", "cliff_c")[rng.integers(0, 5)], float(s.centre(z)) + u, z, rng.uniform(0, 360), rng.uniform(.16, .34), .4)
        for r in s.roads:  # the outer edge of every road: rocks that show where it ends
            for z in np.arange(r["z0"] + 28, r["z1"] - 24, 13.0):
                if rng.random() < .45:
                    continue
                c = float(r["u"](z))
                sg = math.copysign(1, c) * rng.choice((1, 1, -1))
                u = c + sg * (r["w"] + rng.uniform(4.0, 7.0))
                if self.off_line(z, u) > 1.5:
                    k = rng.uniform(.35, .95)
                    (self.rocks_ice if sid == "blue_hollow" else self.rocks).put(("boulder_a", "boulder_b")[rng.integers(0, 2)], float(s.centre(z)) + u, z, rng.uniform(0, 360), k, .3)
        if sid != "the_spillway" or self.steep:  # bare steep faces wear the Village Run's rock
            pick = [self.steep[i] for i in rng.permutation(len(self.steep))[:2600]]
            worn = []
            for x, z, u in pick:
                if sid == "the_spillway" and 470 < z < 960 or any((x - a) ** 2 + (z - b) ** 2 < 150 for a, b in worn):
                    continue
                g = np.array([self.y(x - 3, z) - self.y(x + 3, z), self.y(x, z - 3) - self.y(x, z + 3)])
                k = rng.uniform(.42, .72)
                if self.off_line(z, u) < 5 * k or len(worn) > 330:
                    continue
                far = 8 * k / (np.linalg.norm(g) + 1e-6)
                if self.y(x - g[0] * far, z - g[1] * far) - self.y(x, z) < 7 * k:  # its open back would show over the edge
                    continue
                worn.append((x, z))
                if sid == "blue_hollow" and rng.random() < .5:
                    self.rocks_ice.put("ice_a", x, z, math.degrees(math.atan2(g[0], g[1])), (k * .55, k * .8, k * .55), .5)
                else:
                    self.rocks.put(("cliff_a", "cliff_b", "cliff_c")[rng.integers(0, 3)], x, z, math.degrees(math.atan2(g[0], g[1])), k, .5)
        n = 1500
        z = rng.uniform(60, s.Z1 - 30, n)
        side = rng.choice(list(self.ways), n)
        u = np.array([float(self.ways[w](q)) for w, q in zip(side, z)]) + rng.choice((-1, 1), n) * rng.uniform(8.5, 22, n)
        ok = np.flatnonzero((self.off_line(z, u) > 1.6) & (np.abs(u) < s.floor_w(z) + 10))
        small, high = [], []
        for i in ok[:260]:
            x = float(s.centre(z[i])) + u[i]
            if any((x - a) ** 2 + (z[i] - b) ** 2 < (c + 2) ** 2 for a, b, c in self.taken):
                continue
            if self.off_line(z[i], u[i]) > 4 and rng.random() < dict(lantern_woods=.25, blue_hollow=.8, cloudbreak_ridge=1.0, ember_bowl=.85, the_spillway=.45)[sid]:
                (self.rocks_ice if sid == "blue_hollow" else self.rocks).put(("boulder_a", "boulder_b")[i % 2], x, z[i], rng.uniform(0, 360), rng.uniform(.18, .55), .15)
            else:
                small.append((x, self.y(x, z[i]) - .15, z[i]))
                high.append(rng.uniform(1.8, 4.2))
        want = dict(lantern_woods=2300, ember_bowl=130, blue_hollow=110, the_spillway=1300, cloudbreak_ridge=420)[sid]
        z, u = rng.uniform(40, s.Z1 + 20, want * 5), rng.uniform(-150, 150, want * 5)
        x = s.centre(z) + u
        y, y1, y2 = s.terrain(x, z), s.terrain(x, z + 1.5), s.terrain(x + 1.5, z)
        ok = (np.abs(u) > s.floor_w(z) + 2) | (sid == "lantern_woods") & (self.off_line(z, u) > 6)
        ok &= (self.off_line(z, u) > 3) & (np.abs(y1 - y) < 1.8) & (np.abs(y2 - y) < 2.2) & (noise(x, z, 42, 21) + .45 * noise(x, z, 15, 22) > (-.45 if sid == "lantern_woods" else -.1))
        ok &= dict(cloudbreak_ridge=z > 2070, the_spillway=(z < 440) | (z > 985), blue_hollow=(z > 2080) | (z < 240)).get(sid, z > 0)
        for i in np.flatnonzero(ok)[:want]:
            if any((x[i] - a) ** 2 + (z[i] - b) ** 2 < c * c for a, b, c in self.taken):
                continue
            small.append((x[i], y[i] - .4, z[i]))
            high.append((rng.uniform(9, 19) if rng.random() < .7 else rng.uniform(4, 8)) * (1.25 if sid == "lantern_woods" else 1))
        firs("firs", small, high, self.M["firs"], rng)

    def lanterns(self):
        """Lantern Woods: a warm light on the outside of every bend, strings between the tree houses."""
        s = self.s
        for w in s.WAYS:
            for k, z in enumerate(np.arange(56, s.FINISH, 26.0)):
                u = float(self.ways[w](z)) + (8.6 if k % 2 else -8.6)
                if any(c["z0"] < z < c["z1"] and abs(u - float(c["u"](z))) < c["w"] + 6 for c in s.CEILINGS) or any(d["z0"] < z < d["z1"] and abs(u - float(d["u"](z))) < d["w"] + 6 for d in s.DECKS):
                    continue
                f = self.at(z, u)
                self.heap("wood").tube([f - [0, 1, 0], f + [0, 3.1, 0], f + [0, 3.3, 0]], .08, 6)
                self.heap("wood").tube([f + [0, 3.0, 0], f + [(-.8 if k % 2 else .8), 3.15, 0]], .06, 5)
                p = f + [(-.8 if k % 2 else .8), 2.6, 0]
                self.heap("lantern").tube([p - [0, .30, 0], p - [0, .22, 0], p, p + [0, .22, 0], p + [0, .30, 0]], .27, 8, [.55, .85, 1, .85, .6])
                self.heap("wood").tube([p + [0, .26, 0], p + [0, .30, 0], p + [0, .38, 0], p + [0, .54, 0]], .36, 8, [.8, 1, .72, .12])
                self.lamp(p, (1.0, .50, .15), 170, .3)
                count("props", z, 70)
        for z, u, r, h in s.TOWERS:  # houses round the trunks of the village, joined by strings of light
            if 1050 < z < 1360 or 300 < z < 400:
                f = self.at(z, u)
                a = np.arange(9) / 8 * 2 * np.pi
                for up in (9.0,):
                    self.heap("wood").plate(np.stack([f[0] + np.cos(a[:-1]) * r * 2.5, np.full(8, f[1] + up), f[2] + np.sin(a[:-1]) * r * 2.5], 1))
                    self.heap("wood").tube(np.stack([f[0] + np.cos(a) * r * 2.5, np.full(9, f[1] + up + 1.1), f[2] + np.sin(a) * r * 2.5], 1), .07, 5, cap=False)
                    self.hut(f + [0, up + .1, -r * .9], 0, .9)
                    self.heap("rope").tube([f + [r * 1.2, -1, -r * 1.2], f + [r * 1.2, up, -r * 1.2]], .08, 5)
        ends = [self.at(z, u) + [0, 13, 0] for z, u, r, h in s.TOWERS if 1050 < z < 1360]
        for a, b in zip(ends[:-1], ends[1:]):
            t = np.linspace(0, 1, 30)
            p = a + (b - a) * t[:, None] - np.array([0, 5, 0]) * (4 * t * (1 - t))[:, None]
            self.heap("rope").tube(p, .04, 4)
            for q in p[1:-1]:
                self.heap("lantern").gem(q - [0, .25, 0], .17)

    def riders(self):
        """Other riders for scale, 1.8 m tall."""
        s = self.s
        for j, z in enumerate(np.arange(70, s.FINISH - 20, 47.0)):
            k = j % 3
            w = list(s.WAYS)[k]
            p = on_way(s, w, z) + [(-3.4, 3.2, 0)[(j // 3) % 3], 0, 0]
            p[1] = max(p[1], self.y(p[0], z)) if not any(d["z0"] < z < d["z1"] for d in s.DECKS) else p[1]
            f = on_way(s, w, z + 1) - on_way(s, w, z - 1)
            f /= np.linalg.norm(f)
            coat, trousers = f"coat {k}", "dark cloth"
            self.heap(f"coat {(k + 1) % 3}").tube([p - f * .8 + [0, .10, 0], p + f * .8 + [0, .10, 0]], .15, 6, flat=.25)
            for e in (-.28, .28):
                self.heap(trousers).tube([p + f * e + [0, .1, 0], p + f * e * .8 + [.12, .5, 0], p + [0, .88, 0]], .11, 7)
            self.heap(coat).tube([p + [0, .82, 0], p + [.05, 1.1, 0], p + [.08, 1.42, 0]], .20, 8, [.85, 1.05, .8])
            for e in (-1, 1):
                self.heap(coat).tube([p + [.08, 1.36, 0], p + f * e * .45 + [.1, 1.12, 0], p + f * e * .62 + [.12, .98, 0]], .075, 6)
            self.heap(f"coat {(k + 2) % 3}").ball(p + [.1, 1.63, 0], .15, 10)

    def build(self):
        s, sid = self.s, self.sid
        kept = OUT / f"{sid}.check.json"
        self.blind = {int(k): v for k, v in json.loads(kept.read_text(encoding="utf-8")).get("blind", {}).items()} if kept.exists() and isinstance(json.loads(kept.read_text(encoding="utf-8")).get("blind"), dict) else {}
        self.crowns, self.wires, self.signs, self.boards = [], {}, K.Signs(), Geo()
        self.rocks, self.rocks_ice = Rocks(s), Rocks(s, 13)
        night = sid in ("lantern_woods", "ember_bowl")
        lit = dict(lantern_woods=2.0, ember_bowl=1.4, the_spillway=.25).get(sid, .12)
        stone = STONE[sid]
        self.M = {
            "wood": skin("wood", (.24, .13, .07), .5, .7, (3, .3, 3), .05), "bark": skin("bark", (.17, .10, .06), .35, .9, (2.4, 2.4, .35), .5), "bark in": skin("bark in", (.42, .22, .10), .45, .8, (2.6, .22, 2.6), .35),
            "steel": plain("steel", (.95, .22, .03), .35, lit * .4), "grey": plain("grey", (.34, .35, .38), .45, metal=.6), "pole": plain("pole", (.10, .10, .13), .5), "rope": plain("rope", (.10, .07, .05)),
            "rail light": plain("rail light", (1.0, .5, .1), .5, 5.0 if night else 1.2), "concrete": skin("concrete", (.50, .47, .44), .78, .35, (1, 1, 3.0), .10), "concrete dark": skin("concrete dark", (.30, .28, .27), .8, .5),
            "gate steel": skin("gate steel", (.42, .10, .05), .6, .9, (1, 1, .3), .04), "copper": skin("copper", (.10, .36, .30), .7, .8), "window": plain("window", (1.0, .55, .16), .4, 4.0), "roof snow": plain("roof snow", (.86, .88, .93), .7),
            "pipe": skin("pipe", (.42, .13, .07), .55, .5, (1, .5, 1), .05, .5), "ice": skin("ice", (.24, .68, .86), .55, .45, (1, 1, .4), .5, .18, .12), "cave": skin("cave", (.10, .46, .74), .30, .22, (1, .7, 1), 1.1, .22, .20),
            "icicle": plain("icicle", (.62, .88, .98), .12, .25), "rock in": skin("rock in", stone, .4, .5, depth=.6), "lantern": plain("lantern", (1.0, .42, .08), .5, 3.2), "gold": plain("gold", (1.0, .60, .08), .3, .8, metal=.4),
            "pink": plain("pink", (1.0, .07, .28), .55, .9 if night else .5), "pink glow": plain("pink glow", (1.0, .12, .34), .5, 2.6), "trim": K.trim({1.4: .10, 2.0: .16}.get(lit, 0)),
            "sign back": plain("sign back", (.95, .95, .97), .6, lit * .5), "firs": cards("firs", "Trees.png", (.55, .62, .80) if sid == "lantern_woods" else (.42, .40, .46) if sid == "ember_bowl" else (.9, .9, .9)),
            "lava": K.lava("lava"), "coat 0": plain("coat 0", (.95, .62, .02), .7, .1), "coat 1": plain("coat 1", (.02, .42, .80), .7, .1), "coat 2": plain("coat 2", (.80, .05, .16), .7, .1), "dark cloth": plain("dark cloth", (.05, .05, .08), .8),
            **{f"sign {k}": plain(f"sign {k}", c, .5, .35 if night else .12) for k, c in enumerate(SIGNS)},
        }
        self.ground()
        self.towers()
        if sid == "the_spillway":
            self.dam()
        if sid == "ember_bowl":
            self.volcano()
        if sid == "cloudbreak_ridge":
            self.clouds()
        self.decks()
        self.roofs()
        self.marks()
        self.rails()
        if sid == "lantern_woods":
            self.lanterns()
        self.scatter()
        self.crown_mesh()
        self.riders()
        for (up, e), p in self.wires.items():
            p = sorted(p, key=lambda q: q[2])
            for a, b in zip(p[:-1], p[1:]):
                t = np.linspace(0, 1, 16)
                self.heap("rope").tube(a + (b - a) * t[:, None] - np.array([0, 4, 0]) * (4 * t * (1 - t))[:, None], .05, 4)
        K.geo("arches", self.boards, self.M["trim"])
        self.signs.done([self.M[f"sign {k}"] for k in range(3)], self.M["sign back"], self.M["roof snow"])
        self.rocks.done("rocks", K.crag("crag", TINT[sid]))
        self.rocks_ice.done("ice rocks", K.crag("crag ice", (1, 1, 1), .10))
        for name, h in self.heaps.items():
            h.put(name, self.M[name], name in ("bark", "pipe", "icicle", "steel", "lantern", "pink glow", "gold"))


def light(sid):
    lo, hi, strength, sun, power, height, turn, exposure, fog, reach = LOOKS[sid]
    w = bpy.data.worlds.new("sky")
    sc = bpy.context.scene
    sc.world = w
    w.use_nodes = True
    n, l = w.node_tree.nodes, w.node_tree.links
    tc, sep, ramp = n.new("ShaderNodeTexCoord"), n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeValToRGB")
    l.new(tc.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], ramp.inputs[0])
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (*lo, 1), (*hi, 1)
    e[0].position, e[1].position = .0, .62
    k = e.new(dict(ember_bowl=.10, lantern_woods=.13).get(sid, .17))
    k.color = (*[a * .45 + b * .55 for a, b in zip(lo, hi)], 1)
    sky = ramp.outputs[0]
    if sid in ("lantern_woods", "ember_bowl"):  # stars
        v, m = n.new("ShaderNodeTexVoronoi"), n.new("ShaderNodeMapRange")
        v.inputs["Scale"].default_value = 95
        m.inputs["From Min"].default_value, m.inputs["From Max"].default_value, m.inputs["To Min"].default_value, m.inputs["To Max"].default_value = .0, .055, .9, 0
        l.new(tc.outputs["Generated"], v.inputs["Vector"])
        l.new(v.outputs["Distance"], m.inputs[0])
        up = n.new("ShaderNodeMath")
        up.operation = "MULTIPLY"
        l.new(m.outputs[0], up.inputs[0])
        l.new(sep.outputs["Z"], up.inputs[1])
        add = n.new("ShaderNodeMix")
        add.data_type, add.blend_type = "RGBA", "ADD"
        add.inputs["Factor"].default_value = 1
        l.new(sky, add.inputs[6])
        l.new(up.outputs[0], add.inputs[7])
        sky = add.outputs[2]
    else:  # long thin clouds, lit from below
        mp, q, r = n.new("ShaderNodeMapping"), n.new("ShaderNodeTexNoise"), n.new("ShaderNodeMapRange")
        mp.inputs["Scale"].default_value = (1.2, 1.2, 7.0)
        q.inputs["Scale"].default_value, q.inputs["Detail"].default_value = 2.6, 7
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value, r.inputs["To Max"].default_value = .52, .74, .75
        l.new(tc.outputs["Generated"], mp.inputs[0])
        l.new(mp.outputs[0], q.inputs["Vector"])
        l.new(q.outputs[0], r.inputs[0])
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        l.new(r.outputs[0], mix.inputs["Factor"])
        l.new(sky, mix.inputs[6])
        mix.inputs[7].default_value = dict(blue_hollow=(.95, .97, 1.0, 1), the_spillway=(1.0, .46, .30, 1), cloudbreak_ridge=(1.0, .62, .55, 1))[sid]
        sky = mix.outputs[2]
    l.new(sky, n["Background"].inputs[0])
    n["Background"].inputs[1].default_value = strength
    d = bpy.data.lights.new("sun", "SUN")
    d.color, d.energy, d.angle = sun, power, math.radians(1.0)
    o = bpy.data.objects.new("sun", d)
    a, h = math.radians(turn), math.radians(height)
    to = np.array([-math.sin(a) * math.cos(h), math.cos(a) * math.cos(h), -math.sin(h)])  # where the light travels, Blender axes; 90 comes from the right
    from mathutils import Vector
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = Vector(to).to_track_quat("-Z", "Y")
    bpy.context.collection.objects.link(o)
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = exposure
    sc.view_layers[0].use_pass_mist = sc.view_layers[0].use_pass_z = True
    w.mist_settings.start, w.mist_settings.depth, w.mist_settings.falloff = 70, reach * 1.7, "LINEAR"
    return fog


def haze(sc, fog):
    """Far things fade into the sky's colour, as the world's own fog will do."""
    t = bpy.data.node_groups.new("haze", "CompositorNodeTree")
    t.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    n, l = t.nodes, t.links
    rl, mix, out = n.new("CompositorNodeRLayers"), n.new("ShaderNodeMix"), n.new("NodeGroupOutput")
    mix.data_type = "RGBA"
    k, a, solid = n.new("ShaderNodeMath"), n.new("ShaderNodeMath"), n.new("ShaderNodeMath")
    k.operation, a.operation, solid.operation = "MULTIPLY", "MULTIPLY", "LESS_THAN"
    k.inputs[1].default_value, solid.inputs[1].default_value = .72, 5200
    l.new(rl.outputs["Mist"], k.inputs[0])
    l.new(k.outputs[0], a.inputs[0])
    l.new(rl.outputs["Depth"], solid.inputs[0])
    l.new(solid.outputs[0], a.inputs[1])
    l.new(a.outputs[0], mix.inputs["Factor"])
    l.new(rl.outputs["Image"], mix.inputs[6])
    mix.inputs[7].default_value = (*fog, 1)
    l.new(mix.outputs[2], out.inputs[0])
    sc.compositing_node_group = t
    sc.render.use_compositing = True


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    sid, quick = args[0], "--quick" in args
    s = importlib.import_module(sid).S
    if "--cams" in args:
        k = args.index("--cams")
        folder = Path(args[k + 2])
        only = {int(a) for a in args[1:k] if a.isdigit()}
        cams = [(folder / f"{i:02d}.png", np.array([q["x"], q["y"] + EYE, q["z"]]), on_way(s, q["way"], min(q["z"] + 70, s.FINISH + 20)) + [0, 1.6, 0]) for i, q in enumerate(json.loads(Path(args[k + 1]).read_text())) if not only or i in only]
    else:
        folder = OUT / "shots"
        cams = []
        for i in [int(a) for a in args[1:] if a.isdigit()] or [1, 2, 3, 4]:
            label, way, z, ahead, lift, side = SHOTS[sid][i - 1]
            cams.append((folder / f"{sid}_{i}.png", on_way(s, way, z) + [side, EYE + lift, 0], on_way(s, way, z + ahead) + [0, 1.6, 0]))
    folder.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences
    if "cycles" not in prefs.addons:
        bpy.ops.preferences.addon_enable(module="cycles")
    cy = prefs.addons["cycles"].preferences
    cy.compute_device_type = "OPTIX"
    cy.refresh_devices()
    for dev in cy.devices:
        dev.use = dev.type == "OPTIX"
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.render.threads_mode, sc.render.threads = "FIXED", 6  # other work runs on this PC
    sc.render.use_persistent_data = True
    sc.cycles.device = "GPU"
    sc.cycles.samples = (12 if "--cams" in args else 20) if quick else 64
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 4, 24
    sc.render.resolution_x, sc.render.resolution_y = ((560, 315) if "--cams" in args else (640, 360)) if quick else (1120, 630)
    t0 = time.time()
    World(s, sid).build()
    haze(sc, light(sid))
    (OUT / f"{sid}.cost.json").write_text(json.dumps(K.COUNT), encoding="utf-8")
    print("BUILD", round(time.time() - t0), "s", flush=True)
    cam = bpy.data.cameras.new("eye")
    cam.angle, cam.clip_end, cam.clip_start = math.radians(FOV), 12000, .05
    o = bpy.data.objects.new("eye", cam)
    bpy.context.collection.objects.link(o)
    sc.camera = o
    for path, eye, aim in cams:
        t1 = time.time()
        d = aim - eye
        o.location, o.rotation_euler = (eye[0], eye[2], eye[1]), (math.radians(90) + math.atan2(d[1], math.hypot(d[0], d[2])), 0, -math.atan2(d[0], d[2]))
        sc.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        print("SHOT", path.name, f"{time.time() - t1:.0f} s", flush=True)


main()
