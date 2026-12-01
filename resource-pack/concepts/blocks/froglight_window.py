"""Ochre froglight retextured as a lit, barred prison window (owner's pick "B3", Nov 2026): warm yellow light
(pale in the middle, amber at the edges) behind three thin iron bars and one crossbar, with bolts where they cross.
Drawn from scratch (not an edit of the vanilla froglight). Used for both the side and the top/bottom textures."""
import math
import random
from PIL import Image

IRON = [(30, 30, 34), (52, 52, 58), (82, 82, 90), (118, 118, 126)]   # dark .. highlight


def glow(seed=7):
    rnd = random.Random(seed)
    im = Image.new('RGBA', (16, 16))
    px = im.load()
    a, b, c = (255, 246, 196), (250, 214, 112), (226, 160, 62)
    for y in range(16):
        for x in range(16):
            t = max(0, min(1, math.hypot(x - 7.5, y - 7.5) / 10.6 + rnd.uniform(-0.06, 0.06)))
            if t < 0.62:
                col = tuple(int(a[i] + (b[i] - a[i]) * min(1, t * 1.6)) for i in range(3))
            else:
                col = tuple(int(b[i] + (c[i] - b[i]) * (t - 0.62) / 0.38) for i in range(3))
            px[x, y] = col + (255,)
    return im


def window(bars=(3, 8, 13), crossbars=(8,)):
    im = glow()
    px = im.load()
    for x in bars:
        for y in range(16):
            px[x, y] = (IRON[2] if y % 4 == 1 else IRON[1]) + (255,)
    for y in crossbars:
        for x in range(16):
            px[x, y] = IRON[2] + (255,)
    for x in bars:
        for y in crossbars:
            px[x, y] = IRON[3] + (255,)                     # bolts
    return im


if __name__ == '__main__':
    import os
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'froglight-window.png')
    window().resize((256, 256), Image.NEAREST).save(out)
    print(out)
