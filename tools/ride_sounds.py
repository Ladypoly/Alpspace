"""Stand-ins for the ride's sounds that have no recording yet, made here from noise and tones, so nothing needs a licence.
A recording takes a stand-in's place by its name alone: put the file into Assets/Alpspace/Audio and build the rides again (RideBuild.Take, Layer).
A file that is there is never written over; name it to make it again: ride_sounds.py IceLoop RailHit2"""
import re, subprocess, sys
from pathlib import Path
import numpy as np
from scipy import signal
from scipy.io import wavfile
OUT = Path(__file__).resolve().parents[1] / "Assets/Alpspace/Audio"
R = None
T = lambda s, sr: np.arange(int(s * sr)) / sr


def band(x, lo, hi, sr, order=2):
    if lo <= 0:
        return signal.sosfilt(signal.butter(order, hi, "low", fs=sr, output="sos"), x)
    if hi >= sr / 2:
        return signal.sosfilt(signal.butter(order, lo, "high", fs=sr, output="sos"), x)
    return signal.sosfilt(signal.butter(order, [lo, hi], "band", fs=sr, output="sos"), x)


def loop(x, sr, fade=.6):
    """Folds the tail over the head so the join cannot be heard."""
    n = int(fade * sr)
    a = np.sqrt(np.linspace(0, 1, n))
    y = x[:-n].copy()
    y[:n] = y[:n] * a + x[-n:] * a[::-1]
    return y


def slow(s, sr, rate, lo, hi):
    n = int(s * rate) + 4
    q = R.random(n)
    x = np.linspace(0, n - 1, int(s * sr))
    i = x.astype(int).clip(0, n - 2)
    f = x - i
    f = f * f * (3 - 2 * f)
    return lo + (hi - lo) * (q[i] * (1 - f) + q[i + 1] * f)


def grains(s, sr, many, long, lo, hi):
    """many small knocks a second, each its own loudness and time"""
    x = np.zeros(int(s * sr))
    n = int(long * sr)
    for at in R.integers(0, len(x) - n, int(s * many)):
        x[at:at + n] += R.normal(0, 1, n) * np.exp(-np.arange(n) / n * 6) * R.random() ** 2
    return band(x, lo, hi, sr)


def noise(s, sr):
    return R.normal(0, 1, int(s * sr))


def even(*parts):
    """weighted parts, each brought to the same strength first"""
    return sum(w * p / np.sqrt((p ** 2).mean()) for w, p in parts)


def level(p):
    q = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(p), "-af", "apad=pad_dur=3,ebur128=peak=true" if "Loop" not in p.stem else "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    short = [float(v) for v in re.findall(r" S:\s*(-?[\d.]+)", q)]
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", q)[-1]), max(short), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", q)[-1])


def save(name, x, sr, lufs):
    x = x - x.mean()
    x = x / np.abs(x).max() * .5
    p = OUT / f"{name}.wav"
    put = lambda y: wavfile.write(p, sr, (y * 32767).round().astype(np.int16))
    put(x)
    whole, short, peak = level(p)
    gain = min(-1 - peak, lufs - (whole if name.endswith("Loop") else short))  # a hit is judged by its loudest three seconds
    put(x * 10 ** (gain / 20))
    whole, short, peak = level(p)
    print(f"{name:13} {len(x) / sr:5.2f}s {sr} Hz  whole {whole:6.1f}  short {short:6.1f}  peak {peak:5.1f} dB")


# --- layers: the ride's graph drives their volume and pitch
def powder():  # soft and dull, a deep hush with slow swells
    s, r = 7.6, 22050
    return loop(even((1, band(noise(s, r), 160, 1500, r) * slow(s, r, 3, .6, 1)), (.45, band(noise(s, r), 40, 160, r)), (.22, band(noise(s, r), 1500, 4200, r) * slow(s, r, 6, .3, 1))), r), r, -22


def ice():  # thin and hard: a high scrape, chatter of the edge, glassy tones that come and go
    s, r = 6.6, 44100
    t = T(s, r)
    tones = sum(np.sin(2 * np.pi * f * t + k) * slow(s, r, 9, 0, 1) ** 3 for k, f in enumerate((2310, 3170, 4480, 5990)))
    chatter = 1 + .45 * np.sign(np.sin(2 * np.pi * np.cumsum(slow(s, r, 2, 26, 38)) / r))
    return loop(even((1, band(noise(s, r), 2600, 11000, r) * chatter * slow(s, r, 5, .55, 1)), (.10, tones), (.30, band(noise(s, r), 500, 1300, r) * chatter)), r), r, -22


def windhigh():  # what tears past the ears when it is fast
    s, r = 7.6, 44100
    return loop(even((1, band(noise(s, r), 1100, 4200, r) * slow(s, r, 5, .45, 1)), (.4, band(noise(s, r), 4200, 9000, r) * slow(s, r, 9, .2, 1)), (.45, band(noise(s, r), 60, 260, r) * slow(s, r, 11, .1, 1))), r), r, -24


def wood():  # hollow: two knocking bodies under a dry rub
    s, r = 5.6, 32000
    knocks = grains(s, r, 42, .03, 90, 4000)
    body = sum(signal.lfilter(*signal.iirpeak(f, 9, fs=r), knocks) * a for f, a in ((190, 1), (330, .8), (610, .5), (1180, .3)))
    return loop(even((1, body), (.42, band(noise(s, r), 500, 3200, r) * slow(s, r, 22, .3, 1))), r), r, -21


def rock():  # stones and grit under the base
    s, r = 5.6, 44100
    return loop(even((1, grains(s, r, 90, .018, 350, 5200)), (.5, band(noise(s, r), 900, 7000, r) * slow(s, r, 26, .15, 1)), (.45, grains(s, r, 14, .05, 70, 420))), r), r, -21


# --- hits: takes, no two alike
def thump(f, s, r, d):
    t = T(s, r)
    return np.sin(2 * np.pi * (f * t + f * .45 * (1 - np.exp(-t * 18)) / 18 * 6)) * np.exp(-t * d)


def landing(k):  # soft: snow gives way, hardly any thump
    s, r = .7, 32000
    t = T(s, r)
    return .5 * thump(56 + 5 * k, s, r, 15) + band(noise(s, r), 260 + 60 * k, 3800, r) * (np.exp(-t * (10 + k)) + .5 * np.exp(-((t - .07 - .012 * k) / .03) ** 2)), r, -20


def landhard(k):  # a long flight ends: deep blow, the board slaps, snow falls back
    s, r = 1.1, 32000
    t = T(s, r)
    slap = band(noise(s, r), 700, 5200, r) * np.exp(-t * 42)
    fall = band(noise(s, r), 400, 6000, r) * np.exp(-((t - .28) / .16) ** 2)
    return 1.2 * thump(43 + 4 * k, s, r, 8) + .9 * slap + .8 * band(noise(s, r), 120, 1600, r) * np.exp(-t * 9) + (.22 + .05 * k) * fall, r, -18


def jump(k):  # the edge bites, then the air takes over
    s, r = .5, 44100
    t = T(s, r)
    bite = band(noise(s, r), 500, 5000 + 700 * k, r) * np.exp(-((t - .045) / .035) ** 2)
    return bite + .35 * band(noise(s, r), 900, 3000 + 500 * k, r) * np.clip(t / .08, 0, 1) * np.exp(-t * 8) + .4 * thump(88 + 9 * k, s, r, 26), r, -20


def crash(k):  # tumbling: three to five blows, each weaker
    s, r = 1.4, 32000
    t = T(s, r)
    x = .25 * band(noise(s, r), 900, 7000, r) * np.exp(-t * 3)
    at = 0.
    for i in range(3 + k):
        n = int(at * r)
        w = T(s, r)[: len(t) - n]
        x[n:] += (.95 * .72 ** i) * (np.sin(2 * np.pi * (58 + 9 * i + 5 * k) * w) * np.exp(-w * 12) + band(noise(s, r)[: len(w)], 200, 2800, r) * np.exp(-w * 17))
        at += .11 + .13 * R.random()
    return x, r, -18


def rail(k):  # steel: a hard click and what rings after it
    s, r = .8, 44100
    t = T(s, r)
    ring = sum(a * np.sin(2 * np.pi * f * (1 + .035 * k) * t + p) * np.exp(-t * (7 + 2.2 * p)) for p, (f, a) in enumerate(((523, 1), (871, .8), (1433, .7), (2284, .5), (3377, .35), (4910, .2))))
    return .3 * ring + band(noise(s, r), 900, 9000, r) * np.exp(-t * 90) + .5 * thump(120, s, r, 30), r, -20


def railwood(k):  # a hollow knock
    s, r = .5, 32000
    t = T(s, r)
    return sum(a * np.sin(2 * np.pi * f * (1 + .06 * k) * t) * np.exp(-t * d) for f, a, d in ((168, 1, 18), (297, .8, 24), (540, .5, 34), (1010, .25, 50))) + .7 * band(noise(s, r), 400, 4000, r) * np.exp(-t * 80), r, -20


ALL = {"PowderLoop": powder, "IceLoop": ice, "WindHighLoop": windhigh, "WoodLoop": wood, "RockLoop": rock}
# the first take of a landing, a jump and a crash is the one make_sounds.py makes; the page plays those three, too
for name, make, many, first in (("Land", landing, 4, 2), ("LandHard", landhard, 3, 1), ("Jump", jump, 3, 2), ("Crash", crash, 3, 2), ("RailHit", rail, 3, 1), ("RailWood", railwood, 2, 1)):
    for k in range(first, many + 1):
        ALL[name + (str(k) if k > 1 else "")] = lambda make=make, k=k: make(k - 1)
again = sys.argv[1:]
for i, (name, make) in enumerate(ALL.items()):
    if name in again or not again and not (OUT / f"{name}.wav").exists():
        R = np.random.default_rng(100 + i)
        x, sr, lufs = make()
        save(name, x, sr, lufs)
