"""The three Black Market weapons (netherite swords, vanilla enchants only), one per armor set:
- Warden Baton: a black riot baton - steel tip cap, a long shaft with a bevel highlight, a gold band, a ribbed
  rubber grip and a wrist strap loop.
- Rat Claw: a rat's paw worn as a weapon - a grey fur cuff, a pink paw and three long curved ivory claws.
- Radioactive Sword: a glowing toxic-green blade with a darker core and drips, a yellow/black hazard-striped guard,
  a lead-grey grip and a radiation symbol on the pommel."""
import math
from px import Sprite
import parts

OUT = (14, 14, 18)


def baton():
    s = Sprite(OUT)
    s.ramp('rub', (84, 86, 96), (40, 42, 48), (20, 20, 24))
    s.ramp('steel', (236, 240, 246), (170, 176, 188), (100, 106, 120))
    s.ramp('gold', (255, 230, 140), (232, 182, 60), (160, 110, 30))
    s.line((6, 26), (27, 5), 1.55, 'rub')                       # the shaft
    s.line((8.6, 22.6), (26, 5.2), 0.45, 'steel')               # bevel highlight down its length
    s.line((24.6, 7.4), (27.6, 4.4), 1.8, 'steel')              # steel tip cap
    s.line((13.2, 18.8), (14.4, 17.6), 1.75, 'gold')            # gold band above the grip
    for k in range(5):                                          # ribbed rubber grip
        t = k / 4
        x, y = 6.6 + 5.4 * t, 25.4 - 5.4 * t
        s.line((x - 1.1, y - 1.1), (x + 1.1, y + 1.1), 0.5, 'rub')
    s.disc((5, 27), 1.9, 'steel')                               # pommel cap
    s.path([(4, 28), (2.6, 30.2), (4.6, 30.6), (5.2, 29)], 0.5, 'rub')   # wrist strap loop
    return s


def claw():
    s = Sprite(OUT)
    s.ramp('fur', (176, 172, 168), (126, 122, 122), (78, 74, 80))
    s.ramp('pink', (250, 196, 202), (220, 140, 152), (170, 94, 110))
    s.ramp('ivory', (250, 246, 232), (222, 212, 186), (160, 148, 120))
    s.line((3.5, 28.5), (9.5, 22.5), 2.4, 'fur')               # furry cuff (the grip)
    for k in range(4):                                          # fur tufts on the cuff
        x, y = 4.5 + k * 1.8, 27.5 - k * 1.8
        s.put(int(x) + 2, int(y), 'fur')
    s.disc((12, 20), 3.6, 'pink')                               # the paw
    # three long hooked claws fanning out from the paw, each one tapering and curling at the tip
    c = (12, 20)
    for k, ang in enumerate((78, 47, 16)):
        a = math.radians(ang)
        d = (math.cos(a), -math.sin(a))                          # pointing up/right
        n = (d[1], -d[0])                                        # sideways (clockwise) for the hook
        start = (c[0] + d[0] * 2.8, c[1] + d[1] * 2.8)
        pts = []
        for t in range(11):
            tt = t / 10
            L = 13.5 * tt
            hook = -4.0 * tt ** 2.4
            pts.append((start[0] + d[0] * L + n[0] * hook, start[1] + d[1] * L + n[1] * hook))
        for t, (p, q) in enumerate(zip(pts, pts[1:])):
            s.line(p, q, 1.5 * (1 - t / 10) + 0.3, 'ivory')
        s.put(int(start[0]), int(start[1]), 'pink')              # the knuckle each claw grows from
    return s


def radioactive():
    s = Sprite(OUT)
    s.ramp('glow', (214, 255, 150), (110, 236, 60), (40, 150, 30))
    s.ramp('core', (60, 190, 40), (30, 120, 26), (16, 70, 16))
    s.ramp('haz', (255, 226, 70), (232, 186, 20), (150, 110, 10))
    s.ramp('lead', (150, 154, 160), (96, 100, 108), (58, 60, 66))
    s.line((12.5, 19.5), (26.5, 5.5), 2.5, 'glow')              # glowing blade
    s.line((25.5, 6.5), (29, 3), 1.5, 'glow')
    s.line((14, 18), (26, 6), 0.75, 'core')                     # darker core line
    for x, y in ((20, 14), (17, 17), (23, 11)):                 # bright bubbles in the blade
        s.color(x, y, (230, 255, 190))
    s.color(15, 20, (110, 236, 60)); s.color(15, 21, (40, 150, 30))      # a drip off the blade
    # hazard-striped guard: alternating yellow and black bands
    for k in range(8):
        t0, t1 = k / 8, (k + 1) / 8
        p = (8.5 + 7 * t0, 15.5 + 7 * t0)
        q = (8.5 + 7 * t1, 15.5 + 7 * t1)
        s.line(p, q, 1.3, 'haz' if k % 2 == 0 else 'lead')
    s.line((5.2, 26.8), (10.6, 21.4), 1.15, 'lead')             # lead grip
    s.disc((4, 28), 2.3, 'haz')                                 # pommel with a radiation symbol
    s.color(4, 28, OUT)
    for dx, dy in ((0, -2), (2, 1), (-2, 1)):
        s.color(4 + dx, 28 + dy, OUT)
    return s


ALL = [('wardenbaton', 'Warden Baton', baton), ('ratclaw', 'Rat Claw', claw), ('radioactivesword', 'Radioactive Sword', radioactive)]


if __name__ == '__main__':
    from PIL import Image, ImageDraw, ImageFont
    import os
    F = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 22)
    W = Image.new('RGBA', (3 * 300 + 20, 340), (26, 24, 26, 255)); d = ImageDraw.Draw(W)
    for i, (_, name, fn) in enumerate(ALL):
        W.alpha_composite(fn().image().resize((256, 256), Image.NEAREST), (20 + i * 300, 60))
        d.text((148 + i * 300, 30), name, font=F, fill=(230, 224, 212), anchor='mm')
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'blackmarket-weapons.png')
    W.save(out); print(out)
