"""Block c: the second glacier. The river's bed, the foot of the well with its frozen fall, the mammoth, the crystal steps, the throat, and what is left of the tongue below the last leap. Run by abyss_ice.py inside its own names."""
D_ = ab.D
mouths = lambda z, a, b: a + b * np.exp(-((zz - z) / 16) ** 2)
flat = lambda w: np.median(gnd[:, np.abs(uu) < w], 1)
low_ = np.sort(gnd[:, np.abs(uu) < 34], 1)[:, 18]
tube(FRONT - 16, 3112, road["pipe"]["u"], mouths(2708, 20.5, 3) + 1.6 * np.sin(zz / 19), mouths(2708, 16.5, 7) + 1.8 * np.sin(zz / 27 + 1), p=2.0, seed=11)
tube(FRONT - 16, 3112, road["gallery"]["u"], mouths(2708, 10.8, 2) + 1.0 * np.sin(zz / 13), mouths(2708, 11.5, 5) + 1.4 * np.sin(zz / 21), p=2.1, seed=12)
tube(3076, 3416, mid0, 50 + 8 * swell(3070, 3420) ** .6, 26 + 20 * swell(3070, 3420) ** .7, floor=low_, p=2.4, seed=13)
tube(3392, 3806, mid0, 45 + 7 * swell(3390, 3810) ** .6, 24 + 13 * swell(3390, 3810) ** .7, floor=low_, p=2.3, seed=14)
tube(3782, 4142, mid0, 46 + 5 * swell(3780, 4146) ** .6, 24 + 8 * swell(3780, 4146) ** .7, floor=flat(38), p=2.2, seed=15)
tube(4120, 4366, mid0, 32 + 3 * np.sin(zz / 17) * 0 + 2.5 * np.sin(zz / 11.5), 25.5 + 2.0 * np.sin(zz / 11.5), floor=flat(24), p=2.0, seed=16)  # rings of the drill that made it
# the last wall has a hole broken in it, with the outline of the one who went through: two legs' width, shoulders, the dome of a head
tube(4350, BACK + 20, mid0, np.full(NZ, 29.0), np.full(NZ, 20.0), floor=flat(24), p=2.6, seed=17)
tube(4354, BACK + 20, mid0, np.full(NZ, 11.5), np.full(NZ, 28.5), floor=flat(24), p=2.3, seed=18)
# ---- PART ----
for z, r in ((2788, 8.5), (2856, 9.5), (2914, 9.0), (2974, 9.5), (3034, 8.5)):  # windows between the gallery and the river's bed
    a, b = float(road["pipe"]["u"](z)), float(road["gallery"]["u"](z))
    ball(z, (a + b) / 2 - 3, 4.5, abs(a - b) * .42, 7.5, r)
for z, sg, r in ((2760, 1, 8), (2828, 1, 9), (2892, 1, 8), (2950, 1, 9.5), (3010, 1, 8.5)):  # hollows the water ate into the outer bank
    ball(z, float(road["pipe"]["u"](z)) + 20, 6, r, r * .8, r * 1.3)
for z, sg, r in ((3130, -1, 16), (3166, 1, 15), (3236, 1, 19), (3300, -1, 17), (3350, 1, 16), (3440, 1, 15), (3486, -1, 14), (3520, 1, 16), (3690, -1, 17), (3720, 1, 16), (3830, 1, 14), (3880, -1, 15), (3950, 1, 16), (4000, -1, 15), (4060, 1, 14)):
    t = TUBES[2 if z < 3400 else 3 if z < 3790 else 4]
    ball(z, sg * (t[3][int((z - Z0) / STEP)] - 2), 9, r, r * 1.15, r * 1.1)
WELLS.append((*W3(3244, 2, 0), .02, .9996, .02, 47.0, 10.0, 200.0))  # the foot of the round well, open to the sky
for q in ((2752, 10, 6), (2842, 18, 7), (2935, 6, 7), (3020, 13, 6), (2885, -34, 5), (3060, -24, 5), (3452, 8, 9), (3512, -22, 9), (3566, -22, 13), (3622, 20, 8), (3700, -8, 10), (3386, -16, 8), (3484, 24, 8.5), (3654, -6, 9), (3748, 16, 8.5), (3806, -14, 7), (3850, 28, 7), (3892, -8, 6.5), (3932, 24, 7), (3976, 8, 7), (4014, -28, 7), (4076, -8, 7.5), (4200, 0, 6), (4300, 4, 7.5)):
    well(*q, lo=17)
for q in ((2806, 14, 4), (3064, 6, 5), (3112, 8, 7), (3346, 6, 8.5), (3414, 14, 7), (3540, -30, 9), (3594, 8, 8), (3676, 24, 8), (3776, -4, 7), (3828, -22, 6.5), (3906, 30, 6.5), (3954, -24, 6.5), (4050, 22, 7), (4250, 0, 4)):
    well(*q, sun=False, lo=10)
for z0 in np.arange(2726, 4380, 23.0):
    if 3180 < z0 < 3310:
        continue
    n, bend, h_ = rng.integers(2, 4), rng.uniform(-9, 9), rng.uniform(1.6, 3.4)
    if 3340 < z0 < 4120:
        n += 1  # the ice is thickest here and the way in for the light the longest
    for _ in range(n):
        u0, long = rng.uniform(-84, 50), rng.uniform(26, 62)
        q = np.linspace(0, 1, 5)
        slit([(z0 + rng.uniform(-8, 8) + bend * math.sin(math.pi * t) + rng.uniform(-2.5, 2.5), u0 + long * t) for t in q], h_, rng.uniform(1.0, 3.2))
for z0, u0 in ((2760, 10), (2880, 8), (2960, 4), (3040, 0), (3370, 8), (3430, -4), (3500, 6), (3570, -8), (3640, 4), (3740, -6), (3820, 6), (3920, -4), (4000, 6), (4070, -4), (4180, 3), (4280, -4)):
    slit([(z0 + 11 * k + rng.uniform(-2, 2), u0 + rng.uniform(-6, 6)) for k in range(5)], rng.uniform(1.8, 3.2), rng.uniform(1.6, 3.2))
pillars(((3108, 24, 3.2), (3112, -32, 3.0), (3404, 30, 3.6), (3410, -30, 3.6), (3470, -34, 3.4), (3640, -30, 3.4), (3716, 24, 3.2), (3730, -28, 3.6), (3786, 26, 3.4), (3792, -27, 3.4), (3846, 46, 3.2), (3906, -46, 3.2), (3946, 44, 3.4), (4024, 45, 3.0), (4036, -45, 3.2), (4108, 33, 3.4), (4112, -33, 3.4)))
# the river that stopped in the air: ribs side by side from the rim of the well to the splash, one way behind it and one round it
for k, t_ in enumerate(np.linspace(-1, 1, 25)):
    z = 3250 + t_ * 54 + rng.uniform(-.6, .6)
    x, y, z = W3(z, -24.5 + 5.5 * t_ * t_ - rng.uniform(0, 2.2), 0)
    POSTS.append((x, y - 3, z, rng.uniform(1.7, 3.3) * (1.15 - .35 * abs(t_)), rng.uniform(0, 9), rng.uniform(-.02, .02), rng.uniform(-.02, .02)))
for z, u, b in ((2690, -44, 11), (2694, 46, 11), (2700, -9, 6), (3150, 44, 9), (3300, 42, 9), (3340, -34, 6), (4400 + 0, -48, 13), (4406, 50, 13), (1334 + D_, -56, 14), (1330 + D_, 58, 13), (1376 + D_, -56, 13), (1380 + D_, 58, 14), (1398 + D_, -46, 8), (1400 + D_, 47, 8)):
    seracs(z, u, b)
FALLS = ((2800, 1, 0, 9), (3000, 1, 0, 9), (3140, 1, 2, 12), (3360, -1, 2, 12), (3460, 1, 3, 11), (3676, -1, 3, 13), (3750, 1, 3, 12), (3870, 1, 4, 11), (3990, -1, 4, 12), (4170, 1, 5, 8), (4270, -1, 5, 8))
# ---- PART ----
top_u = np.interp(zz, [2672, 2760, 3000, 3080, 3180, 3310, 3420, 3800, 4130, 4392, 4656], [30, 36, 44, 64, 70, 70, 64, 62, 54, 40, 40])
# ---- PART ----
ARCS, UPC, WL = [(*W3(1498 + D_, 2, 0), 29, 20, 4.6, .10, 1.0), (*W3(1524 + D_, -31, 0), 14, 12, 3.1, -.35, 4.0)], -1, (0, 0, 0)  # ridden under after the last leap: x, y, z, half, height, thick, turn, seed
mam = np.load(parts.OUT / "mammoth.npz")
BEAST = mam["sdf"]
at_, turn, big = W3(3582, -25.5, -.5), math.radians(-28), 4.2  # it comes out of the wall, its head over the way, turned a little uphill to whoever comes
BAT = [*at_, math.cos(turn), math.sin(turn), big, *mam["at"]]
np.savez(parts.OUT / "beast_at.npz", at=np.array([*at_, turn, big]))
block(3598, -47, 12, 21, 15, 10, .04, 3.0), block(3614, -37, 6, 10, 7, 40, -.1, 3.0), block(3576, -45, 7, 14, 6, 70, .1, 3.0)  # what it is still frozen into
