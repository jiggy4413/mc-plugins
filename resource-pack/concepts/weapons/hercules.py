"""Hercules (Mythological Crate) weapons + back blings. Polished bronze, the tawny Nemean lion's fur and mane,
olive wood and crimson cloth. Gold Hercules turns the bronze, fur and wood gold; the crimson stays red."""
import math
from px import Sprite
import parts

OUT = (30, 16, 8)
BRONZE = ((240, 184, 120), (190, 122, 60), (122, 74, 34))
FUR = ((240, 206, 138), (204, 156, 84), (146, 102, 50))
MANE = ((176, 112, 52), (124, 74, 32), (82, 46, 20))
WOOD = ((156, 128, 84), (112, 86, 54), (74, 54, 32))
CRIMSON = ((226, 72, 60), (176, 30, 36), (112, 16, 26))
IVORY = (250, 240, 214)


def base(n=32):
    s = Sprite(OUT, n)
    for k, v in dict(bronze=BRONZE, fur=FUR, mane=MANE, wood=WOOD, crimson=CRIMSON).items():
        s.ramp(k, *v)
    return s


def lion_face(s, c, r=2.6):
    """a small mane-ringed bronze boss (the lion emblem at item size)."""
    s.disc(c, r + 1.1, 'mane')
    s.disc(c, r, 'bronze')
    s.put(int(c[0]), int(c[1]), 'crimson')


def sword():
    """Kopis: a heavy bronze blade that curves forward and widens towards the tip, crimson grip, lion pommel."""
    s = base()
    a, b = (11, 21), (28, 4)
    for k in range(101):
        t = k / 100
        x = a[0] + (b[0] - a[0]) * t + 2.2 * math.sin(math.pi * t) * 0.707
        y = a[1] + (b[1] - a[1]) * t + 2.2 * math.sin(math.pi * t) * 0.707
        w = 1.3 + 1.9 * t if t < 0.82 else 2.85 * (1 - t) / 0.18
        s.line((x, y), (x + .01, y + .01), max(.5, w), 'bronze')
    for k in range(8, 90, 2):                                     # pale cutting edge on the inside curve
        t = k / 100
        x = a[0] + (b[0] - a[0]) * t + 2.2 * math.sin(math.pi * t) * 0.707
        y = a[1] + (b[1] - a[1]) * t + 2.2 * math.sin(math.pi * t) * 0.707
        w = 1.3 + 1.9 * t if t < 0.82 else 2.85 * (1 - t) / 0.18
        s.color(int(x - (w - .5) * .707), int(y - (w - .5) * .707), IVORY)
    s.line((7.5, 16.5), (15.5, 24.5), 1.3, 'bronze')              # crossguard
    s.line((5, 26.5), (10, 21.5), 1.2, 'crimson')                 # crimson grip
    lion_face(s, (4, 28), 1.6)
    return s


def axe():
    """Double-bit axe: two broad, straight-edged bronze blades with crimson wraps, a lion face where they meet."""
    s = base()
    s.line((4, 28.5), (23.5, 9), 1.25, 'wood')
    for t in (0.2, 0.42):
        x, y = 4 + 19.5 * t, 28.5 - 19.5 * t
        s.line((x - .6, y + .6), (x + .6, y - .6), 1.4, 'crimson')
    H = (19, 13)
    for sign in (1, -1):
        s.poly(parts.local(H, [(-2.2, 1.5 * sign), (2.2, 1.5 * sign), (5.2, 9.5 * sign), (-5.2, 9.5 * sign)]), 'bronze')
        s.path(parts.local(H, [(-5.0, 9.0 * sign), (5.0, 9.0 * sign)]), 0.55, 'fur')
    lion_face(s, H, 1.8)
    return s


def spear():
    """Double spear: broad bronze heads at both ends, crimson tassels below each head, a lion face in the middle."""
    s = base()
    parts.double_spear(s, 'wood', 'bronze', length=8.5, width=2.9)
    for p in ((21.5, 10.5), (10.5, 21.5)):
        s.line((p[0] - .9, p[1] + .9), (p[0] + .9, p[1] - .9), 1.6, 'crimson')
    lion_face(s, (16, 16), 1.6)
    return s


def scythe():
    """Double scythe: a bronze crescent at each end, an olive haft wrapped in lion fur, a lion face at the centre."""
    s = base()
    pts = parts.double_scythe(s, 'wood', 'bronze')
    edge = [(23.5, 3.6), (20.5, 3.0), (16.5, 3.6)]
    for path in (edge, [(32 - x, 32 - y) for x, y in edge]):
        for x, y in path:
            s.color(int(x), int(y), IVORY)
    for t in (0.3, 0.7):
        x, y = 5 + 22 * t, 27 - 22 * t
        s.line((x - .6, y + .6), (x + .6, y - .6), 1.5, 'fur')
    lion_face(s, (16, 16), 1.6)
    return s


def bow(pull=0):
    """Hercules' bow: olive-wood limbs with bronze caps, a lion-fur grip and a crimson-fletched arrow."""
    s = base()
    parts.bow(s, 'wood', (236, 224, 190), pull, arrow=(WOOD[1], BRONZE[0], CRIMSON[1]), r=1.5)
    s.line((3.8, 18), (7.5, 11.5), 1.8, 'fur')
    s.line((4.3, 17), (7, 12.5), 0.6, 'mane')
    for p in ((4, 28.5), (28.5, 3.5)):
        s.disc(p, 1.6, 'bronze')
    return s


def pickaxe():
    """Labours pick: a heavy bronze head with fur-wrapped points, crimson bindings, a lion face on the head."""
    s = base()
    s.line((3.5, 29), (18.5, 14), 1.35, 'wood')
    for t in (0.3, 0.6):
        x, y = 3.5 + 15 * t, 29 - 15 * t
        s.line((x - .6, y + .6), (x + .6, y - .6), 1.5, 'crimson')
    H = (19, 13)
    parts.pick_head(s, H, 'bronze', half=13.5, thick=2.8, bow=0.045)
    for o in (-11, 11):
        p = parts.local(H, [(1.5 - 0.045 * o * o, o)])[0]
        s.color(int(p[0]), int(p[1]), IVORY)
    lion_face(s, H, 2.0)
    return s


def backbling_lion():
    """Nemean Lion (48x48): the lion's head with a huge shaggy mane, fangs and bronze eyes."""
    s = base(48)
    c = (24, 23)
    for k in range(22):                                           # shaggy mane: overlapping tufts all round
        a = 2 * math.pi * k / 22
        r = 17.5 + (1.5 if k % 2 else 0)
        s.disc((c[0] + r * math.cos(a) * .95, c[1] + r * math.sin(a)), 4.2, 'mane')
    s.disc(c, 17, 'mane')
    s.disc(c, 12, 'fur')
    for side in (-1, 1):
        s.disc((c[0] + side * 9, c[1] - 9.5), 2.6, 'fur')        # ears
        s.disc((c[0] + side * 9, c[1] - 9.5), 1.2, 'mane')
        s.poly([(c[0] + side * 7.5, c[1] - 3.5), (c[0] + side * 2.5, c[1] - 2.8),
                (c[0] + side * 3, c[1] - .8), (c[0] + side * 7, c[1] - 1.4)], 'bronze')   # bronze eyes
        s.color(c[0] + side * 4 - (1 if side < 0 else 0), c[1] - 2, OUT)
    s.poly([(c[0] - 3, c[1] + 1), (c[0] + 3, c[1] + 1), (c[0] + 1.5, c[1] + 4), (c[0] - 1.5, c[1] + 4)], 'mane')   # nose
    s.disc((c[0], c[1] + 8), 4.6, 'fur')                          # muzzle
    s.line((c[0] - 4, c[1] + 8.5), (c[0] + 4, c[1] + 8.5), 0.6, 'mane')   # mouth
    for side in (-1, 1):                                          # fangs
        s.line((c[0] + side * 2.5, c[1] + 9), (c[0] + side * 2.3, c[1] + 12), 0.7, 'crimson')
        s.color(c[0] + side * 2 - (1 if side < 0 else 0), c[1] + 10, IVORY)
        s.color(c[0] + side * 2 - (1 if side < 0 else 0), c[1] + 11, IVORY)
    return s


def backbling_club():
    """Club of Hercules (48x48): a huge knotted olive-wood club with bronze bands, worn slanted, a crimson ribbon."""
    s = base(48)
    a, b = (12, 43), (35, 7)
    n = 40
    for k in range(n + 1):                                        # thickens towards the head
        t = k / n
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        s.line((x, y), (x + .01, y + .01), 2.2 + 4.2 * t ** 1.6, 'wood')
    import random
    rnd = random.Random(7)
    for k in range(9):                                            # knots
        t = 0.35 + 0.6 * rnd.random()
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        side = rnd.choice((-1, 1))
        w = 2.2 + 4.2 * t ** 1.6
        s.disc((x + side * (w - .5) * .84, y + side * (w - .5) * .54), 1.5, 'mane')
    for t in (0.15, 0.55, 0.8):                                   # bronze bands
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        w = 2.2 + 4.2 * t ** 1.6
        s.line((x - w * .84, y - w * .54), (x + w * .84, y + w * .54), 1.1, 'bronze')
    s.line((13.5, 36), (17.5, 38.6), 1.6, 'crimson')               # crimson grip wrap with two ribbon tails
    s.path([(15.5, 38), (18, 42), (17, 45)], 0.8, 'crimson')
    s.path([(15.5, 38), (13, 42.5), (14, 45)], 0.8, 'crimson')
    return s


def gold(sprite_or_img):
    """Gold Hercules: bronze, fur and wood go gold (goldify); crimson stays red like the gems on Valentines."""
    import goldify
    img = sprite_or_img.image() if hasattr(sprite_or_img, 'image') else sprite_or_img
    return goldify.gold_image(img, OUT)
