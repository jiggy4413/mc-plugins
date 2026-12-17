"""Crates logo, owner's idea (Dec 2026): the open chest from the Misc logo, seen straight from the front, with a
pile of loot on top instead of the top hat: diamonds and tokens (same number, mixed), two money bags and a
diamond sword. Nothing outside the chest. Diamonds and the sword are drawn in the vanilla 16x16 item style.
Run: python3 loot_chest_logo.py -> branding/crates/loot-chest-logo.png"""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BR, "..", "resource-pack", "concepts", "store"))
import crate_rewards as cr          # noqa: E402  (pixel icons: money_bag, coin)
from crate_art3 import outline      # noqa: E402

src = Image.open(os.path.join(BR, "misc-logo.png")).convert("RGBA")
im = src.copy()
px = im.load()
OX, OY = 139, 166           # the logo's content starts here


def P(x, y):
    return OX + x, OY + y


# 1. take the hat away (rebuild the lid behind it) and drop the dark inside of the chest: straight front view
for y in range(40, 415):
    for x in range(262, 488):
        X, Y = P(x, y)
        if y < 142:
            px[X, Y] = (0, 0, 0, 0)
        elif y < 350:
            px[X, Y] = px[P(230, y)]
for y in range(350, 415):
    for x in range(-60, 700):
        px[P(x, y)] = (0, 0, 0, 0)
front = im.crop((0, OY + 415, im.width, im.height))   # the chest's front, pasted back over the loot

# 2. vanilla-style 16x16 items
O=(10,42,40,255)
def outlined(fill, col=O, diag=False):
    s=Image.new("RGBA",(16,16))
    for (x,y),c in fill.items(): s.putpixel((x,y),c)
    out=s.copy()
    for y in range(16):
        for x in range(16):
            if (x,y) in fill: continue
            nb=[(1,0),(-1,0),(0,1),(0,-1)]+([(1,1),(-1,-1),(1,-1),(-1,1)] if diag else [])
            if any((x+dx,y+dy) in fill for dx,dy in nb): out.putpixel((x,y),col)
    return out
W=(230,255,250,255); L=(161,251,232,255); M=(74,237,217,255); C=(44,205,177,255); D=(26,170,167,255); DD=(19,120,118,255)
def diamond():
    f={}
    # rhombus with flat top: rows (y, x0, x1)
    rows=[(3,6,9),(4,5,10),(5,4,11),(6,3,12),(7,2,13),(8,2,13),(9,3,12),(10,4,11),(11,5,10),(12,6,9),(13,7,8)]
    for y,a,b in rows:
        for x in range(a,b+1):
            d=(x-7.5)+(y-6.5)*0.9   # light up-left, dark down-right
            c = L if d<-4 else M if d<-1 else C if d<2.5 else D if d<5 else DD
            f[(x,y)]=c
    for p in [(5,5),(6,4),(4,6),(9,9)]: pass
    f[(5,5)]=W; f[(6,4)]=W; f[(7,4)]=W; f[(4,6)]=L; f[(10,8)]=L
    return outlined(f)
SW = [
    ".............ooo",
    "............owwo",
    "...........owlmo",
    "..........owlmo.",
    ".........owlmo..",
    "........owlmo...",
    ".......owlmo....",
    "......owlmo.....",
    ".oo..owlmo......",
    ".odoowlmo.......",
    "..oddlmo........",
    "...oddo.........",
    "...ohdgo........",
    "..oho.ogo.......",
    ".oho...oo.......",
    "opo.............",
]
def sword():
    HB=(137,103,39,255); HD=(73,54,27,255)
    pal = {"o": O, "w": W, "l": M, "m": C, "d": D, "g": DD, "h": HB, "p": D}
    s = Image.new("RGBA", (16, 16))
    for y, r in enumerate(SW):
        for x, c in enumerate(r):
            if c != ".": s.putpixel((x, y), pal[c])
    return s

def icon(img, size, at):
    i = img.resize((size, size), Image.NEAREST)
    im.alpha_composite(outline(i, (11, 12, 14, 255), 5), P(*at))


D, S, T, B = diamond(), sword(), cr.coin(), cr.money_bag()

# 3. the pile, back to front (every item stays between the chest's sides, x 100-640)
icon(B, 200, (115, 150))                      # money bag, left
icon(B, 200, (425, 150))                      # money bag, right
icon(S, 224, (205, 0))                        # diamond sword standing in the pile, hilt showing
for (img, x, y, s) in [(D, 335, 175, 125), (T, 290, 225, 95),
                       (D, 120, 285, 120), (T, 205, 280, 100), (D, 285, 265, 120), (T, 400, 285, 100),
                       (D, 470, 270, 120), (T, 545, 290, 95),
                       (T, 105, 340, 100), (D, 185, 325, 120), (T, 285, 345, 95), (D, 365, 320, 120),
                       (T, 455, 345, 95), (D, 525, 320, 120)]:
    icon(img, s, (x, y))
im.alpha_composite(front, (0, OY + 415))

out = os.path.join(BR, "crates", "loot-chest-logo.png")
im.save(out)
print("saved", out)
