"""Craftable spears (PrisonCore spears.yml), one per tier like vanilla 1.21.11: a long wooden shaft from the bottom
left corner, a leather binding under the head, a leaf-shaped head in the tier's material with a bright edge, and a
small butt cap in the same material. Same 32x32 style and held size as the crate spears."""
from px import Sprite
import parts

OUT = (28, 22, 18)

TIERS = {
    'wooden':    ((206, 168, 104), (162, 124, 70), (110, 80, 40)),
    'stone':     ((178, 178, 178), (132, 132, 132), (84, 84, 84)),
    'copper':    ((246, 160, 116), (204, 110, 74), (140, 66, 42)),
    'iron':      ((240, 240, 240), (204, 204, 204), (140, 144, 148)),
    'golden':    ((255, 246, 128), (238, 198, 52), (170, 118, 20)),
    'diamond':   ((196, 255, 246), (72, 226, 212), (22, 140, 134)),
    'netherite': ((116, 104, 110), (74, 64, 70), (42, 36, 40)),
}
EDGE = {
    'wooden': (232, 204, 150), 'stone': (214, 214, 214), 'copper': (255, 204, 170), 'iron': (255, 255, 255),
    'golden': (255, 255, 200), 'diamond': (232, 255, 252), 'netherite': (160, 146, 152),
}


def spear(tier):
    s = Sprite(OUT)
    s.ramp('wood', (150, 112, 62), (112, 80, 42), (72, 50, 24))
    s.ramp('wrap', (110, 74, 52), (78, 50, 34), (48, 30, 20))
    s.ramp('head', *TIERS[tier])
    s.ramp('edge', EDGE[tier], EDGE[tier], TIERS[tier][1])
    parts.spear_shaft(s, 'wood', 0.85)
    for k in range(3):                                   # leather binding just under the head
        t = 0.84 + k * 0.045
        x, y = 1.5 + 20.5 * t, 30.5 - 20.5 * t
        s.line((x - .6, y - .6), (x + .6, y + .6), 0.75, 'wrap')
    parts.spear_head(s, 'head', edge='edge', length=11.5, width=3.2)
    s.disc((2.2, 29.8), 1.3, 'head')                     # butt cap
    return s


ALL = list(TIERS)


if __name__ == '__main__':
    from PIL import Image, ImageDraw, ImageFont
    import os
    F = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 18)
    W = Image.new('RGBA', (len(ALL) * 180 + 20, 230), (26, 24, 26, 255)); d = ImageDraw.Draw(W)
    for i, t in enumerate(ALL):
        W.alpha_composite(spear(t).image().resize((160, 160), Image.NEAREST), (20 + i * 180, 50))
        d.text((100 + i * 180, 28), t.title() + ' Spear', font=F, fill=(230, 224, 212), anchor='mm')
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'spears.png')
    W.save(out); print(out)
