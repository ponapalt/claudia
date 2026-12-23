"""着せ替え「魔女」。黒と深い紫のドレスに橙の差し色、裾は蜘蛛の巣のレース。髪飾りの「魔女帽」も、ここで描く。

スカートの外形は santa.py と同じ型紙（claudia.py のドレスと同じ形）なので、姿勢の変形も同じように掛かる。
手袋は黒い長手袋、ブーツは gerbera.py の形を色替えして使う。

import すると claudia.py の OUTFITS に witch が、HATS に witch が加わる。

python surfaces.py --outfit witch --hat witch [番号...]
"""
import math
from pen import *
import claudia as c
import gerbera as g
import santa as sa
from claudia import CX, GO, GOH, GOL, tailored
from gerbera import placed
from santa import HEM, SIDE, recolored, unwarped

BK, BKS, BKH, BKL = '#382C4C', '#241B35', '#6A5889', '#120C1C'  # 黒（紫を含む）
PU, PUS, PUH, PUL = '#6A4699', '#4C2F75', '#9670C4', '#22143A'
OR, ORS, ORH, ORL = '#F08A2C', '#C4601A', '#FFC078', '#6B300C'


class Glove:
    """黒い長手袋。c.Glove と同じ項目。"""
    fill, shade, line, soft, finger = '#5B4982', '#3F3160', '#130D1E', '#9381B8', '#1F1633'


def gloves():
    c.arm_down(Glove)
    c.arm_up(Glove)


BOOTS = dict(W='#40324F', WS='#2A2038', WD='#1D1529', WL='#0F0A16', NVL='#0F0A16', OR='#F08A2C', ORS='#C4601A')


def boots(at=(462, 538)):
    with recolored(**BOOTS):
        g.boots(at)


def dangling_boots(shapes):
    with recolored(**BOOTS):
        g.dangling_boots(shapes)


def plain(path, n):
    """型紙の上の等間隔の点。仕立ての補正は、描くときに掛かる。"""
    keep, warp[0], pose[0] = (warp[0], pose[0]), None, None
    p = resample(sample(path), n)
    warp[0], pose[0] = keep
    return p


def bat(x, y, s, a=0, col=OR):
    """こうもり。s は片翼の長さ。"""
    half = [(0, -.16), (.07, -.34), (.13, -.2), (.3, -.24), (.52, -.42), (1, -.2), (.86, -.04), (.8, .2), (.62, .06), (.44, .24), (.3, .1), (.14, .2), (0, .42)]
    t = math.radians(a)
    p = [(u, v) for u, v in half] + [(-u, v) for u, v in half[-2:0:-1]]
    emit(f'<path d="{poly([(x + s * (u * math.cos(t) - v * math.sin(t)), y + s * (u * math.sin(t) + v * math.cos(t))) for u, v in p])}" fill="{col}"/>')


def moon(x, y, r):
    """三日月。"""
    emit(f'<path d="M{x + r * .5:.1f} {y - r * .87:.1f}A{r} {r} 0 1 0 {x + r * .5:.1f} {y + r * .87:.1f}A{r * .92:.1f} {r * .92:.1f} 0 1 1 {x + r * .5:.1f} {y - r * .87:.1f}Z" fill="#F6CE72"/>')


# ---------------------------------------------------------------- スカート
@tailored
def petticoat():
    ruffle([(136, 1370), (240, 1412), (350, 1425), (500, 1425), (650, 1425), (752, 1412), (861, 1370)],
           [(132, 1424), (236, 1466), (350, 1474), (500, 1470), (650, 1474), (761, 1466), (865, 1424)], 22, 10, OR, ORS, ORL)


def lace(n=12, drop=40):
    """蜘蛛の巣のレース。裾に沿って巣を並べ、すき間から橙のフリルを見せる。"""
    p = plain(HEM, n * 2)
    for i in range(n):
        a, m, b = p[2 * i], p[2 * i + 1], p[2 * i + 2]
        a, m, b = (a[0], a[1] - 8), (m[0], m[1] - 8), (b[0], b[1] - 8)
        ends = []
        for k in range(5):
            t = math.pi * k / 4
            ends.append((m[0] - math.cos(t) * (b[0] - a[0]) / 2, m[1] + math.sin(t) * drop + (b[1] - a[1]) / 2 * -math.cos(t)))
        for e in ends[1:-1]:
            ink([m, e], BKL, 5, 0, 0)
        for r, w in ((.55, 4.5), (1, 7)):
            q = [(m[0] + (x - m[0]) * r, m[1] + (y - m[1]) * r) for x, y in ends]
            for u, v in zip(q, q[1:]):
                # 糸は、支えの間で内へたるむ
                ink([u, ((u[0] + v[0]) / 2 + (m[0] - (u[0] + v[0]) / 2) * .13, (u[1] + v[1]) / 2 + (m[1] - (u[1] + v[1]) / 2) * .13), v], BKL, w, 0, 0)
    ink([(x, y - 4) for x, y in p], BKL, 10, 0, 0)


FRONT = [(478, 790, 'c'), (452, 900), (410, 1080), (366, 1250), (322, 1433, 'c')]  # 黒い布の、前の開き


def panel():
    """左右の黒い布。前を開けて、紫の前布を見せる。"""
    with shape(SIDE + [HEM[1], (322, 1433, 'c')] + FRONT[-2::-1], BK, BKL, 3):
        for z in ([(424, 780), (300, 1060), (190, 1440), (236, 1440), (330, 1080)], [(410, 770), (240, 1040), (120, 1400), (150, 1420), (262, 1060)], [(450, 800), (384, 1060), (276, 1440), (312, 1440), (404, 1070)]):
            fill(sp([z[0] + ('c',)] + z[1:]), BKS, .8)
        ink([(372, 900), (290, 1130), (246, 1360)], BKH, 13, .5, .5, .6)
        ink([(436, 880), (392, 1050), (340, 1260)], BKH, 9, .5, .5, .5)
    ink([(x - 8, y) for x, y, *_ in FRONT[1:]], OR, 8, .15, 0)


@tailored
def skirt():
    right = mir(SIDE, CX)[::-1]
    with shape(SIDE + HEM[1:6] + right, PU, PUL, 3):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(480, 800, 'c'), (450, 1080), (398, 1450), (440, 1450), (474, 1090)])), PUS, .8)
            fill(sp(q([(470, 800, 'c'), (400, 1080), (310, 1450), (352, 1450), (426, 1090)])), PUS, .8)
            ink(q([(486, 900), (474, 1080), (462, 1240)]), PUH, 9, .5, .5, .5)
        for x, y, s, a in ((CX - 4, 1130, 30, 8), (452, 1218, 36, -12), (548, 1200, 28, 14), (404, 1356, 40, -14), (594, 1352, 40, 12)):
            unwarped(x, y, bat, s, a)
        unwarped(CX + 2, 1322, moon, 38)
    g.both(panel)
    folds = c.now['look'].get('folds')
    if folds:
        keep, warp[0] = warp[0], None
        folds()
        warp[0] = keep
    lace()


# ---------------------------------------------------------------- 胴とケープ
@tailored
def bodice():
    B = [(462, 516, 'c'), (430, 526), (404, 541), (396, 580), (402, 650), (414, 700), (429, 745), (424, 784, 'c')]
    with shape(B + [(462, 800), (CX, 836, 'c'), (534, 800)] + mir(B, CX)[::-1], BK, BKL, 2.8):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(390, 560), (420, 600), (430, 680), (444, 740), (444, 810), (390, 800)])), BKS, .9)
            ink(q([(448, 660), (452, 720), (458, 780)]), BKH, 7, .4, .4, .7)
        # 前は紫で、橙の紐で編み上げる
        with shape([(474, 600, 'c'), (522, 600, 'c'), (516, 720), (510, 800), (CX, 822, 'c'), (486, 800), (480, 720)], PU, BKL, 2.4):
            fill(poly([(460, 590), (540, 590), (540, 668), (460, 668)]), PUS, .8)
    for y in (672, 702, 732, 762):
        ink([(479, y), (517, y + 20)], ORS, 5.5, 0, 0)
        ink([(517, y), (479, y + 20)], OR, 5.5, 0, 0)
    ink([(424, 784), (462, 800), (CX, 834)], OR, 6, .1, 0)
    ink([(CX, 834), (534, 800), (572, 784)], OR, 6, 0, .1)


def cape_half():
    hem = [(322, 640, 'c'), (346, 634), (367, 662, 'c'), (384, 646), (414, 672, 'c'), (426, 634), (456, 640, 'c'), (462, 602), (484, 578, 'c')]
    with shape([(466, 518, 'c'), (430, 524), (400, 536), (366, 558), (340, 594)] + hem + [(494, 536, 'c')], BK, BKL, 2.8):
        fill(sp([(490, 520), (456, 560), (434, 600), (420, 660), (450, 650), (500, 560)]), BKS, .9)
        fill(sp([(384, 545), (366, 590), (362, 664), (386, 668), (384, 600)]), BKS, .8)
        ink([(412, 548), (402, 590), (402, 626)], BKH, 9, .5, .5, .7)
        ink([(352, 590), (344, 612), (342, 626)], BKH, 6, .5, .5, .6)
        d = sp(hem, False)
        emit(f'<path d="{d}" fill="none" stroke="{OR}" stroke-width="13" stroke-linejoin="miter"/>')


@tailored
def cape():
    swing = c.now['look']['swing'][0]
    keep = warp[0]

    def lifted(x, y):
        """腕を開いた側（画面左）の、肩から先を持ち上げる。"""
        k = min(1, max(0, (440 - x) / 70)) if swing else 0
        return keep(*c.turn(swing * .8 * k, 410, 548)(x, y))
    warp[0] = lifted
    g.both(cape_half)
    warp[0] = keep


def collar():
    """紫のフリルの襟と、橙のリボン、かぼちゃのブローチ。"""
    warp[0] = c.fit
    ruffle([(462, 508), (480, 519), (501, 523), (522, 519), (539, 508)], [(450, 524), (474, 538), (501, 543), (528, 538), (551, 524)], 9, 4, PU, PUS, PUL, 2)
    warp[0] = None
    unwarped(501, 558, ribbon)


def ribbon(x, y):
    for k in (-1, 1):
        q = lambda p: [(x + k * u, y + v) + tuple(r) for u, v, *r in p]
        with shape(q([(2, 2, 'c'), (10, 34), (18, 66, 'c'), (28, 54), (42, 56, 'c'), (28, 24), (10, 0, 'c')]), OR, ORL, 2.6):
            fill(sp(q([(0, 0), (16, 26), (22, 40), (8, 40)])), ORS, .8)
        with shape(q([(0, -5), (24, -20), (50, -20, 'c'), (46, 0), (52, 20, 'c'), (26, 15), (0, 7)]), OR, ORL, 2.6):
            fill(sp(q([(-4, -6), (20, 0), (40, 26), (-4, 26)])), ORS, .8)
            ink(q([(16, -8), (30, -13), (42, -12)]), ORH, 5, .3, .5)
    jack(x, y, 17)


def jack(x, y, r):
    """小さなかぼちゃのお化け。"""
    ink([(x, y - r * .8), (x + r * .25, y - r * 1.3)], ORL, 8, 0, 0)
    for dx, rx in ((-.5, .62), (.5, .62), (0, .62)):
        emit(f'<ellipse cx="{x + dx * r:.1f}" cy="{y}" rx="{rx * r:.1f}" ry="{r * .92:.1f}" fill="#F7A23B" stroke="{ORL}" stroke-width="2.4"/>')
    for k in (-1, 1):
        fill(poly([(x + k * r * .62, y - r * .02), (x + k * r * .14, y - r * .02), (x + k * r * .38, y - r * .5)]), BKL)
    fill(poly([(x - r * .62, y + r * .2), (x - r * .2, y + r * .32), (x, y + r * .2), (x + r * .2, y + r * .32), (x + r * .62, y + r * .2), (x + r * .3, y + r * .66), (x - r * .3, y + r * .66)]), BKL)


# ---------------------------------------------------------------- 魔女帽。つばが広く、先が画面右へくたりと折れる
def hat():
    brim = [(232, 268, 'c'), (276, 226), (372, 196), (500, 184), (628, 196), (724, 222), (772, 258, 'c'), (700, 262), (612, 252), (500, 250), (392, 258), (304, 276)]
    with shape(brim, BK, BKL, 3.4):
        fill(sp([(352, 214), (420, 246), (500, 252), (590, 246), (652, 214), (700, 240), (620, 262), (500, 256), (390, 266), (320, 246)]), BKS, .8)
        ink([(262, 254), (320, 226), (372, 214)], BKH, 9, .4, .5, .8)
        ink([(652, 218), (706, 232), (744, 250)], BKH, 7, .4, .5, .7)
    ink([(238, 268), (304, 270), (392, 252), (500, 244), (612, 246), (700, 256), (764, 257)], OR, 6, .12, .12)
    cone = [(382, 218, 'c'), (404, 176), (428, 130), (462, 98), (510, 84), (566, 90), (620, 112), (664, 146), (694, 190, 'c'), (650, 168), (606, 158), (588, 166, 'c'), (606, 190), (620, 216, 'c'), (560, 232), (500, 236), (438, 232)]
    with shape(cone, BK, BKL, 3.4):
        fill(sp([(560, 80), (596, 130), (590, 170), (610, 240), (720, 220), (700, 120)]), BKS, .85)
        fill(sp([(690, 200), (650, 160), (600, 140), (560, 142), (590, 172), (640, 180)]), BKS)
        ink([(424, 164), (446, 128), (480, 106), (520, 98)], BKH, 11, .4, .5, .8)
        # 折れ目のしわ
        ink([(588, 166), (560, 152), (530, 150)], BKL, 4, .05, .8)
        ink([(462, 126), (490, 136), (520, 134)], BKL, 3.4, .3, .7, .8)
        # 橙の帯
        with shape([(370, 190, 'c'), (438, 206), (500, 210), (562, 206), (630, 188, 'c'), (640, 226, 'c'), (560, 242), (500, 246), (438, 242), (364, 228, 'c')], OR, ORL, 2.8):
            fill(sp([(540, 200), (640, 180), (650, 236), (560, 250)]), ORS, .7)
            ink([(410, 208), (450, 216), (484, 218)], ORH, 5, .3, .5)
    sa.unwarped(478, 224, buckle)


def buckle(x, y):
    for col, w in ((GOL, 12), (GO, 7.5), (GOH, 2)):
        emit(f'<rect x="{x - 20:.1f}" y="{y - 17:.1f}" width="40" height="34" rx="4" fill="none" stroke="{col}" stroke-width="{w}"/>')


c.HATS['witch'] = hat
c.OUTFITS['witch'] = dict(feet=[boots], body=[petticoat, skirt, bodice], gloves=[gloves], arms=[cape, collar], fan=True, hand=Glove, skirt=True,
                          roles={c.shoes: boots, c.underskirt: petticoat, c.overskirt: skirt}, cloth=(BKS, BKL, ORS), dangling=dangling_boots)
