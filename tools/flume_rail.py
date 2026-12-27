"""One grind rail of the mill chute as one closed steel body: every joint is a ring both neighbours share, the edges of the crown are rounded, the flanks go down into the snow, the beginning comes up
out of the snow in a bow, the end is rounded and closed. The crown's top lies exactly on the points of the course. Used by village_dress.py and slopes/weld_rails.py."""
import numpy as np

# across, from the left foot to the right one: metres beside the line, metres below it
ACROSS = np.array([(-.61, 1.05), (-.17, .045), (-.115, 0), (.115, 0), (.17, .045), (.61, 1.05)])
RUN_IN = ((2.75, 1.30, .80), (2.15, .79, .88), (1.55, .41, .94), (1.0, .17, .98), (.5, .043, 1.0))  # rings before the first point: metres back, metres down, share of the width
END = ((.045, .012, .010), (.085, .050, .036))  # rings behind the last point: metres on, metres down, metres narrower on each side
FLANK = np.array((.45, .2, .14))
unit = lambda v: v / np.linalg.norm(v)


def rail(points, crown, tile=4.0):
    """points (n, 3). Gives the places (m, 3) and the faces, wound like meshkit's: a dict each with v (which places), uv, tint and normal of every corner, seg (the piece of the course it belongs
    to), side (top, left, right, end) and light: how far along that piece and how far across that side every corner lies, 0 to 1. Run-in and end take a part of the first and last piece's share."""
    p, crown = np.asarray(points, float), np.asarray(crown, float)
    d = np.array([unit(q) for q in np.diff(p, axis=0)])
    way = np.array([d[0]] + [unit(a + b) for a, b in zip(d[:-1], d[1:])] + [d[-1]])
    rings, along = [], []
    side = lambda t: unit(np.cross((0, 1, 0), t))

    def ring(c, t, a, down, s):
        rings.append(c + np.outer(a, side(t)) - np.outer(down, (0, 1, 0)))
        along.append(s)
    a, down = ACROSS.T
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    for back, low, wide in RUN_IN:
        ring(p[0] - d[0] * back, d[0], a * wide, down + low, -back)
    for i in range(len(p)):
        ring(p[i], way[i], a, down, L[i])
    for on, low, slim in END:
        ring(p[-1] + d[-1] * on, d[-1], a - np.sign(a) * slim, down + low, L[-1] + on)
    v, m, k, last = np.concatenate(rings), len(ACROSS), len(RUN_IN), len(rings) - 1
    out = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ACROSS, axis=0), axis=1))]  # share of the way from one foot over the crown to the other
    out /= out[-1]
    tints = [FLANK * .62, FLANK * 1.12, crown, crown, FLANK * 1.12, FLANK * .62]
    band = lambda j, s: (s / tile, (5.02 + out[j] * .96) / 8)
    faces = []

    def share(r):  # the run-in's rings on the first piece's part of the lightmap
        return .08 + .32 * (along[r] - along[0]) / -along[0]
    for r in range(last):
        seg = min(max(r - k, 0), len(p) - 2)
        s0, s1 = .08, .92  # the few pixels at a joint mix with their neighbours: a little inside the light changes least from piece to piece
        if r < k:
            s0, s1 = share(r), share(r + 1)
        elif r == k:
            s0 = share(k)
        elif r >= last - len(END):
            s0, s1 = (.84 + .03 * (q - last + len(END)) for q in (r, r + 1))
        if r == last - len(END) - 1:
            s1 = .84
        for j in range(m - 1):
            what = "left" if j == 0 else "right" if j == m - 2 else "top"
            t = lambda q: .5 + ACROSS[q, 0] / .34 * .8 if what == "top" else .3 if q in (1, m - 2) else .7
            ids = [(r, j), (r + 1, j), (r + 1, j + 1), (r, j + 1)]
            faces.append(dict(v=[q * m + c for q, c in ids], uv=[band(c, along[q]) for q, c in ids], tint=[tuple(tints[c]) for q, c in ids], seg=seg, side=what,
                              light=[(s0 if q == r else s1, t(c)) for q, c in ids]))
    for r, seg, turn, s in ((0, 0, 1, .08), (last, len(p) - 2, -1, .92)):  # closed at both ends
        for c in ((0, 1, 4, 5), (1, 2, 3, 4)):
            c = c[::turn]
            faces.append(dict(v=[r * m + q for q in c], uv=[((along[r] + a[q]) / tile, (5.02 + (.1 + down[q]) * .36) / 8) for q in c], tint=[tuple(FLANK * (.62 if q in (0, 5) else 1.12)) for q in c], seg=seg,
                              side="end", light=[(s, .5 + a[q] * .5) for q in c]))
    # directions: big faces keep theirs, the rounded edge turns from one into the other; the ends stay crisp
    big = [np.cross(v[f["v"][2]] - v[f["v"][0]], v[f["v"][3]] - v[f["v"][1]]) / 2 for f in faces]
    own = [unit(q) for q in big]
    at = {}
    for i, f in enumerate(faces):
        for q in f["v"]:
            at.setdefault((q, f["side"] == "end"), []).append(i)
    for i, f in enumerate(faces):
        f["normal"] = [unit(sum(big[n] for n in at[q, f["side"] == "end"] if own[n] @ own[i] > .2)) for q in f["v"]]
    return v, faces
