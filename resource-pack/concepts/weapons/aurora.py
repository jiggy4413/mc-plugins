"""Aurora (Winter, night-sky counterpart to Winter Nova) weapons + back bling.
Midnight-navy steel, moon-silver blades, northern-lights bands (green -> teal -> violet), little stars."""
import math
from px import Sprite
import parts

OUT = (8, 8, 26)
NAVY = ((96, 108, 176), (46, 52, 104), (26, 28, 62))
SILVER = ((250, 252, 255), (206, 214, 236), (142, 152, 190))
GREEN = ((180, 255, 214), (70, 240, 160), (30, 170, 120))
TEAL = ((170, 250, 255), (60, 214, 230), (24, 140, 170))
VIOLET = ((226, 196, 255), (166, 106, 255), (106, 56, 200))
STAR = (255, 250, 214)


def base(n=32):
    s = Sprite(OUT, n)
    for k, v in dict(navy=NAVY, silver=SILVER, green=GREEN, teal=TEAL, violet=VIOLET).items():
        s.ramp(k, *v)
    return s


def aurora_band(s, a, b, r=0.6, only=None):
    """a line that shifts green -> teal -> violet from a to b (the northern-lights glow)."""
    (x0, y0), (x1, y1) = a, b
    n = 24
    for k in range(n):
        t0, t1 = k / n, (k + 1) / n
        mat = 'green' if t0 < 0.34 else ('teal' if t0 < 0.67 else 'violet')
        p = (x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0)
        q = (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)
        if only is None:
            s.line(p, q, r, mat)
        else:
            s.where(lambda x, y, p=p, q=q: s.mat[y][x] in only and _near(x, y, p, q, r), mat)


def _near(x, y, p, q, r):
    px, py = x + .5, y + .5
    dx, dy = q[0] - p[0], q[1] - p[1]
    L2 = dx * dx + dy * dy or 1
    t = max(0, min(1, ((px - p[0]) * dx + (py - p[1]) * dy) / L2))
    return math.hypot(px - (p[0] + t * dx), py - (p[1] + t * dy)) <= r


def star(s, x, y, big=False):
    s.color(x, y, STAR)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        s.color(x + dx, y + dy, (255, 255, 255) if big else STAR)
    if big:
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            s.color(x + dx, y + dy, STAR)


def sword():
    """Navy blade with a glowing aurora fuller, a crescent-moon crossguard and a star pommel."""
    s = base()
    s.line((12, 20), (25, 7), 2.6, 'navy')
    s.line((24, 8), (28.5, 3.5), 1.7, 'navy')
    s.line((14.8, 21.2), (27, 9), 0.7, 'silver')              # moon-silver cutting edge
    aurora_band(s, (13.5, 18.5), (26, 6), 0.75)                # the northern-lights fuller
    # crescent-moon crossguard: a silver moon lying across the blade, horns pointing up the blade
    s.where(lambda x, y: math.hypot(x + .5 - 11.2, y + .5 - 20.8) <= 5.6
            and math.hypot(x + .5 - 13.4, y + .5 - 18.6) >= 4.4, 'silver')
    s.line((4.5, 27), (10, 21.5), 1.2, 'navy')
    for x, y in [(6, 25), (8, 23)]:
        s.put(x, y, 'teal')
    star(s, 3, 28, big=True)
    return s


def axe():
    """The axe head is a crescent moon (silver) with an aurora glow along its edge; a star on the haft."""
    s = base()
    s.line((4, 28.5), (21.5, 11), 1.2, 'navy')
    H = (18.5, 13.5)
    def moon(x, y):
        X, Y = x + .5, y + .5
        c1 = parts.local(H, [(0, 4)])[0]
        c2 = parts.local(H, [(1.5, 1.2)])[0]
        return math.hypot(X - c1[0], Y - c1[1]) <= 9.4 and math.hypot(X - c2[0], Y - c2[1]) >= 6.4
    s.where(moon, 'silver')
    def rim(x, y):
        X, Y = x + .5, y + .5
        c1 = parts.local(H, [(0, 4)])[0]
        return moon(x, y) and math.hypot(X - c1[0], Y - c1[1]) >= 7.9
    edge = [(x, y) for y in range(32) for x in range(32) if rim(x, y)]
    for x, y in edge:                                           # aurora glow along the cutting edge
        t = (x - y + 32) / 64
        s.put(x, y, 'green' if t < 0.45 else ('teal' if t < 0.6 else 'violet'))
    s.poly(parts.local(H, [(-2.5, -1.5), (2.5, -1.5), (2.5, 2), (-2.5, 2)]), 'navy')
    star(s, 19, 13)
    return s


def bow(pull=0):
    """Navy limbs wrapped in an aurora ribbon, star tips, a pale aurora string."""
    s = base()
    limb = parts.bow(s, 'navy', (200, 255, 236), pull, arrow=(SILVER[2], SILVER[0], VIOLET[1]), r=1.5)
    for (x, y), m in zip(limb[1:-1], ['green', 'teal', 'teal', 'violet', 'violet']):
        s.put(int(x), int(y), m)
        s.put(int(x) + 1, int(y), m)
    s.line((3.8, 18), (7.5, 11.5), 1.6, 'silver')
    star(s, 3, 29)
    star(s, 29, 3)
    return s


def scythe():
    """A crescent-moon blade with a glowing aurora edge on a navy haft."""
    s = base()
    s.line((3, 29), (22, 10), 1.2, 'navy')
    for t in (0.3, 0.6):
        x, y = 3 + 19 * t, 29 - 19 * t
        s.put(int(x), int(y), 'teal')
    parts.crescent(s, [(22.5, 9.5), (21, 5.5), (17, 3.2), (11, 3), (5.5, 4.5), (2, 8)],
                   [2.6, 2.8, 2.6, 2.1, 1.4, 0.6], 'silver')
    pts = [(19.5, 7.3), (16, 5.8), (11, 5.6), (6, 6.6), (3, 8.3)]
    for (p, q), m in zip(zip(pts, pts[1:]), ['green', 'teal', 'teal', 'violet']):
        s.line(p, q, .65, m)
    star(s, 22, 10, big=True)
    return s


def pickaxe():
    """Starfall pick: a navy head that sweeps into two silver comet points trailing aurora light."""
    s = base()
    s.line((3.5, 29), (18.5, 14), 1.3, 'navy')
    for t in (0.3, 0.6):
        x, y = 3.5 + 15 * t, 29 - 15 * t
        s.put(int(x), int(y), 'teal')
    H = (19, 13)
    parts.pick_head(s, H, 'navy', half=13.5, thick=2.6, bow=0.04, tip_mat='silver', tip_len=4.5)
    # aurora trails along the top of the head
    for o0, o1, m in ((-9, -4, 'green'), (-4, 1, 'teal'), (1, 6, 'teal'), (6, 10, 'violet')):
        p = parts.local(H, [(1.5 - 0.04 * o0 * o0 + 1.6, o0)])[0]
        q = parts.local(H, [(1.5 - 0.04 * o1 * o1 + 1.6, o1)])[0]
        s.line(p, q, .5, m)
    star(s, 19, 13, big=True)
    return s


def trident():
    """Melee trident: navy shaft, three moon-silver prongs with aurora tips, a star where they meet."""
    s = base()
    parts.spear_shaft(s, 'navy', 0.9)
    for t in (0.35, 0.6):
        x, y = 1.5 + 20.5 * t, 30.5 - 20.5 * t
        s.put(int(x), int(y), 'teal')
    parts.trident_head(s, (20.5, 11.5), 'silver', tips=('green', 'teal', 'violet'))
    star(s, 20, 12)
    return s


def backbling():
    """Aurora Moon (48x48): a silver crescent moon with stars, a ribbon of northern lights behind it."""
    s = base(48)
    # the aurora ribbon: three wavy bands sweeping across
    for i, m in enumerate(['green', 'teal', 'violet']):
        prev = None
        for k in range(4, 45):                                  # stops short of the edges
            x = k
            y = 18 + i * 4 + 4 * math.sin(k / 7.0 + i * 0.8)
            if prev:
                s.line(prev, (x, y), 1.6, m)
            prev = (x, y)
    # crescent moon in front
    s.where(lambda x, y: math.hypot(x + .5 - 22, y + .5 - 24) <= 13 and math.hypot(x + .5 - 28, y + .5 - 20) >= 10.5, 'silver')
    for x, y, b in [(36, 8, True), (40, 32, False), (31, 38, True), (8, 8, False), (12, 40, False), (43, 16, False)]:
        star(s, x, y, big=b)
    return s


def is_glow(c):
    """the northern-lights colours, kept as they are on the gold versions (like the red gems on Valentines)."""
    r, g, b = c[:3]
    return (g > r + 60 and g >= b - 40) or (b > g + 60 and r > g + 20)


# Gold Aurora uses the light end of the gold palette (bright, pale gold), like the server owner asked
LIGHT = dict(lo=0.45, hi=0.97)


def gold(sprite_or_img, outline=OUT):
    """Gold Aurora: navy and silver go light gold (goldify), the aurora glow keeps its colours."""
    import goldify
    img = sprite_or_img.image() if hasattr(sprite_or_img, 'image') else sprite_or_img
    g = goldify.gold_image(img, outline, **LIGHT)
    gp, op = g.load(), img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            if op[x, y][3] and is_glow(op[x, y]):
                gp[x, y] = op[x, y]
    return g


def backbling_wings():
    """Aurora Wings (64x64, centre 32): raised midnight-navy wings with the northern lights flowing across them
    (green -> teal -> violet from the root to the tips), a moon-silver leading edge, stars, and a crescent-moon clasp."""
    s = base(64)
    C, Y = 32, 28
    for side in (-1, 1):
        f = parts.wing_shape(C, side, root_y=Y, span=22, rise=13, drop=17, scallops=6)
        s.where(lambda x, y: f(x, y) is not None, 'navy')
        def band(x, y, lo, hi):
            r = f(x, y)
            if r is None:
                return False
            u, dpt, _ = r
            mid = 0.48 + 0.12 * math.sin(u * 9)            # a wavy ribbon through the middle of the wing
            return lo <= dpt - mid <= hi
        for m, (lo, hi) in (('green', (-.21, -.07)), ('teal', (-.07, .07)), ('violet', (.07, .21))):
            s.where(lambda x, y, lo=lo, hi=hi: band(x, y, lo, hi), m)
        s.where(lambda x, y: f(x, y) is not None and f(x, y)[2], 'silver')       # silver feather tips
        top = [(C + side * (3 + 22 * u / 10), Y - 13 * (u / 10) ** .75) for u in range(0, 11)]
        s.path(top, 0.9, 'silver')
        for k in range(1, 6):                                                    # feather separations
            u = k / 6
            x0, y0 = C + side * (3 + 22 * u), Y - 13 * u ** .75
            for t in range(3, 10):
                x, y = int(x0 - side * t * .35), int(y0 + t * 1.1)
                if s.mat[y][x] == 'navy':
                    s.color(x, y, NAVY[2])
        for x, y in ((C + side * 12, Y + 4), (C + side * 19, Y - 3), (C + side * 8, Y + 11), (C + side * 22, Y + 6)):
            if s.mat[y][x] == 'navy':
                star(s, x, y)
    # crescent-moon clasp with a star
    s.disc((C, Y - 1), 3.8, 'navy')
    s.where(lambda x, y: math.hypot(x + .5 - C, y + .5 - (Y - 1)) <= 3.3
            and math.hypot(x + .5 - (C + 1.6), y + .5 - (Y - 2.4)) >= 2.6, 'silver')
    s.color(C + 1, Y - 1, STAR)
    return s
