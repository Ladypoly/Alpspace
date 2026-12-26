"""Where the two boards of the hut can be drawn on, and which part of the page's picture each one shows. Reads tools/chalk_boards.json (measured on the model:
slate, tray, sticks, eraser; hut metres), writes Assets/Alpspace/HutPlay/chalk.json for the scene (tools/ChalkBuild.cs) and the page (page/src/chalk.ts).
python tools/chalk_plan.py"""
import json
from pathlib import Path
here = Path(__file__).parent; src = json.loads((here / 'chalk_boards.json').read_text(encoding='utf-8')); WIDE, GAP = 2048, 16
B = [('leaderboard', 'Leaders'), ('specialsBoard', 'Specials')]; k = (WIDE - 3 * GAP) / sum(src[n]['width'] for n, _ in B); x = GAP; boards = []
for n, words in B:
    b = src[n]; w, h = round(b['width'] * k), round(b['height'] * k)
    boards.append(dict(words=words, x=b['x'], y=b['y'], z=b['z'], width=b['width'], height=b['height'], rect=dict(x=x, y=GAP, width=w, height=h), tray=b['tray'], pieces=[dict(zip('xyz', p['position'])) | dict(turn=p.get('rotation', [0, 0, 0])) for p in [*b['sticks'], b['eraser']]])); x += w + GAP
high = max(b['rect']['height'] for b in boards) + 2 * GAP; high += -high % 16
(here.parent / 'Assets/Alpspace/HutPlay/chalk.json').write_text(json.dumps(dict(sheet=dict(width=WIDE, height=high), boards=boards), indent=1) + '\n', encoding='utf-8'); print('sheet', WIDE, 'x', high, f'{k:.0f} pixels a metre')
