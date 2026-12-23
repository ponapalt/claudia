"""着せ替え「軍服」。軍服の意匠とロリータ服を合わせた、いわゆる「軍ロリ」。黒い上着に、足元まで届く裾広がりのプリーツスカートとフリル、胸元の大きなジャボとリボン。肩に、深紅の裏地の外套を羽織る。髪飾りの「軍帽」も、ここで描く。

長いスカートと、体の後ろに広がる外套の裏地が、この服らしさの要。スカートは外套より細くして、両脇に裏地を見せる。
外套は、肩に掛かる所（arms）と、髪も体も含めた全部の後ろへ回る所（OUTFITS の back。シェルでは background のアニメーション）に分けて描く。
軍帽は小さく作り、かぶらずに頭へ傾けて乗せる。
実在の軍や組織の印は使わない。帽章と勲章は、公爵家の白薔薇にする。

お辞儀ではスカートではなく外套の端を持つので、OUTFITS の skirt は False にして、つまむ変形を掛けない。浮いた姿の広がりは、このファイルの airy で掛ける。
長いブーツは、素体の脚と同じ変形（LOOK の foot）で描く。長袖は gerbera.py の形を色替えして使い、手は白い手袋にする。

import すると claudia.py の OUTFITS に military が、HATS に peaked が加わる。

python surfaces.py --outfit military --hat peaked [番号...]
"""
import math
from pen import *
import claudia as c
import gerbera as g
from claudia import CX, GO, GOH, GOL, Glove, tailored
from gerbera import placed
from santa import recolored, unwarped

BK, BKS, BKH, BKL = '#34303B', '#221F28', '#625B6E', '#0F0D13'  # 黒
RD, RDS, RDH, RDL = '#A81D34', '#761127', '#CF4A5A', '#3B0813'  # 深紅
LEAF = '#5E8A52'
WH, WHS, WHL = '#FFFDF9', '#DED8E2', '#7C7488'  # フリルの白

SLEEVE = dict(W=BK, WS=BKS, WD=BKS, WL=BKL, NVL=GOL, NV=RD, GD=GO, FR=WH, FRS=WHS, FRL=WHL)


def dressed(f_):
    """gerbera.py の部品を、この衣装の色で描く。"""
    def h(*a, **k):
        with recolored(**SLEEVE):
            f_(*a, **k)
    return h


sleeves = dressed(g.sleeves)
cuff_over = dressed(g.cuff_over)


def gloves():
    c.arm_down(Glove)
    c.arm_up(Glove)


class Sleeve:
    """腕を曲げた姿の長袖。"""
    down, up, elbow, limb = (staticmethod(dressed(getattr(g.Sleeve, k))) for k in ('down', 'up', 'elbow', 'limb'))

    @staticmethod
    @g.unposed
    def upper(m, swing=0):
        # 二の腕と前腕の継ぎ目に透けが出ないように、下に布の色を敷く
        t = c.turn(swing, 400, 566)
        seam = [t(352, 716), t(396, 716)]
        ink(mir(seam, CX) if m else seam, BKS, 14, 0, 0)
        dressed(g.Sleeve.upper)(m, swing)


# ---------------------------------------------------------------- 印
def white_rose(x, y, r):
    """帽章と勲章の白薔薇。葉を二枚添える。"""
    for a in (150, 30):
        leaf(x, y, a, r * 1.75, r * 1.0, LEAF, '#25402A', 1.8)
    circ = lambda u, v, q, col, line='#8A6A5C': emit(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="{q:.1f}" fill="{col}" stroke="{line}" stroke-width="1.6"/>')
    for i in range(5):
        t = math.radians(72 * i - 90)
        circ(x + r * .52 * math.cos(t), y + r * .52 * math.sin(t), r * .5, '#FFF8F1')
    circ(x, y, r * .46, '#F3DDD2')
    ink([(x + r * .05 * (1 + i) * math.cos(i * .9), y + r * .05 * (1 + i) * math.sin(i * .9)) for i in range(8)], '#A97868', 2.2, .2, .3)


def medal(x, y, r):
    """八方へ光の伸びる勲章。"""
    p = []
    for i in range(32):
        q = r * (1 if i % 4 == 0 else .82 if i % 2 == 0 else .66)
        t = math.pi * i / 16
        p.append((x + q * math.cos(t), y + q * math.sin(t)))
    fill(poly(p), GO, 1, f'stroke="{GOL}" stroke-width="2.4" stroke-linejoin="round"')
    emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .5:.1f}" fill="{RD}" stroke="{GOL}" stroke-width="2"/>')
    white_rose(x, y, r * .3)


def braid(p, w=13):
    """金の飾り紐。縁に濃い線、中に照り。"""
    ink(p, GOL, w + 5, 0, 0)
    ink(p, GO, w, 0, 0)
    ink([(x - 1, y - 1) for x, y in p], GOH, w * .28, .05, .05)


# ---------------------------------------------------------------- 外套（体の後ろ）
def swept(x, y):
    """外套の動き。浮いた姿ではふわりと広がり、お辞儀では、画面左の端が手に引かれる。"""
    k = c.now['look']
    t = min(1, max(0, (y - 620) / 520))
    if '-' in k['stage']:
        return CX + (x - CX) * (1 + .16 * t), y - 70 * t * (.8 + .2 * min(1, abs(x - CX) / 260))
    if k.get('folds'):
        pull = 52 if '20' in k['stage'] else 18
        return x - pull * math.exp(-((y - 900) / 230) ** 2) * min(1, max(0, (420 - x) / 120)) - pull * .5 * t * min(1, max(0, (420 - x) / 200)), y
    return x, y


def coat_back():
    """肩から膝の上まで落ちる外套。長いスカートの裾は隠さない。内側の深紅と、両脇で前へ返った黒い表が見える。"""
    keep, warp[0] = warp[0], swept
    coat()
    warp[0] = keep


def coat():
    out_ = [(372, 552, 'c'), (322, 582), (286, 660), (252, 780), (210, 930), (172, 1050), (146, 1128, 'c')]
    hem = [(146, 1128, 'c'), (226, 1150), (350, 1164), (CX, 1168)]
    q2 = (lambda p: p, lambda p: mir(p, CX))
    # 内側の深紅。裾には、裏から回った表の黒が細く見える
    with shape(out_ + hem[1:] + mir(hem, CX)[-2:0:-1] + mir(out_, CX)[::-1], grad([(0, RDS), (.35, RD), (1, RD)]), RDL, 3.2):
        for q in q2:
            fill(sp(q([(400, 760, 'c'), (330, 940), (284, 1180), (316, 1180), (366, 960)])), RDS, .85)
            ink(q([(312, 900), (286, 1010), (262, 1110)]), RDH, 9, .5, .4, .6)
        ink([(x, y - 4) for x, y, *_ in hem + mir(hem, CX)[-2::-1]], BK, 13, 0, 0)
    # 前へ回り込んだ表の黒。先は尖って、裏地の裾より下へ垂れる
    tip = (206, 1196, 'c')
    edge = [(400, 556, 'c'), (364, 640), (328, 780), (284, 930), (244, 1064), tip]
    for q in q2:
        with shape(q(out_ + edge[::-1]), BK, BKL, 3.2):
            fill(sp(q([(330, 600), (290, 780), (240, 960), (188, 1120), (176, 1210), (206, 1210), (222, 1110), (270, 960), (318, 780)])), BKS, .85)
            ink(q([(276, 760), (238, 900), (206, 1010), (180, 1090)]), BKH, 9, .5, .5, .6)
        d = sp(q([out_[-1]] + edge[::-1]), False)
        for col, w in ((GOL, 12), (GO, 7.5)):
            emit(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="miter"/>')


@tailored
def coat_shoulders():
    """肩に掛かる外套。"""
    swing = c.now['look']['swing'][0]
    keep = warp[0]

    def lifted(x, y):
        """腕を開いた側（画面左）の、肩から先を持ち上げる。"""
        k = min(1, max(0, (440 - x) / 70)) if swing else 0
        return keep(*c.turn(swing * .8 * k, 410, 548)(x, y))
    warp[0] = lifted
    g.both(coat_shoulder)
    g.both(epaulette)
    warp[0] = keep


def coat_shoulder():
    with shape([(458, 516, 'c'), (424, 526), (386, 538), (350, 556), (322, 590), (304, 640), (296, 690, 'c'), (332, 706), (366, 700, 'c'), (374, 650), (396, 606), (428, 584), (452, 580, 'c')], BK, BKL, 3):
        fill(sp([(458, 540), (416, 566), (384, 600), (362, 660), (360, 720), (390, 720), (400, 640), (460, 590)]), BKS, .9)
    braid([(366, 700), (374, 650), (396, 606), (428, 584), (452, 580)], 6)


# ---------------------------------------------------------------- ブーツとスカート
def boots():
    """膝下までの長いブーツ。素体の脚に合わせて曲がる。"""
    keep, warp[0] = warp[0], c.now['look']['foot']
    for m in (0, 1):
        q = (lambda p: p) if not m else (lambda p: mir(p, 500))
        leg = [(394, 1280, 'c'), (393, 1325), (408, 1392), (424, 1440), (424, 1466), (421, 1490), (430, 1507), (461, 1514), (492, 1508), (500, 1488), (496, 1462), (491, 1438), (490, 1392), (496, 1325), (498, 1280, 'c')]
        with shape(q(leg), '#322D38', '#0C0A0F', 3):
            fill(sp(q([(478, 1270), (474, 1380), (478, 1440), (478, 1500), (510, 1520), (510, 1270)])), '#1E1A23')
            fill(poly(q([(380, 1270), (510, 1270), (510, 1346), (380, 1346)])), '#17141B', .7)
            ink(q([(420, 1360), (430, 1410), (438, 1444)]), '#6F687E', 6, .4, .5, .8)
            ink(q([(434, 1482), (450, 1476), (466, 1478)]), '#6F687E', 5, .3, .5, .8)
            fill(sp(q([(410, 1500), (440, 1506), (461, 1507), (490, 1503), (510, 1494), (510, 1530), (410, 1530)])), '#5A3A32')
            for d, w, col in ((0, 9, GOL), (0, 5.5, GO)):
                ink(q([(418, 1452), (458, 1460), (500, 1450)]), col, w, 0, 0)
    warp[0] = keep


def airy(part):
    """体の幅に合わせるほかに、浮いた姿では裾をふわりと広げて持ち上げる。"""
    @tailored
    def g_():
        if '-' in c.now['look']['stage']:
            keep = warp[0]

            def lifted(x, y):
                x, y = keep(x, y)
                t = max(0, y - 800) / 600
                return CX + (x - CX) * (1 + .1 * t), y - 52 * t
            warp[0] = lifted
        part()
    return g_


SIDE = [(426, 766, 'c'), (396, 800), (364, 860), (336, 950), (307, 1060), (280, 1180), (256, 1290), (238, 1386, 'c')]
HEM = [(238, 1386, 'c'), (320, 1407), (408, 1418), (CX, 1421)]


@airy
def petticoat():
    """裾から覗く、白と深紅の二段のフリル。"""
    b = lambda d, o: (lambda h: h + mir(h, CX)[-2::-1])([(238 - o, 1386 + d), (320 - o * .6, 1407 + d), (408, 1418 + d), (CX, 1421 + d)])
    ruffle(b(6, 0), b(58, 8), 20, 9, WH, WHS, WHL)
    ruffle(b(-12, 0), b(27, 5), 24, 7, RD, RDS, RDL, seed=1)


@airy
def skirt():
    """足元まで届く、裾広がりのプリーツスカート。ひだの奥から深紅を覗かせ、前に二列の釦を並べる。"""
    q2 = (lambda p: p, lambda p: mir(p, CX))
    with shape(SIDE + HEM[1:] + mir(HEM, CX)[-2:0:-1] + mir(SIDE, CX)[::-1], BK, BKL, 3.2):
        for q in q2:
            # ひだの影
            for z in ([(424, 790), (366, 960), (292, 1240), (252, 1440), (292, 1440), (330, 1240), (392, 960)], [(440, 790), (412, 1000), (376, 1240), (356, 1440), (384, 1440), (402, 1240), (430, 1000)]):
                fill(sp(q([z[0] + ('c',)] + z[1:])), BKS, .9)
            ink(q([(392, 930), (352, 1110), (322, 1290)]), BKH, 11, .5, .5, .55)
            ink(q([(474, 900), (464, 1090), (456, 1290)]), BKH, 9, .5, .5, .5)
            # ひだの奥の深紅
            for top, a, b_ in (((436, 1000), 372, 412), ((352, 1090), 268, 300)):
                with shape(q([top + ('c',), ((top[0] + a) / 2 - 2, 1220), (a, 1440, 'c'), (b_, 1440, 'c'), ((top[0] + b_) / 2 + 3, 1220)]), RD, RDL, 2.4):
                    fill(sp(q([top + ('c',), ((top[0] + a) / 2 - 2, 1220), (a - 4, 1440, 'c'), (a + 15, 1440, 'c')])), RDS, .9)
        # 裾の金の線。深紅の所は通さない
        for d, w in ((-16, 8), (-33, 3.5)):
            for z in ([(408, 1418), (452, 1420), (CX, 1421), (544, 1420), (588, 1418)], [(302, 1403), (334, 1410), (370, 1415)], [(626, 1415), (662, 1410), (694, 1403)], [(238, 1386), (254, 1391), (269, 1395)], [(727, 1395), (742, 1391), (758, 1386)]):
                z = [(x, y + d) for x, y in z]
                ink(z, GOL, w + 4, 0, 0)
                ink(z, GO, w, 0, 0)
    # 前の一枚の縁
    for q in q2:
        braid(q([(452, 800), (445, 900), (436, 1000), (424, 1220), (411, 1416)]), 6)
    for i, y in enumerate((900, 962, 1024, 1086, 1148)):
        for m in (-1, 1):
            unwarped(CX + m * (22 + i * 2.5), y, lambda u, v: g.stud(u, v, 8.5))


@airy
def peplum():
    """上着の裾。両脇で二つに尖って垂れる。"""
    side = [(426, 766, 'c'), (394, 802), (358, 866), (330, 960, 'c')]
    front = [(330, 960, 'c'), (352, 1016, 'c'), (396, 930, 'c'), (422, 966, 'c'), (452, 880), (482, 792, 'c')]
    for q in (lambda p: p, lambda p: mir(p, CX)):
        with shape(q(side + front[1:]), BK, BKL, 3):
            fill(sp(q([(436, 780, 'c'), (404, 850), (384, 960, 'c'), (420, 990, 'c'), (420, 880), (450, 790, 'c')])), BKS, .9)
            ink(q([(408, 820), (378, 880), (358, 950)]), BKH, 9, .5, .5, .6)
        z = [p[:2] for p in front]
        for col, w in ((GOL, 11), (GO, 7)):
            emit(f'<path d="{sp(q(front), False)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="miter"/>')
        emit(f'<path d="{sp(q([(338, 944, "c"), (355, 988, "c"), (396, 908, "c"), (419, 938, "c"), (440, 876), (466, 796, "c")]), False)}" fill="none" stroke="{RD}" stroke-width="5" stroke-linejoin="miter"/>')


# ---------------------------------------------------------------- 胴
@tailored
def bodice():
    B = [(462, 506, 'c'), (430, 526), (404, 541), (396, 580), (402, 650), (414, 700), (429, 745), (426, 790, 'c')]
    with shape(B + [(CX, 800)] + mir(B, CX)[::-1], BK, BKL, 2.8):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(390, 560), (418, 600), (426, 680), (440, 740), (440, 830), (390, 830)])), BKS, .95)
        ink([(CX, 540), (CX, 760)], BKL, 3, 0, 0)
    # 肋骨飾り。上ほど長い
    for i, y in enumerate((662, 690, 718)):
        w = 62 - i * 6
        braid([(CX - w, y - 9), (CX - w * .45, y + 1), (CX, y + 3), (CX + w * .45, y + 1), (CX + w, y - 9)], 6.5)
        for m in (-1, 1):
            unwarped(CX + m * w, y - 9, lambda u, v: g.stud(u, v, 8))
            unwarped(CX + m * 20, y + 2, lambda u, v: g.stud(u, v, 6.5))
    # 深紅の腰帯と、金のバックル
    belt = [(422, 744, 'c'), (460, 752), (CX, 754), (536, 752), (574, 744, 'c')]
    with shape(belt + [(x, y + 40) + tuple(k) for x, y, *k in belt][::-1], RD, RDL, 2.8):
        fill(sp([(416, 772), (CX, 782), (580, 772), (580, 810), (CX, 820), (416, 810)]), RDS)
        for d in (6, 35):
            ink([(422, 744 + d), (460, 752 + d), (CX, 754 + d), (536, 752 + d), (574, 744 + d)], GO, 5.5, 0, 0)
    unwarped(CX, 775, buckle)


def buckle(x, y):
    emit(f'<rect x="{x - 27:.1f}" y="{y - 22:.1f}" width="54" height="44" rx="7" fill="{BK}" stroke="{GOL}" stroke-width="10"/>')
    emit(f'<rect x="{x - 27:.1f}" y="{y - 22:.1f}" width="54" height="44" rx="7" fill="none" stroke="{GO}" stroke-width="6.5"/>')
    white_rose(x, y - 1, 12.5)


def epaulette():
    """金の肩章と、房。"""
    x, y = 374, 560
    for i in range(9):
        t = -1 + i / 4
        a = (x - 6 + t * 38, y + 14 - abs(t) * 5)
        z = [a, (a[0] - 5 + t * 3, a[1] + 20), (a[0] - 7 + t * 6, a[1] + 43 - abs(t) * 4)]
        ink(z, GOL, 12, 0, .05)
        ink(z, GO, 7.5, 0, .05)
    with shape([(424, 530, 'c'), (396, 531), (356, 540), (331, 560), (332, 580), (360, 588), (396, 580), (420, 562), (430, 546)], GO, GOL, 3):
        fill(sp([(336, 572), (370, 578), (410, 560), (440, 540), (440, 600), (330, 600)]), '#C98F3C', .7)
        ink([(350, 556), (376, 545), (406, 540)], GOH, 6, .3, .4)
    with shape([(412, 541), (388, 545), (362, 558), (368, 568), (394, 561), (416, 550)], RD, GOL, 2.2):
        pass


@tailored
def chain():
    """外套を留める、胸の前の鎖。勲章も、ここに付ける。"""
    unwarped(562, 650, medal, 25)
    for sag in (30, 52):
        q = resample(sample([(430, 584), (464, 584 + sag * .75), (CX, 584 + sag), (533, 584 + sag * .75), (567, 584)]), 24)
        for i, ((x, y), (u, v)) in enumerate(zip(q, q[1:])):
            for col, w in ((GOL, 9), (GO, 5.5 if i % 2 else 3.5)):
                ink([(x, y), (u, v)], col, w, 0, 0)
    for x in (430, 567):
        unwarped(x, 582, lambda u, v: (g.stud(u, v, 12), white_rose(u, v, 7.5)))


def collar():
    """深紅の襟章の立ち襟と、フリルを重ねたジャボ。喉元に深紅のリボンを結ぶ。"""
    unwarped(501, 545, jabot)
    warp[0] = c.fit
    with shape([(460, 495, 'c'), (501, 509), (542, 495, 'c'), (548, 532, 'c'), (501, 550), (454, 532, 'c')], BK, BKL, 2.8):
        for m in (0, 1):
            q = (lambda p: p) if not m else (lambda p: mir(p, 501))
            fill(sp(q([(450, 490, 'c'), (482, 500, 'c'), (478, 548, 'c'), (446, 540, 'c')])), RD, 1, f'stroke="{GO}" stroke-width="3.4"')
        ink([(456, 498), (501, 512), (546, 498)], GO, 5.5, 0, 0)
    warp[0] = None
    unwarped(501, 545, lambda x, y: (ribbon(x, y, 1), c.gem(x, y + 1, 11, 13)))


def jabot(x, y):
    for w, h, n in ((42, 104, 6), (35, 74, 6), (26, 44, 5)):
        b = [(x - w, y + h - 10), (x, y + h), (x + w, y + h - 10)]
        ruffle([(x - 12, y), (x, y + 2), (x + 12, y)], b, n, 6, WH, WHS, WHL, 2.2, n)
        ink([(u, v - 7) for u, v in b], RD, 3.2, .05, .05)


def ribbon(x, y, k, tails=True):
    """深紅のリボン。k は大きさ。"""
    p = lambda z, m: [(x + m * u * k, y + v * k) + tuple(r) for u, v, *r in z]
    for m in (-1, 1):
        if tails:
            with shape(p([(2, 4, 'c'), (18, 24), (26, 52, 'c'), (36, 40, 'c'), (47, 44, 'c'), (34, 16), (10, 0, 'c')], m), RD, RDL, 2.4):
                ink(p([(10, 8), (24, 26), (32, 46)], m), RDS, 7 * k, .3, .1)
        with shape(p([(0, -5, 'c'), (20, -19), (42, -22), (49, -8), (45, 10), (24, 12), (0, 6, 'c')], m), RD, RDL, 2.6):
            fill(sp(p([(0, 0), (22, 1), (46, 6), (40, 18), (0, 14)], m)), RDS, .9)
            ink(p([(17, -11), (30, -15), (39, -13)], m), RDH, 4.5 * k, .3, .4, .9)
            ink(p([(8, 0), (20, -3), (30, -3)], m), RDL, 2.4, .05, .8)


# ---------------------------------------------------------------- 軍帽
HAT_AT, HAT_TILT, HAT_SIZE = (462, 226), -12, .6  # つばの下端の位置、傾き、大きさ。頭に乗せるだけなので、頭の幅よりずっと小さい


def peaked():
    """小さな軍帽。白薔薇の髪飾りと反対の側に寄せ、傾けて乗せる。"""
    x, y = HAT_AT
    emit(f'<g transform="translate({x} {y}) rotate({HAT_TILT}) scale({HAT_SIZE}) translate(-500 -290)">')
    # 髪との境に覗く、白いフリル
    ruffle([(372, 236), (430, 258), (500, 264), (570, 258), (628, 236)], [(340, 268), (414, 304), (500, 314), (586, 304), (660, 268)], 13, 8, WH, WHS, WHL, 3)
    crown = [(376, 212, 'c'), (352, 186), (330, 154), (332, 122), (372, 98), (436, 84), (500, 79), (564, 84), (628, 98), (668, 122), (670, 154), (648, 186), (624, 212, 'c')]
    with shape(crown, BK, BKL, 4.6):
        fill(sp([(330, 152), (400, 172), (500, 178), (600, 172), (670, 152), (660, 230), (340, 230)]), BKS, .9)
        fill(sp([(590, 60), (640, 100), (640, 156), (620, 220), (700, 200), (690, 80)]), BKS, .8)
        ink([(362, 126), (408, 110), (466, 98)], BKH, 13, .4, .5, .85)
    for col, w in ((GOL, 13), (GO, 8)):
        ink([(333, 158), (400, 177), (500, 183), (600, 177), (667, 158)], col, w, .02, .02)
    # 深紅の鉢巻
    with shape([(368, 186, 'c'), (430, 203), (500, 207), (570, 203), (632, 186, 'c'), (636, 226, 'c'), (570, 242), (500, 246), (430, 242), (364, 226, 'c')], RD, RDL, 4):
        fill(sp([(560, 190), (640, 170), (650, 240), (570, 252)]), RDS, .8)
    # つば
    with shape([(364, 228, 'c'), (430, 239), (500, 242), (570, 239), (636, 228, 'c'), (648, 252), (624, 274), (570, 285), (500, 289), (430, 285), (376, 274), (352, 252)], '#1D1A23', '#08070A', 4.6):
        ink([(392, 262), (440, 271), (500, 274), (560, 271), (608, 262)], '#6F687E', 9, .4, .4, .85)
    # 金の顎紐
    for col, w in ((GOL, 18), (GO, 12)):
        ink([(364, 226), (430, 239), (500, 243), (570, 239), (636, 226)], col, w, 0, 0)
    q = resample(sample([(364, 226), (430, 239), (500, 243), (570, 239), (636, 226)]), 16)
    for (x, y), (u, v) in zip(q, q[1:]):
        ink([(x + 1, y + 5), (u - 1, v - 5)], GOL, 3.4, 0, 0)
    g.stud(368, 227, 13)
    # 白薔薇の帽章と、脇のリボン
    white_rose(500, 160, 42)
    ribbon(630, 218, 1.15)
    g.stud(630, 218, 12)
    emit('</g>')


c.HATS['peaked'] = peaked
c.OUTFITS['military'] = dict(feet=[boots], body=[petticoat, skirt, peplum, bodice], gloves=[gloves, sleeves], arms=[coat_shoulders, chain, collar], fan=True, wrist=[cuff_over], hand=Glove, skirt=False,
                             sleeve=Sleeve, back=[coat_back])
