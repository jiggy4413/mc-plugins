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
DIAMOND = [
    "................",
    "................",
    "................",
    "....oooooooo....",
    "...owwllllmmo...",
    "..owllwllllmdo..",
    ".owllllwllllmdo.",
    ".oddmmmmmmmmddo.",
    "..odmlllllmmdo..",
    "...odmlllmmdo...",
    "....odmllmdo....",
    ".....odmmdo.....",
    "......oddo......",
    ".......oo.......",
    "................",
    "................",
]
SWORD = [
    ".............ooo",
    "............owwo",
    "...........owlmo",
    "..........owlmo.",
    ".........owlmo..",
    "........owlmo...",
    ".......owlmo....",
    "..oo..owlmo.....",
    "..ogooowlmo.....",
    "...ogowlmo......",
    "....oggmo.......",
    "....ohggo.......",
    "...ohoogo.......",
    "..ohoo.oo.......",
    "oppoo...........",
    "ooo.............",
]
PAL = {"o": (14, 40, 40), "w": (224, 255, 250), "l": (96, 236, 219), "m": (40, 196, 178), "d": (20, 130, 125),
       "g": (24, 150, 140), "h": (104, 74, 40), "p": (24, 150, 140)}


def sprite(rows):
    s = Image.new("RGBA", (16, 16))
    for y, r in enumerate(rows):
        for x, c in enumerate(r):
            if c != ".":
                s.putpixel((x, y), PAL[c] + (255,))
    return s


def icon(img, size, at):
    i = img.resize((size, size), Image.NEAREST)
    im.alpha_composite(outline(i, (11, 12, 14, 255), 5), P(*at))


D, S, T, B = sprite(DIAMOND), sprite(SWORD), cr.coin(), cr.money_bag()

# 3. the pile, back to front (every item stays between the chest's sides, x 100-640)
icon(S, 256, (215, 0))                       # diamond sword standing in the pile
icon(B, 200, (115, 150))                      # money bag, left
icon(B, 200, (425, 150))                      # money bag, right
for (img, x, y, s) in [(D, 335, 175, 125), (T, 250, 235, 100),
                       (D, 120, 285, 120), (T, 205, 280, 100), (D, 285, 265, 120), (T, 400, 285, 100),
                       (D, 470, 270, 120), (T, 545, 290, 95),
                       (T, 105, 340, 100), (D, 185, 325, 120), (T, 285, 345, 95), (D, 365, 320, 120),
                       (T, 455, 345, 95), (D, 525, 320, 120)]:
    icon(img, s, (x, y))
im.alpha_composite(front, (0, OY + 415))

out = os.path.join(BR, "crates", "loot-chest-logo.png")
im.save(out)
print("saved", out)
