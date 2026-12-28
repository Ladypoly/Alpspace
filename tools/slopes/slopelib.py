"""Shared code of the slope drafts: terrain from a course file's numbers, a test rider and the checks.

A course file holds plain numbers in the shapes of tools/village_course.py (STEPS, ISLANDS, CUTS, BUMPS, GULLIES, ICE,
SPINES, SHELVES, CABLES, LOGS, TOWERS, GATES, CHECKPOINTS, BELLS, WAYS, SECTIONS) and ends with `S = Slope(globals())`,
which also puts centre, base, terrain, ice, paint, rails and course into the file, so a builder can import it as `vc`.
GRAVITY (m/s2, 9.8 if not given) is what the test riders feel.
New next to the Village Run's shapes:
  WALLS     [(z, left height, right height)]: below zero the mountain falls away on that side
  ROADS     a route with a path, width and height of its own: (z, u, metres over the base; None: meets the snow there)
  STEPS     may have `land`: after the lip the ground keeps falling this far, so the landing is steep; `road`: u is measured on that road
  RIDGES    a wall of snow across the whole canyon, opened only by roads: z, height, half thickness, u from, u to
  DECKS     ridden surfaces over the snow (bridges, trunks, pipes): (z, u, metres over the snow there), half width
  CEILINGS  a roof over a stretch: (z, u) path, half width, height; the ground stays a height map, so a cave is a slot with a lid
  CRACKS    a bottomless gap in the snow: z of its near edge (`lip`: the step whose lip it follows), w metres long, u from a to b, depth; or `path` [(z, u)] and
            `half` for one that runs down the mountain. `bridges` [(u, half width)] stay whole. rim() is the snow without them, terrain() has them.
Rail and deck heights are measured from the snow below their points, not from the base slope.
Hub-local Unity metres: x right, y up, z down the mountain; u is x from the centre line.
"""
import math
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "output/slopes"
os.environ.setdefault("NUMBA_CACHE_DIR", str(OUT / "cache"))
sys.path.insert(0, str(ROOT / "tools"))
sys.dont_write_bytecode = True
from village_course import mask, noise as _noise, pchip, smooth  # the same curves and noise as the first slope

try:
    from numba import njit
except ImportError:  # Blender only draws, it never rides
    def njit(*a, **k):
        return a[0] if a and callable(a[0]) else (lambda f: f)
    noise = _noise
else:
    @njit(cache=True)
    def _noise_flat(x, z, scale, seed, out):
        for i in range(len(x)):
            X, Z = x[i] / scale, z[i] / scale
            a, b = math.floor(X), math.floor(Z)
            f, h = X - a, Z - b
            f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h)
            v = 0.0
            for q in range(4):
                n = math.sin((a + (q & 1)) * 127.1 + (b + (q >> 1)) * 311.7 + seed * 74.7) * 43758.5453
                v += ((n - math.floor(n)) * 2 - 1) * (f if q & 1 else 1 - f) * (h if q >> 1 else 1 - h)
            out[i] = v

    def noise(x, z, scale, seed):
        """village_course.noise, the same numbers, compiled."""
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        out = np.empty(x.size)
        _noise_flat(x.ravel(), z.ravel(), float(scale), float(seed), out)
        return out.reshape(x.shape) if x.ndim else float(out[0])

HUB = (0, 2560, -1250)
NET = -250.0  # the app catches anyone below this height
EYE = 1.6


class Slope:
    def __init__(self, g):
        self.g = g
        get = lambda k, d=(): g.get(k, d)
        self.id, self.name = g["ID"], g["NAME"]
        self.Z0, self.Z1, self.START, self.FINISH = 20.0, g["Z1"], 28.0, g["FINISH"]
        self.GRAVITY = float(get("GRAVITY", 9.8))  # m/s2, for a mountain on another world
        self.LOOK = get("LOOK", {})
        self.HAZE = float(g.get("FAR", 420))  # metres; past this one light mesh of the whole mountain stands in for the pieces
        P = lambda k: pchip(*np.array(g[k], float).T)
        self.floor_w, self._grade = P("FLOOR"), P("GRADE")
        zz = np.arange(-60.0, self.Z1 + 160)  # bends without a kink in their curvature, or the lean of the snow jumps with it
        x, k = P("CENTRE")(np.clip(zz, 20, self.Z1)), np.exp(-.5 * (np.arange(-48, 49) / 16) ** 2)
        self._cz, self._cx = zz, np.convolve(np.pad(x, 48, "edge"), k / k.sum(), "valid")
        w = np.array(g["WALLS"], float)
        self.wall_l, self.wall_r = pchip(w[:, 0], w[:, 1]), pchip(w[:, 0], w[:, 2])
        self._z = np.arange(self.Z0, self.Z1 + 60.01, .25)
        gr = self._grade(self._z)
        self._h = np.concatenate([[0], np.cumsum((gr[1:] + gr[:-1]) / 2 * .25)])
        for k in ("STEPS", "ISLANDS", "BUMPS", "GULLIES", "ICE", "ICE_BOX", "SPINES", "SHELVES", "RIDGES", "DECKS", "CEILINGS", "CABLES", "LOGS", "TOWERS", "ARCHES",
                  "HOUSES", "GATES", "CHECKPOINTS", "BELLS", "SECTIONS", "FORKS", "CALM", "CRACKS"):
            setattr(self, k, list(get(k)))
        self.WAYS = g["WAYS"]
        for c in self.CRACKS:
            if "lip" in c:
                c["step"] = next(q for q in self.STEPS if q["z"] == c["lip"])
                c.setdefault("z", c["lip"] + .9)
        for f in self.GULLIES + self.SPINES + self.CEILINGS + [c for c in self.CRACKS if "path" in c]:
            f["u"], f["z0"], f["z1"] = self._path(f["path"])
        self.roads = []
        for r in get("ROADS"):
            r = {**dict(edge=5.5, inn=24, out=22, berm=0.0, bowl=1.2, rough=.35), **r}
            r["u"], r["z0"], r["z1"] = self._path([q[:2] for q in r["path"]])
            pts = [(z, up if up is not None else float(self.rim(float(self.centre(z)) + u, z)) - float(self.base(z))) for z, u, up in r["path"]]
            r["up"] = pchip(*np.array(pts, float).T)
            self.roads.append(r)
        self.CUTS = self.roads
        for d in self.DECKS:
            d["u"], d["z0"], d["z1"] = self._path([q[:2] for q in d["path"]])
            d["y"] = pchip([q[0] for q in d["path"]], [float(self.rim(float(self.centre(z)) + u, z)) + up for z, u, up in d["path"]])
        for k in ("centre", "base", "level", "floor_w", "terrain", "rim", "pit", "ice", "paint", "rails", "course", "yaw", "way", "in_cut", "best_u"):
            g[k] = getattr(self, k)
        self._grid = None

    @staticmethod
    def _path(points):
        p = np.array(points, float)
        return pchip(p[:, 0], p[:, 1]), p[0, 0], p[-1, 0]

    # ---- the snow ----------------------------------------------------------
    def centre(self, z):
        return np.interp(np.asarray(z, float), self._cz, self._cx)

    def base(self, z):
        return -.6 - np.interp(np.asarray(z, float), self._z, self._h)

    def road(self, z, u):
        y = 0.0
        for i in self.ISLANDS:
            if i.get("dy"):
                y = y + i["dy"] * smooth(-3, 5, (np.asarray(u, float) - i["u"]) * i["hi"]) * smooth(i["a"] + 26, i["a"] + 100, z) * (1 - smooth(i["drop"], i["drop"] + i.get("land", 1.8), z))
        return y

    def level(self, z, u=0.0):
        return self.base(z) + self.road(z, u)

    def in_cut(self, z, u, room=4.0):
        return any(c["z0"] - 12 < z < c["z1"] + 12 and abs(u - float(c["u"](z))) < c["w"] + room for c in self.roads)

    @staticmethod
    def lip(s, u):
        rough = s.get("rough", 1.0)
        return s["z"] + s.get("skew", 0) * (u - (s["a"] + s["b"]) / 2) + rough * (noise(u, u * 0, 13, s["z"]) * 2 + noise(u, u * 0, 5, s["z"] + 1) * .5)

    @staticmethod
    def _reach(s):
        lean = abs(s.get("skew", 0)) * (s["b"] - s["a"] + 20) / 2 + 4
        return s["z"] - max(s["run"], s["L"]) - lean, s["z"] + max(2, s.get("land", 2)) + lean

    def _step(self, s, u, z):
        d = z - self.lip(s, u)
        top = s["d"] + s["kick"]
        rise = s["d"] * smooth(-s["run"], 0, d) + s["kick"] * np.clip(1 + d / s["L"], 0, 1) ** 2
        if s.get("land"):  # a short fall to the knuckle, then a long steep landing
            cut = s.get("cut", .3 * top)
            fall = cut * (1 - smooth(0, .8 if s.get("throw") else 1.6, d)) + (top - cut) * (1 - smooth(0, s["land"], d))
        else:
            fall = top * (1 - smooth(0, 1.6, d))
        return np.where(d <= 0, rise, fall) * mask(u, s["a"], s["b"], s.get("soft", 5))

    def island(self, i, u, z):
        grow = smooth(i["a"], i["a"] + i.get("ramp", 46), z) * (1 - smooth(i["b"] - 26, i["b"], z))
        wide = i["half"] * (.25 + .75 * grow) * (1 + .18 * noise(z, np.asarray(z) * 0, 21, i["a"]))
        return grow * (1 - smooth(i["top"], 1.0, np.abs(u - i["u"] - 2.5 * noise(z, np.asarray(z) * 0, 34, i["b"])) / wide))

    def pit(self, x, z):
        """How far the ground is gone here."""
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        out = np.zeros(x.shape)
        if not z.size:
            return out
        lo, hi = float(z.min()), float(z.max())
        for c in self.CRACKS:
            if "path" in c:
                if c["z0"] > hi or c["z1"] < lo:
                    continue
                u = x - self.centre(z) - c["u"](z)
                wide = c["half"] * np.sqrt(np.clip(np.minimum(z - c["z0"], c["z1"] - z) / 26, 0, 1)) * (1 + .22 * noise(z, z * 0, 9, c["z0"]))
                k = (1 - smooth(-.9, .1, np.abs(u) - wide)) * (wide > .8)
            else:
                if c["z"] - 60 > hi or c["z"] + c["w"] + 60 < lo:
                    continue
                u = x - self.centre(z)
                near = self.lip(c["step"], u) + .9 if "lip" in c else c["z"] + c.get("skew", 0) * (u - (c["a"] + c["b"]) / 2) + c.get("rag", 1.0) * noise(u, u * 0, 9, c["z"]) * 1.2
                far = c["w"] + c.get("rag", 1.0) * (noise(u, u * 0, 11, c["z"] + 1) * 1.6 + noise(u, u * 0, 4, c["z"] + 2) * .5)
                end = np.clip(np.minimum(u - c["a"], c["b"] - u) / c.get("taper", 14), 0, 1)  # it closes to a point at both ends
                mid, half = near + far / 2, far / 2 * end ** .6
                if "lip" in c:  # the edge under the lip stays where the lip is
                    mid = near + half
                k = (1 - smooth(-.9, .1, np.abs(z - mid) - half)) * (half > .6)
            for b in c.get("bridges", ()):
                v = np.abs(u - b[0] - (.6 * noise(z, z * 0, 8, 7)))
                k = k * smooth(b[1], b[1] + 1.6, v)
            out = np.maximum(out, k * c.get("depth", 48))
        return out

    def terrain(self, x, z):
        return self.rim(x, z) - (self.pit(x, z) if self.CRACKS else 0)

    def rim(self, x, z):
        x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
        lo, hi = (float(z.min()), float(z.max())) if z.size else (0.0, 0.0)
        here = lambda a, b: a <= hi and b >= lo  # shapes that end before or start after this patch are skipped
        u = x - self.centre(z)
        a, w = np.abs(u), self.floor_w(z)
        y = self.base(z).copy()
        y += .0016 * np.minimum(a, w) ** 2
        calm = smooth(110, 170, z) * (1 - smooth(self.FINISH - 60, self.FINISH, z) * .8)
        for c0, c1 in self.CALM:
            calm = calm * (1 - mask(z, c0, c1, 14))
        y += calm * (noise(x, z, 24, 3) * .6 + noise(x, z, 9.5, 4) * .16)
        for s in self.STEPS:
            if "road" not in s and here(*self._reach(s)):
                y += self._step(s, u, z)
        c = self.centre
        y += np.clip(-26 * (c(z + 9) - 2 * c(z) + c(z - 9)) / 81, -.2, .2) * np.clip(u, -w, w) * smooth(120, 200, z) * (1 - smooth(self.FINISH - 100, self.FINISH - 40, z))
        y += self.road(z, u)
        for q in self.BUMPS:
            m = mask(z, q["a"], q["b"], 14) * mask(u, q["ua"], q["ub"], 5)
            k = np.cos((z - q["a"]) * 2 * math.pi / q["along"])
            y -= m * q["h"] * (k if not q["across"] else k * np.cos(u * 2 * math.pi / q["across"]))
        for g in self.GULLIES:
            d = np.abs(u - g["u"](z)) / g["w"]
            k = smooth(g["z0"], g["z0"] + 22, z) * (1 - smooth(g["z1"] - 22, g["z1"], z))
            y -= k * g["depth"] * np.clip(1 - d ** g["flat"], 0, 1)
            y += k * .7 * np.exp(-((d - 1.16) / .2) ** 2)
        for r in self.SPINES:
            d = (u - r["u"](z)) / r["w"]
            y += r["h"] * np.exp(-d * d) * smooth(r["z0"], r["z0"] + 26, z) * (1 - smooth(r["z1"] - 3, r["z1"], z))
        for r in self.RIDGES:
            if not here(r["z"] - r["half"] - 6, r["z"] + r["half"] + 6):
                continue
            d = np.abs(z - r["z"] - 5 * noise(u, u * 0, 26, r["z"])) / r["half"]
            y += r["h"] * (1 - smooth(.15, 1, d)) * mask(u, r.get("a", -400), r.get("b", 400), 12) * (1 + .15 * noise(u, u * 0, 17, r["z"] + 2))
        t = np.clip((a - w) / 30, 0, 5)
        for sgn, wh in ((-1, self.wall_l(z)), (1, self.wall_r(z))):
            up = np.where(t < 1, t ** 1.9, 1 + .6 * (t - 1))
            down = np.where(t < 1, t ** 1.6, 1 + 1.6 * (t - 1))
            y += np.where(np.sign(u) == sgn, np.where(wh > 0, wh * up, wh * down), 0)
        rough = smooth(w + 8, w + 30, a) * np.where(np.where(u < 0, self.wall_l(z), self.wall_r(z)) > 0, 1, .45)
        y += rough * (noise(x, z, 38, 1) * 7 + noise(x, z, 14, 2) * 2.2)
        for s in self.SHELVES:
            side = math.copysign(1, s["off"])
            k = smooth(s["a"], s["a"] + 34, z) * (1 - smooth(s["b"] - 3, s["b"], z)) * mask(u * side, s["off"] * side - s["half"], s["off"] * side + s["half"], 6)
            y = y * (1 - k) + (self.level(z, u) + s["up"] + noise(x, z, 13, 6) * .25 + .02 * (u - s["off"]) ** 2) * k
        for i in self.ISLANDS:
            if not here(i["a"] - 1, i["b"] + 1):
                continue
            k = self.island(i, u, z)
            y += i["h"] * k + k * (1 - i["top"]) * noise(x, z, 9, 11) * 1.8
        for r in getattr(self, "roads", []):
            if not here(r["z0"] - 1, r["z1"] + 1):
                continue
            d = u - r["u"](z)
            fall = np.where(d * r["u"](z) > 0, r.get("fall", r["edge"]), r["edge"])  # the side away from the middle may fall off more slowly
            k = (1 - smooth(r["w"], r["w"] + fall, np.abs(d))) * smooth(r["z0"], r["z0"] + r["inn"], z) * (1 - smooth(r["z1"] - r["out"], r["z1"], z))
            q = np.abs(d) / r["w"]
            h = self.base(z) + r["up"](z) + r["bowl"] * np.minimum(q, 1.3) ** 2 + r["berm"] * np.exp(-((q - 1.12) / .16) ** 2) + noise(x, z, 15, 5) * r["rough"]
            for s in self.STEPS:
                if s.get("road") == r["id"] and here(*self._reach(s)):
                    h += self._step(s, d, z)
            y = y * (1 - k) + h * k
        k = (1 - smooth(24, 34, z)) * (a < 17)
        return y * (1 - k) + (-.6 - .02 * (z - 22)) * k

    def _channel(self, name):
        return next(q for q in self.GULLIES + self.roads if q["id"] == name)

    def ice(self, x, z):
        u = np.asarray(x, float) - self.centre(z)
        k = np.zeros(np.broadcast(u, z).shape)
        torn = noise(x, z, 7, 9) * .30 + noise(x, z, 2.6, 10) * .16
        for name, a, b, share in self.ICE:
            c = self._channel(name)
            k = np.maximum(k, (1 - smooth(.72, 1.02, np.abs(u - c["u"](z)) / (c["w"] * share) + torn)) * mask(z + torn * 14, a + 8, b - 8, 8))
        for a, b, at, half in self.ICE_BOX:
            k = np.maximum(k, (1 - smooth(.72, 1.02, np.abs(u - at) / half + torn)) * mask(z + torn * 14, a + 8, b - 8, 8))
        return k * (1 - .75 * smooth(.25, .6, noise(x, z, 5, 12)))

    def paint(self, x, z):
        u = np.asarray(x, float) - self.centre(z)
        k = np.zeros(np.broadcast(u, z).shape)
        for s in self.STEPS:
            v = u - self._channel(s["road"])["u"](z) if "road" in s else u
            d = z - self.lip(s, v)
            k = np.maximum(k, np.where((d > -1.5) | ((d > -5.2) & (d < -3.4)) | ((d > -8.6) & (d < -7.2)), 1, 0) * (d < .3) * mask(v, s["a"] + 1, s["b"] - 1, 1.5))
        return k

    # ---- things to ride ----------------------------------------------------
    def rails(self):
        out = []
        for c in self.CABLES:
            p = np.array(c["pts"], float)
            zz = np.linspace(p[0, 0], p[-1, 0], int((p[-1, 0] - p[0, 0]) / 3) + 1)
            x = self.centre(zz) + pchip(p[:, 0], p[:, 1])(zz)
            on = self.surface if c.get("deck") else self.rim
            y = pchip(p[:, 0], [float(on(float(self.centre(z)) + u, z)) + up for z, u, up in p])(zz)
            floor = on(x, zz) + .5
            y = np.maximum(y, floor)
            for _ in range(12):
                y[1:-1] = np.maximum((y[:-2] + 2 * y[1:-1] + y[2:]) / 4, floor[1:-1])
            out.append(dict(id=c["id"], kind=c["kind"], points=np.round(np.stack([x, y, zz], 1), 3).tolist()))
        for g in self.LOGS:
            zz, u = np.linspace(g["a"][0], g["b"][0], 9), np.linspace(g["a"][1], g["b"][1], 9)
            x = self.centre(zz) + u
            y = np.polyval(np.polyfit(zz, self.terrain(x, zz), 1), zz)
            y += max(0, float((self.terrain(x, zz) - y).max())) * .6 + .55
            out.append(dict(id=g["id"], kind="log", points=np.round(np.stack([x, y, zz], 1), 3).tolist()))
        return out

    def deck_y(self, d, u, z):
        """Height of a deck here, NaN beside it."""
        q = (u - d["u"](z)) / d["w"]
        on = (np.abs(q) <= 1) & (z >= d["z0"]) & (z <= d["z1"])
        return np.where(on, d["y"](z) - d.get("crown", 0) * q * q + self.deck_bank(d, q, z), np.nan)

    def deck_bank(self, d, q, z):
        """Snow drifted up against both sides of a deck (`bank` metres high, 2.2 m wide): it turns riders back instead of letting them drop off."""
        t = np.clip((np.abs(q) * d["w"] - d["w"] + 2.2) / 2.2, 0, 1)
        return d.get("bank", 0) * t * t * np.clip((z - d["z0"]) / 9, 0, 1)

    def surface(self, x, z, way=None):
        """The highest ridden surface, snow or a deck; for a route, without the decks it passes under."""
        y = self.terrain(x, z)
        for d in self.DECKS:
            if way in d.get("under", ()):
                continue
            y = np.fmax(y, self.deck_y(d, np.asarray(x, float) - self.centre(z), np.asarray(z, float)))
        return y

    def way(self, name):
        p = np.array([q[:2] for q in self.WAYS[name]], float)
        return pchip(p[:, 0], p[:, 1])

    def best_u(self, z):
        return float(self.way(next(iter(self.WAYS)))(z))

    def yaw(self, z):
        return round(math.degrees(math.atan2(float(self.centre(z + 6) - self.centre(z - 6)), 12)), 2)

    def place(self, z, u, up):
        x = float(self.centre(z)) + u
        return [round(x, 3), round(float(self.rim(x, z)) + up, 3), float(z)]

    def lips(self):
        """Middle, left and right end of every lip as (z, u, step)."""
        out = []
        for s in self.STEPS:
            off = float(self._channel(s["road"])["u"](s["z"])) if "road" in s else 0.0
            for v in (s["a"] + 2.0, (s["a"] + s["b"]) / 2, s["b"] - 2.0):
                out.append((float(self.lip(s, v)) - .4, v + off, s))
        return out

    def course(self):
        zz = np.arange(self.Z0, self.Z1 + .1, 5.0)
        ways = {}
        for k in self.WAYS:
            x = self.centre(zz) + self.way(k)(zz)
            ways[k] = np.round(np.stack([x, self.rim(x, zz), zz], 1), 3).tolist()
        patches = [[[z, float(self.centre(z) + self._channel(n)["u"](z)), self._channel(n)["w"] * s * .8] for z in np.linspace(a + 6, b - 6, 8)] for n, a, b, s in self.ICE]
        patches += [[[z, float(self.centre(z)) + at, h * .8] for z in np.linspace(a + 6, b - 6, 8)] for a, b, at, h in self.ICE_BOX]
        return dict(id=self.id, name=self.name, hub=list(HUB), start=self.START, finish=self.FINISH, line=next(iter(ways.values())), ways=ways, ice=np.round(np.array(patches), 1).tolist() if patches else [],
                    halfWidth=np.round(self.floor_w(zz), 2).tolist(),
                    cracks=self.cracks(), gates=[dict(position=self.place(z, np.mean([float(self.way(k)(z)) for k in self.WAYS]), 0), half=13.0, yaw=self.yaw(z)) for z in self.GATES],
                    checkpoints=[dict(position=self.place(z, self.best_u(z), .6), yaw=self.yaw(z)) for z in self.CHECKPOINTS],
                    bells=[self.place(*b) for b in self.BELLS], towers=self.TOWERS, houses=self.HOUSES, arches=self.ARCHES, rails=self.rails(),
                    decks=[dict(id=d["id"], kind=d["kind"], half=d["w"], points=[[round(float(self.centre(z) + d["u"](z)), 2), round(float(d["y"](z)), 2), float(z)] for z in np.linspace(d["z0"], d["z1"], 12)]) for d in self.DECKS],
                    lips=[dict(position=self.place(z, u, 0), side=-1 if j == 0 else 1) for i, (z, u, s) in enumerate(self.lips()) for j in [i % 3] if j != 1],
                    sections=[dict(name=n, start=a, end=b) for n, a, b in self.SECTIONS])

    # ---- the same mountain as arrays, for the rider and the eye ------------
    def cracks(self):
        """For the page: where a rider below the edge has fallen in. Patches of [z, x, half width, height of the edge]."""
        out = []
        for c in self.CRACKS:
            if "path" in c:
                zz = np.linspace(c["z0"] + 2, c["z1"] - 2, max(3, int((c["z1"] - c["z0"]) / 12)))
                rows = [(z, float(c["u"](z)), c["half"] + 10) for z in zz]  # who falls at speed is soon under the snow beside it
            else:
                lean = abs(c.get("skew", 0) or c.get("step", {}).get("skew", 0)) * (c["b"] - c["a"]) / 2
                rows = [(z, (c["a"] + c["b"]) / 2, (c["b"] - c["a"]) / 2) for z in np.linspace(c["z"] - lean - 2, c["z"] + c["w"] + lean + 3, 4)]
            out.append([[round(float(z), 1), round(float(self.centre(z)) + u, 1), round(h, 1), round(float(self.rim(float(self.centre(z)) + u, z)), 1)] for z, u, h in rows])
        return out

    def grid(self):
        if self._grid is None:
            zz, uu = np.arange(self.Z0, self.Z1 + 40), np.arange(-190.0, 190.1)
            U, Z = np.meshgrid(uu, zz)
            X = self.centre(Z) + U
            snow = np.concatenate([self.rim(X[i:i + 60], Z[i:i + 60]) - (self.pit(X[i:i + 60], Z[i:i + 60]) * 8 if self.CRACKS else 0) for i in range(0, len(zz), 60)])
            deck = np.full(snow.shape, -1e9)
            for d in self.DECKS:
                deck = np.fmax(deck, self.deck_y(d, U, Z))
            self._grid = dict(zz=zz, uu=uu, X=X, Z=Z, U=U, snow=snow, deck=deck, ice=self.ice(X, Z), cx=self.centre(zz), rim=np.fmax(snow, self.rim(X, Z)) if self.CRACKS else snow)
        return self._grid


# ---- the test rider: the forces of tools/RideGraph.cs, step by step -------
@njit(cache=True)
def _bil(H, cx, x, z):
    n = H.shape[0]
    fz = min(max(z - 20.0, 0.0), n - 1.001)
    i = int(fz)
    tz = fz - i
    c = cx[i] * (1 - tz) + cx[i + 1] * tz
    fu = min(max(x - c + 190.0, 0.0), H.shape[1] - 1.001)
    j = int(fu)
    tu = fu - j
    return (H[i, j] * (1 - tu) + H[i, j + 1] * tu) * (1 - tz) + (H[i + 1, j] * (1 - tu) + H[i + 1, j + 1] * tu) * tz


@njit(cache=True)
def _ground(S, D, cx, x, y, z):
    s = _bil(S, cx, x, z)
    d = _bil(D, cx, x, z)
    return d if d > s and d > -1e6 and y > d - .5 else s


@njit(cache=True)
def _turn(a, b, most):
    """Unit vector a turned towards unit vector b by at most this angle."""
    c = min(1.0, max(-1.0, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]))
    ang = math.acos(c)
    if ang < 1e-5 or ang <= most:
        return b.copy()
    if ang > 3.1:
        return a.copy()
    t = most / ang
    q = (math.sin((1 - t) * ang) * a + math.sin(t * ang) * b) / math.sin(ang)
    return q / math.sqrt(q @ q)


@njit(cache=True)
def _nrm(a):
    return a / (math.sqrt(a @ a) + 1e-9)


# as Fall, HopKick and Kick in tools/RideGraph.cs (off ramps; on plain snow riders jump higher, for the rails): how hard the air pulls down (in the mountain's own gravity), a tapped jump and a full one in m/s, and the pull over a gap with no snow below, where everyone has to get across
AIR = np.array([1.4, 3.2, 6.6, .9])


@njit(cache=True)
def ride(S, D, I, cx, W, line, lips, segs, x0, z0, v0, y0, finish, tuck, boost, jump, late, side, tmax, aim_rail, grav0, feel):
    """One rider with a pilot. line: x, y, z every metre. lips: z, x from, x to. boost: 0 none, 1 earned, 2 always. grav0: the mountain's own gravity. feel: AIR below. Returns log, events, end state."""
    dt, hip = .02, .9
    fall0, hop, leap = grav0 * feel[0], feel[1], feel[2] - feel[1]
    legs = 14.0 * (grav0 / 9.8)  # how hard the legs pull down to the snow at most: a gravity and a half, so a lip lets go on every world
    N = int(tmax / dt)
    log, ev = np.zeros((N // 5 + 2, 8)), np.zeros((400, 10))
    nl = ne = 0
    p = np.array([x0, (y0 if y0 > -1e8 else _ground(S, D, cx, x0, 1e9, z0)) + hip, z0])
    k = min(int(z0 - line[0, 2]) + 8, len(line) - 1)
    F = _nrm(np.array([line[k, 0] - x0, 0.0, line[k, 2] - z0]))
    if y0 < -1e8:  # set off along the snow, not level out into the air
        F = _nrm(np.array([F[0], (_ground(S, D, cx, x0 + F[0], 1e9, z0 + F[2]) - _ground(S, D, cx, x0 - F[0], 1e9, z0 - F[2])) / 2, F[2]]))
    V = F * v0
    corr, up = np.zeros(3), np.array([0.0, 1.0, 0.0])
    st, air, nv, stick, charge, meter, nog, cool, jumped, railt, down, stuck, carried = 0, 0.0, 0.0, 0.0, 0.0, .15, 0.0, 0.0, False, 0.0, 0.0, 0.0, 0
    take, end, rid, hits = p.copy(), 0, -1, 0
    for i in range(N):
        t = i * dt
        nog -= dt
        cool -= dt
        down -= dt
        sp = math.sqrt(V @ V)
        # what the pilot does
        a = min(max(int(p[2] + 9 + sp * .5 - line[0, 2]), 0), len(line) - 1)
        tx, tz = line[a, 0] + side - p[0], line[a, 2] - p[2]
        if tz < 2:
            tz = 2.0
        want = math.atan2(tx, tz) - math.atan2(F[0], F[2])
        want = (want + math.pi) % (2 * math.pi) - math.pi
        steer = min(1.0, max(-1.0, math.degrees(want) / 10))
        near, now = False, False
        if jump:
            for q in range(len(lips)):
                d = lips[q, 0] - p[2]
                if 0 < d < sp * .7 and lips[q, 1] < p[0] < lips[q, 2]:
                    near = True
                    if d < sp * late + .4:
                        now = True
        press = near and not now
        aim = .45 + .55 * abs(steer)
        r = dt * (7.0 if abs(steer) < .1 else 4.5)
        stick += min(r, max(-r, steer * aim - stick))
        s_in = 0.0 if down > 0 else stick
        # the snow under nose, tail and both edges
        fh = _nrm(np.array([F[0], 0.0, F[2]])) * 1.1
        rt = np.array([fh[2], 0.0, -fh[0]]) * .5
        gn, gt = _ground(S, D, cx, p[0] + fh[0], p[1], p[2] + fh[2]), _ground(S, D, cx, p[0] - fh[0], p[1], p[2] - fh[2])
        gr, gl = _ground(S, D, cx, p[0] + rt[0], p[1], p[2] + rt[2]), _ground(S, D, cx, p[0] - rt[0], p[1], p[2] - rt[2])
        e1 = np.array([2 * fh[0], gn - gt, 2 * fh[2]])
        e2 = np.array([2 * rt[0], gr - gl, 2 * rt[2]])
        seen = min(gn, gt, gr, gl) > p[1] - 29.5  # the ride feels no further down than this: over a crack there is no snow at all
        hn = _nrm(np.array([e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0]]))
        mid = (gn + gt + gr + gl) / 4
        if not seen:
            hn = np.array([0.0, 1.0, 0.0])
        h = (p[1] - mid) * hn[1] - hip if seen else 99.0
        vn = V @ hn
        ice = _bil(I, cx, p[0], p[2]) if st == 0 else 0.0
        # rails: a magnet a little wider than the board
        hit, best = -1, 9.0
        rf, foot = up, up
        if cool < 0 and down < 0:
            c = p + F * .35
            c[1] += .55
            R = .85 if st > 0 else .5
            for q in range(len(segs)):
                if c[2] < segs[q, 2] - .3 or c[2] > segs[q, 5] + .3:
                    continue
                w = min(1.0, max(0.0, (c[2] - segs[q, 2]) / (segs[q, 5] - segs[q, 2])))
                rx, ry = segs[q, 0] + (segs[q, 3] - segs[q, 0]) * w, segs[q, 1] + (segs[q, 4] - segs[q, 1]) * w
                off = abs(rx - c[0])
                if off < R and off < best:
                    touch = c[1] - math.sqrt(R * R - off * off) - ry
                    if 0 <= touch <= 1.5:
                        dr = _nrm(np.array([segs[q, 3] - segs[q, 0], segs[q, 4] - segs[q, 1], segs[q, 5] - segs[q, 2]]))
                        if st == 2 or _nrm(V) @ dr > .72:
                            hit, best, rf, foot = q, off, dr, np.array([rx - F[0] * .35, ry + hip + .12, p[2]])
        corr[:] = 0
        if hit >= 0:
            if st != 2:
                railt, rid = 0.0, int(segs[hit, 6])
                ev[ne] = np.array([3.0, take[2], take[0], p[2], p[0], air, -(V @ up), sp, 0, rid])
                ne = min(ne + 1, 398)
                st = 2
            s = min(46.0, max(9.0, V @ rf - (rf[1] * grav0 + .3) * dt))
            railt += dt
            V = rf * s
            q3 = (foot - p) * 11
            m = math.sqrt(q3 @ q3)
            corr = q3 * min(1.0, 9 / (m + 1e-9))
            F = _nrm(_turn(F, rf, dt * 8))
            stuck = 0.0
        else:
            if st == 2:
                ev[ne] = np.array([4.0, p[2], p[0], p[2], p[0], railt, 0, sp, 0, rid])
                ne = min(ne + 1, 398)
                meter = min(1.0, meter + .08)
                st, cool, air, jumped = 1, .35, 0.0, True
                take = p.copy()
                V = V + up * 2.2
            held = nog < 0 and ((h < .2 and vn < 3.5) if st == 0 else (h < .05 - vn * dt and vn < .6))
            if held:
                if st != 0:
                    if air > .3:
                        slope = -(hn[0] * -F[0] + hn[2] * -F[2]) / max(hn[1], .05)
                        ev[ne] = np.array([1.0, take[2], take[0], p[2], p[0], air, -vn, sp, slope, 0])
                        ne = min(ne + 1, 398)
                        if air > .8:
                            meter = min(1.0, meter + .10)
                    st, air = 0, 0.0
                    nv = min(0.0, max(-6.0, vn))
                flat = V - hn * vn
                s0 = math.sqrt(flat @ flat)
                keep = s0 + (sp - s0) * .55 if vn < -1 and down < 0 else s0
                rate = s_in * (1.9 - .9 * min(1.0, s0 / 42))
                cr = np.array([hn[1] * F[2] - hn[2] * F[1], hn[2] * F[0] - hn[0] * F[2], hn[0] * F[1] - hn[1] * F[0]])
                F = _nrm(F + cr * rate * dt)
                if s0 > 2.5:
                    F = _turn(F, _nrm(flat), (1 - abs(s_in)) * 1.8 * dt)
                F = _nrm(F - hn * (F @ hn))
                d0 = _nrm(flat)
                slip = math.degrees(math.acos(min(1.0, max(-1.0, d0 @ F))))
                grav = np.array([0.0, -grav0, 0.0])
                v2 = _turn(d0, F, (3.2 - 1.95 * ice) * dt) * keep + (grav - hn * (grav @ hn)) * dt
                s1 = math.sqrt(v2 @ v2)
                drag = .35 - .23 * ice + s1 * s1 * (.005 - tuck * .0014) + min(1.0, slip / 90) * 6
                push = min(5.0, max(0.0, (15 - s1) * .7)) * min(1.0, max(0.0, 1.1 - F[1] * 4))  # below 54 km/h the snow carries a rider along, unless it climbs
                s2 = max(0.0, s1 - (drag - push) * dt)
                if boost == 2 or (boost == 1 and meter > .01 and s1 < 30):
                    s2 += dt * 6.5 * min(1.0, max(0.0, (37 - s2) * .12))
                    meter = max(0.0, meter - dt * .3)
                V = (_nrm(v2) if s1 > .2 else F) * s2
                nv = min(9.0, max(-7.0, nv + min(160.0, max(-legs, h * -170 - nv * 25)) * dt))
                corr = hn * nv
                if press:
                    charge = min(1.0, charge + dt * 1.6)
                elif charge > .01:
                    V = V + _nrm(hn + up) * (hop + leap * min(1.0, max(0.0, (charge - .25) / .75)))
                    st, nog, cool, jumped, charge, air = 1, .16, .3, True, 0.0, 0.0
                    take = p.copy()
            else:
                if st == 0:
                    st, air = 1, 0.0
                    take, jumped = p.copy(), False
                air += dt
                V = V - up * (fall0 if seen else grav0 * feel[3]) * dt
                if charge > .01 and not press:
                    if air < .25 and not jumped:
                        V = V + _nrm(hn + up) * (hop + leap * min(1.0, max(0.0, (charge - .25) / .75)))
                        nog, cool, jumped = .16, .3, True
                    charge = 0.0
                F = _turn(F, _nrm(np.array([V[0], 0.0, V[2]])), dt * 1.2)
        m = math.sqrt(V @ V)
        if m > 64:
            V = V * (64 / m)
        p = p + (V + corr) * dt
        # the body against snow it could not rise over: a wall
        g = _ground(S, D, cx, p[0], p[1], p[2])
        if p[1] - g < .43 and st != 2:
            e = .6
            nx = _ground(S, D, cx, p[0] - e, p[1], p[2]) - _ground(S, D, cx, p[0] + e, p[1], p[2])
            nz = _ground(S, D, cx, p[0], p[1], p[2] - e) - _ground(S, D, cx, p[0], p[1], p[2] + e)
            n = _nrm(np.array([nx, 2 * e, nz]))
            into = V @ n
            p[1] = g + .43
            if into < 0 and st != 0:
                V = V - n * into
                if -into > 12 and down < 0:
                    hits += 1
                    ev[ne] = np.array([2.0, p[2], p[0], p[2], p[0], air, -into, sp, n[1], 0])
                    ne = min(ne + 1, 398)
                    if n[1] < .6:
                        V = _nrm(np.array([V[0], 0.0, max(V[2], .3 * math.sqrt(V[0] * V[0] + V[2] * V[2]))])) * min(20.0, max(8.0, sp * .5))  # never back up the slope
                        down = .45
                    else:
                        V = V * .6
                        down = 1.0
        edge = _bil(W, cx, p[0], p[2])
        if st != 2 and edge - p[1] > 4 and edge - _bil(S, cx, p[0], p[2]) > 4:  # fallen into a crack: put down past it
            ev[ne] = np.array([6.0, p[2], p[0], p[2], p[0], air, 0, sp, 0, 0])
            ne = min(ne + 1, 398)
            carried += 1
            a = min(max(int(p[2] + 6 - line[0, 2]), 0), len(line) - 1)
            for q in range(120):
                if a + 14 >= len(line):
                    break
                gone = 0.0
                for e in (0, 5, 10):
                    gone = max(gone, _bil(W, cx, line[a + e, 0], line[a + e, 2]) - _ground(S, D, cx, line[a + e, 0], 1e9, line[a + e, 2]))
                if gone < 1:
                    break
                a += 1
            a = min(a + 3, len(line) - 1)
            p = np.array([line[a, 0], _ground(S, D, cx, line[a, 0], 1e9, line[a, 2]) + 1.6, line[a, 2]])
            b = min(a + 6, len(line) - 1)
            F = _nrm(np.array([line[b, 0] - line[a, 0], 0.0, line[b, 2] - line[a, 2] + 1e-6]))
            V, stuck, st, air = F * 13.0, 0.0, 1, 0.0
            if carried > 6:
                break
        sp = math.sqrt(V @ V)
        if sp < 3 and st != 2:
            stuck += dt
            if stuck > 1.8:
                ev[ne] = np.array([5.0, p[2], p[0], p[2], p[0], 0, 0, sp, 0, 0])
                ne = min(ne + 1, 398)
                carried += 1
                a = min(max(int(p[2] + 25 - line[0, 2]), 0), len(line) - 1)
                p = np.array([line[a, 0], _ground(S, D, cx, line[a, 0], 1e9, line[a, 2]) + 1.6, line[a, 2]])
                b = min(a + 6, len(line) - 1)
                F = _nrm(np.array([line[b, 0] - line[a, 0], 0.0, line[b, 2] - line[a, 2] + 1e-6]))
                V, stuck, st, air = F * 13.0, 0.0, 1, 0.0  # set down already rolling
                if carried > 6:
                    break
        else:
            stuck = 0.0
        if i % 5 == 0:
            log[nl] = np.array([t, p[0], p[1] - hip, p[2], sp, st, h, rid if st == 2 else -1])
            nl += 1
        if p[2] >= finish:
            end = 1
            break
        if aim_rail >= 0 and st == 2 and rid == aim_rail and railt > .3:
            end = 2
            break
    return log[:nl], ev[:ne], end, t


LEVELS = dict(calm=(0.0, 0, False), steady=(1.0, 0, False), quick=(1.0, 1, True), full=(1.0, 2, True))  # tuck, boost, jumps at lips


class Rider:
    """Runs the test rider down one slope."""

    def __init__(self, s):
        self.s, g = s, s.grid()
        self.g = [np.ascontiguousarray(g[k].astype(np.float64)) for k in ("snow", "deck", "ice", "cx", "rim")]
        self.lines = {}
        zz = np.arange(s.Z0, s.Z1 + 30)
        for k in s.WAYS:
            x = s.centre(zz) + s.way(k)(zz)
            self.lines[k] = np.stack([x, zz * 0, zz], 1).astype(float)
        self.lips = np.array([[z, float(s.centre(z)) + min(a[1], b[1]) - 2, float(s.centre(z)) + max(a[1], b[1]) + 2]
                              for a, m, b in (s.lips()[i:i + 3] for i in range(0, len(s.STEPS) * 3, 3)) for z in [m[0]]], float).reshape(-1, 3)
        rs = s.rails()
        self.rail = {r["id"]: np.array(r["points"]) for r in rs}
        self.rail_ids = [r["id"] for r in rs]
        self.segs = np.array([[*r["points"][i], *r["points"][i + 1], n] for n, r in enumerate(rs) for i in range(len(r["points"]) - 1)], float).reshape(-1, 7)

    def go(self, way, level="steady", side=0.0, late=.08, z0=None, x0=None, v0=6.0, y0=-1e9, finish=None, rails=True, line=None, tmax=480.0, tuck=None, aim=-1):
        s = self.s
        L = self.lines[way] if line is None else line
        z0 = s.START if z0 is None else z0
        x0 = float(np.interp(z0, L[:, 2], L[:, 0])) + side if x0 is None else x0
        tk, bo, ju = LEVELS[level]
        return ride(*self.g, L, self.lips, self.segs if rails else self.segs[:0], x0, z0, v0, y0, finish or s.FINISH, tk if tuck is None else tuck, bo, ju, late, side, tmax, aim, s.GRAVITY, AIR)


# ---- checks ----------------------------------------------------------------
HARD = dict(calm=17.0, steady=17.0, quick=28.0, full=44.0)  # m/s into the snow at a landing. A fully loaded jump on level snow already gives 9.6; the Village Run has 28 to 44 for every style
SEE = 2.5  # seconds before a fork that every branch must be in sight


@njit(cache=True)
def _clear(S, D, cx, z0, e0, e1, e2, a0, a1, a2):
    dx, dy, dz = a0 - e0, a1 - e1, a2 - e2
    n = max(8, int(math.sqrt(dx * dx + dy * dy + dz * dz) / 1.5))
    for k in range(1, n - 1):
        f = k / (n - 1)
        x, y, z = e0 + dx * f, e1 + dy * f, e2 + dz * f
        i = min(max(int(round(z - z0)), 0), S.shape[0] - 1)
        j = min(max(int(round(x - cx[i] + 190)), 0), 380)
        if y <= S[i, j] - .05 or (D[i, j] > -1e8 and abs(y - D[i, j] + .4) < .4):
            return False
    return True


def sight(s, eye, at):
    """Does the straight line from eye to at clear the ridden surface?"""
    g = s.grid()
    return bool(_clear(g["snow"], g["deck"], g["cx"], float(s.Z0), *(float(q) for q in eye), *(float(q) for q in at)))


def on_way(s, way, z):
    u = float(s.way(way)(z))
    x = float(s.centre(z)) + u
    return np.array([x, float(s.surface(x, z, way)), z])


def grad(s, x, z):
    """Fall of the snow per metre downhill."""
    return float(s.surface(x, z - 2) - s.surface(x, z + 2)) / 4


def check(s, say=print):
    """Every test of one slope. Returns numbers for the document, and the list of what fails."""
    R, bad, out = Rider(s), [], dict(id=s.id, ways={})
    fail = lambda *a: bad.append(" ".join(str(q) for q in a))
    zz = np.arange(s.START, s.FINISH)
    drop = float(s.base(s.START) - s.base(s.FINISH))
    out["drop"], out["length"] = round(drop), round(s.FINISH - s.START)
    if HUB[1] + float(s.base(s.Z1)) < NET + 20:
        fail("finish lies too near the safety net:", round(HUB[1] + float(s.base(s.Z1))))
    turn = np.degrees(np.arctan2(np.gradient(s.centre(zz)), 1))
    if np.abs(turn).max() > 50:
        fail("centre line turns", round(np.abs(turn).max()), "degrees off")
    logs, flights = {}, []
    for w in s.WAYS:
        row = {}
        for lv in LEVELS:
            runs = [R.go(w, lv, side) for side in (0.0, -3.5, 3.5)]
            log, ev, end, t = runs[0]
            row[lv] = dict(time=round(t, 1), top=round(float(log[:, 4].max() * 3.6)), mean=round(float(log[:, 4].mean() * 3.6)), slow=round(float((log[log[:, 0] > 5][:, 4] < 11).mean()), 2), air=round(float(ev[ev[:, 0] == 1][:, 5].sum()), 1),
                           big=round(float(max([e[5] for e in ev if e[0] == 1], default=0)), 1))
            logs[w, lv] = log, ev
            for side, (_, e, fin, _) in zip((0, -3.5, 3.5), runs):
                if fin != 1:
                    fail(w, lv, side, "never finishes")
                for q in e:
                    if q[0] == 5:
                        fail(w, lv, side, "stops at z", round(q[3]))
                    if q[0] == 6:
                        fail(w, lv, side, "falls into the crack at z", round(q[3]))
                    if q[0] == 2:
                        fail(w, lv, side, "hits a wall at z", round(q[3]), "with", round(q[6]), "m/s")
                    if q[0] == 1:
                        flights.append((w, lv, side, *q))
                        if q[6] > HARD[lv]:
                            fail(w, lv, side, "lands with", round(q[6], 1), "m/s: z", round(q[1]), "to", round(q[3]), "air", round(q[5], 1))
        out["ways"][w] = row
    for (w, lv), (log, _) in logs.items():  # rocks and trunks in the way
        for tz, tu, r, h in s.TOWERS:
            tx = float(s.centre(tz)) + tu
            near = np.hypot(log[:, 1] - tx, log[:, 3] - tz).min()
            if near < r + 1.0 and lv != "full":
                fail(w, lv, "passes a rock at z", tz, "with", round(float(near - r), 1), "m")
    # nobody slips under or off the bridge, trunk or pipe their route rides on
    for (w, lv), (log, _) in logs.items():
        for d in s.DECKS:
            q = log[(log[:, 3] > d["z0"] + 14) & (log[:, 3] < d["z1"] - 4)]
            if w in d.get("under", ()) or not len(q) or abs(float(s.way(w)((d["z0"] + d["z1"]) / 2)) - float(d["u"]((d["z0"] + d["z1"]) / 2))) > d["w"]:
                continue
            low = q[:, 2] < d["y"](q[:, 3]) - 1.2
            if low.any():
                fail(w, lv, "falls off the", d["id"], "at z", round(float(q[low][0, 3])))
    # six side by side: everyone stays on their line, over every lip and landing
    out["six"] = {}
    for w in s.WAYS:
        lost = []
        for side in (-5.5, -3.3, -1.1, 1.1, 3.3, 5.5):
            log, ev, end, t = R.go(w, "steady", side)
            lost += [f"{side:+.1f} {'wall' if e[0] == 2 else 'stop' if e[0] == 5 else 'fell' if e[0] == 6 else 'hard'} z{e[3]:.0f}" for e in ev if e[0] in (2, 5, 6) or e[0] == 1 and e[6] > HARD["quick"]]
            for d in s.DECKS:
                q = log[(log[:, 3] > d["z0"] + 14) & (log[:, 3] < d["z1"] - 4)]
                if w in d.get("under", ()) or not len(q) or abs(float(s.way(w)((d["z0"] + d["z1"]) / 2)) - float(d["u"]((d["z0"] + d["z1"]) / 2))) > d["w"]:
                    continue
                low = q[:, 2] < d["y"](q[:, 3]) - 1.2
                if low.any():
                    lost.append(f"{side:+.1f} off {d['id']} z{q[low][0, 3]:.0f}")
        out["six"][w] = lost
        if lost:
            fail(w, "six side by side:", ", ".join(lost[:6]))
    # the lips that throw a rider who presses nothing, and what the button adds
    out["throws"] = {}
    for st in s.STEPS:
        if not st.get("throw"):
            continue
        row = {}
        for w in s.WAYS:
            for lv in LEVELS:
                a = [e[5] for e in logs[w, lv][1] if e[0] == 1 and abs(e[1] - st["z"]) < 14]
                if a:
                    row.setdefault(lv, []).append(float(max(a)))
        out["throws"][st["z"]] = {k: (round(min(v), 1), round(max(v), 1)) for k, v in row.items()}
        for lv in ("calm", "steady"):
            if min(row.get(lv, [0])) < 1.9:
                fail("the lip at z", st["z"], "throws a", lv, "rider only", round(min(row.get(lv, [0])), 1), "s")
        if min(row.get("quick", [0])) < max(row.get("steady", [0])) + .5:
            fail("a held jump at z", st["z"], "adds too little:", out["throws"][st["z"]])
    if len(out["throws"]) < 2:
        fail("fewer than two lips throw a rider without a button")
    for lv in ("calm", "steady"):  # with earned boost the hardest way may win: only reported
        t = [out["ways"][w][lv]["time"] for w in s.WAYS]
        if max(t) - min(t) > max(4.5, .035 * float(np.mean(t))):  # 4.5 s on a run of about 70 s; a long mountain gets the same share
            fail("routes", lv, "lie", round(max(t) - min(t), 1), "s apart:", dict(zip(s.WAYS, t)))
    # race medals in the spirit of the Village Run: its 115, 135 and 165 s are 1.1, 1.3 and 1.6 times its steady test rider
    t = float(np.mean([out["ways"][w]["steady"]["time"] for w in s.WAYS]))
    out["medals"] = [int(round(t * k / 5) * 5) for k in (1.11, 1.30, 1.58)]
    # how the routes part and meet
    U = {w: s.way(w)(zz) for w in s.WAYS}
    H = {w: s.surface(s.centre(zz) + U[w], zz, w) for w in s.WAYS}
    names = list(s.WAYS)
    part = np.max([np.abs(U[a] - U[b]) for a in names for b in names], 0)
    lift = np.max([np.abs(H[a] - H[b]) for a in names for b in names], 0)
    apart = (part > 16) | (lift > 5)
    edge = np.flatnonzero(np.diff(np.concatenate([[0], apart.astype(int), [0]])))
    out["splits"] = [(int(zz[a]), int(zz[min(b, len(zz) - 1)])) for a, b in zip(edge[::2], edge[1::2]) if b - a > 40]
    out["apart"], out["height_between"] = round(float(apart.mean()), 2), round(float(lift.max()))
    if apart[-60:].any():
        fail("the routes do not meet before the finish")
    if len(out["splits"]) < 3:
        fail("only", len(out["splits"]), "real route choices")
    for z in s.GATES:
        p = np.ptp([float(s.way(w)(z)) for w in names])
        if p > 22:
            fail("gate at z", z, "misses a route:", round(float(p)), "m apart")
    # what the rider sees
    out["seen"] = []
    for f in s.FORKS:
        w0 = f.get("on", names[0])
        log = logs[w0, "quick"][0]
        v = max(12.0, float(np.interp(f["z"], log[:, 3], log[:, 4])))
        ends = [np.array([float(s.centre(q[0])) + q[1], float(s.surface(float(s.centre(q[0])) + q[1], q[0])) + (q[2] if len(q) > 2 else 4), q[0]]) for q in f["marks"]]  # a lantern, flag or cave mouth this high
        far = [0.0] * len(ends)
        for k, m in enumerate(ends):
            for back in np.arange(0, 200, 4.0):
                if f["z"] - back < s.START:
                    break
                if sight(s, on_way(s, w0, f["z"] - back) + [0, EYE, 0], m):
                    far[k] = back
                elif back > 24:
                    break
        t = min(far) / v
        out["seen"].append((f["name"], round(min(far)), round(t, 1)))
        if t < SEE:
            fail("fork", f["name"], "is seen only", round(t, 1), "s ahead; metres for each branch:", [round(q) for q in far])
    hidden = []
    for (w, lv), (log, ev) in logs.items():
        if lv in ("steady", "quick"):
            for e in ev:
                if e[0] == 1 and e[5] >= 1.5:
                    k = max(0, int(np.searchsorted(log[:, 3], e[1])) - 15)
                    y = float(s.surface(e[4], e[3]))
                    if not sight(s, log[k, 1:4] + [0, EYE, 0], [e[4], y + 6, e[3]]):  # how tall a light over the landing must be to show 1.5 s before the lip
                        hidden.append((round(e[1]) // 20 * 20, next((h for h in range(8, 61, 2) if sight(s, log[k, 1:4] + [0, EYE, 0], [e[4], y + h, e[3]])), 99), round(e[3])))
    out["blind"] = {z: (max(h[1] for h in hidden if h[0] == z), round(float(np.mean([h[2] for h in hidden if h[0] == z])))) for z in sorted({h[0] for h in hidden})}
    if any(h[1] > 40 for h in hidden):
        fail("landings that not even a 40 m light shows:", out["blind"])
    # rhythm: a jump of a second, a rail or a fork
    for w in names:
        log, ev = logs[w, "quick"]
        T = [float(np.interp(e[1], log[:, 3], log[:, 0])) for e in ev if (e[0] == 1 and e[5] >= .9) or e[0] == 3] + [float(np.interp(f["z"], log[:, 3], log[:, 0])) for f in s.FORKS]
        for d in s.DECKS + s.CEILINGS:  # riding onto a bridge or in under a roof
            if abs(float(s.way(w)(d["z0"] + 6)) - float(d["u"](d["z0"] + 6))) < d["w"]:
                T.append(float(np.interp(d["z0"], log[:, 3], log[:, 0])))
        T = np.sort([0.0] + T + [log[-1, 0]])
        gap = np.diff(T)
        out["ways"][w]["gap"] = (round(float(np.median(gap[gap > .8])), 1), round(float(gap.max()), 1), round(float(np.interp(T[int(gap.argmax())], log[:, 0], log[:, 3]))))
        fall = -np.gradient(H[w])
        a = np.degrees(np.arctan(np.convolve(fall, np.ones(9) / 9, "same")))
        out["ways"][w]["slope"] = dict(flat=round(float((a < 8).mean()), 2), steep=round(float((a > 24).mean()), 2))
    # rails: can they be reached, and left again
    out["rails"] = {}
    for n, rid in enumerate(R.rail_ids):
        p = R.rail[rid]
        way = min(names, key=lambda w: abs(float(np.interp(p[0, 2] - 45, R.lines[w][:, 2], R.lines[w][:, 0])) - p[0, 0]) + .6 * abs(float(on_way(s, w, p[0, 2] - 8)[1]) - p[0, 1]))
        z0 = p[0, 2] - 38
        log = logs[way, "quick"][0]
        v = float(np.interp(z0, log[:, 3], log[:, 4]))
        zs = np.arange(s.Z0, s.Z1 + 30)
        ahead = (p[min(5, len(p) - 1), 0] - p[0, 0]) / (p[min(5, len(p) - 1), 2] - p[0, 2])
        got = tries = 0
        for aside in (-6.0, 0.0, 6.0):  # straight at the rail's end from three sides, rolling onto it or hopping from 4 to 30 m before it
            lead = ahead + aside / 38
            line = np.stack([p[0, 0] + (zs - p[0, 2]) * lead, zs * 0, zs], 1)
            for shot in [None] + [(d, a) for d in (4, 9, 15, 22, 30) for a in (.3, .7)]:
                lips = np.zeros((0, 3)) if shot is None else np.array([[p[0, 2] - shot[0], -1e3, 1e3]])
                e = ride(*R.g, line, lips, R.segs, p[0, 0] - 38 * lead, z0, v * .9, -1e9, p[-1, 2] - 2, 1.0, 0, shot is not None, .08 if shot is None or shot[1] < .5 else .02, 0.0, 30.0, n, s.GRAVITY, AIR)
                got += e[2] == 2
                tries += 1
        off = []
        for v1 in (13.0, 21.0, 29.0):
            home = min(names, key=lambda w: abs(float(np.interp(p[-1, 2] + 10, R.lines[w][:, 2], R.lines[w][:, 0])) - p[-1, 0]))
            e = ride(*R.g, R.lines[home], R.lips[:0], R.segs, p[1, 0], p[1, 2], v1, p[1, 1] + .5, min(p[-1, 2] + 160, s.FINISH), 1.0, 0, False, .08, 0.0, 60.0, -1, s.GRAVITY, AIR)
            after = [q for q in e[1] if q[3] >= p[-1, 2] - 3]
            off.append(max([q[6] for q in after if q[0] == 1], default=0))
            if e[2] != 1 or any(q[0] in (2, 5, 6) for q in after):
                fail("rail", rid, "leaves the rider in trouble at", v1, "m/s")
        out["rails"][rid] = dict(reach=f"{got}/{tries}", way=way, length=round(float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())), leave=round(float(max(off)), 1))
        if got < 3:
            fail("rail", rid, "is hard to reach:", got, "of", tries, "tries")
        if max(off) > 16:
            fail("rail", rid, "ends in a hard fall:", round(float(max(off)), 1), "m/s")
        d = np.diff(p, axis=0)
        a = np.degrees(np.arctan2(d[:, 1], np.hypot(d[:, 0], d[:, 2])))
        if a.max() > 14 or a.min() < -50:
            fail("rail", rid, "is too steep", a.min().round(), a.max().round())
    # riders put down anywhere: does anyone get stuck
    rng = np.random.default_rng(5)
    lost, spots, N, fell = 0, [], 300, 0
    for _ in range(N):
        z = float(rng.uniform(60, s.FINISH - 150))
        here = [r for r in s.roads if r["z0"] + 20 < z < r["z1"] - 20]
        if here and rng.random() < .5:
            r = here[rng.integers(len(here))]
            u = float(r["u"](z)) + rng.uniform(-.8, .8) * r["w"]
        else:
            u = float(rng.uniform(-.9, .9) * s.floor_w(z))
        x = float(s.centre(z)) + u
        zn = min(z + 40, s.FINISH)  # the nearest route that is not up a bank: nobody rides uphill to one
        w = min(names, key=lambda k: abs(float(s.way(k)(zn)) - u) + 6 * max(0.0, float(on_way(s, k, zn)[1]) - float(s.terrain(float(s.centre(zn)) + u, zn))))
        zs = np.arange(s.Z0, s.Z1 + 30)  # they ride down from where they are and drift over to that route within 50 m
        f = np.clip((zs - z) / 50, 0, 1)
        line = R.lines[w].copy()
        line[:, 0] = np.interp(zs, line[:, 2], line[:, 0]) * f + (s.centre(zs) + u) * (1 - f)
        e = R.go(w, "calm", z0=z, x0=x, v0=6.0, rails=False, line=line)
        st = [q for q in e[1] if q[0] == 5]
        fell += any(q[0] == 6 for q in e[1])
        if st or e[2] != 1:
            lost += 1
            spots.append((round(z), round(u), round(st[0][3]) if st else -1))
    out["stuck"], out["fell"] = f"{lost}/{N}", f"{fell}/{N}"
    if lost:
        fail(lost, "of", N, "riders put down at random needed carrying: (from z, u, stopped at z)", spots[:8])
    # how much mountain the headset sees at once, next to the first slope
    out["view"] = view_cost(s)
    out["bad"] = bad
    out["flights"] = flights
    out["logs"] = logs
    return out


def roofed(s, eye, at):
    """Under a roof the eye only gets out through the far mouth."""
    for c in s.CEILINGS:
        if c["z0"] < eye[2] < c["z1"] < at[2]:
            f = (c["z1"] - eye[2]) / (at[2] - eye[2])
            x, y = eye[0] + (at[0] - eye[0]) * f, eye[1] + (at[1] - eye[1]) * f
            m = float(s.centre(c["z1"]) + c["u"](c["z1"]))
            if abs(eye[0] - float(s.centre(eye[2]) + c["u"](eye[2]))) < c["w"] and (abs(x - m) > c["w"] or y > float(s.terrain(m, c["z1"])) + c["h"]):
                return True
    return False


def view_cost(s, rows=False):
    """Mean and worst number of 100 m terrain pieces in sight along every route: near (full) and far (light version)."""
    out, g = [], s.grid()
    qz = [q for i in range(int((s.Z1 - 20) // 100) + 1) for q in (35 + i * 100, 70 + i * 100, 105 + i * 100)]
    dots = {q: [[float(g["cx"][k]) + u, float(g["snow"][k, 190 + u]) + 1.5, float(q)] for u in (-110, -60, -30, 0, 30, 60, 110)] for q in qz for k in [min(int(q - s.Z0), len(g["zz"]) - 1)]}
    for way in s.WAYS:
        for z in np.arange(40, s.FINISH - 20, 60.0):
            eye = on_way(s, way, z) + [0, EYE, 0]
            near = far = 0
            for i in range(int((z - 20) // 100), int((s.Z1 - 20) // 100) + 1):
                a = 20 + i * 100
                if a - z > s.HAZE:
                    break
                if a - z < 0 or any(sight(s, eye, p) and not roofed(s, eye, p) for q in (a + 15, a + 50, a + 85) if q > z for p in dots[q]):
                    if a - z < 260:
                        near += 1
                    else:
                        far += 1
            out.append((z, near, far))
    if rows:
        return out
    r = np.array(out)
    return dict(near=round(float(r[:, 1].mean()), 1), far=round(float(r[:, 2].mean()), 1), worst=int((r[:, 1] * 4 + r[:, 2]).max()))


# ---- what tools/slope_build.py wants of a course ----------------------------
def ready(g, at):
    """Lets the builder take a course file as it is: the level place behind the start, where the cable car ends, gates as wide as the ways, and the names it asks for."""
    s = g["S"]
    snow, edge, course0 = s.terrain, s.rim, s.course

    def back(f):
        def h(x, z):
            x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
            y = f(x, np.maximum(z, 24.0))
            d = np.maximum(24.0 - z, 0)
            if d.max(initial=0) > 0:
                y = y + 5.5 * smooth(16, 40, d) - 34 * smooth(48, 104, d) + smooth(6, 30, d) * (noise(x, z, 17, 41) * 1.1 + noise(x, z, 7, 42) * .3) - smooth(4, 30, d) * .004 * np.maximum(np.abs(x) - 20, 0) ** 2
            return y
        return h

    def course():
        c = course0()
        c["at"] = list(at)
        zz = [q[2] for q in c["line"]]
        for q in c["gates"]:
            z = q["position"][2]
            mid, wide = q["position"][0] - float(s.centre(z)), float(s.floor_w(z))
            reach = max(abs(float(np.interp(z, zz, [p[0] for p in w])) - q["position"][0]) for w in c["ways"].values())
            q["half"] = round(max(13.0, min(max(reach + 7, .6 * wide if z > 300 else 0), wide - 3 - abs(mid))), 1)
        return c
    g.update(terrain=back(snow), rim=back(edge), course=course, Z0=s.Z0, START=s.START, HUB=HUB, CUTS=s.roads, AT=list(at), noise=noise, smooth=smooth, pchip=pchip, mask=mask)
    for k in ("ARCHES", "SHELVES", "ROOFS", "HOUSES", "GULLIES", "ISLANDS", "DECKS", "CEILINGS", "CRACKS", "TOWERS"):
        g.setdefault(k, [])
