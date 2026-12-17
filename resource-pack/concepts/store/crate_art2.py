"""Store crate pictures, second round: detailed crate (planks, metal corners, gem lock) + three title styles.
Run: python3 crate_art2.py -> concepts/store-crates-v2.png (style sheet)."""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 512
PX = 72
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
ARCHIVO = "/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf"


def hexc(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (255,)


def mix(a, b, f):
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3)) + (255,)


# name, wood/body, metal, gem, bg top, bg bottom, title colours
CRATES = {
    "classic": ("CLASSIC", "#B9772F", "#E8C04A", "#FFE34D", "#4A2E0E", "#1A1006", ("#FFF1A8", "#FFB22E")),
    "mega": ("MEGA", "#2F86C4", "#D9F3FF", "#5CF0FF", "#0E3552", "#06131F", ("#D6F7FF", "#4CC3F5")),
    "legendary": ("LEGENDARY", "#9E2424", "#F2C230", "#FF5A3C", "#4A0D0D", "#1A0505", ("#FFE7A0", "#FF8A2E")),
    "winter": ("WINTER", "#BFD9EC", "#F4FBFF", "#6FD0FF", "#1C3D63", "#0A1626", ("#FFFFFF", "#8FD8FF")),
    "valentines": ("VALENTINES", "#C2406E", "#FFD1E1", "#FF3B7A", "#4A0F27", "#1C060F", ("#FFE3EE", "#FF5C96")),
    "mythological": ("MYTHOLOGICAL", "#1F2C55", "#E0B040", "#F2CF63", "#17213F", "#070B16", ("#FFF0B8", "#E0A62C")),
}

# ---------------------------------------------------------------- pixel font (Minecraft-like, 5x7)
PIXFONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01111", "10000", "10000", "10000", "10000", "10000", "01111"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "11110", "10000", "10000", "10000", "11111"],
    "G": ["01111", "10000", "10000", "10011", "10001", "10001", "01110"],
    "H": ["10001", "10001", "11111", "10001", "10001", "10001", "10001"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
    "K": ["10001", "10010", "11100", "10010", "10001", "10001", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "11110", "10000", "10000", "10000", "10000"],
    "R": ["11110", "10001", "11110", "10001", "10001", "10001", "10001"],
    "S": ["01111", "10000", "01110", "00001", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10001", "10101", "11011", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "+": ["000", "010", "111", "010", "000", "000", "000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def pixel_text(text, scale, c1, c2, outline=(16, 16, 22, 255)):
    """Blocky Minecraft-style title: gradient fill, 1-pixel dark outline, drop shadow."""
    w = sum(len(PIXFONT[ch][0]) + 1 for ch in text) + 3
    h = 7 + 4
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    x0 = 2
    pts = []
    for ch in text:
        g = PIXFONT[ch]
        for y, row in enumerate(g):
            for x, bit in enumerate(row):
                if bit == "1":
                    pts.append((x0 + x, 2 + y))
        x0 += len(g[0]) + 1
    a, b = hexc(c1), hexc(c2)
    for (x, y) in pts:  # shadow
        for dx, dy in ((1, 1), (2, 2)):
            px[x + dx - 1 + 1, y + dy] = (0, 0, 0, 140) if px[x + dx, y + dy][3] == 0 else px[x + dx, y + dy]
    for (x, y) in pts:  # outline
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                px[x + dx, y + dy] = outline
    for (x, y) in pts:
        px[x, y] = mix(a, b, (y - 2) / 6)
    return im.resize((w * scale, h * scale), Image.NEAREST)


def font_text(text, font, size, c1, c2, tracking=0):
    f = ImageFont.truetype(font, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    bb = tmp.textbbox((0, 0), text, font=f)
    w, h = bb[2] - bb[0] + 40, bb[3] - bb[1] + 40
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    org = (20 - bb[0], 20 - bb[1])
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((org[0] + 3, org[1] + 6), text, font=f, fill=(0, 0, 0, 170), stroke_width=6,
                            stroke_fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(2)))
    d.text(org, text, font=f, fill=(16, 16, 22, 255), stroke_width=6, stroke_fill=(16, 16, 22, 255))
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).text(org, text, font=f, fill=255)
    grad = Image.new("RGBA", im.size)
    gd = ImageDraw.Draw(grad)
    a, b = hexc(c1), hexc(c2)
    for y in range(h):
        gd.line([(0, y), (w, y)], fill=mix(a, b, min(1, max(0, (y - 20) / max(1, h - 40)))))
    im.paste(grad, (0, 0), mask)
    return im


# ---------------------------------------------------------------- the crate
def crate(wood, metal, gem, snow=False):
    im = Image.new("RGBA", (PX, PX), (0, 0, 0, 0))
    px = im.load()
    W, M, G = hexc(wood), hexc(metal), hexc(gem)
    N, H = 28, 30
    cx, top = 36, 4

    def put(x, y, c):
        if 0 <= x < PX and 0 <= y < PX:
            px[x, y] = c

    def grain(u, v, base, f):
        plank = v // 6
        c = shade(base, f * (1.0 + 0.05 * ((plank * 7 + u // 5) % 3 - 1)))
        if v % 6 == 0:
            c = shade(base, f * 0.62)  # gap between planks
        elif (u * 3 + plank * 11) % 13 == 0:
            c = shade(base, f * 0.85)  # grain fleck
        return c

    # top: planks running one way, metal rim
    for v in range(N):
        for u in range(N):
            x = cx + u - v
            y = top + (u + v) // 2
            rim = u < 2 or v < 2 or u > N - 3 or v > N - 3
            c = shade(M, 1.05) if rim else grain(v, u, W, 1.22)
            if snow and not rim and (u * 5 + v * 3) % 7 != 0:
                c = (250, 253, 255, 255)
            put(x, y, c)
            put(x - 1, y, c)
    # sides
    for u in range(N):
        for v in range(H):
            corner_l = u < 3 or v < 2 or v > H - 3
            corner_r = u > N - 4 or v < 2 or v > H - 3
            band = v in (12, 13)
            cl = shade(M, 0.95) if (corner_l or band) else grain(u, v, W, 1.0)
            cr = shade(M, 0.72) if (corner_r or band) else grain(u, v, W, 0.74)
            # rivets on the metal corners
            if (u == 1 and v % 7 == 4) or (band and u % 7 == 3):
                cl = shade(M, 1.3)
            if (u == N - 2 and v % 7 == 4) or (band and u % 7 == 3):
                cr = shade(M, 1.05)
            put(cx - N + u, top + N // 2 + u // 2 + v, cl)
            put(cx + u, top + N - 1 - (u + 1) // 2 + v, cr)
    # gem lock on the front, on the band: metal plate + glowing gem
    pu, pv = N // 2 - 4, 9
    for u in range(8):
        for v in range(9):
            edge = u in (0, 7) or v in (0, 8)
            c = shade(M, 0.8) if edge else shade(M, 1.15)
            put(cx - N + pu + u, top + N // 2 + (pu + u) // 2 + pv + v, c)
    for (u, v, f) in [(3, 3, 1.35), (4, 3, 1.2), (3, 4, 1.0), (4, 4, 0.85), (2, 4, 1.1), (5, 4, 0.9), (3, 5, 0.8),
                      (4, 5, 0.7)]:
        put(cx - N + pu + u, top + N // 2 + (pu + u) // 2 + pv + v, shade(G, f))
    if snow:
        for u in range(N):
            if u % 3 != 2:
                put(cx - N + u, top + N // 2 + u // 2, (255, 255, 255, 255))
                put(cx + u, top + N - 1 - (u + 1) // 2, (240, 248, 255, 255))
    return im


def gem_glow(img, gem, at, r=60, a=150):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((at[0] - r, at[1] - r, at[0] + r, at[1] + r), fill=hexc(gem, a))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r // 2)))


# ---------------------------------------------------------------- three layouts
def style_a(key):
    """A: card with a dark gradient, light rays, crate, tall condensed title on a ribbon."""
    name, wood, metal, gem, top, bot, tc = CRATES[key]
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    card = Image.new("RGBA", (SIZE, SIZE))
    cd = ImageDraw.Draw(card)
    a, b = hexc(top), hexc(bot)
    for y in range(SIZE):
        cd.line([(0, y), (SIZE, y)], fill=mix(a, b, y / SIZE))
    rays = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for i in range(16):
        ang = i * math.pi / 8
        p = [(256, 210), (256 + 520 * math.cos(ang - 0.09), 210 + 520 * math.sin(ang - 0.09)),
             (256 + 520 * math.cos(ang + 0.09), 210 + 520 * math.sin(ang + 0.09))]
        rd.polygon(p, fill=hexc(tc[1], 22))
    card.alpha_composite(rays)
    mask = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), 48, fill=255)
    img.paste(card, (0, 0), mask)
    ImageDraw.Draw(img).rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), 48, outline=hexc(tc[1], 200), width=5)
    gem_glow(img, gem, (256, 200), 110, 90)
    c = crate(wood, metal, gem, key == "winter").resize((PX * 5, PX * 5), Image.NEAREST)
    img.alpha_composite(c, ((SIZE - c.width) // 2, 30))
    t = font_text(name, ANTON, 86, tc[0], tc[1])
    img.alpha_composite(t, ((SIZE - t.width) // 2, 372))
    return img


def style_b(key):
    """B: transparent, crate + blocky Minecraft-style pixel title."""
    name, wood, metal, gem, top, bot, tc = CRATES[key]
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    gem_glow(img, gem, (256, 210), 140, 110)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((120, 352, 392, 402), fill=(0, 0, 0, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    c = crate(wood, metal, gem, key == "winter").resize((PX * 5, PX * 5), Image.NEAREST)
    img.alpha_composite(c, ((SIZE - c.width) // 2, 20))
    scale = 7 if len(name) <= 7 else (6 if len(name) <= 9 else 5)
    t = pixel_text(name, scale, tc[0], tc[1])
    img.alpha_composite(t, ((SIZE - t.width) // 2, 400))
    return img


def style_c(key):
    """C: crate on a glowing round pedestal, heavy rounded title."""
    name, wood, metal, gem, top, bot, tc = CRATES[key]
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a, b = hexc(top), hexc(bot)
    for r in range(220, 0, -2):
        d.ellipse((256 - r, 220 - r, 256 + r, 220 + r), fill=mix(b, a, 1 - r / 220))
    d.ellipse((36, 0, 476, 440), outline=hexc(tc[1], 230), width=6)
    gem_glow(img, gem, (256, 210), 120, 110)
    c = crate(wood, metal, gem, key == "winter").resize((PX * 4 + 24, PX * 4 + 24), Image.NEAREST)
    img.alpha_composite(c, ((SIZE - c.width) // 2, 60))
    size = 64 if len(name) <= 7 else (52 if len(name) <= 10 else 42)
    t = font_text(name, ARCHIVO, size, tc[0], tc[1])
    img.alpha_composite(t, ((SIZE - t.width) // 2, 400))
    return img


if __name__ == "__main__":
    keys = ["winter", "legendary", "mega"]
    styles = [("A - card + tall title", style_a), ("B - Minecraft pixel title", style_b),
              ("C - round badge + heavy title", style_c)]
    cell = 300
    sheet = Image.new("RGBA", (len(keys) * (cell + 20) + 220, len(styles) * (cell + 20) + 20), (40, 42, 48, 255))
    sd = ImageDraw.Draw(sheet)
    lf = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    for r, (label, fn) in enumerate(styles):
        y = 20 + r * (cell + 20)
        sd.text((16, y + cell // 2 - 30), label.split(" - ")[0], font=ImageFont.truetype(ANTON, 60), fill="white")
        sd.multiline_text((16, y + cell // 2 + 40), label.split(" - ")[1].replace(" + ", "\n+ "), font=lf,
                          fill=(200, 200, 200))
        for i, k in enumerate(keys):
            im = fn(k).resize((cell, cell), Image.LANCZOS)
            sheet.alpha_composite(im, (220 + i * (cell + 20), y))
    sheet.save(os.path.join(HERE, "..", "store-crates-v2.png"))
    print("saved")
