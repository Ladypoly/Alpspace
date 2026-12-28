"""The cards for the round table in the hut: the original Holograms Against Humanity of the old AltspaceVR (github.com/falkrons/HaH, CC BY-NC-SA 4.0, itself after Cards Against Humanity).
Reads its two decks from output/hah/src/decks, mends the broken letters, joins the lines, and leaves out what does not belong in a room where everyone may walk in: jokes about children and
sex, force, and cards whose only point is to run down a people, a faith or the disabled. Black cards that ask for three answers stay out, too. -> page/src/hahdeck.json
python -I tools/hah_deck.py"""
import json, re
from pathlib import Path
R = Path(__file__).resolve().parents[1]; SRC = R / 'output/hah/src/decks'
OUT = """Coat hanger|Altar boys|Preteens|Child beauty|children's tears|Nickelodeon|your sister in the porn|Twincest|Incest|Roofies|Surprise sex|unwilling sheep|Copping a feel|midgets|mongoloid|spastic|transvestites
^Black people|^Brown people|^White people\\.|^The Jews|Asians who|African children|Praying the gay|homosexual agenda|sassy black|Jewish frat|hardworking Mexican|Auschwitz|Holocaust|The KKK|Ethnic cleansing|Hitler|Hutus|Smallpox
Trail of Tears|token minority|dead prostitute|Dead babies|abortion clinic|small black dick|Muhammed|handicapped|Amputees|Historically black|Eugenics|Chinese gymnastics|homeless|Scalping|Racially|Special Olympics
Ivanka|Toni Morrison|Unvaccinated|Rosie O'Donnell|squealing hog|Necrophilia|Kids with ass|old black man|Elderly Japanese|Passable|Being fat|Dumpster babies|kid on the stove|Honey|Being a dick to children|Hookers|Three-Fifths|Roe v|bermensch
American Indians|children of Afghanistan|bring back from Mexico|Mexican government|black-tar|Michael Jackson's final|Daddy, why|Third World|Sharing needles|AIDS|72 virgins|Third Reich|Used panties|Jew"""
OUT = re.compile('|'.join(OUT.split('\n')))
# anything that names a child, on either colour: half of the other cards are about sex, and the players put them together
YOUNG = re.compile(r"\b(child\w*|kids?|bab(y|ies)|boys?|teen\w*|girl's|every girl|inner city students|homework|class|Santa|Disney|Puberty|orphans?|Harry Potter|Little Engine|Make-A-Wish|virgin|virginity|Bieber\S*|Michael Jackson|school\w*)\b", re.I)
def clean(t):
    t = t.replace('Pok\ufffdmon', 'Pokémon').replace('Schr\ufffddinger', 'Schrödinger').replace('\ufffd', '').replace('’', "'"); t = re.sub(r'\s+', ' ', t).strip(); return re.sub(r'_{3,}', '____', t).replace(' .', '.')
black, white, gone = [], [], []
for deck in ('classic', 'altspace'):
    d = json.loads((SRC / f'{deck}.json').read_text(encoding='utf-8', errors='replace'))
    for c in d['black']:
        t, n = clean(c['text']), c.get('numResponses', 1)
        if OUT.search(t) or YOUNG.search(t) or n > 2: gone.append(t); continue
        black.append([t, n])
    for c in d['white']:
        t = clean(c['text']); (gone if OUT.search(t) or YOUNG.search(t) else white).append(t)
white = list(dict.fromkeys(white)); note = "Holograms Against Humanity by falkrons and the AltspaceVR community (github.com/falkrons/HaH), after Cards Against Humanity; CC BY-NC-SA 4.0; shortened. This file is shared under the same licence."
p = R / 'page/src/hahdeck.json'; p.write_text(json.dumps(dict(note=note, black=black, white=white), ensure_ascii=False, indent=0), encoding='utf-8'); print(len(black), 'black', len(white), 'white', len(gone), 'left out', p.stat().st_size, 'bytes; longest', max(len(b[0]) for b in black), max(map(len, white)), any('\ufffd' in str(x) for x in black + white))
