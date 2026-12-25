"""First Thaw: the land beyond a kilometre as one still mesh with its triangles where the eye needs them. Right triangles are split only while the error would show from
somewhere on the way down; what no rider ever sees stays coarse. python tools/thaw_far.py"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import first_thaw as ft
from first_thaw import OUT, noise, sample, smooth
from numba import njit, prange
from scipy.ndimage import map_coordinates, maximum_filter
from thaw_scatter_io import blob

N, C = 2049, 16.0
SHARP = float(sys.argv[1]) if len(sys.argv) > 1 else .0165  # error as a part of the distance


@njit(cache=True, parallel=True)
def seen(h, eyes, c):
    """How high the lowest line of sight passes over each place, from the kindest of all eyes (0 or less: seen)."""
    H, W = h.shape
    out = np.full((H, W), 1e9, np.float32)
    for i in prange(H):
        for j in range(W):
            for e in range(len(eyes)):
                ex, ey, ez = eyes[e]
                dx, dz = j - ex, i - ez
                n = max(1, int(max(abs(dx), abs(dz)) / 1.5))
                y, worst = h[i, j], 0.0
                for k in range(1, n):
                    t = k / n
                    a = h[int(ez + dz * t + .5), int(ex + dx * t + .5)] - (ey + (y - ey) * t)
                    worst = max(worst, a / t)
                    if worst > out[i, j]:
                        break
                out[i, j] = min(out[i, j], worst)
                if out[i, j] <= 0:
                    break
    return out


@njit(cache=True)
def errors(h, tol, cap):
    """Right triangles from the smallest to the largest: each keeps the worst error of all it holds."""
    n = h.shape[0]
    s = n - 1
    err = np.zeros((n, n), np.float32)
    small = s * s * 2 - 2 + s * s * 2
    parents = small - s * s
    for i in range(small - 1, -1, -1):
        k = i + 2
        ax = ay = bx = by = cx = cy = 0
        if k & 1:
            bx = by = cx = s
        else:
            ax = ay = cy = s
        k >>= 1
        while k > 1:
            mx, my = (ax + bx) >> 1, (ay + by) >> 1
            if k & 1:
                bx, by, ax, ay = ax, ay, cx, cy
            else:
                ax, ay, bx, by = bx, by, cx, cy
            cx, cy = mx, my
            k >>= 1
        mx, my = (ax + bx) >> 1, (ay + by) >> 1
        e = abs(h[my, mx] - (h[ay, ax] + h[by, bx]) / 2) / tol[my, mx]
        long = max(abs(ax - bx), abs(ay - by))
        if long > cap[my, mx]:
            e = 9.0
        if i < parents:
            e = max(e, err[(ay + cy) >> 1, (ax + cx) >> 1], err[(by + cy) >> 1, (bx + cx) >> 1])
        err[my, mx] = max(err[my, mx], e)
    return err


def mesh(err):
    s = N - 1
    out, stack = [], [(0, 0, s, s, s, 0), (s, s, 0, 0, 0, s)]
    while stack:
        ax, ay, bx, by, cx, cy = stack.pop()
        mx, my = (ax + bx) >> 1, (ay + by) >> 1
        if abs(ax - cx) + abs(ay - cy) > 1 and err[my, mx] > 1:
            stack.append((cx, cy, ax, ay, mx, my))
            stack.append((bx, by, cx, cy, mx, my))
        else:
            out.append((ax, ay, bx, by, cx, cy))
    return np.array(out)


g = ft.load()
F = g["far"].astype(np.float64)
x, z = ft.FX0 + C * np.arange(N), ft.FZ0 + C * np.arange(N)
X, Z = np.meshgrid(x, z)
h = map_coordinates(F, [np.minimum((Z - ft.FZ0) / ft.FAR, ft.FN - 1), np.minimum((X - ft.FX0) / ft.FAR, ft.FN - 1)], order=1)
into = (X >= ft.X0) & (X <= -ft.X0) & (Z >= ft.Z0) & (Z <= ft.Z0 + ft.CELL * (ft.NZ - 1))
h[into] = sample(g["h"], X[into], Z[into])
eyes = []
for ez in np.arange(20, 4400, 240.0):
    for ex in (-680, -330, 0, 330, 680):
        q = float(ft.centre(np.array([ez]))[0]) + ex * (ez > 200)
        eyes.append(((q - ft.FX0) / C, sample(g["h"], q, ez) + 35, (ez - ft.FZ0) / C))
hid = seen(h, np.array(eyes), C)
rim = (hid <= 1) & (maximum_filter(hid, 5) > 12)  # where the seen meets the hidden is an outline: only there does the shape itself show, faces get theirs from the picture
rim = maximum_filter(rim.astype(np.uint8), 3) > 0
hid = -maximum_filter(-hid, 5)
d = np.hypot(np.maximum(np.abs(X) - 500, 0), np.maximum(np.maximum(-Z, Z - 4300), 0))
tol = np.maximum(d, 850) * SHARP * np.where(rim, 1, 3.0 + np.clip(hid / 5, 0, 60))
edge = np.where(np.maximum(np.maximum(np.abs(X) - 500, 0), np.maximum(-Z, Z - 4300)) < 1250, 8, 256)
err = errors(h, tol, edge)
t = mesh(err)
print("triangles", len(t), "seen", float((hid <= 0).mean()))
s = np.arange(0, 1.001, .25)
low = np.full(len(t), 1e9)
for a in s:  # what lies deep behind something from every place on the way down is left out
    for b in s[s <= 1 - a]:
        px, py = t[:, 0] * a + t[:, 2] * b + t[:, 4] * (1 - a - b), t[:, 1] * a + t[:, 3] * b + t[:, 5] * (1 - a - b)
        low = np.minimum(low, hid[np.round(py).astype(int), np.round(px).astype(int)])
t = t[low < 45]
print("kept", len(t))
# land in the lake's place is hidden by the water; tiles: big ones far out, smaller ones where a rider is
mx, mz = ft.FX0 + C * t[:, [0, 2, 4]].mean(1), ft.FZ0 + C * t[:, [1, 3, 5]].mean(1)
near = (np.abs(mx) < 2048) & (mz > -1024) & (mz < 6144)
key = np.where(near, 1000 + ((mx + 2048) // 1366).astype(int) * 10 + ((mz + 1024) // 1434).astype(int), ((np.degrees(np.arctan2(mx, mz - 2300)) + 180) // 45).astype(int) + 100 * (np.hypot(mx, mz - 2300) > 9000))
arrays, names = [], []


@njit(cache=True)
def watchers(h, v, eyes):
    out = np.zeros(len(eyes), np.bool_)
    for e in range(len(eyes)):
        ex, ey, ez = eyes[e]
        for q in range(len(v)):
            dx, dz = v[q, 0] - ex, v[q, 2] - ez
            if max(abs(dx), abs(dz)) * 16 < 760:
                out[e] = True
                break
            n, clear = max(1, int(max(abs(dx), abs(dz)) / 2)), True
            for k in range(1, n):
                f = k / n
                if h[int(ez + dz * f + .5), int(ex + dx * f + .5)] - (ey + (v[q, 1] - ey) * f) > 12 * f:
                    clear = False
                    break
            if clear:
                out[e] = True
                break
    return out


for k in np.unique(key):
    q = t[key == k].reshape(-1, 2)
    u, f = np.unique(q, axis=0, return_inverse=True)
    f = f.reshape(-1, 3)
    v = np.stack([ft.FX0 + C * u[:, 0], h[u[:, 1], u[:, 0]], ft.FZ0 + C * u[:, 1]], 1)
    n = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    f[n[:, 1] < 0] = f[n[:, 1] < 0][:, ::-1]
    # The app stops at 1500 m and skips what lies wholly beyond, so each tile's box reaches to within 1300 m of every eye that sees it
    E = np.array(eyes)
    grid = np.stack([u[:, 0].astype(float), v[:, 1], u[:, 1].astype(float)], 1)
    box = [v.min(0), v.max(0)]
    for e, w in zip(E, watchers(h, grid[:: max(1, len(grid) // 400)], E)):
        if w:
            eye = np.array([ft.FX0 + C * e[0], e[1], ft.FZ0 + C * e[2]])
            mid = (v.min(0) + v.max(0)) / 2
            for p in (mid, v[0], v[len(v) // 2], v[-1]):
                d = np.linalg.norm(p - eye)
                if d > 1300:
                    q = eye + (p - eye) * 1300 / d
                    box = [np.minimum(box[0], q), np.maximum(box[1], q)]
    names.append([float(k), *box[0], *box[1]])
    arrays += [np.float32(v), np.int32(f)]
blob(OUT / "bin/land.bin", np.float32(names), *arrays)
print("tiles", len(names), "largest", max(len(a) for a in arrays[1::2]))
