"""ロゴの字「クローディア」の形。書体は使わず、筆の中心線と太さから一画ずつ起こす。

座標は 1600x900 の画面のもの。右上がりの傾きは、make_logo.py が最後にまとめて掛ける。
"""
import math

import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from shapely import affinity
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

STEP = 1.2  # 輪郭の点の間隔。縁取りの計算に使うので、曲線が角ばって見えない細かさにする


def centre(pts):
    """通過点 (x, y, 太さ) を滑らかにつなぎ、等間隔の点と太さにする。"""
    p = np.array(pts, float)
    d = np.r_[0, np.cumsum(np.sqrt(np.hypot(*np.diff(p[:, :2], axis=0).T)))]  # 向心パラメーター。点の間隔が不揃いでも膨らまない
    t = np.linspace(0, d[-1], 4000)
    xy = CubicSpline(d, p[:, :2], bc_type='natural')(t) if len(p) > 2 else np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
    w = np.maximum((CubicSpline(d, p[:, 2], bc_type='natural') if len(p) > 2 else PchipInterpolator(d, p[:, 2]))(t), min(p[:, 2]))
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(xy, axis=0).T))]
    n = max(8, int(s[-1] / STEP))
    u = np.linspace(0, s[-1], n)
    return np.c_[np.interp(u, s, xy[:, 0]), np.interp(u, s, xy[:, 1])], np.interp(u, s, w)


def normal(xy):
    g = np.gradient(xy, axis=0)
    g /= np.hypot(*g.T)[:, None]
    return np.c_[-g[:, 1], g[:, 0]]


def stroke(*pts, start=None, end=None, ball=0):
    """太さの変わる一画。start / end は切り口の傾き（度。0 が画に直角）、ball は終わりの玉の半径。"""
    xy, w = centre(pts)
    g = np.gradient(xy, axis=0)
    a0, a1 = (math.atan2(g[i][1], g[i][0]) for i in (0, -1))
    if start is not None:  # 斜めに切るぶんを余らせる
        xy = np.vstack([xy[0] - w[0] * np.array([math.cos(a0), math.sin(a0)]), xy])
        w = np.r_[w[0] - (w[20] - w[0]) / (20 * STEP) * w[0], w]
    if end is not None:
        xy = np.vstack([xy, xy[-1] + w[-1] * np.array([math.cos(a1), math.sin(a1)])])
        w = np.r_[w, w[-1] + (w[-1] - w[-21]) / (20 * STEP) * w[-1]]
    n = normal(xy) * w[:, None] / 2
    # 巻きの強い所で輪郭が自分に重なっても壊れないよう、短い四角と丸を足し合わせる
    parts = [Polygon([xy[i] + n[i], xy[i + 1] + n[i + 1], xy[i + 1] - n[i + 1], xy[i] - n[i]]).convex_hull for i in range(len(xy) - 1)]
    if ball:
        parts.append(Point(pts[-1][:2]).buffer(ball, 48))
    shape = unary_union([q.buffer(.02) for q in parts if q.area > 0])
    for cut, a, at, back in ((start, a0, pts[0], 1), (end, a1, pts[-1], -1)):
        if cut is None:
            continue
        b = a + math.radians(cut)
        f = np.array([math.cos(b), math.sin(b)]) * back
        s = np.array([-f[1], f[0]])
        o = np.array(at[:2], float)
        shape = shape.difference(Polygon([o + s * 90, o + s * 90 - f * 160, o - s * 90 - f * 160, o - s * 90]))
    return shape


def soften(g, r=2.2, inner=3):
    """外の角と、画の入り隅を、わずかに丸める。"""
    return g.buffer(-r, 24).buffer(r + inner, 24).buffer(-inner, 24)


def dia(x, y, r, k=1.0):
    """意匠の菱。"""
    return Polygon([(x - r * k, y), (x, y - r), (x + r * k, y), (x, y + r)])


def coil(x, y, heading, turn, r0, r1, w0, w1, n=14):
    """巻き毛の先。heading（度。右が 0、下が 90）へ進みながら turn 度（正が時計回り）回り、半径が r0 から r1 へ縮む。"""
    r, k = [], 240
    h, dh = math.radians(heading), math.radians(turn) / k
    for i in range(k + 1):
        t = i / k
        if i and i % (k // n) == 0:
            r.append((x, y, w0 + (w1 - w0) * t))
        step = abs(dh) * r0 * (r1 / r0) ** t
        x, y, h = x + step * math.cos(h + dh / 2), y + step * math.sin(h + dh / 2), h + dh
    return r


def ku():
    return [
        stroke((206, 210, 70), (180, 318, 64), (132, 410, 38), (60, 480, 5), start=24),
        stroke((188, 303, 33), (270, 299, 39), (376, 292, 50)),
        stroke((400, 260, 58), (383, 360, 78), (326, 494, 74), (230, 602, 50), (136, 648, 31), *coil(136, 648, 170, 440, 72, 15, 31, 11), start=38, ball=13),
    ]


def ro():
    return [
        stroke((480, 344, 54), (483, 470, 58), (490, 640, 52), start=-16, end=-12),
        stroke((706, 324, 62), (701, 470, 66), (690, 640, 58), start=34, end=14),
        stroke((480, 376, 34), (590, 368, 36), (706, 366, 42)),
        stroke((484, 592, 36), (590, 594, 34), (696, 592, 36)),
    ]


def de():
    return [
        stroke((976, 266, 36), (1044, 260, 43), (1132, 244, 60), end=-34),
        stroke((914, 392, 32), (1040, 384, 43), (1196, 364, 66), end=-34),
        stroke((1078, 392, 70), (1072, 474, 71), (1030, 568, 52), (936, 650, 6)),
    ]


def small_i():
    """小さい「ィ」は執事。すそを燕尾に切り込む。"""
    q = stroke((1262, 492, 54), (1264, 560, 56), (1263, 634, 57), end=0)
    return [
        stroke((1346, 388, 62), (1304, 460, 56), (1238, 516, 37), (1152, 556, 5), start=28),
        q.difference(Polygon([(1242, 646), (1263, 600), (1284, 646)])),
    ]


def a():
    return [
        stroke((1360, 294, 36), (1470, 286, 43), (1596, 276, 48)),
        stroke((1630, 240, 56), (1618, 312, 70), (1580, 376, 50), (1520, 424, 6), start=36),
        # 終わりの払い。名前の下を左へ掬い、巻き毛になる
        stroke((1462, 380, 58), (1466, 462, 72), (1432, 582, 72), (1326, 688, 58), (1150, 744, 46), (950, 752, 39), (770, 734, 33), (640, 720, 28), *coil(640, 720, 183, -440, 76, 15, 28, 11), start=22, ball=13),
    ]


def dakuten():
    return [placed('de', dia(1184, 210, 30)), placed('de', dia(1240, 256, 30))]


LETTERS = dict(ku=ku, ro=ro, de=de, i=small_i, a=a)


# 字ごとの倍率、傾き（度。正が右下がり）、ずらし。軸は字の足元。大きさと傾きをそろえないことで、ロゴらしい弾みを出す
PLACE = {
    'ku': (1.13, -3, (240, 640), (0, 0)),
    'ro': (.95, 3, (595, 640), (-20, 6)),
    'de': (1.12, -2, (1060, 640), (-54, 0)),
    'i': (1.0, 4, (1283, 634), (-93, -26)),
    'a': (1.12, 0, (1462, 700), (-92, 0)),
}


def put(k, x, y):
    """字 k の座標を、組んだあとの座標にする。"""
    z, deg, (ox, oy), (dx, dy) = PLACE[k]
    c, s = z * math.cos(math.radians(deg)), z * math.sin(math.radians(deg))
    return ox + c * (x - ox) - s * (y - oy) + dx, oy + s * (x - ox) + c * (y - oy) + dy


def placed(k, g):
    a, b = put(k, 0, 0)
    (cx, cy), (sx, sy) = put(k, 1, 0), put(k, 0, 1)
    return affinity.affine_transform(g, [cx - a, sx - a, cy - b, sy - b, a, b])


def build():
    return {k: placed(k, soften(unary_union(f()))) for k, f in LETTERS.items()}


def path(g, dp=2):
    """shapely の図形を SVG の path にする。"""
    d = ''
    for q in getattr(g, 'geoms', [g]):
        if q.is_empty or q.geom_type != 'Polygon':
            continue
        for r in [q.exterior, *q.interiors]:
            d += 'M' + 'L'.join(f'{x:.{dp}f} {y:.{dp}f}' for x, y in list(r.simplify(.03).coords)[:-1]) + 'Z'
    return d
