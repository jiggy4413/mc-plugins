"""Shared weapon shapes (layout matches the frost weapons so they hold the same way in hand)."""
import math
from px import Sprite

PULL = {0: None, 1: (19.5, 19.5), 2: (21, 21), 3: (22.5, 22.5)}


def bow(s, limb_mat, string_rgb, pull=0, arrow=None, r=1.5):
    """Limbs bend from the bottom left, through the upper left, to the top right. pull 0..3."""
    limb = [(4, 28.5), (3.6, 22), (5, 15), (8.5, 9.5), (14, 5.5), (21, 3.8), (28.5, 3.5)]
    s.path(limb, r, limb_mat)
    a, b = (5.5, 27), (27, 5.5)
    v = PULL[pull]
    segs = [(a, b)] if v is None else [(a, v), (v, b)]
    for p, q in segs:
        n = 60
        for k in range(n + 1):
            x = p[0] + (q[0] - p[0]) * k / n
            y = p[1] + (q[1] - p[1]) * k / n
            if s.mat[int(y)][int(x)] is None or (int(x), int(y)) in s.fix:
                s.color(int(x), int(y), string_rgb)
    if v is not None and arrow:
        shaft, head, fletch = arrow
        tip = (7.5 - pull * .4, 7.5 - pull * .4)
        n = 60
        for k in range(n + 1):
            x = v[0] + (tip[0] - v[0]) * k / n
            y = v[1] + (tip[1] - v[1]) * k / n
            s.color(int(x), int(y), shaft)
        tx, ty = int(tip[0]), int(tip[1])
        for dx, dy in [(0, 0), (-1, -1), (-1, 0), (0, -1)]:
            s.color(tx + dx, ty + dy, head)
        vx, vy = int(v[0]), int(v[1])
        for dx, dy in [(-1, -2), (-2, -1), (-2, -2), (-3, -2), (-2, -3)]:
            s.color(vx + dx, vy + dy, fletch)
    return limb


def crescent(s, pts, rs, mat):
    for (a, ra), (b, rb) in zip(zip(pts, rs), zip(pts[1:], rs[1:])):
        steps = 6
        for k in range(steps):
            t0, t1 = k / steps, (k + 1) / steps
            p = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            q = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            s.line(p, q, ra + (rb - ra) * (t0 + t1) / 2, mat)


def spear_shaft(s, mat, r=0.9):
    """long shaft from the bottom left corner almost to the top right; returns the tip base point."""
    s.line((1.5, 30.5), (22, 10), r, mat)
    return (22, 10)


def spear_head(s, mat, edge=None, length=9.5, width=2.6):
    """leaf-shaped head from (21,11) to the top right corner."""
    a = (20.5, 11.5)
    d = (0.707, -0.707)
    for k in range(101):
        t = k / 100
        w = width * math.sin(math.pi * min(1, t / 0.55)) if t < 0.55 else width * (1 - t) / 0.45
        x, y = a[0] + d[0] * length * t, a[1] + d[1] * length * t
        s.line((x, y), (x + .01, y + .01), max(.45, w), mat)
    if edge:
        for k in range(10, 96):
            t = k / 100
            w = width * math.sin(math.pi * min(1, t / 0.55)) if t < 0.55 else width * (1 - t) / 0.45
            x, y = a[0] + d[0] * length * t, a[1] + d[1] * length * t
            if w > .9:
                s.put(int(x + (w - .5) * .707), int(y + (w - .5) * .707), edge)


def heater(x, y, cx=16, top=3, bottom=29, half=12):
    """heater-shield outline: flat top with rounded shoulders, sides curving to a point."""
    if y < top or y > bottom:
        return False
    t = (y - top) / (bottom - top)
    w = half if t < 0.45 else half * math.sqrt(max(0, 1 - ((t - 0.45) / 0.55) ** 1.6))
    if t < 0.08:
        w = half - (0.08 - t) * 30
    return abs(x - cx) <= w


def wing_shape(cx, side, root_y=22, span=21, rise=17, drop=13, scallops=5):
    """(x,y) -> (inside, u along span 0..1, depth 0..1 from top edge, on_scallop_tip) for one wing."""
    def f(x, y):
        X = (x + .5 - cx) * side - 3
        if X < 0 or X > span:
            return None
        u = X / span
        top = root_y - rise * (u ** 0.75)
        h = 4 + drop * math.sin(math.pi * (0.15 + 0.8 * u)) * (1 - 0.35 * u)
        sc = (u * scallops) % 1
        bottom = top + h + 2.6 * math.sin(math.pi * sc)
        Y = y + .5
        if top <= Y <= bottom:
            return (u, (Y - top) / (bottom - top), bottom - Y < 2.2)
        return None
    return f


def local(center, pts, along=(0.707, -0.707), out=(-0.707, -0.707)):
    """points given as (distance along the haft, distance out from it) -> sprite coordinates."""
    return [(center[0] + a * along[0] + o * out[0], center[1] + a * along[1] + o * out[1]) for a, o in pts]


def pick_head(s, H, mat, half=10.5, thick=1.9, bow=0.045, tip_mat=None, tip_len=2.5):
    """pickaxe head: a bar across the top of the haft, bowed up in the middle, tapering to points."""
    pts = []
    for k in range(-20, 21):
        o = half * k / 20
        a = 1.5 - bow * o * o
        r = thick * (1 - (abs(o) / half) ** 2.2) + .45
        pts.append((local(H, [(a, o)])[0], r, abs(o)))
    for (p, rp, ap), (q, rq, aq) in zip(pts, pts[1:]):
        m = tip_mat if (tip_mat and min(ap, aq) > half - tip_len) else mat
        s.line(p, q, (rp + rq) / 2, m)


def trident_head(s, base_pt, mat, tips=None, length=9.0, spread=3.4):
    """three prongs pointing to the top right from base_pt: a crossbar across the shaft, a long centre prong
    and two shorter side prongs, each with a small barb. tips: (left, centre, right) materials for the points."""
    A = (0.707, -0.707)      # along the shaft
    N = (0.707, 0.707)       # across it
    P = lambda a, o: (base_pt[0] + A[0] * a + N[0] * o, base_pt[1] + A[1] * a + N[1] * o)
    s.line(P(0, -spread), P(0, spread), 1.0, mat)                       # crossbar
    s.line(P(0, -spread), P(length - 2.5, -spread), 0.8, mat)           # side prongs
    s.line(P(0, spread), P(length - 2.5, spread), 0.8, mat)
    s.line(P(-1, 0), P(length, 0), 0.95, mat)                           # centre prong
    for o, L, t in ((-spread, length - 2.5, 0), (0, length, 1), (spread, length - 2.5, 2)):
        tip_mat = tips[t] if tips else mat
        s.line(P(L - 1.8, o), P(L + 0.8, o), 0.75, tip_mat)
        side = -1 if o < 0 else 1
        s.line(P(L - 2.2, o), P(L - 3.4, o + side * 1.2), 0.45, tip_mat)   # barb


def leaf(s, base_pt, d, mat, length=8.0, width=2.4, edge=None):
    """leaf-shaped spear head from base_pt pointing along unit vector d (widest a third of the way up)."""
    nx, ny = -d[1], d[0]
    for k in range(101):
        t = k / 100
        w = width * math.sin(math.pi * min(1, t / 0.4)) if t < 0.4 else width * (1 - t) / 0.6
        x, y = base_pt[0] + d[0] * length * t, base_pt[1] + d[1] * length * t
        s.line((x, y), (x + .01, y + .01), max(.45, w), mat)
        if edge and w > 1.0 and 0.1 < t < 0.95:
            s.put(int(x + nx * (w - .4)), int(y + ny * (w - .4)), edge)


def double_spear(s, shaft_mat, head_mat, edge=None, length=7.5, width=2.3):
    """a spear with a head at both ends: shaft corner to corner, heads at the top right and bottom left."""
    a, b = (8, 24), (24, 8)
    s.line(a, b, 0.95, shaft_mat)
    leaf(s, (23, 9), (0.707, -0.707), head_mat, length, width, edge)
    leaf(s, (9, 23), (-0.707, 0.707), head_mat, length, width, edge)
    return a, b


def double_scythe(s, haft_mat, blade_mat):
    """a haft with a crescent blade at each end, turned opposite ways (point symmetric around the centre)."""
    s.line((6, 26), (26, 6), 1.15, haft_mat)
    top = sharp_blade(s, blade_mat, anchor=(25.5, 6.5), k=0.62)
    bottom = sharp_blade(s, blade_mat, anchor=(6.5, 25.5), k=0.62, flip=True)
    return top, bottom


# Scythe blade: the original drooping crescent (same centre line as before), but drawn as a polygon that
# tapers to a needle point with a crisp inner edge, instead of round brush strokes that ended in a blunt blob.
# Points are for a haft ending at (22, 10); blade_pts() moves/scales them to any anchor.
_MID = [(22.5, 9.5), (21.3, 5.6), (17.4, 3.1), (11.4, 2.9), (6.0, 4.3), (2.6, 7.4), (1.2, 10.6)]
_HALF = [2.7, 2.9, 2.6, 2.0, 1.3, 0.6, 0.0]


def blade_pts(anchor=(22, 10), k=1.0, flip=False):
    """the blade outline as (outer spine, inner cutting edge), moved so its root sits at anchor and scaled by k;
    flip turns it 180 degrees (for the second blade of a double scythe)."""
    def tf(p):
        x, y = (p[0] - 22) * k, (p[1] - 10) * k
        if flip:
            x, y = -x, -y
        return (anchor[0] + x, anchor[1] + y)
    outer, inner = [], []
    n = len(_MID)
    for i, (p, r) in enumerate(zip(_MID, _HALF)):
        a = _MID[max(0, i - 1)]; b = _MID[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L                      # points to the outside (up/left) of the curve
        outer.append(tf((p[0] + nx * r, p[1] + ny * r)))
        inner.append(tf((p[0] - nx * r * 0.85, p[1] - ny * r * 0.85)))
    return outer, inner[::-1]


def sharp_blade(s, mat, edge_mat=None, anchor=(22, 10), k=1.0, flip=False):
    spine, edge = blade_pts(anchor, k, flip)
    s.poly(spine + edge[1:], mat)
    s.line(spine[0], edge[-1], 1.2 * k, mat)          # solid root where it meets the haft
    edge = edge[1:]                                    # from just behind the tip back to the root
    if edge_mat:                                       # bright cutting edge along the inside curve
        s.path(edge[:-1], 0.5 * max(k, .8), edge_mat)
    return spine, edge


def double_scythe_crescent(s, haft_mat, blade_mat):
    """the earlier double scythe (round crescent blades), kept for Hercules: the server owner liked it better."""
    s.line((5, 27), (27, 5), 1.15, haft_mat)
    pts = [(26.5, 5.5), (24.5, 2.8), (20.5, 2.2), (16.5, 2.8), (13, 4.6)]
    rs = [1.6, 1.9, 1.7, 1.1, 0.45]
    crescent(s, pts, rs, blade_mat)
    crescent(s, [(32 - x, 32 - y) for x, y in pts], rs, blade_mat)
    return pts
