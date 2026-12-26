"""The narrow mountains (a street, a railway, a wave, an abyss) as models for the hut's map table, for tools/table_map.py.
What is ridden comes from the mountain itself, seen from above (tools/table_scan.py), at 1 : SC: the start towards the door, the finish towards the seats.
What stands round it, where nobody gets to, is made up for the table.      python tools/run_table.py City      shows one alone"""
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from thaw_table import R, ease, noise, ridged  # noqa: E402

LOOKS = {
    "City": dict(sc=1240.0, top=.70, tall=.88, wide=150.0, plain=.50),
    "Rails": dict(sc=1300.0, top=.72, tall=.90, wide=120.0, plain=.13),
    "Wave": dict(sc=1220.0, top=.70, tall=.70, wide=110.0, plain=.14),
    "Abyss": dict(sc=1220.0, top=.70, tall=.88, wide=110.0, plain=.42),
    "Fair": dict(sc=1240.0, top=.70, tall=.88, wide=120.0, plain=.30),
    "Dragon": dict(sc=1230.0, top=.70, tall=.88, wide=135.0, plain=.24),
    "Moon": dict(sc=1330.0, top=.70, tall=.86, wide=120.0, plain=.40),
}


class Run:
    def __init__(self, name):
        self.name, q = name, LOOKS[name]
        self.sc, self.top, self.tall, self.wide, self.plain = (q[k] for k in ("sc", "top", "tall", "wide", "plain"))
        self.course = json.loads((ROOT / f"Assets/Alpspace/{name}/course.json").read_text(encoding="utf-8"))
        line = np.array(self.course["line"])
        self.line = line[(line[:, 2] >= self.course["start"]) & (line[:, 2] <= self.course["finish"])]
        z = np.load(ROOT / f"output/hub/map/scan_{name}.npz")
        self.xs, self.zs = z["xs"], z["zs"]
        h = z["h"]
        near = ndi.distance_transform_edt(~np.isfinite(h), return_distances=False, return_indices=True)
        self.h, self.c = h[tuple(near)], z["c"][tuple(near)]
        self.mid = np.interp(self.zs, line[:, 2], line[:, 0])
        self.fall = ndi.gaussian_filter1d(np.interp(self.zs, line[:, 2], line[:, 1]), 14, mode="nearest")
        self.low = float(self.fall[-1])
        self.tops = np.nan_to_num(np.maximum(np.nan_to_num(z["built"], nan=-9e3), np.nan_to_num(z["solid"], nan=-9e3)) if "built" in z else z["solid"], nan=-9e3)
        self.houses = self.town() if name == "City" else []

    def spot(self, wx, wz):
        return -np.asarray(wx, float) / self.sc, self.top - np.asarray(wz, float) / self.sc

    def world(self, x, y):
        return -np.asarray(x, float) * self.sc, (self.top - np.asarray(y, float)) * self.sc

    def grid(self, a, wx, wz):
        return ndi.map_coordinates(a, [(wz - self.zs[0]) / 2, (wx - self.xs[0]) / 2], order=1, mode="nearest")

    def middle(self, y):
        """Where the way runs on the table at this y, and how high."""
        wz = (self.top - y) * self.sc
        return -np.interp(wz, self.zs, self.mid) / self.sc, (np.interp(wz, self.zs, self.fall) - self.low) / self.sc * self.tall

    def height(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        wx, wz = self.world(x, y)
        xc, fall = self.middle(y)
        d, r = np.abs(x - xc), np.hypot(x, y)
        crag = ridged(x + .03 * noise(x, y, .1, 81), y + .03 * noise(x, y, .1, 82), .23, 31)
        # a wide valley floor falling with the way, mountains along both its sides, and the one it all came down from behind the start
        if self.name == "Wave":  # frozen seas: long crests one behind the other, steep towards the land
            t = (y + .55 * noise(x, y, .55, 61) + .10 * noise(x, y, .2, 62) + .30 * x) * 4.6
            t = t - np.floor(t)
            crag = np.where(t < .74, (t / .74) ** 2.2, 1 - ease(.74, 1.0, t)) * np.clip(.65 + .9 * noise(x, y, .24, 63), .05, 1.2)
        if self.name == "Moon":  # no ridges: round hills, and craters of every size
            crag = .30 + .55 * noise(x, y, .30, 64) + self.craters(x, y)
        back = ease(self.top - .03, self.top + .10, y)
        side = ease(self.plain, self.plain + .16, d + .05 * noise(x, y, .3, 5))
        rim = ease(.03, .13, d)  # beside the way the ground stands as high as the way's own banks
        out = (fall + .026 * rim) * (1 - .35 * side) + side * (.06 + .30 * crag) * (1 - ease(.90, 1.06, r))
        out = out + (1 - side) * .010 * noise(x, y, .12, 7)
        if self.name == "Moon":
            out = out + (1 - side) * .16 * self.craters(x + .31, y - .12) * ease(.09, .15, d)
        if self.name == "Abyss":  # a glacier, torn open across the fall
            out = out - .035 * self.torn(x, y)
        peak = np.exp(-(((x - xc) / .30) ** 2 + ((y - self.top - .13) / .10) ** 2))
        out = out + back * (.17 * peak * (.5 + .9 * crag) + .20 * (crag - .35) * ease(.05, .2, d))
        k = (1 - ease(self.wide * .8, self.wide * 1.1, np.abs(wx + xc * self.sc))) * ease(-30, 30, wz) * (1 - ease(1690, 1790, wz))
        real = (self.grid(self.h, wx, wz) - self.low) / self.sc * self.tall
        if self.name == "Dragon":  # it lies on top, twice as high as it is
            real = real + 1.9 * self.grid(ndi.gaussian_filter(np.clip(self.tops - self.h, 0, 30), .8), wx, wz) / self.sc
        h = out * (1 - k) + real * k
        return .035 + np.maximum(h, 0) * (1 - ease(.74, 1.09, r) * (1 - k * .6)) + ease(.80, .90, r) * ease(1.09, 1.0, r) * .05 * (ridged(x, y, .16, 41) - .5) * ease(.1, .3, h)

    def craters(self, x, y):
        """Rims up, floors down, in heights of a mountain."""
        rng, out = np.random.default_rng(8), 0
        for r in [.17, .14, .11] + [.075] * 7 + [.045] * 18 + [.028] * 40:
            a, q = rng.uniform(0, 2 * np.pi), .95 * np.sqrt(rng.random())
            d = np.hypot(x - q * np.cos(a), y - q * np.sin(a)) / r
            out = out + r * 3.4 * (np.exp(-((d - 1) / .22) ** 2) - .9 * ease(1.0, .55, d))
        return out

    def torn(self, x, y):
        """How deep the glacier is torn at a place, 0 to 1: cracks across the fall, and the great one the way goes down into."""
        xc, _ = self.middle(y)
        t = np.abs(np.sin((y + .22 * noise(x, y, .4, 65) + .02 * noise(x, y, .06, 69)) * 40))
        cracks = ease(.26, .06, t) * ease(-.1, .3, noise(x, y, .13, 66)) * ease(.10, .16, np.abs(x - xc)) * ease(.60, .45, np.abs(x - xc)) * ease(self.top, self.top - .1, y) * ease(-.85, -.7, y)
        wz = (self.top - y) * self.sc
        big = ease(.050, .030, np.abs(x - xc) + .012 * noise(x, y, .05, 67)) * ease(330, 420, wz) * ease(1330, 1250, wz)
        return np.maximum(cracks, big)

    def town(self):
        """Every house that stands there, as a box: middle, sides, turn and height over its ground, then more of the kind up to the hills."""
        over = self.tops - self.h
        out = []
        on = over > 7
        flat = np.abs(self.tops - ndi.median_filter(self.tops, 3)) < 2.5
        for lo in range(8, 130, 5):  # houses that touch differ in height: one slice at a time
            lab, n = ndi.label(on & flat & (over >= lo) & (over < lo + 9))
            for i, box in enumerate(ndi.find_objects(lab), 1):
                part = lab[box] == i
                if part.sum() < 34:
                    continue
                j, k = np.nonzero(part)
                j, k = j + box[0].start, k + box[1].start
                (cx, cz), (w, l), a = cv2.minAreaRect(np.stack([self.xs[k], self.zs[j]], 1).astype(np.float32))
                if max(w, l) > 40 or min(w, l) < 8 or part.sum() * 4 < .6 * w * l:
                    continue
                if all(np.hypot(cx - o[0], cz - o[1]) > 11 for o in out):
                    out.append((cx, cz, w + 2, l + 2, a, float(np.median(over[j, k]))))
        rng = np.random.default_rng(4)
        real = len(out)
        blocks = [(a * 62 + b * 9, 330 + b * 58, b) for b in range(25) for a in range(-11, 12) if b % 5 != 3]  # side streets run through it, and every fifth row is a wide one
        rng.shuffle(blocks)
        for bx, bz, b in blocks:
            if len(out) - real >= 150:
                break
            x, y = (float(q) for q in self.spot(bx + rng.normal(0, 4), bz + rng.normal(0, 4)))
            xc, _ = self.middle(y)
            d = abs(x - float(xc))
            wx, wz = (float(q) for q in self.world(x, y))
            if d * self.sc < 185 or d > self.plain + .05 or np.hypot(x, y) > .90 or rng.random() < (d - .16) * 1.9:
                continue
            if all(np.hypot(wx - o[0], wz - o[1]) > 46 for o in out):
                out.append((wx, wz, rng.uniform(26, 44), rng.uniform(26, 38), rng.normal(0, 2), rng.uniform(26, 70) * (1.25 - d * 1.3)))
        print(self.name, "houses", real, "and made up", len(out) - real)
        return out

    def trains(self):
        """Each train on its line: middle, half length, turn (the way it runs, on the table) and whether it is the express."""
        if self.name != "Rails":
            return []
        out = []
        for t in json.loads((ROOT / "Assets/Alpspace/Rails/trains.json").read_text(encoding="utf-8")):
            a = np.radians(t["yaw"])
            out.append((t["at"][0], t["at"][2], a, t["long"], t["kind"] == "express", t["at"][1]))
        return out

    def tracks(self):
        out = []
        for x, z, a, *_ in self.trains():
            way = np.array([np.cos(a), -np.sin(a)])  # a train runs along its own x
            p, q = (np.array([x, z]) + s * way * 150 for s in (-1, 1))
            out.append((self.spot(*p), self.spot(*q)))
        return out

    def paint(self, n=1024):
        """The picture (row 0 at the bottom, 0 to 1 as a screen shows it), and nothing in its fourth channel."""
        g = (np.arange(n) + .5) / n * 2 * R - R
        X, Y = np.meshgrid(g, g)
        wx, wz = self.world(X, Y)
        xc, _ = self.middle(Y)
        h = self.height(X, Y)
        dy, dx = np.gradient(ndi.gaussian_filter(h, 1.0) + .008 * ridged(X, Y, .055, 91) * ease(self.plain - .05, self.plain + .1, np.abs(X - xc)), g[1] - g[0])
        steep, rough = np.hypot(dx, dy), noise(X, Y, .05, 51) + .5 * noise(X, Y, .02, 52)
        steep = steep + ease(.72, .84, np.hypot(X, Y)) * (1.6 * (ridged(X, Y, .13, 41) - .72) - .35)  # the outside of the model is all steep: spurs keep their rock, gullies their snow
        rock = ease(.95, 1.35, steep + .16 * rough)[..., None]
        c = np.array([.80, .86, .95]) + .035 * rough[..., None]
        if self.name == "Wave":  # green ice where it is steep, dark water between the crests in front
            rock = ease(.35, .80, steep + .16 * rough)[..., None]
            c = c * (1 - rock) + (np.array([.05, .36, .32]) + np.array([.10, .22, .18]) * ease(.0, .9, noise(X, Y, .04, 68))[..., None]) * rock
            sea = (ease(.20, .30, np.abs(X - xc)) * ease(-.45, -.70, Y + .1 * rough))[..., None]
            c = c * (1 - sea) + (np.array([.05, .20, .22]) + .05 * rough[..., None]) * sea
        elif self.name == "Moon":
            c = np.array([.64, .625, .65]) + .06 * rough[..., None] + .12 * ease(-.1, .5, noise(X, Y, .35, 74))[..., None] + .16 * ease(.34, .10, np.abs(X - xc))[..., None]
            c = c * (1 - rock * .45)
        else:
            c = c * (1 - rock) + np.array([.46, .44, .43]) * (.85 + .22 * rough[..., None]) * rock
        k = ((1 - ease(self.wide * .8, self.wide * 1.1, np.abs(wx + xc * self.sc))) * ease(-30, 30, wz) * (1 - ease(1730, 1790, wz)))[..., None]
        own = np.stack([self.grid(self.c[..., q], wx, wz) for q in range(3)], -1)
        own = np.clip(own, 0, 1) * np.array([.84, .89, .96])
        if self.name == "Moon":
            own = own * np.array([1.0, .97, .95])
        c = c * (1 - k) + own * k
        glow = np.zeros((n, n), np.float32)
        if self.name == "Dragon":  # the creature itself, old ivory, with its shade beside it and its heart alight
            over = self.tops - self.h
            bone = self.grid((ndi.maximum_filter(np.where(over > 1.5, 1.0, 0.0), 2)).astype(float), wx, wz)[..., None] * k
            shade = self.grid(ndi.gaussian_filter(np.where(over > 1.5, 1.0, 0.0), 1.2), wx - 9, wz - 9)[..., None] * k
            c = c * (1 - .45 * shade * np.array([1, .85, .55]))
            c = c * (1 - bone) + np.array([.93, .80, .56]) * (.92 + .16 * rough[..., None]) * bone
            hx, _, hz = json.loads((ROOT / "Assets/Alpspace/Dragon/heart.json").read_text(encoding="utf-8"))
            heart = np.exp(-((wx - hx) ** 2 + ((wz - hz) * .6) ** 2) / 17 ** 2)
            c = c * (1 - heart[..., None]) + np.array([.16, .95, .42]) * heart[..., None]
            glow = np.maximum(glow, heart * .9)
        if self.name == "Fair":  # midnight: blue snow, dark rock
            c = c * np.array([.40, .47, .70])
        if self.name in ("Fair", "Moon"):
            warm = np.zeros((n, n), np.float32)
            for q in json.loads((ROOT / f"Assets/Alpspace/{self.name}/lamps.json").read_text(encoding="utf-8")):
                px, py = (float(v) for v in self.spot(q[0], q[2]))
                cv2.circle(warm, (int((px + R) / (2 * R) * n * 16), int((py + R) / (2 * R) * n * 16)), 40, 1.0, -1, cv2.LINE_AA, 4)
            wide = np.clip(ndi.gaussian_filter(warm, 5) * 2.2, 0, 1)
            tint = np.array([1.0, .72, .34]) if self.name == "Fair" else np.array([.30, .92, .95])
            on = np.clip(warm + .55 * wide, 0, 1)
            c = c * (1 - on[..., None] * .85) + tint * on[..., None] * .85
            glow = np.maximum(glow, np.clip(warm * .9 + wide * .30, 0, 1))
        if self.name == "Abyss":
            t = ndi.gaussian_filter(self.torn(X, Y), 1.0)[..., None]
            rim = np.clip(ndi.gaussian_filter(t[..., 0], 7) * 1.8, 0, 1)[..., None]
            c = c * (1 - rim * np.array([.62, .22, .06]))
            c = c * (1 - t) + np.array([.02, .07, .16]) * t
        for a, b in self.tracks():  # the railway: a dark bed with two bright rails
            q = np.int32((np.array([a, b]) + R) / (2 * R) * n * 16)
            c = np.ascontiguousarray(c, np.float64)
            for col, w in (((.26, .20, .17), 9), ((.62, .60, .58), 5), ((.26, .20, .17), 2)):
                cv2.line(c, tuple(int(v) for v in q[0]), tuple(int(v) for v in q[1]), col, w, cv2.LINE_AA, 4)
        if self.houses:  # streets between the houses, and the blue shade each throws on the snow
            shade = np.zeros((n, n), np.float32)
            for hx, hz, w, l, a, tall in self.houses:
                q = cv2.boxPoints(((hx, hz), (w, l), a))
                px, py = self.spot(q[:, 0], q[:, 1])
                far = min(tall, 70) * .40 / self.sc
                pts = np.concatenate([np.stack([px, py], 1), np.stack([px - far, py - far * .6], 1)])
                cv2.fillConvexPoly(shade, cv2.convexHull(np.float32((pts + R) / (2 * R) * n * 16)).astype(np.int32), 1.0, cv2.LINE_AA, 4)
            shade = ndi.gaussian_filter(shade, 1.1)[..., None]
            c = c * (1 - shade * np.array([.30, .23, .13]))
        dots = np.zeros((n, n), np.float32)  # woods on the hills' feet
        rng = np.random.default_rng(5)
        qx, qy = rng.uniform(-1.05, 1.05, 16000), rng.uniform(-1.05, .85, 16000)
        ij = np.clip(((np.stack([qy, qx]) + R) / (2 * R) * n).astype(int), 0, n - 1)
        d = np.abs(X - xc)[ij[0], ij[1]]
        if self.name == "Wave":
            rock = rock * 0 + 1  # no tree grows at sea
        ok = (d > self.plain - .03) & (rock[..., 0][ij[0], ij[1]] < .5) & (noise(qx, qy, .16, 71) > .0)
        for a, b in np.stack([qx, qy], 1)[ok & (self.name != "Moon")]:
            cv2.circle(dots, (int((a + R) / (2 * R) * n * 16), int((b + R) / (2 * R) * n * 16)), 21, 1.0, -1, cv2.LINE_AA, 4)
        c = c * (1 - dots[..., None] * .8) + np.array([.10, .20, .15]) * (.55 if self.name == "Fair" else 1) * dots[..., None] * .8
        lit = np.clip(1 + .30 * dx - .22 * dy, .55, 1.12)[..., None]
        return (np.clip(c * lit, 0, 1) * 255 + .5).astype(np.uint8), glow.astype(np.float32)


if __name__ == "__main__":
    from PIL import Image
    m = Run(sys.argv[1])
    pic, _ = m.paint()
    g = np.linspace(-R, R, 1024)
    X, Y = np.meshgrid(g, g)
    h = m.height(X, Y)
    print("highest", h.max(), "start", h[int((m.top - m.course["start"] / m.sc + R) / (2 * R) * 1024), 512])
    d = np.gradient(h, g[1] - g[0])
    shade = np.clip(1 - .25 * d[0] + .35 * d[1], .5, 1.3)
    Image.fromarray(np.concatenate([pic[::-1], np.clip(pic[::-1] * shade[::-1, :, None], 0, 255).astype(np.uint8)], 1)).save(ROOT / f"output/hub/map/run_{sys.argv[1]}.jpg", quality=88)
