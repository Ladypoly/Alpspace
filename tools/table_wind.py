"""Where a mountain's own straight metres (course.json, the scan) lie on the hut's table: wound exactly as the mountain itself is (bend.json), true to scale.
The way from start to finish is laid into a circle a little smaller than the table, the start towards the door. All is worked out along the wound way, so nothing
is squeezed or folded, and nothing here has to be changed when a mountain gets longer."""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import bend  # noqa: E402

MR = 1.10
FIT, DOWN = .775, -.045  # the circle the way lies in, and how far its middle is from the table's towards the seats
REACH = 210.0  # metres beside the way for which the straight place is known
DRAFTS = dict(q.split("=") for q in os.environ.get("TABLE_DRAFT", "").split(";") if q)  # TABLE_DRAFT="Moon=output/x/Moon": a folder with course.json, bend.json and scan.npz to look at instead


def folder(name):
    return ROOT / DRAFTS.get(name, f"Assets/Alpspace/{name}")


def scan(name):
    return folder(name) / "scan.npz" if name in DRAFTS else ROOT / f"output/hub/map/scan_{name}.npz"


def ease(a, b, x):
    q = np.clip((x - a) / (b - a), 0, 1)
    return q * q * (3 - 2 * q)


class Wind:
    def __init__(self, name, course, fit=FIT, down=DOWN):
        self.name, path = name, folder(name) / "bend.json"
        j = json.loads(path.read_text()) if path.exists() else dict(turns=[])
        self.b = bend.Bend(j["turns"], j.get("hold", ()))
        self.line = np.array(course["line"])
        self.start, self.finish = float(course["start"]), float(course["finish"])
        self.wz = np.linspace(self.start - 40, self.finish + 90, 1600)  # a little longer than the ride at both ends
        self.wx = np.interp(self.wz, self.line[:, 2], self.line[:, 0])
        gx, gz = self.b.ground(self.wx, self.wz)
        ride = (self.wz >= self.start) & (self.wz <= self.finish)
        (self.cx, self.cz), r = cv2.minEnclosingCircle(np.float32(np.stack([gx, gz], 1)[ride]))
        self.sc, self.down = r / fit, down
        self.way = np.stack(self._table(gx, gz), 1)
        self.calm = self._even(self.way)
        self.tree, self.wide = cKDTree(self.way), cKDTree(self.calm)
        self.first, self.last = (np.array([float(q[0]) for q in self.on(np.interp(z, self.wz, self.wx), z)]) for z in (self.start, self.finish))
        self.up = (self.first - [0, down]) / np.linalg.norm(self.first - [0, down])  # from the middle to the start: there the mountain stands behind it
        a, b = (np.stack(self.on(self.wx + s, self.wz), 1) for s in (-110, 110))
        room = min(np.linalg.norm(np.diff(q, axis=0), axis=1).min() * self.sc / (self.wz[1] - self.wz[0]) for q in (a, b))
        far = np.linalg.norm(self.way[:, None] - self.way[None], axis=2)[np.abs(self.wz[:, None] - self.wz[None]) > 700].min() * self.sc
        print(f"{name:8s} 1:{self.sc:.0f}  ride {self.finish - self.start:.0f} m, {np.ptp(self.way[ride, 0]):.2f} x {np.ptp(self.way[ride, 1]):.2f} on the table, outermost {np.hypot(*self.way[ride].T).max():.2f}, least room 110 m beside it {room:.2f}, nearest to itself {far:.0f} m")

    def _even(self, v):
        """Something along the way without what changes from one bend to the next."""
        s = 230 / (self.wz[1] - self.wz[0])
        n = int(3 * s)
        v = np.pad(v, ((n, n), *[(0, 0)] * (v.ndim - 1)), "reflect", reflect_type="odd")
        return ndi.gaussian_filter1d(v, s, axis=0)[n:-n]

    def _table(self, gx, gz):
        return -(gx - self.cx) / self.sc, self.down - (gz - self.cz) / self.sc

    def on(self, wx, wz):
        """Where a place of the straight course lies on the table."""
        wx, wz = np.broadcast_arrays(np.atleast_1d(np.asarray(wx, float)), np.atleast_1d(np.asarray(wz, float)))
        return self._table(*self.b.ground(wx, wz))

    def turn(self, wx, wz):
        """The turned pair of table directions there: across the course (towards greater x) and down it."""
        p = np.stack(self.on([wx - 2, wx + 2], [wz, wz]), 1)
        a = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0])
        return a, np.array([a[1], -a[0]]) * (1 if np.dot([a[1], -a[0]], np.subtract(*np.stack(self.on([wx, wx], [wz + 2, wz - 2]), 1))) > 0 else -1)

    def near(self, x, y):
        """Table distance to the way, and the straight z of its nearest place."""
        p = np.stack([x.ravel(), y.ravel()], 1)
        d, i = self.tree.query(p, workers=2)
        far = ease(.05, .12, d)  # farther off from the way as a whole: between two bends there would be a crease
        d = d * (1 - far) + self.wide.query(p, workers=2)[0] * far
        return d.reshape(x.shape), self.wz[i].reshape(x.shape)

    def back(self, x, y, d):
        """The straight place under each table place that is near the way (elsewhere far off to the side)."""
        wx, wz = np.full(x.shape, 9e3), np.zeros(x.shape)
        on = d < REACH / self.sc
        p, q = x[on], y[on]
        a, b = np.empty(len(p)), np.empty(len(p))
        for k in range(0, len(p), 20000):
            s = slice(k, k + 20000)
            a[s], _, b[s] = self.b.back(self.cx - p[s] * self.sc, p[s] * 0, self.cz + (self.down - q[s]) * self.sc)
        c, e = self.on(a, b)  # where the winding calms down too fast to be undone, there is no straight place
        bad = ~(np.hypot(c - p, e - q) * self.sc < 1.0)
        a[bad], b[bad] = 9e3, 0
        wx[on], wz[on] = a, b
        return wx, wz

    def soft(self, value, x, y):
        """Something known along the way, spread over the whole table: the way's own value beside it, farther off that of the way as a whole."""
        g = np.linspace(-MR * 1.02, MR * 1.02, 150)
        X, Y = np.meshgrid(g, g)
        i = np.arange(0, len(self.wz), 5)
        f = []
        for way, v in ((self.way, value), (self.calm, self._even(value))):
            w = 1 / (((X[..., None] - way[i, 0]) ** 2 + (Y[..., None] - way[i, 1]) ** 2 + .022 ** 2) ** 3)
            f.append((w * v[i]).sum(-1) / w.sum(-1))
        far = ease(.045, .10, self.tree.query(np.stack([X.ravel(), Y.ravel()], 1))[0].reshape(X.shape))
        f = f[0] * (1 - far) + f[1] * far
        k = [(np.asarray(v, float) - g[0]) / (g[1] - g[0]) for v in (y, x)]
        return ndi.map_coordinates(f, k, order=1, mode="nearest")
