"""The mountains on the hut's table are worked out straight and wound afterwards, as the real ones are (bend.py). This is one mountain's winding on the table.
Towards the rim it fades out, and the way as a whole stays in the middle."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bend  # noqa: E402

MR, N = 1.10, 220


def on_table(path, finish):
    """The mountain's own turns, and one more behind the finish that brings it back to straight down: so far out the rim has no room for a slanting valley."""
    if not path.exists():
        return None
    j = json.loads(path.read_text())
    b = bend.Bend(j["turns"] + [[finish + 40, 60, -sum(t[2] for t in j["turns"])]], j.get("hold", ()))
    b.calm = 4.0  # beside the run the turns fade sooner than on the mountain
    return b


class Wind:
    def __init__(self, folder, sc, top, ends):
        self.b, self.sc, self.top = on_table(HERE.parent / "Assets/Alpspace" / folder / "bend.json", ends[1]), sc, top
        if not self.b:
            return
        x, z = self.b.ground(np.zeros(200), np.linspace(*ends, 200))
        self.mx, self.mz = (x.min() + x.max()) / 2, (z[0] + z[-1] - ends[0] - ends[1]) / 2
        g = np.linspace(-MR, MR, N)
        X, Y = np.meshgrid(g, g)
        wx, _, wz = self.b.back(-X * sc + self.mx, X * 0, (top - Y) * sc + self.mz)
        k = np.clip((1.02 - np.hypot(X, Y)) / .30, 0, 1)
        k = k * k * (3 - 2 * k)
        self.dx, self.dy = (ndi.gaussian_filter(ndi.median_filter(q, 21) * k, 1.5) for q in (-wx / sc - X, top - wz / sc - Y))
        a, b_ = np.gradient(X + self.dx, g[1] - g[0]), np.gradient(Y + self.dy, g[1] - g[0])
        area = (a[1] * b_[0] - a[0] * b_[1])[np.hypot(X, Y) < 1.05]
        print(folder, "wanders on the table", round(float(np.ptp(x)) / sc, 2), "least and most room", area.min().round(2), area.max().round(2))

    def _off(self, x, y):
        q = [(np.asarray(v, float) + MR) / (2 * MR) * (N - 1) for v in (y, x)]
        return (ndi.map_coordinates(d, q, order=1, mode="nearest") for d in (self.dx, self.dy))

    def straight(self, x, y):
        """Which place of the straight model lies here on the table."""
        x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
        if not self.b:
            return x, y
        a, b = self._off(x, y)
        return x + a, y + b

    def on(self, x, y):
        """Where a place of the straight model lies on the table."""
        x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))
        if not self.b:
            return x, y
        p, q = x.copy(), y.copy()
        for _ in range(60):
            a, b = self.straight(p, q)
            p, q = p - .6 * (a - x), q - .6 * (b - y)
        return p, q

    def picture(self, img):
        """A picture with its row 0 at the bottom, wound."""
        if not self.b:
            return img
        import cv2
        n = img.shape[0]
        g = (np.arange(n) + .5) / n * 2 * MR - MR
        X, Y = np.meshgrid(g, g)
        a, b = self.straight(X.ravel(), Y.ravel())
        f = lambda v: ((v.reshape(n, n) + MR) / (2 * MR) * n - .5).astype(np.float32)  # noqa: E731
        return cv2.remap(img, f(a), f(b), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
