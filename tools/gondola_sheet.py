"""The cable car's picture sheet: which strip lies where. 2048 x 2048, one pixel is a millimetre, every strip repeats sideways after 2 m.
Used by tools/cabin_tex.py (paints it) and tools/gondola_kit.py (maps onto it). Rows are counted from the bottom."""
SIZE, TILE = 2048, 2.0
ROWS = [("oak", 224), ("pine", 208), ("red", 176), ("cream", 128), ("steel", 80), ("rivet", 48), ("brass", 72), ("wool", 224), ("leather", 200), ("piping", 32),
        ("snow", 120), ("rubber", 24), ("grate", 128), ("dark", 88), ("gold", 16), ("decal", 256), ("glow", 24)]
STRIP, _y = {}, 0
for _n, _h in ROWS:
    STRIP[_n] = (_y, _h)
    _y += _h
assert _y == SIZE, _y
# pictures in the decal strip: x, y from the strip's bottom, width, height in pixels
DECAL = dict(crest=(0, 0, 256, 256), word=(264, 136, 1040, 120), seven=(264, 0, 128, 128), load=(400, 0, 256, 128), window=(664, 0, 128, 128), lit=(800, 0, 128, 128), poster=(1312, 0, 176, 256), map=(1496, 0, 368, 256), mats=(936, 0, 368, 128), badge=(1872, 80, 176, 176), arrow=(1872, 0, 176, 72))
