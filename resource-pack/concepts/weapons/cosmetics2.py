"""Cosmetics Crate, round 2 (owner's notes, Dec 21 2026): dramatic angel wings, all-black demon wings, real vines,
better clouds, fiery phoenix, a real butterfly, one giant lightning bolt, and a new idea instead of the rune circle
(a ringed planet). Wings come in different sizes now (the canvas size sets how big they show in game).
Run: python3 cosmetics2.py -> ../cosmetics-collection-v2.png"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont
from px import Sprite
import cosmetics as v1

OUT = (16, 12, 20)
HERE = os.path.dirname(os.path.abspath(__file__))


def feather(s, base, ang, length, width, mat):
    """One feather: a long rounded blade from base pointing at angle ang (radians, 0 = right, pi/2 = down)."""
    d = (math.cos(ang), math.sin(ang))
    n = (-d[1], d[0])
    left, right = [], []
    for k in range(13):
        t = k / 12
        w = width * (math.sin(math.pi * min(1, t / .25) / 2) if t < .25 else 1 - .55 * ((t - .25) / .75) ** 2)
        x, y = base[0] + d[0] * length * t, base[1] + d[1] * length * t
        left.append((x + n[0] * w, y + n[1] * w))
        right.append((x - n[0] * w, y - n[1] * w))
    tip = (base[0] + d[0] * (length + width * .6), base[1] + d[1] * (length + width * .6))
    s.poly(left + [tip] + right[::-1], mat)


def bone_pts(C, R, side, elbow, wrist, steps=24):
    """Points along a wing's arm: shoulder -> elbow -> wrist (quadratic curve)."""
    pts = []
    for k in range(steps + 1):
        t = k / steps
        a, b, c = (C + side * 2, R), (C + side * elbow[0], R + elbow[1]), (C + side * wrist[0], R + wrist[1])
        pts.append(((1 - t) ** 2 * a[0] + 2 * (1 - t) * t * b[0] + t * t * c[0],
                    (1 - t) ** 2 * a[1] + 2 * (1 - t) * t * b[1] + t * t * c[1]))
    return pts


def feathered_wings(s, C, R, elbow, wrist, rows, top_mat=None):
    """rows: list of (count, length_fn(t), width, mats, angle_fn(t)) drawn back to front."""
    for side in (-1, 1):
        bone = bone_pts(C, R, side, elbow, wrist)
        for count, length_fn, width, mats, angle_fn, t0, t1 in rows:
            for i in range(count):
                t = t0 + (t1 - t0) * (i / max(1, count - 1))
                x, y = bone[int(t * (len(bone) - 1))]
                a = angle_fn(t)
                ang = math.pi / 2 - side * a        # a = how far the feather swings outward from straight down
                feather(s, (x, y), ang, length_fn(t), width, mats[i % len(mats)])
        if top_mat:
            s.path(bone, 1.1, top_mat)


# ------------------------------------------------------------------ wings

def angelic():
    """Big angel wings: arms rising high, long hanging primaries, three layers of feathers, gold arm edge."""
    s = Sprite(OUT, 128)
    for i, base in enumerate(((255, 255, 255), (246, 248, 252))):
        s.ramp(f'w{i}', base, tuple(c - 18 for c in base), tuple(c - 52 for c in base))
    for i, base in enumerate(((236, 240, 250), (226, 232, 246))):
        s.ramp(f'p{i}', base, tuple(c - 22 for c in base), tuple(c - 60 for c in base))
    s.ramp('gold', (255, 238, 160), (238, 198, 84), (186, 140, 40))
    C, R = 64, 54
    feathered_wings(s, C, R, elbow=(13, -24), wrist=(29, -42), rows=[
        (18, lambda t: 30 + 20 * t, 3.2, ('p0', 'p1'), lambda t: .02 + .5 * t ** 1.5, .05, 1.0),   # primaries
        (15, lambda t: 20 + 12 * t, 3.0, ('w0', 'w1'), lambda t: .05 + .55 * t ** 1.3, .0, .95),     # secondaries
        (13, lambda t: 9 + 6 * t, 2.6, ('w1', 'w0'), lambda t: .15 + .5 * t, .0, .9),                 # coverts
    ], top_mat='gold')
    s.disc((C, R + 1), 3.2, 'gold'); s.color(C, R + 1, (255, 255, 230))
    return s


def demonic():
    """All-black bat wings: tall clawed wrist, long finger bones, scalloped membrane."""
    s = Sprite(OUT, 80)
    s.ramp('skin', (46, 46, 54), (28, 28, 34), (14, 14, 18))
    s.ramp('bone', (78, 78, 88), (54, 54, 62), (34, 34, 40))
    C, R = 40, 36
    for side in (-1, 1):
        X = lambda dx: C + side * dx
        W = (X(18), R - 22)
        tips = [(X(37), R - 14), (X(38), R + 4), (X(31), R + 20), (X(17), R + 26)]
        poly = [(X(2), R - 2), W]
        prev = W
        for tp in tips:
            mid = ((prev[0] + tp[0]) / 2, (prev[1] + tp[1]) / 2)
            pull = (mid[0] + (W[0] - mid[0]) * .22, mid[1] + (W[1] - mid[1]) * .22) if prev is not W else mid
            poly += [pull, tp]
            prev = tp
        root_b = (X(4), R + 12)
        poly += [((tips[-1][0] + root_b[0]) / 2 + side * 1, (tips[-1][1] + root_b[1]) / 2 - 4), root_b]
        s.poly(poly, 'skin')
        s.line((X(2), R - 2), W, 1.3, 'bone')
        for tp in tips:
            s.line(W, tp, .7, 'bone')
        s.line(W, (W[0] + side * 1, W[1] - 6), .8, 'bone')            # claw on the wrist
        s.color(int(W[0] + side * 1), int(W[1] - 7), (120, 120, 132))
    return s


def vine():
    """Living vines instead of a wing: two thick twisting stems curl out and up from the back into spirals,
    with hanging tendrils, big leaves and a few pink flowers."""
    s = Sprite(OUT, 72)
    s.ramp('stem', (120, 96, 56), (92, 70, 40), (62, 46, 26))
    s.ramp('vine', (110, 176, 70), (72, 132, 44), (42, 90, 28))
    s.ramp('leafa', (160, 222, 100), (104, 178, 62), (62, 124, 38))
    s.ramp('leafb', (140, 206, 86), (88, 160, 52), (52, 110, 32))
    C, R = 36, 38
    random.seed(4)
    for side in (-1, 1):
        # main stem: an S-curve out and up ending in a spiral
        pts = []
        for k in range(60):
            t = k / 59
            if t < .7:
                u = t / .7
                pts.append((C + side * (3 + 22 * u), R - 18 * u + 4 * math.sin(u * math.pi * 1.5)))
            else:
                a = (t - .7) / .3 * math.pi * 1.6
                r = 6 * (1 - (t - .7) / .3 * .7)
                cx, cy = C + side * 25, R - 18 + 6
                pts.append((cx + side * r * math.sin(a), cy - r * math.cos(a)))
        for i in range(len(pts) - 1):
            s.line(pts[i], pts[i + 1], 1.6 - .9 * i / len(pts), 'stem' if i < 8 else 'vine')
        # tendrils hanging down, each ending in a small curl
        for t in (.22, .42, .6):
            x0, y0 = pts[int(t * 59)]
            tend = []
            for k in range(22):
                u = k / 21
                tend.append((x0 + side * 3 * math.sin(u * 4) * u, y0 + 20 * u * (1 - .2 * t)))
            for i in range(len(tend) - 1):
                s.line(tend[i], tend[i + 1], .6, 'vine')
            ex, ey = tend[-1]
            for k in range(8):
                a = k / 7 * math.pi * 1.5
                s.put(int(ex + side * 1.8 * math.sin(a)), int(ey + 1.8 - 1.8 * math.cos(a)), 'vine')
        # leaves along the stem
        for j, t in enumerate((.12, .3, .48, .66, .78)):
            x, y = pts[int(t * 59)]
            ang = -math.pi / 2 + side * (.9 if j % 2 else -.4)
            feather(s, (x, y), ang + (0 if side > 0 else math.pi) * 0, 6, 2.2, 'leafa' if j % 2 else 'leafb')
        for t in (.35, .7):                                                     # flowers
            x, y = pts[int(t * 59)]
            x, y = int(x), int(y) - 3
            for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
                s.color(x + dx, y + dy, (255, 140, 186))
            s.color(x, y, (255, 222, 90))
    return s


def cloud():
    """Cloud wings: a fluffy cumulus on each side that rises to a puffed tip, bright tops, soft blue-grey
    bottoms and a few drifting wisps."""
    s = Sprite(OUT, 72)
    s.ramp('top', (255, 255, 255), (244, 248, 255), (222, 232, 248))
    s.ramp('mid', (232, 240, 252), (212, 224, 244), (186, 202, 232))
    s.ramp('low', (196, 212, 238), (168, 188, 226), (138, 160, 210))
    C, R = 36, 40
    for side in (-1, 1):
        # lumpy cumulus: puffs of different sizes climbing out to a big round tip
        puffs = [(4, 0, 7.5), (10, -3, 8.5), (17, -7, 7.0), (22, -13, 6.5), (27, -18, 7.5), (31, -22, 5.5),
                 (13, 3, 6.0), (21, -3, 5.5), (27, -9, 5.0)]
        P = [(C + side * dx, R + dy, r) for dx, dy, r in puffs]
        for x, y, r in P:
            s.disc((x, y + r * .45), r * .92, 'low')
        for x, y, r in P:
            s.disc((x, y + r * .1), r * .9, 'mid')
        for x, y, r in P:
            s.disc((x - side * r * .15, y - r * .3), r * .62, 'top')
        for k, (dx, dy) in enumerate(((8, 12), (16, 9), (24, 3))):       # small puffs drifting below
            s.disc((C + side * dx, R + dy), 2.6 - .4 * k, 'low')
            s.disc((C + side * dx - side * .4, R + dy - .6), 1.7 - .3 * k, 'mid')
    return s


def phoenix():
    """Phoenix wings on fire: long flame-coloured feathers (yellow near the body to deep red at the tips)
    with tongues of fire rising off the arms and burning off every tip, plus floating embers."""
    s = Sprite(OUT, 128)
    s.ramp('y0', (255, 246, 160), (255, 222, 90), (250, 176, 50)); s.ramp('y1', (255, 236, 130), (255, 206, 70), (240, 160, 40))
    s.ramp('o0', (255, 186, 70), (250, 140, 40), (222, 96, 28)); s.ramp('o1', (255, 170, 60), (240, 124, 34), (206, 84, 24))
    s.ramp('r0', (246, 96, 44), (214, 60, 32), (160, 32, 24)); s.ramp('r1', (236, 84, 40), (200, 50, 28), (146, 28, 22))
    s.ramp('fire', (255, 240, 150), (255, 170, 50), (240, 90, 30))
    C, R = 64, 60
    EL, WR = (15, -24), (30, -38)
    PSW = lambda t: .05 + .52 * t ** 1.5
    PL = lambda t: 28 + 20 * t
    feathered_wings(s, C, R, elbow=EL, wrist=WR, rows=[
        (15, PL, 3.2, ('r0', 'r1'), PSW, .05, 1.0),
        (13, lambda t: 18 + 10 * t, 3.0, ('o0', 'o1'), lambda t: .08 + .6 * t ** 1.4, .0, .95),
        (11, lambda t: 9 + 5 * t, 2.6, ('y0', 'y1'), lambda t: .2 + .5 * t, .0, .9),
    ])
    random.seed(11)
    for side in (-1, 1):
        bone = bone_pts(C, R, side, EL, WR)
        for k, (x, y) in enumerate(bone[2::2]):                   # flames licking up off the arm
            h = 5 + 6 * math.sin(k * 1.7) ** 2 + 4 * (k / 12)
            lean = side * (1.5 + k * .15)
            s.poly([(x - 1.6, y), (x + 1.6, y), (x + lean, y - h)], 'fire')
        for t in [i / 14 for i in range(15)]:                    # fire burning off each feather tip
            x, y = bone[int(t * (len(bone) - 1))]
            a = math.pi / 2 - side * PSW(t)
            L = PL(t) + 2
            tx, ty = x + math.cos(a) * L, y + math.sin(a) * L
            s.poly([(tx - 1.5, ty - 1), (tx + 1.5, ty - 1), (tx + side * 2.5, ty + 5)], 'fire')
    for _ in range(60):                                          # embers
        x, y = random.randint(4, 123), random.randint(4, 112)
        if s.mat[y][x] is None:
            s.color(x, y, random.choice([(255, 200, 80), (255, 140, 40), (255, 240, 160)]))
    s.disc((C, R), 3.4, 'r0'); s.color(C, R, (255, 240, 150))
    return s


def butterfly():
    """A real butterfly: pointed forewings and rounded hindwings with tails, bright blue (morpho) fading
    to black edges with white spots, dark veins, a slim body and antennae."""
    s = Sprite(OUT, 64)
    s.ramp('blue', (120, 210, 255), (50, 150, 240), (30, 96, 200))
    s.ramp('edge', (40, 40, 52), (24, 24, 32), (12, 12, 18))
    s.ramp('body', (70, 60, 56), (46, 40, 38), (28, 24, 22))
    C = 32
    for side in (-1, 1):
        X = lambda dx: C + side * dx
        fore = [(X(2), 27), (X(10), 12), (X(20), 5), (X(29), 4), (X(30), 9), (X(27), 18), (X(22), 27), (X(10), 31)]
        hind = [(X(2), 30), (X(12), 31), (X(20), 34), (X(22), 42), (X(17), 50), (X(15), 58), (X(12), 51), (X(6), 50), (X(2), 40)]
        s.poly(fore, 'edge'); s.poly(hind, 'edge')
        inner_f = [(X(4), 26), (X(11), 14), (X(20), 9), (X(25), 9), (X(23), 18), (X(19), 25), (X(9), 28)]
        inner_h = [(X(4), 32), (X(12), 33), (X(18), 36), (X(18), 43), (X(13), 47), (X(6), 46), (X(4), 39)]
        s.poly(inner_f, 'blue'); s.poly(inner_h, 'blue')
        for a, b in (((X(3), 27), (X(24), 10)), ((X(3), 27), (X(21), 22)), ((X(3), 31), (X(16), 44)), ((X(3), 32), (X(18), 37))):
            s.line(a, b, .35, 'edge')                                         # veins
        for (dx, dy) in ((27, 7), (28, 12), (25, 17), (21, 24), (19, 40), (15, 47)):   # white spots on the border
            s.color(X(dx), dy, (245, 245, 250))
    s.line((C, 22), (C, 44), 1.2, 'body')
    s.line((C - 1, 22), (C - 5, 13), .4, 'body'); s.line((C + 1, 22), (C + 5, 13), .4, 'body')
    s.color(C - 5, 12, (70, 60, 56)); s.color(C + 5, 12, (70, 60, 56))
    return s


# ------------------------------------------------------------------ other

def bolt():
    """One giant lightning bolt down the back, white-hot core."""
    s = Sprite(OUT, 48)
    s.ramp('bolt', (255, 250, 170), (255, 220, 60), (220, 160, 20))
    s.ramp('core', (255, 255, 240), (255, 252, 210), (255, 236, 150))
    pts = [(20, 1), (34, 1), (27, 17), (36, 17), (15, 47), (21, 26), (12, 26)]
    s.poly(pts, 'bolt')
    s.poly([(24, 4), (29, 4), (24, 19), (30, 19), (19, 37), (22, 24), (17, 24)], 'core')
    return s


def planet():
    """New idea instead of the rune circle: a little ringed planet floating behind you (purple with swirling
    bands, a tilted golden ring and two tiny moons)."""
    s = Sprite(OUT, 48)
    s.ramp('p1', (190, 140, 255), (140, 90, 220), (90, 50, 160))
    s.ramp('p2', (150, 110, 240), (106, 70, 196), (70, 40, 140))
    s.ramp('ring', (255, 236, 150), (236, 190, 80), (176, 130, 40))
    s.ramp('moon', (236, 236, 244), (200, 200, 214), (150, 150, 168))
    ring = lambda x, y, r0, r1: r0 <= ((x + .5 - 24) / 22) ** 2 + ((y + .5 - 25 + (x + .5 - 24) * .28) / 6) ** 2 <= r1
    s.where(lambda x, y: ring(x, y, .62, 1.0) and (y + .5 - 25 + (x + .5 - 24) * .28) < 0, 'ring')   # back half
    s.disc((24, 24), 12.5, 'p1')
    s.where(lambda x, y: math.hypot(x + .5 - 24, y + .5 - 24) <= 12.5 and int((y + .5 - 24 + (x - 24) * .3) / 3.2) % 2 == 0, 'p2')
    s.where(lambda x, y: ring(x, y, .62, 1.0) and (y + .5 - 25 + (x + .5 - 24) * .28) >= 0, 'ring')  # front half
    s.disc((40, 9), 2.6, 'moon'); s.disc((7, 40), 1.8, 'moon')
    for x, y in ((6, 8), (43, 38), (30, 4), (14, 44)):
        s.color(x, y, (255, 255, 230))
    return s


ITEMS = [
    ("Angelic Wings", angelic, "128px (biggest)"), ("Demonic Wings", demonic, "80px"), ("Vine Wings", vine, "72px"),
    ("Cloud Wings", cloud, "72px"), ("Phoenix Wings", phoenix, "128px (biggest)"), ("Crystal Wings", v1.crystal, "64px (kept)"),
    ("Butterfly Wings", butterfly, "64px"), ("Lightning Bolt", bolt, "48px"), ("Ringed Planet (new)", planet, "48px"),
]


def sheet(path):
    S, cols = 3, 3
    cell = 128 * S
    cw, ch = cell + 40, cell + 80
    rows = (len(ITEMS) + cols - 1) // cols
    out = Image.new('RGBA', (cols * cw + 40, rows * ch + 110), (28, 30, 40, 255))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 21)
    d.text((40, 30), "Cosmetics Crate - round 2 (same pixel scale, so sizes compare)", font=f, fill='white')
    for i, (name, fn, note) in enumerate(ITEMS):
        im = fn().image()
        big = im.resize((im.width * S, im.height * S), Image.NEAREST)
        x0, y0 = 40 + (i % cols) * cw, 100 + (i // cols) * ch
        d.rectangle((x0, y0, x0 + cell, y0 + cell), fill=(38, 40, 52))
        out.alpha_composite(big, (x0 + (cell - big.width) // 2, y0 + (cell - big.height) // 2))
        d.text((x0, y0 + cell + 10), f"{name}", font=f2, fill='white')
        d.text((x0, y0 + cell + 38), note, font=f2, fill=(160, 166, 186))
    out.save(path)


if __name__ == '__main__':
    sheet(os.path.join(HERE, '..', 'cosmetics-collection-v2.png'))
