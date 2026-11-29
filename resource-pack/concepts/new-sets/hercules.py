"""Hercules (Mythological Crate) armor concept: a polished bronze muscle cuirass with the Nemean lion's pelt
over the shoulders (paws knotted on the chest), crimson cloth, leather-and-crimson pteruges, bronze greaves
with sandal straps. Helmet: the lion's head worn as a hood (upper jaw and fangs over the brow, mane around the
face, face visible). Concept art only (layers 128x64 at 2 texels/pixel)."""
import math, random, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'helmets-3d'))
_cwd = os.getcwd()
os.chdir(os.path.join(HERE, '..', 'helmets-3d'))
import render as R
from render import Image, solid, player, render
os.chdir(_cwd)

S = 2
BR = (176, 104, 36); BRL = (246, 190, 96); BRD = (92, 50, 18)
FU = (204, 156, 84); FUL = (240, 206, 138); FUD = (146, 102, 50)
MA = (124, 74, 32); MAD = (82, 46, 20)
CR = (176, 30, 36); CRL = (226, 72, 60); CRD = (112, 16, 26)
LE = (112, 76, 44); LED = (76, 50, 28)
IV = (250, 240, 214)


def face_rects(U, V, w, h, d):
    return {'top': (U+d, V, w, d), 'bottom': (U+d+w, V, w, d), 'right': (U, V+d, d, h),
            'front': (U+d, V+d, w, h), 'left': (U+d+w, V+d, d, h), 'back': (U+2*d+w, V+d, w, h)}


def paint(img, U, V, w, h, d, fn):
    px = img.load()
    for face, (fu, fv, fw, fh) in face_rects(U, V, w, h, d).items():
        FW, FH = fw*S, fh*S
        for v in range(FH):
            for u in range(FW):
                c = fn(face, u, v, FW, FH)
                if c:
                    px[fu*S+u, fv*S+v] = c if len(c) == 4 else c + (255,)


def noise(c, u, v, seed, amt=5):
    r = random.Random(u*7919 + v*104729 + seed).randint(-amt, amt)
    return tuple(max(0, min(255, x + r)) for x in c[:3]) + (255,)


def bronze(u, v, seed):
    """polished bronze with a soft vertical sheen"""
    t = (0.5 + 0.5*math.sin(u*0.55 + v*0.08 + seed)) ** 3
    c = tuple(int(BRD[i] + (BRL[i] - BRD[i]) * (0.25 + 0.75*t)) for i in range(3))
    return noise(c, u, v, seed, 3)


def fur(u, v, seed):
    """lion fur: short streaks"""
    r = random.Random((u // 1) * 31 + (v // 3) * 17 + seed).random()
    c = FUL if r > 0.8 else (FUD if r < 0.2 else FU)
    return noise(c, u, v, seed, 4)


def c_body(face, u, v, W, H):
    if face == 'top': return fur(u, v, 10)
    if face == 'bottom': return noise(BRD, u, v, 11)
    if face == 'back':                                                    # the lion pelt hangs down the back
        if v <= 3: return noise(MA if (u + v) % 3 else MAD, u, v, 12)    # mane across the shoulders
        if H - 3 <= v: return noise(CR, u, v, 13) if v < H - 1 else noise(CRD, u, v, 13)
        return fur(u, v, 14)
    if H - 3 <= v:                                                        # crimson cloth belt
        return noise(CRL if v == H - 3 else (CR if v < H - 1 else CRD), u, v, 15)
    if face == 'front':
        cx = W / 2 - .5
        # lion paws draped from both shoulders, crossing to a knot in the middle of the chest
        for side in (-1, 1):
            x0 = cx + side * (W / 2 - 1.5)
            t = v / (H * 0.42)
            if t <= 1 and abs(u - (x0 + (cx - x0) * t)) <= 1.6:
                return noise(FUL if abs(u - (x0 + (cx - x0) * t)) < .6 else FU, u, v, 16)
        if abs(u - cx) <= 1.5 and abs(v - H * 0.43) <= 1.5:
            return noise(MA, u, v, 17)                                    # the knot
        if abs(v - H * 0.43) <= 0.6 and 2 <= abs(u - cx) <= 4.5:
            return IV + (255,)                                            # claws
        # muscle cuirass: pecs and a 2x3 grid of abs
        if abs(u - cx) < 0.6 and v > H * 0.5: return noise(BRD, u, v, 18)
        if v in (int(H * 0.62), int(H * 0.74)) and abs(u - cx) <= W * 0.32: return noise(BRD, u, v, 19)
        if v == int(H * 0.5) and 1 < abs(u - cx) <= W * 0.4: return noise(BRD, u, v, 20)
    if face in ('left', 'right') and v <= 2: return fur(u, v, 21)
    return bronze(u, v, 22)


def c_arm(face, u, v, W, H):
    """bronze pauldron with a fur rim; stops at the shoulder like vanilla"""
    if face == 'top': return fur(u, v, 30)
    if face == 'bottom': return None
    if v >= 10: return None
    if v >= 8: return fur(u, v, 31)
    return bronze(u, v, 32) if v > 1 else noise(BRL, u, v, 33)


def c_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(LED, u, v, 40)
    if v < H - 12: return None
    if v >= H - 3:                                                        # sandal straps over the foot
        return noise(LE if (u + v) % 3 else LED, u, v, 41)
    if v == H - 12: return noise(BRL, u, v, 42)
    if face == 'front' and u == W // 2 - 1: return noise(BRL, u, v, 43)  # greave ridge
    return bronze(u, v, 44)


def c_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(LED, u, v, 50)
    if v <= 13:                                                           # pteruges: hanging strips
        strip = (u // 2) % 2
        if v >= 12: return noise(BRL, u, v, 51) if u % 2 == 0 else noise(LED, u, v, 51)   # bronze studs at the ends
        return noise(CR if strip else LE, u, v, 52) if u % 2 else noise(CRD if strip else LED, u, v, 52)
    return noise(LE, u, v, 53, 4)                                         # leather under-tunic


def c_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(CRD, u, v, 55)
    if v < H - 6: return None
    if v >= H - 2: return noise(BRL, u, v, 56)
    return noise(CR, u, v, 57)


def c_helmet(face, u, v, W, H):
    return None


def hercules_layers():
    l1 = Image.new('RGBA', (128, 64), (0, 0, 0, 0)); l2 = Image.new('RGBA', (128, 64), (0, 0, 0, 0))
    paint(l1, 0, 0, 8, 8, 8, c_helmet)
    paint(l1, 16, 16, 8, 12, 4, c_body)
    paint(l1, 40, 16, 4, 12, 4, c_arm)
    paint(l1, 0, 16, 4, 12, 4, c_boot)
    paint(l2, 16, 16, 8, 12, 4, c_leg_body)
    paint(l2, 0, 16, 4, 12, 4, c_legs)
    return l1, l2


def hercules_helmet3d(dy=0):
    """the Nemean lion's head worn as a hood: a fur cap, the upper jaw jutting over the brow with fangs,
    eyes and ears on top, and a shaggy mane framing the face and falling down the back"""
    Q = []
    def furc(f, u, v, fw, fh):
        r = random.Random(u * 13 + v * 7 + fw).random()
        c = FUL if (f == 'top' and r > .6) else (FUD if r < .25 else FU)
        return c + (255,)
    def manec(f, u, v, fw, fh):
        r = random.Random(u * 29 + fw * 7).random()               # long vertical locks
        return ((MAD if r < .35 else (MA if r < .8 else FUD)) if f != 'top' else MA) + (255,)
    Q += solid(-4.7, 31.0 + dy, -4.7, 9.4, 1.6, 9.4, furc)                   # fur cap
    Q += solid(-4.9, 24.6 + dy, 3.7, 9.8, 7.6, 1.3, manec)                   # mane down the back
    for sx in (-4.9, 3.7):
        Q += solid(sx, 25.4 + dy, -3.6, 1.2, 6.2, 7.4, manec)                # mane down the sides
        Q += solid(sx, 25.0 + dy, -5.1, 1.2, 6.8, 1.5, manec)                # mane framing the face
    Q += solid(-4.9, 30.2 + dy, -5.2, 9.8, 1.0, 1.5, manec)                  # mane over the brow
    def facec(f, u, v, fw, fh):                                   # the lion's face, eyes on the front
        if f == 'front' and v in (1, 2) and (u in (1, 2) or u in (fw - 3, fw - 2)):
            return (250, 200, 60, 255) if v == 1 else (40, 20, 10, 255)
        return furc(f, u, v, fw, fh)
    Q += solid(-3.4, 30.6 + dy, -6.0, 6.8, 3.0, 1.6, facec)                  # the lion's face over the brow
    Q += solid(-2.0, 30.0 + dy, -7.8, 4.0, 1.9, 1.9, furc)                   # muzzle / upper jaw
    Q += solid(-1.0, 31.3 + dy, -8.1, 2.0, 0.8, 0.5, lambda f, u, v, fw, fh: MAD + (255,))    # nose
    for fx in (-1.8, 1.2):                                                    # fangs
        Q += solid(fx, 28.9 + dy, -7.6, 0.6, 1.2, 0.6, lambda f, u, v, fw, fh: IV + (255,))
    for ex in (-4.0, 2.6):                                                    # ears
        Q += solid(ex, 33.2 + dy, -4.2, 1.4, 1.5, 1.2, furc)
    return Q


if __name__ == '__main__':
    os.chdir(os.path.join(HERE, '..', 'helmets-3d'))
    l1, l2 = hercules_layers()
    R.L1, R.L2 = l1, l2
    Q = player(with_helmet3d=False) + hercules_helmet3d(0)
    sh = Image.new('RGBA', (1000, 700), (30, 26, 24, 255))
    for k, (yaw, pitch) in enumerate(((-30, -12), (150, -12), (-90, -8))):
        sh.alpha_composite(render(Q, yaw, pitch, 14, (310, 620)), (10 + k * 320, 40))
    sh.convert('RGB').save(os.path.join(HERE, 'hercules-preview.png'))
    print('ok')
