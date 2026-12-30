"""The sounds of Whiteout City's three later acts (C, D, E), made with the sums of tools/act_sound.py. After tools/act_json.py City: python tools/act_sound_city.py [C D E] -> Assets/Alpspace/City/Act/*.wav"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WHERE = os.environ.get('CITY_ACT'); __file__ = os.path.join(HERE, 'act_sound.py'); source = open(__file__, encoding='utf-8').read(); exec(source[:source.index('\nALL = dict(')])
if WHERE: ROOT = WHERE
ACTS = json.load(open(f'{ROOT}/Assets/Alpspace/City/acts.json'))['acts']; seconds = lambda i: ACTS[i]['seconds'] + .3
def lever(f): # the railwayman's lever in the drift: iron over, a latch falls in
    x = np.zeros(int(3. * SR)); put(x, knock(f, .4, 14), 0, 1.3); put(x, knock(f * 1.9, .25, 24), .07, .8); put(x, knock(f * .7, .5, 10), .30, 1.2); return x
def horn(s, notes): q = T(s); return sum(np.tanh(2.2 * np.sin(2 * np.pi * f * q)) for f in notes) * np.minimum(q / .04, 1) * np.minimum((s - q) / .10, 1)
def steel(s): return bell(r.uniform(150, 260), s, ((1, 1, 2), (1.48, .8, 2.4), (2.7, .6, 3.), (4.1, .5, 4.), (6.3, .3, 6.)))
def c(): # doors, a signal, the train rolls over its joints, faster and faster; brakes scream, it leaves the bridge, and a long plough through snow
    x = lever(170); [put(x, bell(f, 1.1, decay=2.2), .55 + .24 * k, .5) for k, f in enumerate((784., 659.3, 523.3))]; save('City', 'StrikeC', hall(x, 1.6, .28, 4800))
    n = seconds(2); x = np.zeros(int(n * SR)); t = T(n); HIT = min(h['from'] for h in ACTS[2]['hits'] if h['say'] == 'MIND THE GAP!'); put(x, horn(.9, (311.1, 370., 466.2)), .25, .16)
    a = 1.6; k = 0
    while a < HIT - .15: put(x, knock(150 + 25 * (k % 2), .2, 30), a, .5 + .05 * k); put(x, knock(140, .2, 30), a + .11, .4 + .05 * k); a += max(.24, .85 - .09 * k); k += 1
    x += (band(noise(n), 45, 300) * 2.6 + band(noise(n), 700, 2400) * .25) * env(t, (0, 0), (1.4, .05), (HIT - .3, .8), (HIT, .2), (n, 0)); q = T(1.5); put(x, np.sin(2 * np.pi * np.cumsum(2150 + 60 * np.sin(2 * np.pi * 23 * q)) / SR) * np.sin(np.pi * q / 1.5) * .8 + band(noise(1.5), 1800, 5200) * np.sin(np.pi * q / 1.5) * .6, HIT - 1.7, .30)
    for k in range(3): put(x, boom(2., 52, 3), HIT + .6 * k, 1.8 - .3 * k); put(x, steel(1.8), HIT + .6 * k + .03, .7 - .1 * k); put(x, crack(.6), HIT + .6 * k, .8)
    x += (band(noise(n), 60, 420) * 2.4 + band(noise(n), 900, 6000) * .6) * env(t, (0, 0), (HIT, 0), (HIT + .25, 1.), (HIT + 2.6, .5), (min(HIT + 5., n - .4), 0), (n, 0)); save('City', 'ShowC', hall(x, 2.2, .30, 3400))
def d(): # a hook opens; every load whistles down and lands as a big tin box does
    x = lever(140); put(x, horn(.35, (233.1, 293.7)), .75, .22); put(x, horn(.35, (233.1, 293.7)), 1.25, .22); save('City', 'StrikeD', hall(x, 1.8, .30, 4200))
    n = seconds(3); x = np.zeros(int(n * SR)); last = -9
    for a in strikes('City', 3):
        if a < last + .4: continue
        last = a; put(x, knock(520, .15, 40), max(0, a - 1.6), .5); put(x, whizz(1.3, 220, 900), a - 1.35, .45); put(x, boom(1.8, 50, 3.4), a, 1.7); put(x, steel(1.5), a + .02, .75); [put(x, knock(r.uniform(170, 420), .3, 16), a + .12 + r.exponential(.22), r.uniform(.2, .55)) for _ in range(9)]; put(x, band(noise(1.1), 600, 5200) * np.exp(-T(1.1) * 5), a, .55)
    save('City', 'ShowD', hall(x, 2.4, .32, 3200))
def e(): # drums in the stand and voices that rise as the wave comes round; each foam hand lands soft and round
    x = lever(190); [put(x, brass(((0, .16, f),), .3), .6 + .17 * k, .5) for k, f in enumerate((392., 523.3, 659.3))]; put(x, brass(((0, .7, 784.),), .9), 1.11, .6); save('City', 'StrikeE', hall(x, 2.4, .42, 4600))
    n = seconds(4); x = np.zeros(int(n * SR)); t = T(n); swell = env(t, (0, .1), (1.2, .5), (5., 1.), (9., .7), (n - .6, 0), (n, 0))
    crowd = sum(band(noise(n), f * .86, f * 1.16) * g for f, g in ((430, 1.), (620, .9), (1050, .55), (2300, .22))); x += crowd * swell * (.62 + .38 * np.sin(2 * np.pi * .42 * t - 1.2)) * 1.3
    for k in range(int((n - 2.) / .5)): put(x, thud(.5, 74 if k % 4 else 58), .6 + .5 * k, .75 if k % 4 else 1.1); k % 4 == 3 and put(x, knock(330, .12, 34), .85 + .5 * k, .45)
    for a in strikes('City', 4): put(x, boom(.7, 92, 8), a, .9); put(x, band(noise(.35), 300, 2600) * np.exp(-T(.35) * 16), a, .5)
    save('City', 'ShowE', hall(x, 3., .42, 3800))
for k in sys.argv[1:] or 'CDE': dict(C=c, D=d, E=e)[k]()
