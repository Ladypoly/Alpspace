"""The sounds of the dragon's act, made out of sums like the others: python tools/dragon_sound.py -> Assets/Alpspace/Dragon/Act/Strike.wav, Show.wav"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(HERE + '/act_sound.py', encoding='utf8').read().split('\ndef village')[0]; exec(compile(src, HERE + '/act_sound.py', 'exec'), globals())
GLASS = ((1, 1, .8), (2.76, .45, 1.5), (5.40, .28, 2.8), (8.93, .15, 4.5))
def beat(f=46, s=1.6): t = T(s); return np.sin(2 * np.pi * (f * t + 7 * (1 - np.exp(-t * 11)))) * np.exp(-t * 4.2) + .35 * band(noise(s), 40, 210) * np.exp(-t * 7) * 3
x = np.zeros(int(4.5 * SR)); put(x, beat(), 0, 1.6); put(x, beat(40), .40, 1.25); [put(x, bell(f, 3.8, GLASS), .04 + .06 * k, .30) for k, f in enumerate((196., 293.7, 440., 587.3))]; t = T(4.5)
for f in (98., 146.8, 220.): x += .16 * np.sin(2 * np.pi * f * t + 1.4 * np.sin(2 * np.pi * .7 * t)) * env(t, (0, 0), (.9, 1), (2.2, .6), (4.5, 0))
save('Dragon', 'Strike', hall(x, 3.2, .5, 3500))
n = 24.8; t = T(n); x = np.zeros(len(t)); R = lambda q: 852 + 32 * np.maximum(q - .35, 0) + .5 * np.maximum(q - .35, 0) ** 1.35; q = np.linspace(0, 16, 800); when = lambda z: float(np.interp(z, R(q), q)); T0, B0 = when(1290), when(1290) + .9
notes = [146.8, 174.6, 220., 261.6, 293.7, 349.2, 440., 523.3]
for k, z in enumerate(np.arange(866, 1292, 9.)): put(x, bell(notes[k * 3 % 8] * (2 if k % 4 == 3 else 1), 1.4, GLASS, 1.8), when(z), .10 + .10 * k / 47); put(x, knock(240 + 5 * k, .10, 45), when(z), .22) # light from bone to bone
for k, a in enumerate(np.arange(1.6, T0, 1.9)): put(x, beat(44), a, .55 + .05 * k); put(x, beat(38), a + .36, .42 + .04 * k) # the heart goes on
for f, a in ((73.4, 1), (110., .8), (146.8, .7), (220., .4), (293.7, .25)): x += .22 * a * np.sin(2 * np.pi * f * t + 1.1 * np.sin(2 * np.pi * .4 * t + f)) * env(t, (0, 0), (5, .10), (T0, .55), (T0 + .5, 1.2), (B0 + 6, .8), (n, 0))
b = np.clip((t - T0 + .2) / .9, 0, 1); x += band(noise(n), 500, 2600) * .8 * b * np.clip((B0 - .05 - t) / .12, 0, 1) # it draws breath
storm = band(noise(n), 70, 420) * 2.6 + band(noise(n), 420, 2400) * 1.0 + band(noise(n), 3000, 9000) * .35; storm *= np.clip(1 + 40 * band(noise(n), None, 8), .4, 1.9); x += storm * env(t, (0, 0), (B0, 0), (B0 + .15, 1.1), (B0 + 6.0, .8), (B0 + 8.2, .06), (n, 0)); put(x, boom(3., 44, 1.7), B0, 2.2)
def cry(a, s, f0, f1, g):
    q = T(s); e = np.minimum(q / .10, 1) * np.minimum((s - q) / (.45 * s), 1); f = (f0 + (f1 - f0) * (q / s) ** .8) * (1 + .16 * np.exp(-((q - .22 * s) / (.10 * s)) ** 2)) * (1 + .010 * np.sin(2 * np.pi * 7 * q)); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(np.sin(ph * k + .5 * np.sin(ph * .5)) / k ** .9 * w for k, w in ((.5, .8), (1, 1), (2, .7), (3, .6), (4, .4), (5, .3), (7, .2))); put(x, (y * (1 + .3 * np.sin(2 * np.pi * 31 * q)) + band(noise(s), 500, 3500) * .7) * e, a, g)
cry(B0 + 2.6, 2.6, 330, 150, .62); cry(B0 + 5.8, 1.8, 420, 230, .34); cry(B0 + 8.2, 2.0, 390, 180, .16)
for k in range(4): s = 1.2; q_ = T(s); put(x, band(noise(s), 45, 520) * 2.6 * np.sin(np.pi * q_ / s) ** 3, B0 + 2.9 + k * 2.2, .75 * .82 ** k) # its wings
save('Dragon', 'Show', hall(x, 3.4, .42, 3000)); print('eyes', round(T0, 2), 'breath', round(B0, 2))
# the second act: somebody trod on its tail
def rattle(s, a, b): # bones against each other
    x = np.zeros(int(s * SR)); q = 0.
    while q < s - .1: put(x, knock(r.uniform(260, 620), .09, 55), q, r.uniform(.4, 1.)); q += np.interp(q / s, [0, 1], [a, b]) * r.uniform(.7, 1.3)
    return x
x = np.zeros(int(3.2 * SR)); put(x, knock(180, .5, 10), 0, 1.4); [put(x, bell(f, 2.2, GLASS), .02, .4) for f in (233., 349.2)]; put(x, rattle(1.4, .05, .12), .1, .8); cry(.7, 2.2, 150, 90, .55); save('Dragon', 'StrikeB', hall(x, 2.6, .4, 3600))
n = 13.7; t = T(n); x = np.zeros(len(t)); x += band(noise(n), 28, 130) * 3.6 * env(t, (0, .4), (1.5, .8), (9, .5), (n, 0)); import json; H = json.load(open(ROOT + '/Assets/Alpspace/Dragon/acts.json'))['acts'][1]['hits']
for a in sorted({round(h['from'], 1) for h in H if h['say'] == 'WHIPPED!'}): put(x, rattle(1.8, .11, .03), max(a - 1.9, 0), .8); put(x, band(noise(.6), 250, 1800) * np.linspace(0, 1, int(.6 * SR)) ** 3, a - .6, 1.6); put(x, crack(.8), a, 1.7); put(x, boom(2., 46, 3), a, 1.8); put(x, rattle(1., .03, .1), a + .1, .7)
for a in sorted({round(h['from'], 1) for h in H if h['say'] == 'SPIKED!'}): put(x, thud(1., 72), a, 1.); put(x, rattle(.5, .03, .08), a, .5)
cry(9.4, 3., 170, 80, .5); save('Dragon', 'ShowB', hall(x, 2.8, .38, 3000))
