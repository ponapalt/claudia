"""着せ替え「振袖」。深紅の地に梅を散らし、裾へ向けて濃い紫にぼかした着物。帯は金、帯締めは公爵家の紫。

アンソニーの「羽織袴」（butler.py）と対になる、正月の装い。
裾の細い筒形なので、OUTFITS の slim で、裾をつまむ変形（surfaces.py の curtsy）を止める。お辞儀では、裾の代わりに袂をつまむ。
袖は、腕を包む筒と、そこから下がる袂を、ひとつの輪郭にまとめて塗る。

import すると claudia.py の OUTFITS に furisode が加わる。

python surfaces.py --outfit furisode [番号...]
"""
import math
from pen import *
import claudia as c
from claudia import CX, GO, GOH, GOL, Skin, tailored
from gerbera import placed, puffed, unposed

R, RS, RH, RL = '#BE2F45', '#8E1D38', '#D9596A', '#4A0F22'
DEEP = '#5A2457'  # 裾と袂の先のぼかし
CR, CRS, CRL = '#FFF9EE', '#E6D6C6', '#8D7364'  # 半襟、足袋、裏地
OB, OBS, OBH = '#EBC26A', '#C2913C', '#FBE6A8'
VI, VIS, VIH = '#5B4691', '#3B2C68', '#8D78C4'
PINK, WHITE = '#F7B9BE', '#FFF6EC'
D = 325  # 袂の長さ
WIDE = 0  # 腕を曲げた姿で、袂を外へ広げる量。ここから下の三つは、広い袖の衣装（juni.py）が差し替える
LONG = None  # 手の甲までかぶさる袖の先。腕の両縁 P, Q（肘から手首へ）を受け取る
MOUTH = None  # 下まで開いた袖口（広袖）。袂の外側の縁を、手首から底の角へ並べた点と、外へ向かう向き s、腕の両縁 P, Q を受け取る。無ければ、袂の下は縫い閉じてある（振袖）


def ume(x, y, r, col=WHITE, core=GO, turn=0):
    """梅の花。丸い花びら五枚。布の補正は位置だけに掛かり、形は崩れない。"""
    x, y = placed(x, y)
    for i in range(5):
        t = math.radians(i * 72 - 90 + turn)
        emit(f'<circle cx="{x + r * .56 * math.cos(t):.1f}" cy="{y + r * .56 * math.sin(t):.1f}" r="{r * .44:.1f}" fill="{col}"/>')
    emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .27:.1f}" fill="{core}"/>')


def dyed(y0, y1):
    """y0 から y1 へ、地の色から裾の色へのぼかし。"""
    a, b = placed(CX, y0)[1], placed(CX, y1)[1]
    return grad([(0, R), (.45, R), (1, DEEP)], 0, a, 0, b, user=True)


def merged(parts, col, after):
    """重なる面を、外側の輪郭だけに線を引いて、ひと続きに塗る。after は面で切り抜いて描くもの。"""
    # 切り抜きは、向きをそろえて 1 本のパスにする。パスを 2 本並べると、Chrome が合成に失敗して中身が消えることがある
    area = lambda p: sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))
    ds = [sp(p if area(p) > 0 else p[::-1]) for p in parts]
    for d in ds:
        emit(f'<path d="{d}" fill="{RL}" stroke="{RL}" stroke-width="5.4" stroke-linejoin="round"/>')
    i = nid('c')
    defs.append(f'<clipPath id="{i}"><path d="{"".join(ds)}"/></clipPath>')
    for d in ds:
        fill(d, col)
    emit(f'<g clip-path="url(#{i})">')
    after()
    emit('</g>')


# ---------------------------------------------------------------- 足と裾
def zori(at=(462, 538)):
    """白足袋と、紫の鼻緒の草履。"""
    for x in at:
        with shape([(x - 34, 1492), (x - 28, 1476), (x + 28, 1476), (x + 34, 1492), (x + 24, 1512), (x, 1516), (x - 24, 1512)], OB, RL, 2.8):
            fill(poly([(x - 40, 1503), (x + 40, 1503), (x + 40, 1520), (x - 40, 1520)]), OBS)
        with shape([(x - 26, 1400, 'c'), (x - 25, 1450), (x - 28, 1480), (x - 16, 1499), (x, 1502), (x + 16, 1499), (x + 28, 1480), (x + 25, 1450), (x + 26, 1400, 'c')], CR, CRL, 2.6):
            fill(sp([(x + 10, 1400), (x + 15, 1470), (x + 6, 1504), (x + 36, 1504), (x + 36, 1400)]), CRS)
        ink([(x - 3, 1484), (x - 3, 1501)], CRL, 2.4, .5, 0)
        for s in (-1, 1):
            ink([(x - 3, 1486), (x + s * 14, 1477), (x + s * 27, 1480)], VI, 7, .05, .05)


@unposed
def dangling_zori(shapes):
    for o, _, _ in shapes:
        cx, by = sum(p[0] for p in o) / len(o), max(p[1] for p in o)
        with shape([(cx - 24, 1370, 'c'), (cx - 24, by - 60), (cx - 25, by - 28), (cx - 13, by - 6), (cx, by - 2), (cx + 13, by - 6), (cx + 25, by - 28), (cx + 24, by - 60), (cx + 24, 1370, 'c')], CR, CRL, 2.6):
            fill(sp([(cx + 8, 1370), (cx + 14, by - 40), (cx + 4, by), (cx + 40, by), (cx + 40, 1370)]), CRS)
        with shape([(cx - 27, by - 30), (cx, by - 22), (cx + 27, by - 30), (cx + 24, by - 4), (cx, by + 6), (cx - 24, by - 4)], OB, RL, 2.8):
            ink([(cx - 22, by - 20), (cx, by - 6), (cx + 22, by - 20)], VI, 7, .05, .05)


SIDE = [(420, 772, 'c'), (398, 836), (386, 920), (381, 1040), (377, 1180), (369, 1320), (356, 1450, 'c')]
SIDE_R = [(576, 772, 'c'), (598, 836), (610, 920), (615, 1040), (619, 1180), (627, 1320), (640, 1450, 'c')]


@tailored
def skirt():
    """裾。画面右から来る身頃が、左の身頃の上に重なる。"""
    # 裾の内側
    fill(sp([(364, 1440, 'c'), (632, 1440, 'c'), (620, 1464), (500, 1470), (376, 1464)]), '#3A1230')
    hem = [(356, 1450, 'c'), (420, 1462), (500, 1466), (580, 1462), (640, 1450, 'c')]
    with shape(SIDE + hem[1:-1] + SIDE_R[::-1], dyed(900, 1450), RL, 3):
        fill(sp([(410, 780), (404, 900), (402, 1100), (392, 1460), (350, 1460), (370, 900)]), RS, .55)
        fill(sp([(590, 780), (592, 900), (596, 1100), (606, 1460), (650, 1460), (626, 900)]), RS, .55)
        for z in ([(560, 850), (566, 1050), (572, 1300)], [(520, 860), (516, 1080), (522, 1280)]):
            ink(z, RS, 9, .4, .5, .7)
        ink([(480, 860), (476, 1060), (482, 1250)], RH, 9, .5, .5, .55)
        # 裾の金の霞と、梅
        for y, x0, x1, w in ((1296, 440, 650, 13), (1322, 480, 610, 9), (1390, 340, 540, 13), (1414, 380, 480, 8)):
            ink([(x0, y), ((x0 + x1) / 2, y - 5), (x1, y)], OB, w, .2, .2, .9)
        for x, y, r, col in ((586, 1240, 27, WHITE), (540, 1346, 34, WHITE), (606, 1372, 25, PINK), (462, 1300, 23, PINK), (478, 1420, 27, WHITE), (556, 1428, 20, PINK), (402, 1366, 25, WHITE), (394, 1236, 17, PINK), (566, 1140, 16, PINK), (604, 1110, 13, WHITE)):
            ume(x, y, r, col, GO, x)
        # 上前の縁。裾で少しめくれて、裏地が見える
        fill(sp([(430, 790, 'c'), (426, 1000), (424, 1240), (416, 1470, 'c'), (438, 1470, 'c'), (432, 1240), (432, 1000)]), RS, .8)
        ink([(430, 800), (426, 1000), (424, 1240), (414, 1466)], RL, 3, .1, 0)
        fill(sp([(424, 1376, 'c'), (420, 1430), (414, 1470, 'c'), (446, 1470, 'c'), (432, 1440)]), CR, 1, f'stroke="{RL}" stroke-width="2"')
    # おはしょり
    with shape([(422, 776, 'c'), (412, 810), (406, 836), (450, 846), (500, 849), (548, 846), (590, 836), (584, 810), (574, 776, 'c')], R, RL, 2.8):
        fill(poly([(400, 770), (600, 770), (600, 800), (400, 800)]), RS, .75)
        ink([(440, 822), (500, 832), (560, 822)], RH, 6, .4, .4, .6)


# ---------------------------------------------------------------- 胴
@tailored
def bodice():
    B = [(466, 512, 'c'), (436, 524), (404, 540), (394, 580), (402, 650), (418, 700, 'c')]
    # 襟元は開けておき、素体の首と胸を見せる
    with shape(B + mir(B, CX)[::-1] + [(538, 526), (520, 574), (500, 612, 'c'), (480, 574), (462, 526)], R, RL, 2.8):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(390, 560), (418, 600), (424, 650), (440, 700), (390, 710)])), RS, .7)
        ume(566, 622, 15, PINK, GO, 20)


@tailored
def eri():
    """重ねた襟。画面右から下りる襟が上。白い半襟が内側に覗く。"""
    # 左の襟（下）と、右の襟（上）
    for q, far in ((lambda p: p, 556), (lambda p: mir(p, 500), 660)):
        inner = [(464, 498), (462, 524), (478, 562), (506, 608)] + ([(545, 660)] if far == 660 else [(520, 628)])
        for a, b, col, line in ((0, 13, CR, CRL), (12, 34, R, RL)):
            e0 = [(x - a * .9, y + a * .35) for x, y in inner]
            e1 = [(x - b * .9, y + b * .35) for x, y in inner]
            with shape(q([e0[0] + ('c',)] + e0[1:-1] + [e0[-1] + ('c',), e1[-1] + ('c',)] + e1[-2:0:-1] + [e1[0] + ('c',)]), col, line, 2.4):
                pass


@tailored
def obi():
    """金の帯と、桃色の帯揚げ、紫の帯締め、白薔薇の帯留め。"""
    side = [(407, 640, 'c'), (412, 690), (420, 740), (418, 786, 'c')]
    low = [(418, 786, 'c'), (456, 795), (CX, 798), (540, 795), (578, 786, 'c')]
    top = [(407, 640, 'c'), (456, 649), (CX, 652), (540, 649), (589, 640, 'c')]
    with shape(side + low[1:] + mir(side, CX)[-2::-1] + top[-2:0:-1], OB, RL, 3):
        # 亀甲の代わりの、大きな菱
        for i in range(-3, 4):
            x = CX + i * 34
            for y in (684, 758):
                fill(poly([placed(x, y - 17), placed(x + 14, y), placed(x, y + 17), placed(x - 14, y)]), OBH if (i + (y > 700)) % 2 else OBS, .8)
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(400, 636), (424, 660), (436, 720), (438, 800), (400, 800)])), OBS, .75)
    with shape([(405, 632, 'c'), (450, 640), (CX, 646), (546, 640), (591, 632, 'c'), (588, 652), (540, 664), (CX, 668), (456, 664), (408, 652)], PINK, '#A65A68', 2.4):
        for x in (440, 470, 526, 556):
            ink([(x, 642), (x + 3, 662)], '#DB8C98', 4, .2, .4)
    cord = [(418, 715), (456, 722), (CX, 725), (540, 722), (578, 715)]
    for col, w in ((VIS, 17), (VI, 12), (VIH, 3.5)):
        emit(f'<path d="{sp(cord, False)}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    x, y = placed(CX, 725)
    for r, col in ((21, GOL), (18.5, GO), (14.5, WHITE), (9, '#EBCFC8'), (5, WHITE)):
        emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}"/>')


# ---------------------------------------------------------------- 袖
def blossoms(x, y, k=1):
    """袂の先の梅。(x, y) は袂の底の中央。"""
    ink([(x - 60, y - 92), (x, y - 98), (x + 60, y - 92)], OB, 11, .15, .15, .9)
    for u, v, r, col in ((-22, -54, 27, WHITE), (24, -92, 21, PINK), (26, -30, 18, PINK), (-26, -128, 14, WHITE)):
        ume(x + u * k, y + v, r, col, GO, u)


def sleeve_down():
    """下ろした腕。袂は手の後ろへ下がるので、袂、腕、袖の順に描く。"""
    tube = [(400, 541, 'c'), (374, 558), (350, 604), (335, 655), (324, 706), (310, 752), (292, 800), (272, 846), (264, 874, 'c'), (346, 902, 'c'), (380, 850), (396, 800), (406, 740), (412, 660), (416, 600, 'c')]
    bag = [(304, 770), (276, 846), (262, 900), (258, 1000), (258, 1110), (264, 1165), (284, 1186), (330, 1192), (380, 1186, 'c'), (386, 1080), (392, 960), (398, 800)]
    redraw = c.now.get('hand only')
    if not redraw:
        def inside():
            fill(sp([(370, 860), (362, 1000), (358, 1200), (420, 1200), (420, 800)]), RS, .6)
            blossoms(320, 1186)
        merged([bag], dyed(880, 1190), inside)
        # 袖口の内側
        fill(sp([(266, 868), (260, 960), (278, 990), (330, 960), (346, 900)]), '#3A1230')
        c.arm_down(Skin, bare=True)

    def shade():
        fill(sp([(414, 590), (404, 680), (396, 760), (376, 820), (340, 905), (420, 905), (440, 600)]), RS, .7)
        for z in ([(392, 750), (372, 760), (352, 758)], [(388, 772), (366, 786), (346, 786)]):
            ink(z, RL, 2.4, .1, .7)
        ink([(366, 590), (346, 660), (332, 720)], RH, 8, .4, .5, .6)
        if not redraw:
            ume(330, 806, 17, PINK, GO, 10)
    with strand(tube, (tube[:9], tube[9:]), R, RL, 2.8):
        shade()
    ink([(265, 874), (300, 892), (345, 902)], CR, 7, 0, 0)
    ink([(263, 879), (300, 897), (345, 907)], RL, 2.4, 0, 0)


def sleeve_up():
    """曲げた腕。袂は前腕の下へ下がる。"""
    tube = [(596, 541, 'c'), (624, 558), (648, 604), (661, 655), (668, 700), (676, 726), (692, 742, 'c'), (700, 790), (702, 836, 'c'), (650, 836), (604, 800), (590, 740), (584, 660), (580, 600, 'c')]
    bag = [(590, 740), (588, 860), (590, 1000), (594, 1130, 'c'), (640, 1138), (688, 1132), (708, 1112), (714, 1056), (710, 940), (702, 826), (694, 750)]

    def inside():
        fill(sp([(584, 620), (594, 720), (612, 790), (612, 1000), (616, 1150), (570, 1150), (570, 620)]), RS, .6)
        fill(sp([(606, 790), (650, 822), (706, 824), (708, 850), (650, 850), (600, 820)]), RS, .55)
        for z in ([(654, 734), (640, 746), (622, 746)], [(656, 752), (640, 766), (620, 764)]):
            ink(z, RL, 2.4, .1, .7)
        ink([(640, 604), (652, 660), (658, 700)], RH, 8, .4, .5, .6)
        blossoms(652, 1134)
        ume(664, 880, 15, WHITE, GO, 30)
    merged([bag, tube], dyed(800, 1135), inside)
    opening([(692, 744), (699, 790), (703, 840), (708, 896)])


def cuff_over():
    """曲げた腕の袖口。握った手を描いたあとに、手首へかぶせ直す。"""
    keep, pose[0] = pose[0], c.now['worn']
    i = nid('c')
    defs.append(f'<clipPath id="{i}"><path d="M600 778H655L676 742H697L706 790L709 846H600Z"/></clipPath>')
    emit(f'<g clip-path="url(#{i})">')
    sleeve_up()
    emit('</g>')
    pose[0] = keep


def opening(p):
    """袖口。裏地の白を細く覗かせる。"""
    ink(p, RL, 11, .05, .3)
    ink(p, CR, 6, .05, .3)


class Sleeve:
    """腕を曲げた姿の袖。surfaces.py が、腕を描いた所で呼ぶ。"""
    down = staticmethod(sleeve_down)
    up = staticmethod(sleeve_up)

    @staticmethod
    @unposed
    def upper(m, swing=0):
        t = c.turn(swing, 400, 566)
        q = lambda p: (lambda r: mir(r, CX) if m else r)([t(x, y) for x, y in p])
        a, b = q([(414, 534), (388, 544), (364, 580), (349, 640), (340, 700), (342, 724)]), q([(424, 590), (418, 640), (410, 690), (408, 724)])
        with strand([a[0] + ('c',)] + a[1:-1] + [a[-1] + ('c',), b[-1] + ('c',)] + b[-2::-1], (), R, RL, 2.8):
            c.tone(a, b, .68, 1.1, RS, .7)
            ink(c.across(a, b, .28, .2, .8), RH, 8, .4, .5, .6, raw=True)
        for z in (a, b):
            ink(z, RL, 2.8, .05, 0)

    @staticmethod
    @unposed
    def elbow(x, y, m):
        q = lambda p: mir(p, CX) if m else p
        a = q([(589, 692), (591, 716), (x - 26, y - 12), (x - 4, y + 8)])
        with strand([a[0] + ('c',)] + a[1:] + q([(x + 8, y - 10), (657, 718), (656, 692, 'c')]), (), R, RL, 2.8):
            c.tone(a, q([(656, 692), (657, 716), (x + 8, y - 10)]), -.1, .4, RS, .7)
        ink(a, RL, 2.8, 0, .1)

    @staticmethod
    @unposed
    def limb(a, b, end, at):
        """肘から手首までの筒と、そこから真下へ下がる袂。"""
        P, Q = puffed(a, b, 0, min(at, .8), lambda t: 1.22 + .3 * t if end else 1.03 + .5 * t)
        ex, ey = (P[0][0] + Q[0][0]) / 2, (P[0][1] + Q[0][1]) / 2
        bent = False
        if end:
            ex, ey = sum(p[0] for p in end) / len(end), max(p[1] for p in end)
        else:
            # 肘。肩の側と手首を結ぶ線から、いちばん離れた所
            (x0, y0), (x1, y1) = P[0], P[-1]
            fx, fy = max(P[2:-2] + Q[2:-2], key=lambda p: abs((p[0] - x0) * (y1 - y0) - (p[1] - y0) * (x1 - x0)))
            bent = abs((fx - x0) * (y1 - y0) - (fy - y0) * (x1 - x0)) / math.hypot(x1 - x0, y1 - y0) > 55
            if bent:
                ex, ey = fx, fy
        wx, wy = (P[-1][0] + Q[-1][0]) / 2, (P[-1][1] + Q[-1][1]) / 2
        # 手首の側。前腕がほぼ真上を向くときは、体の外側へ下げる
        s = math.copysign(1, wx - ex) if abs(wx - ex) > 34 else math.copysign(1, ex - CX)
        rim = max(P[-1], Q[-1], key=lambda p: p[0] * s)
        if LONG:
            rim = tuple(r + (w - e) * .32 for r, w, e in zip(rim, (wx, wy), ((P[-9][0] + Q[-9][0]) / 2, (P[-9][1] + Q[-9][1]) / 2)))
        far = ex + s * (max(abs(wx - ex) + 18, 84) + WIDE)
        near = ex - s * (14 if bent else 32)
        yb = max(ey, wy) + (D if end else D - 20)
        mx, my = (P[0][0] + Q[0][0]) / 2, (P[0][1] + Q[0][1]) / 2
        tip = [(mx + (x - mx) * 1.2, my + (y - my) * 1.2) for x, y in end]
        tube = [Q[-1] + ('c',)] + Q[-2:0:-1] + ([Q[0]] + tip + [P[0]] if end else [Q[0] + ('c',), P[0] + ('c',)]) + P[1:-1] + [P[-1] + ('c',)]
        ym = max(rim[1] + 60, (rim[1] + yb) / 2 - 40)
        bag = [(wx, wy, 'c'), rim + ('c',), ((rim[0] + far) / 2 + s * 8, (rim[1] + ym) / 2), (far + s * 6, ym), (far + s * 10, yb - 60), (far - s * 8, yb - 10), ((far + near) / 2, yb), (near, yb - 6, 'c'), (near + s * 2, (ey + yb) / 2), *([(ex - s * 14, ey + 60), (ex + s * 4, ey + 4, 'c')] if bent else [(near + s * 4, ey - 20, 'c'), (ex, ey - 40, 'c')])]
        y0 = min(ey, wy)

        def inside():
            fill(sp([(near - s * 20, y0), (near + s * 16, ey), (near + s * 22, (ey + yb) / 2), (near + s * 20, yb + 10), (near - s * 20, yb + 10)]), RS, .6)
            ink([(near + s * 44, ey + 10), (near + s * 50, (ey + yb) / 2), (near + s * 46, yb - 40)], RS, 10, .4, .5, .7)
            low = Q if sum(p[1] for p in Q) > sum(p[1] for p in P) else P
            c.tone(P, Q, *((.76, 1.05) if low is Q else (-.05, .24)), RS, .7)
            blossoms((far + near) / 2, yb - 4, s)
            if MOUTH:
                MOUTH([rim, ((rim[0] + far) / 2 + s * 8, (rim[1] + ym) / 2), (far + s * 6, ym), (far + s * 10, yb - 60), (far - s * 8, yb - 4)], s, P, Q)
        g = grad([(0, R), (.45, R), (1, DEEP)], 0, y0 + 60, 0, yb, user=True)
        merged([bag, tube], g, inside)
        if not end:
            # 二の腕の袖との継ぎ目の線を消す
            (x0, y0), (x1, y1) = P[0], Q[0]
            k = 4 / math.hypot(x1 - x0, y1 - y0)
            fill(poly([(x0 + (x1 - x0) * k, y0 - 5), (x1 - (x1 - x0) * k, y1 - 5), (x1 - (x1 - x0) * k, y1 + 5), (x0 + (x1 - x0) * k, y0 + 5)]), R)
        if LONG:
            LONG(P, Q)
        else:
            opening([min(P[-1], Q[-1], key=lambda p: p[0] * s), rim, ((rim[0] + far) / 2 + s * 8, (rim[1] + ym) / 2)])


c.OUTFITS['furisode'] = dict(feet=[zori], body=[skirt, bodice, eri, obi], gloves=[lambda: (sleeve_down(), sleeve_up())], arms=[], fan=True, wrist=[cuff_over], hand=Skin, skirt=True, slim=True,
                             roles={c.shoes: zori}, sleeve=Sleeve, dangling=dangling_zori)
