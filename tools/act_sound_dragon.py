"""The sounds of the three little acts on the dragon's long way (C, D, E), made with the sums of tools/act_sound.py; A and B come from tools/dragon_sound.py. After tools/act_json.py Dragon: python tools/act_sound_dragon.py [C D E] -> Assets/Alpspace/Dragon/Act/*.wav"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'act_sound.py'); source = open(__file__, encoding='utf-8').read(); exec(source[:source.index('\nALL = dict(')])
ACTS = json.load(open(f'{ROOT}/Assets/Alpspace/Dragon/acts.json'))['acts']; seconds = lambda i: ACTS[i]['seconds'] + .3
def soft_fall(): x = band(noise(.7), 120, 2600) * np.exp(-T(.7) * 9) * 1.2; put(x, boom(.6, 74, 8), 0, .9); return x # snow on snow
def cry(x, a, s, f0, f1, g): # a voice: high ones are the little one
    q = T(s); e = np.minimum(q / .05, 1) * np.minimum((s - q) / (.4 * s), 1); ph = 2 * np.pi * np.cumsum((f0 + (f1 - f0) * (q / s) ** .8) * (1 + .22 * np.exp(-((q - .2 * s) / (.12 * s)) ** 2)) * (1 + .012 * np.sin(2 * np.pi * 9 * q))) / SR
    y = sum(np.sin(ph * k + .5 * np.sin(ph * .5)) / k ** .9 * w for k, w in ((.5, .3), (1, 1), (2, .6), (3, .45), (4, .25), (5, .15))) + band(noise(s), 1200, 5000) * .25; put(x, y * e, a, g)
def c(): # the winch lets go, ropes sing, and the harpoons come down
    x = np.zeros(int(2.6 * SR)); [put(x, knock(520 - 16 * k, .10, 45), .02 + .045 * k, 1. - .05 * k) for k in range(12)]; put(x, knock(130, .5, 10), .55, 1.5); q = T(1.4); put(x, np.sin(2 * np.pi * np.cumsum(98 + 30 * np.exp(-q * 9)) / SR + 2.2 * np.sin(2 * np.pi * 196 * q) * np.exp(-q * 5)) * np.exp(-q * 3.2), .55, 1.)
    save('Dragon', 'StrikeC', hall(x, 1.6, .25, 4200)); x = np.zeros(int(seconds(2) * SR))
    for a in strikes('Dragon', 2)[::2]:
        q = T(.9); put(x, np.sin(2 * np.pi * np.cumsum(118 + 40 * np.exp(-q * 12)) / SR) * np.exp(-q * 6), max(a - 1.5, 0), .9); put(x, knock(210, .25, 18), max(a - 1.5, 0), .8); put(x, whizz(1.3, 700, 2600), a - 1.3, .7); put(x, thud(1., 66), a, 1.3); put(x, knock(165, .7, 7) * (1 + .6 * np.sin(2 * np.pi * 21 * T(.7))), a + .03, .8) # it stands and trembles
    save('Dragon', 'ShowC', hall(x, 2., .28, 3200))
def d(): # a small sneeze in the shell, a big one from the wood, and the trees let go
    x = np.zeros(int(2.2 * SR)); [put(x, bell(f, 1.8, GLASS), .03 * k, .35) for k, f in enumerate((587.3, 880.))]; q = T(.5); put(x, band(noise(.5), 700, 3200) * (q / .5) ** 2, .25, .7); put(x, band(noise(.5), 900, 7000) * np.exp(-q * 13), .78, 1.6); cry(x, .76, .35, 760, 420, .6); save('Dragon', 'StrikeD', hall(x, 1.4, .3, 5200))
    x = np.zeros(int(seconds(3) * SR))
    for a in (1.5, 2.1): q = T(1.1); put(x, (band(noise(1.1), 180, 1500) * 1.3 + band(noise(1.1), 1500, 7000) * .6) * np.minimum(q / .02, 1) * np.exp(-q * 4), a, 1.); put(x, boom(.9, 80, 6), a, .7)
    for a in strikes('Dragon', 3)[::2]: put(x, knock(320, .2, 20), max(a - .95, 0), .30); put(x, whizz(.8, 220, 900), max(a - .8, 0), .35); put(x, soft_fall(), a, 1.)
    cry(x, 8.2, .5, 520, 700, .16); save('Dragon', 'ShowD', hall(x, 1.8, .26, 3400))
def e(): # it calls, beats its wings, touches the snow once and then has it: four notes going up
    x = np.zeros(int(2.4 * SR)); [put(x, bell(f, 2., GLASS), .05 * k, .35) for k, f in enumerate((440., 587.3, 880.))]; cry(x, .35, .7, 620, 940, .6); save('Dragon', 'StrikeE', hall(x, 2., .35, 5200))
    n = seconds(4); x = np.zeros(int(n * SR)); t = T(n); beat = 2 * np.pi * np.cumsum(np.interp(t, [0, 5, 7, 12], [2.6, 2.3, 1.5, 1.2])) / SR; x += band(noise(n), 70, 700) * 1.9 * np.clip(np.sin(beat), 0, 1) ** 2 * env(t, (0, 0), (.5, .2), (1.4, 1), (5.6, .9), (9, .35), (12, .05), (n, 0))
    cry(x, .9, .8, 540, 860, .5); [(put(x, soft_fall(), a, 1.1), put(x, band(noise(.6), 900, 5000) * np.exp(-T(.6) * 7), a, .7), cry(x, a + .1, .35, 900, 560, .4)) for a in (2.2,)]; cry(x, 6.7, 1.5, 560, 1120, .55); cry(x, 9.4, 1.3, 700, 980, .25)
    for k, f in enumerate((293.7, 440., 587.3, 880.)): q = T(3.2); put(x, (np.sin(2 * np.pi * f * q) + .3 * np.sin(4 * np.pi * f * q)) * np.minimum(q / .15, 1) * np.exp(-q * 1.1), 5.7 + .42 * k, .30)
    save('Dragon', 'ShowE', hall(x, 2.8, .42, 4200))
for k in [a for a in sys.argv[1:] if a in 'CDE'] or 'CDE': dict(C=c, D=d, E=e)[k]()
