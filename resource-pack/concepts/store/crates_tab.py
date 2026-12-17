"""Tebex category picture for the Crates / Crate Keys tab: a mix of the best rewards from every crate.
Run: python3 crates_tab.py -> out/crates-tab.png, out/crate-keys-tab.png"""
import os
from PIL import Image
import crate_rewards as cr
from crate_art3 import SIZE, tile, glow, outline, item

HERE = os.path.dirname(os.path.abspath(__file__))


def make(title):
    img, mask = tile("#3B1F63", "#10081E", "#F2C94C")
    glow(img, "#B07CFF", (256, 200), 160, 120)
    glow(img, "#FFD45C", (256, 230), 90, 90)
    back = cr.big(cr.crown(), 250)                              # Legendary
    img.alpha_composite(outline(back, (10, 14, 24, 200), 4), ((SIZE - back.width) // 2, 30))
    left = item("winter/aurorasword.png", 220)                  # Winter
    img.alpha_composite(outline(left), (14, 140))
    right = item("myth/goldagamemnonspear.png", 220).transpose(Image.FLIP_LEFT_RIGHT)   # Mythological
    img.alpha_composite(outline(right), (SIZE - right.width - 14, 140))
    centre = item("thornheart_chestplate.png", 200)             # Valentines
    img.alpha_composite(outline(centre), ((SIZE - centre.width) // 2, 150))
    t = cr.fit_title(title, "#FFF3B0", "#FFB22E")
    img.alpha_composite(t, ((SIZE - t.width) // 2, 372))
    return img


if __name__ == "__main__":
    out = os.path.join(HERE, "out")
    os.makedirs(out, exist_ok=True)
    make("CRATES").save(os.path.join(out, "crates-tab.png"))
    make("CRATE KEYS").save(os.path.join(out, "crate-keys-tab.png"))
    a = Image.open(os.path.join(out, "crates-tab.png")); b = Image.open(os.path.join(out, "crate-keys-tab.png"))
    s = Image.new("RGBA", (1064, 532), (40, 42, 48, 255)); s.alpha_composite(a, (10, 10)); s.alpha_composite(b, (542, 10))
    s.save(os.path.join(HERE, "..", "store-crates-tab.png"))
    print("saved")
