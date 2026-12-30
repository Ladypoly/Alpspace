"""The town round the ways of Whiteout City: rows of houses, what the avalanche left in the streets, the clock plaza, the camp, the skyline. Run by whiteout_city_dress.py, in the same names."""
for s_ in (rocks, farrocks):  # the shared builder sets broken teeth along both rims: only above the town
    for i_ in s_:
        s_[i_] = [p for p in s_[i_] if p[0][:, 2].mean() < 300 or 2930 < p[0][:, 2].mean() < 3400]  # and on the rims of the gorge
for i_ in shade_only:
    if i_ >= 4 and not 30 <= i_ <= 34:
        shade_only[i_] = [[], [], 0]
TONES = dict(brick=((.40, .125, .075), (.46, .20, .115), (.29, .12, .09), (.52, .32, .19), (.35, .16, .10)), stone=((.80, .72, .60), (.74, .70, .66), (.86, .76, .58), (.68, .62, .56)), glass=((.34, .44, .52), (.30, .48, .50), (.46, .50, .58), (.52, .44, .38)))
PANEL = ((.62, .22, .12), (.12, .38, .46), (.80, .36, .06), (.30, .42, .28))
NAMES = ("bakery", "noodle", "records", "cinema")
SLIDES = FENDS = 0
last_ = (99, 0)
count = 0
KM = int(vc.K)  # the finale stands this far below where it stood in the short run


def zone(z):
    """What kind of country this is: the town, or one of the places with their own things."""
    return "park" if 1712 < z < 2104 else "arcade" if 2140 < z < 2350 else "gorge" if 2925 < z < 3430 else "harbour" if 3430 <= z < 3890 else "stadium" if 3890 <= z < 4340 else "canal" if 4340 <= z < 4700 else "town"


def some_house(kind, z, u, W, L, top, yaw, lean, k, near):
    t = lambda n: TONES[n][k % len(TONES[n])]
    if kind == "tenement":
        s, p = tenement(z, u, W, L, top, yaw, lean, t("brick"), k, near, BRICK if k % 3 else LOFT)
    elif kind == "deco":
        s, p = deco(z, u, W, L, top, yaw, lean, t("stone"), k, near, k % 2 == 0)
    elif kind == "slab":
        s, p = slabblock(z, u, W, L, top, yaw, lean, (.80, .79, .76) if k % 2 else (.72, .74, .78), PANEL[k % 4], k, near)
    elif kind == "glass":
        s, p = curtain(z, u, W, L, top, yaw, lean, t("glass"), k, near, k % 2)
    else:
        s, p = brute(z, u, W, L, top, yaw, lean, (.66, .62, .56) if k % 2 else (.60, .60, .62), k, near)
    if near:  # shop signs, upright signs, towards the street
        E = s.edges(p)
        st = [i for i, e in enumerate(E) if e[3][0] * -np.sign(u) > .5]
        up_ = [i for i, e in enumerate(E) if e[3][1] < -.5]
        if st and kind in ("tenement", "slab", "deco") and k % 3 == 0:
            s.blade(p, st[0], .12, 4.6 + (k % 4), ("v_hotel", "v_bowl", "v_sauna", "v_arcade")[k % 4], 7.0)
        if up_ and E[up_[0]][2] > 11 and k % 4 == 1:
            s.fascia(p, up_[0], .5, max(3.0, s.foot(0, -L / 2) + 3.4), NAMES[k // 4 % 4], 9.5)
        if kind in ("tenement", "slab", "brute") and k % 5 == 2 and top > 12:
            s.bill(0, top + .5, -L * .5 + 3.2, ("radio", "mittens", "hotel", "shovel", "boards", "soup")[k // 5 % 6], min(12, W), min(6, W / 2), 0)
    return s, p


def kinds_at(z):
    if z < 660:
        return ("tenement", "tenement", "deco", "slab", "tenement", "brute")
    if z < 880:
        return ("brute", "glass", "deco", "glass", "slab")
    if z < 1215:
        return ("slab", "tenement", "brute", "glass", "tenement")
    if z < 1715:
        return ("tenement", "slab", "tenement", "deco")
    if z < 2930:
        return ("deco", "glass", "brute", "deco", "slab")
    if z < 4700:
        return ("tenement", "deco", "tenement")
    if z < 1480 + KM:
        return ("deco", "tenement", "glass", "deco", "brute")
    return ("tenement", "slab", "tenement")


CLOCK = (1392 + KM, -39)
SITE = (1336 + KM, 49)
KEEP = [(CLOCK[0], CLOCK[1], 13), (SITE[0], SITE[1], 17)]
free = lambda z, u, r: all((z - a) ** 2 + (u - b) ** 2 > (r + c) ** 2 for a, b, c in KEEP)
for sg in (-1, 1):
    # first row: shoulder to shoulder along the street, alleys between them
    z, last_ = 306.0 + (6 if sg > 0 else 0), (0, 306)
    while z < 1600 + KM:
        if zone(z + 10) in ("park", "gorge", "harbour", "stadium"):  # no street there
            z += 12
            last_ = (0, z)
            continue
        L, W = g_.uniform(15, 25), g_.uniform(14, 19)
        zm = z + L / 2
        low = zm > 1500 + KM or zm < 340 or zone(zm) == "canal"
        top = g_.uniform(9, 16) if low else g_.uniform(16, 38)
        u = sg * (float(np.max(vc.floor_w(np.array([z, zm, z + L])))) + 1.5 + W / 2 + g_.uniform(0, 3) + (7 if (sg > 0 and 690 < zm < 900) or (sg < 0 and (1090 < zm < 1300 or 1300 + KM < zm < 1500 + KM)) else 0))  # wider where the big jumps come down on the outside of a bend
        u = sg * max(abs(u), last_[0] + .7 + W / 2 - .9 - .07 * (z - last_[1]))  # no corner far into the street: the row steps out again a little at a time
        for push in (0, 5, 10, 15):
            if clear(zm, u + sg * push, max(L, W) * .5, 4) and free(zm, u + sg * push, max(L, W) * .5):
                K_ = kinds_at(zm)
                hit = g_.random() < .22
                yaw = math.degrees(math.atan(float(vc.centre(zm + 5) - vc.centre(zm - 5)) / 10)) + g_.uniform(-3, 3) + (g_.uniform(-10, 10) if hit else 0)
                h_ = some_house(K_[int(g_.integers(0, len(K_)))], zm, u + sg * push, W, L, top, yaw, (g_.uniform(3, 7), g_.uniform(-2, 5) * sg) if hit else (g_.normal(0, .7), g_.normal(0, .8)), count + 3, True)
                inn, z0_ = abs(u + sg * push) - W / 2 - .7, zm - L / 2
                if not (last_[0] <= inn + .4 and z0_ - last_[1] < 6):
                    s_ = h_[0]
                    fend(z0_, inn, sg, float(np.clip(float(s_.P(0, top, -L / 2)[1]) - gy(float(vc.centre(z0_)) + sg * (inn + 2), z0_) - 1.6, 1.2, 5.6)))
                    FENDS += 1
                last_ = (inn, zm + L / 2)
                if count % 2 and top < 34:
                    SLIDES += bool(roof_slide(h_[0] if isinstance(h_, tuple) else h_))
                count += 1
                break
        z += L + (g_.uniform(1.5, 4) if g_.random() < .7 else g_.uniform(8, 14))
    # behind them the towers
    for row, (off, high, step) in enumerate(((27, (42, 74), 14), (66, (60, 112), 22))):
        z = 290.0 + row * 13 + (9 if sg > 0 else 0)
        while z < 1640 + KM:
            if zone(z + 12) in ("gorge", "harbour", "stadium") or zone(z + 12) == "park" and row == 0:
                z += 14
                continue
            L, W = g_.uniform(20, 30), g_.uniform(18, 26)
            zm = z + L / 2
            u = sg * (float(vc.floor_w(zm)) + off + W / 2 + g_.uniform(-3, 6))
            k = count + row
            some_house(("deco", "glass", "brute", "glass", "deco", "slab")[int(g_.integers(0, 6))], zm, u, W, L, g_.uniform(*high) * (.62 if zm < 420 or zm > 1500 + KM else .6 if zone(zm) == "canal" else 1), g_.uniform(-6, 6), (g_.normal(0, .8), g_.normal(0, 1.0)), k, False)
            count += 1
            z += L + step + g_.uniform(0, 12)
# houses in the middle that part the ways
for kind, z, u, W, L, top, yaw, lean, k in (("tenement", 492, -13.0, 9.0, 22, 19, 3, (0, -1), 9),
                                            ("glass", 535, -8.0, 10.5, 26, 40, 2, (1, 1), 8), ("tenement", 559, -8.2, 10, 20, 24, 2, (0, 0), 15), ("slab", 510, 18.5, 8, 17, 21, 3, (0, 0), 5)):
    if clear(z, u, 1, W / 2 + 2.2):
        s, p = some_house(kind, z, u, W, L, top, yaw, lean, k, True)
        if z not in (559,):  # wall to wall with the one before
            prow(z - L / 2 + .3, u, W / 2 + .9, 17 if z in (492,) else 13, 6.4, seed=k)
        if z in (492,):
            warn(z - L / 2 - 20.5, u)
        count += 1
    else:
        say("no room for", kind, z, u)
say("houses", count)
say("roofs that shed their snow", SLIDES, "banks that lead riders back", FENDS)


# ---- clock plaza ---------------------------------------------------------------------
def clock_tower(z, u, w=9.6, top=46.0, lean=(1.5, 4)):
    """An old hall's bell tower: stone corners, long windows, four faces, a copper hood."""
    s = House(z, u, 8, lean, 9)
    st, W2 = (.42, .15, .09), w + 1.8
    p, y0 = rect(w, w, .9), top - 13
    s.walls_(p, None, y0, LOFT, st)
    s.piers(rect(w, w), None, y0 + .3, STONE, 1.5, .4, (.74, .66, .54), every=99, head=False)
    for y in (y0 - 9, y0 - 18):
        belt(s, rect(w, w, .9), y, .5, .7)
    cornice(s, p, y0, 1.1)
    q = rect(W2, W2, 1.3)
    s.ring(q, [(-.9, y0 + .3), (0, y0 + 1.2), (0, top)], "stone", st, True)
    for a, d, L, n in s.edges(q):
        if L < 4:
            for t in (-.06,):
                c = a + d * L / 2 + n * .1
                s.g.tube([s.P(c[0], y0 + 1.2, c[1]), s.P(c[0], top, c[1])], .42, 8, "roof", CON, cap=False)
            continue
        c, N3, D3 = a + d * L / 2, s.D(n[0], 0, n[1]), s.D(d[0], 0, d[1])
        m = s.P(c[0] + n[0] * .10, top - 5.7, c[1] + n[1] * .10)
        R_ = 3.9
        n_ = 20
        ang = np.linspace(0, 2 * math.pi, n_ + 1)
        P_ = lambda r, t, o=0.0: m + D3 * (r * math.sin(t)) + s.U * (r * math.cos(t)) + N3 * o
        for k in range(n_):  # the face: the trim sheet's clock on a round plate, in a deep ring
            f = [m + N3 * .02, P_(R_ * .93, ang[k], .02), P_(R_ * .93, ang[k + 1], .02)]
            uv = [((256 + 128 + 122 * (r * math.sin(t))) / 1024, (7 + .5 + .475 * (r * math.cos(t))) / 8) for r, t in ((0, 0), (1, ang[k]), (1, ang[k + 1]))]
            put(s.g, f, N3, uv, (1.0, .80, .52), -1)
            for r0, o0, r1, o1 in ((.93, .0, .95, .5), (.95, .5, 1.07, .5), (1.07, .5, 1.12, .0)):
                f = [P_(R_ * r0, ang[k], o0), P_(R_ * r0, ang[k + 1], o0), P_(R_ * r1, ang[k + 1], o1), P_(R_ * r1, ang[k], o1)]
                mid = np.mean(f, 0) - m
                plain(s.g, f, N3 * (r1 - r0) * R_ + (mid - N3 * (mid @ N3)) * (-(o0 - o1)) * (-1 if r0 < .94 else 1) * .3 + N3 * .01, "steel", (.20, .44, .36))
            if ang[k] < 1.3 or ang[k] > 5.0:  # snow on the ring
                f = [P_(R_ * 1.06, ang[k], .02), P_(R_ * 1.06, ang[k + 1], .02), P_(R_ * 1.12, ang[k + 1], .55), P_(R_ * 1.12, ang[k], .55)]
                put(s.g, f, s.U + N3 * .3, np.asarray(f)[:, [0, 2]] * .25, SNOW1, -2)
    cornice(s, q, top, 1.2)
    y = top + .9
    for k, (f, h, st_) in enumerate(((.98, 2.2, "steel"), (.72, 3.4, "steel"), (.50, 2.8, "roof"), (.50, .5, "steel"), (.40, 7.5, "steel"))):
        r0 = W2 * f
        r1 = W2 * (.72, .50, .50, .40, .02)[k]
        a, b = rect(r0, r0, r0 * .22), rect(r1, r1, r1 * .22)
        t = (.24, .50, .42) if st_ == "steel" else st
        for i in range(8):
            j = (i + 1) % 8
            fc = [s.P(a[i][0], y, a[i][1]), s.P(a[j][0], y, a[j][1]), s.P(b[j][0], y + h, b[j][1]), s.P(b[i][0], y + h, b[i][1])]
            mid = (np.array(a[i]) + a[j]) / 2
            out = s.D(mid[0], .3, mid[1])
            plain(s.g, fc, out, st_, t, None, True)
            if k in (0, 1, 4) and mid[1] < .1 * r0:  # snow lies on its windward half
                off = unit(out) * .12
                fs = [np.asarray(v) + off for v in fc]
                fs[2], fs[3] = fs[1] + (fs[2] - fs[1]) * .82, fs[0] + (fs[3] - fs[0]) * .70
                put(s.g, fs, out, np.asarray(fs)[:, [0, 2]] * .25, SNOW1, -2)
            if k == 2 and np.linalg.norm(np.array(a[i]) - a[j]) > 2:  # the lantern room is lit
                m = [np.asarray(v) for v in fc]
                c = np.mean(m, 0) + unit(s.D(mid[0], 0, mid[1])) * .04
                shine(s.g, [c + (v - c) * [.62, .74, .62] for v in m], s.D(mid[0], 0, mid[1]))
        y += h
    s.g.lathe([(.05, y - .4), (.45, y), (.05, y + .5), (.04, y + 2.6), (.0, y + 2.7)], s.P(0, 0, 0), 8, "steel", (.95, .74, .26), s.R)
    s.drift(p, 4.2)
    s.body(rect(W2, W2))
    # the hall it belongs to: a long roof with dormers
    return s


clock_tower = tally("clock_tower", clock_tower)
clock_tower(*CLOCK)
shell_house(SITE[0], SITE[1], 20, 24, 27.9, 4, 7)
crane(SITE[0] + 21, SITE[1] - 11, 47, 44, 14, 196, 17)
crane(548, 62, 58, 36, 12, 172, 14, (.92, .30, .10))
crane(1012, -60, 60, 38, 12, -8, 15, (1.0, .42, .03))

# lines of lamps across the street, tram wires, torn cables
for (z0, u0), (z1, u1), h, torn in (((372, -44), (378, 44), 13, False), ((610, -44), (614, 44), 15, True), ((716, -34), (722, 34), 16, False), ((800, -34), (806, 34), 17, True), ((864, -42), (868, 42), 18, False), ((1300 + KM, -37), (1306 + KM, 37), 18, False), ((1452 + KM, -40), (1446 + KM, 40), 14, True), ((1296, -42), (1300, 42), 17, False), ((1690, -42), (1686, 42), 15, False), ((2392, -44), (2396, 44), 16, False), ((2488, -43), (2484, 43), 15, True), ((2872, -43), (2878, 43), 16, False), ((4404, -38), (4408, 38), 13, False), ((4648, -37), (4642, 37), 13, False)):
    a, b = AT(z0, u0, h), AT(z1, u1, h)
    wires(a, b, 3.0, 2, .03, .35, torn)
    t = np.linspace(0, 1, 15)[1:-1]
    for k, q in enumerate(t):
        p = a + (b - a) * q - UPV * (4 * 3.0 * q * (1 - q))
        g = props[chunk(p[2])]
        if k % 3 == 1:  # a street lamp hung on the line
            g.tube([p, p - [0, .5, 0]], .02, 3, "steel", DARK, cap=False)
            g.lathe([(.05, -.42), (.36, -.72), (.38, -.80), (0, -.72)], p, 8, "steel", (.18, .34, .32))
            shine(g, [p + [.22 * x, -.82, .22 * y] for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, -1, 0)), shine(g, [p + [x, y, -.16] for x, y in ((-.2, -.92), (.2, -.92), (.16, -.74), (-.16, -.74))], (0, 0, -1))
            cap(g, p - [0, .70, 0], (.62, .22, .62), None, (2, 2), .05, seed=k)
        elif k % 3 == 0:  # pennants
            c = PAINT[k % 8]
            f = [p + [-.3, 0, 0], p + [.3, 0, 0], p + [0, -.75, .1]]
            for sg in (-1, 1):
                plain(g, f, (0, 0, sg), "steel", c)
for z, u, yaw, h in ((330, -20, 0, 6.5), (352, 22, 0, 6.0), (640, 26, 0, 6), (856, -30, 0, 7), (1470 + KM, 26, 0, 6), (4660, -24, 0, 6)):  # wooden power poles, their wires torn down
    p = AT(z, u)
    g = props[chunk(z)]
    ln = np.array([g_.uniform(-.14, .14), 1, g_.uniform(-.1, .1)])
    g.tube([p - ln, p + ln * h], [.17, .13], 7, "beam", (.62, .50, .42))
    for y, w in ((h - .5, 1.5), (h - 1.4, 1.2)):
        g.beam(p + ln * y - [w, 0, 0], p + ln * y + [w, 0, 0], .14, .16, "beam", (.62, .50, .42), bevel=0)
        cap(g, p + ln * y + [0, .07, 0], (w * 2, .16, .22), None, (5, 2), .03, seed=int(z))
        for x in (-w * .85, w * .85):
            g.lathe([(.05, 0), (.09, .08), (.05, .16), (.08, .24), (0, .3)], p + ln * y + [x, .08, 0], 6, "steel", (.30, .55, .48))
            q = p + ln * y + [x, .3, 0]
            far = AT(z + 12 + g_.uniform(0, 8), u + x * 2 + g_.uniform(-3, 3), .02)
            wires(q, far, .8, 1, .025, 0)
    busy.append((p[0], z, 2))

# ---- in the street -----------------------------------------------------------------------
def fallen_sign(rail, names):
    """Upright neon signs that came off their houses and lie on the slope, one long edge up: the edge is a rail, the face a ramp onto it."""
    pts, L = rail["pts"], 11.6
    X_ = lambda z: float(vc.centre(z)) + float(np.interp(z, [p[0] for p in pts], [p[1] for p in pts]))
    H_ = lambda z: gy(X_(z), z) + float(np.interp(z, [p[0] for p in pts], [p[2] for p in pts]))
    for k, name in enumerate(names):
        z0 = pts[0][0] + 1.2 + k * (L + .5)
        z1 = z0 + L
        g, w = props[chunk(z0)], walls[chunk(z0)]
        e = lambda z: np.array([X_(z), H_(z) - .06, z])
        f = lambda z: np.array([X_(z) + 3.5, gy(X_(z) + 3.5, z) - .12, z])
        q = [e(z0), f(z0), f(z1), e(z1)]
        n = unit(np.cross(q[3] - q[0], q[1] - q[0]))
        n = n if n[1] > 0 else -n
        board(g, [p + n * .01 for p in q], n, name, .55)
        plain(g, [p - n * .30 for p in q], -n, "siding", (.40, .42, .46))
        turn_to(w, q, n, "stone")
        for a, b in ((q[0], q[3]), (q[1], q[2]), (q[0], q[1]), (q[3], q[2])):
            g.beam(a - n * .15, b - n * .15, .16, .42, "steel", (.20, .21, .24), n, 0)
        for s_ in (.2, .8):  # the bracket it hung from
            p = q[0] + (q[3] - q[0]) * s_ - n * .3
            g.tube([p, p + [-.5, -.5, 0], p + [-1.1, -1.6, .2]], .07, 5, "steel", DARK, cap=False)
        cap(g, (q[1] + q[2]) / 2 + n * .02 + (q[0] - q[1]) * .16, (1.5, .34, L * .8), frame(q[2] - q[1], n), (3, 5), seed=int(z0))
        busy.append((X_(z0 + L / 2) + 1.5, z0 + L / 2, 8))


for rail in vc.CABLES:
    if rail["id"].startswith("sign_") and rail["id"] != "sign_beam":
        fallen_sign(rail, dict(sign_hotel=("v_hotel", "v_arcade"), sign_bowl=("v_bowl", "v_sauna"))[rail["id"]])


def off_way(z, u, a, b, gap):
    """Nothing in the riders' own line between a and b before and behind z, no ramp, no rail, no lip near."""
    zz = np.arange(z - a, z + b, 2.0)
    if min(np.abs(u - f(zz)).min() for f in WAYS) < gap or any(st["z"] - 62 < z < st["z"] + 16 for st in vc.STEPS):
        return False
    if any(d_["z0"] - 16 < z < d_["z1"] + 30 and abs(u - float(d_["u"](np.clip(z, d_["z0"], d_["z1"])))) < d_["w"] + 3.5 for d_ in SR.DECKS) or any(c[0] - 22 < z < c[1] + 14 and abs(u - float(c[2](z))) < c[3] + 3 for c in CAVES):
        return False
    if zone(z) == "arcade" and abs(u) < 19:
        return False
    if any(rl["pts"][0][0] - 16 < z < rl["pts"][-1][0] + 12 and abs(u - float(np.interp(z, [p[0] for p in rl["pts"]], [p[1] for p in rl["pts"]]))) < 5.5 for rl in vc.CABLES):
        return False
    x = float(vc.centre(z)) + u
    return not vc.in_cut(z, u, 3) and abs(u) < float(vc.floor_w(z)) - 4 and all((x - bx) ** 2 + (z - bz) ** 2 > (br * .8 + 3.5) ** 2 for bx, bz, br in busy)


rides = []
for k, z in enumerate([z for z in np.arange(296, 1600 + KM, 17.0) if zone(z) in ("town", "canal") or zone(z) == "arcade" and abs(z - 2130) < 12]):  # close to the riders' lines, never on them
    bus = k % 4 == 1
    for f_, sg in [(f_, sg) for f_ in ((WAYS[1], WAYS[0], WAYS[2]) if k % 2 else (WAYS[0], WAYS[1], WAYS[2])) for sg in ((-1, 1) if k % 3 else (1, -1))]:
        u = float(f_(z)) + sg * (5.4 if bus else 4.4)
        if off_way(z, u, 9 if bus else 6, 12 if bus else 4, 4.6 if bus else 3.9):
            if bus:
                ride_bus(z, u, ((.86, .10, .06), (.10, .34, .60), (.96, .44, .03), (.12, .42, .30))[len(rides) % 4], ("plaza", "oldtown", "tenth")[len(rides) % 3])
            else:
                ride_car(z, u, (1.0, .50, .03) if k % 5 == 0 else PAINT[(k * 3) % 8], k % 5 == 0)
            rides.append((int(z), round(u), "bus" if bus else "car"))
            break
say("things to ride", len(rides), rides)

spots = 0
for z in [z for z in np.arange(300, 1590 + KM, 9.0) if zone(z) in ("town", "canal", "arcade")]:
    for s_ in (-1, 1):
        for _ in range(3):
            zz, u = z + g_.uniform(-4, 4), s_ * g_.uniform(3, float(vc.floor_w(z)) - 1)
            if zone(zz) == "arcade" and abs(u) < 20:
                continue
            if clear(zz, u, 2.0, 3.4) and all((float(vc.centre(zz)) + u - bx) ** 2 + (zz - bz) ** 2 > (br * .75 + 2.4) ** 2 for bx, bz, br in busy[-400:]) and free(zz, u, 2):
                break
        else:
            continue
        k, spots = g_.random(), spots + 1
        if k < .30:
            car(zz, u, g_.uniform(-50, 50) + (180 if g_.random() < .3 else 0), PAINT[g_.integers(0, 8)] if k > .07 else (1.0, .46, .02), g_.uniform(.12, .72), (g_.uniform(-14, 6), g_.uniform(-14, 14)), k < .07, g_.random() < .2, hazard=g_.random() < .45)
        elif k < .46:
            lamp_post(zz, u, int(-np.sign(u)), g_.uniform(3.2, 5.6), (g_.uniform(-9, 9), g_.uniform(-3, 11)), g_.random() < .3)
        elif k < .55:
            traffic_light(zz, u, int(-np.sign(u)), g_.uniform(2.6, 3.8), int(g_.integers(0, 3)), g_.uniform(1.6, 3.2))
        elif k < .61:
            street_sign(zz, u, ("plaza", "tenth", "oldtown")[g_.integers(0, 3)], g_.uniform(1.6, 2.6), g_.uniform(-25, 25))
        else:
            wreck(zz, u, g_.uniform(2.6, 4.4), g_.uniform(3.4, 6.0), g_.uniform(.9, 2.2), seed=int(z) + (s_ > 0) * 7)
say("things in the street", spots)
for z, u, yaw, tint, tilt in ((610, -6, 24, (.80, .16, .10), (-9, 6)), (770, 24, -14, (.14, .40, .52), (-14, -8)), (832, -25, 18, (.86, .62, .12), (-12, 5)), (1338 + KM, -20, 34, (.80, .16, .10), (-14, -7)), (1210, -30, -18, (.14, .40, .52), (-8, 8)), (2800, 28, -20, (.14, .40, .52), (-14, -7))):  # trams and buses, pushed off their lines
    if clear(z, u, 3, 3):
        tram(z, u, yaw, tint, 1.5, tilt)
        mound(z - 5, u - 1, 3.4, 5, 1.6, seed=int(z), solid_=True)
    else:
        say("no room for the tram at", z, u)
# blocks of packed snow the avalanche carried along
def lumps_():
    lumps = 0
    for z in np.arange(262, 1540 + KM, 9.0):
        for sg in (-1, 1):
            if g_.random() > .62 - (z - 300) / 12000 - (.25 if zone(z) in ("park", "stadium") else 0) or 2350 > z > 2140:
                continue
            u0 = sg * (float(vc.floor_w(z)) * g_.uniform(.45, 1.0))
            for k in range(g_.integers(3, 8)):
                zz, u = z + g_.normal(0, 2.6), u0 + g_.normal(0, 2.2)
                if min(abs(u - float(f_(zz))) for f_ in WAYS) < 5.5 or vc.in_cut(zz, u, 3) or any(c[0] < zz < c[1] and abs(u - float(c[2](zz))) < c[3] + 1 for c in CAVES) or any(d["z0"] - 2 < zz < d["z1"] + 2 and abs(u - float(d["u"](zz))) < d["w"] + 4 for d in SR.DECKS):
                    continue
                x, r = float(vc.centre(zz)) + u, g_.uniform(.5, 1.5) * (1.35 if k == 0 else 1)
                chunk_(props[chunk(zz)], np.array([x, gy(x, zz) + r * .3, zz]), r, g_)
                lumps += 1
    return lumps


lumps = tally("lumps", lumps_)()
say("lumps", lumps)

# signs that call the forks from far off: a tall mast with the metro's mark over its mouth, a beacon mast at the highway's ramp
z, u = 984, 37
p = AT(z, u)
g = props[chunk(z)]
for a, b in ((-.7, -.7), (.7, -.7), (.7, .7), (-.7, .7)):
    g.tube([p + [a, -1, b], p + [a * .7, 24, b * .7]], .09, 4, "steel", (.12, .30, .56), cap=False)
for k in range(10):
    s0, s1 = 1 - .03 * k, 1 - .03 * (k + 1)
    for (a, b), (c, d_) in (((-.7, -.7), (.7, -.7)), ((.7, -.7), (.7, .7)), ((.7, .7), (-.7, .7)), ((-.7, .7), (-.7, -.7))):
        g.tube([p + [a * s0, k * 2.4, b * s0], p + [c * s1, k * 2.4 + 2.4, d_ * s1]], .04, 3, "steel", (.12, .30, .56), cap=False)
R = rot_y(14)
for s in (-1, 1):
    q = [p + R @ np.array([a, 26.2 + b, s * .45]) for a, b in ((-2.6, -2.6), (2.6, -2.6), (2.6, 2.6), (-2.6, 2.6))]
    board(g, q if s < 0 else [q[1], q[0], q[3], q[2]], R[:, 2] * s, "metro", .95)
for a, b, w, h in ((0, -2.68, 5.5, .16), (0, 2.68, 5.5, .16), (-2.68, 0, .16, 5.5), (2.68, 0, .16, 5.5)):
    g.box(p + R @ np.array([a, 26.2 + b, 0]), (w, h, 1.0), "steel", DARK, R, 0)
cap(g, p + [0, 28.9, 0], (5.4, .6, 1.2), R, (6, 3), .1, seed=3)
busy.append((p[0], z, 3))
for z, u, side in ((988, -30.5, 1), (1000, -3.5, -1)):
    p = AT(z, u)
    g = props[chunk(z)]
    g.tube([p - [0, 1, 0], p + [0, 13, 0], p + [0, 25, 0]], [.30, .22, .14], 8, "steel", STEEL)
    for k in range(3):
        for e_ in range(4):
            a = e_ * math.pi / 2 + .3
            c = p + [math.cos(a) * .75, 22.0 + k * 1.2, math.sin(a) * .75]
            M = frame((math.cos(a), -.35, math.sin(a)))
            g.box(c, (.62, .5, .3), "steel", DARK, M, 0)
            shine(g, [c + M @ np.array(v) for v in ((-.27, -.2, .17), (.27, -.2, .17), (.27, .2, .17), (-.27, .2, .17))], M[:, 2], (1, .96, .86))
    busy.append((p[0], z, 2.5))


# ---- the rescue camp ------------------------------------------------------------------------
F = vc.FINISH


def tent(z, u, yaw, W=8.4, L=12.0, H=3.9, tint=(1.0, .36, .08)):
    """A big arched tent on ribs: cloth that sags between them, a lit door under its awning, guy ropes, snow along the ridge."""
    p, M, g = AT(z, u, -.25), rot_y(yaw), props[chunk(z)]
    V_ = lambda a, b, c: p + M @ np.array([a, b, c], float)
    n, th = 9, np.linspace(0, math.pi, 9)
    zs = np.linspace(-L / 2, L / 2, 11)
    pt = lambda i, z_, sag: V_(-math.copysign(abs(math.cos(th[i])) ** .8, math.cos(th[i])) * W / 2 * (1 - sag), math.sin(th[i]) ** .8 * H * (1 - sag * 1.2), z_)
    sh = g.chart()
    for j in range(10):
        s0, s1 = (0 if j % 2 == 0 else .035), (.035 if j % 2 == 0 else 0)
        for i in range(8):
            q = [pt(i, zs[j], s0), pt(i, zs[j + 1], s1), pt(i + 1, zs[j + 1], s1), pt(i + 1, zs[j], s0)]
            out = np.mean(q, 0) - V_(0, .5, (zs[j] + zs[j + 1]) / 2)
            if 2 < i < 5:
                snowy(g, [v + unit(out) * .10 for v in q], out, sh, [(zs[j] * (1) + (k in (1, 2)) * (zs[j + 1] - zs[j]), i + (k > 1)) for k in range(4)], mass=True)
            else:
                plain(g, q, out, "steel", tint if (j // 2) % 2 == 0 else (.94, .93, .90), None, True)
    for j in range(0, 11, 2):
        g.tube([pt(i, zs[j], -.012) for i in range(9)], .06, 4, "steel", STEEL, cap=False)
    for sg, z_ in ((-1, zs[0]), (1, zs[-1])):
        plain(g, [pt(i, z_, 0) for i in range(9)], M[:, 2] * sg, "steel", tuple(np.array(tint) * .92), None, True)
        shine(g, [V_(a, b, z_ + sg * .05) for a, b in ((-1.1, .2), (1.1, .2), (1.0, 2.4), (-1.0, 2.4))], M[:, 2] * sg, (1, .84, .60))
        for a in (-1.15, 1.15):
            g.tube([V_(a, .1, z_ + sg * .06), V_(a * .92, 2.5, z_ + sg * .06)], .06, 4, "steel", STEEL, cap=False)
            g.tube([V_(a * 1.3, 0, z_ + sg * 1.9), V_(a * 1.3, 2.25, z_ + sg * 1.9)], .045, 4, "steel", STEEL, cap=False)
        q = [V_(-1.7, 2.7, z_ + sg * .05), V_(1.7, 2.7, z_ + sg * .05), V_(1.7, 2.25, z_ + sg * 2.0), V_(-1.7, 2.25, z_ + sg * 2.0)]
        plain(g, q, (0, 1, 0), "steel", (.94, .93, .90)), plain(g, [v - [0, .03, 0] for v in q], (0, -1, 0), "steel", tint)
        for e_ in (-1, 1):
            c = V_(e_ * 2.55, 1.9, z_ + sg * .04)  # a cross in a round field
            k_ = [c + M @ np.array([.5 * math.cos(a), .5 * math.sin(a), 0]) for a in np.arange(12) * math.pi / 6]
            plain(g, k_, M[:, 2] * sg, "steel", (.96, .96, .96))
            for w, h in ((.16, .64), (.64, .16)):
                plain(g, [c + M @ np.array([a * w / 2, b * h / 2, sg * .015]) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], M[:, 2] * sg, "steel", (.10, .55, .30))
    for j in range(0, 11, 2):
        for sg in (-1, 1):
            g.tube([V_(sg * W * .42, H * .62, zs[j]), V_(sg * (W / 2 + 2.0), -.1, zs[j])], .02, 3, "steel", DARK, cap=False)
    walls[chunk(z)].box(p + [0, H * .45, 0], (W * .9, H * .95, L), "stone", (1, 1, 1), M, 0)
    busy.append((p[0], z, 8))
    lamp(z - math.cos(math.radians(yaw)) * 9, u - math.sin(math.radians(yaw)) * 9, 2.4, 10, 12, 2)


tent = tally("tent", tent)
night()
def snowcat(z, u, yaw, tint=(.90, .22, .08)):
    p, M, g = AT(z, u, -.1), rot_y(yaw), props[chunk(z)]
    V_ = lambda a, b, c: p + M @ np.array([a, b, c], float)
    for sg in (-1, 1):  # tracks: a belt round five wheels
        belt_ = [(-2.3, .55), (-1.9, .12), (1.7, .12), (2.4, .62), (2.1, 1.05), (-1.9, 1.0)]
        for (a0, b0), (a1, b1) in zip(belt_, belt_[1:] + belt_[:1]):
            q = [V_(sg * .75, b0, a0), V_(sg * 1.75, b0, a0), V_(sg * 1.75, b1, a1), V_(sg * .75, b1, a1)]
            plain(g, q, np.mean(q, 0) - V_(sg * 1.25, .58, 0), "siding", (.15, .15, .17))
        for x in (.75, 1.75):
            plain(g, [V_(sg * x, b, a) for a, b in belt_], M[:, 0] * sg * (1 if x > 1 else -1), "steel", (.10, .10, .11))
        for a in (-1.7, -.85, 0, .85, 1.75):
            g.lathe([(0, 0), (.36, .02), (.36, .1), (0, .12)], V_(sg * 1.75, .55, a), 9, "steel", (.80, .80, .78), M @ np.array([[0, sg, 0], [1, 0, 0], [0, 0, 1.0]]))
    loft(g, (p, M), [[(-1.0, .7, l), (-1.15, 1.25, l), (-1.1, w, l), (-.85 * k, t, l), (.85 * k, t, l), (1.1, w, l), (1.15, 1.25, l), (1.0, .7, l)] for l, w, t, k in ((-2.3, 1.45, 1.55, 1.1), (-.55, 1.5, 1.62, 1.1), (-.35, 1.65, 2.75, 1.0), (1.35, 1.75, 2.85, 1.0), (1.75, 1.6, 1.9, 1.05), (2.45, 1.35, 1.5, 1.1))], "steel", lambda i, k: (.06, .09, .12) if i in (1, 2, 3) and k in (2, 4) or i in (1, 3) and k == 3 else tint, tint)
    q = [V_(-2.3, .2, 3.5), V_(2.3, .2, 3.5), V_(2.3, 1.25, 3.25), V_(-2.3, 1.25, 3.25)]
    for s in (-1, 1):
        plain(g, q, M[:, 2] * s, "siding", (1.0, .42, .03))
        g.beam(V_(s * .8, .7, 2.3), V_(s * .8, .6, 3.3), .16, .2, "steel", DARK, bevel=0)
        shine(g, [V_(s * .55 + a, 2.92 + b, 1.2) for a, b in ((-.18, 0), (.18, 0), (.18, .2), (-.18, .2))], M[:, 2])
    cap(g, V_(0, 2.8, .5), (1.7, .4, 1.6), M, (3, 3), .1, seed=int(z)), cap(g, V_(0, 1.55, -1.45), (2.1, .35, 1.6), M, (3, 3), .08, seed=int(z + 1))
    walls[chunk(z)].box(p + [0, 1.4, 0], (3.4, 2.6, 5.0), "stone", (1, 1, 1), M, 0)
    busy.append((p[0], z, 4.5))


snowcat = tally("snowcat", snowcat)
for z, u, yw, t in ((F + 26, -45, 60, (1.0, .36, .08)), (F + 46, -35, 32, (1.0, .45, .03)), (F + 26, 45, -60, (1.0, .45, .03)), (F + 46, 35, -32, (1.0, .36, .08)), (F + 66, -13, 8, (1.0, .36, .08)), (F + 66, 13, -8, (1.0, .45, .03)), (1514 + KM, 0, 4, (1.0, .36, .08)), (1536 + KM, 1, -6, (1.0, .45, .03))):
    tent(z, u, yw, tint=t)
smooth_ramp(1508.6 + KM, 0, 3.7, 15, 4.0, 2.6, seed=8)  # over both tents
for z, u, yw in ((1562 + KM, 1.5, 12), (1602 + KM, 32, -30), (F + 8, 41, -70), (F + 10, -40, 74)):
    snowcat(z, u, yw)
for z, u, a in ((1556 + KM, -5, 200), (1500 + KM, 30, 215), (1500 + KM, -30, 150), (F + 4, -33, 160), (F + 4, 33, 200)):  # lamps on tripods
    p, g = AT(z, u), props[chunk(z)]
    for k in range(3):
        b = k * 2.094
        g.tube([p + [math.cos(b) * 1.1, -.2, math.sin(b) * 1.1], p + [0, 3.2, 0]], .05, 4, "steel", STEEL, cap=False)
    g.tube([p + [0, 3.0, 0], p + [0, 5.4, 0]], .06, 5, "steel", STEEL)
    M = frame((math.sin(math.radians(a)), -.18, math.cos(math.radians(a))))
    for x, y in ((-.5, 0), (.5, 0), (-.5, .7), (.5, .7)):
        c = p + [0, 5.3, 0] + M @ np.array([x, y, .1])
        g.box(c, (.86, .58, .26), "steel", DARK, M, 0)
        shine(g, [c + M @ np.array(v) for v in ((-.38, -.24, .15), (.38, -.24, .15), (.38, .24, .15), (-.38, .24, .15))], M[:, 2], (1, .96, .86))
    busy.append((p[0], z, 2))
s = House(F + 95, 0, 0, (0, 0), 3)
s.bill(0, 0, 0, "boards", 21, 10.5, 0, 4.5)
busy.append((s.x, s.z, 14))

# ---- the skyline -----------------------------------------------------------------------------
SKY = {}


def far_tower(x, z, y0, y1, W, L, yaw, style, tint, steps):
    s = House.__new__(House)
    G_ = SKY.setdefault((0 if x < float(vc.centre(min(z, 1790 + KM))) else 1) + 2 * int(np.clip((z + 100) // 480, 0, 12)), Geo())
    s.g, s.w, s.r, s.solid, s.seed = G_, None, np.random.default_rng(abs(int(x * 3 + z))), False, 0
    s.x, s.z, s.y, s.R, s.o, s.U = x, z, 0.0, rot_y(yaw), np.array([x, 0.0, z]), UPV
    a = y0
    for k in range(steps):
        f, b = 1 - .22 * k, y0 + (y1 - y0) * (1 if k == steps - 1 else (.62, .84)[k] if steps == 3 else .72)
        p = rect(W * f, L * f, 2.0 if k and abs(int(x + z)) % 4 == 0 else 0)
        s.walls_(p, a, b, style, tint)
        if k == steps - 1:
            s.ring(p, [(.4, b - .2), (.4, b + 1.4)], "snow")
        put(G_, [s.P(q[0] * 1.02, b + (1.4 if k == steps - 1 else .02), q[1]) for q in p], UPV, [(0, 0)] * len(p), SNOW1, -2)
        a = b
    k = s.r.integers(0, 3)
    if k == 0:
        G_.tube([s.P(0, y1, 0), s.P(0, y1 + 26, 0)], [.7, .1], 4, "steel", (.5, .5, .55), cap=False)
    elif k == 1:
        G_.lathe([(W * .2, y1), (W * .16, y1 + 6), (.3, y1 + 22)], s.P(0, 0, 0), 6, "steel", (.36, .48, .46))


gs = np.random.default_rng(40)
n = 0
for z in np.arange(60, 2700 + KM, 46.0):
    for sg in (-1, 1):
        for row in range(3):
            if gs.random() < (.35 if row else .2):
                continue
            zc = z + gs.uniform(-14, 14)
            u = sg * (205 + row * 130 + gs.uniform(0, 90)) if zc < 1840 + KM else sg * gs.uniform(30 + max(0, 2050 + KM - zc) * .5, 560)
            zi = min(zc, 1800.0 + KM)
            b = float(vc.base(zi)) - .10 * max(0, zc - 1800 - KM)
            k = int(gs.integers(0, 5))
            far_tower(float(vc.centre(min(zc, 1790 + KM))) + u, zc, b - (170 if zc < 1700 + KM else 520), b + gs.uniform(30, 95) + row * 26 + (26 if gs.random() < .15 else 0), gs.uniform(22, 38), gs.uniform(22, 38), gs.uniform(-25, 25), (STONE, GLASSY, GRID, GLASSY, LOFT)[k], ((.66, .60, .54), (.36, .44, .54), (.58, .56, .56), (.44, .48, .58), (.64, .52, .44))[k], 1 + int(gs.integers(0, 3)))
            n += 1
say("skyline", n, "towers", sum(len(f) - 2 for g in SKY.values() for f in g.f), "triangles")


def loose(name, g):
    """A mesh of its own that takes no lightmap: skyline."""
    o = geo_object(name, g, "Props")
    me = o.data
    q = np.empty(len(me.loops) * 4, np.float32)
    me.color_attributes["Tint"].data.foreach_get("color", q)
    q = q.reshape(-1, 4)
    q[:, 3] = 0
    cell, k = np.full((len(q), 2), (-1.0, 0.0), np.float32), 0
    for f, uv in enumerate(g.uv):
        if f in g.kind:
            cell[k:k + len(uv)] = g.kind[f][:2]
        k += len(uv)
    for a in list(me.color_attributes):
        me.color_attributes.remove(a)
    ca = me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    ca.data.foreach_set("color", np.clip(q, 0, 1).ravel())
    me.color_attributes.active_color = ca
    me.uv_layers.new(name="Light")
    me.uv_layers.new(name="Cell")
    me.uv_layers["Cell"].data.foreach_set("uv", cell.ravel())
    me.uv_layers.active = me.uv_layers["UVMap"]
    return o


# a rescue helicopter goes round and round over the avenue
heli = Geo()
turn = np.array([[0, 1.0, 0], [-1, 0, 0], [0, 0, 1]])
heli.lathe([(0, 0), (.7, .25), (1.25, 1.2), (1.35, 2.6), (1.1, 4.2), (.5, 5.6), (.28, 7), (.2, 10.6), (0, 10.8)], (0, 0, 0), 12, "steel", (.92, .18, .08), turn)
heli.lathe([(.72, .22), (1.27, 1.18), (1.37, 1.9)], (.03, .06, 0), 12, "steel", (.06, .09, .12), turn)
heli.box((-10.4, 1.0, 0), (1.3, 2.2, .16), "steel", WHT, None, .02)
heli.box((-9.6, .35, 0), (.8, .1, 2.8), "steel", WHT, None, 0)
for a in range(4):
    t = a * math.pi / 2 + .4
    heli.beam((-2.4, 1.85, 0), (-2.4 + 6.4 * math.cos(t), 1.75, 6.4 * math.sin(t)), .4, .06, "steel", DRK, bevel=0)
heli.lathe([(.5, .9), (.42, 1.5), (.16, 1.6), (.16, 2.0), (0, 2.05)], (-2.4, 0, 0), 8, "steel", DRK)
for s in (-1, 1):
    heli.tube([(.3, -1.5, s * 1.1), (-.1, -1.75, s * 1.1), (-4.6, -1.75, s * 1.1)], .08, 5, "steel", DRK)
    for x_ in (-1.4, -3.6):
        heli.beam((x_, -1.7, s * 1.1), (x_, -.8, s * .7), .08, .08, "steel", DRK, bevel=0)
shine(heli, [(.2, -.45, -.4), (.2, -.45, .4), (.05, .25, .4), (.05, .25, -.4)], (1, 0, 0))
c0 = X3(1010, 0, 74)
runs("Helicopter", heli, c0, float(vc.yaw(1000)) - 62, -330, 330, 12, 34, 60)
runs("Helicopter_B", heli, X3(4600, 0, 84), float(vc.yaw(4600)) + 58, -330, 330, 12, 34, 60)  # it saw the letters


def ground_colour(x, z, u, col, ice):
    """City snow: tracks and grit where the streets are."""
    k = smooth(300, 380, z) * (1 - smooth(1560 + KM, 1620 + KM, z)) * (1 - smooth(1700, 1740, z) * (1 - smooth(2080, 2120, z))) * np.clip(.35 + noise(x, z, 9, 80) * .5 + noise(x, z, 2.3, 81) * .35, 0, 1) * smooth(4, 26, np.abs(u))
    return letters(x, z, u, col * (1 - .14 * k[..., None]) + np.array([.52, .50, .50]) * .14 * k[..., None])


_more = extra


def extra():
    mass, mid = kinds()
    out = {"Mass": mass, "Mid": mid, "Skyline": [(q, loose(f"Skyline_{q}", g)) for q, g in SKY.items()]}
    return {**_more(), **out}

for i in range(N):  # every corner has its place on a sheet: found now, not after the light
    odd = [f for f, (a, b) in enumerate(zip(props[i].f, props[i].uv)) if len(a) != len(b) or len(set(a)) != len(a)]
    assert not odd, ("section", i, [OWNER.get(id(props[i]), {}).get(f) for f in odd[:5]])
say("triangles of each part", sorted(((t, n, k) for k, (n, t) in SPENT.items()), reverse=True))
import os
if os.environ.get("CITY_DRY"):  # only the numbers, nothing written
    per = [sum(len(f) - 2 for f in props[i].f) for i in range(N)]
    say("props of each section", per)
    for i in (4, 10, 15, 17, 23, 26, 31, 36, 41, 45, 50):
        c = {}
        for f, n in OWNER.get(id(props[i]), {}).items():
            c[n] = c.get(n, 0) + len(props[i].f[f]) - 2
        say("section", i, sorted(((v, n) for n, v in c.items()), reverse=True)[:14])
    raise SystemExit("dry run")
done()
