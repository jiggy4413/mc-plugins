"""Crates logo, owner's idea (Dec 2026): the /hat chest from the Misc logo, with the hat swapped for a chest full
of real crate rewards from the resource pack (frost/aurora weapons, Winter Nova + Aurora chestplates, tokens).
Needs the built pack (python3 resource-pack/build_pack.py). Run: python3 loot_chest_logo.py
-> branding/crates/loot-chest-logo.png"""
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
        px[P(x, y)] = px[P(100, y)]
front = im.crop((0, OY + 415, im.width, im.height))   # the chest's front, pasted back over the loot

# 2. real crate rewards, from the server's resource pack (32x32 item textures)
PACK = os.path.join(BR, "..", "resource-pack", "dist", "ClassicPrison-1.21.4", "assets", "classicprison", "textures", "item")


def tex(name):
    import glob
    p = glob.glob(os.path.join(BR, "..", "resource-pack", "dist", "ClassicPrison-1.21.4", "**", "item", name + ".png"),
                  recursive=True)[0]
    return Image.open(p).convert("RGBA")


def icon(img, size, at, flip=False):
    i = img.resize((size, size), Image.NEAREST)
    if flip:
        i = i.transpose(Image.FLIP_LEFT_RIGHT)
    im.alpha_composite(outline(i, (11, 12, 14, 255), 5), P(*at))


# back to front; everything stays between the chest's sides (x 100-640) and sits in the chest
PILE = [
    ("winter/aurorasword", 240, (125, 20), True),       # crossed swords behind the middle
    ("frost/frost_sword", 240, (375, 20), False),
    ("winter/frostpickaxe", 170, (95, 95), True),       # pickaxes on both sides, heads above the armour
    ("winter/goldfrostpickaxe", 170, (475, 95), False),
    ("aurora_chestplate", 190, (110, 210), False),
    ("winter_chestplate", 190, (440, 210), False),
    ("goldwinter_chestplate", 220, (260, 180), False),
]
for name, size, at, flip in PILE:
    icon(tex(name), size, at, flip)
for (x, y, s) in [(120, 330, 80), (205, 345, 70), (480, 345, 70), (560, 330, 80)]:
    icon(cr.coin(), s, (x, y))
im.alpha_composite(front, (0, OY + 415))

out = os.path.join(BR, "crates", "loot-chest-logo.png")
im.save(out)
print("saved", out)
