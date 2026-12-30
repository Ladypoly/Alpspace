"""Dragon's Rest: smooth fillings where bones and walls formed pockets that held a rider; dragon_drift.py turns them into drifts of snow that everybody sees. Run by dragon_long.py inside its names."""

DRIFTS, CAP = [], []


def lean(foot, back, h1=1.7, w1=1.1):
    """Something to slide off: from the foot line on the snow steeply up to h1, then flatter up to the back line inside of what stands there.
    foot: (x, z) ..., back: (x, z, height over the snow) ..., as many of one as of the other."""
    foot, back = np.asarray(foot, float), np.asarray(back, float)
    rows = []
    for i in range(len(foot) - 1):
        n = max(1, int(np.linalg.norm(foot[i + 1] - foot[i]) / 1.5))
        for k in range(n + (i == len(foot) - 2)):
            t = k / n
            a, b_ = foot[i] * (1 - t) + foot[i + 1] * t, back[i] * (1 - t) + back[i + 1] * t
            d = b_[:2] - a
            far = max(np.linalg.norm(d), 1e-3)
            s = a + d * min(w1 / far, .45)
            up = min(h1, b_[2] * .62)
            rows.append([(a[0], gy(*a) - .35, a[1]), (s[0], gy(*s) + up, s[1]), (b_[0], gy(b_[0], b_[1]) + b_[2], b_[1])])
    R = np.array(rows)
    for a, b_ in zip(R[:-1], R[1:]):
        for k in (0, 1):
            f = [a[k], b_[k], b_[k + 1], a[k + 1]]
            o = (a[0] + b_[0] - a[2] - b_[2]) * [1, 0, 1]
            o = o / (np.linalg.norm(o) + 1e-6) + [0, 1.0, 0]
            for q in ([f[0], f[1], f[2]], [f[0], f[2], f[3]]):
                DRIFTS[-1].append(q)


def groove(x0, x1, z0, z1, wide=2.2, fall=.12, s=.5):
    """The narrow clefts and steps on top of a big bone, bridged: everything there leads on down the mountain."""
    T = BVHTree.FromPolygons(hv.tolist(), hf.tolist())
    X, Z = np.arange(x0, x1 + .01, s), np.arange(z0, z1 + .01, s)
    H = np.full((len(Z), len(X)), np.nan)
    for i, z in enumerate(Z):
        for j, x in enumerate(X):
            h = T.ray_cast(Vector((x, gy(x, z) + 70, z)), Vector((0, -1, 0)), 60)[0]
            H[i, j] = np.nan if h is None else h.y
    top = np.nanmedian(H)
    k = int(round(wide / 2 / s))
    disc = [(a, b_) for a in range(-k, k + 1) for b_ in range(-k, k + 1) if a * a + b_ * b_ <= k * k + .1]
    low = np.where(np.isnan(H) | (H < top - 12), top - 60, H)

    def slide(A, pick, fill):
        P = np.pad(A, k, constant_values=fill)
        return pick([P[k + a:k + a + A.shape[0], k + b_:k + b_ + A.shape[1]] for a, b_ in disc], axis=0)
    C = slide(slide(low, np.max, top - 60), np.min, top - 60)  # the highest one a rider's reach apart, then back: only the clefts fill up
    for i in range(len(Z) - 2, -1, -1):
        C[i] = np.where((C[i] > top - 40) & (C[i + 1] > top - 40), np.maximum(C[i], np.minimum(C[i + 1] + fall * s, C[i] + 1.5)), C[i])
    on_ = (C > low + .06) & (C > top - 40)
    grow = slide(on_.astype(float), np.max, 0) > 0
    Y = np.where(on_, C, low - .05)
    n = 0
    for i in range(len(Z) - 1):
        for j in range(len(X) - 1):
            c = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            if any(on_[q] for q in c) and all(grow[q] and Y[q] > top - 40 for q in c) and max(Y[q] for q in c) - min(Y[q] for q in c) < 3:
                p = [np.array((X[b_], Y[a, b_], Z[a])) for a, b_ in c]
                for q in ([p[0], p[1], p[2]], [p[0], p[2], p[3]]):
                    CAP.append(q)
                n += 1
    return n, round(float((C - low)[on_].max()), 1) if on_.any() else 0


from mathutils import Vector
DRIFTS.append([])
# the claw in the landing line at 481: a long slim nose before it, most of it to the right where the track goes on
nose = [(-9.6, 456, 0), (-8.9, 466, 1), (-8.4, 475, 1.9), (-8.1, 483, 2.6), (-8.1, 487, 3.0)]
lean([(-9.8, 456), (-10.3, 466), (-11.0, 475), (-11.9, 484), (-11.3, 488.5)], nose)
lean([(-9.4, 456), (-7.6, 466), (-6.0, 475), (-4.5, 483.5), (-5.2, 488.5)], nose)
# the clefts on the shoulder at 654
m_ = groove(36, 53.5, 636, 663, s=.8)
DRIFTS.append([])
# the corner between the long bone and the paw at 687
lean([(20.3, 667), (26, 675.5), (33.8, 683), (34.3, 690), (32.5, 695.5)], [(20, 673, 4), (20.6, 689.5, 8), (27, 691, 7.6), (31, 691, 6), (30.5, 693.5, 5)], 2.8, 1.8)
DRIFTS.append([])
# the hollow under the spine at 945, on the left
lean([(-1.2, 920.5), (-7.5, 927), (-13, 934), (-13.1, 939.5), (-9.4, 947), (-8.9, 953), (-8.7, 959)],
     [(.6, 922, 6), (-2, 930, 6), (-5.5, 936, 5.4), (-5.5, 941, 4.4), (-5, 947, 3.2), (-5, 953, 2.2), (-6.5, 959, 1.2)])
DRIFTS.append([])
# the slanting bone at 1706, across the way of whoever comes from the left
lean([(-63.8, 1703), (-66.5, 1700.5), (-70.3, 1699), (-71.8, 1703.5), (-71.3, 1710), (-69.2, 1716)],
     [(-64.5, 1704.5, 1.5), (-66.5, 1704, 3), (-68, 1705, 4), (-69, 1708, 4.5), (-69.5, 1711, 4), (-69.4, 1714.5, 1)])
DRIFTS.append([])
# the open hand at 1820
nose = [(77.4, 1803, 0), (75, 1808.5, 1.6), (73, 1814, 3.2), (73, 1818, 4.4), (74, 1821, 5.5)]
lean([(76.9, 1802.6), (69.5, 1808), (65, 1813.8), (64.7, 1817), (68.5, 1823)], nose)
lean([(77.9, 1802.6), (80, 1808), (81, 1814), (80.3, 1820), (78.4, 1823)], nose)
# and the corner between its finger and its palm, filled as high as they are
lean([(65.5, 1809), (62.5, 1813), (61.5, 1817), (62.5, 1822), (67, 1826.5)], [(70, 1811, 2.5), (70.5, 1814, 5.5), (70.5, 1817.5, 7.8), (71, 1820.5, 8.6), (72.5, 1823, 8.3)], 6, 4)
DRIFTS.append([])
# the bowl of bone at 1795, open to whoever comes down: blown full, so that one rides over it or past it
nose = [(-12.5, 1780, 0), (-13, 1786, 2.4), (-13.2, 1792, 4.7), (-12.7, 1796.8, 5.9)]
lean([(-13, 1780), (-16.5, 1784), (-18.6, 1789), (-19, 1797)], nose, 2.6, 2.6)
lean([(-12, 1780), (-8.6, 1785.5), (-5.8, 1791), (-5.6, 1798.5)], nose, 2.6, 2.6)
# the flat faces of three piers under the long wall: snow the wind has thrown against them, lower and narrower to the open side
for a, b_, z in ((25.6, 5.2, 3417.9), (19.5, -.8, 3439.9), (12.7, -7.6, 3461.9)):
    DRIFTS.append([])
    at_ = lambda t: a + (b_ - a) * t
    lean([(at_(0), z - 5.6), (at_(.35), z - 4.1), (at_(.7), z - 2.3), (at_(1), z - .7)], [(at_(0), z + .5, 3.4), (at_(.35), z + .5, 2.9), (at_(.7), z + .5, 2.0), (at_(1), z + .5, .5)], 1.9, 1.25)
# the snow on both sides of every pier, raised out of the ground like the rest
for _, _, _, e0_, e1_, o_ in PIER_SNOW:
    DRIFTS.append([])
    f_, m_l = unit3((e1_ - e0_) * [1, 0, 1]), np.linalg.norm((e1_ - e0_) * [1, 0, 1])
    q_ = lambda t, w_: ((e0_ + f_ * t + o_ * w_) * [1, 1, 1])[[0, 2]]
    # it starts behind the corner a rider slides round who came along the upper side, or the two would hold them there
    lean([q_(1.0, .1), q_(m_l * .5, 1.9), q_(m_l * .85, 2.8), q_(m_l + .9, 2.2), q_(m_l + 3.0, .1)], [(*q_(1.2, -.5), .02), (*q_(m_l * .5, -.6), .85), (*q_(m_l * .85, -.6), 1.6), (*q_(m_l + .7, -.6), 1.2), (*q_(m_l + 2.8, -.5), .02)], 1.0, 1.2)
say("mended: clefts bridged", m_)
exec(compile((ROOT / "tools/slopes/dragon_drift.py").read_text(encoding="utf-8"), "dragon_drift.py", "exec"))
