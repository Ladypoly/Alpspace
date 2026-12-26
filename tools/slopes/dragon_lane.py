"""Where the test riders came down (output/dragon/rides), on the snow or on the deck: bones that would stand in their way lie under the snow there."""
import csv, glob, json, numpy as np
from pathlib import Path
R = Path(__file__).resolve().parents[2] / "output/dragon"
NAMES = sorted(glob.glob(str(R / "rides/*.csv"))); T = [np.array([[float(x) for x in q] for q in list(csv.reader(open(g)))]) for g in NAMES]
P = np.concatenate([np.concatenate([t[:, 1:4], (t[1:, 1:4] + t[:-1, 1:4]) / 2]) for t in T])
M_ = np.concatenate([np.concatenate([t[:, 1:4], (t[1:, 1:4] + t[:-1, 1:4]) / 2]) for t, g in zip(T, NAMES) if g.endswith("+0.0.csv")]); L = np.array(json.load(open(R.parents[1] / "Assets/Alpspace/Dragon/course.json"))["line"]); L = L[(L[:, 2] > 985) & (L[:, 2] < 1245)]; P = np.concatenate([P] + [L + [q, 0, 0] for q in (-2, 0, 2)])  # the middle of the neck, for whoever falls short of the jump
G = np.load(R / "ground.npz"); G = np.concatenate([G["P"].reshape(-1, 3), G["D"].reshape(-1, 3)])

SIDE = np.load(R / "ways.npy")  # the ways beside the neck

def near(p, r, top=4.2, P=P):  # for every point: how far off the nearest way is, and how high the snow lies there; ways far above or below do not count
    p = np.asarray(p, float).reshape(-1, 3); d = np.full(len(p), 99.0); y = np.zeros(len(p)); o = np.argsort(P[:, 2]); Q = P[o]
    a, b = np.searchsorted(Q[:, 2], p[:, 2] - r), np.searchsorted(Q[:, 2], p[:, 2] + r)
    for i in range(len(p)):
        q = Q[a[i]:b[i]]; h = p[i, 1] - q[:, 1]; q = q[(h < top) & (h > -2.5)]
        if len(q): e = np.hypot(q[:, 0] - p[i, 0], q[:, 2] - p[i, 2]); k = e.argmin(); d[i] = e[k]; y[i] = q[e < e[k] + .6, 1].min()
    return d, y


def clear(line, fat):
    line = np.asarray(line, float); t = np.linspace(0, len(line) - 1, 25); q = np.stack([np.interp(t, np.arange(len(line)), line[:, k]) for k in range(3)], 1); return near(q, 6, 4.2, M_)[0].min() > 1.6 + fat


def lift(v, over=3.2):  # a bone over a way hangs high enough to ride under
    v = np.array(v, float); d, y = near(v, 6); w = np.clip((d - 3.0) / 3.0, 0, 1); w = w * w * (3 - 2 * w); hi = y + 4.6; m = (d < 6) & (v[:, 1] < hi) & (v[:, 1].mean() > y + over); v[m, 1] = hi[m] + (v[m, 1] - hi[m]) * w[m]; return v, int(m.sum())


def press(v, top=4.2, P=P):  # down under the snow along the ways, back to its own shape over three metres
    v = np.array(v, float); d, y = near(v, 6, top, P); w = np.clip((d - 1.5) / 2.6, 0, 1); w = w * w * (3 - 2 * w); low = y - .45; m = (d < 4.1) & (v[:, 1] > low); v[m, 1] = low[m] + (v[m, 1] - low[m]) * w[m]; return v, int(m.sum())
