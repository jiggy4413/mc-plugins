"""Frost Pickaxe and Frost Trident, drawn in the original frost weapons' style and palette
(classic-prison-pack/.../frost/*.png). Gold versions reuse the hand-made gold frost palette: every frost
colour maps to the gold colour at the same pixel of frost_sword.png vs gold_frost_sword.png."""
import os
from px import Sprite
import parts
from PIL import Image

OUT = (14, 22, 40)
ICE = ((196, 236, 255), (120, 200, 245), (60, 140, 210))
STEEL = ((206, 216, 230), (140, 154, 176), (76, 92, 128))
DARK = ((76, 92, 128), (46, 58, 90), (30, 38, 64))
CYAN = (110, 236, 255)
WHITE = (250, 254, 255)

FROST_DIR = os.path.join(os.path.dirname(__file__), '..', '..', 'classic-prison-pack', 'assets', 'minecraft',
                         'textures', 'item', 'frost')


def base():
    s = Sprite(OUT)
    s.ramp('ice', *ICE); s.ramp('steel', *STEEL); s.ramp('dark', *DARK)
    return s


def pickaxe():
    """Frost Pickaxe: a jagged ice-crystal pick head on a steel haft wrapped with ice."""
    s = base()
    s.line((3.5, 29), (18.5, 14), 1.25, 'steel')
    for t in (0.25, 0.5, 0.75):
        x, y = 3.5 + 15 * t, 29 - 15 * t
        s.line((x - .6, y + .6), (x + .6, y - .6), 1.4, 'ice')
    H = (19, 13)
    parts.pick_head(s, H, 'ice', half=13, thick=2.4, bow=0.04)
    for o in (-6, -2, 3, 7):                                    # crystal shards on top of the head
        a = 1.5 - 0.04 * o * o
        p, q = parts.local(H, [(a + 2.0, o), (a + 4.2, o + 0.6)])
        s.line(p, q, .5, 'ice')
        s.color(int(q[0]), int(q[1]), WHITE)
    for o in (-12, 12):                                         # bright points
        a = 1.5 - 0.04 * o * o
        p = parts.local(H, [(a, o)])[0]
        s.color(int(p[0]), int(p[1]), WHITE)
    s.disc((19, 13), 1.8, 'dark')
    s.color(19, 13, CYAN)
    return s


def trident():
    """Frost Trident (melee): steel shaft, three ice prongs with white-hot tips."""
    s = base()
    parts.spear_shaft(s, 'steel', 0.9)
    for t in (0.3, 0.55):
        x, y = 1.5 + 20.5 * t, 30.5 - 20.5 * t
        s.line((x - .6, y + .6), (x + .6, y - .6), 1.3, 'ice')
    parts.trident_head(s, (20.5, 11.5), 'ice')
    s.disc((20.5, 11.5), 1.5, 'dark')
    s.color(20, 11, CYAN)
    img = s.image()
    return s


_GOLD = None


def gold_map():
    """frost colour -> gold frost colour, learned from the two hand-made sword textures."""
    global _GOLD
    if _GOLD is None:
        a = Image.open(os.path.join(FROST_DIR, 'frost_sword.png')).convert('RGBA')
        b = Image.open(os.path.join(FROST_DIR, 'gold_frost_sword.png')).convert('RGBA')
        m = {}
        for (pa, pb) in zip(a.getdata(), b.getdata()):
            if pa[3] and pb[3]:
                m.setdefault(pa[:3], pb[:3])
        _GOLD = m
    return _GOLD


def gold(img):
    m = gold_map()
    keys = list(m)
    out = img.copy(); px = out.load()
    for y in range(out.size[1]):
        for x in range(out.size[0]):
            c = px[x, y]
            if not c[3]:
                continue
            k = c[:3] if c[:3] in m else min(keys, key=lambda k: sum((k[i] - c[i]) ** 2 for i in range(3)))
            px[x, y] = m[k] + (c[3],)
    return out


def backbling_wings():
    """Frost Wings (64x64, centre 32): two raised wings of ice crystal. Pale ice feathers that deepen to blue
    towards the jagged crystal tips, steel bones, white frost along the top edge and a snowflake clasp."""
    s = Sprite(OUT, 64)
    s.ramp('ice', *ICE); s.ramp('steel', *STEEL); s.ramp('dark', *DARK)
    s.ramp('pale', (240, 250, 255), (206, 238, 255), (150, 206, 240))
    C, Y = 32, 28
    for side in (-1, 1):
        f = parts.wing_shape(C, side, root_y=Y, span=22, rise=13, drop=17, scallops=6)
        s.where(lambda x, y: f(x, y) is not None, 'pale')
        s.where(lambda x, y: f(x, y) is not None and f(x, y)[1] > .45, 'ice')
        s.where(lambda x, y: f(x, y) is not None and f(x, y)[2], 'dark')        # crystal tips
        for k in range(1, 6):                                                    # crystal feather separations
            u = k / 6
            x0, y0 = C + side * (3 + 22 * u), Y - 13 * u ** .75
            for t in range(2, 12):
                x, y = int(x0 - side * t * .35), int(y0 + t * 1.1)
                if s.mat[y][x] in ('pale', 'ice'):
                    s.color(x, y, ICE[2] if s.mat[y][x] == 'ice' else ICE[1])
        top = [(C + side * (3 + 22 * u / 10), Y - 13 * (u / 10) ** .75) for u in range(0, 11)]
        s.path(top, 0.8, 'steel')
        for x, y in top[2::2]:                                                   # frost sparkles on the top edge
            s.color(int(x), int(y) - 1, WHITE)
            s.color(int(x), int(y) - 2, CYAN)
    # snowflake clasp
    cx, cy = C, Y - 1
    s.disc((cx, cy), 4.2, 'dark')
    for dx, dy in ((0, -3), (0, 3), (-3, 0), (3, 0), (-2, -2), (2, 2), (-2, 2), (2, -2), (0, -2), (0, 2), (-2, 0), (2, 0)):
        s.color(cx + dx, cy + dy, WHITE)
    s.color(cx, cy, CYAN)
    return s


def scythe():
    """Frost Scythe, redrawn with the sharp blade: an ice blade with a white cutting edge, a steel haft with ice
    wraps and a dark collar with a cyan gem where the blade meets the haft."""
    s = base()
    s.line((3, 29), (22, 10), 1.15, 'steel')
    for t in (0.3, 0.6):
        x, y = 3 + 19 * t, 29 - 19 * t
        s.line((x - .6, y + .6), (x + .6, y - .6), 1.3, 'ice')
    spine, edge = parts.sharp_blade(s, 'ice')
    for x, y in edge[:-2]:
        s.color(int(x), int(y), WHITE)
    s.disc((22, 10), 1.8, 'dark')
    s.color(22, 10, CYAN)
    return s
