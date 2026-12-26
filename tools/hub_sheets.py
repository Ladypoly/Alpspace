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
cell('HutStone', 'brass', 1800, 1032, 248, 244, .30); cell('HutStone', 'metal', 1800, 1284, 248, 244, .60); cell('HutStone', 'bulb', 1288, 1892, 100, 156, .04); cell('HutStone', 'black', 1396, 1892, 60, 156, .10);
cell('HutProps', 'song', 8, 908, 118, 176, .084); cell('HutProps', 'vlabel', 134, 908, 114, 114, .12); cell('HutStone', 'name', 1464, 1892, 194, 90, .30); cell('HutStone', 'groove', 1464, 1990, 194, 58, .30); cell('HutStone', 'enamel', 1666, 1892, 382, 156, .30)
# HutSoft: cloth and fur, alpha is cut-out
for i, n in enumerate(('felt', 'tweed', 'nordic', 'plaid', 'knit', 'fur', 'curtain', 'felt_red', 'tuft')): cell('HutSoft', n, (i % 3) * 684, (i // 3) * 684, 676, 676, dict(knit=.62, nordic=.62, plaid=.72, fur=.80, tuft=.16, curtain=1.0).get(n, .95))
# HutProps: prints, photos, labels, the table's mountain
for i in range(4): cell('HutProps', f'poster{i}', 8 + i * 510, 8, 494, 700, .74)
cell('HutProps', 'book', 8, 724, 240, 176, .24); cell('HutProps', 'fir0', 256, 724, 246, 360, 1.0); cell('HutProps', 'fir1', 1274, 828, 360, 256, 1.0); cell('HutProps', 'map', 518, 724, 740, 520, .60); cell('HutProps', 'paper', 1274, 724, 360, 96, .2)
cell('HutProps', 'poster4', 1652, 724, 380, 510, .74); cell('HutProps', 'labels', 8, 1092, 494, 152, .48); cell('HutProps', 'sticker', 1274, 1092, 360, 152, .30)
MR = 1.10           # radius of the table's old mountain, metres; its picture is TableMap now, the seven framed mountains took its place here
cell('HutProps', 'mount', 8, 1256, 620, 620, 2 * MR); [cell('HutProps', f'track{i}', 8 + (i % 2) * 314, 1256 + (i // 2) * 157, 306, 149, .58) for i in range(8)]; cell('HutProps', 'cloth_race', 8, 1884, 620, 156, 3.4); cell('HutProps', 'cloth_tricks', 636, 1884, 620, 156, 3.4); cell('HutProps', 'cloth_free', 1264, 1884, 620, 156, 3.4); cell('HutProps', 'white', 1892, 1884, 148, 156, .3)
for i, n in enumerate(('race', 'tricks', 'freeride')): cell('HutProps', 'pad_' + n, 636 + i * 312, 1256, 304, 304, 2.6)
cell('HutProps', 'board_a', 636, 1568, 616, 104, 1.55); cell('HutProps', 'board_b', 636, 1680, 616, 104, 1.55); cell('HutProps', 'ski', 636, 1792, 616, 84, 1.75); cell('HutProps', 'flag', 1264, 1568, 300, 176, 1.9); cell('HutProps', 'checker4', 1264, 1752, 300, 124, 1.0)
cell('HutProps', 'menu', 1572, 1256, 468, 300, 1.3)
for i in range(4): cell('HutProps', f'photo{i}', 1572 + (i % 2) * 238, 1564 + (i // 2) * 158, 230, 150, .36)
# HutSnow (written at 1024, shader Alpspace/Snow): white like the slope, trodden, carved, ice in alpha
cell('HutSnow', 'tracks', 0, 0, 1400, 1400, 4.2); cell('HutSnow', 'carve', 1416, 0, 624, 1400, 1.87); cell('HutSnow', 'ice', 0, 1416, 1000, 624, 3.0); cell('HutSnow', 'plain', 1016, 1416, 1024, 624, 3.0)
SHEETS = ('HutTimber', 'HutBoards', 'HutStone', 'HutSoft', 'HutProps', 'HutSnow')
