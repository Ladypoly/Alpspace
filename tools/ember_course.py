"""Ember Bowl for tools/slope_build.py: the draft's numbers (tools/slopes/ember_bowl.py) plus the crater rim behind the start, where the cable car ends."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent / "slopes"))
import ember_bowl
from ember_bowl import *  # noqa: F401,F403 - the numbers, and the functions Slope puts beside them
from slopelib import mask, noise, pchip, smooth  # noqa: F401

S = ember_bowl.S
for _k in ("centre", "base", "level", "floor_w", "ice", "paint", "rails", "yaw", "way", "in_cut", "best_u"):
    globals()[_k] = getattr(S, _k)
Z0, START, HUB = S.Z0, S.START, ember_bowl.__dict__.get("HUB", (0, 2560, -1250))
CUTS = S.roads
ARCHES, SHELVES, ROOFS, HOUSES = [], [], [], []
AT = [3000.0, 0.0, 0.0]  # where this mountain stands, seen from the Village Run, so that riders on two slopes never meet


def terrain(x, z):
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    y = S.terrain(x, np.maximum(z, 24.0))
    d = np.maximum(24.0 - z, 0)
    if d.max(initial=0) > 0:  # a level place on the rim, a low crest behind it, then the outside of the cone
        y = y + 5.5 * smooth(16, 40, d) - 34 * smooth(48, 104, d) + smooth(6, 30, d) * (noise(x, z, 17, 41) * 1.1 + noise(x, z, 7, 42) * .3) - smooth(4, 30, d) * .004 * np.maximum(np.abs(x) - 20, 0) ** 2
    return y


def course():
    c = S.course()
    c["at"] = AT
    zz = [q[2] for q in c["line"]]
    for g in c["gates"]:  # every way down leads through every gate, also for riders thrown wide by a jump
        z = g["position"][2]
        mid = g["position"][0] - float(centre(z))
        reach = max(abs(float(np.interp(z, zz, [q[0] for q in w])) - g["position"][0]) for w in c["ways"].values())
        g["half"] = round(max(13.0, min(max(reach + 7, .6 * float(floor_w(z)) if z > 300 else 0), float(floor_w(z)) - 3 - abs(mid))), 1)
    return c
