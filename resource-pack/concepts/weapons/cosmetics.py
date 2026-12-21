"""Cosmetics Crate (year-round, Dec 2026 concepts): 14 back blings. Wings are drawn on 64x64 like the other
wings (centre 32, wing root at y 28), the rest on 48x48. The Backpack, Treasure Chest and Jetpack are concept
art for 3D models (a real model in the pack, not a flat picture).
Run: python3 cosmetics.py -> ../cosmetics-collection.png"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont
from px import Sprite
import parts

OUT = (20, 16, 26)
HERE = os.path.dirname(os.path.abspath(__file__))


def wings(s, mat_fn, root=28, span=24, rise=14, drop=17, scallops=6):
    """Fills both wings; mat_fn(u, depth, tip, side) -> material or None."""
    for side in (-1, 1):
        f = parts.wing_shape(32, side, root_y=root, span=span, rise=rise, drop=drop, scallops=scallops)
        for y in range(s.n):
            for x in range(s.n):
                r = f(x, y)
                if r is not None:
                    m = mat_fn(r[0], r[1], r[2], side)
                    if m:
                        s.put(x, y, m)
    return [parts.wing_shape(32, side, root_y=root, span=span, rise=rise, drop=drop, scallops=scallops) for side in (-1, 1)]


def feather_lines(s, rgb_for, root=28, span=24, rise=14, count=6, length=12, only=None):
    """Darker feather separations running down-out from the top edge."""
    for side in (-1, 1):
        for k in range(1, count):
            u = k / count
            x0, y0 = 32 + side * (3 + span * u), root - rise * u ** .75
            for t in range(2, length):
                x, y = int(x0 - side * t * .3), int(y0 + t * 1.1)
                if 0 <= x < s.n and 0 <= y < s.n and s.mat[y][x] not in (None, '_fixed'):
                    if only is None or s.mat[y][x] in only:
                        s.color(x, y, rgb_for(s.mat[y][x]))


def top_edge(s, mat, root=28, span=24, rise=14, r=0.8):
    for side in (-1, 1):
        s.path([(32 + side * (3 + span * u / 10), root - rise * (u / 10) ** .75) for u in range(11)], r, mat)


# ------------------------------------------------------------------ 1-7: wings (64x64)

def angelic():
    s = Sprite(OUT, 64)
    s.ramp('white', (255, 255, 255), (236, 240, 248), (196, 204, 224))
    s.ramp('soft', (240, 244, 252), (214, 220, 236), (176, 184, 208))
    s.ramp('gold', (255, 236, 150), (236, 196, 80), (186, 140, 40))
    wings(s, lambda u, d, tip, side: 'soft' if d > .55 else 'white', scallops=7)
    feather_lines(s, lambda m: (186, 194, 216) if m == 'white' else (160, 168, 194), count=8)
    top_edge(s, 'gold')
    s.disc((32, 27), 2.6, 'gold')
    s.color(32, 27, (255, 255, 230))
    return s


def demonic():
    s = Sprite(OUT, 64)
    s.ramp('skin', (150, 30, 40), (110, 18, 30), (70, 10, 20))
    s.ramp('bone', (70, 40, 44), (44, 24, 28), (26, 14, 18))
    wings(s, lambda u, d, tip, side: 'skin', rise=16, drop=16, scallops=4)
    for side in (-1, 1):                                              # finger bones to each scallop point
        for k in range(1, 5):
            u = k / 4
            tip = (32 + side * (3 + 24 * u - 1), 28 - 16 * u ** .75 + 13 * math.sin(math.pi * (0.15 + 0.8 * u)) * (1 - .35 * u) + 1)
            s.line((32 + side * (3 + 24 * .25 * k * .5), 28 - 16 * (u * .5) ** .75), tip, .55, 'bone')
    top_edge(s, 'bone', rise=16, r=1.0)
    random.seed(7)                                                    # glowing ember veins
    for y in range(64):
        for x in range(64):
            if s.mat[y][x] == 'skin' and random.random() < .05:
                s.color(x, y, (255, 120, 40) if random.random() < .6 else (255, 190, 80))
    for side in (-1, 1):                                              # horn spikes on the top joint
        x = 32 + side * 27
        s.line((x, 15), (x + side * 2, 10), .6, 'bone')
    return s


def vine():
    s = Sprite(OUT, 64)
    s.ramp('vine', (110, 170, 70), (70, 128, 44), (40, 84, 28))
    s.ramp('leaf', (150, 214, 96), (96, 170, 60), (58, 118, 36))
    for side in (-1, 1):
        # main vine along the top edge, then strands hanging down to each scallop
        top = [(32 + side * (3 + 24 * u / 10), 28 - 14 * (u / 10) ** .75) for u in range(11)]
        s.path(top, .9, 'vine')
        for k in range(1, 7):
            u = k / 6
            x0, y0 = 32 + side * (3 + 24 * u), 28 - 14 * u ** .75
            pts = [(x0 - side * t * .35 + math.sin(t * .9) * .8, y0 + t * 1.2) for t in range(0, int(6 + 10 * math.sin(math.pi * (.2 + .7 * u))))]
            s.path(pts, .55, 'vine')
            for j, (px_, py_) in enumerate(pts[2::3]):               # leaves along the strand
                d = (side * (1 if j % 2 else -1), .4)
                parts.leaf(s, (px_, py_), d, 'leaf', length=4.0, width=1.6)
        for k, u in enumerate((.3, .62, .9)):                           # little flowers
            x, y = int(32 + side * (3 + 24 * u)), int(28 - 14 * u ** .75) - 1
            col = (255, 150, 190) if k % 2 else (255, 250, 230)
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                s.color(x + dx, y + dy, col)
            s.color(x, y, (255, 214, 80))
    return s


def cloud():
    s = Sprite(OUT, 64)
    s.ramp('cloud', (255, 255, 255), (238, 244, 252), (200, 214, 236))
    s.ramp('under', (214, 228, 248), (176, 200, 238), (140, 170, 222))
    for side in (-1, 1):
        for k in range(0, 9):
            u = k / 8
            x, y = 32 + side * (5 + 22 * u), 27 - 12 * u ** .8
            r = 5.2 - 2.0 * u
            s.disc((x, y + 4.5), r * .95, 'under')                     # blue underside first
            s.disc((x, y), r, 'cloud')
        for k in range(0, 5):
            u = k / 4
            s.disc((32 + side * (7 + 16 * u), 33 - 6 * u), 3.6 - u, 'under')
    return s


def phoenix():
    s = Sprite(OUT, 64)
    s.ramp('red', (240, 90, 40), (206, 56, 30), (150, 30, 24))
    s.ramp('orange', (255, 170, 60), (240, 128, 36), (200, 90, 26))
    s.ramp('yellow', (255, 236, 130), (255, 206, 70), (236, 160, 40))
    wings(s, lambda u, d, tip, side: 'red' if tip else ('orange' if d > .45 else 'yellow'),
          rise=16, drop=19, scallops=7)
    feather_lines(s, lambda m: (210, 100, 30), rise=16, count=8, only=('yellow', 'orange'))
    for side in (-1, 1):                                              # flame licks past the feather tips
        for k in range(1, 8):
            u = (k - .5) / 7
            x = int(32 + side * (3 + 24 * u))
            f = parts.wing_shape(32, side, root_y=28, span=24, rise=16, drop=19, scallops=7)
            ys = [y for y in range(64) if f(x, y) is not None]
            if ys:
                y = max(ys)
                s.color(x, y + 1, (255, 120, 40))
                if k % 2:
                    s.color(x - side, y + 2, (255, 200, 80))
    s.disc((32, 27), 2.8, 'red')
    s.color(32, 27, (255, 236, 130))
    return s


def crystal():
    s = Sprite(OUT, 64)
    s.ramp('am', (222, 170, 255), (170, 100, 230), (110, 54, 170))
    s.ramp('deep', (150, 80, 210), (110, 50, 170), (70, 30, 120))
    for side in (-1, 1):
        for k, (ang, ln, w) in enumerate(((-58, 26, 3.4), (-40, 28, 3.6), (-22, 25, 3.4), (-4, 21, 3.0),
                                          (14, 16, 2.6), (32, 11, 2.2))):
            a = math.radians(ang)
            base = (32 + side * 3, 30)
            tipp = (base[0] + side * ln * math.cos(a), base[1] + ln * math.sin(a))
            nx, ny = -math.sin(a) * w, math.cos(a) * w
            mid = (base[0] + side * ln * .55 * math.cos(a), base[1] + ln * .55 * math.sin(a))
            s.poly([base, (mid[0] + side * nx, mid[1] + ny), tipp, (mid[0] - side * nx, mid[1] - ny)],
                   'am' if k % 2 == 0 else 'deep')
            s.color(int(mid[0]), int(mid[1]) - 1, (250, 236, 255))     # shine on each shard
    s.disc((32, 30), 2.6, 'deep')
    s.color(32, 30, (250, 236, 255))
    return s


def butterfly():
    s = Sprite(OUT, 64)
    s.ramp('teal', (90, 230, 220), (30, 190, 190), (16, 130, 140))
    s.ramp('black', (50, 50, 60), (30, 30, 38), (18, 18, 24))
    for side in (-1, 1):
        def upper(x, y):
            return ((x + .5 - (32 + side * 13)) / 13) ** 2 + ((y + .5 - 20) / 12) ** 2 <= 1 and (x + .5 - 32) * side > 1
        def lower(x, y):
            return ((x + .5 - (32 + side * 10)) / 9) ** 2 + ((y + .5 - 36) / 8) ** 2 <= 1 and (x + .5 - 32) * side > 1
        s.where(lambda x, y: upper(x, y) or lower(x, y), 'black')
        s.where(lambda x, y: ((x + .5 - (32 + side * 13)) / 10.5) ** 2 + ((y + .5 - 20.5) / 9.5) ** 2 <= 1
                and (x + .5 - 32) * side > 3, 'teal')
        s.where(lambda x, y: ((x + .5 - (32 + side * 10)) / 6.8) ** 2 + ((y + .5 - 36) / 5.8) ** 2 <= 1
                and (x + .5 - 32) * side > 3, 'teal')
        for (dx, dy) in ((22, 12), (19, 10), (23, 16), (14, 38)):    # white spots on the black edge
            s.color(32 + side * dx, dy, (250, 250, 250))
        s.line((32 + side * 5, 21), (32 + side * 20, 14), .5, 'black')  # vein
    s.line((32, 16), (32, 40), 1.1, 'black')                           # body
    s.line((31, 16), (28, 10), .45, 'black'); s.line((33, 16), (36, 10), .45, 'black')
    return s


# ------------------------------------------------------------------ 8-11: other flat ones (48x48)

def halo():
    s = Sprite(OUT, 48)
    s.ramp('gold', (255, 240, 160), (240, 200, 80), (190, 140, 40))
    s.where(lambda x, y: .78 <= ((x + .5 - 24) / 15) ** 2 + ((y + .5 - 22) / 6.5) ** 2 <= 1.25, 'gold')
    for (x, y) in ((24, 13), (11, 20), (37, 20), (24, 31)):              # glints
        s.color(x, y, (255, 255, 230))
    for (x, y) in ((6, 12), (41, 11), (24, 6), (9, 32), (39, 33)):      # soft sparkles around it
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            s.color(x + dx, y + dy, (255, 246, 196) if (dx, dy) == (0, 0) else (255, 226, 120))
    return s


def cape():
    s = Sprite(OUT, 48)
    s.ramp('cloth', (70, 56, 96), (44, 34, 66), (24, 18, 40))
    s.ramp('trim', (150, 140, 170), (100, 92, 120), (64, 58, 84))
    random.seed(3)
    cut = [random.choice((0, 2, 4, 1, 3)) for _ in range(48)]
    def inside(x, y):
        w = 8 + (y - 6) * .38
        return 6 <= y <= 44 - cut[x] and abs(x + .5 - 24) <= w
    s.where(inside, 'cloth')
    s.line((15, 7), (33, 7), 1.0, 'trim')                              # shoulder clasp bar
    s.disc((24, 7), 2.0, 'trim'); s.color(24, 7, (170, 120, 255))
    for x in range(10, 40, 4):                                         # folds
        s.line((x + (x - 24) * .1, 12), (x + (x - 24) * .45, 40), .4, 'cloth')
        for y in range(12, 40, 2):
            xx = int(x + (x - 24) * (.1 + .35 * (y - 12) / 28))
            if s.mat[y][xx] == 'cloth':
                s.color(xx, y, (30, 24, 48))
    for x in range(4, 44):                                             # smoke wisps at the hem
        if random.random() < .35:
            y = 44 - cut[x] + 1 + random.randint(0, 2)
            s.color(x, y, (90, 84, 110) if random.random() < .5 else (60, 56, 78))
    return s


def lightning():
    s = Sprite(OUT, 48)
    s.ramp('bolt', (255, 250, 170), (255, 220, 60), (220, 160, 20))
    bolt = [(21, 3), (30, 3), (25, 17), (32, 17), (16, 45), (20, 26), (13, 26)]   # one zigzag bolt
    for dx, dy in ((-9, 0), (7, 3)):                                                   # two bolts side by side
        s.poly([(x * .8 + dx + 5, y * .85 + dy + 2) for x, y in bolt], 'bolt')
    for y in range(48):
        for x in range(48):
            if s.mat[y][x] == 'bolt' and s.mat[y][x - 1] == 'bolt' and s.mat[y][x - 2] is None:
                s.color(x, y, (255, 255, 240))
    return s


def runes():
    s = Sprite(OUT, 48)
    s.ramp('rune', (170, 240, 255), (80, 190, 250), (40, 120, 210))
    s.where(lambda x, y: 18.5 <= math.hypot(x + .5 - 24, y + .5 - 24) <= 21, 'rune')
    s.where(lambda x, y: 12.5 <= math.hypot(x + .5 - 24, y + .5 - 24) <= 13.8, 'rune')
    hexa = [(24 + 12.8 * math.sin(math.radians(a)), 24 - 12.8 * math.cos(math.radians(a))) for a in range(0, 360, 60)]
    s.path(hexa + [hexa[0]], .5, 'rune')                                # hexagon inside
    s.path([(24, 16), (31, 24), (24, 32), (17, 24), (24, 16)], .5, 'rune')   # diamond in the middle
    glyphs = ["x.x\n.x.\nx.x", "xxx\nx..\nxx.", ".x.\nxxx\n.x.", "x..\nxx.\nxxx", "xxx\n.x.\n.x.", "x.x\nxxx\nx.x",
              "xx.\n.x.\n.xx", "x.x\n.x.\n.x."]
    for k, g in enumerate(glyphs):                                      # runes in the band between the rings
        a = math.radians(k * 45 + 22)
        cx, cy = 24 + 16.3 * math.sin(a), 24 - 16.3 * math.cos(a)
        for j, row in enumerate(g.split("\n")):
            for i, ch in enumerate(row):
                if ch == 'x':
                    s.color(int(cx) - 1 + i, int(cy) - 1 + j, (210, 250, 255))
    s.color(24, 24, (240, 255, 255))
    return s


# ------------------------------------------------------------------ 12-14: 3D model concepts (48x48, front view)

def backpack():
    s = Sprite(OUT, 48)
    s.ramp('leather', (170, 112, 64), (138, 86, 46), (100, 60, 32))
    s.ramp('dark', (110, 70, 40), (84, 52, 30), (60, 36, 20))
    s.ramp('roll', (120, 150, 90), (90, 120, 64), (62, 88, 44))
    s.ramp('metal', (230, 220, 180), (200, 180, 120), (150, 130, 80))
    s.ramp('lamp', (255, 236, 150), (255, 200, 80), (220, 150, 40))
    s.poly([(12, 13), (36, 13), (37, 42), (11, 42)], 'leather')           # main bag
    s.poly([(12, 13), (36, 13), (35, 24), (13, 24)], 'dark')              # flap
    s.line((18, 22), (18, 29), .8, 'dark'); s.line((30, 22), (30, 29), .8, 'dark')   # buckle straps
    s.color(18, 28, (230, 210, 140)); s.color(30, 28, (230, 210, 140))
    s.poly([(15, 31), (33, 31), (33, 39), (15, 39)], 'dark')              # front pocket
    s.line((10, 9.5), (38, 9.5), 3.0, 'roll')                            # bedroll on top
    for x in (14, 34):
        s.line((x, 6.5), (x, 12.5), .5, 'dark')
    s.line((40, 20), (40, 34), .6, 'metal')                              # lantern on the side
    s.poly([(38, 25), (43, 25), (43, 32), (38, 32)], 'lamp')
    s.line((38, 24.5), (43, 24.5), .6, 'metal'); s.line((38, 32.5), (43, 32.5), .6, 'metal')
    return s


def chest():
    s = Sprite(OUT, 48)
    s.ramp('wood', (176, 120, 62), (142, 92, 44), (104, 64, 30))
    s.ramp('iron', (200, 200, 210), (150, 150, 162), (100, 100, 112))
    s.ramp('gold', (255, 236, 120), (240, 196, 60), (196, 146, 30))
    s.poly([(9, 22), (39, 22), (39, 42), (9, 42)], 'wood')                # box
    s.poly([(8, 10), (40, 10), (40, 19), (8, 19)], 'wood')                # open lid (tilted back)
    s.where(lambda x, y: 19 <= y <= 22 and 10 <= x <= 37, 'gold')         # gold showing in the gap
    for x in (14, 20, 27, 33):
        s.color(x, 18, (255, 250, 200))
    for x in (9, 38):                                                     # iron bands
        s.line((x + .5, 10), (x + .5, 42), .9, 'iron')
    s.line((9, 30), (39, 30), .7, 'iron')
    s.poly([(21, 27), (27, 27), (27, 34), (21, 34)], 'iron')              # lock
    s.color(24, 30, (40, 40, 48)); s.color(24, 31, (40, 40, 48))
    return s


def jetpack():
    s = Sprite(OUT, 48)
    s.ramp('tank', (220, 226, 236), (170, 178, 194), (116, 124, 142))
    s.ramp('red', (240, 90, 80), (200, 50, 46), (140, 30, 30))
    s.ramp('dark', (90, 94, 108), (64, 68, 80), (42, 44, 54))
    s.ramp('fire', (255, 240, 160), (255, 170, 60), (240, 90, 30))
    for cx in (16, 32):
        s.line((cx, 12), (cx, 33), 5.4, 'tank')                          # tanks
        s.disc((cx, 11), 5.4, 'red')                                     # red nose caps
        s.poly([(cx - 4, 34), (cx + 4, 34), (cx + 3, 38), (cx - 3, 38)], 'dark')   # nozzle
        s.poly([(cx - 3, 39), (cx + 3, 39), (cx, 47)], 'fire')           # flame
        s.color(cx, 40, (255, 255, 230)); s.color(cx, 41, (255, 250, 200))
    s.poly([(20, 16), (28, 16), (28, 30), (20, 30)], 'dark')              # middle frame
    s.color(24, 20, (90, 230, 120)); s.color(24, 23, (240, 200, 60))     # little lights
    return s


ITEMS = [
    ("Angelic Wings", angelic, False), ("Demonic Wings", demonic, False), ("Vine Wings", vine, False),
    ("Cloud Wings", cloud, False), ("Phoenix Wings", phoenix, False), ("Crystal Wings", crystal, False),
    ("Butterfly Wings", butterfly, False), ("Halo Ring", halo, False), ("Shadow Cape", cape, False),
    ("Lightning Bolts", lightning, False), ("Rune Circle", runes, False), ("Explorer Backpack", backpack, True),
    ("Treasure Chest", chest, True), ("Jetpack", jetpack, True),
]


def collection(path):
    scale, cols, cw, ch = 6, 5, 64 * 6 + 40, 64 * 6 + 70
    rows = (len(ITEMS) + cols - 1) // cols
    out = Image.new('RGBA', (cols * cw + 40, rows * ch + 110), (28, 30, 40, 255))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
    d.text((40, 30), "Cosmetics Crate - 14 back bling concepts (year round)", font=f, fill='white')
    for i, (name, fn, is3d) in enumerate(ITEMS):
        im = fn().image()
        big = im.resize((im.width * scale * (64 // im.width) // (64 // im.width) if im.width == 64 else im.width * scale,
                         im.height * scale if im.width == 64 else im.height * scale), Image.NEAREST)
        x0, y0 = 40 + (i % cols) * cw, 100 + (i // cols) * ch
        d.rectangle((x0, y0, x0 + 64 * scale, y0 + 64 * scale), fill=(38, 40, 52))
        out.alpha_composite(big, (x0 + (64 * scale - big.width) // 2, y0 + (64 * scale - big.height) // 2))
        label = f"{i + 1}. {name}" + ("  (3D model)" if is3d else "")
        d.text((x0, y0 + 64 * scale + 12), label, font=f2, fill=(255, 214, 120) if is3d else 'white')
    out.save(path)


if __name__ == '__main__':
    collection(os.path.join(HERE, '..', 'cosmetics-collection.png'))
