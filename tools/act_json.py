"""Acts for the page: where each stands, in straight metres, and where and when it strikes, out of what the models were made with -> Assets/Alpspace/<map>/acts.json. Also looks for numbers that are none. python tools/act_json.py [map ...]"""
import json, os, struct, sys
import numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for name in sys.argv[1:] or ('Village', 'Ember', 'City', 'Rails', 'Wave', 'Abyss', 'Fair', 'Dragon', 'Moon'):
    acts = []
    for b in ('', *'BCDEFGHIJ'):
        p = f'{ROOT}/Assets/Alpspace/{name}/Act/Act{b}.bytes'
        if not os.path.exists(p): continue
        d = open(p, 'rb').read(); n = struct.unpack('<i', d[:4])[0]; h = json.loads(d[4:4 + n]); body = d[4 + n:]; bad = {}
        for part in ('trigger', 'show'):
            for k, v in h[part].items():
                if isinstance(v, list) and len(v) == 2 and k not in ('cuts', 'tri'): a = np.frombuffer(body, '<f4', v[1], v[0]); bad[part + '.' + k] = int((~np.isfinite(a)).sum())
        assert 'word' in h, f'{name}{b}: made before acts had words of their own; run tools/act_{name.lower()}.py again'
        acts.append(dict(at=[round(float(x), 2) for x in h['ring']], radius=h.get('radius', 6), word=h['word'], sub=h['sub'], seconds=round(h['seconds'], 2), hits=h['hits'])); print(name + b, h['ring'], h['show']['cuts'], len(h['hits']), 'hits', {k: v for k, v in bad.items() if v} or 'all numbers')
    json.dump(dict(acts=acts), open(f'{ROOT}/Assets/Alpspace/{name}/acts.json', 'w', newline='\n'), separators=(',', ':')); print(f'{os.path.getsize(f"{ROOT}/Assets/Alpspace/{name}/acts.json") / 1024:.1f} kB')
