"""Rank badges: a coloured box with the rank name in small white pixel letters.

Each badge is drawn at Minecraft's own pixel scale (7 px tall, the height of a capital letter) so it can go straight into the
pack as a font glyph. Run this file to make the concept sheet (concepts/rank-badges.png).
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))

# 5 px tall pixel letters (1 = white pixel)
GLYPHS = {
    "A": ["010", "101", "111", "101", "101"],
    "D": ["110", "101", "101", "101", "110"],
    "H": ["101", "101", "111", "101", "101"],
    "M": ["10001", "11011", "10101", "10001", "10001"],
    "O": ["111", "101", "101", "101", "111"],
    "W": ["10001", "10001", "10101", "11011", "10001"],
    "E": ["111", "100", "110", "100", "111"],
    "G": ["0111", "1000", "1011", "1001", "0111"],
    "I": ["111", "010", "010", "010", "111"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "N": ["1001", "1101", "1011", "1001", "1001"],
    "P": ["110", "101", "110", "100", "100"],
    "R": ["110", "101", "110", "101", "101"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
}

HEIGHT = 7      # same as a capital letter (7 px), so it never touches the rows above/below in Tab or chat
TEXT_Y = 1      # letters on rows 1..5: light top edge, letters, dark bottom edge


def hexc(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (255,)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)


def text_width(text):
    return sum(len(GLYPHS[ch][0]) for ch in text) + (len(text) - 1)


def badge(text, colour, style="bevel", colour2=None, ink=(255, 255, 255, 255)):
    """style: 'flat' (solid box), 'bevel' (rounded corners, light top edge, dark bottom edge),
    'square' (like bevel with sharp corners: the owner's pick, Dec 2026)."""
    w = text_width(text) + 6
    img = Image.new("RGBA", (w, HEIGHT), (0, 0, 0, 0))
    px = img.load()
    c1 = hexc(colour)
    c2 = hexc(colour2) if colour2 else c1
    for x in range(w):
        t = x / max(1, w - 1)
        base = tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3)) + (255,)
        for y in range(HEIGHT):
            c = base
            if style in ("bevel", "square"):
                if y == 0:
                    c = shade(base, 1.25)
                elif y == HEIGHT - 1:
                    c = shade(base, 0.6)
            elif style == "flat" and (x in (0, w - 1) or y in (0, HEIGHT - 1)):
                c = shade(base, 0.65)
            px[x, y] = c
    if style == "bevel":  # round the four corners
        for x, y in ((0, 0), (w - 1, 0), (0, HEIGHT - 1), (w - 1, HEIGHT - 1)):
            px[x, y] = (0, 0, 0, 0)
    # clean white letters
    x0 = 3
    for ch in text:
        g = GLYPHS[ch]
        for gy, row in enumerate(g):
            for gx, bit in enumerate(row):
                if bit == "1":
                    px[x0 + gx, TEXT_Y + gy] = ink
        x0 += len(g[0]) + 1
    return img


# ---------------------------------------------------------------- style "hires" (owner's pick, Dec 18 2026)
# Same 7 px tall box in game, but the picture is drawn at double resolution (14 px tall, the font shows it at 7), so
# the edges are half a game pixel thick and the letters (10 px = 5 game px, bold) fill the box. Every letter follows
# the same rules: vertical strokes 3 px, horizontal strokes 2 px, 10 px tall, 2 px between letters.
# Looks right at GUI scale 2+ (at GUI scale 1 the half pixels can't all be drawn).
# Letters drawn natively at double resolution: 10 px tall, every vertical stroke 3 px, every horizontal 2 px.
F = {}
def g(ch, *rows): F[ch] = [r.replace('.', '0').replace('#', '1') for r in rows]
B8 = "###..###"
g("O", ".######.", "########", *[B8]*6, "########", ".######.")
g("D", "#######.", "########", *[B8]*6, "########", "#######.")
g("E", "#######", "#######", "###....", "###....", "######.", "######.", "###....", "###....", "#######", "#######")
g("L", *["###...."]*8, "#######", "#######")
g("P", "#######.", "########", B8, B8, "########", "#######.", *["###....."]*4)
g("R", "#######.", "########", B8, B8, "########", "#######.", "###.###.", B8, B8, B8)
g("H", *[B8]*4, "########", "########", *[B8]*4)
g("U", *[B8]*8, "########", ".######.")
g("V", *[B8]*7, ".######.", ".######.", "..####..")
g("T", "#########", "#########", *["...###..."]*8)
g("I", *["###"]*10)
g("A", ".######.", "########", B8, B8, "########", "########", *[B8]*4)
g("N", "###...###", "####..###", "#####.###", "#########", "###.#####", "###..####", *["###...###"]*4)
M = ["###.....###", "####...####", "#####.#####", "###########", "###.###.###", "###..#..###", *["###.....###"]*4]
g("M", *M)
g("W", *reversed(M))
g("K", B8, B8, "###.###.", "######..", "#####...", "#####...", "######..", "###.###.", B8, B8)
g("G", ".#######", "########", "###.....", "###.....", "###.####", "###.####", B8, B8, "########", ".######.")


def badge_hires(text, colour):
    lw = sum(len(F[c][0]) for c in text) + 2 * (len(text) - 1)
    w = lw + 8
    w += w % 2                      # even width = whole game pixels
    img = Image.new("RGBA", (w, 14), (0, 0, 0, 0))
    px = img.load()
    c = hexc(colour)
    for x in range(w):
        for y in range(14):
            px[x, y] = shade(c, 1.25) if y == 0 else shade(c, 0.6) if y == 13 else c
    x0 = (w - lw) // 2
    for ch in text:
        for gy, row in enumerate(F[ch]):
            for gx, bit in enumerate(row):
                if bit == "1":
                    px[x0 + gx, 2 + gy] = (255, 255, 255, 255)
        x0 += len(F[ch][0]) + 2
    return img


# Colours follow the server's chat colours (VIP &b, Elite &d, Ultra &e, Kingpin &c), a little deeper than the
# chat shades so white letters stay readable.
# Lowest to highest: VIP, Elite, Ultra, Kingpin. Each has its own font character (see build_pack.py).
RANKS = [
    ("VIP", "#1FB4D6", None),
    ("ELITE", "#CC45CC", None),
    ("ULTRA", "#E0B419", None),
    ("KINGPIN", "#DD3333", None),
]

# Staff badges (chat colours: Owner &6 gold, Developer &e yellow, Admin &4 dark red, Moderator &9 blue,
# Helper &a green). Staff ladder (Dec 2026): Helper -> Moderator -> Admin.
STAFF = [
    ("OWNER", "#E8890C", None),
    ("DEVELOPER", "#E8D20F", None),    # lemon yellow, lighter than Ultra's gold
    ("MODERATOR", "#4A55E8", None),
    ("HELPER", "#2FB84A", None),
    ("ADMIN", "#A61C1C", None),
]


def sheet(path):
    scale = 8
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 18)
    styles = [("A - Flat box with a dark border", "flat", False),
              ("B - Rounded, light top edge, dark bottom edge", "bevel", False),
              ("C - Like B, but Ultra with dark letters (easier to read on yellow)", "bevel", True)]
    W, H = 1500, 120 + len(styles) * 230 + 260
    out = Image.new("RGBA", (W, H), (36, 38, 44, 255))
    d = ImageDraw.Draw(out)
    d.text((30, 25), "Rank badges - drawn at real Minecraft pixel size, shown 8x bigger", font=font, fill="white")
    y = 90
    for title, style, grad in styles:
        d.text((30, y), title, font=small, fill=(220, 220, 220))
        x = 30
        for name, col, _ in RANKS:
            ink = (60, 40, 0, 255) if grad and name == "ULTRA" else (255, 255, 255, 255)
            b = badge(name, col, style, None, ink)
            big = b.resize((b.width * scale, b.height * scale), Image.NEAREST)
            out.alpha_composite(big, (x, y + 35))
            x += big.width + 40
        y += 230
    # chat mock at 3x: badge + name, like it would sit in chat
    d.text((30, y), "In chat (3x size), style B:", font=small, fill=(220, 220, 220))
    chat = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 22)
    yy = y + 40
    for name, col, _ in RANKS:
        b = badge(name, col, "bevel")
        big = b.resize((b.width * 3, b.height * 3), Image.NEAREST)
        out.alpha_composite(big, (40, yy))
        d.text((40 + big.width + 12, yy - 1), "Juan: gg, who's mining in Z?", font=chat, fill="white")
        yy += 48
    out.save(path)


if __name__ == "__main__":
    sheet(os.path.join(HERE, "..", "rank-badges.png"))
    print("saved")
