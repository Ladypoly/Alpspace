"""Contact sheet: python hub_contact.py out.jpg cell_width cols file..."""
import sys, os
from PIL import Image, ImageDraw
out, w, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]; ims = []
for f in fs: i = Image.open(f).convert('RGB'); i = i.resize((w, max(1, i.height * w // i.width)), Image.LANCZOS); ImageDraw.Draw(i).text((6, 4), os.path.basename(f), fill=(255, 0, 255)); ims.append(i)
rows = [ims[i:i + c] for i in range(0, len(ims), c)]; H = sum(max(i.height for i in r) for r in rows); S = Image.new('RGB', (w * c, H)); y = 0
for r in rows:
    for k, i in enumerate(r): S.paste(i, (k * w, y))
    y += max(i.height for i in r)
S.save(out, quality=88); print(out, S.size)
