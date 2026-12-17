"""Crates logo, owner's idea (Dec 2026): the open chest from the Misc logo, with loot spilling out instead of the
top hat (diamond, money bag, coins, a sword). Run: python3 loot_chest_logo.py -> branding/crates/loot-chest-logo.png"""
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BR, "..", "resource-pack", "concepts", "store"))
import crate_rewards as cr          # noqa: E402  (pixel icons: gem, money_bag, coin, sword)
from crate_art3 import outline      # noqa: E402

src = Image.open(os.path.join(BR, "misc-logo.png")).convert("RGBA")
im = src.copy()
px = im.load()
OX, OY = 139, 166           # the logo's content starts here


def P(x, y):
    return OX + x, OY + y


# 1. take the hat away: rebuild the lid behind it from the wood next to it, and the dark inside of the chest
for y in range(40, 415):
    for x in range(262, 488):
        X, Y = P(x, y)
        if y < 142:
            px[X, Y] = (0, 0, 0, 0)
        elif y < 350:
            px[X, Y] = px[P(230, y)]
for y in range(350, 415):
    for x in range(186, 556):
        X, Y = P(x, y)
        px[X, Y] = px[P(100, y)]
front = im.crop((0, OY + 415, im.width, im.height))   # the chest's front, pasted back over the loot

# 2. loot (same 32x32 pixel icons as the store pictures, outlined like the rest of the logo)
def icon(img, size, at, flip=False, rot=0):
    i = img.resize((size, size), Image.NEAREST)
    if flip:
        i = i.transpose(Image.FLIP_LEFT_RIGHT)
    if rot:
        i = i.rotate(rot, resample=Image.NEAREST, expand=True)
    im.alpha_composite(outline(i, (11, 12, 14, 255), 5), P(*at))


# back of the pile, inside the chest (everything stays between the lid's sides, x 110-640)
icon(cr.sword("#7FE3F2", "#D9FBFF", "#3D3A46", "#6B4423"), 230, (390, 95))       # sword standing up at the back
icon(cr.money_bag(), 150, (455, 205))                                              # second money bag, right
icon(cr.gem("#7CFFA8", "#22B35A"), 120, (500, 250))                                # emerald
icon(cr.gem(), 150, (120, 215))                                                    # diamond, left
icon(cr.gem("#FF9AAA", "#D42A3C"), 110, (230, 235))                                # ruby
icon(cr.money_bag(), 200, (285, 175))                                              # big money bag, centre top
# a heap of coins filling the top of the chest
for (x, y, s) in [(115, 320, 85), (175, 300, 90), (245, 300, 85), (320, 315, 80), (395, 300, 90),
                  (470, 300, 85), (540, 315, 90), (580, 325, 75), (210, 340, 75), (440, 345, 75),
                  (140, 355, 70), (520, 355, 70), (300, 350, 70), (370, 355, 70)]:
    icon(cr.coin(), s, (x, y))
im.alpha_composite(front, (0, OY + 415))
# spilling over the front edge and onto the ground (drawn over the front, never over the lock)
for (x, y, s) in [(150, 385, 70), (225, 395, 60), (470, 390, 65), (555, 385, 70), (-5, 610, 75), (60, 650, 55),
                  (680, 620, 70), (640, 655, 55)]:
    icon(cr.coin(), s, (x, y))
icon(cr.gem(), 80, (610, 560))
icon(cr.gem("#7CFFA8", "#22B35A"), 70, (25, 560))

out = os.path.join(BR, "crates", "loot-chest-logo.png")
im.save(out)
print("saved", out)
