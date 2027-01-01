"""What makes room for the trick ramp beside the terrace in First Thaw's own lists: crags move back into the wall they belong to, three crags and three boulders under the viaduct go,
and so do the trees in the run, the flight and the run-out. tools/thaw_pack.py asks this before it merges anything, so the near, the middle and the far copies, the tree picture
and the colliders all follow from the same list. Which rock stands where was measured by its real shape: output/practice/corridor.py."""
import math
import numpy as np
MID, HALF, BEND, TURN, ROUND = -28.4, 5.4, 13.5, 0., 21.      # tools/practice_shape.py; ROUND: how wide the flight turns away from the cliff's nose
# name, where it stood (x, z), and how far it goes back into the wall, or how far in x, y, z (None: gone)
ROCKS = [("cliff_b", -35.0, 54.5, None), ("cliff_c", -21.6, -15.0, None), ("cliff_c", -20.5, -14.8, None), ("cliff_b", -26.5, -4.2, None), ("boulder_b", -29.7, -12.4, None), ("boulder_a", -32.3, -39.8, None), ("boulder_b", -23.0, -32.6, None),
         # where the tunnel goes in
         ("cliff_b", -26.74, 31.64, None), ("cliff_c", -24.65, 39.82, None), ("cliff_c", -29.3, 44.33, None), ("cliff_b", -39.16, 68.23, None), ("cliff_c", -41.47, 79.12, None)]
# the landing's snow is lower than it was: these stood in it, with their tips out
ROCKS += [(n, x, z, None) for n, x, z in (("cliff_a", -21.3, 24.29), ("cliff_c", -26.5, 7.94), ("cliff_c", -23.32, 19.74), ("boulder_b", -33.25, 29.4), ("boulder_a", -30.83, 37.97), ("boulder_a", -27.77, 13.86), ("boulder_a", -33.0, 2.89), ("boulder_b", -35.04, 16.25), ("boulder_b", -30.67, 19.77), ("boulder_b", -34.59, 11.17), ("boulder_a", -36.57, 8.8))]
# crags that lean on the nose the riders jump from, so that it grows out of the same rock as the wall under the hut: name, foot (x, y, z), turn (0 looks down the hill, -90 to the left), size
ADD = [("cliff_b", (-34.6, -1.2, -35.4), -24, (0.36, 0.3, 0.46)),
       ("cliff_a", (-29, -1.6, -32.8), 8, (0.26, 0.3, 0.4)),
       ("cliff_c", (-22.6, 0.4, -33.4), 26, (0.28, 0.26, 0.46)),
       ("cliff_b", (-17.6, 2.6, -37.2), 50, (0.25, 0.2, 0.36)),
       ("cliff_c", (-37.6, 3.2, -40.4), -50, (0.42, 1, 0.72)),
       ("cliff_b", (-38.6, 3.6, -48.5), -82, (0.46, 0.58, 0.6)),
       ("cliff_a", (-37.6, 11.5, -56), -88, (0.34, 0.42, 0.46))]
def middle(z):
    """where the middle lane is at a place down the hill"""
    d, e = np.asarray(z, float) - BEND, -ROUND * math.sin(TURN); return MID + np.where(d <= 0, 0, np.where(d < e, np.sqrt(np.maximum(ROUND ** 2 - np.clip(d, 0, e) ** 2, 0)) - ROUND, (d - e) * math.tan(TURN) - ROUND * (1 - math.cos(TURN))))
def move(r):
    """how far this rock goes: a number, None for gone, 0 for all the others"""
    for n, x, z, by in ROCKS:
        if r["n"] == n and abs(r["p"][0] - x) < .3 and abs(r["p"][2] - z) < .3: return by
    return 0.
def rocks(all_):
    out = []; hit = 0
    for r in all_:
        by = move(r); hit += by != 0
        if by is not None: out.append({**r, "p": [float(a + b) for a, b in zip(r["p"], by if isinstance(by, tuple) else (by, 0., 0.))]} if by else r)
    assert hit == len(ROCKS), f"trick ramp: {hit} of {len(ROCKS)} rocks found"
    return out + [dict(n=n, p=[float(v) for v in p], yaw=float(y), s=[float(v) for v in k], hard=True) for n, p, y, k in ADD]
def in_way(x, z): x, z = np.asarray(x, float), np.asarray(z, float); return (np.abs(x - middle(z)) < HALF + np.interp(z, [14, 30, 52, 88, 100], [3.8, 7., 10., 8., 7.])) & (z > -47) & (z < 101)      # a crown reaches 2.5 m
def on_ramp(x, z):
    """in the run or in the rock round it: the ramp's own snow lies well under or over the mountain's there. Returns that, and how high it lies"""
    import practice_shape as P
    (gx, gz), x, z = P.SKIN_AT, np.asarray(x, float), np.asarray(z, float); H = np.fromfile(P.OUT + 'skin.bin', '<f4').reshape(len(gz), len(gx)); i, j = np.round((z - gz[0]) * 2).astype(int), np.round((x - gx[0]) * 2).astype(int); on = (i >= 0) & (i < len(gz)) & (j >= 0) & (j < len(gx)); h = np.where(on, H[np.clip(i, 0, len(gz) - 1), np.clip(j, 0, len(gx) - 1)], -999.)
    return ((h > -900) & (np.abs(h - P.top(x, z)) > 1.2)) | ((x > MID - HALF - 4.5) & (x < MID + P.INR + P.WIDE + 3) & (z > P.BACK_Z - 3) & (z < P.LIP + 6)), h
def trees(rows, pic):
    """rows: the trees one by one; pic: the picture the shader reads, its filled places in the same order"""
    import practice_shape as P
    ramp, skin = on_ramp(rows[:, 0], rows[:, 2]); gone = in_way(rows[:, 0], rows[:, 2]) | ramp | P.on_ice(rows[:, 0], rows[:, 2]); i, j = np.nonzero(pic[..., 3]); assert len(i) == len(rows); pic = pic.copy(); pic[i[gone], j[gone], 3] = 0; left = rows[~gone].copy(); own = (skin[~gone] > -900) & (left[:, 2] < -25); left[own, 1] = skin[~gone][own] - .45      # and what stands at its foot stands on its snow
    # the landing's snow lies over the mountain's: a tree there stands on it, as much smaller as it was buried
    x, z = left[:, 0], left[:, 2]; over = P.hill(x, z) - P.ground(x, z); on = (over > .5) & (P.past_rim(x, z) < -1) & (x > -74) & (x < -10) & (z > -20) & (z < 98); left[on, 1] = P.hill(x[on], z[on]) - .45; left[on, 3] = np.maximum(left[on, 3] - over[on], np.minimum(left[on, 3], 5.5)); print('trick ramp:', int(on.sum()), 'trees set onto the landing')
    return left, pic, rows[gone]
