"""Aurora (Winter, night-sky counterpart to Winter Nova) armor concept: midnight-navy plate with flowing
northern-lights bands (green -> teal -> violet), moon-silver trim and little stars. Helmet: a silver crown of
aurora crystal spikes with a star on each, face visible. Concept art only (layers 128x64 at 2 texels/pixel)."""
import math, random, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'helmets-3d'))
_cwd = os.getcwd()
os.chdir(os.path.join(HERE, '..', 'helmets-3d'))
import render as R
from render import Image, ImageDraw, ImageFont, solid, player, render
os.chdir(_cwd)

S = 2
NV = (46, 52, 104); NVL = (82, 92, 156); NVD = (26, 28, 62)
SI = (210, 218, 238); SIL = (250, 252, 255); SID = (142, 152, 190)
GR = (70, 240, 160); TE = (60, 214, 230); VI = (166, 106, 255)
ST = (255, 250, 214)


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


def navy(u, v, seed):
    """polished midnight steel with a soft sheen"""
    t = (0.5 + 0.5*math.sin(u*0.35 + v*0.1 + seed)) ** 3
    c = tuple(int(NVD[i] + (NVL[i] - NVD[i]) * (0.25 + 0.6*t)) for i in range(3))
    return noise(c, u, v, seed, 3)


def starfield(u, v, seed):
    """a few tiny stars scattered on the navy plate"""
    r = random.Random(u * 131 + v * 977 + seed)
    return r.random() < 0.012


def aurora_at(u, v, W, phase=0.0, width=2.2):
    """the flowing bands: returns a colour if (u,v) is on one of three waves, else None"""
    for i, col in enumerate((GR, TE, VI)):
        y = 6 + i * 3.2 + 3.0 * math.sin(u / W * 2 * math.pi + phase + i * 0.7)
        if abs(v - y) <= width / 2:
            light = tuple(min(255, c + 50) for c in col)
            return light if v < y else col
    return None


def silver(u, v, seed):
    return noise(SIL if (u + v) % 6 == 0 else SI, u, v, seed, 3)


def c_body(face, u, v, W, H):
    if face == 'top': return silver(u, v, 10)
    if face == 'bottom': return navy(u, v, 11)
    if v <= 1: return silver(u, v, 12)                                   # silver collar
    if H - 3 <= v: return silver(u, v, 13) if v < H - 1 else noise(SID, u, v, 13)   # belt
    if face in ('front', 'back', 'left', 'right'):
        c = aurora_at(u, v - 2, W, phase=0.0 if face == 'front' else 1.5)
        if c and v < H * 0.62: return noise(c, u, v, 14, 4)
        if face == 'front' and abs(u - (W/2 - .5)) <= 1 and H*0.66 <= v <= H - 4:   # star buckle
            return ST + (255,)
        if starfield(u, v, 15): return ST + (255,)
    return navy(u, v, 16)


def c_arm(face, u, v, W, H):
    """moon-silver shoulder guards with an aurora rim; stops at the shoulder like vanilla"""
    if face == 'top': return silver(u, v, 30)
    if face == 'bottom': return None
    if v >= 10: return None
    if v >= 8: return noise((GR, TE, VI)[(u // 3) % 3], u, v, 31, 4)
    return silver(u, v, 32) if (u + v // 2) % 5 else noise(SID, u, v, 32)


def c_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(NVD, u, v, 40)
    if v < H - 11: return None
    if v >= H - 2: return silver(u, v, 41)
    if v in (H - 11, H - 10): return noise((GR, TE, VI)[(u // 3) % 3], u, v, 42, 4)
    if face == 'front' and abs(u - (W/2 - .5)) <= 1 and abs(v - (H - 6)) <= 1: return ST + (255,)
    return navy(u, v, 43)


def c_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(NVD, u, v, 50)
    if v <= 2: return silver(u, v, 51)
    if 10 <= v <= 14:                                                   # aurora band round the knees
        return noise((GR, TE, VI)[min(2, (v - 10) // 2)], u, v, 52, 4)
    if face == 'front' and 11 <= v <= 13 and abs(u - (W/2 - .5)) <= 1: return ST + (255,)
    if starfield(u, v, 53): return ST + (255,)
    return navy(u, v, 54)


def c_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(NVD, u, v, 55)
    if v < H - 6: return None
    if v >= H - 2: return silver(u, v, 56)
    return navy(u, v, 57)


def c_helmet(face, u, v, W, H):
    return None


def aurora_layers():
    l1 = Image.new('RGBA', (128, 64), (0, 0, 0, 0)); l2 = Image.new('RGBA', (128, 64), (0, 0, 0, 0))
    paint(l1, 0, 0, 8, 8, 8, c_helmet)
    paint(l1, 16, 16, 8, 12, 4, c_body)
    paint(l1, 40, 16, 4, 12, 4, c_arm)
    paint(l1, 0, 16, 4, 12, 4, c_boot)
    paint(l2, 16, 16, 8, 12, 4, c_leg_body)
    paint(l2, 0, 16, 4, 12, 4, c_legs)
    return l1, l2


def aurora_helmet3d(dy=0):
    """a moon-silver crown: a circlet round the brow with a ring of aurora crystal spikes, a star on each"""
    Q = []
    SIc = lambda f, u, v, fw, fh: (SIL + (255,)) if f == 'top' else ((SI + (255,)) if f in ('front', 'left') else (SID + (255,)))
    Q += solid(-4.6, 29.0 + dy, -4.6, 9.2, 1.1, 9.2, lambda f, u, v, fw, fh: None if f in ('top', 'bottom') else SIc(f, u, v, fw, fh))
    cols = (GR, TE, VI, TE)
    n = 12
    for i in range(n):
        a = i / n * 2 * math.pi
        x, z = math.cos(a) * 4.35 - 0.35, math.sin(a) * 4.35 - 0.35
        front = math.sin(a) < -0.5                      # taller spikes at the front
        h = 3.0 if front else (2.2 if i % 2 == 0 else 1.6)
        col = cols[i % 4]
        lt = tuple(min(255, c + 60) for c in col)
        cf = lambda f, u, v, fw, fh, col=col, lt=lt: (lt + (255,)) if f in ('top', 'front', 'left') else (col + (255,))
        Q += solid(x, 30.1 + dy, z, 0.7, h, 0.7, cf)
        Q += solid(x + 0.15, 30.1 + h + dy, z + 0.15, 0.4, 0.5, 0.4, lambda f, u, v, fw, fh: ST + (255,))
    Q += solid(-0.7, 29.2 + dy, -5.0, 1.4, 1.4, 0.5, lambda f, u, v, fw, fh: ST + (255,))   # star gem on the brow
    return Q


if __name__ == '__main__':
    os.chdir(os.path.join(HERE, '..', 'helmets-3d'))
    l1, l2 = aurora_layers()
    R.L1, R.L2 = l1, l2
    Q = player(with_helmet3d=False) + aurora_helmet3d(0)
    BG = (20, 24, 40, 255)
    sh = Image.new('RGBA', (1000, 700), BG)
    for k, (yaw, pitch) in enumerate(((-30, -12), (150, -12), (-90, -8))):
        sh.alpha_composite(render(Q, yaw, pitch, 14, (310, 620)), (10 + k * 320, 40))
    sh.convert('RGB').save(os.path.join(HERE, 'aurora-preview.png'))
    print('ok')
