"""Agamemnon (Greek warlord) weapons + back bling. Navy-black steel, gold trim, black horsehair crest."""
import math
from px import Sprite
import parts

OUT = (10, 12, 20)
STEEL = ((110, 122, 156), (60, 68, 94), (38, 44, 64))
GOLD = ((255, 222, 120), (226, 170, 52), (160, 108, 26))
HAIR = ((70, 74, 92), (36, 38, 50), (20, 22, 30))
WOOD = ((150, 112, 76), (110, 78, 50), (76, 52, 34))


def base(n=32):
    s = Sprite(OUT, n)
    s.ramp('steel', *STEEL); s.ramp('gold', *GOLD); s.ramp('hair', *HAIR); s.ramp('wood', *WOOD)
    return s


def sword():
    """Sword of Mycenae: a long navy blade with a gold lambda etched near the hilt, a wide gold crossguard whose
    ends curl back like ram horns, and a black horsehair plume hanging from the pommel."""
    s = base()
    a, b = (12.5, 19.5), (28.5, 3.5)
    for k in range(101):                                          # straight blade, tapering to a long point
        t = k / 100
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        w = 2.3 if t < 0.7 else 2.3 * (1 - t) / 0.3
        s.line((x, y), (x + .01, y + .01), max(.5, w), 'steel')
    s.line((14.2, 17.8), (25.5, 6.5), 0.55, 'hair')               # dark fuller
    s.put(16, 15, 'gold'); s.put(17, 14, 'gold'); s.put(15, 14, 'gold')   # little gold lambda on the blade
    s.put(17, 16, 'gold')
    # crossguard: a gold bar with ends that curl back towards the grip (ram horns)
    s.line((8.5, 14.5), (15.5, 21.5), 1.3, 'gold')
    s.path([(8.5, 14.5), (7, 14.5), (6.2, 16), (7.2, 17.2), (8.4, 16.6)], 0.6, 'gold')
    s.path([(15.5, 21.5), (15.5, 23), (14, 23.8), (12.8, 22.8), (13.4, 21.6)], 0.6, 'gold')
    s.line((6, 25.5), (11, 20.5), 1.15, 'wood')                   # leather grip with gold rings
    s.put(8, 23, 'gold'); s.put(9, 22, 'gold')
    s.disc((5, 26.8), 1.5, 'gold')                                # pommel
    for i in range(3):                                            # horsehair plume swinging from the pommel
        s.line((4.5, 27.5), (3 + i * 1.4, 30.5 - i * .3), 0.55, 'hair')
    return s


def axe():
    """Labrys: a double-headed axe on a dark haft with gold bands."""
    s = base()
    s.line((4, 28.5), (24, 8.5), 1.2, 'wood')
    for t in (0.25, 0.5, 0.75):
        x, y = 4 + 20 * t, 28.5 - 20 * t
        s.line((x - .5, y + .5), (x + .5, y - .5), 1.5, 'gold')
    # two crescent blades, mirrored across the haft, centred on the head
    cx, cy = 18.5, 13.5
    ux, uy = .707, -.707       # along the haft
    nx, ny = .707, .707        # across the haft
    def blade(sign):
        def f(x, y):
            dx, dy = x + .5 - cx, y + .5 - cy
            a = dx * ux + dy * uy           # along haft
            c = (dx * nx + dy * ny) * sign  # away from haft
            return 1.2 <= c <= 10 and abs(a) <= 2.2 + (c - 1.2) * 0.85 and (c - 2) ** 2 + a * a <= 72
        return f
    s.where(blade(1), 'steel')
    s.where(blade(-1), 'steel')
    s.where(lambda x, y: s.mat[y][x] == 'steel' and (lambda dx, dy: (abs(dx * nx + dy * ny) - 2) ** 2 + (dx * ux + dy * uy) ** 2 >= 50)(x + .5 - cx, y + .5 - cy), 'gold')
    s.line((cx - 1.4, cy + 1.4), (cx + 1.4, cy - 1.4), 1.8, 'gold')   # gold collar where the heads meet
    s.disc((24.5, 8), 1.3, 'gold')
    return s


def bow(pull=0):
    """Greek recurve: navy limbs that flick outward at the tips, gold caps and grip."""
    s = base()
    parts.bow(s, 'steel', (236, 224, 190), pull, arrow=((150, 112, 76), GOLD[1], (40, 42, 56)), r=1.4)
    s.path([(4, 28.5), (2.5, 30), (1.5, 30.5)], 1.0, 'gold')      # recurved tips
    s.path([(28.5, 3.5), (30, 2.5), (30.5, 1.5)], 1.0, 'gold')
    s.line((3.8, 18), (7.5, 11.5), 1.7, 'gold')                   # gold grip
    s.line((4.2, 17), (7, 12.5), 0.6, 'hair')
    for x, y in [(4, 24), (11, 7), (19, 4)]:
        s.put(x, y, 'gold')
    return s


def scythe():
    """Double scythe: a navy crescent at each end of a dark haft, gold edges, gold bands and a gold boss."""
    s = base()
    pts = parts.double_scythe(s, 'wood', 'steel')
    edge = [(23.5, 4.2), (20.5, 3.8), (16.5, 4.3), (14, 5.2)]
    s.path(edge, 0.45, 'gold')
    s.path([(32 - x, 32 - y) for x, y in edge], 0.45, 'gold')
    for t in (0.3, 0.7):
        x, y = 5 + 22 * t, 27 - 22 * t
        s.line((x - .5, y + .5), (x + .5, y - .5), 1.5, 'gold')
    s.disc((16, 16), 1.9, 'gold')
    s.put(16, 16, 'hair')
    return s


def spear():
    """Double dory: a dark shaft with a gold-edged navy leaf head at each end and a black horsehair tassel."""
    s = base()
    parts.double_spear(s, 'wood', 'steel', edge='gold', length=8.5, width=2.7)
    for p in ((22, 10), (10, 22)):                                # gold collars under each head
        s.line((p[0] - .8, p[1] + .8), (p[0] + .8, p[1] - .8), 1.5, 'gold')
    s.line((14.5, 17.5), (17.5, 14.5), 1.25, 'hair')              # black leather grip
    return s


def pickaxe():
    """Warlord's pick-axe: one side (top left) a long gold-tipped spike, the other (bottom right) a navy crescent
    axe blade, joined by a
    gold crested-helmet boss with a black horsehair crest on top."""
    s = base()
    s.line((3.5, 29), (18.5, 14), 1.3, 'wood')
    for t in (0.3, 0.6):
        x, y = 3.5 + 15 * t, 29 - 15 * t
        s.line((x - .5, y + .5), (x + .5, y - .5), 1.5, 'gold')
    H = (19, 13)
    # the spike: from the head out to the left, curving down a little, gold tip
    pts = [parts.local(H, [(1.5 - 0.035 * o * o, o)])[0] for o in range(0, 15)]
    for k, (p, q) in enumerate(zip(pts, pts[1:])):
        s.line(p, q, 2.3 * (1 - k / 14) + .45, 'gold' if k > 10 else 'steel')
    # the axe side: a crescent blade on the right
    def blade(x, y):
        X, Y = x + .5, y + .5
        c1 = parts.local(H, [(0.5, -6.5)])[0]
        c2 = parts.local(H, [(0.5, -3.2)])[0]
        return math.hypot(X - c1[0], Y - c1[1]) <= 5.6 and math.hypot(X - c2[0], Y - c2[1]) >= 4.4
    s.where(blade, 'steel')
    s.where(lambda x, y: blade(x, y) and math.hypot(x + .5 - parts.local(H, [(0.5, -6.5)])[0][0],
                                                     y + .5 - parts.local(H, [(0.5, -6.5)])[0][1]) >= 4.6, 'gold')
    s.poly(parts.local(H, [(-1.5, 0), (1.5, 0), (1.5, -4), (-1.5, -4)]), 'steel')
    s.disc(H, 2.3, 'gold')                                        # helmet boss
    s.put(19, 13, 'hair'); s.put(18, 13, 'hair')                  # eye slit
    for i in range(4):                                            # crest on top
        s.line((18.5 + i * .5, 11), (21 + i * .9, 7.5 + i * .3), 0.6, 'hair')
    return s


def backbling():
    """Hoplite shield (aspis): navy face, a raised gold rim and a gold lambda (48x48)."""
    s = base(48)
    c = (24, 24)
    s.disc(c, 22.5, 'gold')
    s.disc(c, 19.5, 'steel')
    # gold studs around the rim
    for k in range(16):
        a = 2 * math.pi * k / 16
        s.disc((c[0] + 21 * math.cos(a), c[1] + 21 * math.sin(a)), 0.7, 'hair')
    # lambda
    s.line((24, 11), (13, 36), 2.2, 'gold')
    s.line((24, 11), (35, 36), 2.2, 'gold')
    s.line((24, 12), (24, 13), 2.4, 'gold')
    # Greek-key ring
    for k in range(32):
        a = 2 * math.pi * k / 32
        if k % 2 == 0:
            s.put(int(c[0] + 17 * math.cos(a)), int(c[1] + 17 * math.sin(a)), 'gold')
    return s


def backbling_spears():
    """Crossed Spears (48x48): two crossed dory spears behind a gold laurel wreath with a navy plume."""
    s = base(48)
    for a, b in (((6, 42), (40, 8)), ((42, 42), (8, 8))):
        s.line(a, b, 1.1, 'wood')
        d = ((b[0] - a[0]) / math.hypot(b[0] - a[0], b[1] - a[1]), (b[1] - a[1]) / math.hypot(b[0] - a[0], b[1] - a[1]))
        parts.leaf(s, (b[0] - d[0] * 3, b[1] - d[1] * 3), d, 'steel', 9, 2.6, edge='gold')
        s.line((a[0] + d[0] * 2, a[1] + d[1] * 2), (a[0] + d[0] * 4, a[1] + d[1] * 4), 1.5, 'gold')   # butt cap
    # laurel wreath: two arcs of leaves around the crossing
    c = (24, 25)
    for side in (-1, 1):
        for k in range(9):
            ang = math.radians(100 + k * 17) if side < 0 else math.radians(80 - k * 17)
            x, y = c[0] + 9.5 * math.cos(ang), c[1] + 9.5 * math.sin(ang)
            s.disc((x, y), 1.5, 'gold')
    s.disc(c, 4.2, 'steel')
    s.disc(c, 2.0, 'gold')
    return s


CREST = {(18, 22, 34), (66, 78, 104), (36, 44, 62)}     # the 3D helmet's horsehair crest colours


def is_trim(c):
    """the gold trim colours (warm, saturated) and the wood"""
    r, g, b = c[:3]
    return r > 140 and r > b + 70 and g > b + 30


def is_accent(c):
    """what turns DARK gold on Gold Agamemnon: the gold trim, the wood, the black horsehair"""
    c = tuple(c[:3])
    return is_trim(c) or c in CREST or c in HAIR


class _Swap:
    """Gold Agamemnon colours: the armor/steel goes LIGHT gold, the accents (trim, crest, hair, wood) DARK gold.
    Each group keeps its own shading."""
    def __init__(self, colors):
        import goldify
        self.g = goldify
        lum = goldify.lum
        a = [lum(c) for c in colors if is_accent(c)] or [0, 255]
        p = [lum(c) for c in colors if not is_accent(c)] or [0, 255]
        self.a0, self.a1, self.p0, self.p1 = min(a), max(a), min(p), max(p)

    def __call__(self, c):
        l = self.g.lum(c)
        if is_accent(c):
            return self.g.ramp(0.0 + 0.22 * (l - self.a0) / max(1, self.a1 - self.a0))
        # plates in the same mid-to-bright gold as Gold Hercules / Gold Valentines (top 0.84)
        return self.g.ramp(0.32 + 0.44 * (l - self.p0) / max(1, self.p1 - self.p0))


def gold(sprite_or_img, outline=OUT):
    """Gold Agamemnon: light gold armor with dark gold accents."""
    import goldify
    img = (sprite_or_img.image() if hasattr(sprite_or_img, 'image') else sprite_or_img).convert('RGBA')
    px = img.load()
    cols = [px[x, y] for y in range(img.size[1]) for x in range(img.size[0])
            if px[x, y][3] and (outline is None or px[x, y][:3] != tuple(outline))]
    sw = _Swap(cols)
    out = img.copy(); po = out.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            c = px[x, y]
            if c[3]:
                po[x, y] = (goldify.OUTLINE_GOLD if outline is not None and c[:3] == tuple(outline) else sw(c)) + (c[3],)
    return out


def gold_quads(Q):
    """the same for 3D helmet boxes"""
    sw = _Swap([c for _, c, _ in Q])
    return [(p, sw(c) + (255,), f) for p, c, f in Q]


def pickaxe_crest():
    """Crested pick: a curved navy head with gold tips and a black horsehair crest standing up along its top,
    like the helmet's; gold bands on the haft."""
    s = base()
    s.line((3.5, 29), (16.5, 16), 1.3, 'wood')
    for t in (0.3, 0.6):
        x, y = 3.5 + 13 * t, 29 - 13 * t
        s.line((x - .5, y + .5), (x + .5, y - .5), 1.5, 'gold')
    H = (16.5, 15.5)
    for o in range(-7, 8):                                        # the crest: bristles standing up off the head
        a = 1.5 - 0.05 * o * o
        h = 4.6 - abs(o) * 0.35
        p, q = parts.local(H, [(a + 2.0, o), (a + 2.0 + h, o)])
        s.line(p, q, 0.55, 'hair')
    parts.pick_head(s, H, 'steel', half=12, thick=2.3, bow=0.05, tip_mat='gold', tip_len=3.0)
    s.path([parts.local(H, [(1.5 - 0.05 * o * o + 1.7, o)])[0] for o in range(-8, 9)], 0.6, 'gold')   # crest holder
    s.disc(H, 1.6, 'gold')
    return s


def pickaxe_aspis():
    """Shield pick: a round navy hoplite shield with a gold rim and lambda in the middle of the head, and a long
    navy spike with a gold tip out of each side."""
    s = base()
    s.line((3.5, 29), (16.5, 16), 1.3, 'wood')
    for t in (0.3, 0.6):
        x, y = 3.5 + 13 * t, 29 - 13 * t
        s.line((x - .5, y + .5), (x + .5, y - .5), 1.5, 'gold')
    H = (19, 13)
    for sign in (1, -1):
        pts = [parts.local(H, [(1.0 - 0.04 * o * o, sign * o)])[0] for o in range(3, 15)]
        for k, (p, q) in enumerate(zip(pts, pts[1:])):
            s.line(p, q, 1.9 * (1 - k / 11) + .45, 'gold' if k > 8 else 'steel')
    s.disc(H, 5.0, 'gold')
    s.disc(H, 3.9, 'steel')
    s.line((19, 10.2), (17.2, 15.4), 0.55, 'gold')                # lambda
    s.line((19, 10.2), (20.8, 15.4), 0.55, 'gold')
    return s
