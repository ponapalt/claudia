"""着せ替え「ガーベラ」。白を主役に、橙・黒紫・金を重ねた衣装。

ケープ付きの白いブラウス、黒紫のコルセット、白と橙の布を段に垂らしたスカート、白いブーツ。
裾の外形は claudia.py のドレスと同じ型紙なので、姿勢の変形（お辞儀、浮いた姿）も同じように掛かる。
花は放射状の図形に見えないよう、花びらの先を丸くして二重に重ねる。

import すると claudia.py の OUTFITS に gerbera が加わる。

python surfaces.py --outfit gerbera [番号...]
"""
import math
from pen import *
import claudia as c
from claudia import CX, GO, GOH, GOL, Skin, mir, tailored, dot

# 白の影は青みの紫。暖色のドレスと見分けが付き、瞳の色ともそろう
W, WS, WD, WL = '#FFFDFA', '#E5DBE8', '#CBBCD3', '#725F7C'
FR, FRS, FRL = W, WS, WL  # 袖口のフリル。袖と違う色にする衣装（maid.py）のために分けてある
NV, NVS, NVH, NVL = '#2B2235', '#1C1524', '#54466A', '#130D19'  # 限りなく黒に近い紫
OR, ORS, ORH, ORL = '#EE7F32', '#C95A1E', '#F9A35C', '#8A3A12'
GD = '#F2B63C'  # 布に刷った金の線


def petal(x, y, a, r0, r1, w, col, line=None, lw=1.4):
    """中心 (x, y) から a 度の向きの、先の丸い花びら。"""
    s, t = math.sin(math.radians(a)), math.cos(math.radians(a))
    p = [(x + u * t - v * s, y + u * s + v * t) for u, v in ((r0, 0), (r0 + (r1 - r0) * .55, w * .46), (r0 + (r1 - r0) * .86, w * .42), (r1, 0), (r0 + (r1 - r0) * .86, -w * .42), (r0 + (r1 - r0) * .55, -w * .46))]
    fill(sp([p[0] + ('c',)] + p[1:]), col, 1, f'stroke="{line}" stroke-width="{lw}" stroke-linejoin="round"' if line else '')


def bloom(x, y, r):
    """立体のガーベラ。奥と手前の二重の花びらと、金の花芯。"""
    n = 10
    for i in range(n):
        petal(x, y, 360 / n * (i + .5), r * .1, r * .9, r * .42, ORS, ORL, 1.8)
    for i in range(n):
        petal(x, y, 360 / n * i, r * .1, r, r * .42, OR, ORL, 1.8)
    for i in range(n):
        petal(x, y, 360 / n * i, r * .3, r * .74, r * .15, ORH)
    dot(x, y, r * .32, ORL)
    dot(x, y, r * .26, GO)
    dot(x - r * .07, y - r * .08, r * .12, GOH)


def sprig(x, y, h, col, lean=0, w=4):
    """布に刷った若枝。(x, y) は根元、h は高さ、lean は先の横へのずれ。"""
    p = lambda t: (x + lean * t * t, y - h * t)
    ink([p(0), p(.35), p(.7), p(.95)], col, w, .1, .5)
    for t, k in ((.16, .36), (.42, .33), (.68, .26)):
        for m in (-1, 1):
            leaf(*p(t), -90 + m * 48 + lean * .4, h * k, h * k * .5, col)
    leaf(*p(.86), -90 + lean * .6, h * .28, h * .14, col)


def placed(x, y):
    """型紙の点の、仕立てと姿勢の補正が掛かったあとの位置。"""
    for g in (warp[0], pose[0]):
        if g:
            x, y = g(x, y)
    return x, y


def tassel(x, y, k=1):
    """金の房。(x, y) は吊る所。形は変えず、位置だけが布に付いて動く。"""
    x, y = placed(x, y)
    keep, warp[0], pose[0] = (warp[0], pose[0]), None, None
    emit(f'<g transform="translate({x:.1f} {y:.1f}) scale({k})">')
    with shape([(-8, 14, 'c'), (-13, 50), (-17, 92, 'c'), (0, 97), (17, 92, 'c'), (13, 50), (8, 14, 'c')], '#F6CE72', GOL, 2.6):
        fill(poly([(4, 0), (5, 110), (30, 110), (20, 0)]), '#D99C3E')
        for u in (-8, -2, 4, 10):
            ink([(u * .5, 20), (u, 94)], GOL, 1.8, .3, .1, .8)
    with shape([(-9, 2), (0, -5), (9, 2), (10, 13), (0, 18), (-10, 13)], GO, GOL, 2.6):
        ink([(-5, 2), (-5, 12)], GOH, 4, .3, .3)
    emit('</g>')
    warp[0], pose[0] = keep


def printed(x, y, r, col, core, n=10):
    """布に刷ったガーベラ。花びらのあいだに地の色を残す。"""
    for i in range(n):
        petal(x, y, 360 / n * i - 90, r * .3, r, r * 4.7 / n, col)
    dot(x, y, r * .23, core)


def both(half):
    """画面左の片側を、裏返して右にも描く。"""
    half()
    keep = warp[0]
    warp[0] = lambda x, y: keep(997 - x, y)
    half()
    warp[0] = keep


# ---------------------------------------------------------------- 足とスカート
def boots(at=(462, 538)):
    for x in at:
        d = [(x - 33, 1400, 'c'), (x - 32, 1450), (x - 35, 1486), (x - 22, 1506), (x, 1510), (x + 22, 1506), (x + 35, 1486), (x + 32, 1450), (x + 33, 1400, 'c')]
        with shape(d, W, NVL, 3):
            fill(sp([(x + 12, 1400), (x + 20, 1470), (x + 8, 1512), (x + 44, 1512), (x + 44, 1400)]), WS)
            fill(poly([(x - 40, 1395), (x + 40, 1395), (x + 40, 1458), (x - 40, 1458)]), WD, .7)
            ink([(x - 25, 1480), (x, 1466), (x + 25, 1480)], WL, 2.2, .2, .2)
            for y in (1448, 1460):
                ink([(x - 11, y), (x + 11, y + 9)], ORS, 4, .05, .05)
                ink([(x + 11, y), (x - 11, y + 9)], OR, 4, .05, .05)
            fill(sp([(x - 42, 1493), (x - 20, 1501), (x, 1503), (x + 20, 1501), (x + 42, 1493), (x + 42, 1520), (x - 42, 1520)]), '#5A3A32')


@tailored
def petticoat():
    """裾から覗くフリルと、黒紫の脇布、白い前布。"""
    ruffle([(150, 1370), (240, 1412), (350, 1405), (500, 1395), (650, 1405), (752, 1412), (847, 1370)],
           [(134, 1420), (230, 1462), (350, 1458), (500, 1448), (650, 1458), (767, 1462), (863, 1420)], 20, 12, W, WS, WL)
    both(navy_side)
    front = [(462, 800, 'c'), (420, 980), (385, 1150), (338, 1395, 'c')]
    hem = [(338, 1395, 'c'), (420, 1408), (498, 1414), (577, 1408), (659, 1395, 'c')]
    with shape(front + hem[1:] + [(612, 1150), (577, 980), (535, 800, 'c')], W, WL, 2.4):
        for q in ([(455, 820), (400, 1060), (350, 1400), (388, 1405), (426, 1080), (468, 820)], [(484, 830), (452, 1100), (440, 1410), (462, 1410), (466, 1100)],
                  [(513, 830), (545, 1100), (557, 1410), (535, 1410), (531, 1100)], [(529, 820), (586, 1080), (609, 1405), (655, 1400), (602, 1060), (542, 820)]):
            fill(sp([q[0] + ('c',)] + q[1:]), WS, .85)
        fill(sp([(440, 790), (498, 880), (557, 790)]), WD, .9)
        for q in ([(478, 860), (446, 1120), (432, 1408)], [(519, 860), (551, 1120), (565, 1408)]):
            ink(q, WL, 2.4, .5, .1, .55)
        for y, k in ((-16, 5),):
            ink([(x, v + y) for x, v, *_ in [(320, 1392)] + hem[1:-1] + [(677, 1392)]], GD, k, 0, 0)
        for x, y, r in ((498, 1342, 34), (351, 1330, 27), (646, 1330, 27)):
            printed(x, y, r, OR, GD)
        for x, y, h, a in ((424, 1384, 82, -10), (573, 1384, 82, 10), (462, 1386, 44, -6), (535, 1386, 44, 6), (386, 1380, 42, -4), (611, 1380, 42, 4)):
            sprig(x, y, h, OR, a)
    ruffle([(336, 1392), (420, 1408), (498, 1414), (577, 1408), (661, 1392)], [(330, 1440), (420, 1450), (498, 1455), (577, 1450), (667, 1440)], 10, 11, W, WS, WL)


SIDE = [(430, 758, 'c'), (402, 780), (370, 830), (320, 915), (262, 1015), (205, 1130), (160, 1255), (124, 1381, 'c')]


def navy_side():
    hem = [(124, 1381, 'c'), (170, 1406), (240, 1424), (300, 1420), (356, 1404, 'c')]
    with shape(SIDE + hem[1:] + [(400, 1100), (470, 780, 'c')], NV, NVL, 3):
        for q in ([(400, 790), (270, 1060), (176, 1420), (212, 1420), (296, 1070)], [(430, 790), (330, 1080), (268, 1430), (296, 1430), (356, 1090)]):
            fill(sp([q[0] + ('c',)] + q[1:]), NVS)
        ink([(300, 1050), (232, 1230), (196, 1400)], NVH, 9, .5, .4, .7)
        ink([(366, 1090), (330, 1250), (312, 1410)], NVH, 8, .5, .4, .7)
        for y, k in ((-14, 5.5), (-28, 2.8)):
            ink([(x, v + y) for x, v, *_ in hem], GD, k, 0, 0)
        printed(236, 1316, 45, OR, GD, 11)


def cascade(outer, edge, col, sh, hi, line, folds, trim, more=None):
    """段に折れて垂れる布。edge は裾の角を下から上へ並べた折れ線で、奇数番目から次へが、裏へ折れた所になる。"""
    with shape(outer + edge[1:], col, line, 2.8):
        top = outer[0]
        for i, (sx, sy) in enumerate(folds):
            a, b = edge[2 * i + 1], edge[2 * i + 2]
            fill(sp([(sx, sy, 'c'), ((sx + a[0]) / 2 - 6, (sy + a[1]) / 2 + 8), (a[0], a[1], 'c'), (b[0], b[1], 'c'), ((sx + b[0]) / 2 - 3, (sy + b[1]) / 2)]), sh)
            ink([(b[0], b[1]), ((sx + b[0]) / 2 - 3, (sy + b[1]) / 2), (sx, sy)], line, 2.4, .05, .7)
        ink([(top[0] - 14, top[1] + 40), ((outer[-2][0] + top[0]) / 2 + 16, (outer[-2][1] + top[1]) / 2), (outer[-1][0] + 34, outer[-1][1] - 50)], hi, 12, .5, .5, .7)
        for i in range(0, len(edge) - 1, 2):
            trim(edge[i], edge[i + 1], .1 if i == 0 else 0)
        if more:
            more()


def along(depth, w, col):
    def f(a, b, ext):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy)
        n = (dy / l * depth, -dx / l * depth)
        ink([(a[0] + n[0] - dx * ext, a[1] + n[1] - dy * ext), ((a[0] + b[0]) / 2 + n[0], (a[1] + b[1]) / 2 + n[1] + 3), (b[0] + n[0] + dx * .1, b[1] + n[1] + dy * .1)], col, w, 0, 0)
    return f


def pinched():
    """お辞儀で、つまんだ所から出るひだ。画面左の布だけに描く。"""
    folds = c.now['look'].get('folds')
    if folds and placed(430, 758)[0] < CX:
        keep, warp[0] = warp[0], None
        folds()
        warp[0] = keep


def drape():
    cascade([(440, 772, 'c'), (396, 890), (346, 1050), (312, 1180), (296, 1282, 'c')],
            [(296, 1282, 'c'), (374, 1192, 'c'), (364, 1112, 'c'), (428, 1040, 'c'), (420, 962, 'c'), (474, 892, 'c'), (480, 790, 'c')],
            OR, ORS, ORH, ORL, [(438, 850), (462, 810)], along(5, 9, GD))
    sprig(328, 1200, 74, '#FFD27A', 16, 4.5)
    cascade([(430, 758, 'c'), (401, 780), (368, 830), (317, 915), (258, 1015), (200, 1130), (164, 1226, 'c')],
            [(164, 1226, 'c'), (262, 1180, 'c'), (250, 1108, 'c'), (338, 1062, 'c'), (328, 984, 'c'), (404, 930, 'c'), (456, 788, 'c')],
            W, WS, WS, WL, [(392, 860), (430, 800)], along(15, 5, GD), pinched)


@tailored
def drapes():
    both(drape)
    # 布が引かれても、リボンの形は崩さず、位置だけを合わせる
    x, y = placed(420, 936)
    keep, warp[0], pose[0] = (warp[0], pose[0]), None, None
    hip_bow(x, y)
    warp[0], pose[0] = keep


def hip_bow(x, y):
    """白い布を腰でつまんで留めた、リボンとガーベラと房。左右をそろえず、反対側は鎖の房と釣り合わせる。"""
    for q in ([(x - 4, y), (x - 34, y + 46), (x - 58, y + 84, 'c'), (x - 36, y + 88), (x - 22, y + 104, 'c'), (x - 2, y + 56), (x + 8, y)],
              [(x - 4, y), (x + 10, y + 50), (x + 22, y + 100, 'c'), (x + 36, y + 82), (x + 56, y + 76, 'c'), (x + 34, y + 40), (x + 8, y)]):
        with shape(q, NV, NVL, 2.8):
            fill(sp([(x - 26, y), (x - 14, y + 46), (x, y + 56), (x + 18, y + 44), (x + 30, y)]), NVS)
            a, b, d = q[2], q[3], q[4]
            ink([(u, v - 11) for u, v, *_ in ((a[0] - 6, a[1]), b, (d[0] + 6, d[1]))], GD, 4, 0, 0)
    for m in (0, 1):
        q = (lambda p: p) if not m else (lambda p: mir(p, x + 1))
        with shape(q([(x, y - 6), (x - 26, y - 22), (x - 52, y - 22, 'c'), (x - 47, y), (x - 54, y + 26, 'c'), (x - 28, y + 20), (x, y + 8)]), NV, NVL, 2.8):
            fill(sp(q([(x + 4, y - 8), (x - 24, y + 2), (x - 40, y + 34), (x + 4, y + 30)])), NVS)
            ink(q([(x - 14, y - 6), (x - 29, y - 12), (x - 43, y - 12)]), NVH, 5, .3, .5)
    tassel(x, y + 24, .82)
    bloom(x, y, 34)


# ---------------------------------------------------------------- 胴
@tailored
def blouse():
    """白いブラウスと、黒紫のコルセット。"""
    B = [(462, 502, 'c'), (460, 516), (430, 526), (404, 541), (396, 580), (402, 650), (414, 700, 'c')]
    with shape(B + mir(B, CX)[::-1], W, WL, 2.8):
        for m in (0, 1):
            q = (lambda p: p) if not m else (lambda p: mir(p, CX))
            fill(sp(q([(390, 560), (420, 600), (426, 650), (446, 700), (390, 710)])), WS)
            fill(sp(q([(436, 672), (462, 684), (492, 680), (492, 700), (430, 700)])), WS)
            ink(q([(452, 690), (448, 660), (452, 634)]), WL, 2.2, .1, .7)
        fill(sp([(462, 500), (536, 500), (538, 522), (498, 532), (460, 522)]), WS)
    for m in (0, 1):  # 前立てのフリル
        q = (lambda p: p) if not m else (lambda p: mir(p, CX))
        ruffle(q([(492, 560), (491, 620), (492, 690)]), q([(478, 560), (474, 620), (478, 690)]), 7, 4, W, WS, WL, 1.8, m)
    fill(poly([(490, 560), (506, 560), (506, 692), (490, 692)]), W, 1, f'stroke="{WL}" stroke-width="1.8"')
    for y in (636, 658):
        stud(CX, y, 5)
    top = [(410, 690, 'c'), (432, 684), (466, 684), (CX, 698, 'c'), (530, 684), (564, 684), (586, 690, 'c')]
    with shape(top + [(575, 712), (567, 738)] + c.WAIST[::-1] + [(429, 738), (421, 712)], NV, NVL, 3.2):
        for m in (0, 1):
            q = (lambda p: p) if not m else (lambda p: mir(p, CX))
            fill(sp(q([(400, 680), (424, 700), (440, 735), (446, 800), (400, 800)])), NVS)
            ink(q([(456, 694), (460, 740), (468, 800)]), NVL, 2.6, 0, .1)
            ink(q([(463, 700), (466, 740), (473, 792)]), NVH, 4, .4, .4, .8)
        for z in (top, c.WAIST):
            for k, w, col in ((11, 0, GD), (6, 0, NV)):
                emit(f'<path d="{sp(z, False)}" fill="none" stroke="{col}" stroke-width="{2 * k}" stroke-linejoin="miter"/>')
        ink([(CX, 706), (CX, 818)], NVL, 2.4, 0, 0)
    for y in (724, 756):
        for x in (484, 512):
            stud(x, y, 6)


def stud(x, y, r):
    """金の丸ボタン。"""
    dot(x, y, r + 1.4, GOL)
    dot(x, y, r, GO)
    dot(x - r * .25, y - r * .3, r * .4, GOH)


@tailored
def chain():
    """腰に斜めに掛けた鎖と、輪に下げた房。"""
    p = resample(sample([(437, 776), (464, 793), (506, 803), (550, 794)]), 15)
    keep, warp[0], pose[0] = (warp[0], pose[0]), None, None
    for i, ((x, y), (x1, y1)) in enumerate(zip(p, p[1:])):
        a = math.degrees(math.atan2(y1 - y, x1 - x))
        for col, w in ((GOL, 6.4), (GO, 3.4)):
            emit(f'<ellipse cx="{(x + x1) / 2:.1f}" cy="{(y + y1) / 2:.1f}" rx="7.4" ry="{4.8 if i % 2 else 2.4}" fill="none" stroke="{col}" stroke-width="{w}" transform="rotate({a:.1f} {(x + x1) / 2:.1f} {(y + y1) / 2:.1f})"/>')
    x, y = p[-1]
    for col, w in ((GOL, 8.5), (GO, 5.5), (GOH, 1.6)):
        emit(f'<circle cx="{x + 4:.1f}" cy="{y + 14:.1f}" r="14" fill="none" stroke="{col}" stroke-width="{w}"/>')
    tassel(x + 5, y + 30)
    warp[0], pose[0] = keep


# ---------------------------------------------------------------- 袖、ケープ、襟元
def sleeve(out_, in_, cuff, end, creases):
    """手首で絞った長袖。cuff は手首の二点、end はフリルの先の二点。"""
    ruffle(cuff, end, 6, 6, FR, FRS, FRL, 2.2)
    with shape(out_ + [cuff[0] + ('c',), cuff[1] + ('c',)] + in_[::-1], W, WL, 2.8):
        n = len(in_)
        fill(sp([in_[0]] + in_[1:] + [cuff[1]] + [(x + (a - x) * .3, y + (b - y) * .3) for (x, y, *_), (a, b, *_) in zip(in_, (out_ + [out_[-1]] * n)[:n])][::-1]), WS)
        for z in creases:
            ink(z, WL, 2.2, .1, .7)
    for col, w in ((NVL, 11), (NV, 8), (GD, 2.4)):
        emit(f'<path d="{sp(cuff, False)}" fill="none" stroke="{col}" stroke-width="{w}"/>')


def sleeve_down():
    sleeve([(400, 543, 'c'), (374, 560), (350, 606), (337, 655), (330, 702), (318, 748), (301, 796), (284, 840), (280, 866)],
           [(414, 600, 'c'), (408, 660), (402, 712), (396, 752), (384, 800), (368, 850), (350, 882)],
           [(297, 878), (332, 893)], [(280, 902), (328, 922)],
           ([(304, 876), (300, 852), (308, 826)], [(316, 882), (320, 856), (332, 830)], [(328, 889), (340, 866), (352, 846)], [(392, 756), (376, 764), (362, 763)]))


def sleeve_up():
    sleeve([(596, 543, 'c'), (622, 560), (646, 606), (659, 655), (664, 700), (670, 726), (682, 744)],
           [(582, 600, 'c'), (588, 660), (592, 712), (592, 752), (602, 786), (628, 814), (664, 830)],
           [(692, 762), (685, 817)], [(713, 764), (703, 831)],
           ([(688, 776), (668, 770), (652, 758)], [(687, 792), (664, 794), (642, 786)], [(685, 808), (666, 814), (650, 811)], [(656, 736), (642, 746), (626, 746)]))


def sleeves():
    sleeve_down()
    sleeve_up()


def cuff_over():
    """曲げた腕の袖口。握った手を描いたあとに、腕の上の袖と同じ補正で、手首へかぶせ直す。"""
    keep, pose[0] = pose[0], c.now['worn']
    i = nid('c')
    defs.append(f'<clipPath id="{i}"><path d="M606 776H655L676 730H720V840H606Z"/></clipPath>')
    emit(f'<g clip-path="url(#{i})">')
    sleeve_up()
    emit('</g>')
    pose[0] = keep


def unposed(f):
    """見た目の座標で描く部品に付ける印。"""
    def g(*a):
        keep, pose[0] = pose[0], None
        f(*a)
        pose[0] = keep
    return g


def puffed(a, b, t0, t1, k, n=20):
    """腕の縁 a, b の t0 から t1 までを、中心から k(t) 倍に広げた二本の縁。"""
    A, B = resample(sample(a), 40), resample(sample(b), 40)
    P, Q = [], []
    for i in range(n + 1):
        t = t0 + (t1 - t0) * i / n
        (x, y), (u, v) = A[round(t * 40)], B[round(t * 40)]
        w = (1 + k(i / n)) / 2
        P.append((x * w + u * (1 - w), y * w + v * (1 - w)))
        Q.append((u * w + x * (1 - w), v * w + y * (1 - w)))
    return P, Q


class Sleeve:
    """腕を曲げた姿の長袖。surfaces.py が、腕を描いた所で呼ぶ。"""
    down = staticmethod(sleeve_down)
    up = staticmethod(sleeve_up)

    @staticmethod
    @unposed
    def upper(m, swing=0):
        """肩から肘まで。肘の側は、続く部品の下に隠れるので線を閉じない。"""
        t = c.turn(swing, 400, 566)
        q = lambda p: (lambda r: mir(r, CX) if m else r)([t(x, y) for x, y in p])
        a, b = q([(414, 536), (388, 546), (366, 580), (352, 640), (344, 700), (346, 716)]), q([(424, 590), (416, 640), (406, 690), (402, 716)])
        with strand([a[0] + ('c',)] + a[1:-1] + [a[-1] + ('c',), b[-1] + ('c',)] + b[-2::-1], (), W, WL, 2.8):
            c.tone(a, b, .68, 1.1, WS)
        for z in (a, b):
            ink(z, WL, 2.8, .05, 0)

    @staticmethod
    @unposed
    def elbow(x, y, m):
        q = lambda p: mir(p, CX) if m else p
        a = q([(593, 692), (595, 716), (x - 22, y - 14), (x - 4, y + 5)])
        with strand([a[0] + ('c',)] + a[1:] + q([(x + 4, y - 10), (651, 718), (651, 692, 'c')]), (), W, WL, 2.8):
            c.tone(a, q([(651, 692), (651, 716), (x + 4, y - 10)]), -.1, .4, WS)
        ink(a, WL, 2.8, 0, .1)

    @staticmethod
    @unposed
    def limb(a, b, end, at):
        """肘から手首まで。ふくらませて、手首の手前で絞る。"""
        P, Q = puffed(a, b, 0, at, lambda t: (1.1 if end else 1.02 + .08 * min(1, t * 3)) + .26 * math.sin(math.pi * min(1, t * 1.02)) ** .8 * (.5 + .5 * t))
        R0, R1 = puffed(a, b, at, at + .16, lambda t: 1.12 + .42 * t)
        ruffle([R0[0], R1[0]], [R0[-1], R1[-1]], 6, 4, FR, FRS, FRL, 2.2)
        mx, my = (P[0][0] + Q[0][0]) / 2, (P[0][1] + Q[0][1]) / 2
        tip = [(mx + (x - mx) * 1.12, my + (y - my) * 1.12) for x, y in end]
        line = Q[::-1] + tip + P if end else None
        with strand([Q[-1] + ('c',)] + Q[-2:0:-1] + ([Q[0]] + tip + [P[0]] if end else [Q[0] + ('c',), P[0] + ('c',)]) + P[1:-1] + [P[-1] + ('c',)], (), W, WL, 2.8):
            low = Q if sum(p[1] for p in Q) > sum(p[1] for p in P) else P
            c.tone(P, Q, *((.7, 1.1) if low is Q else (-.1, .3)), WS, u0=.03 if end else 0, u1=.95)
            # 絞った所から伸びるしわ
            for u, l in ((.25, .3), (.5, .42), (.75, .28)):
                ink(c.across(P, Q, u, 1 - l, 1)[::-1], WL, 2.2, .05, .7, raw=True)
        for z in (line,) if end else (P, Q):
            ink(z, WL, 2.8, 0, 0)
        for col, w in ((NVL, 11), (NV, 8), (GD, 2.4)):
            emit(f'<path d="{poly([R0[0], R1[0]], False)}" fill="none" stroke="{col}" stroke-width="{w}"/>')


@unposed
def dangling_boots(shapes):
    """宙に浮いて、つま先を下へ向けたブーツ。"""
    for o, _, _ in shapes:
        cx, by = sum(p[0] for p in o) / len(o), max(p[1] for p in o)
        with shape([o[0] + ('c',)] + o[1:-1] + [o[-1] + ('c',)], W, NVL, 3):
            fill(sp([(cx + 10, 1370), (cx + 16, by - 40), (cx + 4, by + 6), (cx + 50, by + 6), (cx + 50, 1370)]), WS)
            fill(sp([(cx - 50, 1370), (cx + 50, 1370), (cx + 50, 1404), (cx, 1414), (cx - 50, 1404)]), WD, .8)
            for y in (1408, 1424, 1440):
                for s, col in ((1, ORS), (-1, OR)):
                    ink([(cx - 11 * s, y), (cx + 11 * s, y + 13)], col, 4, .05, .05)
            ink([(cx - 22, by - 40), (cx, by - 52), (cx + 22, by - 40)], WL, 2.2, .2, .2)
            fill(sp([(cx - 34, by - 14), (cx - 16, by - 6), (cx, by - 4), (cx + 16, by - 6), (cx + 34, by - 14), (cx + 34, by + 12), (cx - 34, by + 12)]), '#5A3A32')


def cape_half():
    hem = [(322, 640, 'c'), (346, 660), (384, 664), (418, 650), (446, 622, 'c')]
    with shape([(466, 520, 'c'), (430, 525), (400, 538), (366, 560), (340, 596)] + hem + [(474, 574), (486, 536, 'c')], W, WL, 2.8):
        fill(sp([(480, 520), (450, 560), (430, 600), (420, 660), (450, 640), (490, 560)]), WS)
        fill(sp([(384, 545), (368, 590), (366, 664), (386, 668), (384, 600)]), WS, .8)
        ink([(410, 552), (398, 600), (398, 656)], WL, 2.2, .6, .1, .7)
        ink([(x + 2, y - 13) for x, y, *_ in [(300, 622)] + hem[1:]] + [(474, 562), (484, 530)], GD, 5, 0, 0)
        printed(349, 620, 17, OR, GD, 8)


@tailored
def cape():
    # 袖に落ちる影
    both(lambda: fill(sp([(350, 640), (354, 672), (384, 678), (424, 664), (420, 600), (350, 600)]), WD, .55))
    swing = c.now['look']['swing'][0]
    keep = warp[0]

    def lifted(x, y):
        """腕を開いた側（画面左）の、肩から先を持ち上げる。"""
        k = min(1, max(0, (440 - x) / 70)) if swing else 0
        return keep(*c.turn(swing * .8 * k, 410, 548)(x, y))
    warp[0] = lifted
    both(cape_half)
    warp[0] = keep


def collar():
    """立ち襟のフリルと、黒紫のリボン、ガーベラの留め花。"""
    ruffle([(463, 522), (500, 531), (539, 521)], [(462, 503), (501, 512), (541, 502)], 11, 5, W, WS, WL, 2)
    for m in (0, 1):
        q = (lambda p, m=m: p if not m else mir(p, 503))
        with shape(q([(500, 538), (484, 574), (464, 612, 'c'), (480, 617), (494, 632, 'c'), (503, 590), (506, 540)]), NV, NVL, 2.6):
            fill(sp(q([(500, 536), (497, 580), (490, 640), (512, 640), (512, 536)])), NVS)
            ink(q([(456, 598), (478, 604), (498, 620)]), GD, 4, 0, 0)
        with shape(q([(502, 534), (478, 526), (452, 528, 'c'), (456, 546), (452, 566, 'c'), (478, 558), (504, 546)]), NV, NVL, 2.6):
            fill(sp(q([(506, 530), (484, 540), (474, 566), (508, 566)])), NVS)
            ink(q([(496, 538), (478, 535), (462, 536)]), NVH, 4, .3, .5)
    bloom(503, 538, 29)


c.OUTFITS['gerbera'] = dict(feet=[boots], body=[petticoat, drapes, blouse, chain], gloves=[sleeves], arms=[cape, collar], fan=True, wrist=[cuff_over], hand=Skin, skirt=True,
                            roles={c.shoes: boots, c.underskirt: petticoat, c.overskirt: drapes}, sleeve=Sleeve, cloth=(WS, WL, WD), dangling=dangling_boots)
