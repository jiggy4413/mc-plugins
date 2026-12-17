"""Tebex store pictures for the crates: a pixel-art crate in Minecraft style, the crate's name, and for the
key packs a 1 / 5 / 10+1 badge. Run: python3 crate_art.py  -> concepts/store/out/*.png (512x512, transparent)."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
SIZE = 512
PX = 64          # the crate is drawn on a 64x64 pixel grid, then scaled up 8x
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def hexc(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3]) + (c[3] if len(c) > 3 else 255,)


# ---------------------------------------------------------------- emblems (drawn on the crate's front face)
EMBLEMS = {
    "star": ["0001000", "0011100", "1111111", "0111110", "0011100", "0110110", "0100010"],
    "diamond": ["0011100", "0111110", "1111111", "0111110", "0011100", "0001000", "0000000"],
    "crown": ["1001001", "1011101", "1111111", "1111111", "0111110", "0000000", "0000000"],
    "snowflake": ["1001001", "0101010", "0011100", "1111111", "0011100", "0101010", "1001001"],
    "heart": ["0110110", "1111111", "1111111", "1111111", "0111110", "0011100", "0001000"],
    "helmet": ["0011100", "0111110", "1111111", "1101011", "1101011", "1100011", "0100010"],
}

# name, body colour, trim colour, emblem, emblem colour, title gradient, extra decoration
CRATES = {
    "classic": ("Classic Crate", "#E8B92A", "#8A5A1E", "star", "#FFF3B0", ("#FFE066", "#FFAA00"), None),
    "mega": ("Mega Crate", "#3FB6E8", "#1B5E86", "diamond", "#E8FBFF", ("#9BE9FF", "#2EA8E0"), None),
    "legendary": ("Legendary Crate", "#D8342C", "#F2C230", "crown", "#FFE27A", ("#FF6A5A", "#F2C230"), None),
    "winter": ("Winter Crate", "#E9F3FA", "#5AA8D8", "snowflake", "#4C9BD0", ("#FFFFFF", "#8FD3FF"), "snow"),
    "valentines": ("Valentines Crate", "#F06AA0", "#B0244E", "heart", "#FFE0EC", ("#FFB3D1", "#FF4F8B"), "hearts"),
    "mythological": ("Mythological Crate", "#1F2C55", "#E0B040", "helmet", "#F2CF63", ("#F7DE8A", "#D9A12B"), None),
}


def crate_pixels(body, trim, emblem, ecol, deco):
    """The crate on a 64x64 grid: an isometric box with a lid seam, trim edges and an emblem on the front."""
    im = Image.new("RGBA", (PX, PX), (0, 0, 0, 0))
    px = im.load()
    b, t, e = hexc(body), hexc(trim), hexc(ecol)
    N = 24                       # cube edge
    cx, top = 32, 6              # top corner of the cube
    H = 28                       # side height

    def put(x, y, c):
        if 0 <= x < PX and 0 <= y < PX:
            px[x, y] = c

    # top face: rhombus, light
    for v in range(N):
        for u in range(N):
            x = cx + u - v
            y = top + (u + v) // 2
            c = shade(b, 1.18)
            edge = u in (0, N - 1) or v in (0, N - 1)
            if edge:
                c = shade(t, 1.1)
            put(x, y, c)
            put(x - 1 if (u + v) % 2 else x, y, c)
    # side faces: left (front, normal light) and right (darker)
    for u in range(N):
        for v in range(H):
            yl = top + N // 2 + u // 2 + v      # left face goes down-right
            xl = cx - N + u
            yr = top + N - 1 - u // 2 + v - N // 2 + N // 2  # right face goes up-right
            xr = cx + u
            seam = v == 11
            edge_l = u == 0 or v in (0, H - 1)
            edge_r = u == N - 1 or v in (0, H - 1)
            cl = shade(t, 0.95) if (edge_l or seam) else shade(b, 1.0 if v < 11 else 0.93)
            cr = shade(t, 0.75) if (edge_r or seam) else shade(b, 0.78 if v < 11 else 0.72)
            put(xl, yl, cl)
            put(xr, yr - (N // 2) + (N // 2), cr)
    # emblem on the front face, centred, below the seam
    g = EMBLEMS[emblem]
    u0, v0 = (N - 14) // 2, 13          # emblem at 2x: 14x14 on the lower half of the front
    for gy, row in enumerate(g):
        for gx, bit in enumerate(row):
            if bit == "1":
                for sy in (0, 1):
                    for sx in (0, 1):
                        u, v = u0 + gx * 2 + sx, v0 + gy * 2 + sy
                        if v < H - 1:
                            put(cx - N + u, top + N // 2 + u // 2 + v, e)
    # latch on the seam
    for u in range(N // 2 - 2, N // 2 + 2):
        for v in (10, 11, 12):
            put(cx - N + u, top + N // 2 + u // 2 + v, shade(t, 1.25))
    # snow cap
    if deco == "snow":
        for v in range(N):
            for u in range(N):
                if (u * 7 + v * 13) % 5 < 4 or u in (0, N - 1) or v in (0, N - 1):
                    x = cx + u - v
                    y = top + (u + v) // 2 - 1
                    put(x, y, (255, 255, 255, 255))
        for u in range(N):
            if u % 3 != 1:
                put(cx - N + u, top + N // 2 + u // 2, (255, 255, 255, 255))
                if u % 4 == 0:
                    put(cx - N + u, top + N // 2 + u // 2 + 1, (240, 248, 255, 255))
    return im


def gradient_text(draw_img, text, y, size, c1, c2, outline=(20, 20, 28, 255)):
    font = ImageFont.truetype(FONT, size)
    d = ImageDraw.Draw(draw_img)
    w = d.textbbox((0, 0), text, font=font, stroke_width=0)[2]
    x = (SIZE - w) // 2
    # outline + shadow
    shadow = Image.new("RGBA", draw_img.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((x + 4, y + 5), text, font=font, fill=(0, 0, 0, 150), stroke_width=7,
                                stroke_fill=(0, 0, 0, 150))
    draw_img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(3)))
    d.text((x, y), text, font=font, fill=outline, stroke_width=7, stroke_fill=outline)
    mask = Image.new("L", draw_img.size, 0)
    ImageDraw.Draw(mask).text((x, y), text, font=font, fill=255)
    grad = Image.new("RGBA", draw_img.size)
    gd = ImageDraw.Draw(grad)
    a, b = hexc(c1), hexc(c2)
    for yy in range(y, y + size + 10):
        f = (yy - y) / (size + 10)
        gd.line([(0, yy), (SIZE, yy)], fill=tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3)) + (255,))
    draw_img.paste(grad, (0, 0), mask)


def glow(img, colour, radius=40, strength=170):
    g = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((96, 70, 416, 390), fill=hexc(colour, strength))
    return g.filter(ImageFilter.GaussianBlur(radius))


def badge(img, label, sub, colour):
    """Round-cornered ribbon bottom right: '1 KEY', '5 KEYS', '10 + 1 FREE'."""
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(FONT, 40)
    f2 = ImageFont.truetype(FONT, 22)
    w1 = d.textbbox((0, 0), label, font=f1)[2]
    w2 = d.textbbox((0, 0), sub, font=f2)[2] if sub else 0
    w = max(w1, w2) + 40
    h = 64 + (28 if sub else 0)
    x0, y0 = SIZE - w - 14, 14
    d.rounded_rectangle((x0 + 4, y0 + 6, x0 + w + 4, y0 + h + 6), 16, fill=(0, 0, 0, 120))
    d.rounded_rectangle((x0, y0, x0 + w, y0 + h), 16, fill=hexc(colour), outline=(20, 20, 28, 255), width=5)
    d.text((x0 + (w - w1) // 2, y0 + 8), label, font=f1, fill=(255, 255, 255, 255), stroke_width=3,
           stroke_fill=(20, 20, 28, 255))
    if sub:
        d.text((x0 + (w - w2) // 2, y0 + 56), sub, font=f2, fill=(255, 255, 255, 255), stroke_width=2,
               stroke_fill=(20, 20, 28, 255))


def hearts(img):
    d = ImageDraw.Draw(img)
    for (x, y, s) in [(70, 120, 26), (420, 90, 20), (440, 300, 30), (60, 330, 18)]:
        d.ellipse((x - s, y - s // 2, x, y + s // 2), fill=(255, 92, 150, 230))
        d.ellipse((x, y - s // 2, x + s, y + s // 2), fill=(255, 92, 150, 230))
        d.polygon([(x - s, y + 2), (x + s, y + 2), (x, y + s + 6)], fill=(255, 92, 150, 230))


def snowflakes(img):
    d = ImageDraw.Draw(img)
    for (x, y, s) in [(70, 110, 14), (440, 90, 10), (455, 300, 16), (55, 320, 10), (400, 40, 8)]:
        for dx, dy in [(1, 0), (0, 1), (1, 1), (1, -1)]:
            d.line((x - dx * s, y - dy * s, x + dx * s, y + dy * s), fill=(255, 255, 255, 235), width=4)


def make(key, pack=None):
    name, body, trim, emblem, ecol, grad, deco = CRATES[key]
    img = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    img.alpha_composite(glow(img, grad[1]))
    if deco == "hearts":
        hearts(img)
    if deco == "snow":
        snowflakes(img)
    crate = crate_pixels(body, trim, emblem, ecol, deco).resize((PX * 6, PX * 6), Image.NEAREST)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((140, 352, 372, 400), fill=(0, 0, 0, 110))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    img.alpha_composite(crate, ((SIZE - crate.width) // 2, 28))
    title = name.upper()
    size = 50 if len(title) <= 13 else (42 if len(title) <= 16 else 36)
    gradient_text(img, title, 420, size, grad[0], grad[1])
    if pack == 1:
        badge(img, "1 KEY", None, "#3C3C46")
    elif pack == 5:
        badge(img, "5 KEYS", None, "#2F6FD6")
    elif pack == 11:
        badge(img, "10 + 1", "FREE KEY", "#22A045")
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k in CRATES:
        make(k).save(os.path.join(OUT, f"{k}-crate.png"))
    for k in ("classic", "mega", "legendary", "winter"):
        for n in (1, 5, 11):
            make(k, n).save(os.path.join(OUT, f"{k}-keys-{n}.png"))
    # contact sheet
    files = sorted(os.listdir(OUT))
    sheet = Image.new("RGBA", (6 * 260, 3 * 260), (32, 34, 40, 255))
    order = [f"{k}-crate.png" for k in CRATES] + [f"{k}-keys-{n}.png" for k in ("classic", "mega", "legendary", "winter")
                                                    for n in (1, 5, 11)]
    for i, f in enumerate(order[:18]):
        im = Image.open(os.path.join(OUT, f)).resize((250, 250), Image.LANCZOS)
        sheet.alpha_composite(im, ((i % 6) * 260 + 5, (i // 6) * 260 + 5))
    sheet.save(os.path.join(HERE, "..", "store-crates.png"))
    print("saved", len(order))
