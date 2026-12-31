"""The key pictures of uber_film.py as one sheet a move: python tools/uber_join.py <folder> <board|skis> <moves...>"""
import re, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import uber_moves as M
out, gear = Path(sys.argv[1]), sys.argv[2]; W, H, L, T = 760, 620, 190, 84; font = lambda n: ImageFont.truetype("arialbd.ttf", n)
src = (Path(__file__).resolve().parents[1] / "page/src/tricks.ts").read_text(encoding="utf-8"); film = (Path(__file__).with_name("uber_film.py")).read_text(encoding="utf-8")
for num in map(int, sys.argv[3:]):
    name = {**M.MOVES, **M.SLED}[num][0]; secs = float(re.search(rf'name: "{name}".*?seconds: ([\d.]+)', src)[1]); key = [float(k) for k in re.search(rf"\b{num}: \(([\d., ]+)\)", film)[1].split(",")]
    s = Image.new("RGB", (L + 4 * W, T + 3 * H), (24, 30, 40)); d = ImageDraw.Draw(s); d.text((24, 20), f"{name}  ({gear}, {secs} s)", font=font(40), fill="white")
    for i, k in enumerate(key): d.text((L + i * W + W - 150, 32), f"{k * secs:.2f} s", font=font(30), fill=(160, 200, 240))
    for r, (tag, words) in enumerate((("side", "Others,\nfrom 8 m"), ("vr", "Others,\nrider in VR,\nown hands\nhanging down"), ("own", "The rider's\nown eyes"))):
        d.text((16, T + r * H + 20), words, font=font(26), fill=(210, 222, 236))
        for i in range(4): s.paste(Image.open(out / f"k{num}_{gear}_{tag}{i}.png").convert("RGB").resize((W - 6, H - 6)), (L + i * W, T + r * H))
    s.save(out / f"{name.replace(' ', '_')}_{gear}.jpg", quality=88); print(out / f"{name.replace(' ', '_')}_{gear}.jpg")
