"""The sounds the player tests picked by ear (sound_picker.html), cut from recordings downloaded by hand, levelled and written where the game looks for them.
What comes from BigSoundBank (CC0) goes to Assets/Alpspace/Audio, what comes from Pixabay to Assets/ThirdParty/Sounds, which stays out of git: its licence lets a game carry the sounds, not a folder of loose files.
Usage: picked_sounds.py <alpspace_sound_choices.json> <folder with the cues cut from the songs>"""
import json
import os
import subprocess
import sys

import numpy as np
import soundfile as sf
from scipy import signal

SR, FREE, OURS = 48000, "Assets/Alpspace/Audio/", "Assets/ThirdParty/Sounds/"
picks, songs = json.load(open(sys.argv[1], encoding="utf8"))["actions"], sys.argv[2]
S = lambda s: int(round(s * SR))


def read(f, a=0, b=None):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    x = np.frombuffer(r, np.float32).astype(float)
    return x[S(a):S(b) if b else None].copy()


def ends(x, fin=.003, fout=.03):
    a, b = max(1, S(fin)), min(S(fout), len(x) // 2); x[:a] *= np.linspace(0, 1, a); x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2; return x


def loop(x, over):
    """the end laid over the start, equal power, so it goes round without a seam"""
    n = S(over); k = np.linspace(0, np.pi / 2, n); y = x[:-n].copy(); y[:n] = y[:n] * np.sin(k) + x[-n:] * np.cos(k); return y


def even(x, win=.35, most=3.):
    """takes the slow swell out of a stretch that has to run on"""
    e = np.sqrt(signal.fftconvolve(np.pad(x ** 2, S(win), mode="reflect"), np.hanning(S(win) * 2) / S(win), "same")[S(win):-S(win)].clip(1e-12)); g = (np.median(e) / e).clip(1 / most, most); return x * g


def lufs(x):
    """K-weighted, whole length (ITU-R BS.1770, mono)"""
    p = 1.53512485958697, -2.69169618940638, 1.19839281085285, 1, -1.69065929318241, .73248077421585; y = signal.lfilter(p[:3], p[3:], x); y = signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y); return -.691 + 10 * np.log10(np.mean(y ** 2) + 1e-12)


def to(x, level):
    x = x * 10 ** ((level - lufs(x)) / 20); top = 10 ** (-1 / 20); knee = top * .7; a = np.abs(x)  # what would stick out over -1 dB is rounded off
    return np.where(a > knee, np.sign(x) * (knee + (top - knee) * np.tanh((a - knee) / (top - knee))), x)


def peak(x, db=-1.): return x / np.abs(x).max() * 10 ** (db / 20)


made = {}
def write(name, x, f):
    d = FREE if "BigSoundBank" in f else OURS; os.makedirs(d, exist_ok=True); sf.write(d + name + ".wav", x, SR, subtype="PCM_16"); other = (OURS if d == FREE else FREE)
    made[name] = (d, round(len(x) / SR, 2), round(lufs(x), 1), round(20 * np.log10(np.abs(x).max()), 1))


def of(key): p = picks[key]["sounds"][0]; return p["file"], p["start"], p["end"], p.get("volume", 1), p.get("speed", 1)


# one shot each. name in the game, moment in the picker, loudness (LUFS over its length, None: peak -1 dB, the graph sets how loud)
ONE = [("BoostFar", "boost", -15), ("Toy", "toy", -18), ("Miss", "miss", -20), ("Jump", "jump", None), ("Land", "land", None), ("LandHard", "landhard", None), ("Crash", "crash", None), ("RailHit", "railhit", None), ("RailWood", "railwood", None),
       ("Go", "go", -16), ("Gate", "gate", -20), ("Medal", "medal", -17), ("Unlock", "unlock", -18), ("SnowPick", "pick", -18), ("SnowThrow", "throw", -17), ("UberYeti", "yeti", -14), ("UberAlphorn", "alphorn", -16), ("UberEdelweiss", "edelweiss", -17), ("UberStorm", "storm", -16),
       ("GondolaMast", "mast", -18), ("TrainHorn", "train", -16), ("DragonRoar", "dragon", -14)]
for name, key, level in ONE:
    f, a, b, v, k = of(key); x = read(f, a, b)
    if name == "UberEdelweiss": x = x[:S(1.7)]
    if k != 1: x = np.interp(np.arange(0, len(x) - 1, k), np.arange(len(x)), x)
    x = ends(x, .003, .35 if name in ("UberEdelweiss", "GondolaMast", "TrainHorn") else .03); write(name, (peak(x) if level is None else to(x, level)) * min(v, 1), f)

# the boost in three: the blow at the press, what burns for as long as it lasts, what is left when it goes out
f = of("boost")[0]; x = read(f); b = x[:S(1.1)].copy(); n = S(.75); b[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2; write("Boost", to(ends(b), -15), f)
body = even(x[S(.45):S(1.95)]); write("BoostFireLoop", to(loop(body, .4), -21), f)
f, a, b, *_ = of("boostend"); write("BoostEnd", to(ends(read(f, a, b + .15), .02, .3), -19), f)
# what runs on: name, moment, seconds to take from the start of the pick, seconds laid over, loudness
for name, key, long, over, level in [("WoodLoop", "woodgrind", None, .2, -21), ("WindLoop", "wind", 11., 1.5, -24), ("GondolaLoop", "gondola", None, .8, -21)]:
    f, a, b, *_ = of(key); write(name, to(loop(even(read(f, a, a + long if long else b)), over), level), f)

# the scrape swells and dies three times in the recording: its loud stretches one after the other make a rail that goes on
f = of("grind")[0]; x = read(f); y = np.zeros(0); n = S(.09); k = np.linspace(0, np.pi / 2, n)
for a, b in [(.42, .92), (1.98, 2.34), (.5, .9), (1.52, 1.84)]:
    p = even(x[S(a):S(b)], .05, 12.); y = p if not len(y) else np.concatenate([y[:-n], y[-n:] * np.cos(k) + p[:n] * np.sin(k), p[n:]])
write("GrindLoop", to(loop(y, .09), -21), f)

# tricks: the cues cut from our own songs, liked best
for n, takes in [("Trick1", 3), ("Trick2", 3), ("Trick3", 3), ("Special", 2)]:
    for k in range(1, takes + 1): x, r = sf.read(f"{songs}/{n}_{k}.wav"); assert x.ndim == 1; t = n + ("" if k == 1 else "abc"[k - 1]); sf.write(FREE + t + ".wav", x, r, subtype="PCM_16"); made[t] = (FREE, round(len(x) / r, 2), round(lufs(x), 1), round(20 * np.log10(np.abs(x).max()), 1))
for n, m in made.items(): print(f"{n:14} {m[1]:5} s  {m[2]:6} LUFS  peak {m[3]:5}  {m[0]}")
