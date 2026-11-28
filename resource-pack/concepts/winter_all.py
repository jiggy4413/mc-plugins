"""The expanded Winter Crate on one sheet: Winter Nova's new Frost Pickaxe + Frost Trident (with the existing
frost weapons), and the new Aurora set (armor, 6 weapons, back bling), regular and gold."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'weapons'))
from PIL import Image, ImageDraw, ImageFont
import goldify
import frost as F
import aurora as AW
import importlib.util
spec = importlib.util.spec_from_file_location('aurora_armor', os.path.join(HERE, 'new-sets', 'aurora.py'))
AA = importlib.util.module_from_spec(spec); spec.loader.exec_module(AA)
R = AA.R


def gold_layer(img):
    g = goldify.gold_image(img, **AW.LIGHT)
    gp, op = g.load(), img.load()
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            if op[x, y][3] and AW.is_glow(op[x, y]):
                gp[x, y] = op[x, y]
    return g


def gold_quads(Q):
    gq = goldify.gold_quads(Q, **AW.LIGHT)
    return [(p, c if AW.is_glow(c) else gc, f) for (p, c, f), (_, gc, _) in zip(Q, gq)]


FD = F.FROST_DIR
frost_row = [Image.open(f'{FD}/frost_{n}.png').convert('RGBA') for n in ('sword', 'axe', 'bow', 'scythe')] + \
            [F.pickaxe().image(), F.trident().image()]
gfrost_row = [Image.open(f'{FD}/gold_frost_{n}.png').convert('RGBA') for n in ('sword', 'axe', 'bow', 'scythe')] + \
             [F.gold(F.pickaxe().image()), F.gold(F.trident().image())]
au = [AW.sword(), AW.axe(), AW.bow(), AW.scythe(), AW.pickaxe(), AW.trident()]
aurora_row = [x.image() for x in au]
gaurora_row = [AW.gold(x) for x in au]
PACK = os.path.join(HERE, '..', 'dist', 'ClassicPrison-1.21.4', 'assets', 'classicprison', 'textures', 'item', 'backbling')
blings = [[Image.open(os.path.join(PACK, 'snowflake.png')).convert('RGBA'), Image.open(os.path.join(PACK, 'goldsnowflake.png')).convert('RGBA')],
          [AW.backbling().image(), AW.gold(AW.backbling())]]

fp = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
F30 = ImageFont.truetype(fp, 30); F20 = ImageFont.truetype(fp, 20); F15 = ImageFont.truetype(fp, 15)
TS, BS = 5, 4
TC, BC = 32 * TS + 18, 48 * BS + 18
LEFT = 230
W = LEFT + 6 * TC + 30 + 2 * BC + 30
ARM_H = 560
H = 70 + ARM_H + 50 + 4 * (TC + 6) + 40
sheet = Image.new('RGBA', (W, H), (20, 24, 38, 255)); d = ImageDraw.Draw(sheet)
d.text((30, 18), 'Winter Crate  -  Winter Nova (new pickaxe + trident) and the new Aurora set', font=F30, fill=(236, 240, 250))

# armor: Aurora and Gold Aurora, front and back
l1, l2 = AA.aurora_layers()
for i, (name, gold, col) in enumerate((('Aurora', False, (120, 230, 220)), ('Gold Aurora', True, (245, 214, 52)))):
    a1, a2 = (gold_layer(l1), gold_layer(l2)) if gold else (l1, l2)
    R.L1, R.L2 = a1, a2
    hq = AA.aurora_helmet3d(0)
    if gold:
        hq = gold_quads(hq)
    Q = R.player(with_helmet3d=False) + hq
    x0 = 60 + i * 2 * 230 + 260
    sheet.alpha_composite(R.render(Q, -30, -12, 11, (230, 500)), (x0, 80))
    sheet.alpha_composite(R.render(Q, 150, -12, 11, (230, 500)), (x0 + 210, 80))
    tw = d.textlength(name, font=F20); d.text((x0 + 220 - tw / 2, 590), name, font=F20, fill=col)

y0 = 70 + ARM_H + 40
for i, n in enumerate(['Sword', 'Axe', 'Bow', 'Scythe', 'Pickaxe (new)', 'Trident (new)']):
    d.text((LEFT + i * TC + TC / 2, y0), n, font=F15, fill=(190, 196, 214), anchor='mm')
d.text((LEFT + 6 * TC + 30 + BC, y0), 'Back blings', font=F15, fill=(190, 196, 214), anchor='mm')
rows = [('Frost', frost_row, (150, 210, 255)), ('Gold Frost', gfrost_row, (245, 214, 52)),
        ('Aurora', aurora_row, (120, 230, 220)), ('Gold Aurora', gaurora_row, (245, 214, 52))]
for j, (name, row, col) in enumerate(rows):
    y = y0 + 16 + j * (TC + 6)
    d.text((24, y + TC / 2), name, font=F20, fill=col, anchor='lm')
    for i, im in enumerate(row):
        sheet.alpha_composite(im.resize((32 * TS, 32 * TS), Image.NEAREST), (LEFT + i * TC + 9, y + 9))
# back blings: snowflakes beside the frost rows, aurora moons beside the aurora rows
for j, pair in enumerate(blings):
    y = y0 + 16 + j * 2 * (TC + 6) + 10
    for k, im in enumerate(pair):
        big = im.resize((48 * BS, 48 * BS), Image.NEAREST)
        sheet.alpha_composite(big, (LEFT + 6 * TC + 30 + k * BC + 9, y))
out = os.path.join(HERE, 'winter-collection.png')
sheet.convert('RGB').save(out)
print(out, sheet.size)
