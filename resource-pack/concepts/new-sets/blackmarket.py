"""The three Black Market armor sets (look only, vanilla enchants): Prisoner, Warden and Sewer Rat.
Concept art (layers 128x64 at 2 texels/pixel, 3D helmets), same pipeline as hercules.py.

- Prisoner: an orange jumpsuit with an inmate number patch, steel shackles and chain at the wrists and ankles,
  worn sneakers; helmet: an orange cap with a black brim.
- Warden: dark navy riot gear with black plates, a gold badge, a duty belt with keys; helmet: a riot helmet with
  the dark visor flipped up (face visible) and a gold star.
- Sewer Rat: a grey rat - shaggy grey fur, pale belly, pink paws with claws, a long pink tail down the back of the
  legs; helmet: a rat's head (big round pink-lined ears, long snout over the brow with a pink nose, whiskers,
  buck teeth and beady red eyes)."""
import math, random, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'helmets-3d'))
_cwd = os.getcwd()
os.chdir(os.path.join(HERE, '..', 'helmets-3d'))
import render as R
from render import Image, solid, player, render
os.chdir(_cwd)

S = 2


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


def layers(body, arm, boot, legs, leg_body):
    l1 = Image.new('RGBA', (128, 64), (0, 0, 0, 0)); l2 = Image.new('RGBA', (128, 64), (0, 0, 0, 0))
    paint(l1, 16, 16, 8, 12, 4, body)
    paint(l1, 40, 16, 4, 12, 4, arm)
    paint(l1, 0, 16, 4, 12, 4, boot)
    paint(l2, 16, 16, 8, 12, 4, leg_body)
    paint(l2, 0, 16, 4, 12, 4, legs)
    return l1, l2


def flat(c):
    return lambda f, u, v, fw, fh: c + (255,)


# =================================================================== Prisoner
OR = (232, 112, 30); ORL = (252, 150, 64); ORD = (170, 72, 16)
STL = (196, 200, 208); STD = (112, 116, 128); WH = (238, 238, 232); BK = (30, 30, 34)
SNK = (220, 220, 214); SNKD = (150, 150, 146)


def orange(u, v, seed):
    c = ORD if (u + seed) % 7 == 0 else OR                      # seams
    return noise(c, u, v, seed, 4)


def p_body(face, u, v, W, H):
    if face == 'top': return orange(u, v, 1)
    if face == 'bottom': return noise(ORD, u, v, 2)
    if v <= 1: return noise(ORD, u, v, 3)                        # collar
    if face == 'front':
        if abs(u - (W / 2 - .5)) < .6 and v < H - 3: return noise(ORD, u, v, 4)   # zip
        if 3 <= u <= 7 and 4 <= v <= 7:                          # white number patch with black digits
            return BK + (255,) if (v in (5, 6) and u in (4, 6)) else WH + (255,)
    if face == 'back' and 3 <= v <= 6 and 2 <= u <= W - 3:      # "INMATE" band across the back
        return noise(WH if (u + v) % 4 else BK, u, v, 5, 2)
    return orange(u, v, 6)


def p_arm(face, u, v, W, H):
    if face == 'top': return orange(u, v, 10)
    if face == 'bottom': return None
    if v >= 10: return None
    return orange(u, v, 11) if v < 8 else noise(ORD, u, v, 12)


def p_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(SNKD, u, v, 20)
    if v < H - 11: return None
    if v in (H - 11, H - 10): return noise(STL if u % 3 else STD, u, v, 21, 3)   # ankle shackle
    if v == H - 9 and u % 2 == 0: return noise(STD, u, v, 22, 3)                  # chain links
    if v >= H - 6:                                                                # sneakers
        return noise(WH if v == H - 1 else (SNK if (u + v) % 5 else SNKD), u, v, 23, 3)
    return orange(u, v, 24)


def p_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(ORD, u, v, 30)
    return orange(u, v, 31)


def p_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(ORD, u, v, 32)
    if v < H - 6: return None
    return orange(u, v, 33)


def prisoner_layers():
    return layers(p_body, p_arm, p_boot, p_legs, p_leg_body)


def prisoner_helmet3d(dy=0):
    """an orange inmate cap with a black brim"""
    Q = []
    def capc(f, u, v, fw, fh):
        return (ORL if f == 'top' and (u + v) % 5 == 0 else (OR if f in ('top', 'front', 'left') else ORD)) + (255,)
    Q += solid(-4.5, 29.6 + dy, -4.5, 9.0, 2.9, 9.0, lambda f, u, v, fw, fh: None if f == 'bottom' else capc(f, u, v, fw, fh))
    Q += solid(-4.5, 29.5 + dy, -7.4, 9.0, 0.5, 3.0, flat(BK))                    # brim
    Q += solid(-1.4, 30.6 + dy, -4.7, 2.8, 1.4, 0.3, flat(WH))                    # small white patch
    return Q


# =================================================================== Warden
NV = (34, 44, 74); NVL = (62, 76, 116); NVD = (20, 26, 46)
PL = (26, 28, 34); PLL = (58, 62, 72)
GD = (232, 182, 60); GDL = (255, 226, 130)
LB = (70, 52, 36)


def navy(u, v, seed):
    return noise(NV if (u * 3 + v) % 9 else NVL, u, v, seed, 3)


def plate(u, v, seed):
    return noise(PLL if (u + v) % 7 == 0 else PL, u, v, seed, 3)


def w_body(face, u, v, W, H):
    if face == 'top': return plate(u, v, 40)
    if face == 'bottom': return noise(NVD, u, v, 41)
    if H - 3 <= v:                                               # duty belt with a gold buckle and keys
        if face == 'front' and abs(u - (W / 2 - .5)) <= 1: return GD + (255,)
        if face == 'left' and v == H - 1 and u % 2 == 0: return GDL + (255,)
        return noise(LB if v < H - 1 else (40, 30, 22), u, v, 42, 3)
    if face in ('front', 'back') and 2 <= v <= H * 0.62 and 1 <= u <= W - 2:   # riot plate over the chest
        if face == 'front' and 3 <= u <= 4 and 4 <= v <= 6: return (GDL if (u + v) % 2 else GD) + (255,)  # badge
        return plate(u, v, 43)
    if face == 'back' and v > H * 0.62 and abs(u - (W / 2 - .5)) < 3 and v < H - 4:
        return noise(GD if v % 3 == 0 else NV, u, v, 44, 2)    # "WARDEN" lettering stripe
    return navy(u, v, 45)


def w_arm(face, u, v, W, H):
    if face == 'top': return plate(u, v, 50)
    if face == 'bottom': return None
    if v >= 10: return None
    if v >= 8: return noise(NVD, u, v, 51)
    return plate(u, v, 52)                                       # shoulder plate


def w_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(BK, u, v, 60)
    if v < H - 11: return None
    if v >= H - 3: return noise(BK, u, v, 61, 2)                # black combat boots
    if face == 'front' and v < H - 3: return plate(u, v, 62)    # shin guard
    return noise(PL, u, v, 63, 3)


def w_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(NVD, u, v, 70)
    if face == 'front' and 8 <= v <= 14: return plate(u, v, 71)  # knee pads
    if face in ('left', 'right') and u == (W // 2) and v > 2: return noise(GD, u, v, 72, 2)   # gold side stripe
    return navy(u, v, 73)


def w_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(NVD, u, v, 74)
    if v < H - 6: return None
    return noise(LB, u, v, 75, 3)


def warden_layers():
    return layers(w_body, w_arm, w_boot, w_legs, w_leg_body)


def warden_helmet3d(dy=0):
    """a black riot helmet, the dark visor flipped up over the brow, a gold star on the front"""
    Q = []
    def shell(f, u, v, fw, fh):
        return (PLL if f == 'top' and (u + v) % 6 == 0 else PL) + (255,)
    Q += solid(-4.6, 28.4 + dy, -4.6, 9.2, 4.4, 9.2, lambda f, u, v, fw, fh: None if f == 'bottom' else shell(f, u, v, fw, fh))
    Q += solid(-4.6, 24.6 + dy, -0.6, 9.2, 3.8, 5.2, lambda f, u, v, fw, fh: None if f in ('bottom', 'front') else shell(f, u, v, fw, fh))  # back/neck guard
    Q += solid(-4.8, 32.0 + dy, -5.4, 9.6, 1.6, 1.2,
               lambda f, u, v, fw, fh: ((40, 60, 90) if f == 'front' and v == 0 else (18, 26, 40)) + (255,))   # visor, up
    Q += solid(-0.6, 30.0 + dy, -4.9, 1.2, 1.2, 0.4, flat(GD))                   # gold star
    Q += solid(-1.4, 30.4 + dy, -4.85, 2.8, 0.4, 0.3, flat(GD))
    return Q


# =================================================================== Sewer Rat
RG = (128, 124, 124); RGL = (168, 164, 162); RGD = (84, 80, 82)
BEL = (204, 196, 188); PK = (232, 150, 160); PKD = (190, 104, 120); CLAW = (236, 228, 210); EYE = (200, 30, 40)


def fur(u, v, seed):
    """shaggy rat fur: short downward streaks"""
    r = random.Random((u // 1) * 37 + (v // 2) * 11 + seed).random()
    c = RGL if r > 0.82 else (RGD if r < 0.22 else RG)
    return noise(c, u, v, seed, 4)


def r_body(face, u, v, W, H):
    if face == 'top': return fur(u, v, 80)
    if face == 'bottom': return noise(RGD, u, v, 81)
    if face == 'front':
        cx = W / 2 - .5
        if ((u - cx) / (W * 0.34)) ** 2 + ((v - H * 0.55) / (H * 0.5)) ** 2 <= 1:   # pale belly
            return noise(BEL, u, v, 82, 4)
    if face == 'back' and abs(u - (W / 2 - .5)) < 1 and v > 1: return noise(RGD, u, v, 83)   # spine ridge
    return fur(u, v, 84)


def r_arm(face, u, v, W, H):
    if face == 'top': return fur(u, v, 90)
    if face == 'bottom': return None
    if v >= 10: return None
    return fur(u, v, 91)


def r_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(PKD, u, v, 100)
    if v < H - 11: return None
    if v >= H - 4:                                               # pink paws with claws at the toes
        if face == 'front' and v >= H - 2 and u % 2 == 0: return CLAW + (255,)
        return noise(PK, u, v, 101, 4)
    return fur(u, v, 102)


def r_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(RGD, u, v, 110)
    if face == 'back':                                           # the tail: a pink band winding down the back
        x = W / 2 - .5 + 2.2 * math.sin(v / 3.2)
        if abs(u - x) < 1.1 - v / (H * 3): return noise(PK if abs(u - x) < .5 else PKD, u, v, 111, 3)
    if face == 'front' and v < 6: return noise(BEL, u, v, 112, 4)
    return fur(u, v, 113)


def r_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(RGD, u, v, 114)
    if v < H - 6: return None
    if face == 'back' and abs(u - (W / 2 - .5)) < 1.2: return noise(PK, u, v, 115, 3)   # tail root
    return fur(u, v, 116)


def rat_layers():
    return layers(r_body, r_arm, r_boot, r_legs, r_leg_body)


def rat_helmet3d(dy=0):
    """a rat's head worn as a hood: fur cap, big round pink-lined ears, a long snout over the brow with a pink
    nose, whiskers, two buck teeth and beady red eyes"""
    Q = []
    def furc(f, u, v, fw, fh):
        r = random.Random(u * 13 + v * 7 + fw * 3).random()
        return (RGL if r > .75 else (RGD if r < .25 else RG)) + (255,)
    Q += solid(-4.7, 30.6 + dy, -4.7, 9.4, 2.0, 9.4, furc)                     # cap
    Q += solid(-4.9, 25.0 + dy, -2.6, 1.2, 6.2, 7.4, furc)                     # sides
    Q += solid(3.7, 25.0 + dy, -2.6, 1.2, 6.2, 7.4, furc)
    Q += solid(-4.7, 25.0 + dy, 3.7, 9.4, 6.2, 1.2, furc)                      # back
    def headc(f, u, v, fw, fh):                                                   # the brow, with red eyes
        if f == 'front' and v == 1 and (u in (1, fw - 2)):
            return EYE + (255,)
        return furc(f, u, v, fw, fh)
    Q += solid(-3.4, 30.2 + dy, -6.0, 6.8, 2.6, 1.6, headc)
    Q += solid(-2.0, 30.4 + dy, -8.4, 4.0, 1.8, 2.6, furc)                     # snout
    Q += solid(-0.8, 31.2 + dy, -9.0, 1.6, 1.0, 0.7, flat(PK))                 # nose
    Q += solid(-0.9, 29.2 + dy, -8.0, 0.8, 1.2, 0.3, flat(CLAW))               # buck teeth
    Q += solid(0.1, 29.2 + dy, -8.0, 0.8, 1.2, 0.3, flat(CLAW))
    for side in (-1, 1):                                                          # whiskers
        for k, yy in enumerate((31.0, 31.6)):
            x0 = 2.0 if side > 0 else -2.0 - 2.4
            Q += solid(x0, yy + dy, -8.6 + k * .3, 2.4, 0.15, 0.15, flat((40, 38, 40)))
    for side in (-1, 1):                                                          # big round ears
        x = 2.4 if side > 0 else -5.6
        Q += solid(x, 32.4 + dy, -2.4, 3.2, 3.2, 0.8,
                   lambda f, u, v, fw, fh: (PK if f == 'front' and 0 < u < fw - 1 and v > 0 else RG) + (255,))
    return Q


SETS = {
    'prisoner': ('Prisoner', prisoner_layers, prisoner_helmet3d, (252, 150, 64)),
    'warden': ('Warden', warden_layers, warden_helmet3d, (120, 150, 220)),
    'sewerrat': ('Sewer Rat', rat_layers, rat_helmet3d, (190, 186, 184)),
}


if __name__ == '__main__':
    from PIL import ImageDraw, ImageFont
    os.chdir(os.path.join(HERE, '..', 'helmets-3d'))
    F = ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf', 22)
    sh = Image.new('RGBA', (3 * 440 + 20, 620), (26, 24, 26, 255)); d = ImageDraw.Draw(sh)
    for i, (sid, (name, lay, helm, col)) in enumerate(SETS.items()):
        l1, l2 = lay()
        R.L1, R.L2 = l1, l2
        Q = player(with_helmet3d=False) + helm(0)
        x0 = 10 + i * 440
        sh.alpha_composite(render(Q, -30, -12, 11, (230, 520)), (x0, 50))
        sh.alpha_composite(render(Q, 150, -12, 11, (230, 520)), (x0 + 200, 50))
        tw = d.textlength(name, font=F); d.text((x0 + 215 - tw / 2, 14), name, font=F, fill=col)
    out = os.path.join(HERE, 'blackmarket-sets.png')
    sh.convert('RGB').save(out)
    print(out)
