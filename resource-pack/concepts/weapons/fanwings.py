"""Feathered wings drawn as fans of pointed feathers around a pivot (polar layout), so they can hang down
(angel) or spread up and out (phoenix) like the owner's reference pictures. Each layer is a ring of feathers;
shorter layers sit on top of longer ones."""
import math
from PIL import Image

OUTLINE = (16, 12, 20, 255)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def grad(stops, t):
    t = max(0.0, min(1.0, t))
    for (t0, c0), (t1, c1) in zip(stops, stops[1:]):
        if t <= t1:
            return lerp(c0, c1, (t - t0) / (t1 - t0 or 1))
    return stops[-1][1]


def draw(n, pivot_dx, pivot_y, layers, sep_dark=0.55, tip=0.22):
    """layers: (theta_min, theta_max, count, L(theta), colour stops, r_min). Angles in degrees for the right
    wing: 0 = straight out, 90 = straight down, -90 = straight up. The left wing is the mirror image."""
    img = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    px = img.load()
    C = n // 2
    for y in range(n):
        for x in range(n):
            side = 1 if x + .5 >= C else -1
            dx, dy = (x + .5 - (C + side * pivot_dx)) * side, y + .5 - pivot_y
            r = math.hypot(dx, dy)
            th = math.degrees(math.atan2(dy, dx))
            for t0, t1, count, Lf, stops, rmin in layers:      # shortest layer first: it sits on top
                if not (t0 <= th <= t1) or r < rmin:
                    continue
                q = (th - t0) / (t1 - t0) * count
                k = min(count - 1, int(q))
                f = q - k
                L = Lf(t0 + (k + .5) / count * (t1 - t0))
                eff = L * (1 - tip * abs(2 * f - 1) ** 1.3)        # pointed tip
                if r > eff:
                    continue
                c = grad(stops, r / L)
                if f < .14:
                    c = lerp(c, (255, 255, 255), .25)               # lit edge
                elif f > .86:
                    c = lerp(c, (0, 0, 0), sep_dark)                # shadow between feathers
                elif f > .7:
                    c = lerp(c, (0, 0, 0), .12)
                px[x, y] = c + (255,)
                break
    out = img.copy()
    po = out.load()
    for y in range(n):
        for x in range(n):
            if px[x, y][3]:
                continue
            if any(0 <= x + a < n and 0 <= y + b < n and px[x + a, y + b][3] for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                po[x, y] = OUTLINE
    return out


def angel():
    white = [(0, (214, 218, 228)), (.35, (246, 247, 251)), (1, (255, 255, 255))]
    long_ = [(0, (200, 204, 216)), (.5, (238, 240, 246)), (.9, (226, 230, 240)), (1, (196, 202, 218))]
    scales = [(0, (206, 210, 222)), (.6, (240, 242, 248)), (1, (226, 230, 240))]
    return draw(128, 4, 30, [
        (-55, 104, 26, lambda t: 19 + 4 * math.cos(math.radians(t - 20)), scales, 0),        # small top feathers
        (-20, 106, 15, lambda t: 46 - .08 * (t - 40), white, 0),                               # middle layer
        (50, 102, 11, lambda t: 93 - .35 * (t - 50), long_, 0),                                # long hanging feathers
    ], sep_dark=.35, tip=.25)


def phoenix():
    fire = [(0, (80, 8, 18)), (.35, (170, 24, 30)), (.65, (226, 52, 40)), (.86, (250, 130, 50)), (1, (255, 214, 110))]
    inner = [(0, (90, 10, 20)), (.5, (196, 34, 34)), (.85, (240, 92, 44)), (1, (255, 170, 70))]
    return draw(128, 6, 68, [
        (-66, 112, 24, lambda t: 15, inner, 0),
        (-72, 112, 18, lambda t: 28 + 3 * math.cos(math.radians(t)), inner, 0),
        (38, 118, 9, lambda t: 42 - .04 * (t - 38), fire, 0),
        (-76, 80, 16, lambda t: 52 + 6 * math.cos(math.radians(t - 5)) - 8 * max(0, t - 40) / 40, fire, 0),
    ], sep_dark=.6, tip=.3)


if __name__ == '__main__':
    a, p = angel(), phoenix()
    sheet = Image.new('RGBA', (128 * 6 + 60, 128 * 3 + 40), (38, 40, 52, 255))
    sheet.alpha_composite(a.resize((384, 384), Image.NEAREST), (20, 20))
    sheet.alpha_composite(p.resize((384, 384), Image.NEAREST), (424, 20))
    sheet.save('/tmp/fan.png')
