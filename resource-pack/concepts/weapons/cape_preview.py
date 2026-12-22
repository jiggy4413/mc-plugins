"""Rough 3D preview of the cape model on a player (orthographic, painter's algorithm, textured faces)."""
import math
from PIL import Image, ImageDraw
import cape_model as CM

def rot(p, yaw, pitch):
    x, y, z = p[0] - 8, p[1] - 8, p[2] - 8
    c, s = math.cos(yaw), math.sin(yaw)
    x, z = x * c - z * s, x * s + z * c
    c, s = math.cos(pitch), math.sin(pitch)
    y, z = y * c - z * s, y * s + z * c
    return x, y, z

FACES = {  # corners for each face of box (x0..x1,y0..y1,z0..z1), ordered TL,TR,BR,BL as seen from outside
    'north': lambda a, b: [(b[0], b[1], a[2]), (a[0], b[1], a[2]), (a[0], a[1], a[2]), (b[0], a[1], a[2])],
    'south': lambda a, b: [(a[0], b[1], b[2]), (b[0], b[1], b[2]), (b[0], a[1], b[2]), (a[0], a[1], b[2])],
    'west': lambda a, b: [(a[0], b[1], a[2]), (a[0], b[1], b[2]), (a[0], a[1], b[2]), (a[0], a[1], a[2])],
    'east': lambda a, b: [(b[0], b[1], b[2]), (b[0], b[1], a[2]), (b[0], a[1], a[2]), (b[0], a[1], b[2])],
    'up': lambda a, b: [(a[0], b[1], a[2]), (b[0], b[1], a[2]), (b[0], b[1], b[2]), (a[0], b[1], b[2])],
    'down': lambda a, b: [(a[0], a[1], b[2]), (b[0], a[1], b[2]), (b[0], a[1], a[2]), (a[0], a[1], a[2])],
}
LIGHT = {'up': 1.0, 'down': .5, 'north': .8, 'south': .8, 'east': .65, 'west': .65}

def render(yaw_deg, pitch_deg, S=14, size=520):
    tex = CM.texture()
    yaw, pitch = math.radians(yaw_deg), math.radians(pitch_deg)
    faces = []
    skin, shirt, pants = (200, 150, 110), (60, 120, 160), (50, 60, 120)
    body = [((4, 16, 4), (12, 24, 12), skin), ((4, 4, 6), (12, 16, 10), shirt), ((0, 4, 6), (4, 16, 10), shirt),
            ((12, 4, 6), (16, 16, 10), shirt), ((4, -8, 6), (8, 4, 10), pants), ((8, -8, 6), (12, 4, 10), pants)]
    for a, b, col in body:
        for f, fn in FACES.items():
            faces.append((fn(a, b), col, None, f))
    for e in CM.elements():
        a, b = e['from'], e['to']
        for f, spec in e['faces'].items():
            faces.append((FACES[f](a, b), None, spec['uv'], f))
    import numpy as np
    img = Image.new('RGBA', (size, size), (120, 160, 210, 255))
    ip = img.load()
    zbuf = np.full((size, size), 1e9)
    for pts, col, uvr, f in faces:
        P = [np.array(rot(p, yaw, pitch)) for p in pts]
        quad = [(size / 2 + p[0] * S, size * .58 - p[1] * S) for p in P]
        A = np.array(quad[0]); Bv = np.array(quad[1]) - A; Dv = np.array(quad[3]) - A
        M = np.array([[Bv[0], Dv[0]], [Bv[1], Dv[1]]])
        if abs(np.linalg.det(M)) < 1e-6:
            continue
        Mi = np.linalg.inv(M)
        src = None
        if col is None:
            u0, v0, u1, v1 = [q * 4 for q in uvr]
            src = tex.crop((int(min(u0, u1)), int(min(v0, v1)), int(max(u0, u1)), int(max(v0, v1))))
            if u1 < u0:
                src = src.transpose(Image.FLIP_LEFT_RIGHT)
            sp = src.load()
        light = LIGHT[f]
        xs = [q[0] for q in quad]; ys = [q[1] for q in quad]
        for yy in range(max(0, int(min(ys))), min(size, int(max(ys)) + 1)):
            for xx in range(max(0, int(min(xs))), min(size, int(max(xs)) + 1)):
                s_, t_ = Mi @ (np.array([xx + .5, yy + .5]) - A)
                if not (0 <= s_ < 1 and 0 <= t_ < 1):
                    continue
                z = P[0][2] + s_ * (P[1][2] - P[0][2]) + t_ * (P[3][2] - P[0][2])
                if z >= zbuf[yy, xx]:
                    continue
                if src is not None:
                    c = sp[min(src.width - 1, int(s_ * src.width)), min(src.height - 1, int(t_ * src.height))]
                    if c[3] == 0:
                        continue
                    c = c[:3]
                else:
                    c = col
                zbuf[yy, xx] = z
                ip[xx, yy] = tuple(int(v * light) for v in c) + (255,)
    return img

if __name__ == '__main__':
    out = Image.new('RGBA', (1040 + 520, 520))
    for i, (yw, pt) in enumerate(((20, 18), (-20, 18), (70, 10))):
        out.alpha_composite(render(yw, pt), (i * 520, 0))
    out.save('/tmp/cape3d.png')
