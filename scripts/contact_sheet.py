"""Контактный лист первых экранов: N PNG → одна картинка шириной 1440, по умолчанию 2 колонки (2×2 = 1440×900).
--cols 4 для 10–15 сайтов из find_refs.py: 12 экранов дают 1440×675, иначе лист 2×6 ужимается при чтении сильнее, чем 4×3.
--frame 390x844 для мобильных кадров: без него кроп 1440×900 оставлял узкую полосу кадра на пустом поле.
Один Read такого листа ≈ одна картинка; полный full-page PNG 1440×4000 — в 4–5 раз дороже и не влезает в один взгляд."""
import sys
from PIL import Image, ImageDraw
args = sys.argv[1:]
cols, fw, fh = 2, 1440, 900
while args[:1] in (["--cols"], ["--frame"]):
    if args[0] == "--cols":
        cols = int(args[1])
    else:
        fw, fh = (int(v) for v in args[1].lower().split("x"))
    args = args[2:]
files, out = args[:-1], args[-1]
if not files:
    sys.exit("usage: contact_sheet.py [--cols N] [--frame WxH] a.png b.png ... sheet.png")
w = 1440 // cols
h = round(w * fh / fw)
rows = (len(files) + cols - 1) // cols
sheet = Image.new("RGB", (w * cols, h * rows), "white")
for i, f in enumerate(files):
    src = Image.open(f).convert("RGB")
    hero = Image.new("RGB", (fw, fh), "white")  # кадр меньше рамки дополняется белым, а не чёрным
    hero.paste(src.crop((0, 0, min(fw, src.width), min(fh, src.height))), (0, 0))
    hero.save(f.rsplit(".", 1)[0] + "-hero.png")  # полный кроп для проверки вердикта
    im = hero.resize((w, h))
    label = f.split("/")[-1].rsplit(".", 1)[0][:14]
    d = ImageDraw.Draw(im); d.rectangle((0, 0, 8 + 7 * len(label), 28), fill="white"); d.text((8, 6), label, fill="black")
    sheet.paste(im, ((i % cols) * w, (i // cols) * h))
sheet.save(out); print(out, sheet.size)
