"""First Thaw: what lies where (snow, ice, rock, straw, grass, wet) and the light on it, as two pictures over the whole mountain and one for the world round it.
python tools/thaw_maps.py            season and light, after tools/thaw_scatter.py has set trees and rocks (their shadows are in it)"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
import first_thaw as ft
from first_thaw import CELL, LAKE, SUN, X0, Z0, NX, NZ, noise, smooth, OUT, ROOT
from numba import njit, prange
from scipy.ndimage import gaussian_filter, map_coordinates

W, H = 2048, 4096
TX, TZ = CELL * (NX - 1) / W, CELL * (NZ - 1) / H  # 1.5 m
DST = ROOT / "Assets/Alpspace/Thaw"
SUNLIGHT, SKYLIGHT = np.array([.86, .775, .64]), np.array([.175, .245, .40])
LIGHTMAX = 1.25


def texels():
    return np.meshgrid(X0 + TX * (np.arange(W) + .5), Z0 + TZ * (np.arange(H) + .5))


def up(a, X, Z, order=1):
    return map_coordinates(a, [(Z - Z0) / CELL, (X - X0) / CELL], order=order, mode="nearest", prefilter=order > 1)


def season(g, X, Z, h, gx, gz, fine):
    """snow 0..1, ground 0 rock .35 gravel .6 straw 1 green, wet 0 to ice 1 (dry snow .5)"""
    slope = np.degrees(np.arctan(np.hypot(gx, gz)))
    A = lambda k: up(g[k], X, Z)
    hollow = up(np.clip((gaussian_filter(g["h"], 5) - g["h"]) / 3, -1, 1), X, Z)
    n1, n2, n3 = noise(X, Z, 120, 200, 3), noise(X, Z, 34, 201, 3), noise(X, Z, 9, 202, 2)
    tongue, brook, lake, inside, gone, ice, wall = (A(k) for k in ("tongue", "brook", "lake", "inside", "gone", "ice", "wall"))
    melt = (-1150 - h) / 185 + n1 * .62 + n2 * .36 + n3 * .08 - hollow * .30 * fine + (gz * -.35)
    melt = np.where(lake > -.6, np.maximum(melt, .8 + .4 * n1), melt)
    melt -= tongue * 2.2 + smooth(.2, 1, 1 - np.abs(ice)) * 0
    snow = 1 - smooth(.42, .60, melt)
    high = smooth(-1150, -500, h)
    ledge = noise(X * .35 + h * .2, h * 1.0 + Z * .12, 17, 203, 3)  # bands of snow lie on the ledges, more of them the higher up
    cut = 39 + n2 * 6 + n3 * 2 - 4 * wall + high * (7 + ledge * 16)
    rock = smooth(cut - 3, cut + 7, slope)
    if "high" in g:  # the great mountain over the hut: more snow stays on it than on the walls riders pass
        m = smooth(4, 40, A("high"))
        rock = rock * (1 - m) + m * smooth(-4, 5, slope - (58 + n2 * 12 + n3 * 3 + ledge * 6))
    rock = np.maximum(rock, smooth(.5, 1.6, A("bare") * wall) * .9)
    rock = np.maximum(rock, smooth(.35, .75, A("cliff") + n3 * .2))
    rock = np.where(ice > .3, rock * (1 - smooth(.3, .6, ice)), rock)
    snow = snow * (1 - rock * .96)
    snow *= 1 - smooth(.25, .6, brook) * smooth(.12, .3, melt + tongue * 2.2 + .15)
    # under and beside it
    edge = 1 - smooth(.55, .95, melt)  # close to the snow the grass still lies flat and brown
    ground = .64 + .36 * smooth(.50, .92, melt + n2 * .30 + n1 * .12)
    gravel = np.maximum(smooth(.10, .45, brook), smooth(-.045, .0, lake) * .9)
    gravel = np.maximum(gravel, smooth(.40, .62, n1 * .8 + n3 * .3) * edge * .7)
    ground = ground * (1 - gravel) + .34 * gravel
    ground = ground * (1 - rock)
    wet = .5 - .42 * np.clip(edge * (1 - snow) * smooth(.40, .5, melt) + smooth(.12, .5, brook) + smooth(-.12, .02, lake), 0, 1)
    wet = np.where(rock > .3, np.maximum(wet, .40), wet)
    wet = np.where(ice > .05, .5 + .5 * smooth(.15, .7, ice), wet)
    return np.clip(snow, 0, 1), np.clip(ground, 0, 1), np.clip(wet, 0, 1), rock, melt


@njit(cache=True, parallel=True)
def _sun(h, cell, x0, z0, tx, tz, W, H, up_, sx, sy, sz, spread):
    """How much of the sun's disc every texel sees."""
    out = np.ones((H, W), np.float32)
    n, m = h.shape
    top = h.max()
    for i in prange(H):
        for j in range(W):
            x, z = (tx * (j + .5)) / cell, (tz * (i + .5)) / cell
            a, b = int(z), int(x)
            fz, fx = z - a, x - b
            y0 = (h[a, b] * (1 - fx) + h[a, b + 1] * fx) * (1 - fz) + (h[a + 1, b] * (1 - fx) + h[a + 1, b + 1] * fx) * fz + up_
            t, best = 3.0, 1.0
            while t < 1500:
                px, pz, y = x + sx * t / cell, z + sz * t / cell, y0 + sy * t
                if y > top or px < 0 or pz < 0 or px >= m - 1 or pz >= n - 1:
                    break
                a, b = int(pz), int(px)
                fz, fx = pz - a, px - b
                g = (h[a, b] * (1 - fx) + h[a, b + 1] * fx) * (1 - fz) + (h[a + 1, b] * (1 - fx) + h[a + 1, b + 1] * fx) * fz
                q = (y - g) / (t * spread) * .5 + .5
                if q < best:
                    best = q
                    if best <= 0:
                        break
                t += max(2.0, min(40.0, (y - g) * .55))
            best = min(1.0, max(0.0, best))
            out[i, j] = best * best * (3 - 2 * best)
    return out


@njit(cache=True, parallel=True)
def _sky(h, cell, dirs, step0, steps):
    """The open share of the sky over every cell, from the horizon in many directions."""
    n, m = h.shape
    out = np.zeros((n, m), np.float32)
    for i in prange(n):
        for j in range(m):
            s = 0.0
            for d in range(dirs):
                ca, sa = math.cos(d * 6.2831853 / dirs), math.sin(d * 6.2831853 / dirs)
                best, t = 0.0, step0
                for _ in range(steps):
                    a, b = int(i + sa * t + .5), int(j + ca * t + .5)
                    if a < 0 or b < 0 or a >= n or b >= m:
                        break
                    q = (h[a, b] - h[i, j]) / (t * cell)
                    if q > best:
                        best = q
                    t *= 1.45
                s += 1 - best / math.sqrt(1 + best * best)
            out[i, j] = s / dirs
    return out


@njit(cache=True)
def _cast(shade, foot, h, things, cell, tx, tz, sx, sy, sz):
    """Shadows of trees and rocks. things: x, y, z, height, radius, kind (0 tree, 1 rock), in metres from the picture's corner."""
    H, W = shade.shape
    for q in range(len(things)):
        x, y, z, high, rad, kind = things[q]
        for k in range(16):
            f = (k + .5) / 16
            r = rad * ((1 - f) ** .8 + .06 if kind == 0 else math.sqrt(max(0.05, 1 - f * f))) * .92
            py, t = y + high * f, 0.0
            px, pz = x, z
            for _ in range(200):  # down the ray until it meets the ground
                a, b = int(pz / cell), int(px / cell)
                if a < 0 or b < 0 or a >= h.shape[0] - 1 or b >= h.shape[1] - 1:
                    t = -1
                    break
                fz, fx = pz / cell - a, px / cell - b
                g = (h[a, b] * (1 - fx) + h[a, b + 1] * fx) * (1 - fz) + (h[a + 1, b] * (1 - fx) + h[a + 1, b + 1] * fx) * fz
                if py <= g + .1:
                    break
                d = max(.4, (py - g) * .5)
                px, py, pz, t = px - sx * d, py - sy * d, pz - sz * d, t + d
            if t < 0:
                continue
            soft = .5 + t * .03
            R = r + soft
            for i in range(max(0, int((pz - R) / tz)), min(H, int((pz + R) / tz) + 2)):
                for j in range(max(0, int((px - R) / tx)), min(W, int((px + R) / tx) + 2)):
                    d = math.sqrt(((i + .5) * tz - pz) ** 2 + ((j + .5) * tx - px) ** 2)
                    v = min(1.0, max(0.0, (R - d) / (2 * soft))) * (.80 if kind == 0 else 1.0)
                    if v > shade[i, j]:
                        shade[i, j] = v
        R = rad * 1.5 + 1  # the dark round its foot
        for i in range(max(0, int((z - R) / tz)), min(H, int((z + R) / tz) + 2)):
            for j in range(max(0, int((x - R) / tx)), min(W, int((x + R) / tx) + 2)):
                d = math.sqrt(((i + .5) * tz - z) ** 2 + ((j + .5) * tx - x) ** 2)
                v = max(0.0, 1 - d / R) * .55
                if v > foot[i, j]:
                    foot[i, j] = v


def relief(X, Z, snowy, rocky):
    """What is too fine for the ridden surface but shows in the light: wind ripples, small drifts, broken rock."""
    warp = noise(X, Z, 60, 210, 2) * 14
    wind = noise(X * .5 + warp, Z * 1.0 + X * .25, 11, 211, 3) * .34 + noise(X * .35 + warp, Z + X * .3, 4.6, 212, 2) * .12
    crag = (noise(X, Z, 19, 213, 5, ridged=True, gain=.6) - .4) * 5.5 + noise(X * .5, Z * 1.6, 7, 214, 3) * 1.1
    return wind * snowy + crag * rocky + noise(X, Z, 5, 215, 2) * .22 * (1 - snowy) * (1 - rocky)


def srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


def make(things=None, sheet=True):
    g = ft.load()
    X, Z = texels()
    h = up(g["h"], X, Z)
    s = gaussian_filter(g["h"], .7)
    gz, gx = (up(a, X, Z) for a in np.gradient(s, CELL))
    near = 1 - up(g["gone"], X, Z)
    snow, ground, wet, rock, melt = season(g, X, Z, h, gx, gz, 1.0)
    bump = relief(X, Z, snow, rock)
    bz, bx = np.gradient(bump, TZ, TX)
    nx, nz = -(gx + bx), -(gz + bz)
    ny = 1 / np.sqrt(1 + nx * nx + nz * nz)
    facing = np.clip((nx * SUN[0] + SUN[1] + nz * SUN[2]) * ny, 0, 1) ** 1.35 * 1.04  # a little more shape than the bright noon would give
    sun = _sun(g["h"].astype(np.float64), CELL, X0, Z0, TX, TZ, W, H, .25, *SUN, .035)
    sky = _sky(g["h"].astype(np.float64), CELL, 16, 1.5, 15)
    sky = up(gaussian_filter(sky, .8), X, Z)
    shade, foot = np.zeros((H, W), np.float32), np.zeros((H, W), np.float32)
    if things is not None and len(things):
        q = things.astype(np.float64).copy()
        q[:, 0] -= X0
        q[:, 2] -= Z0
        _cast(shade, foot, g["h"].astype(np.float64), q, CELL, TX, TZ, *SUN)
    plain = sun
    sun = sun * (1 - shade)
    fine = np.clip(.5 + (bump - gaussian_filter(bump, 3)) * .55, .55, 1.12)
    ao = sky * (1 - foot) * np.where(rock > .3, np.clip(fine + .15, .4, 1.1), np.clip(fine + .35, .8, 1.06))
    lit = sun * facing
    # sunny snow lights what stands in the shade beside it
    glow = up(gaussian_filter((lit * (snow * .85 + .12))[1::3, 1::2][: NZ, : NX].astype(np.float32), 8), X * .0 + X0 + (X - X0) * ((W / 2) / (NX - 1)) * 1.0, Z0 + (Z - Z0) * ((H / 3) / (NZ - 1))) if False else gaussian_filter((lit * (snow * .85 + .12)).astype(np.float32), 14)
    light = lit[..., None] * SUNLIGHT + ao[..., None] * SKYLIGHT + (glow * (1.15 - sky) * .75)[..., None] * SUNLIGHT + (glow * .10)[..., None]
    np.savez(OUT / "maps.npz", snow=snow.astype(np.float32), ground=ground.astype(np.float32), wet=wet.astype(np.float32), rock=rock.astype(np.float32), melt=melt.astype(np.float32), light=light.astype(np.float32), sun=plain.astype(np.float32), ao=ao.astype(np.float32))
    return dict(snow=snow, ground=ground, wet=wet, light=light, g=g, near=near)


def farmap(g):
    """The world past the mountain: colour with its light in it, one picture."""
    n = 4096
    S = ft.FAR * (ft.FN - 1)
    x = ft.FX0 + S * (np.arange(n) + .5) / n
    X, Z = np.meshgrid(x, ft.FZ0 + S * (np.arange(n) + .5) / n)
    F = g["far"].astype(np.float64)
    at = lambda a, o=1: map_coordinates(a, [(Z - ft.FZ0) / ft.FAR, (X - ft.FX0) / ft.FAR], order=o, mode="nearest")
    rough = (noise(X, Z, 420, 220, 6, ridged=True, gain=.6) - .4)
    h = at(F, 1)
    steep0 = at(gaussian_filter(np.hypot(*np.gradient(F, ft.FAR)), .8))
    h2 = h + (rough * 120 + (noise(X, Z, 90, 223, 4, ridged=True, gain=.6) - .4) * 34) * smooth(.12, .7, steep0)
    d = S / n
    gz, gx = np.gradient(h2, d)
    ny = 1 / np.sqrt(1 + gx * gx + gz * gz)
    slope = np.degrees(np.arctan(np.hypot(gx, gz)))
    facing = np.clip((-gx * SUN[0] + SUN[1] - gz * SUN[2]) * ny, 0, 1)
    sun = _sun(F, ft.FAR, ft.FX0, ft.FZ0, d, d, n, n, 12.0, *SUN, .05)
    n1, n2 = noise(X, Z, 700, 221, 4), noise(X, Z, 160, 222, 3)
    line = (h2 + 1030 + n1 * 170 + n2 * 60 + 300 * (-gz * ny) * .4) / 120  # snow above, green below
    snow = smooth(-.5, .6, line) * (1 - smooth(43, 56, slope + n2 * 14 + n1 * 5 - 11 * smooth(-1000, -300, h2)))
    wood = smooth(-.9, -.2, -np.abs((h2 + 1160 + n1 * 90) / 170) + .3 + n2 * .9) * (1 - smooth(40, 52, slope)) * (h2 > LAKE + 6)
    c = np.array([.275, .262, .25])[None, None] * (1 + .45 * n2[..., None] + .35 * noise(X * .25 + h2 * .3, h2 * 1.2, 60, 224, 3)[..., None])
    grass = np.array([.15, .20, .055]) + (n1[..., None] * .5 + .2) * np.array([.08, .03, .01])
    c = np.where((slope < 40)[..., None], grass, c)
    c = c * (1 - snow[..., None]) + np.array([.86, .90, .96]) * snow[..., None]
    c = c * (1 - .9 * wood[..., None]) + np.array([.035, .065, .035]) * (.8 + .6 * n2[..., None]) * .9 * wood[..., None]
    light = (sun * facing)[..., None] * SUNLIGHT + SKYLIGHT * (.85 + .1 * rough[..., None])
    return c * light


def save(m):
    from PIL import Image
    DST.mkdir(exist_ok=True)
    f = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[::-1]  # Unity's v runs up
    Image.fromarray(np.dstack([f(m["snow"]), f(m["ground"]), f(m["wet"])])).save(DST / "ThawCover.png")
    Image.fromarray(f(srgb(m["light"] / LIGHTMAX))).save(DST / "ThawLight.png")
    Image.fromarray(f(srgb(farmap(m["g"])))).save(DST / "ThawFar.png")


if __name__ == "__main__":
    import time
    t = time.time()
    p = OUT / "things.npy"
    m = make(np.load(p) if p.exists() else None)
    save(m)
    print(f"maps {time.time() - t:.0f}s, snow mean {m['snow'].mean():.2f}")
