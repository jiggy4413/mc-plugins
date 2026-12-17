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


icon(cr.sword("#7FE3F2", "#D9FBFF", "#3D3A46", "#6B4423"), 230, (330, 120))     # sword sticking up, back
icon(cr.coin(), 120, (470, 280))                                                  # coin right
icon(cr.gem(), 170, (150, 220))                                                   # diamond left
icon(cr.money_bag(), 210, (270, 205))                                             # money bag centre
icon(cr.coin(), 100, (195, 330))                                                  # coin front left
icon(cr.gem(), 110, (430, 330))                                                   # small diamond front right
im.alpha_composite(front, (0, OY + 415))

out = os.path.join(BR, "crates", "loot-chest-logo.png")
im.save(out)
print("saved", out)
