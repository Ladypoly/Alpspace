"""Every sound of the slope, made from noise and tones here, so nothing needs a licence. Levels follow the kit's targets."""
import subprocess, sys, re
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "Assets/Alpspace/Audio"
OUT.mkdir(parents=True, exist_ok=True)
SR = 48000
R = np.random.default_rng(7)
T = lambda s: np.arange(int(s * SR)) / SR
noise = lambda s: R.normal(0, 1, int(s * SR))


def band(x, lo, hi, order=2):
    if lo <= 0:
        return signal.sosfilt(signal.butter(order, hi, "low", fs=SR, output="sos"), x)
    if hi >= SR / 2:
        return signal.sosfilt(signal.butter(order, lo, "high", fs=SR, output="sos"), x)
    return signal.sosfilt(signal.butter(order, [lo, hi], "band", fs=SR, output="sos"), x)


def loop(x, fade=.5):
    """Folds the tail over the head so the join cannot be heard."""
    n = int(fade * SR)
    a = np.sqrt(np.linspace(0, 1, n))
    y = x[:-n].copy()
    y[:n] = y[:n] * a + x[-n:] * a[::-1]
    return y


def slow(s, rate, lo, hi):
    n = int(s * rate) + 4
    q = R.random(n)
    x = np.linspace(0, n - 1, int(s * SR))
    i = x.astype(int).clip(0, n - 2)
    f = x - i
    f = f * f * (3 - 2 * f)
    return lo + (hi - lo) * (q[i] * (1 - f) + q[i + 1] * f)


def bell(f, s, parts, decay):
    t = T(s)
    return sum(a * np.sin(2 * np.pi * f * m * t + p) * np.exp(-t * decay * m ** .6) for p, (m, a) in enumerate(parts))


def room(x, s=.5, wet=.25, lo=300, hi=6000):
    ir = band(noise(s), lo, hi) * np.exp(-T(s) * 7 / s)
    ir /= np.sqrt((ir ** 2).sum())
    y = np.concatenate([x, np.zeros(len(ir) - 1)])
    return y + wet * signal.fftconvolve(x, ir)


def save(name, x, lufs=None, peak=-1.0):
    x = np.asarray(x, float)
    x = x - x.mean(0)
    x = x / np.abs(x).max() * .5
    p = OUT / f"{name}.wav"
    wavfile.write(p, SR, (x * 32767).astype(np.int16))
    q = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(p), "-af", "loudnorm=print_format=summary", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"Input Integrated:\s+(-?[\d.]+|-inf)", q)
    got = float(m.group(1)) if m and "inf" not in m.group(1) else -20.0
    top = 20 * np.log10(np.abs(x).max())
    gain = min(peak - top, (lufs if lufs is not None else -16) - got)
    x = x * 10 ** (gain / 20)
    wavfile.write(p, SR, (x * 32767).astype(np.int16))
    print(f"{name:12} {len(x) / SR:5.2f}s peak {top + gain:6.1f} dB loudness {got + gain:6.1f}")


# loops the ride graph drives by speed
s = 6.5
w = band(noise(s), 120, 900) * slow(s, 2.2, .5, 1) + .35 * band(noise(s), 900, 3500) * slow(s, 3.5, .15, 1)
save("WindLoop", loop(w), -24)
s = 4.5
grain = np.clip(band(noise(s), 0, 90) * 6, 0, None)
save("CarveLoop", loop(band(noise(s), 700, 7500) * (.45 + .5 * grain / grain.max()) * slow(s, 7, .7, 1) + .35 * band(noise(s), 90, 300)), -22)
s = 3.5
t = T(s)
ring = sum(np.sin(2 * np.pi * f * t + k) * slow(s, 13, .1, 1) for k, f in enumerate((611, 947, 1523, 2210, 3170, 4460))) / 6
save("GrindLoop", loop(.55 * ring + .8 * band(noise(s), 1500, 9000) * slow(s, 28, .25, 1) + .25 * band(noise(s), 150, 420)), -21)
# one-shots
t = T(.75)
save("Land", room(np.sin(2 * np.pi * (48 * t + 18 * (1 - np.exp(-t * 16)))) * np.exp(-t * 11) * .9 + band(noise(.75), 500, 6500) * np.exp(-t * 8) * .8, .3, .15))
t = T(1.3)
hits = sum(np.roll(band(noise(1.3), 200, 3200) * np.exp(-t * 14), int(d * SR)) * (t >= d) * g for d, g in ((0, 1), (.16, .7), (.31, .5), (.52, .3)))
save("Crash", hits + np.sin(2 * np.pi * 52 * t) * np.exp(-t * 7) * .9 + band(noise(1.3), 1500, 8000) * np.exp(-t * 3.2) * .3)
t = T(.55)
f = 260 + 1500 * (t / .55) ** 1.5
save("Jump", (signal.lfilter([1], [1], band(noise(.55), 400, 5200)) * np.sin(np.pi * (t / .55) ** .6) ** 2 * .8 + .25 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)))
t = T(1.6)
f = 90 + 340 * (1 - np.exp(-t * 3.5))
saw = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) + signal.sawtooth(2 * np.pi * np.cumsum(f * 1.008) / SR)
save("Boost", (band(saw, 80, 2800) * .5 + band(noise(1.6), 600, 8000) * .7) * np.minimum(1, t * 14) * np.exp(-t * 2.2))
CH = [(1, 1), (2.01, .5), (3.02, .28), (4.7, .12)]
note = lambda n: 440 * 2 ** ((n - 69) / 12)


def tune(ns, gap, s=1.1, d=4.5):
    x = np.zeros(int((gap * len(ns) + s) * SR))
    for k, n in enumerate(ns):
        for q in (n if isinstance(n, tuple) else (n,)):
            b = bell(note(q), s, CH, d) + .12 * signal.sawtooth(2 * np.pi * note(q) * T(s)) * np.exp(-T(s) * 7)
            i = int(k * gap * SR)
            x[i:i + len(b)] += b
    return room(x, .7, .22)


save("Trick1", tune([76, 83], .07))
save("Trick2", tune([76, 80, 88], .065))
save("Trick3", tune([76, 80, 83, 92], .06))
save("Special", room(tune([(64, 71), (68, 76), (71, 80), (76, 83, 88)], .11, 1.6, 2.6), .9, .25), -17)
save("Unlock", tune([(60, 67), (64, 72), (67, 76), (72, 79, 84), (72, 79, 84, 88)], .15, 1.9, 2.2), -17)
save("Medal", tune([(67, 71, 74), (67, 71, 74), (67, 71, 74), (72, 76, 79, 84)], .17, 2.2, 1.9), -17)
save("Beep", bell(note(76), .32, [(1, 1), (2, .3)], 9))
save("Go", bell(note(88), .8, [(1, 1), (2, .35), (3, .2)], 4))
save("Gate", tune([88, 95], .05, .6, 8))
save("Miss", tune([64, 58], .11, .5, 7))
save("Click", bell(note(93), .09, [(1, 1), (2.7, .4)], 50))
cow = lambda f: bell(f, .9, [(1, 1), (1.51, .8), (2.24, .5), (3.4, .35), (5.1, .2)], 9)
x = np.zeros(int(1.5 * SR))
for d, g in ((0, 1), (.13, .7), (.29, .45)):
    b = cow(562 * (1 + .004 * g)) * g
    i = int(d * SR)
    x[i:i + len(b)] += b
save("Cowbell", room(x, .5, .2))

# ---- the track: 148 beats a minute, 32 bars, breakbeat, bass and a hook of our own ----
bpm, bars = 148, 32
beat = 60 / bpm
N = int(bars * 4 * beat * SR)
L = {k: np.zeros(N + SR * 3) for k in ("kick", "snare", "hat", "bass", "stab", "lead", "pad")}


def put(k, at, x, g=1):
    i = int(at * beat * SR)
    L[k][i:i + len(x)] += x[:len(L[k]) - i] * g


t = T(.32)
kick = np.sin(2 * np.pi * (46 * t + 26 * (1 - np.exp(-t * 34)))) * np.exp(-t * 11)
t = T(.26)
snare = band(noise(.26), 900, 9000) * np.exp(-t * 19) * .7 + np.sin(2 * np.pi * 196 * t) * np.exp(-t * 24) * .7
hat = band(noise(.07), 7000, 24000) * np.exp(-T(.07) * 70)
ohat = band(noise(.22), 6500, 24000) * np.exp(-T(.22) * 15)
roots = [40, 40, 43, 38, 40, 40, 45, 47]
hook = [(0, 76), (.75, 79), (1.5, 83), (2.5, 81), (3, 79), (4, 78), (4.75, 74), (5.5, 76), (7, 71)]
for b in range(bars):
    r, sec = roots[b % 8], b // 8
    full = sec in (1, 3) or b % 8 >= 4
    for q in ((0, 1.75, 2.5) if b % 2 == 0 else (0, 1.5, 2.75)):
        put("kick", b * 4 + q, kick)
    for q in ((1, 3) if b % 4 < 3 else (1, 3, 3.5, 3.75)):
        put("snare", b * 4 + q, snare, 1 if q in (1, 3) else .6)
    for q in range(8):
        put("hat", b * 4 + q / 2, hat, .9 if q % 2 else .5)
    if full:
        put("hat", b * 4 + 3.5, ohat, .6)
        put("hat", b * 4 + 1.5, ohat, .5)
    for q in (0, .75, 1.5, 2, 2.75, 3.5):
        d = T(beat * .62)
        n = r + (12 if q in (1.5, 3.5) else 0)
        x = signal.sawtooth(2 * np.pi * note(n) * d) + signal.square(2 * np.pi * note(n) * 1.004 * d) * .6
        put("bass", b * 4 + q, band(x, 0, 500 + 500 * (q in (0, 2)) + 350 * sec, 2) * np.exp(-d * 5) * np.minimum(1, d * 300))
    ch = [r + 24, r + 31, r + 36, r + (39 if r in (40, 45, 47) else 40)]
    d = T(beat * .4)
    st = sum(signal.sawtooth(2 * np.pi * note(n) * (1 + e) * d) for n in ch for e in (-.004, .004))
    if full:
        for q in (.5, 1.25, 2.5, 3.25):
            put("stab", b * 4 + q, band(st, 250, 3800) * np.exp(-d * 10))
    d = T(beat * 4.3)
    put("pad", b * 4, band(sum(signal.sawtooth(2 * np.pi * note(n) * (1 + e) * d) for n in ch for e in (-.003, .003)), 200, 1500) * np.minimum(1, d * 3) * np.minimum(1, (d[-1] - d) * 4))
    if sec in (1, 3) and b % 2 == 0:
        for q, n in hook:
            d = T(beat * .9)
            x = signal.square(2 * np.pi * note(n) * d, .3) + signal.sawtooth(2 * np.pi * note(n) * 1.006 * d)
            put("lead", b * 4 + q, band(x, 300, 4200) * np.exp(-d * 3.4) * np.minimum(1, d * 200))
G = dict(kick=.95, snare=.55, hat=.32, bass=.40, stab=.075, lead=.15, pad=.04)
duck = np.ones(N + SR * 3)
env = np.abs(L["kick"])
duck -= .55 * np.minimum(1, signal.lfilter([.002], [1, -.998], env) * 4)
dl = int(.75 * beat * SR)
echo = lambda x: x + .35 * np.roll(x, dl) + .15 * np.roll(x, 2 * dl)
mid = G["kick"] * L["kick"] + G["snare"] * L["snare"] + G["bass"] * L["bass"] * duck
le, st, pad = echo(L["lead"]) * G["lead"] * duck, echo(L["stab"]) * G["stab"] * duck, L["pad"] * G["pad"] * duck
sh = int(.011 * SR)
left = mid + G["hat"] * L["hat"] * .8 + le + np.roll(st, sh) + pad
right = mid + G["hat"] * L["hat"] + np.roll(le, sh) + st + np.roll(pad, sh)
x = np.stack([left, right], 1)
x[:SR * 3] += x[N:N + SR * 3]  # the tail rings on into the next round
x = np.tanh(x[:N] * 1.25)
save("Music", x, -20)
