"""Store pictures, round 3: three ideas without a crate or key, shown on the Winter crate.
  1. Best rewards: the crate's top items from the resource pack, fanned out
  2. Theme symbol: one big pixel emblem (snowflake)
  3. Text banner: just the name, styled
Run: python3 crate_art3.py -> concepts/store-crates-v3.png"""
import math
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "..", "dist", "ClassicPrison-1.21.4", "assets", "classicprison", "textures", "item")
SIZE = 512
ANTON = "/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"


def hexc(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def mix(a, b, f):
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3)) + (255,)


def tile(top, bot, edge):
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    card = Image.new("RGBA", (SIZE, SIZE))
    d = ImageDraw.Draw(card)
    for y in range(SIZE):
        d.line([(0, y), (SIZE, y)], fill=mix(hexc(top), hexc(bot), y / SIZE))
    mask = Image.new("L", (SIZE, SIZE), 0)
    ImageDraw.Draw(mask).rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), 44, fill=255)
    img.paste(card, (0, 0), mask)
    ImageDraw.Draw(img).rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), 44, outline=hexc(edge, 220), width=4)
    return img, mask


def glow(img, colour, at, r, a):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((at[0] - r, at[1] - r, at[0] + r, at[1] + r), fill=hexc(colour, a))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(r // 2)))


def snow(img, mask, n=40, seed=3):
    d = ImageDraw.Draw(img)
    s = seed
    for i in range(n):
        s = (s * 1103515245 + 12345) & 0x7fffffff
        x = 30 + s % 452
        s = (s * 1103515245 + 12345) & 0x7fffffff
        y = 30 + s % 452
        r = 2 + (s >> 8) % 4
        if mask.getpixel((x, y)):
            d.rectangle((x, y, x + r, y + r), fill=(255, 255, 255, 120 + (s >> 4) % 120))


def title(text, size, c1, c2, tracking=0):
    f = ImageFont.truetype(ANTON, size)
    tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    chars = [(ch, tmp.textbbox((0, 0), ch, font=f)) for ch in text]
    w = sum(bb[2] - bb[0] for _, bb in chars) + tracking * (len(text) - 1) + 60
    h = size + 60
    im = Image.new("RGBA", (int(w), h), (0, 0, 0, 0))
    mask = Image.new("L", im.size, 0)
    md = ImageDraw.Draw(mask)
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(out)
    x = 30
    for ch, bb in chars:
        od.text((x - bb[0], 20), ch, font=f, fill=(10, 18, 34, 255), stroke_width=6, stroke_fill=(10, 18, 34, 255))
        md.text((x - bb[0], 20), ch, font=f, fill=255)
        x += bb[2] - bb[0] + tracking
    sh = out.copy()
    sh = Image.eval(sh, lambda v: v)  # same shape
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)), (3, 6))
    im.alpha_composite(out)
    grad = Image.new("RGBA", im.size)
    gd = ImageDraw.Draw(grad)
    for y in range(h):
        gd.line([(0, y), (im.width, y)], fill=mix(hexc(c1), hexc(c2), min(1, max(0, (y - 20) / size))))
    im.paste(grad, (0, 0), mask)
    return im


def item(name, size):
    im = Image.open(os.path.join(TEX, name)).convert("RGBA")
    return im.resize((size, size), Image.NEAREST)


def outline(im, colour=(10, 18, 34, 255), w=6):
    a = im.split()[3].filter(ImageFilter.MaxFilter(w * 2 + 1))
    o = Image.new("RGBA", im.size, colour)
    base = Image.new("RGBA", im.size, (0, 0, 0, 0))
    base.paste(o, (0, 0), a)
    base.alpha_composite(im)
    return base


# ---------------------------------------------------------------- 1. best rewards
def rewards():
    img, mask = tile("#1E4270", "#0A1526", "#8FD8FF")
    glow(img, "#7FD6FF", (256, 210), 150, 120)
    snow(img, mask)
    back = item("backbling/snowflake.png", 270)
    img.alpha_composite(outline(back, (10, 18, 34, 200), 4), (121, 40))
    left = item("winter/aurorasword.png", 220)
    right = item("winter/goldfrosttrident.png", 220).transpose(Image.FLIP_LEFT_RIGHT)
    img.alpha_composite(outline(left), (14, 140))
    img.alpha_composite(outline(right), (SIZE - right.width - 14, 140))
    chest = item("winter_chestplate.png", 200)
    img.alpha_composite(outline(chest), (156, 150))
    t = title("WINTER CRATE", 72, "#FFFFFF", "#8FD8FF", 2)
    img.alpha_composite(t, ((SIZE - t.width) // 2, 372))
    return img


# ---------------------------------------------------------------- 2. theme symbol
FLAKE = [
    "0000000100000000",
    "0000010101000000",
    "0000001110000000",
    "0100000100000100",
    "0010000100001000",
    "1101100100110110",
    "0001110101110000",
    "0000011111000000",
    "0001110101110000",
    "1101100100110110",
    "0010000100001000",
    "0100000100000100",
    "0000001110000000",
    "0000010101000000",
    "0000000100000000",
]


def symbol():
    img, mask = tile("#24507F", "#0B1A30", "#A9E3FF")
    # soft rings behind the emblem
    d = ImageDraw.Draw(img)
    for r, a in ((170, 40), (130, 55), (95, 70)):
        d.ellipse((256 - r, 200 - r, 256 + r, 200 + r), outline=(170, 225, 255, a), width=3)
    glow(img, "#8FE0FF", (256, 200), 130, 150)
    w = len(FLAKE[0])
    px = Image.new("RGBA", (w + 2, len(FLAKE) + 2), (0, 0, 0, 0))
    pp = px.load()
    for y, row in enumerate(FLAKE):
        for x, bit in enumerate(row):
            if bit == "1":
                pp[x + 1, y + 1] = mix(hexc("#FFFFFF"), hexc("#9EDBFF"), y / len(FLAKE))
    big = px.resize((px.width * 18, px.height * 18), Image.NEAREST)
    big = outline(big, (10, 22, 44, 255), 6)
    img.alpha_composite(big, ((SIZE - big.width) // 2, 200 - big.height // 2))
    snow(img, mask, 30, 9)
    t = title("WINTER CRATE", 72, "#FFFFFF", "#8FD8FF", 2)
    img.alpha_composite(t, ((SIZE - t.width) // 2, 372))
    return img


# ---------------------------------------------------------------- 3. text only
def banner():
    img, mask = tile("#2A5D93", "#0C1B33", "#B5E8FF")
    d = ImageDraw.Draw(img)
    for i in range(-6, 14):  # diagonal stripes
        x = i * 48
        d.polygon([(x, 8), (x + 22, 8), (x + 22 - 504, 504), (x - 504, 504)], fill=(255, 255, 255, 6))
    img2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
    img2.paste(img, (0, 0), mask)
    img = img2
    ImageDraw.Draw(img).rounded_rectangle((8, 8, SIZE - 8, SIZE - 8), 44, outline=hexc("#B5E8FF", 220), width=4)
    glow(img, "#7FD6FF", (256, 230), 170, 90)
    snow(img, mask, 50, 21)
    big = title("WINTER", 150, "#FFFFFF", "#7FCFFF", 4)
    img.alpha_composite(big, ((SIZE - big.width) // 2, 100))
    small = title("CRATE", 64, "#CFEFFF", "#7FCFFF", 26)
    img.alpha_composite(small, ((SIZE - small.width) // 2, 322))
    d = ImageDraw.Draw(img)
    d.line((120, 318, 392, 318), fill=(200, 236, 255, 200), width=4)
    return img


if __name__ == "__main__":
    items = [("1  Best rewards", rewards()), ("2  Theme symbol", symbol()), ("3  Text banner", banner())]
    cell = 420
    sheet = Image.new("RGBA", (3 * (cell + 30) + 30, cell + 110), (40, 42, 48, 255))
    sd = ImageDraw.Draw(sheet)
    lf = ImageFont.truetype(ANTON, 44)
    for i, (label, im) in enumerate(items):
        x = 30 + i * (cell + 30)
        sd.text((x, 20), label, font=lf, fill="white")
        sheet.alpha_composite(im.resize((cell, cell), Image.LANCZOS), (x, 85))
    sheet.save(os.path.join(HERE, "..", "store-crates-v3.png"))
    print("saved")
