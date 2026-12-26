"""Acts for the page: where each stands, in straight metres, out of what the models were made with -> Assets/Alpspace/<map>/acts.json. Also looks for numbers that are none."""
import json, os, struct
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORDS = dict(Village=('AVALANCHE!', 'You blew the giant horn', 11.7), Ember=('ERUPTION!', 'You burst the lava bubble', 11.2), City=('STRIKE!', 'You pulled the lever', 9.6), Rails=('MIND THE TRAIN!', 'You pulled the signal', 9.8), Wave=('THAR SHE BLOWS!', "You rang the wreck's bell", 9), Abyss=('CRYSTAL FALL!', 'You made the crystal sing', 10.8))
for name, (word, sub, seconds) in WORDS.items():
    d = open(f'{ROOT}/Assets/Alpspace/{name}/Act/Act.bytes', 'rb').read(); n = struct.unpack('<i', d[:4])[0]; h = json.loads(d[4:4 + n]); body = d[4 + n:]; bad = {}
    for part in ('trigger', 'show'):
        for k, v in h[part].items():
            if isinstance(v, list) and len(v) == 2 and k not in ('cuts', 'tri'): a = np.frombuffer(body, '<f4', v[1], v[0]); bad[part + '.' + k] = int((~np.isfinite(a)).sum())
    json.dump(dict(acts=[dict(at=[round(float(x), 2) for x in h['ring']], radius=dict(Village=11).get(name, 6), word=word, sub=sub, seconds=seconds)]), open(f'{ROOT}/Assets/Alpspace/{name}/acts.json', 'w', newline='\n')); print(name, h['ring'], 'second' in h and h['second'], h['show']['cuts'], {k: v for k, v in bad.items() if v})
