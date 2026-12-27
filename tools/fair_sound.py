"""The sounds of Midnight Fair's act, made with the sums of tools/act_sound.py: mallet, puck and bell (Strike); fanfare of a fairground organ, rockets and bursts (Show). -> Assets/Alpspace/Fair/Act/*.wav"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = os.path.join(HERE, 'act_sound.py'); exec(open(__file__, encoding='utf-8').read().split('def village')[0])  # only its helpers: the rest would write the other mountains' sounds
def slide(s, a, b): t = T(s); return np.sin(2 * np.pi * np.cumsum(a * (b / a) ** (t / s)) / SR)
def organ(f, s): t = T(s); trem = 1 + .10 * np.sin(2 * np.pi * 6.2 * t); return sum(a * np.sin(2 * np.pi * f * k * t * (1 + d)) for k, a, d in ((1, 1, 0), (1, .6, .003), (2, .55, 0), (3, .28, 0), (4, .22, .002), (6, .10, 0))) * trem * np.minimum(t / .015, 1) * np.minimum((s - t) / .04, 1)
def strike():
    x = np.zeros(int(3.6 * SR)); put(x, knock(92, .5, 13), .14, 1.7); put(x, boom(.7, 70, 9), .14, 1.0); q = slide(.44, 260, 1500) * env(T(.44), (0, .2), (.4, 1), (.44, 0)); put(x, q, .17, .28); [put(x, knock(900 + 60 * k, .05, 90), .19 + .038 * k, .20) for k in range(11)]; put(x, bell(1046.5, 2.9, decay=.9), .62, 1.5); put(x, bell(523.3, 2.9, decay=1.1), .62, .7); put(x, bell(1046.5, 2.2), 1.05, .55); return hall(x, 2.2, .35, 5000)
def show():
    n = 10.6; x = np.zeros(int(n * SR)); c = 523.25; N = lambda k: c * 2 ** (k / 12)
    tune = [(0, .16, 0), (.18, .16, 4), (.36, .16, 7), (.54, .30, 12), (.90, .16, 7), (1.08, .52, 12), (1.70, .16, 9), (1.88, .16, 12), (2.06, .16, 14), (2.24, .34, 16), (2.66, .16, 14), (2.84, .16, 11), (3.02, .60, 12), (3.80, .16, 7), (3.98, .16, 9), (4.16, .16, 11), (4.34, .9, 12)]
    for a, s, k in tune: put(x, organ(N(k), s + .05), .70 + a, .15); put(x, organ(N(k - 12), s + .05), .70 + a, .09)
    for i, k in enumerate((0, 7, 4, 7, 5, 9, 7, 11, 0, 7, 0)): put(x, organ(N(k - 24), .16), .70 + .45 * i, .16)
    for i, tb in enumerate((1.75, 2.45, 3.1, 3.75, 4.35, 4.95, 5.55, 6.2, 6.3, 6.95)):
        w = band(noise(.95), 900, 5200) * env(T(.95), (0, 0), (.1, .5), (.95, .12)); put(x, w * .5 + .10 * slide(.95, 700, 2100) * env(T(.95), (0, 0), (.2, 1), (.95, 0)), tb - .95, .42); put(x, boom(1.9, r.uniform(48, 70), 3.2), tb + .06, 1.0 if i < 9 else 1.5)
        for k in range(26): put(x, band(noise(.03), 2500, 11000) * np.exp(-T(.03) * 160), tb + .35 + r.uniform(0, 1.3), r.uniform(.1, .45))
    return hall(x, 2.8, .32, 3200)
def strike_b(): # the big switch: a clunk, a buzz, the hooters of eight little cars
    x = np.zeros(int(2.8 * SR)); put(x, knock(170, .4, 12), 0, 1.5); q = T(.5); put(x, np.tanh(4 * np.sin(2 * np.pi * 100 * q)) * np.exp(-q * 7), .05, .4)
    for a, f in ((.35, 415.3), (.52, 523.3), (.95, 466.2), (1.1, 587.3)): q = T(.24); put(x, np.tanh(2.5 * np.sin(2 * np.pi * f * q)) * np.minimum(q / .01, 1) * np.minimum((.24 - q) / .05, 1), a, .4)
    return hall(x, 1.2, .25, 5000)
def show_b():
    n = 11.7; x = np.zeros(int(n * SR)); t = T(n); c = 523.25; tune = (0, 4, 7, 12, 7, 4, 0, 4, 5, 9, 12, 9, 7, 4, 2, 7)
    for k in range(60): put(x, organ(c * 2 ** (tune[k % 16] / 12), .15), .3 + k * .185, .12)
    for i, a in enumerate((.10, .32, .55, 1.0, 1.6, 2.3, 3.0, 3.8)):
        s = 9.8 - a; q = T(s); f = 95 + 14 * i + 12 * np.sin(2 * np.pi * (.4 + .07 * i) * q); put(x, np.tanh(2 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * (.6 + .4 * np.sin(2 * np.pi * 17 * q)) * np.exp(-((q - 1.2 - .3 * i) / 2.2) ** 2), a, .16); b = a + .8
        while b < 9.8: put(x, thud(.5, r.uniform(90, 130)), b, .7 * np.exp(-(b - a) * .15)); put(x, bell(r.uniform(700, 1100), .4, ((1, 1, 5), (1.48, .7, 6), (2.6, .5, 8))), b, .14); b += r.uniform(.8, 1.3)
        q = T(.22); f = (415.3, 523.3, 466.2, 587.3)[i % 4]; put(x, np.tanh(2.5 * np.sin(2 * np.pi * f * q)) * np.minimum((.22 - q) / .05, 1), a + 1.3, .3); put(x, rocketed(), 10. + .1 * i, .35)
    return hall(x, 1.8, .25, 3800)
if __name__ == '__main__': save('Fair', 'StrikeB', strike_b(), .8); save('Fair', 'ShowB', show_b()); save('Fair', 'Strike', strike(), .8); save('Fair', 'Show', show())
