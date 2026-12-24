"""python tools/slopes/slope_sheet.py [slope id ...]: one sheet per slope from its map, checks and four renders -> output/slopes/<id>_sheet.jpg"""
import importlib
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "output" / "slopes"
sys.path.insert(0, str(HERE))
INK, SOFT = "#1d2433", "#4a5268"
WORDS = dict(
    lantern_woods=("Gentle", "A lantern-lit giant forest at the blue hour, with a fallen giant tree to ride through, over or past."),
    ember_bowl=("Medium", "Night on a snowy volcano: drop into the crater, leave it by one of three breaches, race the lava down."),
    blue_hollow=("Medium to hard", "From bright noon into a glacier's blue caves, then a leap out of the last one into the sun."),
    the_spillway=("Hard", "Sunset at an old dam: down its face, off the lip at its foot, through a rail garden and a gorge."),
    cloudbreak_ridge=("Extreme", "A knife-edge ridge at dawn with a lower way on each side, ending in a leap through the clouds."),
)


def font(size, bold=False):
    return ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if bold else "segoeui.ttf"), size)


def shots(name):
    """The labels, read from slope_render.py without starting Blender."""
    text = (HERE / "slope_render.py").read_text(encoding="utf-8")
    block = re.search(r"SHOTS = dict\((.*?)\n\)\n", text, re.S)[1]
    return [q[0] for q in eval(f"dict({block})")[name]]


def main(name):
    s = importlib.import_module(name).S
    c = json.loads((OUT / f"{name}.check.json").read_text(encoding="utf-8"))
    m = Image.open(OUT / f"{name}_map.png").convert("RGB")
    W, pad, gap = 1920, 40, 16
    w = (W - 2 * pad - gap) // 2
    h = w * 9 // 16
    m = m.resize((W - 2 * pad, round(m.height * (W - 2 * pad) / m.width)), Image.LANCZOS)
    top = 190
    o = Image.new("RGB", (W, top + 2 * (h + 46) + m.height + 60), "white")
    d = ImageDraw.Draw(o)
    level, pitch = WORDS[name]
    d.text((pad, 22), s.name, font=font(54, True), fill=INK)
    d.text((pad, 92), pitch, font=font(27), fill=INK)
    t = [v["time"] for q in c["ways"].values() for k, v in q.items() if k in ("calm", "steady", "quick")]
    big = max(v["big"] for q in c["ways"].values() for k, v in q.items() if k == "quick")
    facts = f"{level}   |   {c['length'] / 1000:.2f} km long, {c['drop']} m down   |   {min(t):.0f} to {max(t):.0f} s   |   longest jump {big:.1f} s   |   {len(s.FORKS)} forks, {len(c['rails'])} rails, {len(s.BELLS)} cowbells"
    d.text((pad, 134), facts, font=font(25), fill=SOFT)
    y = top
    for k, label in enumerate(shots(name)):
        x, yy = pad + (k % 2) * (w + gap), y + (k // 2) * (h + 46)
        o.paste(Image.open(OUT / "shots" / f"{name}_{k + 1}.png").convert("RGB").resize((w, h), Image.LANCZOS), (x, yy))
        d.text((x + 2, yy + h + 5), label, font=font(24), fill=INK)
    o.paste(m, (pad, y + 2 * (h + 46) + 10))
    path = OUT / f"{name}_sheet.jpg"
    o.save(path, quality=88)
    print(path, o.size)


if __name__ == "__main__":
    for n in sys.argv[1:] or WORDS:
        main(n)
