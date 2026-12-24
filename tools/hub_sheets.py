"""Hut texture sheets: which picture sits where. Pure Python, shared by hub_tex.py (paints) and hub_corner.py (maps).
Regions are pixels in a 2048 sheet, y from the top. Strips run the whole width and repeat along U; the others never repeat."""
S = 2048
TILE = 2.2          # metres along U for one repeat of a wood strip
R = {}
def strip(sheet, name, y, h, m): R[name] = dict(sheet=sheet, x=0, y=y, w=S, h=h, mu=TILE, mv=m, tile=True)
def cell(sheet, name, x, y, w, h, m): R[name] = dict(sheet=sheet, x=x, y=y, w=w, h=h, mu=m, mv=m * h / w, tile=False)   # m = metres across w
# HutTimber: hewn beams, wall logs, chinking, end grain, bark, split wood
for i, n in enumerate(('beam_a', 'beam_b', 'beam_c')): strip('HutTimber', n, i * 304, 296, .30)
for i, n in enumerate(('log_a', 'log_b')): strip('HutTimber', n, 912 + i * 424, 416, .50)
strip('HutTimber', 'chink', 1760, 64, .07)
cell('HutTimber', 'end_log', 0, 1832, 212, 212, .40); cell('HutTimber', 'end_beam', 220, 1832, 212, 212, .30)
cell('HutTimber', 'bark', 440, 1832, 796, 212, .80); cell('HutTimber', 'split', 1244, 1832, 800, 212, .80)
# HutBoards: floor, roof boards, planed furniture wood
for i, n in enumerate(('fl_a', 'fl_b', 'fl_c', 'fl_d', 'fl_e', 'fl_f', 'ce_a', 'ce_b')): strip('HutBoards', n, i * 212, 204, .22)
strip('HutBoards', 'plank', 1696, 348, .38)
# HutStone: rock, mortar, ash, metals, small light patches
cell('HutStone', 'stone_a', 0, 0, 1016, 1016, 1.15); cell('HutStone', 'stone_b', 1032, 0, 1016, 1016, 1.15)
cell('HutStone', 'copper', 0, 1032, 760, 1016, .78); cell('HutStone', 'iron', 776, 1032, 496, 496, .55); cell('HutStone', 'mortar', 776, 1544, 496, 504, .60)
cell('HutStone', 'ash', 1288, 1032, 496, 496, 1.32); cell('HutStone', 'char', 1288, 1544, 760, 340, .75)
cell('HutStone', 'brass', 1800, 1032, 248, 244, .30); cell('HutStone', 'bulb', 1800, 1284, 248, 244, .05); cell('HutStone', 'black', 1288, 1892, 370, 156, .30); cell('HutStone', 'enamel', 1666, 1892, 382, 156, .30)
# HutSoft: cloth and fur, alpha is cut-out
for i, n in enumerate(('felt', 'tweed', 'nordic', 'plaid', 'knit', 'fur', 'curtain', 'felt_red', 'tuft')): cell('HutSoft', n, (i % 3) * 684, (i // 3) * 684, 676, 676, dict(knit=.62, nordic=.62, plaid=.72, fur=.80, tuft=.16, curtain=1.0).get(n, .95))
# HutProps (1024 for the corner, 2048 for the whole hut): prints
for i in range(4): cell('HutProps', f'poster{i}', 8 + i * 510, 8, 494, 700, .74)
cell('HutProps', 'book', 8, 724, 494, 360, .24); cell('HutProps', 'map', 518, 724, 740, 520, .60); cell('HutProps', 'paper', 1274, 724, 360, 360, .2)
SHEETS = ('HutTimber', 'HutBoards', 'HutStone', 'HutSoft', 'HutProps')
