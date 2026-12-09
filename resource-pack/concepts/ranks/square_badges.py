"""Square-cornered rank badge ideas (concept sheet: concepts/rank-badges-square.png).

All 8 px tall (one text line), same colours as badges.py.
  S1  the current badge with sharp square corners
  S2  sharp corners + a 1 px dark outline all round
  S3  a small square tile with the rank's first letter (8x8)
  S4  a small square tile with an icon: VIP star, Elite gem, Ultra bolt, Kingpin crown (8x8)
  S5  icon tile joined to the name (tile + name in one badge)
"""
import os
from PIL import Image, ImageDraw, ImageFont
import badges as B

HERE = os.path.dirname(os.path.abspath(__file__))
H = B.HEIGHT  # 8

# 5 px wide icons (1 = white), centred in the 8x8 tile
ICONS = {
    "VIP": ["00100", "00100", "11111", "01110", "01010"],     # star
    "ELITE": ["01110", "11111", "01110", "00100"],            # gem
    "ULTRA": ["00110", "01100", "11110", "00110", "01100"],   # lightning bolt
    "KINGPIN": ["10101", "10101", "11111", "11111"],          # crown
}


def _box(w, colour, outline=False):
    img = Image.new("RGBA", (w, H), (0, 0, 0, 0))
    px = img.load()
    base = B.hexc(colour)
    for x in range(w):
        for y in range(H):
            c = base
            if y == 0:
                c = B.shade(base, 1.25)
            elif y == H - 1:
                c = B.shade(base, 0.6)
            if outline and (x in (0, w - 1) or y in (0, H - 1)):
                c = B.shade(base, 0.45)
            px[x, y] = c
    return img


def _letters(img, text, x0, y0=1):
    px = img.load()
    for ch in text:
        g = B.GLYPHS[ch]
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    px[x0 + gx, y0 + gy] = (255, 255, 255, 255)
        x0 += len(g[0]) + 1


def sharp(text, colour, outline=False):
    w = B.text_width(text) + 6
    img = _box(w, colour, outline)
    _letters(img, text, 3, 2 if outline else 1)
    return img


def letter_tile(text, colour):
    img = _box(8, colour, outline=True)
    g = B.GLYPHS[text[0]]
    _letters(img, text[0], (8 - len(g[0])) // 2, 2)
    return img


def icon_tile(text, colour, size=8):
    img = _box(size, colour, outline=True)
    px = img.load()
    icon = ICONS[text]
    top = 2 if len(icon) < 5 else 1
    for y, row in enumerate(icon):
        for x, bit in enumerate(row):
            if bit == "1":
                px[1 + x + (size - 7) // 2 + 1, top + y] = (255, 255, 255, 255)
    return img


def icon_and_name(text, colour):
    tile = icon_tile(text, colour)
    name = sharp(text, colour)
    dark = B.shade(B.hexc(colour), 0.45)
    img = Image.new("RGBA", (tile.width + name.width, H), (0, 0, 0, 0))
    img.alpha_composite(name, (tile.width, 0))
    img.alpha_composite(tile, (0, 0))
    # outline the whole thing so it reads as one badge
    px = img.load()
    for x in range(img.width):
        px[x, 0] = B.shade(B.hexc(colour), 1.25) if x >= tile.width else px[x, 0]
    for x in range(img.width):
        px[x, H - 1] = dark
    for y in range(H):
        px[img.width - 1, y] = dark
    return img


def sheet(path):
    scale = 8
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    chat = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)
    rows = [
        ("S1 - Current badge, sharp square corners", lambda n, c: sharp(n, c)),
        ("S2 - Sharp corners with a dark outline", lambda n, c: sharp(n, c, outline=True)),
        ("S3 - Small square tile, first letter only", letter_tile),
        ("S4 - Small square tile with an icon (star, gem, bolt, crown)", icon_tile),
        ("S5 - Icon tile + name together", icon_and_name),
    ]
    W, H2 = 1500, 90 + len(rows) * 165 + 240
    out = Image.new("RGBA", (W, H2), (36, 38, 44, 255))
    d = ImageDraw.Draw(out)
    d.text((30, 25), "Square rank badges - real Minecraft pixel size, shown 8x bigger", font=font, fill="white")
    y = 85
    for title, fn in rows:
        d.text((30, y), title, font=small, fill=(220, 220, 220))
        x = 30
        for name, col, _ in B.RANKS:
            b = fn(name, col)
            big = b.resize((b.width * scale, b.height * scale), Image.NEAREST)
            out.alpha_composite(big, (x, y + 32))
            x += big.width + 36
        y += 165
    d.text((30, y), "In chat (3x size): S2, S4 and S5", font=small, fill=(220, 220, 220))
    yy = y + 40
    for fn in (lambda n, c: sharp(n, c, True), icon_tile, icon_and_name):
        name, col, _ = B.RANKS[3]
        b = fn(name, col)
        big = b.resize((b.width * 3, b.height * 3), Image.NEAREST)
        d.text((40, yy - 2), "Juan", font=chat, fill="white")
        out.alpha_composite(big, (40 + 70, yy))
        d.text((40 + 70 + big.width + 10, yy - 2), ": gg, who's mining in Z?", font=chat, fill="white")
        yy += 50
    out.save(path)


if __name__ == "__main__":
    sheet(os.path.join(HERE, "..", "rank-badges-square.png"))
    print("saved")
