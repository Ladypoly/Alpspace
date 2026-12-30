"""The sounds of Midnight Fair's three small acts (C, D, E), made with the sums of tools/act_sound.py. After tools/act_fair.py and tools/act_json.py Fair: python tools/act_sound_fair.py [C D E] -> Assets/Alpspace/Fair/Act/*.wav
FAIR_ACT=<folder>: a mountain that is not in Assets yet"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'act_sound.py'); source = open(__file__, encoding='utf-8').read(); exec(source[:source.index('\nALL = dict(')])
ROOT = os.environ.get('FAIR_ACT', ROOT)
ACTS = json.load(open(f'{ROOT}/Assets/Alpspace/Fair/acts.json'))['acts']; seconds = lambda i: ACTS[i]['seconds'] + .3
def flap(s=.10): return band(noise(s), 700, 5200) * np.exp(-T(s) * 42) # one card against the next
def spring(s=1.1, f=120): q = T(s); return np.sin(2 * np.pi * np.cumsum(f * (1 + .35 * np.sin(2 * np.pi * 17 * q) * np.exp(-q * 5))) / SR) * np.exp(-q * 5) + .5 * bell(f * 3.1, s, decay=4.)
def c(): # the plunger: ratchet, spring, and the table wakes with a run of bells; then the ball rolls and every bumper has a voice of its own
    x = np.zeros(int(2.8 * SR)); [put(x, knock(300 + 40 * k, .08, 60), .03 * k, .35) for k in range(7)]; put(x, spring(), .24, 1.); put(x, knock(95, .4, 12), .25, 1.2); [put(x, bell(f, 1.2, decay=2.), .42 + .07 * k, .22) for k, f in enumerate((523.3, 659.3, 784., 1046.5, 1318.5))]; save('Fair', 'StrikeC', hall(x, 1.8, .28, 5200))
    n = seconds(2); x = np.zeros(int(n * SR)); tb = json.load(open(f'{ROOT}/output/acts/fair_tilt.json')); end = tb[-1]; q = T(n); roll = band(noise(n), 40, 210) * (1 + .4 * np.sin(2 * np.pi * 5.2 * q)) * env(q, (0, 0), (.5, 0), (.8, 1.), (end - .1, .9), (end, 0), (n, 0)); x += roll * 1.5
    for k, a in enumerate(tb[:-1]): f = (659.3, 784., 987.8, 880., 1174.7)[k % 5]; put(x, knock(160, .3, 18), a, 1.2); [put(x, bell(f, .9, decay=3.), a + .085 * j, .34 - .07 * j) for j in range(3)]; put(x, spring(.5, 190), a, .4)
    put(x, thud(1.6, 58), end, 1.4); [put(x, bell(f, 1.6, decay=1.6), end + .10 + .12 * k, .25) for k, f in enumerate((784., 659.3, 523.3, 392.))]; save('Fair', 'ShowC', hall(x, 2.2, .28, 4400))
def d(): # a card is pulled; the tower holds its breath and comes down as a long shuffle; then every card lands flat
    x = np.zeros(int(3.0 * SR)); put(x, flap(.16), 0, 1.); put(x, whizz(.5, 900, 3800), .1, .4); a = .75
    while a < 2.5: put(x, flap(), a, r.uniform(.4, 1.)); a += r.uniform(.018, .06) * (1.6 - .5 * a)
    [put(x, knock(r.uniform(180, 420), .2, 24), r.uniform(1.3, 2.4), .5) for _ in range(12)]; put(x, boom(1.2, 64, 5), 1.6, .8); save('Fair', 'StrikeD', hall(x, 1.8, .26, 5600))
    n = seconds(3); x = np.zeros(int(n * SR)); q = T(n); x += band(noise(n), 900, 5200) * .30 * env(q, (0, 0), (1.5, 0), (2.4, 1.), (6.5, .7), (8., 0), (n, 0)); a = 1.4
    while a < 7.: put(x, flap(), a, r.uniform(.15, .45)); a += r.uniform(.03, .16)
    for k, a in enumerate(strikes('Fair', 3)): put(x, whizz(.8, 700, 3000), a - .8, .35); put(x, band(noise(.3), 300, 4200) * np.exp(-T(.3) * 22), a, 1.1); put(x, knock((150, 190, 170)[k % 3], .3, 18), a, 1.); put(x, boom(.7, 78, 8), a, .8)
    save('Fair', 'ShowD', hall(x, 2.0, .25, 5000))
def e(): # a match, a fuse that spits and runs away; six and a half seconds later the great gun speaks, and it rains toffee
    x = np.zeros(int(3. * SR)); q = T(2.9); put(x, band(noise(.35), 1500, 9000) * np.exp(-T(.35) * 9), 0, .9); put(x, band(noise(2.9), 2600, 11000) * env(q, (0, 0), (.15, 1.), (1.2, .8), (2.9, 0)) * (1 + .6 * band(noise(2.9), None, 30) * 6), .1, .6); [put(x, crack(.2), .2 + r.uniform(0, 1.8), .15) for _ in range(9)]; put(x, bell(392., 1.4, decay=2.), .05, .3); save('Fair', 'StrikeE', hall(x, 1.4, .2, 7000))
    n = seconds(4); x = np.zeros(int(n * SR)); q = T(4.6); BOOM = 6.6; put(x, band(noise(4.6), 2600, 10000) * env(q, (0, 1.), (4.2, .7), (4.6, 0)), .15, .16); [put(x, knock(82, .5, 9), a, .8 + .05 * k) for k, a in enumerate(np.concatenate([np.arange(3.0, 5., .5), np.arange(5., 6.4, .25)]))]
    put(x, boom(3.6, 46, 1.5), BOOM, 2.4); put(x, crack(.9), BOOM, 1.4); put(x, brass([(0, 1.5, 196.), (0, 1.5, 247.), (0, 1.5, 294.)], 1.7), BOOM + .5, .30)
    for k, a in enumerate(q_ for q_ in strikes('Fair', 4) if q_ > BOOM): put(x, whizz(.8, 500, 2400), a - .8, .4); put(x, rocketed(), a, .8); put(x, bell((523.3, 587.3, 659.3, 784.)[k % 4], .9, decay=3.), a, .25)
    save('Fair', 'ShowE', hall(x, 3.0, .38, 3600))
for k in sys.argv[1:] or 'CDE': dict(C=c, D=d, E=e)[k]()
