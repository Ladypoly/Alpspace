"""Runaway Express' trim sheet: the Village's, with a departure board in place of the second picture and a corner of plain lamp light."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
im = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
k = im.width // 1024
b = Image.new("RGBA", (256 * k, 256 * k), (16, 17, 20, 0))
d = ImageDraw.Draw(b)
F = lambda s, bold=True: ImageFont.truetype("C:/Windows/Fonts/" + ("consolab.ttf" if bold else "consola.ttf"), s * k)
d.rectangle((0, 0, 256 * k, 44 * k), fill=(150, 26, 18, 90))
d.text((128 * k, 23 * k), "DEPARTURES", font=F(30), fill=(255, 244, 220, 255), anchor="mm")
for i, (t, n, late) in enumerate((("10:04", "ABYSS", 0), ("10:12", "WHITEOUT", 0), ("10:20", "EMBER", 1), ("10:27", "VILLAGE", 0), ("NOW", "DOWNHILL", 0))):
    y = (70 + i * 36) * k
    d.rectangle((8 * k, y - 15 * k, 248 * k, y + 15 * k), fill=(26, 27, 32, 0))
    d.text((14 * k, y), t, font=F(22), fill=(255, 196, 60, 230), anchor="lm")
    d.text((92 * k, y), n, font=F(22), fill=(255, 92, 60, 230) if late else (255, 232, 180, 230), anchor="lm")
d.rectangle((0, 238 * k, 20 * k, 256 * k), fill=(255, 240, 214, 255))
im.paste(b, (256 * k, 0))
im.save(ROOT / "Assets/Alpspace/Rails/Trim.png")
im.crop((0, 0, 1024 * k, 256 * k)).convert("RGB").save(ROOT / "output/rails_trim.jpg")
