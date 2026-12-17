"""Simple Crates tab picture: one big golden pixel key + CRATES. Run: python3 crates_key_tab.py -> out/crates-key-tab.png"""
import os
from PIL import Image, ImageDraw
import crate_rewards as cr
from crate_art3 import SIZE, hexc, mix, tile, glow, outline

HERE = os.path.dirname(os.path.abspath(__file__))


def key():
    im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    gold, dark, light = hexc("#F2C230"), hexc("#B8801C"), hexc("#FFF0A0")
    # bow (ring) top left
    d.ellipse((2, 2, 14, 14), fill=gold)
    d.ellipse((5, 5, 11, 11), fill=(0, 0, 0, 0))
    d.arc((2, 2, 14, 14), 200, 290, fill=light, width=1)
    d.arc((2, 2, 14, 14), 20, 110, fill=dark, width=1)
    # shaft to bottom right
    d.line((11, 11, 28, 28), fill=gold, width=4)
    d.line((12, 11, 28, 27), fill=light, width=1)
    # teeth
    d.polygon([(21, 21), (24, 18), (26, 20), (23, 23)], fill=gold)
    d.polygon([(25, 25), (28, 22), (30, 24), (27, 27)], fill=gold)
    d.line((22, 22, 24, 20), fill=dark, width=1)
    d.line((26, 26, 28, 24), fill=dark, width=1)
    return im


def make(title="CRATES"):
    img, mask = tile("#3B1F63", "#10081E", "#F2C94C")
    glow(img, "#FFD45C", (256, 200), 150, 130)
    k = key().resize((300, 300), Image.NEAREST)
    img.alpha_composite(outline(k, (10, 14, 24, 255), 6), ((SIZE - 300) // 2, 46))
    t = cr.fit_title(title, "#FFF3B0", "#FFB22E")
    img.alpha_composite(t, ((SIZE - t.width) // 2, 372))
    return img


if __name__ == "__main__":
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    make().save(os.path.join(out, "crates-key-tab.png"))
    print("saved")
