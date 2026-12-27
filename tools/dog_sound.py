"""The dog by the fire (a sleepy wuff, its tail beating on the boards) and the whistling kettle, made here from tones and noise. python tools/dog_sound.py   (needs numpy, scipy and ffmpeg)"""
from pathlib import Path
src = (Path(__file__).parent / 'make_sounds.py').read_text(encoding='utf-8'); exec(compile(src[:src.index('# loops the ride graph drives')], 'make_sounds.py', 'exec'))
R = np.random.default_rng(12)
def at(total, *parts):
    y = np.zeros(int(total * SR))
    for t, g, x in parts: i = int(t * SR); x = x[:len(y) - i]; y[i:i + len(x)] += g * x
    return y
def wuff(s, hi, lo, rough):  # a buzzing throat behind a mouth that opens and shuts: pitch jumps up and falls
    t = T(s); u = t / s; f = lo + (hi - lo) * np.exp(-((u - .18) / .30) ** 2); ph = 2 * np.pi * np.cumsum(f * (1 + .03 * band(noise(s), 20, 90))) / SR
    throat = sum(np.sin(k * ph + k * .7) / k ** .8 for k in range(1, 26)) + rough * noise(s) * .8
    mouth = 1.0 * band(throat, 380, 720) + .55 * band(throat, 950, 1500) + .18 * band(throat, 2100, 3100) + .5 * band(throat, 110, 330)
    return mouth * np.clip(u / .06, 0, 1) * np.clip((1 - u) / .55, 0, 1) ** 1.6
thump = lambda: np.sin(2 * np.pi * (88 * T(.14) + 50 * (1 - np.exp(-T(.14) * 40)) / 40)) * np.exp(-T(.14) * 34) + .35 * band(noise(.14), 250, 1400) * np.exp(-T(.14) * 70)
sniff = lambda s: band(noise(s), 900, 4200) * np.sin(np.pi * T(s) / s) ** 1.4
tail = [(.95 + .23 * i + R.uniform(-.015, .015), .5 * (1 - i / 14) * R.uniform(.8, 1.1), thump()) for i in range(11)]
save('HutDog', room(at(4.0, (.05, .10, sniff(.16)), (.27, .08, sniff(.13)), (.50, .55, wuff(.21, 330, 175, .5)), (.0, .0, thump()), *tail, (3.2, .10, sniff(.55))), .22, .16), -20)
s = 3.2; t = T(s); up = np.clip(t / .7, 0, 1); f = 1650 + 700 * up ** .6 + 18 * np.sin(2 * np.pi * 7.5 * t); f = np.where(t > 2.3, f - 900 * (t - 2.3), f); ph = 2 * np.pi * np.cumsum(f) / SR
env = np.clip(t / .5, 0, 1) ** 2 * np.clip((s - t) / .8, 0, 1) ** 1.4
save('HutKettle', room((.7 * np.sin(ph) + .22 * np.sin(1.503 * ph) + .10 * np.sin(2 * ph) + .30 * band(noise(s), 1800, 7000)) * env, .22, .14), -23)
