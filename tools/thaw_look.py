"""Quick looks at the height field without Unity: rays marched over it, coloured by the season map.
python tools/thaw_look.py name "x,z,yaw,pitch,up,fov;..."   or   name map"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import thaw_maps as tm
from first_thaw import CELL, X0, Z0, OUT, FAR, FX0, FZ0, SUN
from numba import njit, prange
from PIL import Image


@njit(cache=True)
def bil(h, x, z):
    n, m = h.shape
    x, z = min(max(x, 0.0), m - 1.001), min(max(z, 0.0), n - 1.001)
    a, b = int(z), int(x)
    fz, fx = z - a, x - b
    return (h[a, b] * (1 - fx) + h[a, b + 1] * fx) * (1 - fz) + (h[a + 1, b] * (1 - fx) + h[a + 1, b + 1] * fx) * fz


@njit(cache=True, parallel=True)
def march(h, F, col, far, eye, R, w, hh, tan):
    out = np.zeros((hh, w, 3))
    q = math.sqrt(.42 ** 2 + .62 ** 2 + .66 ** 2)
    for i in prange(hh):
        for j in range(w):
            a, b = ((j + .5) / w * 2 - 1) * tan * w / hh, (1 - (i + .5) / hh * 2) * tan
            dx, dy, dz = R[0, 0] * a + R[0, 1] * b + R[0, 2], R[1, 0] * a + R[1, 1] * b + R[1, 2], R[2, 0] * a + R[2, 1] * b + R[2, 2]
            l = math.sqrt(dx * dx + dy * dy + dz * dz)
            dx, dy, dz = dx / l, dy / l, dz / l
            t, hit, inn = .5, 0, True
            px = pz = 0.0
            while t < 15000:
                px, py, pz = eye[0] + dx * t, eye[1] + dy * t, eye[2] + dz * t
                u, v = (px + 1536) / 4, (pz + 768) / 4
                inn = 0 < u < 768 and 0 < v < 1536
                g = bil(h, u, v) if inn else bil(F, (px + 16384) / 32, (pz + 14080) / 32)
                if py < max(g, -1345.0):
                    hit = 1 if g > -1345 else 2
                    break
                t += max(.25, min((py - max(g, -1345.0)) * .45, t * .03 + 1))
            up = max(0.0, dy) ** .55
            glow = max(0.0, (-.42 * dx + .62 * dy + .66 * dz) / q) ** 200
            f = 0.0 if not hit else math.exp(-t * .00009 - t * t * 8e-9)
            y, x = 0, 0
            if hit:
                if inn:
                    y, x = min(int((pz + 768) / 1.5), 4095), min(int((px + 1536) / 1.5), 2047)
                else:
                    y, x = min(max(int((pz + 14080) / 16), 0), 2047), min(max(int((px + 16384) / 16), 0), 2047)
            for k in range(3):
                sky = (.62, .76, .92)[k] * (1 - up) + (.10, .28, .66)[k] * up + (1.0, .9, .7)[k] * glow
                c = (col[y, x, k] if inn else far[y, x, k]) if hit else 0.0
                if hit == 2:
                    c = (.10, .26, .34)[k]
                out[i, j, k] = c * f + (sky if not hit else (.58, .70, .88)[k]) * (1 - f)
    return out


def colours(m):
    s, g, w = m["snow"][..., None], m["ground"][..., None], m["wet"][..., None]
    rock, straw, green = np.array([.25, .235, .225]), np.array([.36, .30, .15]), np.array([.17, .27, .055])
    c = np.where(g < .6, rock + (straw - rock) * np.clip((g - .35) / .25, 0, 1), straw + (green - straw) * (g - .6) / .4)
    c = c * np.where(w < .5, .55 + .9 * w, 1)
    c = c * (1 - s) + s * np.array([.90, .925, .96])
    ice = np.clip(w * 2 - 1, 0, 1)
    c = c * (1 - ice) + ice * np.array([.30, .62, .75])
    return c * m["light"]


if __name__ == "__main__":
    m = dict(np.load(OUT / "maps.npz"))
    g = tm.ft.load()
    col = colours(m)
    if sys.argv[2] == "map":
        a = tm.srgb(col)
        im = Image.fromarray((a * 255).astype(np.uint8)).resize((1024, 2048))
        im.save(OUT / f"{sys.argv[1]}.jpg", quality=90)
        raise SystemExit
    far = np.asarray(Image.open(tm.DST / "ThawFar.png").convert("RGB"))[::-1] / 255.0
    far = np.where(far < .04045, far / 12.92, ((far + .055) / 1.055) ** 2.4)
    ims = []
    for q in sys.argv[2].split(";"):
        x, z, yaw, pitch, up, fov = (float(v) for v in q.split(","))
        y, p = math.radians(yaw), math.radians(pitch)
        F = np.array([math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p)])
        Rr = np.array([math.cos(y), 0, -math.sin(y)])
        U = np.cross(F, Rr)
        eye = np.array([x, float(tm.ft.sample(g["h"], x, z)) + up, z])
        a = march(g["h"].astype(np.float64), g["far"].astype(np.float64), col.astype(np.float64), far.astype(np.float64), eye, np.stack([Rr, U, F], 1), 1000, 620, math.tan(math.radians(fov / 2)))
        ims.append((tm.srgb(a) * 255).astype(np.uint8))
    while len(ims) % 2 and len(ims) > 1:
        ims.append(np.zeros_like(ims[0]))
    Image.fromarray(np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, len(ims), 2)])).save(OUT / f"{sys.argv[1]}.jpg", quality=88)
