"""The sounds of the Village's third, fourth and fifth act: the mill, the great bell, the quarry. python tools/village_sound.py [--root=<folder>] -> Act/Strike[CDE].wav, Show[CDE].wav
After tools/act_village.py and tools/act_json.py Village: what falls is heard at the second it strikes. The instruments are those of tools/act_sound.py."""
import os, sys
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'act_sound.py'), encoding='utf-8').read(); _src = _src[:_src.rindex('for k in sys.argv[1:]')]
exec(compile(_src, 'act_sound.py', 'exec'))
for q in sys.argv:
    if q.startswith('--root='): ROOT = os.path.abspath(q[7:])
r = np.random.default_rng(23)
creak = lambda s, f=95: (lambda q: band(np.sign(np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(2 * np.pi * .9 * q)) * (1 + .25 * band(r.normal(size=len(q)), None, 9) * 30)) / SR)) * .5 + noise(s) * .1, 180, 1500) * np.sin(np.pi * q / s))(T(s))
puff = lambda: (lambda q: band(noise(1.1), 120, 1500) * np.minimum(q / .012, 1) * np.exp(-q * 4.5) * 2.2)(T(1.1)) + .9 * boom(1.1, 74, 7)
COW = ((1, 1, 1), (1.48, .8, 1.4), (2.1, .5, 2.), (3.3, .4, 3.))

def mill():
    x = np.zeros(int(2.8 * SR)); put(x, knock(170, .3, 14), 0, 1.2); put(x, creak(1.3, 80), .1, 1.1); [put(x, knock(120 + 14 * k, .25, 18), .5 + .28 * k - .03 * k * k, .8) for k in range(7)]; save('Village', 'StrikeC', hall(x, 1.6, .25, 3500))
    n = 11.2; t = T(n); x = band(noise(n), 60, 380) * 1.4 * np.clip(1 + 40 * band(noise(n), None, 6), .3, 1.8) * env(t, (0, 0), (.6, .8), (7, .6), (n, 0)); q = 0.
    while q < 9.5: put(x, knock(r.uniform(95, 130), .25, 17), q, .55); q += .42
    for k, a in enumerate(strikes('Village', 2)): put(x, whizz(1., 250, 900), a - 1., .5); put(x, puff(), a, 1.25)
    save('Village', 'ShowC', hall(x, 1.6, .2, 3000))
def great_bell():
    x = np.zeros(int(4.5 * SR)); [put(x, bell(f, 4.2, ((.5, .8, .5), (1, 1, .8), (1.2, .55, 1.1), (1.5, .35, 1.4), (2., .5, 1.6), (2.66, .25, 2.4)), .9), .02 + a, g) for f, a, g in ((196., 0, 1.), (196., 1.05, .7), (196., 2.1, .5))]; put(x, knock(140, .2, 20), 0, .5); save('Village', 'StrikeD', hall(x, 3.6, .45, 4200))
    n = 11.2; t = T(n); x = np.zeros(len(t)); [put(x, bell(196., 4., ((.5, .8, .5), (1, 1, .8), (1.2, .55, 1.1), (2., .4, 1.6)), .9), .9 + 1.55 * k, .5 * .72 ** k) for k in range(5)]
    for k, a in enumerate((.15, .75, 1.35, 1.95, 2.55, 3.3, 4.05)): # as tools/act_village.py lets the snowballs go
        q = a + 1.
        while q < 9.6: put(x, boom(.5, r.uniform(60, 85), 11), q, 1. * np.exp(-(q - a) * .14)); put(x, band(noise(.4), 900, 4200) * np.exp(-T(.4) * 11), q, .5 * np.exp(-(q - a) * .14)); q += r.uniform(.75, 1.25)
    x += band(noise(n), 700, 3800) * .20 * env(t, (0, 0), (1.2, .7), (5, .5), (9.5, .15), (n, 0)); [put(x, bell(r.uniform(430, 820), .8, COW, 4.), r.uniform(.8, 9), .12) for _ in range(22)]; save('Village', 'ShowD', hall(x, 2.4, .3, 3200))
def quarry():
    x = np.zeros(int(3.2 * SR)); put(x, creak(.35, 140), 0, .6); put(x, knock(260, .25, 20), .30, 1.); [put(x, boom(1.6, 58 + 5 * k, 4.), .55 + .16 * k, 1.1 - .1 * k) for k in range(5)]; put(x, crack(.8), .55, .6); save('Village', 'StrikeE', hall(x, 3., .5, 2600))
    n = 11.2; t = T(n); x = band(noise(n), 35, 230) * 2.6 * env(t, (0, .6), (1.5, .9), (6, .5), (n, 0))
    for a in strikes('Village', 4): put(x, whizz(.9, 200, 800), a - .9, .4); put(x, stone(), a, 1.3)
    for _ in range(26): put(x, knock(r.uniform(180, 600), .2, 24), r.uniform(1., 10), .18)
    save('Village', 'ShowE', hall(x, 2.6, .35, 2600))
mill(); great_bell(); quarry()
