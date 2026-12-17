"""Store pictures (owner's pick, Dec 2026: "best rewards" style). Each crate shows its top rewards fanned out on a
themed tile, with the crate name below. Winter/Valentines/Mythological use the real item art from the resource
pack; Classic/Mega/Legendary rewards are vanilla items, so those are drawn here as original pixel icons.
Key packs get a 1 KEY / 5 KEYS / 10 + 1 FREE ribbon.
Run: python3 crate_rewards.py -> concepts/store/out/*.png (512x512) + concepts/store-crates-final.png"""
import os
from PIL import Image, ImageDraw, ImageFont

import crate_art3 as base
from crate_art3 import SIZE, ANTON, hexc, mix, tile, glow, snow, outline, item

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")


# ---------------------------------------------------------------- original pixel icons (32x32)
def _canvas():
    return Image.new("RGBA", (32, 32), (0, 0, 0, 0))


def money_bag():
    im = _canvas()
    d = ImageDraw.Draw(im)
    d.ellipse((5, 11, 27, 30), fill=hexc("#C9A15A"))
    d.ellipse((7, 12, 24, 27), fill=hexc("#DDB870"))
    d.polygon([(11, 12), (13, 6), (19, 6), (21, 12)], fill=hexc("#C9A15A"))
    d.rectangle((11, 9, 21, 11), fill=hexc("#7A4E22"))
    d.polygon([(10, 4), (14, 7), (18, 7), (22, 4), (19, 3), (16, 5), (13, 3)], fill=hexc("#DDB870"))
    # $ sign
    g = hexc("#2E8B3A")
    d.rectangle((15, 14, 16, 27), fill=g)
    d.rectangle((12, 16, 19, 17), fill=g)
    d.rectangle((12, 18, 13, 19), fill=g)
    d.rectangle((12, 20, 19, 21), fill=g)
    d.rectangle((18, 22, 19, 23), fill=g)
    d.rectangle((12, 24, 19, 25), fill=g)
    d.point([(9, 15), (9, 16), (10, 14)], fill=hexc("#F2D99A"))
    return im


def coin():
    im = _canvas()
    d = ImageDraw.Draw(im)
    d.ellipse((3, 3, 28, 28), fill=hexc("#B8801C"))
    d.ellipse((5, 5, 26, 26), fill=hexc("#F2C230"))
    d.ellipse((8, 8, 23, 23), fill=hexc("#E0A820"))
    t = hexc("#FFF0A0")
    d.rectangle((11, 11, 20, 12), fill=t)   # T for tokens
    d.rectangle((15, 13, 16, 20), fill=t)
    d.point([(8, 7), (7, 9), (9, 6)], fill=hexc("#FFF6C8"))
    return im


def gem(c1="#7FF0FF", c2="#2FB6E0"):
    im = _canvas()
    d = ImageDraw.Draw(im)
    d.polygon([(6, 11), (11, 5), (21, 5), (26, 11), (16, 27)], fill=hexc(c2))
    d.polygon([(6, 11), (11, 5), (16, 5), (13, 11)], fill=hexc(c1))
    d.polygon([(13, 11), (16, 5), (21, 5), (19, 11)], fill=mix(hexc(c1), hexc("#FFFFFF"), 0.5))
    d.polygon([(6, 11), (13, 11), (16, 27)], fill=mix(hexc(c1), hexc(c2), 0.5))
    d.polygon([(19, 11), (26, 11), (16, 27)], fill=mix(hexc(c2), hexc("#000000"), 0.2))
    return im


def pickaxe(head="#3C3A46", light="#6B6878", handle="#6B4423"):
    im = _canvas()
    d = ImageDraw.Draw(im)
    d.line((5, 27, 20, 12), fill=hexc(handle), width=3)
    d.line((5, 26, 19, 12), fill=mix(hexc(handle), hexc("#FFFFFF"), 0.25), width=1)
    d.polygon([(11, 5), (16, 3), (22, 4), (27, 8), (29, 14), (29, 20), (26, 20), (24, 13), (20, 9), (14, 7)],
              fill=hexc(head))
    d.line((14, 5, 21, 6), fill=hexc(light), width=1)
    d.line((26, 10, 27, 16), fill=hexc(light), width=1)
    return im


def sword(blade="#7FE3F2", edge="#D9FBFF", guard="#3D3A46", grip="#6B4423"):
    im = _canvas()
    d = ImageDraw.Draw(im)
    d.polygon([(8, 21), (24, 5), (28, 3), (26, 7), (10, 23)], fill=hexc(blade))
    d.line((10, 20, 25, 5), fill=hexc(edge), width=1)
    d.line((5, 18, 13, 26), fill=hexc(guard), width=3)
    d.line((3, 28, 9, 22), fill=hexc(grip), width=3)
    d.rectangle((2, 28, 4, 30), fill=hexc(guard))
    return im


def bow(wood="#B02A2A", trim="#F2C230"):
    im = _canvas()
    d = ImageDraw.Draw(im)
    d.arc((3, 3, 55, 55), 180, 270, fill=hexc(wood), width=4)
    d.arc((3, 3, 55, 55), 205, 245, fill=hexc(trim), width=4)
    d.line((4, 29, 29, 4), fill=hexc("#EDEDED"), width=1)
    d.line((8, 25, 25, 8), fill=hexc("#8B5A2B"), width=1)   # arrow
    d.polygon([(25, 8), (22, 8), (25, 11)], fill=hexc("#D0D0D0"))
    return im


def crown(gold="#F2C230", dark="#B8801C", gem_c="#E8343C"):
    im = _canvas()
    d = ImageDraw.Draw(im)
    d.polygon([(3, 25), (3, 10), (10, 17), (16, 6), (22, 17), (29, 10), (29, 25)], fill=hexc(gold))
    d.rectangle((3, 22, 29, 26), fill=hexc(dark))
    for x in (9, 16, 23):
        d.rectangle((x - 1, 23, x + 1, 25), fill=hexc(gem_c))
    for (x, y) in ((3, 9), (16, 5), (29, 9)):
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=hexc("#FFF0A0"))
    return im


def big(im, size):
    return im.resize((size, size), Image.NEAREST)


# ---------------------------------------------------------------- crates
# key, title, tile top/bottom, edge, glow, title colours, back icon, centre icon, left, right, extras
def crate_defs():
    return {
        "classic": ("CLASSIC CRATE", "#5A3A12", "#1C1106", "#F2C94C", "#FFD45C", ("#FFF3B0", "#FFB22E"),
                    big(coin(), 250), big(money_bag(), 220), big(gem(), 190), big(pickaxe("#B8B8C2", "#E6E6EE"), 210)),
        "mega": ("MEGA CRATE", "#123E63", "#071523", "#7FD8FF", "#55CCFF", ("#E0F8FF", "#4CC3F5"),
                 big(gem(), 250), big(pickaxe(), 240), big(sword(), 200), big(coin(), 170)),
        "legendary": ("LEGENDARY CRATE", "#5C1010", "#1C0505", "#F2C230", "#FF6A3C", ("#FFE7A0", "#FF8A2E"),
                      big(crown(), 230), big(bow(), 250), big(sword("#5A1F1F", "#C0504A", "#F2C230"), 200),
                      big(money_bag(), 170)),
        "winter": ("WINTER CRATE", "#1E4270", "#0A1526", "#8FD8FF", "#7FD6FF", ("#FFFFFF", "#8FD8FF"),
                   item("backbling/snowflake.png", 270), item("winter_chestplate.png", 200),
                   item("winter/aurorasword.png", 220), item("winter/goldfrosttrident.png", 220)),
        "valentines": ("VALENTINES CRATE", "#5C1430", "#1E0610", "#FF8FB8", "#FF5C96", ("#FFE3EE", "#FF5C96"),
                       item("backbling/wingedheart.png", 290), item("thornheart_chestplate.png", 200),
                       item("valentines/cupidsword.png", 220), item("valentines/goldthornheartspear.png", 220)),
        "mythological": ("MYTHOLOGICAL CRATE", "#1C2A52", "#070B18", "#E0B040", "#F2CF63", ("#FFF0B8", "#E0A62C"),
                         item("backbling/hopliteshield.png", 260), item("agamemnon_chestplate.png", 200),
                         item("myth/herculessword.png", 220), item("myth/goldagamemnonspear.png", 220)),
    }


def fit_title(text, c1, c2, max_w=460):
    size = 72
    while True:
        t = base.title(text, size, c1, c2, 2)
        if t.width <= max_w + 60 or size <= 40:
            return t
        size -= 4


def ribbon(img, label, colour):
    """Top-right corner tag in the same tall font."""
    f = ImageFont.truetype(ANTON, 46)
    d = ImageDraw.Draw(img)
    bb = d.textbbox((0, 0), label, font=f)
    w, h = bb[2] - bb[0] + 36, 66
    x0, y0 = SIZE - w - 22, 22
    d.rounded_rectangle((x0 + 3, y0 + 5, x0 + w + 3, y0 + h + 5), 14, fill=(0, 0, 0, 120))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 14, fill=hexc(colour), outline=(10, 14, 24, 255), width=4)
    d.text((x0 + 18 - bb[0], y0 + (h - (bb[3] - bb[1])) // 2 - bb[1]), label, font=f, fill=(255, 255, 255, 255),
           stroke_width=3, stroke_fill=(10, 14, 24, 255))


def make(key, pack=None):
    name, top, bot, edge, glw, tc, back, centre, left, right = crate_defs()[key]
    img, mask = tile(top, bot, edge)
    glow(img, glw, (256, 210), 150, 120)
    if key == "winter":
        snow(img, mask)
    bx = (SIZE - back.width) // 2
    img.alpha_composite(outline(back, (10, 14, 24, 200), 4), (bx, 230 - back.height // 2 - 50))
    drawn = key in ("classic", "mega", "legendary")   # our own icons: sides sit lower so they don't crowd
    sy = 175 if drawn else 140
    img.alpha_composite(outline(left), (14, sy))
    rf = right if drawn else right.transpose(Image.FLIP_LEFT_RIGHT)
    img.alpha_composite(outline(rf), (SIZE - rf.width - 14, sy + (210 - rf.height) // 2 if drawn else sy))
    img.alpha_composite(outline(centre), ((SIZE - centre.width) // 2, 150))
    t = fit_title(name, tc[0], tc[1])
    img.alpha_composite(t, ((SIZE - t.width) // 2, 372 + (72 - min(72, t.height - 60)) // 2))
    if pack == 1:
        ribbon(img, "1 KEY", "#3A3D4A")
    elif pack == 5:
        ribbon(img, "5 KEYS", "#2F6FD6")
    elif pack == 11:
        ribbon(img, "10 + 1 FREE", "#22A045")
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        os.remove(os.path.join(OUT, f))
    keys = ["classic", "mega", "legendary", "winter", "valentines", "mythological"]
    for k in keys:
        make(k).save(os.path.join(OUT, f"{k}-crate.png"))
    for k in ("classic", "mega", "legendary", "winter"):
        for n in (1, 5, 11):
            make(k, n).save(os.path.join(OUT, f"{k}-keys-{n}.png"))
    cell = 300
    sheet = Image.new("RGBA", (3 * (cell + 20) + 20, 3 * (cell + 20) + 20), (40, 42, 48, 255))
    order = [make(k) for k in keys] + [make("winter", n) for n in (1, 5, 11)]
    for i, im in enumerate(order):
        sheet.alpha_composite(im.resize((cell, cell), Image.LANCZOS), (20 + (i % 3) * (cell + 20), 20 + (i // 3) * (cell + 20)))
    sheet.save(os.path.join(HERE, "..", "store-crates-final.png"))
    print("saved", len(os.listdir(OUT)))
