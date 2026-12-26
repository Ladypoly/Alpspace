"""The sounds of the acts, all made here out of sums: for each mountain what the trigger says (Strike) and what then happens (Show). python tools/act_sound.py [map ...] -> Assets/Alpspace/<map>/Act/*.wav, 32 kHz, one channel"""
import os, sys, wave
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 32000; r = np.random.default_rng(7)
T = lambda s: np.arange(int(s * SR)) / SR
def noise(s): return r.normal(size=int(s * SR))
def band(x, lo, hi, order=2):
    if lo and hi: return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x)
    return sosfilt(butter(order, hi or lo, 'low' if hi else 'high', fs=SR, output='sos'), x)
def env(t, *pts): return np.interp(t, [p[0] for p in pts], [p[1] for p in pts])
def put(x, y, at, g=1.):
    i = int(at * SR); n = min(len(y), len(x) - i)
    if n > 0: x[i:i + n] += y[:n] * g
def hall(x, s=2., wet=.3, dark=3500):
    t = T(s); k = band(r.normal(size=len(t)) * np.exp(-t * 5.5 / s), None, dark); k /= np.sqrt((k ** 2).sum()); return x + wet * fftconvolve(x, k)[:len(x)]
def bell(f, s, parts=((1, 1, 1), (2.0, .6, 1.3), (2.41, .5, 1.7), (3.0, .35, 2.2), (4.2, .3, 3.), (5.43, .2, 4.)), decay=1.): t = T(s); return sum(a * np.sin(2 * np.pi * f * p * t + p) * np.exp(-t * d * decay) for p, a, d in parts) * np.minimum(t / .002, 1)
def knock(f, s=.25, d=22): t = T(s); return (np.sin(2 * np.pi * f * t) + .6 * np.sin(2 * np.pi * f * 1.58 * t) + .4 * np.sin(2 * np.pi * f * 2.31 * t)) * np.exp(-t * d) + .35 * noise(s) * np.exp(-t * 140)
def boom(s=2.5, f=62, d=2.4): t = T(s); return np.sin(2 * np.pi * (f * t + f * .35 * (1 - np.exp(-t * 14)))) * np.exp(-t * d) + .5 * band(noise(s), None, 240) * np.exp(-t * d * 1.2) * 3 + .30 * band(noise(s), 800, 5000) * np.exp(-t * 16)
def crack(s=.8): t = T(s); x = np.zeros(len(t)); [put(x, band(noise(.12), 900 + 500 * k, 9000) * np.exp(-T(.12) * (45 + 10 * k)), .0 + .03 * k + r.uniform(0, .03), 1. - .13 * k) for k in range(6)]; return x + .8 * boom(s, 90, 8)[:len(x)]
def brass(notes, s): # (start, end, hertz)
    t = T(s); x = np.zeros(len(t))
    for a, b, f in notes:
        q = T(b - a); vib = 1 + .004 * np.sin(2 * np.pi * 4.8 * q) * np.minimum(q / .5, 1); ph = 2 * np.pi * np.cumsum(f * vib * (1 - .03 * np.exp(-q * 22))) / SR; e = np.minimum(q / .07, 1) * np.minimum((b - a - q) / .16, 1); y = sum(np.sin(ph * k) * e ** (1 + .22 * k) / k ** 1.15 for k in range(1, 15)); put(x, y, a)
    return x
def save(name, what, x, peak=.84):
    x = x - x.mean(); n = int(.25 * SR); x[-n:] *= np.linspace(1, 0, n); x = np.tanh(x / np.abs(x).max() * 1.35) / np.tanh(1.35) * peak; loud = 20 * np.log10(np.sqrt((x ** 2).mean())); g = min(1, 10 ** ((-15.5 - loud) / 20)); x *= g; p = f'{ROOT}/Assets/Alpspace/{name}/Act/{what}.wav'; os.makedirs(os.path.dirname(p), exist_ok=True)
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, what, f'{len(x) / SR:.1f} s, {20 * np.log10(np.sqrt((x ** 2).mean())):.1f} dB')

def village():
    x = brass(((0, .55, 174.6), (.55, 1.05, 261.6), (1.05, 2.6, 349.2)), 4.2); save('Village', 'Strike', hall(x, 3., .55, 2600))
    x = np.zeros(int(10.5 * SR)); t = T(10.5); put(x, crack(1.), .8, 1.3); [put(x, crack(.5), .85 + k * .06 + r.uniform(0, .03), .35) for k in range(11)]; rumble = band(noise(10.5), 28, 190) * 5 + band(noise(10.5), 190, 900) * 1.1; hiss = band(noise(10.5), 1200, 7000) * .55; swell = env(t, (0, 0), (1.4, .05), (2.4, .55), (4., 1), (5.4, .9), (7.5, .28), (10.5, 0)); w = 1 + .35 * band(noise(10.5), None, 7) * 60; x += (rumble * .8 * swell + hiss * swell ** 1.6) * np.clip(w, .5, 1.6)
    for k in range(26): put(x, boom(.8, r.uniform(45, 95), 7), r.uniform(1.8, 5.8), r.uniform(.3, .9))
    save('Village', 'Show', hall(x, 2.6, .30, 2000))
def ember():
    t = T(2.6); x = np.sin(2 * np.pi * np.cumsum(70 + 330 * np.exp(-((t - .10) / .08) ** 2)) / SR) * np.exp(-t * 7) * 1.5 + boom(2.6, 75, 4) * .8
    for k in range(16): q = T(.12); f = r.uniform(180, 700); put(x, np.sin(2 * np.pi * (f * q + 1800 * q * q)) * np.exp(-q * 32) * np.minimum(q / .004, 1), r.uniform(.12, 1.6), r.uniform(.15, .55))
    x += band(noise(2.6), 1500, 7000) * .25 * np.exp(-t * 1.6); save('Ember', 'Strike', hall(x, 1.5, .25))
    n = 11.; t = T(n); x = np.zeros(len(t)); x += band(noise(n), 25, 130) * 5 * env(t, (0, 0), (.5, .2), (1.5, .8), (2.3, 1), (6.4, .7), (9, .1), (11, 0)); put(x, boom(3., 48, 1.7), 1.45, 1.5); put(x, boom(3.4, 42, 1.4), 2.3, 1.9)
    roar = band(noise(n), 160, 1500) * 1.1 * np.clip(1 + 50 * band(noise(n), None, 9), .3, 2.); x += roar * env(t, (0, 0), (2.2, 0), (2.5, 1), (5.6, .85), (7., .1), (8, 0)); hiss = band(noise(n), 2500, 9000) * .30; x += hiss * env(t, (0, 0), (.5, .4), (1.6, .3), (2.4, .8), (6, .6), (9, .12), (11, 0))
    for k in range(80): put(x, band(noise(.05), 1500, 9000) * np.exp(-T(.05) * 90), r.uniform(2.3, 7.5), r.uniform(.2, .8))
    for a, fly in ((2.7, 3.5), (3.3, 3.3), (4., 3.5), (4.7, 3.4), (2.5, 2.6), (3.6, 2.7)): q = T(fly); put(x, band(noise(fly), 300, 1100) * np.sin(np.pi * q / fly) ** 2 * .9, a, .5); put(x, boom(1.2, 58, 5), a + fly, .85)
    save('Ember', 'Show', hall(x, 2.4, .28, 2200))
GLASS = ((1, 1, .8), (2.76, .45, 1.5), (5.40, .28, 2.8), (8.93, .15, 4.5))
def abyss():
    x = np.zeros(int(4 * SR)); [put(x, bell(f, 3.6, GLASS), .05 * k, .8 - .1 * k) for k, f in enumerate((523.3, 784., 1046.5, 1318.5, 1568.))]; t = T(4); x += .35 * np.sin(2 * np.pi * 523.3 * t) * np.sin(2 * np.pi * 5.5 * t) ** 2 * env(t, (0, 0), (.6, .8), (2, .6), (4, 0)); save('Abyss', 'Strike', hall(x, 3.2, .7, 6000))
    n = 9.; t = T(n); x = np.zeros(len(t)); scale = [392., 440., 523.3, 587.3, 659.3, 784., 880., 1046.5, 1174.7, 1318.5, 1568., 1760.]
    for k in range(26): put(x, bell(scale[k * 5 % 12] * (1 if k % 3 else .5), 2.4, GLASS, 1.2), .3 + k * .078, .30) # each crystal has its note
    for f in (196., 293.7, 392., 493.9, 587.3): x += .10 * np.sin(2 * np.pi * f * t + 1.2 * np.sin(2 * np.pi * .9 * t)) * env(t, (0, 0), (1.2, 0), (2.7, 1), (3.6, 1), (3.75, 0), (9, 0))
    put(x, crack(1.), 3.65, 2.0); [put(x, bell(r.uniform(1800, 5200), .5, GLASS, 6), 3.66 + abs(r.normal(0, .25)), r.uniform(.1, .3)) for _ in range(40)]; q = T(1.7); put(x, np.sin(2 * np.pi * np.cumsum(620 * np.exp(-q * 1.1)) / SR) * env(q, (0, 0), (.2, .22), (1.4, .14), (1.7, 0)) + band(noise(1.7), 300, 1500) * env(q, (0, 0), (1.5, .5), (1.7, 0)), 3.7)
    put(x, boom(3., 52, 1.8), 5.25, 1.3); [put(x, bell(r.uniform(1200, 6000), .7, GLASS, 5), 5.25 + r.exponential(.4), r.uniform(.08, .32)) for _ in range(90)]; put(x, band(noise(1.8), 2000, 9000) * np.exp(-T(1.8) * 3.2), 5.25, .8); save('Abyss', 'Show', hall(x, 3.8, .55, 4500))
def city():
    x = np.zeros(int(2.6 * SR)); [put(x, knock(f, .2, 26), a, g) for f, a, g in ((210, 0, 1.2), (330, .05, .8), (150, .28, 1.3))]
    for k in range(13): put(x, bell((1046.5, 1318.5, 1568., 2093.)[k % 4], .5, ((1, 1, 6), (2, .5, 9), (3, .4, 12))), .38 + k * .085, .42)
    save('City', 'Strike', hall(x, 1., .22, 6000)); n = 9.5; t = T(n); x = np.zeros(len(t)); put(x, knock(90, .8, 6), .60, 1.); put(x, boom(1.8, 55, 3.4), 1.80, 1.9); roll = (band(noise(n), 50, 260) * 3 + band(noise(n), 500, 1300) * .5) * (1 + .5 * np.sin(2 * np.pi * np.cumsum(np.interp(t, [1.8, 3.4], [5, 12])) / SR)); x += roll * env(t, (0, 0), (1.8, 0), (1.95, .6), (3.4, 1.1), (3.5, .25), (4.4, 0), (9.5, 0))
    put(x, boom(1.5, 80, 5), 3.45, 1.6); put(x, band(noise(.5), 700, 6000) * np.exp(-T(.5) * 14), 3.45, 1.5); [put(x, knock(r.uniform(420, 980), .35, 15), 3.45 + min(r.exponential(.28), 1.9), r.uniform(.35, 1.1)) for _ in range(44)]
    for a, b, f in ((4.35, 4.52, 392.), (4.52, 4.69, 523.3), (4.69, 4.86, 659.3), (4.86, 5.15, 784.), (5.15, 5.32, 659.3), (5.32, 6.5, 784.)): [put(x, brass(((0, b - a, f * m),), b - a + .05), a, .28) for m in (1, .75, 1.5)]
    [put(x, bell((1568., 2093., 2637., 3136.)[k % 4], .4, ((1, 1, 7), (2, .4, 10))), 5.35 + k * .09, .16) for k in range(20)]; save('City', 'Show', hall(x, 1.8, .26, 4500))
def rails():
    x = np.zeros(int(3.2 * SR)); [put(x, knock(f, .4, 14), a, g) for f, a, g in ((190, 0, 1.4), (420, .04, .9), (140, .32, 1.2))]; [put(x, bell(830., 1.4, decay=2.2), .35 + k * .22, .55) for k in range(8)]; save('Rails', 'Strike', hall(x, 1.4, .25, 5000)); n = 10.; t = T(n); x = np.zeros(len(t))
    def whistle(s): q = T(s); e = np.minimum(q / .09, 1) * np.minimum((s - q) / .20, 1); return (sum(a * np.sin(2 * np.pi * np.cumsum(f * (1 - .06 * np.exp(-q * 14)) * (1 + .003 * np.sin(2 * np.pi * 6 * q))) / SR) for f, a in ((466., 1), (587., .9), (740., .8), (932., .5), (1174., .3), (1480., .22))) + band(noise(s), 900, 5000) * .7) * e
    put(x, whistle(.45), .95, .55); put(x, whistle(1.7), 1.6, .8); near = np.exp(-((t - 3.9) / 1.35) ** 2); beat = np.cumsum(np.interp(t, [0, 2, 6, 9], [9.5, 11, 11, 9])) / SR; chuff = np.clip(np.sin(2 * np.pi * beat), 0, 1) ** 3 * (.65 + .35 * (np.floor(beat) % 4 == 0)); x += band(noise(n), 120, 1700) * 2.4 * chuff * near + band(noise(n), 30, 150) * 4.5 * near ** .7 * (t > 1.3) + band(noise(n), 1800, 7000) * .5 * near
    put(x, boom(2., 60, 3), 2., 1.4); put(x, boom(2., 60, 3), 5.7, .8)
    for k in range(18): put(x, knock(310, .16, 38), 3. + k * .155 + (k % 2) * .05, .55 * np.exp(-((k * .155 - 1.) / 1.2) ** 2)) # over the joints
    put(x, whistle(1.1), 6.2, .22); save('Rails', 'Show', hall(x, 2.4, .32, 3000))
def wave_():
    x = np.zeros(int(5 * SR)); B = ((.5, .6, .35), (1, 1, .55), (1.19, .7, .8), (1.5, .4, 1.), (2, .8, 1.2), (2.74, .4, 2.), (3.76, .3, 3.), (5.1, .2, 4.5)); [put(x, bell(415., 3.8, B), a, g) for a, g in ((0, 1.), (.46, .8), (1.25, .5))]; save('Wave', 'Strike', hall(x, 2.6, .35, 5000)); n = 9.; t = T(n); x = np.zeros(len(t))
    def song(a, s, f0, f1, g): q = T(s); f = f0 + (f1 - f0) * (.5 - .5 * np.cos(np.pi * q / s)) + 9 * np.sin(2 * np.pi * 5 * q); ph = 2 * np.pi * np.cumsum(f) / SR; put(x, sum(np.sin(ph * k) * w for k, w in ((1, 1), (2, .5), (3, .28), (4, .12))) * np.sin(np.pi * q / s) ** .7, a, g)
    song(.15, 1.1, 110, 190, .5); song(1.9, 1.7, 240, 470, .55); song(3.3, 1.1, 430, 170, .45); song(6.2, 2.2, 150, 260, .22)
    for a, g, d in ((.95, 1.2, 1.5), (4.40, 1.9, 1.0)): s = 4.; q = T(s); put(x, boom(2.4, 50, 2.4), a, 1.2 * g); put(x, (band(noise(s), 250, 2600) * 1.5 + band(noise(s), 2600, 9000) * .8) * np.minimum(q / .05, 1) * np.exp(-q * d), a, .55 * g); put(x, crack(.8), a, .9 * g)
    x += band(noise(n), 1500, 6500) * .30 * env(t, (0, 0), (1.3, .4), (2.6, .8), (4.2, .5), (5.5, .5), (8, .05), (9, 0)); [put(x, bell(r.uniform(1500, 4200), .3, GLASS, 9), 5.2 + r.exponential(.7), r.uniform(.08, .2)) for _ in range(34)]; save('Wave', 'Show', hall(x, 2.8, .4, 3200))
ALL = dict(Village=village, Ember=ember, Abyss=abyss, City=city, Rails=rails, Wave=wave_)
for k in sys.argv[1:] or ALL: ALL[k]()
