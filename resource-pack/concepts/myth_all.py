"""The Mythological Crate on one sheet: Agamemnon and Hercules (armor, 6 weapons, 2 back blings each), regular and gold."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, 'weapons'))
from PIL import Image, ImageDraw, ImageFont
import goldify
import agamemnon as A
import hercules as H
import importlib.util
spec = importlib.util.spec_from_file_location('hercules_armor', os.path.join(HERE, 'new-sets', 'hercules.py'))
HA = importlib.util.module_from_spec(spec); spec.loader.exec_module(HA)
R = HA.R

os.chdir(os.path.join(HERE, 'helmets-3d'))
AG1 = Image.open(os.path.join(HERE, 'agamemnon', 'chainmail_layer_1.png')).convert('RGBA')
AG2 = Image.open(os.path.join(HERE, 'agamemnon', 'chainmail_layer_2.png')).convert('RGBA')
AGH = R.H.copy()
h1, h2 = HA.hercules_layers()


def gold_hercules_img(img):
    return goldify.gold_image(img, keep_gems=False)     # all gold, the crimson too


def armor(name):
    if name == 'agamemnon':
        R.L1, R.L2, R.H = AG1, AG2, AGH
        return R.player(with_helmet3d=False) + R.helmet3d(0, 0, 0)
    if name == 'goldagamemnon':
        R.L1, R.L2, R.H = A.gold(AG1, None), A.gold(AG2, None), AGH
        hq = R.helmet3d(0, 0, 0)          # gold_quads swaps the helmet's colours itself
        return R.player(with_helmet3d=False) + A.gold_quads(hq)
    if name == 'hercules':
        R.L1, R.L2 = h1, h2
        return R.player(with_helmet3d=False) + HA.hercules_helmet3d(0)
    R.L1, R.L2 = gold_hercules_img(h1), gold_hercules_img(h2)
    return R.player(with_helmet3d=False) + goldify.gold_quads(HA.hercules_helmet3d(0), keep_gems=False)


ag = [A.sword(), A.axe(), A.spear(), A.scythe(), A.bow(), A.pickaxe()]
he = [H.sword(), H.axe(), H.spear(), H.scythe(), H.bow(), H.pickaxe()]
rows = [('Agamemnon', [x.image() for x in ag], (150, 164, 210)), ('Gold Agamemnon', [A.gold(x) for x in ag], (245, 214, 52)),
        ('Hercules', [x.image() for x in he], (226, 150, 80)), ('Gold Hercules', [H.gold(x) for x in he], (245, 214, 52))]
blings = [[A.backbling().image(), A.backbling_spears().image()], [A.gold(A.backbling()), A.gold(A.backbling_spears())],
          [H.backbling_lion().image(), H.backbling_club().image()], [H.gold(H.backbling_lion()), H.gold(H.backbling_club())]]

fp = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
F30 = ImageFont.truetype(fp, 30); F20 = ImageFont.truetype(fp, 20); F15 = ImageFont.truetype(fp, 15)
TS, BS = 5, 4
TC, BC = 32 * TS + 18, 48 * BS + 18
LEFT = 230
W = LEFT + 6 * TC + 30 + 2 * BC + 30
ARM_H = 560
Ht = 70 + ARM_H + 50 + 4 * (TC + 6) + 40
sheet = Image.new('RGBA', (W, Ht), (24, 22, 26, 255)); d = ImageDraw.Draw(sheet)
d.text((30, 18), 'Mythological Crate  -  Agamemnon and Hercules', font=F30, fill=(240, 232, 214))
for i, (name, label, col) in enumerate((('agamemnon', 'Agamemnon', (150, 164, 210)), ('goldagamemnon', 'Gold Agamemnon', (245, 214, 52)),
                                        ('hercules', 'Hercules', (226, 150, 80)), ('goldhercules', 'Gold Hercules', (245, 214, 52)))):
    Q = armor(name)
    x0 = 40 + i * 430
    sheet.alpha_composite(R.render(Q, -30, -12, 11, (230, 500)), (x0, 80))
    sheet.alpha_composite(R.render(Q, 150, -12, 11, (230, 500)), (x0 + 190, 80))
    tw = d.textlength(label, font=F20); d.text((x0 + 205 - tw / 2, 590), label, font=F20, fill=col)
y0 = 70 + ARM_H + 40
for i, n in enumerate(['Sword', 'Axe', 'Spear', 'Scythe', 'Bow', 'Pickaxe']):
    d.text((LEFT + i * TC + TC / 2, y0), n, font=F15, fill=(196, 190, 180), anchor='mm')
d.text((LEFT + 6 * TC + 30 + BC, y0), 'Back blings', font=F15, fill=(196, 190, 180), anchor='mm')
for j, (name, row, col) in enumerate(rows):
    y = y0 + 16 + j * (TC + 6)
    d.text((24, y + TC / 2), name, font=F20, fill=col, anchor='lm')
    for i, im in enumerate(row):
        sheet.alpha_composite(im.resize((32 * TS, 32 * TS), Image.NEAREST), (LEFT + i * TC + 9, y + 9))
    for k, im in enumerate(blings[j]):
        sheet.alpha_composite(im.resize((44 * BS, 44 * BS), Image.NEAREST, box=(2, 2, 46, 46)), (LEFT + 6 * TC + 30 + k * BC + 9, y + 2))
out = os.path.join(HERE, 'mythological-collection.png')
sheet.convert('RGB').save(out)
print(out, sheet.size)
