"""Crates tab logo in the style of the key logos (branding/crates/*-key-logo.png): built from the Legendary key
logo, key + banner recoloured, five stars (one per crate tier), banner text CRATES.
Run: python3 crates_logo.py -> branding/crates/crates-logo.png"""
import colorsys
import os
import sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
BR = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(BR, "..", "resource-pack", "concepts", "store"))
from crate_art2 import PIXFONT  # noqa: E402

NEW_HUE = 272 / 360.0   # purple
src = Image.open(os.path.join(BR, "crates", "legendary-key-logo.png")).convert("RGBA")
im = src.copy()
px = im.load()
W, H = im.size

# 1. orange key + banner -> purple (stars, sparkles and letters are yellow/cream and keep their colour)
for y in range(H):
    for x in range(W):
        r, g, b, a = px[x, y]
        if a == 0:
            continue
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        in_key = 150 <= x <= 870 and 330 <= y <= 630 and not (x > 845 and y > 580)   # skip the sparkles
        if (0.01 <= h <= 0.105 and s > 0.35 and y > 290) or (in_key and 0.01 <= h <= 0.16 and s > 0.2):
            nr, ng, nb = colorsys.hsv_to_rgb(NEW_HUE, min(1, s * 0.95), v)
            px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)

# 2. clear the old word inside the banner (keep the dark gradient, row by row)
for y in range(664, 789):
    bg = px[112, y]
    for x in range(112, 906):
        px[x, y] = bg

# 3. new word in the same blocky lettering (cream top -> peach bottom, dark shadow)
U = 14
text = "CRATES"
widths = [len(PIXFONT[c][0]) for c in text]
total = sum(w * U for w in widths) + U * (len(text) - 1)
x0 = (112 + 906) // 2 - total // 2
y0 = 678
top, bot, shadow = (255, 242, 204), (240, 170, 110), (60, 20, 90)
for c, w in zip(text, widths):
    g = PIXFONT[c]
    for gy, row in enumerate(g):
        for gx, bit in enumerate(row):
            if bit != "1":
                continue
            for yy in range(U):
                for xx in range(U):
                    X, Y = x0 + gx * U + xx + 5, y0 + gy * U + yy + 5
                    if px[X, Y][:3] != top:
                        px[X, Y] = shadow + (255,)
    for gy, row in enumerate(g):
        f = gy / 6
        col = tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3)) + (255,)
        for gx, bit in enumerate(row):
            if bit == "1":
                for yy in range(U):
                    for xx in range(U):
                        px[x0 + gx * U + xx, y0 + gy * U + yy] = col
    x0 += (w + 1) * U

# 4. five stars instead of four (one per crate tier)
star = src.crop((260, 183, 260 + 116, 183 + 112))
bbox = star.getbbox()
star = star.crop(bbox)
for y in range(183, 183 + 112):
    for x in range(200, 830):
        px[x, y] = (0, 0, 0, 0)
gap = 10
row_w = 5 * star.width + 4 * gap
sx = (W - row_w) // 2
for i in range(5):
    im.alpha_composite(star, (sx + i * (star.width + gap), 183 + bbox[1]))

out = os.path.join(BR, "crates", "crates-logo.png")
im.save(out)
print("saved", out)
