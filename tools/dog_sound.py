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
save('HutDog', room(at(1.3, (.02, .10, sniff(.16)), (.22, .08, sniff(.13)), (.42, .55, wuff(.21, 330, 175, .5))), .22, .16), -20)  # waking up
save('HutDogThump', room(at(.4, (.0, .5, thump())), .22, .16), -24)  # one beat of the tail; the dog's graph sets the time
def purr(s):  # a long contented groan through the nose, falling
    t = T(s); u = t / s; f = 128 - 46 * u + 7 * np.sin(2 * np.pi * 1.6 * t); ph = 2 * np.pi * np.cumsum(f * (1 + .05 * band(noise(s), 8, 60))) / SR
    return (band(sum(np.sin(k * ph + k) / k for k in range(1, 18)), 90, 620) + .15 * band(noise(s), 500, 1800)) * np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** .8
save('HutDogPurr', room(at(1.9, (.0, .5, purr(1.5))), .22, .16), -25)
burst = lambda s: band(noise(s), 700, 6500) * np.exp(-T(s) * 16) * np.clip(T(s) / .006, 0, 1)
save('HutDogSneeze', room(at(1.3, (.02, .10, sniff(.18)), (.24, .16, sniff(.20)), (.47, .8, burst(.30)), (.47, .35, wuff(.14, 420, 230, 1.2)), (.92, .07, sniff(.14))), .22, .16), -21)
smack = lambda: band(noise(.09), 500, 3200) * np.sin(np.pi * T(.09) / .09) ** 2 + .6 * np.sin(2 * np.pi * (240 - 900 * T(.09)) * T(.09)) * np.exp(-T(.09) * 45)
save('HutDogChomp', room(at(1.7, (.03, .5, thump()), *[(.10 + .21 * i + R.uniform(-.02, .02), .5 * R.uniform(.7, 1.1), smack()) for i in range(6)], (1.42, .09, sniff(.2))), .22, .16), -21)
s = 3.2; t = T(s); up = np.clip(t / .7, 0, 1); f = 1650 + 700 * up ** .6 + 18 * np.sin(2 * np.pi * 7.5 * t); f = np.where(t > 2.3, f - 900 * (t - 2.3), f); ph = 2 * np.pi * np.cumsum(f) / SR
env = np.clip(t / .5, 0, 1) ** 2 * np.clip((s - t) / .8, 0, 1) ** 1.4
save('HutKettle', room((.7 * np.sin(ph) + .22 * np.sin(1.503 * ph) + .10 * np.sin(2 * ph) + .30 * band(noise(s), 1800, 7000)) * env, .22, .14), -23)
