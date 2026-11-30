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
PL = (34, 36, 44); PLL = (84, 90, 104); PLD = (16, 17, 22)
GD = (232, 182, 60); GDL = (255, 226, 130); GDD = (150, 104, 30)
LB = (70, 52, 36); LBD = (44, 32, 22)
RIV = (150, 156, 170)


def navy(u, v, seed):
    """navy uniform cloth: a faint twill and seams"""
    c = NVL if (u + 2 * v) % 11 == 0 else (NVD if (u - v) % 13 == 0 else NV)
    return noise(c, u, v, seed, 3)


def bevel(u, v, x0, y0, x1, y1, seed, rivets=True):
    """a black riot plate in the box x0..x1, y0..y1: light top/left edge, dark bottom/right edge, rivets in the
    corners and a soft sheen down the middle"""
    if u == x0 or v == y0:
        return noise(PLL, u, v, seed, 3)
    if u == x1 or v == y1:
        return noise(PLD, u, v, seed, 2)
    if rivets and (u, v) in ((x0 + 1, y0 + 1), (x1 - 1, y0 + 1), (x0 + 1, y1 - 1), (x1 - 1, y1 - 1)):
        return RIV + (255,)
    t = 1 - abs((u - (x0 + x1) / 2) / max(1, (x1 - x0) / 2))
    c = tuple(int(PL[k] + (PLL[k] - PL[k]) * 0.35 * t) for k in range(3))
    return noise(c, u, v, seed, 2)


def w_body(face, u, v, W, H):
    if face == 'top': return bevel(u, v, 0, 0, W - 1, H - 1, 40, False)
    if face == 'bottom': return noise(NVD, u, v, 41)
    if H - 4 <= v:                                               # duty belt: pouches, gold buckle, keys
        if face == 'front':
            if abs(u - (W / 2 - .5)) <= 1: return (GDL if v == H - 4 else GD) + (255,)
            if u in (1, 2, 3, W - 4, W - 3, W - 2): return noise(LBD if v == H - 1 or u in (1, W - 2) else LB, u, v, 42, 2)
        if face == 'left' and v >= H - 2: return (GDL if u % 2 == 0 else GDD) + (255,)    # key ring
        if face == 'right' and v >= H - 3: return noise(PLD, u, v, 43)                     # holstered baton
        return noise(LB if v < H - 1 else LBD, u, v, 44, 3)
    if face == 'front':
        if v <= 1: return noise(NVD, u, v, 45)                   # collar
        if 2 <= v <= 11:                                         # chest plate
            if 3 <= u <= 6 and 4 <= v <= 8:                      # gold badge with a star
                if (u, v) in ((3, 4), (6, 4)): return bevel(u, v, 1, 2, W - 2, 11, 46)
                if u in (4, 5) and 5 <= v <= 7: return GDL + (255,)
                return GD + (255,)
            if 10 <= u <= 13 and 4 <= v <= 5: return (230, 230, 224, 255)    # name tag
            return bevel(u, v, 1, 2, W - 2, 11, 47)
        if 12 <= v <= H - 5:                                     # three segmented belly plates
            band = (v - 12) // 3
            return bevel(u, v, 2, 12 + band * 3, W - 3, 12 + band * 3 + 2, 48 + band, False)
    if face == 'back':
        if 2 <= v <= H - 5:
            if abs(u - (W / 2 - .5)) <= 2.5 and 6 <= v <= 10:     # gold star emblem on the back plate
                d = abs(u - (W / 2 - .5)) + abs(v - 8)
                return (GDL if d < 1.5 else GD) + (255,) if d < 3 else bevel(u, v, 1, 2, W - 2, H - 5, 49)
            return bevel(u, v, 1, 2, W - 2, H - 5, 50)
    if face in ('left', 'right') and 3 <= v <= 11:
        return bevel(u, v, 0, 3, W - 1, 11, 51, False)
    return navy(u, v, 52)


def w_arm(face, u, v, W, H):
    if face == 'top': return bevel(u, v, 0, 0, W - 1, W - 1, 60, False)
    if face == 'bottom': return None
    if v >= 10: return None
    if face == 'left' and 1 <= v <= 4 and 2 <= u <= 4:          # radio on the shoulder
        return ((70, 74, 84) if v == 1 else (24, 24, 28)) + (255,)
    if v >= 8: return navy(u, v, 61)
    return bevel(u, v, 0, (v // 4) * 4, W - 1, (v // 4) * 4 + 3, 62 + v // 4)   # two layered pauldron plates


def w_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(PLD, u, v, 70)
    if v < H - 12: return None
    if v >= H - 2: return noise(PLD if v == H - 1 else (40, 40, 44), u, v, 71, 2)          # sole
    if v >= H - 5:                                                                        # boot with laces
        if face == 'front' and u in (2, 5) and v % 2 == 0: return (160, 160, 164, 255)
        return noise((22, 22, 26), u, v, 72, 2)
    if face == 'front': return bevel(u, v, 0, H - 12, W - 1, H - 6, 73)                  # shin guard
    return noise((26, 26, 30), u, v, 74, 2)


def w_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(NVD, u, v, 80)
    if face == 'front' and 9 <= v <= 14: return bevel(u, v, 0, 9, W - 1, 14, 81)          # knee pads
    if face in ('left', 'right'):
        if 3 <= v <= 7 and 1 <= u <= W - 2:                                                # cargo pocket
            return noise(NVD if v == 3 or u in (1, W - 2) else NV, u, v, 82, 2)
        if u == W // 2: return noise(GD, u, v, 83, 2)                                     # gold side stripe
    return navy(u, v, 84)


def w_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(NVD, u, v, 85)
    if v < H - 6: return None
    return navy(u, v, 86)


def warden_layers():
    return layers(w_body, w_arm, w_boot, w_legs, w_leg_body)


def warden_helmet3d(dy=0):
    """a black riot helmet with the smoked visor DOWN over the whole face, a ridge over the top, a gold star"""
    Q = []
    def shell(f, u, v, fw, fh):
        if f == 'top' and abs(u - fw / 2) < 1: return PLL + (255,)                  # centre ridge
        return (PLL if v == 0 and f != 'top' else (PL if (u + v) % 9 else PLD)) + (255,)
    Q += solid(-4.6, 29.4 + dy, -4.6, 9.2, 3.6, 9.2, lambda f, u, v, fw, fh: None if f == 'bottom' else shell(f, u, v, fw, fh))
    Q += solid(-4.6, 24.4 + dy, -2.0, 9.2, 5.2, 6.6, lambda f, u, v, fw, fh: None if f in ('bottom', 'front', 'top') else shell(f, u, v, fw, fh))
    Q += solid(-0.5, 33.0 + dy, -4.4, 1.0, 0.5, 8.8, flat(PLL))                    # top ridge
    def visor(f, u, v, fw, fh):
        if f != 'front':
            return (14, 18, 28, 255)
        if abs((u - v * 0.7) - fw * 0.35) < 0.8 or abs((u - v * 0.7) - fw * 0.55) < 0.4:   # reflections
            return (120, 150, 190, 255)
        return ((22, 30, 48) if v < fh * 0.5 else (14, 20, 34)) + (255,)
    Q += solid(-4.9, 24.6 + dy, -5.3, 9.8, 5.0, 0.7, visor)                        # visor over the face
    Q += solid(-4.9, 29.4 + dy, -5.1, 9.8, 0.6, 0.6, flat(PLD))                    # visor hinge band
    Q += solid(-0.7, 30.6 + dy, -4.9, 1.4, 1.4, 0.4, flat(GD))                     # gold star
    Q += solid(-1.5, 31.0 + dy, -4.85, 3.0, 0.6, 0.3, flat(GD))
    return Q


# =================================================================== Sewer Rat
RG = (126, 122, 122); RGL = (176, 172, 168); RGD = (78, 74, 76); RGX = (54, 50, 52)
BEL = (206, 198, 190); BELD = (168, 160, 152)
PK = (232, 150, 160); PKL = (250, 190, 196); PKD = (184, 100, 116)
CLAW = (238, 230, 212); EYE = (210, 24, 34); GRIME = (76, 80, 52)


def fur(u, v, seed, base=None, top=False):
    """simple modern-skin fur: a flat base colour with soft shading, the odd lighter and darker pixel, and
    very little noise (like a textured Minecraft skin, not photo fur)"""
    base = base or RG
    r = random.Random(u * 7919 + v * 104729 + seed).random()
    if r < 0.08:
        c = tuple(min(255, x + 22) for x in base)           # a few lighter hairs
    elif r < 0.15:
        c = tuple(max(0, x - 22) for x in base)             # a few darker ones
    else:
        c = base
    if top:
        c = tuple(min(255, x + 10) for x in c)
    return noise(c, u, v, seed, 2)


def r_body(face, u, v, W, H):
    if face == 'top': return fur(u, v, 80, top=True)
    if face == 'bottom': return noise(RGD, u, v, 81)
    if face == 'front':
        cx = W / 2 - .5
        e = ((u - cx) / (W * 0.33)) ** 2 + ((v - H * 0.58) / (H * 0.48)) ** 2
        if e <= 1:                                               # pale, fluffy belly
            return fur(u, v, 82, base=BELD if e > 0.7 else BEL)
    if v >= H - 2 and (u * 7 + v) % 5 == 0: return noise(GRIME, u, v, 83, 4)    # sewer grime at the hem
    if face == 'back' and abs(u - (W / 2 - .5)) < 1 and v > 1: return fur(u, v, 84, base=RGD)   # darker spine
    return fur(u, v, 85)


def r_arm(face, u, v, W, H):
    if face == 'top': return fur(u, v, 90, top=True)
    if face == 'bottom': return None
    if v >= 10 or (v == 9 and u % 2 == 1): return None          # ragged fur edge at the shoulder
    return fur(u, v, 91)


def r_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(PKD, u, v, 100)
    if v < H - 11: return None
    if v >= H - 5:                                               # pink paws: four toes and ivory claws
        if face == 'front':
            if v >= H - 2 and u % 2 == 0: return CLAW + (255,)
            if u % 2 == 1 and v >= H - 3: return PKD + (255,)   # gaps between the toes
        return noise(PKL if v == H - 5 else PK, u, v, 101, 4)
    if v == H - 6 and u % 2 == 0: return None                    # ragged fur over the paw
    return fur(u, v, 102)


def r_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(RGD, u, v, 110)
    if face == 'back':                                           # the tail: winding down, ringed like a real rat's
        x = W / 2 - .5 + 2.2 * math.sin(v / 3.2)
        w = 1.3 - v / (H * 2.5)
        if abs(u - x) < w:
            return noise(PKD if v % 3 == 0 else (PKL if abs(u - x) < .5 else PK), u, v, 111, 3)
    if face == 'front' and v < 7:
        return fur(u, v, 112, base=BEL)
    if v >= H - 2 and (u + v) % 3 == 0: return noise(GRIME, u, v, 113, 4)
    return fur(u, v, 114)


def r_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(RGD, u, v, 115)
    if v < H - 6: return None
    if face == 'back' and abs(u - (W / 2 - .5)) < 1.4: return noise(PK, u, v, 116, 3)   # tail root
    return fur(u, v, 117)


def rat_layers():
    return layers(r_body, r_arm, r_boot, r_legs, r_leg_body)


def rat_helmet3d(dy=0):
    """a full rat's head - no face showing: a furry head with beady red eyes, a long tapering snout with a pink
    nose, buck teeth, long whiskers and big round pink-lined ears"""
    Q = []
    def furc(f, u, v, fw, fh, k=0):
        c = fur(u, v, 300 + k + fw * 3, top=(f == 'top'))
        return c
    def face(f, u, v, fw, fh):
        if f == 'front':
            # Minecraft-style eyes: each one 2x2 pixels (4x4 texels), white on the outside, red on the inside
            if 6 <= v <= 9:
                if 2 <= u <= 3 or fw - 4 <= u <= fw - 3: return (240, 240, 240, 255)
                if 4 <= u <= 5 or fw - 6 <= u <= fw - 5: return EYE + (255,)
            if v >= fh - 4 and abs(u - (fw - 1) / 2) < fw * 0.3: return fur(u, v, 330, base=BEL)  # pale cheeks/chin
        return furc(f, u, v, fw, fh, 1)
    Q += solid(-4.7, 24.4 + dy, -4.7, 9.4, 8.6, 9.4, face)                     # the whole head, face covered
    Q += solid(-2.6, 25.2 + dy, -7.6, 5.2, 3.4, 2.9, lambda f, u, v, fw, fh: furc(f, u, v, fw, fh, 2))   # snout
    Q += solid(-1.7, 25.6 + dy, -9.4, 3.4, 2.4, 1.8, lambda f, u, v, fw, fh: furc(f, u, v, fw, fh, 3))   # snout tip
    Q += solid(-0.9, 26.9 + dy, -9.9, 1.8, 1.2, 0.6,
               lambda f, u, v, fw, fh: (PKL if v == 0 else PK) + (255,))        # pink nose
    Q += solid(-0.9, 24.6 + dy, -9.0, 0.8, 1.2, 0.3, flat(CLAW))               # buck teeth
    Q += solid(0.1, 24.6 + dy, -9.0, 0.8, 1.2, 0.3, flat(CLAW))
    for side in (-1, 1):                                                          # long whiskers, three a side
        for k, yy in enumerate((26.4, 27.0, 27.6)):
            x0 = 1.6 if side > 0 else -1.6 - 4.0
            Q += solid(x0, yy + dy, -8.8 + k * .25, 4.0, 0.12, 0.12, flat((230, 226, 220) if k == 1 else (40, 38, 40)))
    for side in (-1, 1):                                                          # big round ears, pink inside
        x = 2.0 if side > 0 else -6.2
        def ear(f, u, v, fw, fh):
            if f == 'front':
                d = math.hypot(u - (fw - 1) / 2, v - (fh - 1) / 2)
                if d < fw * 0.32: return (PKD if d < fw * 0.12 else PK) + (255,)
            return fur(u, v, 340 + fw, base=RG)
        Q += solid(x, 32.0 + dy, -1.8, 4.2, 4.0, 0.9, ear)
    for k in range(5):                                                            # a scruffy tuft on top
        Q += solid(-1.2 + k * 0.5, 33.0 + dy, -2.0 + k * 0.6, 0.5, 0.6 + (k % 2) * 0.4, 0.5, flat(RGD if k % 2 else RGL))
    return Q


# =================================================================== Hazmat Scavenger
YL = (230, 190, 40); YLL = (252, 222, 96); YLD = (176, 136, 20)
TAPE = (196, 200, 206); TAPED = (130, 134, 142)
RUB = (34, 34, 36); RUBL = (70, 70, 74)
STAIN = (120, 112, 56); GLASS = (40, 96, 104); GLASSL = (150, 220, 220)


def suit(u, v, seed):
    """yellow rubberised suit: flat yellow, soft folds, the odd grime stain"""
    r = random.Random(u * 7919 + v * 104729 + seed).random()
    c = YLL if r < 0.06 else (YLD if r < 0.16 else YL)
    if random.Random((u // 3) * 31 + (v // 3) * 17 + seed).random() < 0.07:
        c = STAIN                                                # sewer grime splotches
    return noise(c, u, v, seed, 2)


def tape(u, v, seed, edge_top, edge_bot):
    if v == edge_top or v == edge_bot:
        return noise(TAPED, u, v, seed, 2)
    return noise(TAPE if u % 4 else TAPED, u, v, seed, 2)    # reflective strip


def h_body(face, u, v, W, H):
    if face == 'top': return suit(u, v, 120)
    if face == 'bottom': return noise(YLD, u, v, 121)
    if 8 <= v <= 9: return tape(u, v, 122, 8, 9)               # reflective band round the chest
    if H - 3 <= v: return noise(RUB if v < H - 1 else RUBL, u, v, 123, 2)   # rubber belt
    if face == 'front':
        if abs(u - (W / 2 - .5)) < 1 and 2 <= v < H - 3:         # zip flap down the middle
            return noise(YLD if u < W / 2 else YLL, u, v, 124, 2)
        if 10 <= u <= 13 and 3 <= v <= 5: return (240, 240, 236, 255)      # ID patch
        if u in (2, 3) and 11 <= v <= 14: return noise(RUB, u, v, 125, 2)  # chest pouch
    if face == 'back':
        # a small black biohazard-style mark on the back: a ring with three blobs
        cx, cy = W / 2 - .5, 14
        d = math.hypot(u - cx, v - cy)
        if 1.5 < d < 2.6 or any(math.hypot(u - (cx + 3 * math.cos(a)), v - (cy + 3 * math.sin(a))) < 1.3
                                 for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)):
            return RUB + (255,)
        if 1 <= u <= W - 2 and 2 <= v <= 6: return noise(TAPED if v in (2, 6) else (60, 62, 66), u, v, 126, 2)   # air tank strap plate
    return suit(u, v, 127)


def h_arm(face, u, v, W, H):
    if face == 'top': return suit(u, v, 130)
    if face == 'bottom': return None
    if v >= 10: return None
    if v in (7, 8): return tape(u, v, 131, 7, 8)
    return suit(u, v, 132)


def h_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(RUB, u, v, 140)
    if v < H - 11: return None
    if v >= H - 2: return noise(RUBL if v == H - 2 else RUB, u, v, 141, 2)
    if v >= H - 7: return noise(RUB, u, v, 142, 2)              # black rubber boots
    if v in (H - 9, H - 8): return tape(u, v, 143, H - 9, H - 8)
    return suit(u, v, 144)


def h_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(YLD, u, v, 150)
    if v in (10, 11): return tape(u, v, 151, 10, 11)           # reflective band round the knees
    if face == 'front' and 3 <= v <= 6 and u >= 1: return noise(YLD if v == 3 else YL, u, v, 152, 2)  # thigh pocket
    return suit(u, v, 153)


def h_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(YLD, u, v, 154)
    if v < H - 6: return None
    return suit(u, v, 155)


def hazmat_layers():
    return layers(h_body, h_arm, h_boot, h_legs, h_leg_body)


def hazmat_helmet3d(dy=0):
    """a yellow hazmat hood over the whole head, a black gas mask over the face with two round glass lenses and
    a filter canister on the front"""
    Q = []
    hood = lambda f, u, v, fw, fh: suit(u, v, 160 + fw)
    Q += solid(-4.7, 24.4 + dy, -4.7, 9.4, 8.8, 9.4, lambda f, u, v, fw, fh: None if f == 'front' else hood(f, u, v, fw, fh))
    def mask(f, u, v, fw, fh):
        if f != 'front':
            return RUB + (255,)
        for ex in (fw * 0.27, fw * 0.73):                        # round lenses with a glint
            d = math.hypot(u + .5 - ex, v + .5 - fh * 0.38)
            if d < fw * 0.17:
                return (GLASSL if (d < fw * 0.07 and u + .5 < ex) else GLASS) + (255,)
            if d < fw * 0.22:
                return RUBL + (255,)                             # lens rim
        return (RUBL if v == 0 else RUB) + (255,)
    Q += solid(-4.9, 24.6 + dy, -5.0, 9.8, 7.4, 0.6, mask)                      # mask over the face
    Q += solid(-4.9, 31.8 + dy, -4.9, 9.8, 1.4, 0.4, lambda f, u, v, fw, fh: suit(u, v, 170))   # hood edge above
    def can(f, u, v, fw, fh):
        if f == 'front':
            return (RUBL if math.hypot(u - (fw - 1) / 2, v - (fh - 1) / 2) < fw * 0.25 else (52, 52, 56)) + (255,)
        return ((52, 52, 56) if v % 2 else RUB) + (255,)       # ridged canister
    Q += solid(-1.6, 24.6 + dy, -7.4, 3.2, 3.0, 2.4, can)                       # filter canister
    for sx in (-4.95, 4.55):                                                      # straps
        Q += solid(sx, 27.4 + dy, -4.9, 0.4, 0.8, 9.6, flat(RUB))
    return Q


SETS = {
    'warden': ('Warden', warden_layers, warden_helmet3d, (120, 150, 220)),
    'sewerrat': ('Sewer Rat', rat_layers, rat_helmet3d, (190, 186, 184)),
    'hazmat': ('Hazmat', hazmat_layers, hazmat_helmet3d, (240, 206, 70)),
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
