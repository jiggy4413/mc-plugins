"""Shadow Cape, take 4 (owner, Dec 21 2026, reference: a knight's purple cape with steel pauldrons):
two small steel pauldrons lying on the shoulders with edges that fall over the sides of the arms, and a purple
cape (gold trim, gold clasps) hanging from behind the shoulders, only a little wider than the torso.
Built in BODY coordinates: cosmetics.yml back-offset 0 and size 1.0 put the model centre on the player's body
centre, so 1 unit = 1/16 block, model x 8 = body centre, +z = towards the front (checked in game), and with
raise -0.32 the model y 8 sits 1.0 block above the feet (shoulder top = y 16)."""
from PIL import Image, ImageDraw

TEX = 64          # texture size; 4 px per uv unit

PURPLE = [(112, 82, 170), (92, 64, 148), (74, 50, 124), (58, 38, 100)]
GOLD = [(255, 222, 120), (226, 176, 60), (170, 120, 30)]
STEEL = [(226, 226, 236), (190, 190, 204), (150, 150, 168), (104, 104, 122), (70, 70, 86)]


def texture():
    im = Image.new('RGBA', (TEX, TEX), (0, 0, 0, 0))
    px = im.load()
    # ---- cape: 20 x 36 px at (0,0) (10 x 18 units). Folds, gold trim, a pointed hem.
    W, H = 20, 36
    for y in range(H):
        for x in range(W):
            fold = (x // 3) % 2
            shade = 1 + fold + (1 if y > H * .6 and fold else 0)
            if y < 3:
                shade = 0 + fold
            c = PURPLE[min(3, shade)]
            px[x, y] = c + (255,)
    for y in range(H):                                     # gold trim down both sides
        px[0, y] = GOLD[1] + (255,); px[W - 1, y] = GOLD[2] + (255,)
    for x in range(W):                                     # gold band near the top + embroidered line
        px[x, 0] = GOLD[0] + (255,)
        if 2 < x < W - 3 and x % 2 == 0:
            px[x, 4] = GOLD[1] + (255,)
    for x in range(W):                                     # pointed hem with a gold edge
        tip = 3 - abs((x % 5) - 2)                         # little points every 5 px
        for y in range(H - 4, H):
            if y > H - 4 + tip:
                px[x, y] = (0, 0, 0, 0)
            elif y == H - 4 + tip or y == H - 5 + tip:
                px[x, y] = GOLD[1 if y == H - 4 + tip else 0] + (255,)
    # ---- steel: 16 x 16 px at (24,0): layered plates with a dark rim
    for y in range(16):
        for x in range(16):
            band = y % 5
            c = STEEL[0] if band == 0 else STEEL[1] if band < 3 else STEEL[2]
            if band == 4:
                c = STEEL[3]
            if x in (0, 15) or y in (0, 15):
                c = STEEL[4]
            px[24 + x, y] = c + (255,)
    # rivets
    for (x, y) in ((3, 2), (12, 2), (3, 12), (12, 12)):
        px[24 + x, y] = GOLD[1] + (255,)
    # ---- gold: 4 x 4 at (44,0)
    for y in range(4):
        for x in range(4):
            px[44 + x, y] = (GOLD[0] if x + y < 3 else GOLD[1] if x + y < 5 else GOLD[2]) + (255,)
    return im


def uv(px0, py0, px1, py1):
    return [px0 / 4, py0 / 4, px1 / 4, py1 / 4]


STEEL_UV = uv(24, 0, 40, 16)
GOLD_UV = uv(44, 0, 48, 4)
ALL = ('north', 'south', 'east', 'west', 'up', 'down')


def box(frm, to, faces_uv, only=ALL):
    return {'from': [round(v, 3) for v in frm], 'to': [round(v, 3) for v in to],
            'faces': {f: {'uv': faces_uv, 'texture': '#0'} for f in only}}


def elements():
    els = []
    # cape: a flat sheet behind the back, x 3..13 (torso is 4..12), from the shoulder line down to near the knees
    cape_z = 5.4
    els.append({'from': [3, -2, cape_z], 'to': [13, 16, cape_z],
                'faces': {'north': {'uv': uv(20, 0, 0, 36), 'texture': '#0'},
                          'south': {'uv': uv(0, 0, 20, 36), 'texture': '#0'}}})
    for side in (0, 1):
        # arm: x 0..4 (left) / 12..16 (right), z 6..10, top at y 16
        x0, x1 = (-0.6, 4.6) if side == 0 else (11.4, 16.6)
        out_x = x0 if side == 0 else x1                      # outer edge of the pauldron
        # top plate lying on the shoulder
        els.append(box((x0, 16, 5.3), (x1, 16.5, 10.7), STEEL_UV))
        # edge falling over the outside of the arm
        ox0, ox1 = (out_x - .0, out_x + .5) if side == 0 else (out_x - .5, out_x)
        els.append(box((ox0, 13.2, 5.3), (ox1, 16.5, 10.7), STEEL_UV))
        # second, lower plate (layered like armour), a little further out
        lx0, lx1 = (out_x - .5, out_x) if side == 0 else (out_x, out_x + .5)
        els.append(box((lx0, 11.6, 5.6), (lx1, 14.2, 10.4), STEEL_UV))
        # small lips over the front and back of the shoulder
        els.append(box((x0, 15, 10.7), (x1, 16.5, 11.2), STEEL_UV))
        els.append(box((x0, 15, 4.8), (x1, 16.5, 5.3), STEEL_UV))
        # gold clasp holding the cape's top corner to the pauldron
        cx0, cx1 = (2.6, 4.2) if side == 0 else (11.8, 13.4)
        els.append(box((cx0, 14.4, 4.9), (cx1, 16.2, 5.9), GOLD_UV))
    return els


def model_json(tex_ref):
    return {'textures': {'0': tex_ref, 'particle': tex_ref}, 'gui_light': 'front', 'elements': elements(),
            'display': {'fixed': {'rotation': [0, 180, 0], 'translation': [0, 0, 0], 'scale': [1, 1, 1]},
                        'gui': {'rotation': [20, 145, 0], 'translation': [0, -2, 0], 'scale': [.7, .7, .7]}}}
