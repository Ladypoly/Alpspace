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
GLASS = ((1, 1, .8), (2.76, .45, 1.5), (5.40, .28, 2.8), (8.93, .15, 4.5))
def thud(s=1.1, f=70): x = boom(s, f, 5.5); put(x, crack(.4), 0, .5); return x # what every hit has: weight and an edge
def pin(): x = thud(1., 85) * .8; [put(x, knock(r.uniform(380, 900), .3, 16), abs(r.normal(0, .05)) + .06 * k, .6) for k in range(5)]; return x
def stone(): x = thud(1.2, 58); [put(x, knock(r.uniform(90, 260), .25, 22), .05 + r.exponential(.22), r.uniform(.3, .7)) for _ in range(7)]; return x
def shards(): x = thud(1.4, 78) * .9; put(x, band(noise(1.2), 2200, 9500) * np.exp(-T(1.2) * 5), 0, .7); [put(x, bell(r.uniform(1400, 5200), .5, GLASS, 6), r.exponential(.2), r.uniform(.08, .25)) for _ in range(12)]; return x
def rocketed(): x = thud(1.4, 62) * 1.2; [put(x, band(noise(.03), 2500, 11000) * np.exp(-T(.03) * 160), .1 + r.exponential(.3), r.uniform(.3, .9)) for _ in range(16)]; return x
def frost(): s = 1.7; q = T(s); x = thud(s, 64); x += (band(noise(s), 500, 3600) * 1.1 + band(noise(s), 3600, 11000) * .7) * np.minimum(q / .03, 1) * np.exp(-q * 2.2) * .8; [put(x, bell(f, 1.1, GLASS, 2.5), .02 * k, .16) for k, f in enumerate((587.3, 880., 1174.7))]; return x
FALLS = dict(City=(pin, 9), Rails=(stone, 1), Wave=(shards, 1), Abyss=(shards, 1), Fair=(rocketed, 1), Dragon=(frost, 1), Moon=(shards, 1)) # what the things of a big show sound like where they strike
def struck_(name, x, much=.8): # every one of them is heard, coming and landing, at the second the page counts it
    i = 0; import json; a = json.load(open(f'{ROOT}/Assets/Alpspace/{name}/acts.json'))['acts'][i]; at = {}; long = np.zeros(int((a['seconds'] + .3) * SR)); m = min(len(x), len(long)); long[:m] = x[:m]; loud = np.abs(x).max()
    for h in a['hits']:
        if len(h['p']) == 2 and h['p'][0] == h['p'][1]: k = tuple(np.round(h['p'][0], 0)); at[k] = min(at.get(k, 99), h['from'])
    last = -9
    for s in sorted(at.values()):
        if s - last < .09: continue
        last = s; y = FALLS[name][0](); put(long, whizz(min(1.2, s)), max(s - 1.2, 0), loud * .28 * much); put(long, y / np.abs(y).max(), s, loud * .62 * much)
    return long
def save(name, what, x, peak=.84):
    if what == 'Show' and name in FALLS: x = struck_(name, x)
    x = x - x.mean(); n = int(.25 * SR); x[-n:] *= np.linspace(1, 0, n); x = np.tanh(x / np.abs(x).max() * 1.35) / np.tanh(1.35) * peak; loud = 20 * np.log10(np.sqrt((x ** 2).mean())); g = min(1, 10 ** ((-15.5 - loud) / 20)); x *= g; p = f'{ROOT}/Assets/Alpspace/{name}/Act/{what}.wav'; os.makedirs(os.path.dirname(p), exist_ok=True)
    with wave.open(p, 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, what, f'{len(x) / SR:.1f} s, {20 * np.log10(np.sqrt((x ** 2).mean())):.1f} dB')

def strikes(name, i): # when the things of act i strike, out of what the page is told (tools/act_json.py first)
    import json; h = json.load(open(f'{ROOT}/Assets/Alpspace/{name}/acts.json'))['acts'][i]['hits']; return sorted(q['from'] for q in h if len(q['p']) == 2 and q['every'] < .32) or sorted(q['from'] for q in h)
def whizz(fly, lo=300, hi=1100): q = T(fly); f = np.linspace(1.6, .7, len(q)); return band(noise(fly), lo, hi) * (q / fly) ** 1.6 * f * .9 # comes nearer until it is there
def village():
    x = brass(((0, .55, 174.6), (.55, 1.05, 261.6), (1.05, 2.6, 349.2)), 4.2); save('Village', 'Strike', hall(x, 3., .55, 2600))
    n = 11.; x = np.zeros(int(n * SR)); t = T(n); put(x, crack(1.), .10, 1.5); put(x, boom(2.5, 55, 2.2), .12, 1.4); [put(x, crack(.5), .3 + k * .11 + r.uniform(0, .04), .45) for k in range(14)]; rumble = band(noise(n), 28, 190) * 5 + band(noise(n), 190, 900) * 1.1; hiss = band(noise(n), 1200, 7000) * .55; swell = env(t, (0, 0), (.5, .1), (1.4, .6), (2.8, 1), (5.4, .95), (7.5, .35), (11, 0)); w = 1 + .35 * band(noise(n), None, 7) * 60; x += (rumble * .8 * swell + hiss * swell ** 1.6) * np.clip(w, .5, 1.6)
    for k in range(30): put(x, boom(.8, r.uniform(45, 95), 7), r.uniform(1., 6.4), r.uniform(.3, .9))
    save('Village', 'Show', hall(x, 2.6, .30, 2000))
    x = np.zeros(int(2.6 * SR)); put(x, knock(240, .3, 16), 0, 1.); put(x, knock(150, .4, 12), .09, 1.2); [put(x, bell(f, 1.2, ((1, 1, 1), (1.48, .8, 1.4), (2.1, .5, 2.), (3.3, .4, 3.)), 3.2), .12 + .23 * k, g) for k, (f, g) in enumerate(((520, .8), (520, .7), (520, .55), (520, .4), (520, .3)))]; save('Village', 'StrikeB', hall(x, 1.4, .25, 5000))
    n = 11.; t = T(n); x = np.zeros(len(t)); OFF = (.08, .30, .52, 1.05, 1.7, 2.4, 3.1, 3.9) # as tools/act_village.py lets them go
    for k, a in enumerate(OFF):
        put(x, knock(190 - 6 * k, .3, 15), a, .9); q = a + .85
        while q < 9.6: put(x, boom(.55, r.uniform(70, 105), 10), q, .95 * np.exp(-(q - a) * .16)); put(x, knock(r.uniform(150, 230), .2, 24), q, .35 * np.exp(-(q - a) * .16)); q += r.uniform(.75, 1.25)
        put(x, crack(.5), 9.6 + .12 * k if k > 2 else 6.8 + .3 * k, .35)
    roll = band(noise(n), 60, 420) * 2.2 * np.clip(1 + 40 * band(noise(n), None, 11), .3, 1.9); x += roll * env(t, (0, 0), (.9, .15), (2., .55), (5., .4), (9.5, .12), (11, 0)) + band(noise(n), 1500, 6000) * .12 * env(t, (0, 0), (1., .5), (6, .3), (11, 0)); [put(x, bell(r.uniform(480, 760), .8, ((1, 1, 1), (1.48, .8, 1.4), (2.1, .5, 2.)), 4.), r.uniform(1.5, 8), .07) for _ in range(16)]
    save('Village', 'ShowB', hall(x, 1.8, .22, 3000))
def ember():
    t = T(2.6); x = np.sin(2 * np.pi * np.cumsum(70 + 330 * np.exp(-((t - .10) / .08) ** 2)) / SR) * np.exp(-t * 7) * 1.5 + boom(2.6, 75, 4) * .8
    for k in range(16): q = T(.12); f = r.uniform(180, 700); put(x, np.sin(2 * np.pi * (f * q + 1800 * q * q)) * np.exp(-q * 32) * np.minimum(q / .004, 1), r.uniform(.12, 1.6), r.uniform(.15, .55))
    x += band(noise(2.6), 1500, 7000) * .25 * np.exp(-t * 1.6); save('Ember', 'Strike', hall(x, 1.5, .25))
    n = 13.; t = T(n); x = np.zeros(len(t)); x += band(noise(n), 25, 130) * 5 * env(t, (0, .2), (.4, .9), (1.2, 1), (6.4, .7), (11, .2), (13, 0)); put(x, boom(3., 48, 1.7), .38, 1.6); put(x, boom(3.4, 42, 1.4), 1.2, 1.9)
    roar = band(noise(n), 160, 1500) * 1.1 * np.clip(1 + 50 * band(noise(n), None, 9), .3, 2.); x += roar * env(t, (0, 0), (1.1, 0), (1.4, 1), (4.6, .7), (9., .25), (12, 0)); hiss = band(noise(n), 2500, 9000) * .30; x += hiss * env(t, (0, .3), (.5, .5), (1.3, .8), (6, .5), (11, .12), (13, 0))
    for k in range(80): put(x, band(noise(.05), 1500, 9000) * np.exp(-T(.05) * 90), r.uniform(1.2, 9), r.uniform(.2, .8))
    for a in strikes('Ember', 0): put(x, whizz(1.6), a - 1.6, .8); put(x, boom(1.3, 58, 4.5), a, 1.2); put(x, crack(.5), a, .5)
    save('Ember', 'Show', hall(x, 2.4, .28, 2200))
    GONG = ((1, 1, 1.), (1.41, .8, 1.3), (1.93, .7, 1.1), (2.37, .6, 1.8), (2.94, .5, 1.6), (3.61, .4, 2.4), (4.4, .3, 3.)); t = T(4.5); x = bell(98., 4.5, GONG, .75) + .5 * bell(99.3, 4.5, GONG, .7); x += band(noise(4.5), 700, 4200) * .30 * np.minimum(t / .25, 1) * np.exp(-t * 1.5); put(x, boom(1., 60, 6), 0, 1.); save('Ember', 'StrikeB', hall(x, 2.4, .35, 4000))
    x = np.zeros(int(n * SR)); t = T(n); x += band(noise(n), 25, 110) * 4 * env(t, (0, .3), (1., .7), (10, .5), (13, 0))
    for a in strikes('Ember', 1): put(x, band(noise(1.2), 90, 500) * np.linspace(0, 1, int(1.2 * SR)) ** 2 * .8, a - 1.2, .8); s_ = 1.6; q = T(s_); put(x, boom(1., 70, 6), a, 1.); put(x, (band(noise(s_), 250, 2400) * 1.2 + band(noise(s_), 2400, 9000) * .5) * np.minimum(q / .03, 1) * np.exp(-np.maximum(q - 1., 0) * 9) * np.exp(-q * .9), a, .75)
    save('Ember', 'ShowB', hall(x, 2., .25, 2600))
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
# --- the second acts ---
def bounds(x, offs, end, hit, first=.85, g=.9): # things that leave at offs and bound down the run
    for a in offs:
        q = a + first
        while q < end: put(x, hit(), q, g * np.exp(-(q - a) * .16)); q += r.uniform(.75, 1.25)
def city2():
    x = np.zeros(int(2.8 * SR)); put(x, knock(120, .5, 9), 0, 1.4); put(x, knock(310, .3, 18), .05, .9)
    for a, s in ((.30, .45), (.85, 1.1)): q = T(s); put(x, sum(np.tanh(3 * np.sin(2 * np.pi * f * q)) for f in (311.1, 392., 466.2)) * np.minimum(q / .02, 1) * np.minimum((s - q) / .06, 1), a, .22) # its horn
    save('City', 'StrikeB', hall(x, 1.5, .3, 4000)); n = 12.3; x = np.zeros(int(n * SR)); t = T(n); GO, TURN = .25, 4.4; SNAP = GO + TURN * 1.75
    speed = np.abs(np.sin(2 * np.pi * np.maximum(t - GO, 0) / TURN)) * (t > GO) * (t < SNAP + .1); x += (band(noise(n), 60, 340) * 2.6 + band(noise(n), 340, 1500) * .7) * speed ** 2.2 # it goes by
    for k in range(4): a = GO + TURN * (.25 + .5 * k); put(x, boom(1.5, 46, 3.2), a - .05, 1.3); [put(x, knock(r.uniform(700, 1500), .1, 60), a + .55 + .05 * m, .16) for m in range(9)] # and the chain
    for a in (1.48, 3.72): put(x, thud(1.1, 95), a, 1.2); put(x, band(noise(1.4), 700, 5000) * np.exp(-T(1.4) * 4), a, .9); [put(x, boom(.5, r.uniform(80, 130), 10), a + 1.5 + .06 * m, .5) for m in range(4)]
    put(x, crack(.7), SNAP, 1.5); put(x, bell(196., 2., ((1, 1, 2), (1.48, .8, 2.4), (2.7, .6, 3.), (4.1, .5, 4.))), SNAP, .8); [put(x, boom(1.2, 50, 5), SNAP + a, g) for a, g in ((.7, 1.6), (1.3, 1.1), (1.8, .8))]; x += (band(noise(n), 45, 300) * 2.8) * env(t, (0, 0), (SNAP + .6, 0), (SNAP + .8, .9), (11.3, .7), (11.5, 0), (n, 0)); put(x, boom(1.2, 60, 4), 11.1, 1.2); save('City', 'ShowB', hall(x, 1.9, .28, 3200))
def rails2():
    x = np.zeros(int(2.2 * SR)); [put(x, knock(f, .35, 15), a, g) for f, a, g in ((260, 0, 1.4), (240, .09, 1.2), (130, .28, 1.1), (110, .42, 1.))]; q = T(1.4); put(x, band(noise(1.4), 200, 900) * (np.sin(2 * np.pi * np.cumsum(np.interp(q, [0, 1.4], [16, 60])) / SR) > .6) * env(q, (0, .5), (1.2, 1), (1.4, 0)), .2, 1.); save('Rails', 'StrikeB', hall(x, 1.2, .25, 4000))
    n = 11.7; x = np.zeros(int(n * SR)); t = T(n); log = lambda: boom(.6, r.uniform(58, 88), 8) + np.r_[knock(r.uniform(115, 190), .3, 13), np.zeros(int(.6 * SR) - int(.3 * SR))] * .9; bounds(x, (.10, .32, .55, 1.0, 1.6, 2.3, 3.0, 3.8), 9.9, log); x += band(noise(n), 40, 300) * 2.4 * np.clip(1 + 40 * band(noise(n), None, 10), .3, 1.9) * env(t, (0, .4), (1., .8), (5, .5), (9.8, .15), (n, 0))
    for k in range(8): put(x, crack(.6), 9.95 + .1 * k, .4); [put(x, knock(r.uniform(300, 700), .2, 22), 10. + .1 * k + r.uniform(0, .2), .25) for _ in range(3)]
    save('Rails', 'ShowB', hall(x, 1.8, .25, 3000))
def growl(s, f0, f1, wob=9.): q = T(s); f = f0 + (f1 - f0) * np.sin(np.pi * q / s); ph = 2 * np.pi * np.cumsum(f * (1 + .03 * np.sin(2 * np.pi * 3.1 * q))) / SR; return (sum(np.sin(ph * k + .6 * np.sin(ph * .5)) / k ** .8 for k in range(1, 9)) * (1 + .5 * np.sin(2 * np.pi * wob * q)) + band(noise(s), 200, 1800) * .9) * np.sin(np.pi * q / s) ** .6
def wave2():
    x = np.zeros(int(3. * SR)); q = T(1.1); put(x, band(noise(1.1), 300, 1300) * (np.sin(2 * np.pi * np.cumsum(np.interp(q, [0, 1.1], [30, 90])) / SR) > .5) * np.sin(np.pi * q / 1.1), 0, 1.1); put(x, knock(105, .6, 9), 1.0, 1.6); [put(x, bell(f, 1.6, decay=1.6), 1.05 + .07 * k, .22) for k, f in enumerate((784., 988., 1175., 1568.))]; put(x, growl(1.7, 48, 70), 1.2, .5); save('Wave', 'StrikeB', hall(x, 2.2, .35, 4200))
    n = 12.2; x = np.zeros(int(n * SR)); t = T(n); put(x, growl(2.4, 42, 78), .2, .8); put(x, growl(2.2, 55, 90), 5.3, .5); put(x, growl(2.4, 70, 40), 9.6, .55); x += band(noise(n), 200, 1600) * .5 * env(t, (0, 0), (.8, .8), (8.5, .5), (n, 0))
    for a in strikes('Wave', 1)[::1]:
        if a > getattr(wave2, 'last', -9) + .25: wave2.last = a; put(x, band(noise(.7), 150, 900) * np.linspace(0, 1, int(.7 * SR)) ** 2, a - .7, .9); put(x, boom(1.4, 56, 4.5), a, 1.5); put(x, band(noise(1.3), 500, 6000) * np.exp(-T(1.3) * 5) * np.minimum(T(1.3) / .01, 1), a, 1.1)
    save('Wave', 'ShowB', hall(x, 2.6, .35, 3000))
def abyss2():
    x = np.zeros(int(3.4 * SR)); [put(x, bell(f, 3., GLASS), .06 * k, .8 - .1 * k) for k, f in enumerate((392., 370., 554.4, 523.3))]; put(x, crack(.6), .25, .8); save('Abyss', 'StrikeB', hall(x, 3., .6, 5200))
    n = 11.7; x = np.zeros(int(n * SR)); t = T(n); x += band(noise(n), 28, 120) * 4 * env(t, (0, .3), (2, .8), (9, .6), (n, 0)); last = -9
    for k in range(30): put(x, bell((196., 220., 261.6, 293.7, 392.)[k % 5] * (2 if k % 3 else 4), 1.2, GLASS, 2.), .4 + k * .27, .13)
    for a in strikes('Abyss', 1):
        if a > last + .3: last = a; q = T(.9); put(x, np.sin(2 * np.pi * np.cumsum(220 * (4 ** (q / .9))) / SR) * (q / .9) ** 2, a - .9, .22); y = shards(); put(x, y, a, .9); put(x, y[::-1], a + 1.1, .10)
    save('Abyss', 'ShowB', hall(x, 3.4, .5, 4500))
def abyss3(): # the last tower of the icefall: the wedge springs, it groans over, and the ground takes it
    x = np.zeros(int(3. * SR)); put(x, crack(.7), 0, 1.5); [put(x, bell(f, 2., GLASS, 1.6), .03 * k, .35) for k, f in enumerate((1318.5, 1760., 987.8))]; put(x, knock(140, .5, 9), .30, 1.1); put(x, growl(1.6, 38, 52, 4.), .4, .5); save('Abyss', 'StrikeC', hall(x, 2., .28, 4500))
    n = 11.3; x = np.zeros(int(n * SR)); t = T(n); put(x, growl(2.7, 30, 64, 6.), .35, 1.1); [put(x, crack(.4), a, .4) for a in (.5, .9, 1.35, 1.6, 2.1)]; q = T(1.75); put(x, band(noise(1.75), 90, 700) * (q / 1.75) ** 2.4 * 1.6, 1.35, 1.)
    put(x, boom(3.4, 40, 1.5), 3.1, 2.4); put(x, crack(1.), 3.1, 1.6); x += (band(noise(n), 40, 300) * 3. + band(noise(n), 300, 2400) * .7) * env(t, (0, 0), (3.08, 0), (3.16, 1.), (4.6, .45), (8, .10), (n, 0)); last = 3.6
    for a in strikes('Abyss', 2):
        if a > last + .2: last = a; put(x, boom(1., 62, 5), a, 1.1); put(x, crack(.5), a, .7)
    save('Abyss', 'ShowC', hall(x, 2.2, .25, 3000))
def abyss4(): # the frozen fall: a run up the icicles, then blades that ring as they fall, and water that comes and stops again
    x = np.zeros(int(3.6 * SR)); [put(x, bell(f, 2.6, GLASS), .055 * k, .7 - .04 * k) for k, f in enumerate((587.3, 659.3, 784., 880., 1046.5, 1174.7, 1318.5, 1568., 1760., 2093.))]; save('Abyss', 'StrikeD', hall(x, 3.4, .65, 6000))
    n = 11.9; x = np.zeros(int(n * SR)); t = T(n); water = env(t, (0, 0), (2.4, 0), (3.6, .8), (8.2, .8), (9.3, 0), (n, 0)); x += (band(noise(n), 200, 2600) * 1.3 + band(noise(n), 2600, 9000) * .5 + band(noise(n), 30, 160) * 2.2) * water * np.clip(1 + 14 * band(noise(n), None, 7), .5, 1.5); last = -9
    for k, a in enumerate(strikes('Abyss', 3)):
        if a > last + .2: last = a; put(x, bell((392., 440., 523.3, 587.3, 659.3)[k % 5] / 2, 2.2, GLASS, 1.4), a - .55, .35); put(x, shards(), a, .8); put(x, boom(1., 66, 5), a, .8)
    [put(x, bell(f, 3., GLASS, 1.1), 9.25 + .04 * k, .3) for k, f in enumerate((1174.7, 880., 587.3))]; put(x, crack(.6), 9.25, .6); save('Abyss', 'ShowD', hall(x, 4., .5, 4200))
def trumpet(s, f): q = T(s); w = f * (1 + .55 * np.sin(np.pi * np.minimum(q / s * 1.25, 1)) + .02 * np.sin(2 * np.pi * 27 * q)); ph = 2 * np.pi * np.cumsum(w) / SR; return np.tanh(1.6 * sum(np.sin(ph * k) / k ** .55 for k in range(1, 12))) * np.minimum(q / .10, 1) * np.minimum((s - q) / .35, 1) + band(noise(s), 500, 3500) * .5 * np.sin(np.pi * q / s)
def abyss5(): # the giant wakes: the frost bursts, it breathes and calls, and hooves of ice go down the hall
    x = np.zeros(int(3.4 * SR)); [put(x, bell(f, 2.4, ((1, 1, 1.4), (2, .4, 2.4), (3, .2, 4))), .16 * k, .5) for k, f in enumerate((392., 493.9, 587.3, 784.))]; put(x, growl(2.2, 26, 40, 2.), .7, .8); save('Abyss', 'StrikeE', hall(x, 3., .5, 4500))
    n = 11.5; x = np.zeros(int(n * SR)); t = T(n); put(x, crack(1.), .7, 1.9); put(x, shards(), .72, 1.1); put(x, trumpet(1.9, 190.), 1.0, .55); put(x, trumpet(1.3, 240.), 4.1, .28); put(x, trumpet(2.2, 165.), 8.3, .22)
    for t0, g in ((1.0, 1.), (1.7, .7), (2.5, .8), (3.6, .6), (4.7, .9)):
        a = t0 + .9
        while a < 10.4: put(x, boom(.6, r.uniform(48, 66), 8), a, 1.0 * g * np.exp(-(a - t0) * .10)); put(x, knock(r.uniform(260, 420), .2, 24), a, .30 * g * np.exp(-(a - t0) * .12)); a += .143 * r.uniform(.9, 1.1) * (1 if r.uniform() < .8 else 1.7)
    x += band(noise(n), 35, 240) * 2.2 * env(t, (0, 0), (1.6, .2), (3.5, .9), (7, .7), (n, 0)); save('Abyss', 'ShowE', hall(x, 3.2, .4, 3000))
def rails3(): # the bell of the avalanche men, then the snow slides off the gallery, bay after bay
    B = ((.5, .5, .4), (1, 1, .6), (1.19, .7, .9), (1.5, .4, 1.1), (2, .7, 1.4), (2.74, .35, 2.2), (4.1, .2, 3.6)); x = np.zeros(int(3.6 * SR)); [put(x, bell(523.3, 2.4, B, 1.3), .02 + .51 * k, 1. - .11 * k) for k in range(6)]; save('Rails', 'StrikeC', hall(x, 2., .3, 5000))
    n = 11.7; x = np.zeros(int(n * SR)); t = T(n); x += (band(noise(n), 60, 420) * 2.6 + band(noise(n), 420, 2600) * .9 + band(noise(n), 2600, 8000) * .3) * env(t, (0, 0), (.5, .1), (1.6, .8), (3.7, 1.), (7.8, .7), (10., .12), (n, 0)) * np.clip(1 + 22 * band(noise(n), None, 6), .5, 1.6)
    [put(x, bell(523.3, 1.6, B, 1.8), .51 * k, .16 * np.exp(-k * .16)) for k in range(6, 16)]
    for a in strikes('Rails', 2): put(x, boom(1.1, 58, 5), a, 1.3); q = T(1.2); put(x, band(noise(1.2), 300, 3200) * np.exp(-q * 4) * np.minimum(q / .03, 1), a, .8)
    save('Rails', 'ShowC', hall(x, 2.2, .3, 2600))
def rails4(): # points thrown, then a hand car: joints under it, the pump, a hop, and snow
    x = np.zeros(int(2. * SR)); [put(x, knock(f, .35, 15), a, g) for f, a, g in ((210, 0, 1.4), (430, .05, .9), (150, .30, 1.3), (620, .34, .6))]; put(x, bell(1180., .9, decay=3.), .36, .4); save('Rails', 'StrikeD', hall(x, 1.1, .22, 4500))
    n = 16.7; x = np.zeros(int(n * SR)); t = T(n); on = env(t, (0, 0), (.3, .1), (1.2, .9), (7.5, 1.), (7.6, .05), (7.95, .05), (8.05, 1.), (11.6, .9), (11.7, .05), (n, 0)); x += (band(noise(n), 90, 700) * 1.1 + band(noise(n), 1500, 5000) * .22) * on; a, k = .8, 0
    while a < 11.6:
        if on[int(a * SR)] > .3: put(x, knock(270, .16, 34), a, .75); put(x, knock(255, .16, 34), a + .07, .6)
        if k % 3 == 0 and on[int(a * SR)] > .3: put(x, knock(690, .14, 30), a + .15, .3) # the pump
        a += .235; k += 1
    put(x, boom(1.2, 66, 5), 8.0, 1.5); put(x, crack(.5), 8.0, .8); q = T(2.6); put(x, boom(1.2, 60, 5), 12.1, 1.); put(x, band(noise(2.6), 250, 3000) * np.exp(-q * 1.5) * np.minimum(q / .04, 1), 12.1, 1.1); save('Rails', 'ShowD', hall(x, 1.6, .25, 3200))
def rails5(): # the shift whistle, and engine after engine blows off its steam
    def toot(s, f): q = T(s); e = np.minimum(q / .10, 1) * np.minimum((s - q) / .25, 1); return (sum(a * np.sin(2 * np.pi * np.cumsum(f * m * (1 - .07 * np.exp(-q * 12))) / SR) for m, a in ((1, 1), (1.26, .8), (1.5, .7), (2, .35))) + band(noise(s), 1200, 6000) * .8) * e
    x = np.zeros(int(3.2 * SR)); put(x, toot(1.6, 392.), .05, .9); put(x, toot(.5, 392.), 1.85, .8); save('Rails', 'StrikeE', hall(x, 2.2, .35, 4500))
    n = 12.7; x = np.zeros(int(n * SR)); t = T(n); hiss = lambda s: (band(noise(s), 900, 9000) + band(noise(s), 150, 600) * .7) * np.minimum(T(s) / .05, 1) * np.exp(-T(s) * 2.6)
    for k, a in enumerate((.8, 2.6, 6.9, 7.4, 7.9)): put(x, hiss(1.6), a, .8); put(x, toot(.55, (587.3, 523.3, 493.9, 440., 659.3)[k]), a + .25, .30)
    for a in strikes('Rails', 4): put(x, hiss(1.1), a, 1.1); put(x, knock(180, .3, 16), a, .5)
    for k in range(20): put(x, band(noise(.22), 100, 1400) * np.sin(np.pi * T(.22) / .22) ** 2, 7. + k * .24 * (1 - .012 * k), 1.3 * np.exp(-k * .05))
    save('Rails', 'ShowE', hall(x, 2.4, .35, 3200))
ALL = dict(Village=village, Ember=ember, Abyss=abyss, City=city, Rails=rails, Wave=wave_, City2=city2, Rails2=rails2, Rails3=rails3, Rails4=rails4, Rails5=rails5, Wave2=wave2, Abyss2=abyss2, Abyss3=abyss3, Abyss4=abyss4, Abyss5=abyss5)
for k in sys.argv[1:] or ALL: ALL[k]()
