"""Cosmetics Crate, round 3 (owner's reference pictures, Dec 21 2026):
- Angelic Wings: tall wings that hang down (arched shoulders, a patch of small scale-like feathers at the top,
  long feathers hanging almost to the knees), soft white/grey.
- Phoenix Wings: wings spread up and out like flames: a fan of long crimson feathers with dark shadows and
  orange/yellow tips, shorter layers over the arm.
- Battle Axe (3D model concept, replaces the ringed planet): an axe slung diagonally across the back.
- Lightning Bolt with no dark border.
Run: python3 cosmetics3.py -> ../cosmetics-round3.png"""
import math
import os
from PIL import Image, ImageDraw, ImageFont
from px import Sprite
from cosmetics2 import feather, OUT

HERE = os.path.dirname(os.path.abspath(__file__))


def mirror_ang(ang, side):
    return ang if side > 0 else math.pi - ang


def ramp_pair(s, name, base, steps=(0, 22, 60)):
    for i, b in enumerate((base, tuple(max(0, c - 10) for c in base))):
        s.ramp(f'{name}{i}', tuple(max(0, c - steps[0]) for c in b), tuple(max(0, c - steps[1]) for c in b),
               tuple(max(0, c - steps[2]) for c in b))


def arm(C, side, pts, steps=40):
    """Smooth curve through control points (Catmull-Rom), right-wing coordinates mirrored for the left."""
    P = [(C + side * x, y) for x, y in pts]
    P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(steps):
            u = k / steps
            out.append(tuple(.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * u + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * u * u
                                  + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * u ** 3) for j in range(2)))
    out.append(P[-2])
    return out


def at(curve, t):
    return curve[min(len(curve) - 1, int(t * (len(curve) - 1)))]


def angelic():
    """Tall hanging angel wings like the owner's reference: an arched shoulder, rows of small scale-like
    feathers along the arch, a middle layer, and long feathers hanging down almost to the bottom."""
    s = Sprite(OUT, 128)
    ramp_pair(s, 'p', (232, 234, 242), (0, 30, 76))
    ramp_pair(s, 'q', (244, 245, 250), (0, 26, 68))
    ramp_pair(s, 'c', (255, 255, 255), (0, 22, 64))
    C = 64
    for side in (-1, 1):
        A = arm(C, side, [(9, 42), (14, 20), (24, 9), (35, 13), (42, 26)])
        ang = lambda deg: mirror_ang(math.radians(deg), side)
        for i in range(10):                                         # long feathers, outer ones longest
            u = i / 9
            x, y = at(A, .45 + .55 * u)
            feather(s, (x, y), ang(92 - 16 * u), 62 + 26 * u, 4.4, f'p{i % 2}')
        for i in range(11):                                         # middle layer
            u = i / 10
            x, y = at(A, .02 + .8 * u)
            feather(s, (x, y + 3), ang(96 - 14 * u), 36 + 14 * u, 3.9, f'q{i % 2}')
        for row in range(5, -1, -1):                                # scale feathers, lower rows first
            n = 13 - row
            for i in range(n):
                u = (i + .5 * (row % 2)) / n
                x, y = at(A, .03 + .9 * u)
                feather(s, (x - side * row * .6, y + 1 + row * 4.2), ang(96), 7.5, 2.8, f'c{(i + row) % 2}')
    return s


def phoenix():
    """Phoenix wings like the owner's reference, spread wide (owner: wider, less tall): a spray of long crimson
    feathers from the hand pointing out and a little up, secondaries sweeping down and out, layers of shorter
    feathers over the arm, every feather fading from dark red at the base to orange and yellow at the tip."""
    s = Sprite(OUT, 160)
    for i, (hi, mid, lo) in enumerate((((232, 66, 50), (196, 36, 34), (122, 14, 22)),
                                       ((220, 56, 46), (178, 28, 30), (106, 10, 18)))):
        s.ramp(f'r{i}', hi, mid, lo)
    for i, (hi, mid, lo) in enumerate((((150, 28, 34), (112, 16, 26), (72, 8, 16)),
                                       ((140, 24, 30), (100, 12, 22), (64, 6, 14)))):
        s.ramp(f'd{i}', hi, mid, lo)
    for i, (hi, mid, lo) in enumerate((((255, 186, 90), (246, 134, 56), (214, 84, 38)),
                                       ((255, 204, 110), (250, 154, 64), (224, 100, 42)))):
        s.ramp(f'o{i}', hi, mid, lo)
    s.ramp('y', (255, 244, 170), (255, 220, 110), (250, 180, 70))
    C = 80

    def flame_feather(base, d, L, w, k, dark=False, tips=True):
        feather(s, base, d, L, w, f'{"d" if dark else "r"}{k % 2}')
        if tips:
            feather(s, (base[0] + math.cos(d) * L * .62, base[1] + math.sin(d) * L * .62), d, L * .38, w * .85, f'o{k % 2}')
            feather(s, (base[0] + math.cos(d) * L * .86, base[1] + math.sin(d) * L * .86), d, L * .16, w * .6, 'y')

    for side in (-1, 1):
        A = arm(C, side, [(6, 82), (17, 76), (27, 69), (36, 63)])
        ang = lambda deg: mirror_ang(math.radians(deg), side)
        for i in range(9):                                          # secondaries sweeping down and out
            u = i / 8
            x, y = at(A, .05 + .5 * u)
            flame_feather((x, y), ang(90 - 55 * u), 28 + 6 * u, 3.2, i)
        for i in range(10):                                         # primaries spraying up and out from the hand
            u = i / 9
            x, y = at(A, .5 + .5 * u)
            flame_feather((x, y), ang(28 - 66 * u), 36 + 12 * u, 3.4, i)
        for i in range(14):                                         # shorter layer over the arm (darker)
            u = i / 13
            x, y = at(A, .02 + .96 * u)
            flame_feather((x, y), ang(80 - 105 * u ** 1.2), 18, 3.0, i, dark=True, tips=False)
        for i in range(12):                                         # small top layer
            u = i / 11
            x, y = at(A, .04 + .92 * u)
            flame_feather((x, y), ang(75 - 95 * u ** 1.2), 10, 2.6, i + 1, tips=False)
        s.path(A, 1.6, 'd0')
    return s


def axe():
    """Battle axe slung diagonally on the back (concept for a 3D model): wrapped wooden haft from bottom-left to
    top-right, a broad steel head with a bright edge, a spike on the back and a pommel."""
    s = Sprite(OUT, 48)
    s.ramp('wood', (164, 112, 64), (128, 84, 46), (90, 58, 30))
    s.ramp('wrap', (110, 70, 44), (80, 50, 30), (54, 32, 20))
    s.ramp('steel', (214, 222, 232), (160, 170, 186), (104, 114, 132))
    s.ramp('edge', (250, 252, 255), (226, 232, 242), (190, 198, 214))
    T = (33, 14)                                           # top of the haft
    d = (.66, -.75); n = (.75, .66)                         # along the haft / across it (blade side)
    P = lambda a, b: (T[0] + d[0] * a + n[0] * b, T[1] + d[1] * a + n[1] * b)
    s.line((7, 44), P(3, 0), 1.4, 'wood')
    for k in (.12, .2, .28):                                # leather grip wraps
        x, y = 7 + 26 * k, 44 - 30 * k
        s.line((x - 1.1, y - 1.0), (x + 1.1, y + 1.0), 1.0, 'wrap')
    s.disc((6, 45), 2.0, 'steel')                           # pommel
    s.poly([P(-4, 1), P(4, 1), P(8, 12), P(0, 14), P(-8, 12)], 'steel')    # broad blade
    s.path([P(8, 12), P(4, 13.6), P(0, 14), P(-4, 13.6), P(-8, 12)], .7, 'edge')
    s.poly([P(-4, -1), P(4, -1), P(8, -12), P(0, -14), P(-8, -12)], 'steel')   # second blade (double-sided)
    s.path([P(8, -12), P(4, -13.6), P(0, -14), P(-4, -13.6), P(-8, -12)], .7, 'edge')
    s.disc(P(0, 0), 2.2, 'wrap')                            # binding
    return s


def bolt():
    s = Sprite(OUT, 48)
    s.ramp('bolt', (255, 250, 170), (255, 220, 60), (220, 160, 20))
    s.ramp('core', (255, 255, 240), (255, 252, 210), (255, 236, 150))
    s.poly([(20, 1), (34, 1), (27, 17), (36, 17), (15, 47), (21, 26), (12, 26)], 'bolt')
    s.poly([(24, 4), (29, 4), (24, 19), (30, 19), (19, 37), (22, 24), (17, 24)], 'core')
    return s


def no_border(img):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            if px[x, y][:3] == OUT:
                px[x, y] = (0, 0, 0, 0)
    return img


ITEMS = [("Angelic Wings", lambda: angelic().image(), "128px"),
         ("Phoenix Wings", lambda: phoenix().image(), "160px wide, same height"),
         ("Battle Axe (3D model, double-sided)", lambda: axe().image(), "48px, diagonal on the back"),
         ("Lightning Bolt (no border)", lambda: no_border(bolt().image()), "48px")]


def sheet(path):
    S = 3
    cell = 160 * S
    cw, ch = cell + 40, cell + 80
    out = Image.new('RGBA', (2 * cw + 40, 2 * ch + 110), (28, 30, 40, 255))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 21)
    d.text((40, 30), "Cosmetics Crate - round 3", font=f, fill='white')
    for i, (name, fn, note) in enumerate(ITEMS):
        im = fn()
        big = im.resize((im.width * S, im.height * S), Image.NEAREST)
        x0, y0 = 40 + (i % 2) * cw, 100 + (i // 2) * ch
        d.rectangle((x0, y0, x0 + cell, y0 + cell), fill=(38, 40, 52))
        out.alpha_composite(big, (x0 + (cell - big.width) // 2, y0 + (cell - big.height) // 2))
        d.text((x0, y0 + cell + 10), name, font=f2, fill='white')
        d.text((x0, y0 + cell + 38), note, font=f2, fill=(160, 166, 186))
    out.save(path)


if __name__ == '__main__':
    sheet(os.path.join(HERE, '..', 'cosmetics-round3.png'))


def cape3d():
    """Shadow Cape with a 3D mantle (owner, Dec 21 2026): a thick padded mantle across the shoulders (3D in the
    pack) with a silver trim and a violet clasp, and the flat tattered cape hanging down from under it."""
    import random
    s = Sprite(OUT, 48)
    s.ramp('cloth', (70, 56, 96), (44, 34, 66), (24, 18, 40))
    s.ramp('mantle', (96, 78, 130), (70, 54, 100), (44, 32, 70))
    s.ramp('trim', (186, 180, 206), (140, 132, 166), (96, 90, 120))
    s.ramp('clasp', (210, 160, 255), (160, 100, 240), (110, 60, 190))
    random.seed(3)
    cut = [random.choice((0, 2, 4, 1, 3)) for _ in range(48)]
    s.where(lambda x, y: 11 <= y <= 45 - cut[x] and abs(x + .5 - 24) <= 9 + (y - 11) * .36, 'cloth')
    for x in range(12, 37, 4):                                     # folds
        for y in range(16, 42, 2):
            xx = int(x + (x - 24) * (.1 + .35 * (y - 16) / 26))
            if 0 <= xx < 48 and s.mat[y][xx] == 'cloth':
                s.color(xx, y, (30, 24, 48))
    # the mantle: a padded band over both shoulders with rounded ends
    top = lambda dx: 4 + .03 * dx * dx                            # arches down over each shoulder
    s.where(lambda x, y: abs(x + .5 - 24) <= 16.5 and top(x + .5 - 24) <= y + .5 <= top(x + .5 - 24) + 8.5, 'mantle')
    s.where(lambda x, y: s.mat[y][x] == 'mantle' and y + .5 > top(x + .5 - 24) + 6.5, 'trim')
    for side in (-1, 1):                                           # stitched seams on the shoulder pads
        for k in range(3):
            x = 24 + side * (8 + 3 * k)
            yy = int(top(x + .5 - 24)) + 2
            for j in range(4):
                if s.mat[yy + j][x] == 'mantle':
                    s.color(x, yy + j, (54, 40, 82))
    s.disc((24, 8.5), 2.4, 'clasp'); s.color(24, 8, (240, 220, 255))
    for x in range(4, 44):                                         # smoke wisps at the hem
        if random.random() < .35:
            s.color(x, 45 - cut[x] + 1 + random.randint(0, 1), (90, 84, 110) if random.random() < .5 else (60, 56, 78))
    return s


def cape_drape():
    """Shadow Cape, take 3 (owner): a thin flat layer lies square on the shoulders (rows 0-1 of this texture are
    its colour) and the cape drapes straight down from its back edge, edge to edge, flaring a little toward a
    tattered, smoky hem. A single thin silver line marks where it folds over."""
    import random
    s = Sprite(OUT, 48)
    s.ramp('cloth', (74, 58, 102), (46, 36, 70), (26, 20, 42))
    random.seed(5)
    cut = [random.choice((0, 1, 2, 3, 4, 2)) for _ in range(48)]
    s.where(lambda x, y: 2 <= y <= 46 - cut[x] and abs(x + .5 - 24) <= 21.5 + (y - 2) * .055, 'cloth')
    for x in range(6, 43, 4):                                       # long folds
        for y in range(6, 44, 2):
            if s.mat[y][x] == 'cloth':
                s.color(x, y, (32, 25, 52))
    img = s.image()
    px = img.load()
    for x in range(48):                                             # the shoulder layer + the fold line
        for y in range(48):
            if y <= 1 and 2 <= x <= 45:
                px[x, y] = (62, 48, 90, 255) if y == 0 else (52, 40, 78, 255)
            elif y == 2 and px[x, y][3]:
                px[x, y] = (176, 170, 198, 255)
    for x in range(48):                                             # smoke wisps under the hem
        if random.random() < .3:
            y = 47 - cut[x] + random.randint(0, 1)
            if 0 <= y < 48 and px[x, y][3] == 0:
                px[x, y] = (84, 78, 104, 255)
    return img
