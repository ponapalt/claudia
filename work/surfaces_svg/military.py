"""着せ替え「軍服」。黒い詰襟の上着に、腰から裾へわずかに広がる長いスカート、金の肋骨飾り。肩に、深紅の裏地の外套を羽織る。髪飾りの「軍帽」も、ここで描く。

見せ場は、体の後ろに広がる外套の裏地。服の側は黒でまとめ、襞やフリルは付けない。
外套は、肩に掛かる所（arms）と、髪も体も含めた全部の後ろへ回る所（OUTFITS の back。シェルでは background のアニメーション）に分けて描く。
実在の軍や組織の印は使わない。帽章と勲章は、公爵家の白薔薇にする。

スカートは細いので、OUTFITS の skirt は False にして、つまむ変形も浮いて広がる変形も掛けない。お辞儀では、外套の端を持つ。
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

SLEEVE = dict(W=BK, WS=BKS, WD=BKS, WL=BKL, NVL=GOL, NV=RD, GD=GO, FR=RD, FRS=RDS, FRL=RDL)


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
    t = min(1, max(0, (y - 620) / 760))
    if '-' in k['stage']:
        return CX + (x - CX) * (1 + .16 * t), y - 70 * t * min(1, abs(x - CX) / 260)
    if k.get('folds'):
        pull = 52 if '20' in k['stage'] else 18
        return x - pull * math.exp(-((y - 900) / 230) ** 2) * min(1, max(0, (420 - x) / 120)) - pull * .5 * t * min(1, max(0, (420 - x) / 200)), y
    return x, y


def coat_back():
    """肩から足首の上まで落ちる外套。内側の深紅と、両脇で前へ返った黒い表が見える。"""
    keep, warp[0] = warp[0], swept
    coat()
    warp[0] = keep


def coat():
    out_ = [(372, 552, 'c'), (322, 582), (290, 660), (262, 780), (232, 930), (200, 1100), (174, 1270), (164, 1384, 'c')]
    hem = [(164, 1384, 'c'), (250, 1412), (370, 1428), (CX, 1432)]
    lining = out_ + hem[1:] + mir(hem, CX)[-2:0:-1] + mir(out_, CX)[::-1]
    with shape(lining, grad([(0, RDS), (.35, RD), (1, RD)]), RDL, 3.2):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            for z in ([(420, 760), (356, 1000), (300, 1440), (346, 1440), (384, 1010)], [(450, 760), (424, 1080), (398, 1440), (436, 1440), (446, 1080)]):
                fill(sp(q([z[0] + ('c',)] + z[1:])), RDS, .85)
            ink(q([(352, 900), (312, 1130), (284, 1350)]), RDH, 10, .5, .4, .6)
            # 前へ返った表の黒
            edge = [(400, 556, 'c'), (366, 640), (340, 780), (312, 930), (284, 1100), (262, 1270), (256, 1416, 'c')]
            with shape(q(out_ + [(212, 1402)] + edge[::-1]), BK, BKL, 3.2):
                fill(sp(q([(330, 600), (300, 780), (262, 960), (228, 1150), (206, 1420), (236, 1420), (262, 1150), (296, 960), (330, 780)])), BKS, .85)
                ink(q([(284, 760), (252, 930), (218, 1120), (196, 1290)]), BKH, 9, .5, .5, .6)
            braid(q([p[:2] for p in edge]), 8)
        braid([(164, 1366), (250, 1394), (370, 1410), (CX, 1414), (627, 1410), (747, 1394), (833, 1366)], 8)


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


SIDE = [(426, 766, 'c'), (400, 808), (376, 866), (360, 950), (349, 1050), (338, 1150), (327, 1250), (317, 1342, 'c')]


@tailored
def skirt():
    """腰幅から裾へ、わずかに広がる長いスカート。前の重なりに金の縁と飾り釦を並べ、裾の切れ込みから深紅の裏地が覗く。"""
    hem = [(317, 1342, 'c'), (400, 1357), (CX, 1361)]
    with shape(SIDE + hem[1:] + mir(hem, CX)[1:-1] + mir(SIDE, CX)[::-1], BK, BKL, 3.2):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(340, 800), (386, 860), (374, 1040), (358, 1230), (348, 1380), (290, 1380)])), BKS, .95)
        ink([(462, 900), (452, 1070), (444, 1260)], BKH, 11, .5, .5, .55)
        ink([(424, 880), (404, 1030), (390, 1200)], BKH, 7, .5, .5, .5)
        for d, w in ((-15, 9), (-31, 4)):
            p = [(317, 1342 + d), (400, 1357 + d), (CX, 1361 + d), (597, 1357 + d), (680, 1342 + d)]
            ink(p, GOL, w + 4, 0, 0)
            ink(p, GO, w, 0, 0)
        # 切れ込み
        with shape([(552, 1130, 'c'), (560, 1230), (558, 1375, 'c'), (634, 1375, 'c'), (604, 1240)], RD, RDL, 2.6):
            fill(sp([(552, 1130, 'c'), (582, 1240), (600, 1375, 'c'), (640, 1375, 'c'), (606, 1240)]), RDS, .85)
        braid([(560, 800), (556, 960), (552, 1130), (560, 1230), (558, 1358)], 7)
        ink([(552, 1130), (604, 1240), (631, 1354)], GO, 5, 0, 0)
    for y in (872, 926, 980, 1034, 1088):
        unwarped(532, y, lambda u, v: g.stud(u, v, 7.5))


@tailored
def peplum():
    """上着の短い裾。"""
    side = [(426, 766, 'c'), (400, 804), (378, 854), (370, 884, 'c')]
    front = [(370, 884, 'c'), (420, 902), (462, 896), (490, 852), (CX, 806, 'c')]
    with shape(side + front[1:] + mir(front, CX)[-2:0:-1] + mir(side, CX)[::-1], BK, BKL, 3):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(424, 780), (404, 850), (400, 920), (360, 910), (370, 840)])), BKS, .9)
            fill(sp(q([(462, 790), (452, 850), (446, 910), (470, 900), (486, 840), (484, 800)])), BKS, .7)
        ink([(424, 850), (420, 880)], BKH, 7, .4, .4, .5)
    for q in (lambda p: p, lambda p: mir(p, CX)):
        braid(q([p[:2] for p in front]), 7)


# ---------------------------------------------------------------- 胴
@tailored
def bodice():
    B = [(462, 506, 'c'), (430, 526), (404, 541), (396, 580), (402, 650), (414, 700), (429, 745), (426, 790, 'c')]
    with shape(B + [(CX, 800)] + mir(B, CX)[::-1], BK, BKL, 2.8):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(390, 560), (418, 600), (426, 680), (440, 740), (440, 830), (390, 830)])), BKS, .95)
        ink([(CX, 540), (CX, 760)], BKL, 3, 0, 0)
    # 肋骨飾り。上ほど長い
    for i, y in enumerate((590, 622, 654, 686, 718)):
        w = 74 - i * 7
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
    """深紅の襟章の立ち襟と、白いクラヴァット。"""
    warp[0] = c.fit
    with shape([(460, 495, 'c'), (501, 509), (542, 495, 'c'), (548, 532, 'c'), (501, 550), (454, 532, 'c')], BK, BKL, 2.8):
        for m in (0, 1):
            q = (lambda p: p) if not m else (lambda p: mir(p, 501))
            fill(sp(q([(450, 490, 'c'), (482, 500, 'c'), (478, 548, 'c'), (446, 540, 'c')])), RD, 1, f'stroke="{GO}" stroke-width="3.4"')
        for d, e in ((3, 0),):
            ink([(456, 498), (501, 512), (546, 498)], GO, 5.5, 0, 0)
    warp[0] = None
    unwarped(501, 545, jabot)


def jabot(x, y):
    for w, h, n in ((30, 70, 6), (24, 47, 5), (18, 26, 4)):
        ruffle([(x - 9, y), (x, y + 2), (x + 9, y)], [(x - w, y + h - 7), (x, y + h), (x + w, y + h - 7)], n, 5, '#FFFDF9', '#DED8E2', '#7C7488', 2.2, n)
    c.gem(x, y + 1, 10, 12)


# ---------------------------------------------------------------- 軍帽。わずかに傾けてかぶる
def peaked():
    emit('<g transform="translate(-4 14) rotate(-5 500 200)">')
    crown = [(372, 206, 'c'), (350, 176), (332, 144), (336, 114), (374, 92), (436, 80), (500, 76), (564, 80), (626, 92), (664, 114), (668, 144), (650, 176), (628, 206, 'c')]
    with shape(crown, BK, BKL, 3.4):
        fill(sp([(332, 144), (400, 162), (500, 168), (600, 162), (668, 144), (660, 230), (340, 230)]), BKS, .9)
        fill(sp([(580, 50), (640, 90), (640, 150), (620, 220), (700, 200), (690, 80)]), BKS, .8)
        ink([(366, 118), (410, 102), (470, 94)], BKH, 11, .4, .5, .85)
        for z in ([(392, 190), (376, 162), (372, 140)], [(608, 190), (624, 162), (628, 140)]):
            ink(z, BKL, 3.4, .05, .8)
    ink([(335, 150), (400, 168), (500, 174), (600, 168), (665, 150)], GOL, 9, .02, .02)
    ink([(335, 150), (400, 168), (500, 174), (600, 168), (665, 150)], GO, 5.5, .02, .02)
    # 深紅の鉢巻
    with shape([(366, 176, 'c'), (430, 192), (500, 196), (570, 192), (634, 176, 'c'), (640, 226, 'c'), (570, 242), (500, 246), (430, 242), (360, 226, 'c')], RD, RDL, 3):
        fill(sp([(560, 180), (640, 160), (650, 240), (570, 252)]), RDS, .8)
        ink([(386, 196), (440, 207), (490, 210)], RDH, 6, .3, .5, .8)
    # つば。眉の上で止める
    with shape([(364, 228, 'c'), (430, 239), (500, 242), (570, 239), (636, 228, 'c'), (650, 256), (628, 280), (570, 292), (500, 296), (430, 292), (372, 280), (350, 256)], '#1D1A23', '#08070A', 3.4):
        ink([(386, 268), (440, 279), (500, 282), (560, 279), (614, 268)], '#6F687E', 8, .4, .4, .85)
        ink([(398, 252), (440, 259), (474, 261)], '#FFFFFF', 6, .4, .5, .55)
    # 金の顎紐と、白薔薇の帽章
    for col, w in ((GOL, 14), (GO, 9.5)):
        ink([(364, 224), (430, 237), (500, 241), (570, 237), (636, 224)], col, w, 0, 0)
    q = resample(sample([(364, 224), (430, 237), (500, 241), (570, 237), (636, 224)]), 26)
    for (x, y), (u, v) in zip(q, q[1:]):
        ink([(x + 1, y + 4), (u - 1, v - 4)], GOL, 2.6, 0, 0)
    for x in (368, 632):
        g.stud(x, 226, 10)
    for m in (-1, 1):
        # 薔薇を囲む月桂樹の枝
        for i in range(5):
            t = math.radians(90 - m * (28 + 25 * i))
            x, y = 500 + 40 * math.cos(t), 152 + 37 * math.sin(t)
            leaf(x, y, math.degrees(t) - m * 62, 24, 14, GO, GOL, 2)
    white_rose(500, 153, 26)
    emit('</g>')


c.HATS['peaked'] = peaked
c.OUTFITS['military'] = dict(feet=[boots], body=[skirt, peplum, bodice], gloves=[gloves, sleeves], arms=[coat_shoulders, chain, collar], fan=True, wrist=[cuff_over], hand=Glove, skirt=False,
                             sleeve=Sleeve, back=[coat_back])
