"""Publication covers in the site template: scripts/covers/overlay.png (white torn panel, gold and black
circles, icon disc) over a real photo on the right, title at left, gold line icon in the disc.
Usage: python scripts/covers/make_pub_covers.py   (from the repo root; photos expected in scripts/covers/photos/<name>.jpg)"""
import argparse
import sys
from PIL import Image, ImageDraw, ImageFont
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
ap.parse_args()
W, H, S = 1600, 900, 3
GOLD = (200, 150, 30)
FONT = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 66)

import math
GOLD = (190, 140, 25); SW = 6   # same gold and stroke as the other covers' icons (flask, magnifier, drop)

def stroke(d, pts, s, closed=False):
    """polyline with round joins and caps, coordinates in 1600x900 space"""
    if closed: pts = pts + [pts[0]]
    P = [(x*s, y*s) for x, y in pts]
    for p, q in zip(P, P[1:]): d.line((p, q), fill=GOLD, width=SW*s)
    for x, y in P: d.ellipse((x-SW*s/2, y-SW*s/2, x+SW*s/2, y+SW*s/2), fill=GOLD)

def rrect(x0, y0, x1, y1, r, n=10):
    out = []
    for cx, cy, a0 in ((x1-r, y0+r, -90), (x1-r, y1-r, 0), (x0+r, y1-r, 90), (x0+r, y0+r, 180)):
        out += [(cx + r*math.cos(math.radians(a0+90*i/n)), cy + r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return out

def bez(p0, p1, p2, p3, n=16):
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*e for a, b, c, e in zip(p0, p1, p2, p3)) for t in [i/n for i in range(n+1)]]

CX, CY = 710, 152   # centre of the white disc's icon area; icons fit a ~78 px box like the other covers

def icon_check(d, s):   # clipboard with check
    stroke(d, rrect(CX-30, CY-30, CX+30, CY+40, 8), s, True)
    stroke(d, rrect(CX-14, CY-42, CX+14, CY-24, 5), s, True)
    stroke(d, [(CX-15, CY+6), (CX-4, CY+18), (CX+16, CY-8)], s)

def icon_eye(d, s):     # eye
    top = bez((CX-40, CY), (CX-20, CY-34), (CX+20, CY-34), (CX+40, CY)); bot = bez((CX+40, CY), (CX+20, CY+34), (CX-20, CY+34), (CX-40, CY))
    stroke(d, top + bot[1:], s, True)
    stroke(d, [(CX+13*math.cos(a/16*2*math.pi), CY+13*math.sin(a/16*2*math.pi)) for a in range(16)], s, True)

def icon_shield(d, s):  # shield with check
    r = bez((CX, CY-40), (CX+14, CY-30), (CX+30, CY-28), (CX+36, CY-26))
    r += [(CX+36, CY-26)] + bez((CX+36, CY-26), (CX+36, CY+14), (CX+22, CY+30), (CX, CY+42))[1:]
    l = [(2*CX-x, y) for x, y in reversed(r)]
    stroke(d, r + l[1:], s, True)
    stroke(d, [(CX-15, CY+2), (CX-4, CY+14), (CX+16, CY-12)], s)

def icon_wifi(d, s):    # three arcs and a dot
    for r in (18, 38, 58):
        stroke(d, [(CX+r*math.cos(math.radians(a)), CY+28+r*math.sin(math.radians(a))) for a in range(228, 313, 6)], s)
    stroke(d, [(CX, CY+28), (CX, CY+29)], s)

COVERS = [("audit-datasets", ["Auditing Labelled", "Water Datasets"], icon_check),
          ("inspect-model", ["Inspect a Model", "Before Deploying"], icon_eye),
          ("authentic-wrong", ["Authentic", "but Wrong"], icon_shield),
          ("link-for-model-life", ["Wireless Links", "for On-Device AI"], icon_wifi)]

def build(name, lines, icon):
    ph = Image.open(f"scripts/covers/photos/{name}.jpg").convert("RGB")
    r = max(W / ph.width, H / ph.height); ph = ph.resize((round(ph.width*r), round(ph.height*r)), Image.LANCZOS)
    ph = ph.crop(((ph.width-W)//2, (ph.height-H)//2, (ph.width-W)//2+W, (ph.height-H)//2+H))
    base = ph.convert("RGBA"); base.alpha_composite(Image.open("scripts/covers/overlay.png"))
    big = base.resize((W*S, H*S), Image.LANCZOS); d = ImageDraw.Draw(big); icon(d, S)
    out = big.resize((W, H), Image.LANCZOS).convert("RGB"); d = ImageDraw.Draw(out)
    y = (H - len(lines)*80)//2 + 10 + 20
    for ln in lines: d.text((70, y), ln, font=FONT, fill=(24, 24, 24)); y += 80
    out.save(f"res/pubs/{name}.jpg", quality=88)

for c in COVERS: build(*c)
print("ok")
