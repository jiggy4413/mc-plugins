"""All 14 Cosmetics Crate back blings as they stand now (round 3), on one sheet at the same pixel scale.
Run: python3 cosmetics_all.py -> ../cosmetics-collection-final.png"""
import os
from PIL import Image, ImageDraw, ImageFont
import cosmetics as v1
import cosmetics2 as v2
import cosmetics3 as v3

HERE = os.path.dirname(os.path.abspath(__file__))
ITEMS = [
    ("1. Angelic Wings", lambda: v3.angelic().image()), ("2. Demonic Wings", lambda: v2.demonic().image()),
    ("3. Vine Wings", lambda: v2.vine().image()), ("4. Cloud Wings", lambda: v2.cloud().image()),
    ("5. Phoenix Wings", lambda: v3.phoenix().image()), ("6. Crystal Wings", lambda: v1.crystal().image()),
    ("7. Butterfly Wings", lambda: v2.butterfly().image()), ("8. Halo Ring", lambda: v1.halo().image()),
    ("9. Shadow Cape", lambda: v1.cape().image()), ("10. Lightning Bolt", lambda: v3.no_border(v3.bolt().image())),
    ("11. Battle Axe (3D)", lambda: v3.axe().image()), ("12. Explorer Backpack (3D)", lambda: v1.backpack().image()),
    ("13. Treasure Chest (3D)", lambda: v1.chest().image()), ("14. Jetpack (3D)", lambda: v1.jetpack().image()),
]


def main(path):
    S, cols, cell = 2, 5, 160 * 2
    cw, ch = cell + 30, cell + 60
    rows = (len(ITEMS) + cols - 1) // cols
    out = Image.new('RGBA', (cols * cw + 30, rows * ch + 100), (28, 30, 40, 255))
    d = ImageDraw.Draw(out)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 28)
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
    d.text((30, 28), "Cosmetics Crate - all 14 back blings (same pixel scale)", font=f, fill='white')
    for i, (name, fn) in enumerate(ITEMS):
        im = fn()
        big = im.resize((im.width * S, im.height * S), Image.NEAREST)
        x0, y0 = 30 + (i % cols) * cw, 90 + (i // cols) * ch
        d.rectangle((x0, y0, x0 + cell, y0 + cell), fill=(38, 40, 52))
        out.alpha_composite(big, (x0 + (cell - big.width) // 2, y0 + (cell - big.height) // 2))
        d.text((x0, y0 + cell + 10), name, font=f2, fill=(255, 214, 120) if '3D' in name else 'white')
    out.save(path)


if __name__ == '__main__':
    main(os.path.join(HERE, '..', 'cosmetics-collection-final.png'))
