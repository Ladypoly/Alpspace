"""The mammoth of Black Abyss, grown once in the size it had in life: as distances for the ice round it, and as a mesh with its hair, tusks and eyes. x forward, y up, z to its left, metres.
python tools/slopes/abyss_mammoth.py; writes output/abyss/mammoth.npz (and mammoth.jpg to look at)."""
import sys
from pathlib import Path

import numpy as np
import pymeshlab
from skimage import measure

sys.path.insert(0, str(Path(__file__).resolve().parent))
from abyss_parts import OUT

ST = .035
x, y, z = (np.arange(a, b, ST, dtype=np.float32) for a, b in ((-2.75, 4.35), (-.25, 4.35), (-1.45, 1.45)))
X, Y, Z = np.meshgrid(x, y, z, indexing="ij")
A = np.abs(Z)  # both sides alike


def smin(a, b, k):
    h = np.clip(k - np.abs(a - b), 0, None) / k
    return np.minimum(a, b) - h * h * k * .25


def egg(cx, cy, cz, rx, ry, rz, turn=0.0, side=None):
    c, s = np.cos(turn), np.sin(turn)
    dx, dy, dz = X - cx, Y - cy, (A if side is None else Z) - cz
    dx, dy = dx * c + dy * s, -dx * s + dy * c
    k = np.sqrt((dx / rx) ** 2 + (dy / ry) ** 2 + (dz / rz) ** 2)
    return (k - 1) * min(rx, ry, rz)


def limb(pts, radii, k=.05):
    out = np.full(X.shape, 9.0, np.float32)
    for (p, r0), (q, r1) in zip(zip(pts[:-1], radii[:-1]), zip(pts[1:], radii[1:])):
        p, q = np.array(p, np.float32), np.array(q, np.float32)
        d = q - p
        t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1] + (A - p[2]) * d[2]) / (d @ d), 0, 1)
        out = smin(out, np.sqrt((X - p[0] - t * d[0]) ** 2 + (Y - p[1] - t * d[1]) ** 2 + (A - p[2] - t * d[2]) ** 2) - (r0 + (r1 - r0) * t), k)
    return out


def noise(p, q, r, s):
    i = np.random.default_rng(s).random((64, 64, 64), np.float32)
    f = [np.floor(a) for a in (p, q, r)]
    t = [(a - b) for a, b in zip((p, q, r), f)]
    t = [a * a * (3 - 2 * a) for a in t]
    g = [a.astype(np.int32) & 63 for a in f]
    o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                o = o + i[(g[0] + a) & 63, (g[1] + b) & 63, (g[2] + c) & 63] * (t[0] if a else 1 - t[0]) * (t[1] if b else 1 - t[1]) * (t[2] if c else 1 - t[2])
    return o * 2 - 1


body = egg(-.25, 2.10, 0, 1.45, .98, .86, .10)
for e, k in ((egg(.62, 2.62, 0, .80, .82, .64, -.15), .5), (egg(-1.32, 1.86, 0, .78, .86, .70, .35), .5), (egg(-.30, 1.62, 0, 1.35, .72, .74), .4)):  # hump over the shoulders, low rump, the long skirt of hair
    body = smin(body, e, k)
legs = np.minimum(limb([(.80, 1.75, .44), (.86, 1.0, .46), (.80, .36, .46), (.84, .02, .46)], [.44, .33, .27, .33]), limb([(-1.30, 1.7, .40), (-1.18, 1.05, .44), (-1.42, .42, .44), (-1.36, .02, .44)], [.50, .34, .25, .31]))
body = smin(body, legs, .22)
head = smin(egg(1.62, 2.78, 0, .56, .78, .50, .22), egg(1.46, 3.42, 0, .40, .46, .36), .28)
head = smin(head, egg(2.02, 2.62, 0, .34, .42, .34), .25)
head = smin(head, egg(1.98, 2.98, .24, .22, .10, .12), .10)  # brow over the eyes
body = smin(body, head, .34)
cheek = egg(1.95, 2.30, .20, .24, .22, .16, -.5)  # where the tusks come from
body = smin(body, cheek, .16)
trunk = limb([(2.14, 2.55, 0), (2.44, 2.05, 0), (2.56, 1.50, 0), (2.56, 1.0, 0), (2.72, .62, 0), (2.98, .50, 0)], [.31, .25, .20, .165, .14, .11], .10)
body = smin(body, trunk, .16)
ear = egg(1.28, 2.62, .56, .20, .36, .07, -.25)
body = smin(body, ear, .06)
tail = limb([(-2.02, 2.15, 0), (-2.25, 1.7, 0), (-2.28, 1.25, 0)], [.10, .07, .10])
body = smin(body, tail, .10)
# hair hangs in locks: coarse ones on the skirt, short on head, legs' ends and trunk
skirt = np.clip((2.7 - Y) / 1.4, 0, 1) * np.clip((Y - .35) / .6, 0, 1) * (X < 1.55)
near = np.abs(body) < .22
lock = np.zeros_like(body)
p, q, r, sk = X[near], Y[near], Z[near], skirt[near]
part = noise(p * 4.2, q * .9, r * 4.2, 1) * .6
lock[near] = (np.abs(noise(p * 7 + part, q * 1.1, r * 7, 2)) - .3) * (.05 + .13 * sk) + noise(p * 15, q * 2.4, r * 15, 3) * (.018 + .03 * sk)
hem = np.clip(1.05 - Y, 0, 1) * (X < 1.2) * 0
body = body + lock + hem
from scipy.interpolate import CubicSpline
tq = np.linspace(0, 5, 22)
tusk = limb(CubicSpline(range(6), [(1.98, 2.30, .22), (2.32, 1.78, .42), (2.86, 1.38, .70), (3.44, 1.42, .82), (3.84, 1.86, .70), (3.94, 2.40, .44)])(tq).tolist(), np.interp(tq, range(6), [.135, .14, .125, .10, .068, .018]).tolist(), .02)
eye = egg(2.03, 2.86, .345, .055, .055, .05)
all_ = np.minimum(np.minimum(body, tusk), eye)
v, f, n, _ = measure.marching_cubes(all_.astype(np.float32), 0.0, spacing=(ST,) * 3)
v = v + [x[0], y[0], z[0]]
f = f[:, ::-1] if np.einsum("ij,ij->i", np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), n[f].mean(1)).sum() < 0 else f
print("raw", len(f))
look = lambda F, p: F[tuple(np.clip(np.round((p - [x[0], y[0], z[0]]) / ST).astype(int), 0, np.array(F.shape) - 1).T)]


def thin(v, f, want, w):
    s = pymeshlab.MeshSet()
    s.add_mesh(pymeshlab.Mesh(vertex_matrix=v, face_matrix=f, v_scalar_array=w))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=want, qualitythr=.4, preservenormal=True, optimalplacement=True, planarquadric=True, planarweight=.002, qualityweight=True)
    m = s.current_mesh()
    return m.vertex_matrix(), m.face_matrix()


def dress(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    vn = np.zeros_like(v)
    for k in range(3):
        np.add.at(vn, f[:, k], fn)
    vn /= np.linalg.norm(vn, axis=1, keepdims=True) + 1e-9
    t, e, b = look(tusk, v), look(eye, v), look(body, v)
    kind = np.where(e < np.minimum(t, b) + .004, 2, np.where(t < b, 1, 0))
    # how high up its trunk a place sits: 0 at the root, 1 at the tip (the shader lifts it)
    p = np.array([(2.14, 2.55), (2.44, 2.05), (2.56, 1.50), (2.56, 1.0), (2.72, .62), (2.98, .50)])
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
    q = np.concatenate([np.linspace(p[i], p[i + 1], 20) for i in range(5)])
    sq = np.concatenate([np.linspace(s[i], s[i + 1], 20) for i in range(5)])
    d = np.hypot(v[:, None, 0] - q[None, :, 0], v[:, None, 1] - q[None, :, 1])
    lift = np.where((np.abs(v[:, 2]) < .34) & (d.min(1) < .36) & (v[:, 0] > 2.05) & (kind == 0), sq[d.argmin(1)] / s[-1], 0)
    # darker in the partings and under the belly
    dark = np.clip(.62 - look(lock, v) * 5, .2, 1) * np.clip(.55 + .3 * (v[:, 1] - .8), .5, 1)
    return vn, kind, lift, dark


w = np.where(look(eye, v) < .02, 60.0, np.where(look(tusk, v) < .02, 9.0, np.where(v[:, 0] > 1.4, 2.6, 1.0)))
out = {}
for name, want in (("near", 9000), ("far", 1500)):
    a, b = thin(v, f, want, w)
    vn, kind, lift, dark = dress(a, b)
    out |= {name + "_V": a.astype(np.float32), name + "_T": b.astype(np.int32), name + "_N": vn.astype(np.float32), name + "_kind": kind.astype(np.uint8), name + "_lift": lift.astype(np.float32), name + "_dark": dark.astype(np.float32)}
    print(name, len(b), "corners", len(a), "kinds", np.bincount(kind))
S2 = 7
np.savez(OUT / "mammoth.npz", sdf=-all_[::S2, ::S2, ::S2].astype(np.float32), at=np.array([x[0], y[0], z[0], ST * S2]), **out)
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig = plt.figure(figsize=(18, 6))
V, T = out["near_V"], out["near_T"]
for i, (az, el) in enumerate(((-90, 4), (-35, 8), (0, 4))):
    ax = fig.add_subplot(1, 3, i + 1, projection="3d")
    n_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    n_ /= np.linalg.norm(n_, axis=1, keepdims=True) + 1e-9
    c = np.array([[.42, .27, .17], [.93, .88, .74], [1, .6, .1]])[out["near_kind"][T[:, 0]]] * (.35 + .65 * np.clip(n_ @ np.array([.3, .7, -.6]), 0, 1))[:, None]
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    ax.add_collection3d(Poly3DCollection(V[T][:, :, [0, 2, 1]], facecolors=c, edgecolors="none"))
    ax.set_xlim(-2.5, 4.2), ax.set_ylim(-3.3, 3.3), ax.set_zlim(-.2, 4.2), ax.set_box_aspect((6.7, 6.6, 4.4)), ax.view_init(el, az), ax.set_axis_off()
fig.tight_layout()
fig.savefig(OUT / "mammoth.jpg", dpi=70)
