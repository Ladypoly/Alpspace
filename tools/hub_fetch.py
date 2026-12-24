"""Download the CC0 Poly Haven textures the hub bake uses (diffuse + displacement, 2k JPG) into output/hub/dl/tex."""
import json, os, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'output', 'hub', 'dl', 'tex'); os.makedirs(D, exist_ok=True)
A = ['rough_wood','wood_table_worn','hinoki_planks','wood_cabinet_worn_long','weathered_brown_planks','rock_boulder_dry',
     'rock_face_03','snow_02','fabric_pattern_07','curly_teddy_natural','wool_boucle','brown_leather','rusty_metal_04',
     'metal_plate_02','pine_bark','poly_wool_herringbone','wood_floor_worn','raw_plank_wall','snow_field_aerial']
H = {'User-Agent': 'asset-fetch/1.0'}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H)).read()
info = json.load(open(os.path.join(D, '..', 'ph.json'), encoding='utf-8'))
for a in A:
    f = json.loads(get('https://api.polyhaven.com/files/' + a))
    for key, tag in (('Diffuse', 'diff'), ('Displacement', 'disp')):
        k = key if key in f else 'col_1' if tag == 'diff' and 'col_1' in f else next((x for x in f if x.lower().startswith(tag)), None)
        if not k: print(a, 'no', key, list(f)); continue
        p = os.path.join(D, f'{a}_{tag}.jpg')
        if not os.path.exists(p): open(p, 'wb').write(get(f[k]['2k']['jpg']['url']))
    print(a, info[a]['authors'], info[a].get('dimensions'))
