"""The sounds of the Frozen Wave's three small acts (C, D, E), made with the sums of tools/act_sound.py. After tools/act_json.py Wave: python tools/act_sound_wave.py [C D E] -> Assets/Alpspace/Wave/Act/*.wav"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'act_sound.py'); source = open(__file__, encoding='utf-8').read(); exec(source[:source.index('\nALL = dict(')])
if os.environ.get('WAVE_ACT'): ROOT = os.environ['WAVE_ACT']
ACTS = json.load(open(f'{ROOT}/Assets/Alpspace/Wave/acts.json'))['acts']; seconds = lambda i: ACTS[i]['seconds'] + .3
def creak(s, f): # ice under load: a row of small slips that comes faster and faster
    x = np.zeros(int(s * SR)); a = 0.
    while a < s - .08: put(x, knock(f * r.uniform(.9, 1.15), .10, 42), a, .4 + .6 * a / s); a += .10 * (1 - .7 * a / s) * r.uniform(.8, 1.2)
    return x
def c(): # the reef: a tooth cracks and goes over; then its jaws, each a grinding rise and a clap
    x = np.zeros(int(2.8 * SR)); put(x, creak(.8, 210), 0, .8); put(x, crack(.7), .75, 1.4); put(x, boom(1.4, 60, 4), .85, 1.); [put(x, bell(f, 1.6, GLASS, 2.), .80 + .05 * k, .25) for k, f in enumerate((932., 1244., 698.))]; save('Wave', 'StrikeC', hall(x, 2.2, .35, 4200))
    n = seconds(2); x = np.zeros(int(n * SR)); x += band(noise(n), 30, 150) * 1.8 * env(T(n), (0, 0), (1., .7), (n - 2, .6), (n, 0)); last = -9
    for a in strikes('Wave', 2):
        if a > last + .3: last = a; put(x, creak(.6, 170), a - .6, .5); put(x, knock(118, .4, 14), a, 1.5); put(x, knock(131, .4, 14), a + .12, 1.5); put(x, shards(), a + .02, .55); put(x, boom(.9, 70, 6), a, 1.)
    save('Wave', 'ShowC', hall(x, 2.2, .3, 3400))
def d(): # the shell shuts on its pearl: a soft clap and a rising chord; then the shoal, water and little glass bells that run from one side to the other
    x = np.zeros(int(3.4 * SR)); put(x, knock(170, .4, 12), .62, 1.3); put(x, knock(260, .3, 18), .66, .7); [put(x, bell(f, 2.6, GLASS, 1.2), .70 + .09 * k, .42) for k, f in enumerate((523.3, 659.3, 784., 987.8, 1174.7))]; save('Wave', 'StrikeD', hall(x, 3.2, .55, 6000))
    n = seconds(3); x = np.zeros(int(n * SR))
    for t0 in (1.3, 3.4, 5.6, 8.0):
        q = T(2.6); put(x, band(noise(2.6), 700, 6500) * np.sin(np.pi * np.minimum(q / 2.6, 1)) ** 2 * (1 + .5 * band(noise(2.6), None, 9) * 9), t0 - .1, .55)
        for k in range(11): put(x, bell((784., 880., 987.8, 1174.7, 1318.5, 1568.)[k % 6] * (2 if k % 4 == 3 else 1), .7, GLASS, 4.), t0 + .10 * k + r.uniform(0, .05), .16)
    for a in strikes('Wave', 3): put(x, band(noise(.25), 500, 5000) * np.exp(-T(.25) * 26), a, .9); put(x, knock(300, .2, 26), a, .6); put(x, boom(.6, 90, 9), a, .5)
    save('Wave', 'ShowD', hall(x, 3., .42, 4800))
def e(): # the lantern: a rope parts, glass on snow; then the icicles, each whistles down and rings where it stands
    x = np.zeros(int(2.8 * SR)); put(x, creak(.5, 420), 0, .5); put(x, crack(.3), .5, .5); put(x, whizz(.45, 500, 2200), .55, .4); put(x, shards(), 1.0, .9); put(x, knock(190, .3, 18), 1.0, .8); save('Wave', 'StrikeE', hall(x, 2., .30, 4600))
    n = seconds(4); x = np.zeros(int(n * SR)); last = -9
    for k, a in enumerate(strikes('Wave', 4)):
        if a > last + .15: last = a; q = T(1.); put(x, np.sin(2 * np.pi * np.cumsum(1500 - 800 * q) / SR) * q ** 3, a - 1., .10); put(x, whizz(.9, 900, 3600), a - .9, .30); put(x, crack(.4), a - 1.35, .35); put(x, bell((330., 392., 440., 523.3)[k % 4], 1.3, GLASS, 2.6), a, .32); put(x, boom(.8, 84, 7), a, .9); put(x, band(noise(.3), 1500, 8000) * np.exp(-T(.3) * 20), a, .5)
    save('Wave', 'ShowE', hall(x, 2.6, .35, 4200))
for k in sys.argv[1:] or 'CDE': dict(C=c, D=d, E=e)[k]()
