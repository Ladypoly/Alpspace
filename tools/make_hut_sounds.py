"""Sounds of the hut's toys, made from noise and tones here, so nothing needs a licence. Levels follow tools/make_sounds.py.
python tools/make_hut_sounds.py   (needs numpy, scipy and ffmpeg)"""
from pathlib import Path
src = (Path(__file__).parent / 'make_sounds.py').read_text(encoding='utf-8'); exec(compile(src[:src.index('# loops the ride graph drives')], 'make_sounds.py', 'exec'))      # its tools without its sounds
R = np.random.default_rng(23)
env = lambda s, a, d: np.clip(T(s) / a, 0, 1) * np.exp(-T(s) * d)
def at(total, *parts):
    y = np.zeros(int(total * SR))
    for t, g, x in parts: i = int(t * SR); x = x[:len(y) - i]; y[i:i + len(x)] += g * x
    return y

save('HutKnock', room(bell(1450, .22, ((1, 1), (1.62, .7), (2.41, .5), (3.9, .25)), 38) + .5 * band(noise(.22), 900, 6000) * np.exp(-T(.22) * 160), .25, .12), -18)      # granite on granite
s = 2.6; save('HutSlide', band(noise(s), 180, 1500) * slow(s, 24, .55, 1) * np.clip(T(s) / .08, 0, 1) * np.clip(1 - T(s) / s, 0, 1) ** .7 + .25 * band(noise(s), 60, 160) * np.clip(1 - T(s) / s, 0, 1), -24)
save('HutBell', room(bell(523, 4.2, ((.5, .5), (1, 1), (1.19, .7), (1.5, .45), (2, .6), (2.74, .3), (3.76, .2), (5.2, .12)), 1.5) * np.clip(T(4.2) / .002, 0, 1), .8, .15), -16)
s = 5.0; g = sum(a * np.sin(2 * np.pi * f * T(s) + 6 * k) * np.clip(T(s) / b, 0, 1) * np.exp(-T(s) * d) for k, (f, a, b, d) in enumerate(((92, 1, .01, .7), (138, .7, .03, .9), (187, .6, .08, .9), (266, .5, .15, 1.0), (391, .4, .25, 1.2), (577, .35, .35, 1.4), (842, .25, .4, 1.7), (1290, .15, .4, 2.2)))); save('HutGong', room(g + .4 * band(noise(s), 60, 300) * np.exp(-T(s) * 40), .9, .15), -16)
s = 1.8; save('HutFlare', band(noise(s), 90, 1400) * env(s, .12, 2.4) * slow(s, 14, .5, 1) + at(s, *((t, .5 * R.uniform(.3, 1), band(noise(.02), 1500, 9000) * np.exp(-T(.02) * 300)) for t in np.sort(R.uniform(.05, 1.6, 30)))), -18)
s = 3.0; save('HutSizzleLoop', loop(band(noise(s), 2500, 9000) * slow(s, 30, .3, 1) ** 2 + 2 * at(s, *((t, R.uniform(.2, .7), band(noise(.012), 1800, 8000) * np.exp(-T(.012) * 500)) for t in R.uniform(0, 2.9, 46)))), -28)
save('HutToast', at(.7, (0, 1, bell(880, .35, ((1, 1), (2, .3)), 12)), (.09, 1, bell(1320, .5, ((1, 1), (2, .3)), 10))), -20)      # the next colour is reached
s = .9; save('HutMunch', at(s, *((t, g, band(noise(.09), 250, 2600) * env(.09, .006, 34)) for t, g in ((0, 1), (.19, .8), (.38, .7), (.57, .5)))), -22)
s = 1.5; f = np.linspace(420, 1150, int(s * SR)); save('HutPour', .8 * band(noise(s), 500, 3200) * slow(s, 26, .4, 1) * np.clip(T(s) / .06, 0, 1) * np.clip((s - T(s)) / .12, 0, 1) + .25 * np.sin(2 * np.pi * np.cumsum(f * slow(s, 18, .97, 1.03)) / SR) * slow(s, 20, 0, 1), -22)
def drop(f0, f1, d): t = T(d); return np.sin(2 * np.pi * np.cumsum(np.linspace(f0, f1, len(t))) / SR) * env(d, .003, 9 / d)
save('HutPlop', room(at(.45, (0, 1, drop(300, 900, .12)), (.10, .5, drop(500, 1300, .08))), .2, .15), -20)
s = 1.1; save('HutSip', at(s, (0, 1, band(noise(.55), 900, 4200) * np.sin(np.pi * T(.55) / .55) ** .6 * slow(.55, 34, .2, 1)), (.66, 1.2, drop(260, 120, .14)), (.80, .7, band(noise(.28), 500, 1900) * env(.28, .05, 11))), -22)
# a small crowd: many voices as filtered buzz gliding up, claps and cowbells
s = 4.2; t = T(s); y = np.zeros(len(t))
for k in range(26):
    f0 = R.uniform(170, 420); st = R.uniform(0, .5); g = np.clip((t - st) / .15, 0, 1) * np.clip((s - .3 - t) / 1.6, 0, 1); p = np.cumsum(f0 * (1 + .25 * np.clip((t - st) / .5, 0, 1)) * slow(s, 5, .97, 1.03)) / SR; buzz = signal.sawtooth(2 * np.pi * p); c = R.uniform(600, 1100); y += g * (band(buzz, c * .8, c * 1.25) + .5 * band(buzz, 2.4 * c, 3 * c))
claps = at(s, *((q, R.uniform(.3, 1), band(noise(.03), 700, 5000) * np.exp(-T(.03) * 170)) for q in R.uniform(.1, 3.6, 170))); bells = at(s, *((q, R.uniform(.2, .5), bell(R.choice((760, 905, 1010)), .3, ((1, 1), (1.48, .8), (2.5, .3)), 14)) for q in np.arange(.2, 3.3, .17)))
save('HutCheer', room(y / np.abs(y).max() + .5 * claps + .35 * bells, .6, .2), -16)
# cuckoo: the clock's two bellows pipes, a falling third three times, wooden door before and after
def pipe(f, d): t = T(d); return (np.sin(2 * np.pi * f * t) + .16 * np.sin(4 * np.pi * f * t) + .05 * np.sin(6 * np.pi * f * t) + .10 * band(noise(d), f * .8, f * 1.4)) * np.clip(t / .025, 0, 1) * np.clip((d - t) / .05, 0, 1)
clack = band(noise(.05), 500, 2600) * np.exp(-T(.05) * 110); s = 4.0; save('HutCuckoo', room(at(s, (.02, .7, clack), (3.45, .6, clack), *((q + o, g, pipe(f, d)) for q in (.35, 1.35, 2.35) for o, f, d, g in ((0, 784, .20, 1), (.30, 622, .34, .9)))), .3, .12), -20)
# snow globe: a shake, then a small music box
note = lambda f, d=1.1: bell(f, d, ((1, 1), (2.76, .28), (5.4, .10)), 4.5); s = 5.2; save('HutGlobe', room(at(s, (0, .25, band(noise(.35), 2500, 9000) * slow(.35, 26, .2, 1)), *((.35 + .30 * i, .9 - .03 * i, note(f)) for i, f in enumerate((1047, 1319, 1568, 2093, 1760, 1568, 1319, 1568, 1175, 1319, 1047)))), .5, .18), -22)
# chalk on slate: dry grains with a faint squeak, looped; the graph turns it up while somebody draws
s = 2.4; save('HutChalkLoop', loop(band(noise(s), 1400, 7500) * slow(s, 16, .35, 1) * slow(s, 5, .55, 1) + .25 * band(noise(s), 260, 700) * slow(s, 9, .4, 1) + .035 * np.sin(2 * np.pi * np.cumsum(2300 * slow(s, 7, .93, 1.07)) / SR) * slow(s, 6, 0, 1) ** 3), -24)
