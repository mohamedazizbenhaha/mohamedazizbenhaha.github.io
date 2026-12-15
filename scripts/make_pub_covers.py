"""Publication covers in the site template: scripts/cover_template/overlay.png (white torn panel, gold and black
circles, icon disc) over a real photo on the right, title at left, gold line icon in the disc.
Usage: python scripts/make_pub_covers.py   (photos expected in scripts/cover_template/photos/<name>.jpg)"""
import sys
from PIL import Image, ImageDraw, ImageFont
W, H, S = 1600, 900, 3
GOLD = (200, 150, 30)
FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 66)

def icon_check(d, s):   # clipboard with check
    d.rounded_rectangle((683*s, 105*s, 737*s, 190*s), 6*s, outline=GOLD, width=5*s)
    d.rectangle((697*s, 98*s, 723*s, 112*s), fill=GOLD)
    d.line((694*s, 148*s, 705*s, 160*s), fill=GOLD, width=5*s); d.line((705*s, 160*s, 727*s, 132*s), fill=GOLD, width=5*s)

def icon_eye(d, s):     # eye
    d.arc((672*s, 118*s, 748*s, 182*s), 200, 340, fill=GOLD, width=5*s); d.arc((672*s, 118*s, 748*s, 182*s), 20, 160, fill=GOLD, width=5*s)
    d.ellipse((697*s, 135*s, 723*s, 161*s), outline=GOLD, width=5*s)

def icon_shield(d, s):  # shield with check
    pts = [(710, 100), (745, 113), (741, 150), (710, 188), (679, 150), (675, 113)]
    d.polygon([(x*s, y*s) for x, y in pts], outline=GOLD, width=5*s)
    d.line((694*s, 144*s, 706*s, 157*s), fill=GOLD, width=5*s); d.line((706*s, 157*s, 727*s, 128*s), fill=GOLD, width=5*s)

COVERS = [("audit-datasets", ["Auditing Labelled", "Water Datasets"], icon_check),
          ("inspect-model", ["Inspect a Model", "Before Deploying"], icon_eye),
          ("authentic-wrong", ["Authentic", "but Wrong"], icon_shield)]

def build(name, lines, icon):
    ph = Image.open(f"scripts/cover_template/photos/{name}.jpg").convert("RGB")
    r = max(W / ph.width, H / ph.height); ph = ph.resize((round(ph.width*r), round(ph.height*r)), Image.LANCZOS)
    ph = ph.crop(((ph.width-W)//2, (ph.height-H)//2, (ph.width-W)//2+W, (ph.height-H)//2+H))
    base = ph.convert("RGBA"); base.alpha_composite(Image.open("scripts/cover_template/overlay.png"))
    big = base.resize((W*S, H*S), Image.LANCZOS); d = ImageDraw.Draw(big); icon(d, S)
    out = big.resize((W, H), Image.LANCZOS).convert("RGB"); d = ImageDraw.Draw(out)
    y = (H - len(lines)*80)//2 + 10 + 20
    for ln in lines: d.text((70, y), ln, font=FONT, fill=(24, 24, 24)); y += 80
    out.save(f"res/pubs/{name}.jpg", quality=88)

for c in COVERS: build(*c)
print("ok")
