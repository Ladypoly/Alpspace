"""Sounds of the snowballs and of what is picked up, made here from noise and tones. python tools/snow_sound.py   (needs numpy, scipy and ffmpeg)"""
from pathlib import Path
src = (Path(__file__).parent / 'make_sounds.py').read_text(encoding='utf-8'); exec(compile(src[:src.index('# loops the ride graph drives')], 'make_sounds.py', 'exec'))
R = np.random.default_rng(31)
def at(total, *parts):
    y = np.zeros(int(total * SR))
    for t, g, x in parts: i = int(t * SR); x = x[:len(y) - i]; y[i:i + len(x)] += g * x
    return y
hump = lambda s, a: np.sin(np.pi * np.clip(T(s) / s, 0, 1) ** a) ** 1.5
save('SnowThrow', .8 * band(noise(.34), 350, 1500) * hump(.34, .6) + .35 * band(noise(.34), 1500, 5000) * hump(.34, .8), -21)
grit = at(.6, *((t, R.uniform(.15, .5), band(noise(.012), 1200, 7000) * np.exp(-T(.012) * 420)) for t in R.exponential(.09, 46) if t < .5))
save('SnowSplat', at(.6, (0, 1, band(noise(.22), 90, 700) * np.exp(-T(.22) * 26)), (.004, .8, band(noise(.30), 900, 6500) * np.exp(-T(.30) * 17)), (0, .8, np.sin(2 * np.pi * (95 * T(.16) + 60 * (1 - np.exp(-T(.16) * 30)) / 30)) * np.exp(-T(.16) * 24)), (.02, .9, grit)), -17)
chime = lambda f, d=.8: bell(f, d, ((1, 1), (2.0, .35), (3.01, .15)), 7)
save('SnowPick', room(at(1.0, (0, .8, chime(784)), (.06, .9, chime(1175)), (.12, 1, chime(1568, .85)), (0, .25, band(noise(.2), 3000, 9000) * np.exp(-T(.2) * 22))), .3, .15), -19)
save('SnowShield', room(at(1.0, (0, 1, bell(610, .9, ((1, 1), (2.76, .5), (5.4, .3), (8.9, .15)), 6)), (0, .6, band(noise(.4), 2500, 9500) * np.exp(-T(.4) * 11)), *((R.exponential(.12), R.uniform(.1, .3), bell(R.uniform(1800, 5200), .3, ((1, 1), (2.76, .4)), 14)) for _ in range(9))), .3, .2), -18)
save('SnowCan', at(1.1, *((t, g, bell(f, .4, ((1, 1), (1.51, .8), (2.27, .6), (3.4, .5), (4.9, .3)), 20) + .4 * band(noise(.4), 1500, 8000) * np.exp(-T(.4) * 90)) for t, g, f in ((0, 1, 940), (.36, .45, 1010), (.55, .3, 890), (.67, .2, 960), (.75, .12, 930)))), -20)
# into the lake: a slap, the wall of water going up, and what comes down again
R = np.random.default_rng(77)
rain = at(1.7, *((.22 + t, R.uniform(.05, .34) * np.exp(-t * 1.6), band(noise(.03), 900, 6500) * np.exp(-T(.03) * 160)) for t in np.sort(R.uniform(0, 1.35, 190))))
save('Splash', room(at(1.9, (0, 1.0, band(noise(.16), 70, 620) * np.exp(-T(.16) * 24)), (0, .9, np.sin(2 * np.pi * (62 * T(.3) + 70 * (1 - np.exp(-T(.3) * 22)) / 22)) * np.exp(-T(.3) * 13)), (.015, 1.0, band(noise(1.0), 380, 5200) * hump(1.0, .42) * np.exp(-T(1.0) * 1.5)), (0, .75, rain)), .25, .12), -17)
