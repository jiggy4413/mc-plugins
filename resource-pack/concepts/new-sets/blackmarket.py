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


# =================================================================== shared shading helpers
def ramp_px(ramp, i, u, v, seed, amt=2):
    return noise(ramp[max(0, min(len(ramp) - 1, i))], u, v, seed, amt)


def cell_rand(cu, cv, seed):
    return random.Random(cu * 92821 + cv * 68917 + seed * 7).random()


# =================================================================== Sewer Rat
# fur ramp (dark -> light), belly ramp, pink ramp for paws / tail / ears
FUR = [(52, 48, 54), (78, 74, 80), (106, 102, 106), (134, 130, 132), (162, 158, 156), (190, 186, 180)]
BELLY = [(138, 128, 122), (166, 156, 148), (192, 184, 174), (214, 206, 196), (232, 226, 216)]
PINK = [(138, 70, 86), (180, 100, 116), (216, 138, 150), (238, 172, 180), (250, 204, 208)]
CLAW = (238, 230, 212); EYE = (210, 24, 34); GRIME = (70, 74, 48)
RG = FUR[3]; RGL = FUR[4]; RGD = FUR[1]; BEL = BELLY[3]; PK = PINK[2]; PKD = PINK[1]; PKL = PINK[3]


def fur_px(u, v, W, H, ramp, mid, seed, edges=True):
    """Stylised wavy fur: soft flowing strokes made from a wave pattern, so the coat reads as smooth waves of fur
    (like a modern textured skin) instead of single pixels scattered around. A light stroke runs along the
    crest of each wave with a darker one just under it. Lighter at the top of each face, darker at the bottom,
    edges a shade darker so the pieces read as solid shapes."""
    i = mid
    if v < H * 0.15:
        i += 1
    elif v > H * 0.85:
        i -= 1
    ph = (seed % 7) * 0.9
    w = math.sin((v + 1.6 * math.sin(u * 0.75 + ph)) * 0.62 + ph)   # wavy bands running across the face
    if w > 0.72:
        i += 1                                                   # crest of the wave: lighter stroke
    elif w < -0.55 and w > -0.95:
        i -= 1                                                   # the shadow just under it
    if edges and (u == 0 or u == W - 1):
        i -= 1
    return ramp_px(ramp, i, u, v, seed, 0)


def r_body(face, u, v, W, H):
    if face == 'top': return fur_px(u, v, W, H, FUR, 4, 80, False)
    if face == 'bottom': return ramp_px(FUR, 1, u, v, 81)
    if face == 'front':
        cx = (W - 1) / 2
        e = ((u - cx) / (W * 0.36)) ** 2 + ((v - H * 0.6) / (H * 0.5)) ** 2
        jag = 0.12 if cell_rand((u + (v // 4 % 2) * 2) // 4, v // 4, 82) > 0.5 else 0
        if e <= 0.88 + jag:                                      # pale belly with a furry (ragged) edge
            return fur_px(u, v, W, H, BELLY, 3 if e < 0.6 else 2, 83, False)
    if face == 'back' and abs(u - (W - 1) / 2) < 1 and v > 1:
        return fur_px(u, v, W, H, FUR, 2, 84, False)            # darker stripe down the spine
    return fur_px(u, v, W, H, FUR, 3, 85)


def r_arm(face, u, v, W, H):
    if face == 'top': return fur_px(u, v, W, H, FUR, 4, 90, False)
    if face == 'bottom': return None
    if v >= 10 or (v == 9 and (u + 1) % 3 == 0): return None    # ragged fur edge at the shoulder
    return fur_px(u, v, W, H, FUR, 3, 91)


def r_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return ramp_px(PINK, 0, u, v, 100)
    if v < H - 11: return None
    if v >= H - 5:                                               # pink paw: four shaded toes with claws
        k = v - (H - 5)                                          # 0..4 down the paw
        if face == 'front':
            if u % 2 == 1 and k >= 2: return ramp_px(PINK, 0, u, v, 101)        # gaps between the toes
            if k == 4: return CLAW + (255,)                                       # claws
            return ramp_px(PINK, 3 if k <= 1 else 2, u, v, 102)
        return ramp_px(PINK, 2 if k < 3 else 1, u, v, 103)
    if v == H - 6 and u % 3 == 1: return ramp_px(PINK, 3, u, v, 104)          # fur parting over the paw
    return fur_px(u, v, W, H, FUR, 3, 105)


def r_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return ramp_px(FUR, 1, u, v, 110)
    if face == 'back' and u <= 1 and v >= 1:
        # the tail: both legs share this texture (mirrored), so each leg draws HALF the tail on its inner edge
        # and the two halves meet in the middle as ONE tail, ringed like a real rat's
        if v % 3 == 0: return ramp_px(PINK, 1, u, v, 111)
        return ramp_px(PINK, 3 if u == 0 else 2, u, v, 112)
    if face == 'front' and v < 6:
        return fur_px(u, v, W, H, BELLY, 2, 113, False)
    if v >= H - 3 and cell_rand(u // 3, v, 114) < 0.4:
        return noise(GRIME, u, v, 115, 4)                       # sewer grime round the ankles
    return fur_px(u, v, W, H, FUR, 3, 116)


def r_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else ramp_px(FUR, 1, u, v, 117)
    if v < H - 6: return None
    if face == 'back' and abs(u - (W - 1) / 2) < 1.6:          # tail root
        return ramp_px(PINK, 2 if abs(u - (W - 1) / 2) < 0.6 else 1, u, v, 118)
    return fur_px(u, v, W, H, FUR, 3, 119)


def rat_layers():
    return layers(r_body, r_arm, r_boot, r_legs, r_leg_body)


def rat_helmet3d(dy=0):
    """a full rat's head - no face showing: shaded fur, Minecraft-style 2x2 eyes (white + red), a long tapering
    snout with a pink nose, buck teeth, long whiskers and big round pink-lined ears"""
    Q = []
    def furc(f, u, v, fw, fh, mid=3, seed=300):
        if f == 'top':
            return fur_px(u, v, fw, fh, FUR, mid + 1, seed, False)
        if f == 'bottom':
            return ramp_px(FUR, 1, u, v, seed)
        return fur_px(u, v, fw, fh, FUR, mid, seed)
    def face(f, u, v, fw, fh):
        if f == 'front':
            if 6 <= v <= 9:                                      # eyes: 2x2 pixels each, white outside, red inside
                if 2 <= u <= 3 or fw - 4 <= u <= fw - 3: return (240, 240, 240, 255)
                if 4 <= u <= 5 or fw - 6 <= u <= fw - 5: return EYE + (255,)
            if v == 5 and (2 <= u <= 5 or fw - 6 <= u <= fw - 3): return ramp_px(FUR, 1, u, v, 320)   # brow shadow
            if v >= fh - 6 and abs(u - (fw - 1) / 2) < fw * 0.32:
                return fur_px(u, v, fw, fh, BELLY, 2, 330, False)    # pale cheeks and chin
        return furc(f, u, v, fw, fh, 3, 301)
    Q += solid(-4.7, 24.4 + dy, -4.7, 9.4, 8.6, 9.4, face)                     # the whole head, face covered
    Q += solid(-2.6, 25.2 + dy, -7.6, 5.2, 3.4, 2.9, lambda f, u, v, fw, fh: furc(f, u, v, fw, fh, 3, 302))   # snout
    Q += solid(-1.7, 25.6 + dy, -9.4, 3.4, 2.4, 1.8, lambda f, u, v, fw, fh: furc(f, u, v, fw, fh, 4, 303))   # snout tip
    Q += solid(-0.9, 26.9 + dy, -9.9, 1.8, 1.2, 0.6,
               lambda f, u, v, fw, fh: ramp_px(PINK, 4 if v == 0 else (2 if v == fh - 1 else 3), u, v, 304))  # nose
    Q += solid(-0.9, 24.6 + dy, -9.0, 0.8, 1.2, 0.3, flat(CLAW))               # buck teeth
    Q += solid(0.1, 24.6 + dy, -9.0, 0.8, 1.2, 0.3, flat(CLAW))
    for side in (-1, 1):                                                          # long whiskers, three a side
        for k, yy in enumerate((26.4, 27.0, 27.6)):
            x0 = 1.6 if side > 0 else -1.6 - 4.0
            Q += solid(x0, yy + dy, -8.8 + k * .25, 4.0, 0.12, 0.12, flat((226, 222, 216) if k == 1 else (46, 44, 46)))
    for side in (-1, 1):                                                          # big round ears, pink inside
        x = 2.0 if side > 0 else -6.2
        def ear(f, u, v, fw, fh):
            if f == 'front':
                d = math.hypot(u - (fw - 1) / 2, v - (fh - 1) / 2 - 0.5)
                if d < fw * 0.34:
                    return ramp_px(PINK, 1 if d < fw * 0.14 else (3 if v < fh / 2 else 2), u, v, 340)
            return fur_px(u, v, fw, fh, FUR, 3, 341)
        Q += solid(x, 32.0 + dy, -1.8, 4.2, 4.0, 0.9, ear)
    for k in range(5):                                                            # a scruffy tuft on top
        Q += solid(-1.2 + k * 0.5, 33.0 + dy, -2.0 + k * 0.6, 0.5, 0.6 + (k % 2) * 0.4, 0.5,
                   flat(FUR[2] if k % 2 else FUR[4]))
    return Q


# =================================================================== Hazmat Scavenger
YEL = [(140, 98, 12), (180, 136, 18), (214, 172, 30), (236, 198, 60), (250, 224, 118)]
TAPE = [(96, 100, 108), (146, 150, 158), (196, 200, 206), (232, 236, 240)]
RUB = [(18, 18, 20), (32, 32, 36), (50, 50, 56), (76, 76, 84)]
GRM = [(70, 66, 30), (98, 92, 44), (126, 116, 56)]
GLASS = [(16, 46, 54), (28, 76, 86), (52, 118, 128), (150, 214, 216)]


def suit_px(u, v, W, H, seed, mid=2):
    """rubberised suit: flat yellow with soft vertical folds (a highlight next to a shadow), darker at the
    bottom, and soft grime that builds up towards the feet (blotches, not speckles)"""
    i = mid
    fold = random.Random(seed).randint(1, max(1, W - 3))
    if u == fold:
        i += 1
    elif u == fold + 1:
        i -= 1
    if v > H * 0.85:
        i -= 1
    if u == 0 or u == W - 1:
        i -= 1
    c = YEL[max(0, min(4, i))]
    g = cell_rand(u // 3, v // 3, seed + 5)
    depth = v / max(1, H - 1)
    if depth > 0.7 and g < (depth - 0.7) * 1.2:                # a little grime, only near the bottom
        c = GRM[2]
    return noise(c, u, v, seed, 2)


def tape_px(u, v, v0, v1, seed):
    """reflective tape: a bright band with a dark edge and a diagonal sheen"""
    if v == v0:
        return noise(TAPE[3], u, v, seed, 1)
    if v == v1:
        return noise(TAPE[0], u, v, seed, 1)
    return noise(TAPE[3] if (u + v) % 6 == 0 else TAPE[2], u, v, seed, 1)


def seam(u, v, pos, seed):
    """a stitched seam: dark line with light stitches every other pixel"""
    return noise(YEL[3] if v % 2 == 0 else YEL[0], u, v, seed, 1)


def h_body(face, u, v, W, H):
    if face == 'top': return suit_px(u, v, W, H, 120, 3)
    if face == 'bottom': return noise(YEL[0], u, v, 121)
    if v in (8, 9): return tape_px(u, v, 8, 9, 122)            # reflective chest band
    if v == 10: return noise(YEL[1], u, v, 123, 1)              # shadow under the tape
    if H - 3 <= v:                                               # rubber belt with a buckle
        if face == 'front' and abs(u - (W - 1) / 2) <= 1: return noise(TAPE[2] if v == H - 3 else TAPE[1], u, v, 124, 1)
        return noise(RUB[2] if v == H - 3 else RUB[1], u, v, 125, 1)
    if face == 'front':
        cx = (W - 1) / 2
        if abs(u - cx) < 0.6 and 2 <= v < H - 3: return noise(YEL[1], u, v, 126, 1)      # zip
        if abs(u - cx) < 1.6 and 2 <= v < H - 3: return seam(u, v, 0, 127)            # zip flap stitching
        if 10 <= u <= 13 and 3 <= v <= 6:                                               # ID card in a clear sleeve
            if v == 3 or u in (10, 13): return noise(TAPE[1], u, v, 128, 1)
            return (236, 236, 230, 255) if v != 5 else (60, 90, 160, 255)
        if 1 <= u <= 4 and 12 <= v <= 16:                                               # chest pouch
            if v == 12: return noise(RUB[3], u, v, 129, 1)
            return noise(RUB[1] if u in (1, 4) else RUB[2], u, v, 130, 1)
        if v <= 1: return noise(YEL[1], u, v, 131, 1)                                   # collar
    if face == 'back':
        cx = (W - 1) / 2
        if 1 <= u <= W - 2 and 2 <= v <= 6:                                             # air tank strap plate
            if v in (2, 6) or u in (1, W - 2): return noise(RUB[1], u, v, 132, 1)
            return noise(RUB[3] if (u + v) % 5 == 0 else RUB[2], u, v, 133, 1)
        d = math.hypot(u - cx, v - 15)
        if 1.4 < d < 2.4 or any(math.hypot(u - (cx + 3.2 * math.cos(a)), v - (15 + 3.2 * math.sin(a))) < 1.2
                                 for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6)):
            return noise(RUB[0], u, v, 134, 1)                                         # biohazard mark
    return suit_px(u, v, W, H, 135)


def h_arm(face, u, v, W, H):
    """the hazmat suit covers the whole arm (unlike normal armor), down to black rubber gloves"""
    if face == 'top': return suit_px(u, v, W, W, 140, 3)
    if face == 'bottom': return noise(RUB[1], u, v, 144, 1)
    if v >= H - 6:                                               # rubber gloves with a cuff
        if v == H - 6: return noise(RUB[3], u, v, 145, 1)
        return noise(RUB[2] if u == 2 else (RUB[0] if u in (0, W - 1) else RUB[1]), u, v, 146, 1)
    if v in (6, 7): return tape_px(u, v, 6, 7, 141)
    if v == 8: return noise(YEL[1], u, v, 142, 1)
    if v in (H - 9, H - 8): return tape_px(u, v, H - 9, H - 8, 147)            # wrist band
    return suit_px(u, v, W, H - 6, 143)


def h_boot(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(RUB[0] if (u + v) % 2 else RUB[1], u, v, 150, 1)   # tread
    if v < H - 11: return None
    if v >= H - 2: return noise(RUB[0] if v == H - 1 else RUB[2], u, v, 151, 1)          # sole
    if v >= H - 7:                                                                        # rubber boot
        i = 2 if v == H - 7 else (1 if u in (0, W - 1) else 1 + (1 if u == 2 else 0))
        return noise(RUB[i], u, v, 152, 1)
    if v in (H - 9, H - 8): return tape_px(u, v, H - 9, H - 8, 153)
    return suit_px(u, v, W, H, 154)


def h_legs(face, u, v, W, H):
    if face == 'top': return None
    if face == 'bottom': return noise(YEL[0], u, v, 160)
    if v in (10, 11): return tape_px(u, v, 10, 11, 161)                                  # knee band
    if v == 12: return noise(YEL[1], u, v, 162, 1)
    if face == 'front' and 3 <= v <= 7 and 1 <= u <= W - 2:                             # thigh pocket
        if v == 3: return noise(YEL[1], u, v, 163, 1)
        if u in (1, W - 2): return seam(u, v, 0, 164)
        return suit_px(u, v, W, H, 165, 3)
    return suit_px(u, v, W, H, 166)


def h_leg_body(face, u, v, W, H):
    if face in ('top', 'bottom'): return None if face == 'top' else noise(YEL[0], u, v, 167)
    if v < H - 6: return None
    return suit_px(u, v, W, 6, 168)


def hazmat_layers():
    return layers(h_body, h_arm, h_boot, h_legs, h_leg_body)


def hazmat_helmet3d(dy=0):
    """a yellow hazmat hood over the whole head, and a modern full-face respirator: one wide panoramic visor,
    a twin pair of filter cartridges on the cheeks and a speaking diaphragm in the middle"""
    Q = []
    hood = lambda f, u, v, fw, fh: suit_px(u, v, fw, fh, 170 + fw, 3 if f == 'top' else 2)
    Q += solid(-4.7, 24.4 + dy, -4.7, 9.4, 8.8, 9.4, lambda f, u, v, fw, fh: None if f == 'front' else hood(f, u, v, fw, fh))
    def mask(f, u, v, fw, fh):
        if f != 'front':
            return noise(RUB[1], u, v, 180, 1)
        top, bot = int(fh * 0.12), int(fh * 0.55)                # the panoramic visor band
        if top <= v <= bot and 1 <= u <= fw - 2:
            if v == top or v == bot or u in (1, fw - 2):
                return noise(RUB[3], u, v, 181, 1)               # visor frame
            t = (v - top) / max(1, bot - top)
            g = GLASS[2] if t < 0.35 else (GLASS[1] if t < 0.75 else GLASS[0])
            if abs((u - v * 1.2) - fw * 0.25) < 1.0 or abs((u - v * 1.2) - fw * 0.42) < 0.5:
                g = GLASS[3]                                     # reflections
            return g + (255,)
        return noise(RUB[2] if v == bot + 1 else RUB[1], u, v, 182, 1)
    Q += solid(-4.9, 24.6 + dy, -5.0, 9.8, 7.6, 0.6, mask)                      # the mask over the face
    def cartridge(f, u, v, fw, fh):
        if f == 'front':
            d = math.hypot(u - (fw - 1) / 2, v - (fh - 1) / 2)
            if d < fw * 0.28 and (u + v) % 2 == 0: return noise(RUB[0], u, v, 183, 1)   # grille
            return noise(RUB[3] if d > fw * 0.42 else RUB[2], u, v, 184, 1)
        return noise(RUB[2] if v % 2 else RUB[1], u, v, 185, 1)  # ridged sides
    for x in (-4.3, 1.5):                                                         # twin filter cartridges
        Q += solid(x, 24.8 + dy, -6.9, 2.8, 2.8, 1.9, cartridge)
    Q += solid(-1.0, 25.4 + dy, -5.8, 2.0, 1.6, 0.8,
               lambda f, u, v, fw, fh: noise(TAPE[1] if f == 'front' and v == 0 else RUB[2], u, v, 186, 1))   # diaphragm
    for sx in (-4.95, 4.55):                                                      # head straps
        Q += solid(sx, 28.2 + dy, -4.9, 0.4, 0.8, 9.6, flat(RUB[1]))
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
