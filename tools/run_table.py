"""The mountains as models for the hut's map table, for tools/table_map.py (Ember Bowl adds its volcano in ember_table.py, First Thaw has thaw_table.py).
What is ridden comes from the mountain itself, seen from above (tools/table_scan.py) and wound as it is (table_wind.py): the start towards the door, the finish
towards the seats, true to scale however long it is. What stands round it, where nobody gets to, is made up for the table. Nothing here knows a mountain's length:
what lies at a certain place is found by its name in the course's sections and decks.
python tools/run_table.py City [folder]      shows one alone"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from table_wind import Wind, folder, scan  # noqa: E402
from thaw_table import R, ease, noise, ridged  # noqa: E402

# high: how high the start stands over the finish on the table. relief: how much stronger than life the banks and humps beside the way are. wide: metres beside
# the way that are the mountain's own. plain: how far the open country reaches, on the table. crag: how high the ridges beyond it. wood: how near to the way trees stand
REAL, ALL, ROWS = 118, 256, (132, 216, 300)  # the city's houses: how many of its own, how many in all, and how many metres beside the ride the rows of more stand
LOOKS = {
    "Village": dict(high=.47, relief=1.0, wide=115.0, plain=.15, crag=.27, wood=.05),
    "Ember": dict(high=.42, relief=1.7, wide=110.0, plain=.30, crag=.0, wood=9),
    "City": dict(high=.46, relief=1.5, wide=115.0, plain=.27, crag=.28, wood=.20),
    "Rails": dict(high=.48, relief=1.7, wide=110.0, plain=.15, crag=.30, wood=.11),
    "Wave": dict(high=.40, relief=1.7, wide=105.0, plain=.15, crag=.30, wood=9),
    "Abyss": dict(high=.46, relief=1.1, wide=105.0, plain=.40, crag=.30, wood=.38),
    "Fair": dict(high=.43, relief=1.7, wide=110.0, plain=.24, crag=.30, wood=.20),
    "Dragon": dict(high=.44, relief=1.7, wide=120.0, plain=.22, crag=.30, wood=.19),
    "Moon": dict(high=.46, relief=1.7, wide=110.0, plain=.34, crag=.30, wood=9),
}
DARK = [("Three Mouths", "The Twist"), ("The Moulin", "The Throat")]  # where the Black Abyss runs through the depths of the ice


def read(name, file, other):
    p = folder(name) / file
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else other


class Run:
    def __init__(self, name, **where):
        self.name, q = name, LOOKS[name]
        self.high, self.relief, self.wide, self.plain, self.crag, self.wood = (q[k] for k in ("high", "relief", "wide", "plain", "crag", "wood"))
        self.course = read(name, "course.json", None)
        self.wind = w = Wind(name, self.course, **where)
        self.sc = w.sc
        line = np.array(self.course["line"])
        self.start, self.finish = w.start, w.finish
        self.line = line[(line[:, 2] >= self.start) & (line[:, 2] <= self.finish)]
        z = np.load(scan(name))
        self.xs, self.zs = z["xs"], z["zs"]
        self.step = float(self.xs[1] - self.xs[0])
        if self.zs[-1] < self.finish or np.abs(np.interp(self.line[::10, 2], self.zs, z["h"][np.arange(len(self.zs)), np.clip(np.searchsorted(self.xs, np.interp(self.zs, line[:, 2], line[:, 0])), 0, len(self.xs) - 1)]) - self.line[::10, 1]).mean() > 25:
            raise SystemExit(f"{name}: the scan is not of this course. Run: bash tools/hub_run.sh table_scan.py {name}")
        for made in (folder(name) / f"{name}{q}.fbx" for q in ("Terrain", "Solid", "Mass")):
            if made.exists() and made.stat().st_mtime > scan(name).stat().st_mtime:
                print(f"{name}: {made.name} is newer than its scan (tools/table_scan.py)")
        h = z["h"]
        near = ndi.distance_transform_edt(~np.isfinite(h), return_distances=False, return_indices=True)
        self.h = h[tuple(near)]
        self.c = ndi.gaussian_filter(z["c"][tuple(near)], (2.6 / self.step, 2.6 / self.step, 0))
        self.mid = np.interp(self.zs, line[:, 2], line[:, 0])
        self.fall = ndi.gaussian_filter1d(np.interp(self.zs, line[:, 2], line[:, 1]), 28 / self.step, mode="nearest")
        self.low, self.peak = (float(np.interp(q, self.zs, self.fall)) for q in (self.finish, self.start))
        dev = np.clip(self.h - self.fall[:, None], -40, 60)
        self.dev = ndi.gaussian_filter(dev, 4.0 / self.step)
        self.tops = np.nan_to_num(np.fmax(z["built"], z["solid"]) if "built" in z and "solid" in z else z["solid"] if "solid" in z else h * np.nan, nan=-9e3)
        # how high the mountain's own ground ends beside the way, both sides: the made-up country begins there
        u = self.xs[None] - self.mid[:, None]
        on = (np.abs(u) > self.wide * .85) & (np.abs(u) < self.wide * 1.25)
        edge = (self.dev * on).sum(1) / np.maximum(on.sum(1), 1)
        self.bank = np.interp(w.wz, self.zs, ndi.gaussian_filter1d(np.clip(edge, -5, 45), 60 / self.step, mode="nearest"))
        self.bank *= ease(self.start - 20, self.start + 180, w.wz) * (1 - ease(self.finish - 260, self.finish + 40, w.wz))  # the way comes out of level ground and opens into it
        self.known = {}
        self.wider = float(np.clip(self.sc / 1000, 1, 1.7))
        self.houses = self.town() if name == "City" else []

    def drop(self, wz):
        """The way's height over the finish on the table, without its humps."""
        return (np.interp(wz, self.zs, self.fall) - self.low) / (self.peak - self.low) * self.high

    def part(self, a, b=None):
        """From where to where a section goes, or a row of them; None when the course has no such name."""
        q = [[s for s in self.course["sections"] if s["name"].lower().removeprefix("the ") == n.lower().removeprefix("the ")] for n in (a, b or a)]
        return (q[0][0]["start"], q[1][0]["end"]) if all(q) else None

    def grid(self, a, wx, wz):
        return ndi.map_coordinates(a, [(wz - self.zs[0]) / self.step, (wx - self.xs[0]) / self.step], order=1, mode="nearest")

    def place(self, x, y):
        """What the way knows about every table place: distance, straight place, share of the mountain's own ground, height of the fall there."""
        key = (x.shape, float(x.flat[0]), float(y.flat[0]), float(y.flat[-1]))
        if key not in self.known:
            d, zn = self.wind.near(x, y)
            wx, wz = self.wind.back(x, y, d)
            u = np.abs(wx - np.interp(wz, self.zs, self.mid))
            k = (1 - ease(self.wide * .8, self.wide * 1.1, u)) * ease(-30, 25, wz) * (1 - ease(self.finish + 30, self.finish + 85, wz))
            self.known[key] = d, zn, wx, wz, k, self.wind.soft(self.drop(self.wind.wz), x, y), self.wind.soft(self.bank, x, y)
        return self.known[key]

    def height(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        d, zn, wx, wz, k, fall, bank = self.place(x, y)
        r = np.hypot(x, y)
        crag = ridged(x + .03 * noise(x, y, .1, 81), y + .03 * noise(x, y, .1, 82), .23, 31)
        # a wide valley floor falling with the way, mountains along both its sides, and the one it all came down from behind the start
        if self.name == "Wave":  # frozen seas: long crests one behind the other, steep towards the land
            t = (y + .55 * noise(x, y, .55, 61) + .10 * noise(x, y, .2, 62) + .30 * x) * 4.6
            t = t - np.floor(t)
            crag = np.where(t < .74, (t / .74) ** 2.2, 1 - ease(.74, 1.0, t)) * np.clip(.65 + .9 * noise(x, y, .24, 63), .05, 1.2)
        if self.name == "Moon":  # no ridges: round hills, and craters of every size
            crag = .30 + .55 * noise(x, y, .30, 64)
        behind = (x - self.wind.first[0]) * self.wind.up[0] + (y - self.wind.first[1]) * self.wind.up[1]  # how far behind the start
        beside = (x - self.wind.first[0]) * self.wind.up[1] - (y - self.wind.first[1]) * self.wind.up[0]
        back = ease(.0, .10, behind)
        side = ease(self.plain, self.plain + .16, d + self.foot(x, y))
        ground = fall + self.relief * bank / self.sc
        out = ground * (1 - .35 * side) + side * (.06 + self.crag * crag) * (1 - ease(.90, 1.06, r))
        out = out + (1 - side) * .010 * noise(x, y, .12, 7) * ease(.04, .09, d)
        if self.name == "Moon":
            out = out + .11 * self.craters(x, y) * (1 - ease(.86, 1.0, r))
        if self.name == "Abyss":  # a glacier, torn open across the fall
            out = out - .035 * self.torn(x, y)[0]
        peak = np.exp(-((beside / .30) ** 2 + ((behind - .13) / .10) ** 2))
        out = out + back * (.17 * peak * (.5 + .9 * crag) + .20 * (crag - .35) * ease(.05, .2, d))
        real = self.drop(wz) + self.relief * (self.grid(self.dev, wx, wz) + np.where(k > 0, self.wind.b.lift(np.clip(wx, -200, 200), wz), 0)) / self.sc
        h = out * (1 - k) + real * k
        if self.name == "Dragon":  # it lies on top, twice as high as it is
            bx, clear = self.parted(wx, wz)
            h = h + 1.9 * self.relief * clear * self.grid(ndi.gaussian_filter(np.clip(self.tops - self.h, 0, 30), 2 * self.wider / self.step), bx, wz) / self.sc
        return .035 + np.maximum(h, 0) * (1 - ease(.76, 1.09, r) * (1 - k * .6)) + ease(.80, .90, r) * ease(1.09, 1.0, r) * .05 * (ridged(x, y, .16, 41) - .5) * ease(.1, .3, h) * (1 - k)

    def parted(self, wx, wz):
        """What stands over the ride itself (the dragon's ribs and skull) opens along the red line and lies to both sides of it, on a long mountain wider than life:
        where to look in the mountain's own metres, and how much of it shows, 0 on the line to 1 beside it."""
        mid = np.interp(wz, self.zs, self.mid)
        u, free = wx - mid, .0085 * self.sc  # the line with its white edge is 12 mm wide on the table
        a = np.abs(u)
        return mid + np.sign(u) * np.maximum(a - free, 0) / self.wider, ease(free, free + .004 * self.sc, a) * (1 - ease(185, 205, a))

    def foot(self, x, y):
        """The ridges' feet reach out into the plain and draw back."""
        return (.07 * noise(x, y, .27, 5) + .03 * noise(x, y, .1, 6)) * min(1, self.plain / .25)

    def craters(self, x, y):
        """Rims up, floors down; none lies across the way."""
        rng, out = np.random.default_rng(8), 0
        for r in [.17, .14, .11] + [.075] * 7 + [.045] * 18 + [.028] * 40:
            a, q = rng.uniform(0, 2 * np.pi), .95 * np.sqrt(rng.random())
            if q > .82 or self.wind.near(np.array([q * np.cos(a)]), np.array([q * np.sin(a)]))[0][0] < r * 1.35 + .045:
                continue
            d = np.hypot(x - q * np.cos(a), y - q * np.sin(a)) / r
            out = out + r * 3.4 * (np.exp(-((d - 1) / .22) ** 2) - .9 * ease(1.0, .55, d))
        return out

    def torn(self, x, y):
        """How deep the glacier is torn at a place, 0 to 1: cracks across the fall; and the depths the way goes down into."""
        d, zn, *_ = self.place(x, y)
        behind = (x - self.wind.first[0]) * self.wind.up[0] + (y - self.wind.first[1]) * self.wind.up[1]
        t = np.abs(np.sin((y + .22 * noise(x, y, .4, 65) + .02 * noise(x, y, .06, 69)) * 40))
        cracks = ease(.26, .06, t) * ease(-.1, .3, noise(x, y, .13, 66)) * ease(.07, .12, d) * ease(.56, .42, d) * ease(0, -.1, behind) * ease(-.85, -.7, y)
        big = 0
        for a, b in filter(None, (self.part(*q) for q in DARK)):
            big = np.maximum(big, ease(a, a + 90, zn) * ease(b, b - 80, zn))
        return cracks, big * ease(.030, .017, d + .007 * noise(x, y, .05, 67))

    def town(self):
        """The houses, on the table: middle, sides, turn and height. The mountain's own (the biggest, and none on top of another), then more of the kind in rows along the ride, a street between each."""
        over = self.tops - self.h
        found = []
        on = over > 7
        flat = np.abs(self.tops - ndi.median_filter(self.tops, 3)) < 2.5
        for lo in range(8, 130, 5):  # houses that touch differ in height: one slice at a time
            lab, n = ndi.label(on & flat & (over >= lo) & (over < lo + 9))
            for i, box in enumerate(ndi.find_objects(lab), 1):
                part = lab[box] == i
                if part.sum() * self.step ** 2 < 136:
                    continue
                j, k = np.nonzero(part)
                j, k = j + box[0].start, k + box[1].start
                (cx, cz), (w, l), a = cv2.minAreaRect(np.stack([self.xs[k], self.zs[j]], 1).astype(np.float32))
                if max(w, l) > 44 or min(w, l) < 8 or part.sum() * self.step ** 2 < .6 * w * l:
                    continue
                if self.start < cz < self.finish + 60:
                    found.append((float(np.median(over[j, k])) * w * l, cx, cz, w + 2, l + 2, a, float(np.median(over[j, k]))))
        out, more, last = [], 1.25, 0  # a little larger than life, and so not every one of them
        for _, cx, cz, w, l, a, tall in sorted(found, reverse=True):
            x, y = (float(q[0]) for q in self.wind.on(cx, cz))
            size = max(w, l) * more / self.sc
            off = float(self.wind.near(np.array([x]), np.array([y]))[0][0]) - np.hypot(w, l) * more / self.sc * .5
            if len(out) < REAL and off > .009 and all(np.hypot(x - o[0], y - o[1]) > (size + max(o[2:4])) * .52 for o in out):
                across, _ = self.wind.turn(cx, cz)
                out.append((x, y, w * more / self.sc, l * more / self.sc, np.degrees(np.arctan2(across[1], across[0])) + 180 - a, min(tall * 1.6 / self.sc, .012 + off * .5)))  # none so tall that it hides the way
        rng, real, far = np.random.default_rng(4), len(out), self.finish - self.start
        z = np.linspace(self.start, self.finish, 400)
        busy = np.exp(-((z[:, None] - np.array([q[2] for q in found])) / 130) ** 2).sum(1)  # where the mountain itself has its houses there is town, and none where the ride leaves it
        self.busy = z, np.clip(busy / np.percentile(busy, 70), 0, 1)
        rows = []
        for row, u in [*enumerate(ROWS)] * 3:  # what the first round leaves open the next ones fill with smaller houses
            for side in (-1, 1):
                at, less = self.start + 60 + rng.uniform(0, 30), .72 if len(rows) > 300 else 1
                while at < self.finish - 20:
                    long, deep = rng.uniform(52, 76) * less, rng.uniform(50, 66) * less
                    mid = at + long / 2
                    if (mid // 62) % 6 != 5:  # a side street
                        town = np.interp(mid, *self.busy)
                        rows.append((town - 2 * (less < 1) + .7 * np.exp(-(((mid - self.start) / far - .45) / .26) ** 2) - .30 * row + rng.normal(0, .10), mid, side * u, long, deep, town))
                    at += long + 9
        for score, mid, u, long, deep, town in sorted(rows, reverse=True):
            if len(out) >= ALL:
                break
            if town < .25:
                continue
            wx = float(np.interp(mid, self.zs, self.mid)) + u
            x, y = (float(q[0]) for q in self.wind.on(wx, mid))
            across, _ = self.wind.turn(wx, mid)
            box = ((x, y), (deep / self.sc, long / self.sc), float(np.degrees(np.arctan2(across[1], across[0]))))
            d = float(self.wind.near(np.array([x]), np.array([y]))[0][0]) - np.hypot(deep, long) / self.sc * .5
            wide = lambda q, s: ((q[0] * 100, q[1] * 100), (q[2] * 100 + s, q[3] * 100 + s), q[4])  # noqa: E731
            if d < .012 or np.hypot(x, y) > .90 or any(np.hypot(x - o[0], y - o[1]) < .06 and cv2.rotatedRectangleIntersection(wide((x, y, *box[1], box[2]), .12), wide(o, .12))[0] for o in out):
                continue
            out.append((x, y, *box[1], box[2], min(rng.uniform(.018, .034) * (.75 + .55 * max(score, 0)), .012 + d * .75)))
        print(self.name, "houses", len(found), "shown", real, "and made up", len(out) - real)
        return out

    def trains(self):
        """Each train on its line: middle, turn (the way it runs, on the table), half length and whether it is the express. Not the wagons on their rope."""
        return [(t["at"][0], t["at"][2], t["yaw"], t["long"], t["kind"] == "express") for t in read(self.name, "trains.json", []) if t["kind"] != "cars"]

    def tracks(self):
        out = []
        for x, z, a, *_ in self.trains():
            a, s = np.radians(a), np.linspace(-150, 150, 13)  # a train runs along its own x
            out.append(np.stack(self.wind.on(x + np.cos(a) * s, z - np.sin(a) * s), 1))
        return out

    def paint(self, n=1024):
        """The picture (row 0 at the bottom, 0 to 1 as a screen shows it), and nothing in its fourth channel."""
        g = (np.arange(n) + .5) / n * 2 * R - R
        X, Y = np.meshgrid(g, g)
        d, zn, wx, wz, k, *_ = self.place(X, Y)
        h = self.height(X, Y)
        dy, dx = np.gradient(ndi.gaussian_filter(h, 1.0) + .008 * ridged(X, Y, .055, 91) * ease(self.plain - .05, self.plain + .1, d), g[1] - g[0])
        steep, rough = np.hypot(dx, dy), noise(X, Y, .05, 51) + .5 * noise(X, Y, .02, 52)
        steep = steep + ease(.72, .84, np.hypot(X, Y)) * (1.6 * (ridged(X, Y, .13, 41) - .72) - .35)  # the outside of the model is all steep: spurs keep their rock, gullies their snow
        rock = ease(.95, 1.35, steep + .16 * rough)[..., None]
        if self.name not in ("Wave", "Moon"):
            behind = (X - self.wind.first[0]) * self.wind.up[0] + (Y - self.wind.first[1]) * self.wind.up[1]
            rock = rock * np.maximum(ease(self.plain - .07, self.plain + .03, d), ease(.05, .14, behind))[..., None]  # the country beside the way is all snow
        c = np.array([.80, .86, .95]) + .035 * rough[..., None]
        if self.name == "Wave":  # green ice where it is steep, dark water between the crests in front
            rock = ndi.gaussian_filter(ndi.maximum_filter(ease(.35, .80, steep + .16 * rough), 7), .8)[..., None]  # green right up over the crest
            c = c * (1 - rock) + (np.array([.05, .36, .32]) + np.array([.10, .22, .18]) * ease(.0, .9, noise(X, Y, .04, 68))[..., None]) * rock
            sea = (ease(.13, .22, d) * ease(-.45, -.70, Y + .1 * rough))[..., None]
            c = c * (1 - sea) + (np.array([.05, .20, .22]) + .05 * rough[..., None]) * sea
        elif self.name == "Moon":
            c = np.array([.64, .625, .65]) + .06 * rough[..., None] + .12 * ease(-.1, .5, noise(X, Y, .35, 74))[..., None] + .16 * ease(.30, .08, d)[..., None]
            c = c * (1 - rock * .45)
        else:
            c = c * (1 - rock) + (np.array([.42, .36, .30]) if self.name == "Village" else np.array([.46, .44, .43])) * (.85 + .22 * rough[..., None]) * rock
        k = k[..., None]
        own = np.stack([self.grid(self.c[..., q], wx, wz) for q in range(3)], -1)
        own = np.clip(own, 0, 1) * np.array([.84, .89, .96])
        if self.name == "Moon":
            own = own * np.array([1.0, .97, .95])
        c = c * (1 - k) + own * k
        glow = np.zeros((n, n), np.float32)
        if self.name == "Dragon":  # the creature itself, old ivory, with its shade beside it and its heart alight
            over = self.tops - self.h
            bx, clear = self.parted(wx, wz)
            bone = self.grid((ndi.maximum_filter(np.where(over > 1.5, 1.0, 0.0), round(4 * self.wider / self.step))).astype(float), bx, wz)[..., None] * clear[..., None]
            shade = self.grid(ndi.gaussian_filter(np.where(over > 1.5, 1.0, 0.0), 2.4 * self.wider / self.step), self.parted(wx - 9 * self.wider, wz)[0], wz - 9 * self.wider)[..., None] * clear[..., None]
            c = c * (1 - .45 * shade * np.array([1, .85, .55]))
            c = c * (1 - bone) + np.array([.93, .80, .56]) * (.92 + .16 * rough[..., None]) * bone
            hx, _, hz = read(self.name, "heart.json", [0, 0, -999])
            heart = np.exp(-((wx - hx) ** 2 + ((wz - hz) * .6) ** 2) / (17 * self.wider) ** 2)
            c = c * (1 - heart[..., None]) + np.array([.16, .95, .42]) * heart[..., None]
            glow = np.maximum(glow, heart * .9)
        if self.name == "Fair":  # midnight: blue snow, dark rock
            c = c * np.array([.40, .47, .70])
        if self.name in ("Fair", "Moon"):
            warm = np.zeros((n, n), np.float32)
            for q in read(self.name, "lamps.json", []):
                px, py = (float(v[0]) for v in self.wind.on(q[0], q[2]))
                cv2.circle(warm, (int((px + R) / (2 * R) * n * 16), int((py + R) / (2 * R) * n * 16)), 26, 1.0, -1, cv2.LINE_AA, 4)
            wide = np.clip(ndi.gaussian_filter(warm, 4) * 1.6, 0, 1)
            tint = np.array([1.0, .72, .34]) if self.name == "Fair" else np.array([.30, .92, .95])
            on = np.clip(warm + .55 * wide, 0, 1)
            c = c * (1 - on[..., None] * .85) + tint * on[..., None] * .85
            glow = np.maximum(glow, np.clip(warm * .9 + wide * .30, 0, 1))
        if self.name == "Abyss":
            t = ndi.gaussian_filter(np.maximum(*self.torn(X, Y)), 1.0)[..., None]
            rim = np.clip(ndi.gaussian_filter(t[..., 0], 7) * 1.8, 0, 1)[..., None]
            c = c * (1 - rim * np.array([.62, .22, .06]))
            c = c * (1 - t) + np.array([.02, .07, .16]) * t
        for way in self.tracks():  # the railway: a dark bed with two bright rails
            c = np.ascontiguousarray(c, np.float64)
            for col, w in (((.26, .20, .17), 7), ((.62, .60, .58), 4), ((.26, .20, .17), 2)):
                cv2.polylines(c, [np.int32((way + R) / (2 * R) * n * 16).reshape(-1, 1, 2)], False, col, w, cv2.LINE_AA, 4)
        if self.houses:  # streets between the rows and across them, and the blue shade each house throws on the snow
            road, z = np.zeros((n, n), np.float32), np.arange(self.start + 40, self.finish, 12.0)
            mid, town = np.interp(z, self.zs, self.mid), np.interp(z, *self.busy) > .3
            ways = [(mid + side * u, z, town) for u in ((ROWS[0] + ROWS[1]) / 2, (ROWS[1] + ROWS[2]) / 2) for side in (-1, 1)]
            for e in np.arange(5.5 * 62, self.finish, 6 * 62):
                u = np.linspace(95, ROWS[2] + 40, 12)
                ways += [(np.interp(e, self.zs, self.mid) + side * u, 0 * u + e, np.full(12, np.interp(e, *self.busy) > .3)) for side in (-1, 1)]
            for wx, wz, on in ways:
                p = np.int32((np.stack(self.wind.on(wx, wz), 1) + R) / (2 * R) * n * 16)
                for q, r, t in zip(p[:-1], p[1:], on):
                    if t:
                        cv2.line(road, tuple(int(v) for v in q), tuple(int(v) for v in r), 1.0, 4, cv2.LINE_AA, 4)
            road = ndi.gaussian_filter(road, .7)[..., None] * (1 - k)
            c = c * (1 - road * .55) + np.array([.36, .39, .45]) * road * .55
            shade = np.zeros((n, n), np.float32)
            for hx, hz, w, l, a, tall in self.houses:
                px, py = cv2.boxPoints(((hx, hz), (w, l), a)).T
                far = min(tall, .05) * .40
                pts = np.concatenate([np.stack([px, py], 1), np.stack([px - far, py - far * .6], 1)])
                cv2.fillConvexPoly(shade, cv2.convexHull(np.float32((pts + R) / (2 * R) * n * 16)).astype(np.int32), 1.0, cv2.LINE_AA, 4)
            shade = ndi.gaussian_filter(shade, 1.1)[..., None]
            c = c * (1 - shade * np.array([.30, .23, .13]))
        dots = np.zeros((n, n), np.float32)  # woods on the hills' feet
        rng = np.random.default_rng(5)
        qx, qy = rng.uniform(-1.05, 1.05, 16000), rng.uniform(-1.05, .85, 16000)
        ij = np.clip(((np.stack([qy, qx]) + R) / (2 * R) * n).astype(int), 0, n - 1)
        ok = ((d + 1.3 * self.foot(X, Y))[ij[0], ij[1]] > self.wood) & (rock[..., 0][ij[0], ij[1]] < .5) & (noise(qx, qy, .16, 71) > .0)
        for a, b in np.stack([qx, qy], 1)[ok]:
            cv2.circle(dots, (int((a + R) / (2 * R) * n * 16), int((b + R) / (2 * R) * n * 16)), 21, 1.0, -1, cv2.LINE_AA, 4)
        c = c * (1 - dots[..., None] * .8) + np.array([.10, .20, .15]) * (.55 if self.name == "Fair" else 1) * dots[..., None] * .8
        lit = np.clip(1 + .30 * dx - .22 * dy, .55, 1.12)[..., None]
        return (np.clip(c * lit, 0, 1) * 255 + .5).astype(np.uint8), glow.astype(np.float32)


if __name__ == "__main__":
    from PIL import Image
    m = Run(sys.argv[1])
    pic, _ = m.paint()
    g = (np.arange(1024) + .5) / 1024 * 2 * R - R
    X, Y = np.meshgrid(g, g)
    h = m.height(X, Y)
    print("highest", h.max())
    d = np.gradient(h, g[1] - g[0])
    shade = np.clip(1 - .25 * d[0] + .35 * d[1], .5, 1.3)
    Image.fromarray(np.concatenate([pic[::-1], np.clip(pic[::-1] * shade[::-1, :, None], 0, 255).astype(np.uint8)], 1)).save((Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "output/hub/map") / f"run_{sys.argv[1]}.jpg", quality=88)
