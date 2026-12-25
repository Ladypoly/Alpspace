"""The Frozen Wave's trim sheet: the Village's, with the broken ship's name plate in place of the second picture and a corner of plain lamp light."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[2]
im = Image.open(ROOT / "Assets/Alpspace/Village/Trim.png").convert("RGBA")
k = im.width // 1024
b = Image.new("RGBA", (256 * k, 256 * k), (22, 44, 66, 0))
d = ImageDraw.Draw(b)
F = lambda s: ImageFont.truetype("C:/Windows/Fonts/ariblk.ttf", s * k)
d.rectangle((0, 0, 256 * k, 12 * k), fill=(232, 236, 238, 0))
d.rectangle((0, 226 * k, 256 * k, 256 * k), fill=(150, 34, 26, 0))
d.text((128 * k, 96 * k), "MARY", font=F(64), fill=(240, 242, 240, 40), anchor="mm")
d.text((128 * k, 160 * k), "BLIZZARD", font=F(42), fill=(240, 242, 240, 40), anchor="mm")
d.text((128 * k, 204 * k), "PORT ALP", font=F(20), fill=(240, 242, 240, 20), anchor="mm")
r = np = __import__("random").Random(4)
for _ in range(26):  # rust runs down from the edge
    x, y, l = r.randrange(256 * k), r.randrange(10, 150) * k, r.randrange(20, 80) * k
    s = Image.new("RGBA", b.size, (0, 0, 0, 0))
    ImageDraw.Draw(s).rectangle((x, y, x + r.randrange(1, 4) * k, y + l), fill=(120, 66, 34, 90))
    a = b.getchannel("A")
    b = Image.alpha_composite(b.convert("RGB").convert("RGBA"), s)
    b.putalpha(a)
ImageDraw.Draw(b).rectangle((0, 238 * k, 20 * k, 256 * k), fill=(255, 240, 214, 255))
im.paste(b, (256 * k, 0))
im.save(ROOT / "Assets/Alpspace/Wave/Trim.png")
