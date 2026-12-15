"""Covers for the 'Under review' publication cards (1600x900, same slide style as the other covers).
Right-hand art is drawn here (no stock photo): one picture per paper. Run: python scripts/make_pub_covers.py"""
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1600, 900
GOLD, INK, WHITE = (212, 160, 36), (18, 17, 22), (255, 255, 255)
F = "C:/Windows/Fonts/arialbd.ttf"

def base(title_lines, art):
    S = 2  # supersample
    im = Image.new("RGB", (W*S, H*S), (11, 13, 20)); d = ImageDraw.Draw(im)
    art(d, S)
    # white left panel with torn edge
    mask = Image.new("L", (W*S, H*S), 0); m = ImageDraw.Draw(mask)
    random.seed(7); pts = [(0, 0)]
    for y in range(0, H+1, 6):
        x = 700 + 70*math.sin(y/140) + 60*math.sin(y/37) + random.randint(-14, 14)
        pts.append((x*S, y*S))
    pts.append((0, H*S)); m.polygon(pts, fill=255)
    im.paste(Image.new("RGB", im.size, WHITE), (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.pieslice((-330*S, -330*S, 440*S, 230*S), 0, 360, fill=GOLD)
    for x0 in (80, 150): d.line((x0*S, 18*S, (x0+135)*S, 175*S), fill=WHITE, width=9*S)
    d.pieslice((-250*S, 740*S, 440*S, 1400*S), 0, 360, fill=INK)
    for (x, y, r) in ((140, 800, 9), (115, 830, 6), (215, 815, 6), (180, 860, 5), (95, 875, 5)):
        d.ellipse(((x-r)*S, (y-r)*S, (x+r)*S, (y+r)*S), fill=(240, 190, 80))
    font = ImageFont.truetype(F, 66*S); y = (H - len(title_lines)*82)//2 + 20
    for ln in title_lines:
        d.text((70*S, y*S), ln, font=font, fill=(24, 24, 24)); y += 82
    return im.resize((W, H), Image.LANCZOS)

def grid(d, S, x0=760):
    for x in range(x0, W, 60): d.line((x*S, 0, x*S, H*S), fill=(24, 28, 40), width=S)
    for y in range(0, H, 60): d.line((x0*S, y*S, W*S, y*S), fill=(24, 28, 40), width=S)

def line(d, S, pts, col, w=5): d.line([(x*S, y*S) for x, y in pts], fill=col, width=w*S, joint="curve")

def art_audit(d, S):  # labelled water series, event windows, label check
    grid(d, S); random.seed(3)
    ys = [470 + 70*math.sin(x/55) + 25*math.sin(x/13) + random.randint(-14, 14) for x in range(0, 860, 6)]
    for (a, b) in ((150, 215), (470, 600)):
        d.rectangle(((860+a)*S, 190*S, (860+b)*S-0, 760*S), fill=(78, 58, 18))
    pts = [(860 + i*6 - 100, y) for i, y in enumerate(ys) if 860 + i*6 - 100 < W]
    line(d, S, [(x, y - (80 if 860+150 <= x+100 <= 860+215 or 860+470 <= x+100 <= 860+600 else 0)) for x, y in pts], (90, 200, 220))
    for (cx, cy) in ((1150, 235), (1420, 235)):
        d.ellipse(((cx-30)*S, (cy-30)*S, (cx+30)*S, (cy+30)*S), fill=GOLD)
        d.line(((cx-13)*S, cy*S, (cx-3)*S, (cy+11)*S), fill=INK, width=7*S); d.line(((cx-3)*S, (cy+11)*S, (cx+14)*S, (cy-11)*S), fill=INK, width=7*S)
    for i, y in enumerate((680, 720, 760)): d.rounded_rectangle((900*S, y*S, (1250-i*90)*S, (y+16)*S), 8*S, fill=(48, 56, 78))

def art_xai(d, S):  # feature attribution bars + stress curve
    grid(d, S); labels = [0.92, 0.74, 0.61, 0.43, 0.30, 0.18, 0.09]
    for i, v in enumerate(labels):
        y = 150 + i*58; d.rounded_rectangle((900*S, y*S, (900+v*560)*S, (y+34)*S), 8*S, fill=GOLD if i < 3 else (90, 200, 220))
        d.rounded_rectangle((820*S, (y+6)*S, 880*S, (y+28)*S), 6*S, fill=(48, 56, 78))
    pts = [(900 + i*10, 760 - 190*(1/(1+math.exp(-(i-30)/6)))) for i in range(0, 61)]
    line(d, S, [(x, y) for x, y in pts], (240, 240, 245), 5)
    d.line((900*S, 760*S, 1500*S, 760*S), fill=(70, 78, 100), width=3*S)
    d.ellipse((1196*S, 676*S, 1224*S, 704*S), outline=GOLD, width=5*S)

def art_attack(d, S):  # true vs spoofed readings, shield
    grid(d, S); random.seed(5)
    xs = list(range(780, 1580, 8))
    true = [430 + 60*math.sin(x/70) + random.randint(-9, 9) for x in xs]
    line(d, S, list(zip(xs, true)), (90, 200, 220), 4)
    fake = [t if x < 1120 else 430 + (t-430)*0.0 + (x-1120)*0.0 for x, t in zip(xs, true)]
    line(d, S, [(x, f) for x, f in zip(xs, fake) if x >= 1100], GOLD, 6)
    d.rectangle((1120*S, 220*S, 1580*S, 700*S), fill=(40, 30, 10)) if False else None
    cx, cy = 1180, 640
    shield = [(cx, cy-110), (cx+90, cy-80), (cx+80, cy+20), (cx, cy+100), (cx-80, cy+20), (cx-90, cy-80)]
    d.polygon([(x*S, y*S) for x, y in shield], outline=GOLD, width=7*S)
    d.line(((cx-30)*S, cy*S, (cx-5)*S, (cy+28)*S), fill=GOLD, width=9*S); d.line(((cx-5)*S, (cy+28)*S, (cx+38)*S, (cy-30)*S), fill=GOLD, width=9*S)
    for x in range(1100, 1580, 40): d.line((x*S, 300*S, (x+20)*S, 300*S), fill=(120, 100, 50), width=3*S)

for name, lines, art in (("audit-datasets", ["Auditing Labelled", "Water Datasets"], art_audit),
                         ("inspect-model", ["Inspect a Model", "Before Deploying"], art_xai),
                         ("authentic-wrong", ["Authentic", "but Wrong"], art_attack)):
    base(lines, art).save(f"res/pubs/{name}.jpg", quality=88)
print("ok")
