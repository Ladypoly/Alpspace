"""The sounds of Moon Drop's three small acts (C, D, E), made with the sums of tools/act_sound.py. After tools/act_json.py Moon: python tools/act_sound_moon.py [C D E] -> Assets/Alpspace/Moon/Act/*.wav"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'act_sound.py'); source = open(__file__, encoding='utf-8').read(); exec(source[:source.index('\nALL = dict(')])
if os.environ.get('MOON_ACT'): ROOT = os.environ['MOON_ACT']
ACTS = json.load(open(f'{ROOT}/Assets/Alpspace/Moon/acts.json'))['acts']; seconds = lambda i: ACTS[i]['seconds'] + .3
def soft_fall(): x = band(noise(.7), 120, 2600) * np.exp(-T(.7) * 9) * 1.2; put(x, boom(.6, 74, 8), 0, .9); return x # snow on snow
def c(): # the ratchet of the gate, then the motor of the lift takes hold; lumps of snow, wheels clicking over the mast
    x = np.zeros(int(3.0 * SR)); [put(x, knock(620 - 14 * k, .10, 45), .02 + .06 * k + .006 * k * k, 1. - .05 * k) for k in range(12)]; q = T(2.4); put(x, sum(np.sin(2 * np.pi * np.cumsum(np.interp(q, (0, 1.2, 2.4), (24, 58, 62))) / SR * k) / k for k in (1, 2, 3, 5)) * np.minimum(q / .5, 1) * np.minimum((2.4 - q) / .6, 1), .5, .45); put(x, bell(988., 1.2, decay=2.5), .10, .35); save('Moon', 'StrikeC', hall(x, 1.8, .3, 3800))
    n = seconds(2); t = T(n); hum = np.interp(t, (0, 1., n - 2, n), (0, 1, 1, 0)); x = .10 * hum * sum(np.sin(2 * np.pi * 61.5 * k * t) / k for k in (1, 2, 3, 5)); [put(x, knock(430, .08, 60), a + b, .22) for a in np.arange(.9, n - 1, 1.9) for b in (0, .09, .18)]
    for a in strikes('Moon', 2): put(x, whizz(min(1., a), 200, 900), max(a - 1., 0), .35); put(x, soft_fall(), a, 1.)
    save('Moon', 'ShowC', hall(x, 1.6, .22, 3000))
def d(): # the alarm clock, muffled by snow; then one warm note for every flower that lifts its head, up a scale
    x = np.zeros(int(3.2 * SR)); [put(x, bell(f, .5, decay=5.), a, .8 * (1 - a / 3.4)) for a in np.arange(0, 2.5, .055) for f in ((1568.,) if round(a / .055) % 2 else (1661.,))]; put(x, knock(210, .3, 18), 0, .7); save('Moon', 'StrikeD', band(hall(x, 1.6, .25, 5200), None, 5200))
    n = seconds(3); x = np.zeros(int(n * SR))
    for k, f in enumerate((392., 440., 493.9, 587.3, 659.3, 784., 880., 987.8, 1174.7, 1318.5)): q = T(2.2); put(x, (np.sin(2 * np.pi * f * q) + .35 * np.sin(4 * np.pi * f * q)) * np.minimum(q / .10, 1) * np.exp(-q * 1.7), 1.6 + .72 * k, .42)
    for a in strikes('Moon', 3): put(x, band(noise(.3), 300, 3800) * np.exp(-T(.3) * 18), a, .7); put(x, knock(250 + 25 * (int(a * 10) % 5), .25, 16), a, .8)
    save('Moon', 'ShowD', hall(x, 2.4, .4, 5200))
def e(): # the old camera: a spring, a clack, the plate slides; then corks, one hole after another, and soft lumps
    x = np.zeros(int(2.2 * SR)); put(x, band(noise(.35), 900, 4200) * T(.35) / .35, 0, .25); put(x, knock(740, .12, 40), .34, 1.2); put(x, knock(480, .15, 30), .40, 1.); put(x, band(noise(.4), 500, 2600) * np.exp(-T(.4) * 8), .72, .4); put(x, knock(300, .2, 25), 1.05, .8); save('Moon', 'StrikeE', hall(x, 1.4, .3, 4200))
    n = seconds(4); x = np.zeros(int(n * SR))
    for i, a in enumerate(strikes('Moon', 4)):
        q = T(.16); f = 300 + 60 * (i % 4); put(x, np.sin(2 * np.pi * (f * q + 900 * q * q)) * np.exp(-q * 26), max(a - 1.05, .05), 1.1); put(x, whizz(min(.9, a), 260, 1000), max(a - .9, 0), .25); put(x, knock(150 + 12 * (i % 5), .3, 17), a, 1.2); put(x, soft_fall(), a, .45)
    save('Moon', 'ShowE', hall(x, 2.6, .45, 2600))
for k in [a for a in sys.argv[1:] if a in 'CDE'] or 'CDE': dict(C=c, D=d, E=e)[k]()
