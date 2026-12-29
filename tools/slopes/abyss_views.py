"""Eyes for the pictures and the count of triangles: python tools/slopes/abyss_views.py out.txt "z,u,up,yaw,pitch;..." (yaw against the way down), or: out.txt along <step> for every way, looking where it goes."""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import black_abyss as ab

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bend

S = ab.S
out = []
R_ = Path(__file__).resolve().parents[2]
B = bend.load(str(R_ / "output/long_abyss")) or bend.load(str(R_ / "Assets/Alpspace/Abyss"))


def bent(x, y, z):
    """Where a place of the straight mountain really is, and how far the turns have swung it round there."""
    q = [np.ravel(a) for a in B(np.array([x]), np.array([y]), np.array([z]))]
    return float(q[0][0]), float(q[1][0]), float(q[2][0]), float(np.ravel(B.yaw(np.array([x]), np.array([z])))[0])


def eye(z, u, up, yaw, pitch, way=None):
    x = float(S.centre(z)) + u
    y = float(np.ravel(S.surface(np.array([x]), np.array([z]), way))[0])
    x, y, z, w = bent(x, y + up, z)
    out.append("%.2f,%.2f,%.2f,%.1f,%.1f" % (x, y, z, yaw + w, pitch))


if sys.argv[2] in ("fly", "lines"):
    from slopelib import LEVELS, Rider
    R = Rider(S)
if sys.argv[2] == "fly":  # a rider's own eye before, over and after every crack across the way
    for lip, far in ((150, 11.5), (884, 15), (4444, 20)):
        L = R.go("deep", "steady", 0.0)[0]
        for z, pitch in ((lip - 26, 4), (lip + far * .30, 38), (lip + far + 12, 8)):
            r = L[np.argmin(np.abs(L[:, 3] - z))]
            x, y, z_, w = bent(r[1], r[2] + 1.65, r[3])
            out.append("%.2f,%.2f,%.2f,%.1f,%.1f" % (x, y, z_, w, pitch))
elif sys.argv[2] == "lines":
    for w in ab.WAYS:
        for lv in LEVELS:
            for side in (0.0, -3.5, 3.5):
                L = R.go(w, lv, side)[0][::2]
                L = L.copy()
                L[:, 1], L[:, 2], L[:, 3] = (np.ravel(a) for a in B(L[:, 1], L[:, 2], L[:, 3]))
                out.append("%s %s %.1f|" % (w, lv, side) + ";".join("%.2f,%.2f,%.2f,%d" % (*r[1:4], r[5] == 0) for r in L))
    Path(sys.argv[1]).write_text("\n".join(out), encoding="utf-8")
    sys.exit()
elif sys.argv[2] == "along":
    for k in ab.WAYS:
        for z in np.arange(30, ab.FINISH, float(sys.argv[3])):
            u, un = float(ab.way(k)(z)), float(ab.way(k)(z + 25))
            x0, x1 = float(S.centre(z)) + u, float(S.centre(z + 25)) + un
            y0, y1 = (float(np.ravel(S.surface(np.array([a]), np.array([b]), k))[0]) for a, b in ((x0, z), (x1, z + 25)))
            eye(z, u, 1.7, math.degrees(math.atan2(x1 - x0, 25)), math.degrees(math.atan2(y0 - y1, 25)) * .6, k)
else:
    for q in sys.argv[2].split(";"):
        eye(*map(float, q.split(",")))
Path(sys.argv[1]).write_text(";".join(out), encoding="utf-8")
