"""The sounds of Ember Bowl's three acts in the middle (rolling cinders, steam organ, glass bell), made with the sums of act_sound.py: python tools/ember_sound.py -> Assets/Alpspace/Ember/Act/Strike[CDE].wav, Show[CDE].wav. After tools/act_json.py Ember."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); __file__ = HERE + '/act_sound.py'
exec(open(__file__, encoding='utf-8').read().split('\nfor k in sys.argv[1:]')[0])
def apart(a, gap): # blows that fall together are heard once
    out = []
    for s in a:
        if not out or s - out[-1] >= gap: out.append(s)
    return out
def cinders():
    x = np.zeros(int(2.4 * SR)); put(x, knock(150, .4, 12), 0, 1.3); put(x, crack(.5), .04, .6); q = T(1.6); put(x, band(noise(1.6), 300, 2600) * np.minimum(q / .02, 1) * np.exp(-q * 3), .06, .8); [put(x, band(noise(.05), 1500, 9000) * np.exp(-T(.05) * 90), r.uniform(.1, 1.8), r.uniform(.2, .6)) for _ in range(30)]; save('Ember', 'StrikeC', hall(x, 1.4, .25, 3500))
    n = 13.; x = np.zeros(int(n * SR)); t = T(n); OFF = (.45, .95, 2.2, 3.0, 3.6, 4.3, 5.4) # as tools/act_ember.py lets them go
    for a in OFF: put(x, boom(.8, 80, 7), a, .8); put(x, band(noise(.5), 400, 3000) * np.exp(-T(.5) * 7), a, .6)
    bounds(x, OFF, 10.6, lambda: boom(.6, r.uniform(60, 95), 9), g=.8)
    x += band(noise(n), 50, 380) * 2. * np.clip(1 + 40 * band(noise(n), None, 10), .3, 1.8) * env(t, (0, 0), (1.2, .5), (5, .6), (9.5, .2), (n, 0)); x += band(noise(n), 1800, 7000) * .10 * env(t, (0, 0), (1.5, .8), (8, .5), (n, 0)); [put(x, band(noise(.05), 1500, 9000) * np.exp(-T(.05) * 90), r.uniform(.6, 10), r.uniform(.15, .5)) for _ in range(70)]
    save('Ember', 'ShowC', hall(x, 1.8, .25, 2600))
NOTES = (146.8, 174.6, 196., 220., 261.6, 293.7, 349.2, 392.)
def pipe(f, s): # a pipe that steam blows: breath first, then the note
    q = T(s); e = np.minimum(q / .08, 1) * np.minimum((s - q) / .25, 1); vib = 1 + .005 * np.sin(2 * np.pi * 5.2 * q); ph = 2 * np.pi * np.cumsum(f * vib * (1 - .02 * np.exp(-q * 18))) / SR
    return (np.sin(ph) + .35 * np.sin(2 * ph) + .28 * np.sin(3 * ph) + .08 * np.sin(5 * ph)) * e + band(noise(s), f * 1.5, min(f * 12, 9000)) * .22 * e + band(noise(s), 1500, 8000) * .5 * np.exp(-q * 26)
def organ():
    x = np.zeros(int(3.4 * SR)); [put(x, pipe(f, 2.6 - .12 * k), .08 + .11 * k, .5) for k, f in enumerate((146.8, 220., 293.7, 349.2, 440.))]; put(x, knock(210, .3, 16), 0, .8); save('Ember', 'StrikeD', hall(x, 2.6, .45, 4000))
    n = 14.; x = np.zeros(int(n * SR)); t = T(n); x += band(noise(n), 400, 5000) * .10 * env(t, (0, .4), (2, 1), (11, .5), (n, 0))
    for k, a in enumerate(apart(strikes('Ember', 3), .16)): put(x, pipe(NOTES[(k * 3) % 8], 1.3), a, .55); put(x, boom(.7, 74, 8), a, .7)
    save('Ember', 'ShowD', hall(x, 2.4, .4, 3800))
def glass():
    x = np.zeros(int(4.2 * SR)); [put(x, bell(f, 3.8, GLASS, .8), a, g) for f, a, g in ((523.3, 0, 1.), (524.9, 0, .5), (784., .02, .35), (523.3, 1.2, .35))]; save('Ember', 'StrikeE', hall(x, 3., .5, 6500))
    n = 14.; x = np.zeros(int(n * SR)); t = T(n); x += .10 * np.sin(2 * np.pi * 523.3 * t) * np.sin(2 * np.pi * .8 * t) ** 2 * env(t, (0, .6), (5, .4), (n, 0)); x += band(noise(n), 60, 300) * .5 * env(t, (0, 0), (2, .6), (10, .3), (n, 0))
    for a in apart(strikes('Ember', 4), .12): put(x, whizz(1., 900, 3800), a - 1., .30); y = shards(); put(x, y / np.abs(y).max(), a, .75)
    save('Ember', 'ShowE', hall(x, 2.8, .45, 5200))
cinders(); organ(); glass()
