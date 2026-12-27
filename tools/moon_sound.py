"""What Moon Drop's act sounds like (tools of tools/act_sound.py), and its line for the page. python tools/moon_sound.py -> Assets/Alpspace/Moon/Act/Strike.wav, Show.wav, acts.json"""
import json, struct
from pathlib import Path
R_ = Path(__file__).resolve().parents[1]
src = (R_ / "tools/act_sound.py").read_text(encoding="utf-8"); exec(compile(src[:src.index("\nALL = ")], "act_sound.py", "exec"))

# the button goes down with a clack, three pips and a long high one
x = np.zeros(int(3.4 * SR)); put(x, knock(150, .3, 20), 0, 1.5); put(x, knock(520, .12, 50), .05, .8)
def pip(f, s): t = T(s); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(4 * np.pi * f * t) + .15 * np.sin(6 * np.pi * f * t)) * np.minimum(t / .006, 1) * np.minimum((s - t) / .03, 1)
for k, a in enumerate((.20, .70, 1.20)): put(x, pip(660., .16), a, .62)
put(x, pip(990., .75), 1.70, .62); save("Moon", "Strike", hall(x, 1.2, .22, 5000))

n = 24.8; t = T(n); x = np.zeros(len(t))
def fire(a, b, g, soft_=.25):  # an engine: deep, torn, with a crackle on top
    s = b - a; q = T(s); e = np.minimum(q / soft_, 1) * np.minimum((s - q) / .35, 1); tear = np.clip(1 + .55 * band(noise(s), None, 11) * 42, .45, 1.7); pops = band(noise(s) * (r.random(len(q)) < .012) * 9, 300, 5200)
    put(x, (band(noise(s), 26, 120) * 6.5 + band(noise(s), 120, 700) * 2.0 + band(noise(s), 700, 4200) * .42 + pops[:len(q)] * .8) * e * tear, a, g)
put(x, boom(2.6, 46, 2.0), 1.30, 1.6); fire(1.25, 5.25, 1.0, .5); put(x, crack(.7), 5.18, 1.3); put(x, boom(2.2, 60, 2.6), 5.20, 1.4); fire(5.7, 11.5, .28, .6)  # up, apart, the ship goes on
q = T(3.4); turn = .5 + .5 * np.sin(2 * np.pi * (.62 * q) - 1.2); put(x, band(noise(3.4), 150, 900) * 1.5 * turn ** 2 * np.sin(np.pi * q / 3.4), 5.5, .9)  # the stage tumbles overhead
fire(8.15, 10.65, .75); put(x, boom(1.8, 58, 3.4), 10.6, 1.2); put(x, knock(95, .5, 9), 10.62, 1.0)
for k, (f, a) in enumerate(((523., 11.0), (659., 11.28), (784., 11.56), (1047., 11.95))): put(x, bell(f, 2.4), a, .42)  # it stands: four bells
fire(15.3, 17.7, .62); q = T(2.4); put(x, band(noise(2.4), 200, 1100) * np.sin(np.pi * q / 2.4), 17.4, .5); fire(19.2, 21.3, .5); put(x, boom(1.6, 60, 3.8), 21.2, .8); fire(19.7, 24.2, .30); put(x, knock(120, .5, 10), 24.15, .9)
save("Moon", "Show", hall(x, 2.6, .30, 2400))

# the second act: the dish is knocked round and calls; what comes down whistles, strikes and rings on in the ground
x = np.zeros(int(3. * SR)); put(x, bell(174.6, 2.6, ((1, 1, 1.2), (1.52, .8, 1.6), (2.44, .6, 2.2), (3.9, .4, 3.))), 0, 1.4); put(x, knock(200, .3, 16), 0, 1.)
for k in range(7): put(x, pip((1318.5, 1760., 1568.)[k % 3], .07), .45 + .13 * k, .35)
save("Moon", "StrikeB", hall(x, 2., .4, 5000)); n = 13.7; t = T(n); x = np.zeros(len(t)); x += band(noise(n), 26, 110) * 3.5 * env(t, (0, .2), (1.3, .7), (9.5, .5), (n, 0)); last = -9
for a in strikes("Moon", 1):
    if a > last + .32:
        last = a; s = min(1.5, a); q = T(s); put(x, band(noise(s), 300, 3200) * (q / s) ** 2.2 * .9 + np.sin(2 * np.pi * np.cumsum(1500 * np.exp(-q * 1.1)) / SR) * (q / s) ** 2 * .22, a - s, .9); put(x, boom(2., r.uniform(40, 56), 2.6), a, 1.6); put(x, stone(), a, .8); put(x, bell(r.uniform(70, 110), 1.8, ((1, 1, 2), (1.6, .6, 3))), a, .35)
save("Moon", "ShowB", hall(x, 2.8, .35, 2600))
