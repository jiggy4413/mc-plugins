"""Craftable spears (PrisonCore spears.yml), drawn like vanilla tools: 16x16, the vanilla stick colours for the
shaft, the vanilla tool colours for the head (a diamond-shaped spearhead pointing to the top right), a leather
binding under the head and a small butt cap. Held like a vanilla sword (minecraft:item/handheld).
To use Mojang's real 1.21.11 spear textures instead, put them in resource-pack/vanilla-spears/ (see build_pack.py)."""
from PIL import Image

STICK = [(40,30,11),(73,54,21),(104,78,30),(137,103,39)]
HEAD = {  # darkest rim, rim, mid, base, highlight
 'wooden':   [(40,30,11),(73,54,21),(104,78,30),(137,103,39),(160,128,68)],
 'stone':    [(45,45,45),(73,73,73),(104,104,104),(126,126,126),(154,154,154)],
 'copper':   [(78,32,18),(140,60,36),(184,88,54),(224,124,86),(246,170,132)],
 'iron':     [(68,68,68),(150,150,150),(196,196,196),(216,216,216),(255,255,255)],
 'golden':   [(117,73,8),(234,180,41),(250,220,70),(253,245,95),(255,255,181)],
 'diamond':  [(14,63,54),(30,192,165),(51,235,203),(110,245,222),(210,252,244)],
 'netherite':[(24,20,21),(57,52,54),(75,69,71),(96,88,92),(130,120,125)],
}
# d = x + y - 15 (across the spear, + = bottom-right), a = x - y (along it, tip a = 15)
HEADROWS = {0: (3, 15), -1: (4, 12), 1: (4, 12), -2: (5, 9), 2: (5, 9)}
def spear(tier):
    H = HEAD[tier]
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); px = im.load()
    for y in range(16):
        for x in range(16):
            d, a = x + y - 15, x - y
            if d in HEADROWS and HEADROWS[d][0] <= a <= HEADROWS[d][1]:
                lo, hi = HEADROWS[d]
                c = {-2: H[1], -1: H[4], 0: H[3], 1: H[2], 2: H[0]}[d]
                if d in (-1, 1) and a == lo: c = H[1] if d < 0 else H[0]       # base corners
                if d == 0 and a >= 13: c = H[4] if a == 15 else H[3]
                if d == 0 and a <= 4: c = H[2]
                px[x, y] = c + (255,)
            elif d in (0, 1) and -13 <= a <= 3 - d:
                if a >= 1 - d: c = (50, 33, 20) if d else (96, 64, 40)          # leather binding under the head
                elif a <= -12: c = H[0] if d else H[2]                          # butt cap
                else: c = STICK[1] if d else STICK[3] if a % 4 == 3 else STICK[2]
                px[x, y] = c + (255,)
    return im

ALL = list(HEAD)


if __name__ == '__main__':
    import os
    sheet = Image.new('RGBA', (len(ALL) * 170 + 10, 180), (30, 28, 32, 255))
    for i, t in enumerate(ALL):
        sheet.alpha_composite(spear(t).resize((160, 160), Image.NEAREST), (10 + i * 170, 10))
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'spears.png')
    sheet.save(out); print(out)
