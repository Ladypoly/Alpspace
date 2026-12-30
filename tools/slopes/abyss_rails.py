"""The ice rails of Black Abyss: each stands on a drift that goes down into the snow on both sides, however the bank leans, and comes out of the snow and goes back into it at its ends.
The snow under them is measured in the game's own terrain (output/abyss/rail_snow.npz), the course's numbers are up to two metres off beside the stream; without that file the numbers have to do."""
from pathlib import Path

import numpy as np
from scipy.interpolate import RegularGridInterpolator

import black_abyss as ab

SNOW = Path(__file__).resolve().parents[2] / "output/abyss/rail_snow.npz"
wave = lambda z, a, s: np.sin(z * 1.9 + a * 2.1 + s) * .5 + np.sin(z * .83 - a * 3.7 + 2 * s) * .35 + np.sin(z * 3.7 + a * 5.3 + 3 * s) * .25
PROF = np.array([(-2.3, 1.12), (-1.5, .97), (-.98, .74), (-.62, .46), (-.36, .24), (-.17, .06), (0, 0), (.17, .06), (.36, .24), (.62, .46), (.98, .74), (1.5, .97), (2.3, 1.12)])


def snow(r, measured=True):
    """The height of the snow round one rail, for places (..., 3)."""
    plain = lambda v: np.ravel(ab.rim(v[..., 0].ravel(), v[..., 2].ravel())).reshape(v.shape[:-1])
    if not measured or not SNOW.exists():
        return plain
    with np.load(SNOW) as f:
        z, u, h = f[r["id"] + "_z"], f["u"], f[r["id"]]
    p, at = np.asarray(r["points"], float), RegularGridInterpolator((z, u), h, bounds_error=False, fill_value=None)
    return lambda v: at(np.stack([np.clip(v[..., 2], z[0], z[-1]), np.clip(v[..., 0] - np.interp(v[..., 2], p[:, 2], p[:, 0]), u[0], u[-1])], -1))


def rows(r, measured=True):
    """The corners of one drift row by row, their normals, how white each is; the crest it should keep and how far its hem is over the snow."""
    p = np.asarray(r["points"], float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    at = np.linspace(0, s[-1], int(s[-1] / .9) + 1)
    c = np.stack([np.interp(at, s, p[:, k]) for k in range(3)], 1)
    d0, d1 = c[0] - c[1], c[-1] - c[-2]
    head = np.array([c[0] + d0 / np.linalg.norm(d0) * h for h in (3.4, 2.4, 1.5, .7)])
    tail = np.array([c[-1] + d1 / np.linalg.norm(d1) * h for h in (.7, 1.5, 2.4, 3.4)])
    c = np.concatenate([head, c, tail])
    ground = snow(r, measured)
    fall = np.zeros(len(c))
    fall[:4], fall[-4:] = (1.0, .62, .30, .08), (.08, .30, .62, 1.0)
    rise = c[:, 1] - ground(c)
    c[:, 1] -= fall * (np.maximum(rise, 0) + .45)
    d = np.gradient(c, axis=0) * [1, 0, 1]
    side = np.stack([d[:, 2], d[:, 0] * 0, -d[:, 0]], 1) / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)
    wide = (.42 + .42 * np.clip(rise, .4, 1.6) + (.22 * np.clip(rise - 1.6, 0, 2) if measured else 0)) * (1 - .55 * fall)
    a = PROF[:, 0][None] * wide[:, None] * (1 + .30 * wave(c[:, 2:3], PROF[:, 0][None], 1.0) * (np.abs(PROF[:, 0]) > .2))
    R = c[:, None] + side[:, None] * a[..., None]
    g = ground(R)
    R[..., 1] = c[:, 1:2] * (1 - PROF[:, 1]) + np.minimum(g - .28, c[:, 1:2] - .15) * PROF[:, 1] + .09 * wave(c[:, 2:3], PROF[:, 0][None], 4.0) * ((PROF[:, 1] > .1) & (PROF[:, 1] < .9))
    R[:, [0, -1], 1] = np.minimum(R[:, [0, -1], 1], g[:, [0, -1]] - .35)  # its hem is always in the snow
    dz, dx = np.gradient(R, axis=0), np.gradient(R, axis=1)
    nn = np.cross(dz, dx)
    nn *= np.sign(nn[:, 6:7, 1:2] + 1e-9)
    nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
    white = np.clip(np.array([1, 1, .95, .70, .35, .12, .05, .12, .35, .70, .95, 1, 1.0])[None] + .35 * wave(c[:, 2:3], PROF[:, 0][None], 7.0) * (np.abs(PROF[:, 0]) > .2) * (np.abs(PROF[:, 0]) < 1.4), 0, 1)
    return R, nn, white, c, R[:, [0, -1], 1] - g[:, [0, -1]]
