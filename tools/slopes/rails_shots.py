"""Where the pictures of Runaway Express are taken: a rider's eye along the routes. python tools/slopes/rails_shots.py <set> -> output/rails/<set>.json, read by RailsBuild.Look."""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import runaway_express as vc

ROOT = Path(__file__).resolve().parents[2]


def eye(name, z, u, to=22.0, up=1.6, yaw=0.0, pitch=4.0, fov=75.0, t=3.0, way=None, y=None):
    """A rider at z, u (or on a route), looking along the way."""
    line = vc.S.way(way) if way else None
    u = float(line(z)) if way else u
    x = float(vc.centre(z)) + u
    q = z + to
    w = float(vc.centre(q)) + (float(line(q)) if way else u)
    base = float(vc.S.surface(x, z)) if y is None else y
    if way is None and base < float(vc.rim(x, z)) - 3 and y is None:
        base = float(vc.rim(x, z))
    down = math.degrees(math.atan2(float(vc.rim(x, z)) - float(vc.rim(w, q)), to))
    return dict(name=name, p=[round(x, 3), round(base + up, 3), float(z)], yaw=round(math.degrees(math.atan2(w - x, to)) + yaw, 2), pitch=round(down * .55 + pitch, 2), fov=fov, t=t)


def every(way, step, a=30, b=1880):
    out, z = [], a
    while z < b:
        out.append(eye(f"{way}_{int(z):04d}", z, 0, way=way))
        z += step
    return out


def free(name, eye_, at, t=3.0, fov=75.0):
    """A picture from anywhere: u, height over the snow there, z, to the same."""
    a, b = ([float(vc.centre(z)) + u, float(vc.rim(float(vc.centre(z)) + u, z)) + h, z] for u, h, z in (eye_, at))
    d = [q - p for p, q in zip(a, b)]
    return dict(name=name, p=[round(q, 3) for q in a], yaw=round(math.degrees(math.atan2(d[0], d[2])), 2), pitch=round(-math.degrees(math.atan2(d[1], math.hypot(d[0], d[2]))), 2), fov=fov, t=t)


SIGHTS = lambda: [
    free("s01_start", (0, 1.7, 24), (0, 0, 120)),
    free("s02_cut1_lip", (6, 1.7, 196), (0, -4, 250), 1.6), free("s03_cut1_air", (0, 9, 206), (-14, -6, 226), 2.6), free("s04_cut1_end", (30, 2.5, 224), (52, -4, 210), 3.4),
    free("s05_viaduct", (0, 1.7, 285), (0, 14, 334), 5.0), free("s06_goods", (0, 2.5, 352), (4, 1, 430)), free("s07_wagon_top", (-21, 7, 380), (-18, 2, 450)), free("s08_wagon_end", (-6, 2.5, 418), (-22, 3, 398)),
    free("s09_cut2_lip", (4, 1.7, 582), (0, -3, 640), 2.4), free("s10_cut2_air", (0, 10, 600), (22, -8, 612), 2.8), free("s11_cut2_end", (-22, 2, 618), (-52, -3, 604), 1.4),
    free("s12_gorge_seen", (2, 2, 780), (0, 0, 900), 4.0), free("s13_bridge_on", (-9.5, 3, 872), (-2, 0, 940), 3.6), free("s14_ledge", (-39, 1.7, 880), (-4, -6, 930), 3.6), free("s15_east", (39, 1.7, 890), (4, -8, 940), 4.6), free("s16_gorge_deep", (30, 3, 1010), (-4, -14, 930), 4.2), free("s17_truss", (22, -4, 905), (6, -6, 950), 4.4),
    free("s18_tunnel_in", (18, 1.8, 1112), (22, 3, 1146)), free("s19_tunnel_inside", (23, -3.5 if False else 1.7, 1140), (24, 1.5, 1175)), free("s20_wagon_d", (-8, 2, 1168), (-22, 4, 1190)),
    free("s21_last_lip", (0, 1.7, 1434), (0, -2, 1500), 3.0), free("s22_last_air", (0, 12, 1452), (16, -8, 1472), 3.4), free("s23_last_back", (-14, 3, 1492), (10, 0, 1452), 3.0), free("s24_last_end", (30, 2, 1478), (56, -3, 1462), 2.0),
    free("s25_runout", (0, 1.7, 1600), (0, 6, 1800)), free("s26_station", (0, 1.7, 1760), (0, 8, 1816)), free("s27_inside", (4, 2, 1824), (-14, 2, 1850)), free("s28_finish_back", (6, 2, 1860), (0, 8, 1700)),
    free("s00_engine", (0, 1.8, 24), (-15, 1.0, 40)), free("s37_bridge_race", (-13, 2.4, 922), (7, -5, 958), 3.75), free("s38_bridge_edge", (-1.5, 2.2, 900), (14, -9, 935), 3.3), free("s32_gantry1", (0, 1.7, 112), (0, 6, 152), 6.5), free("s33_gantry2", (3, 1.7, 505), (0, 6, 542), 3.0), free("s34_gantry3", (0, 1.7, 1352), (0, 6, 1396), 4.0), free("s35_gantry4", (0, 1.7, 670), (0, 5, 712)), free("s36_bank", (-3, 1.8, 402), (-20, -1, 392)),
    free("s29_tower", (24, 1.8, 484), (40, 5, 506)), free("s30_signal", (-28, 1.7, 192), (-43, 4, 201), 6.5), free("s31_poles", (-30, 2, 690), (-48, 5, 760)),
]

SETS = dict(
    sights=SIGHTS,
    cloth=lambda: SIGHTS()[:20:3],
    first=lambda: every("bridge", 75) + every("ledge", 150, 380, 1500) + every("tunnel", 110, 400, 1400),
)

if __name__ == "__main__":
    n = sys.argv[1]
    (ROOT / f"output/rails/{n}.json").write_text(json.dumps(dict(shots=SETS[n]())))
    print(len(SETS[n]()), "shots")
