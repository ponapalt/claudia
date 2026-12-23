"""着せ替え「メイド服」。英国の給仕服にならった、黒い長袖のロングドレスと、胸当ての付いた白いエプロン。
髪飾りの「ホワイトブリム」（フリルの帯）と「メイドキャップ」（髪を包む丸い帽子）も、ここで描く。

飾りは白いフリルと襟元のブローチだけにする。丈を詰めたり、リボンを増やしたりしないこと。
スカートの外形は santa.py と同じ型紙なので、姿勢の変形も同じように掛かる。長袖とブーツは gerbera.py の形を色替えして使う。

import すると claudia.py の OUTFITS に maid が、HATS に brim と mobcap が加わる。

python surfaces.py --outfit maid --hat brim [番号...]
"""
from pen import *
import claudia as c
import gerbera as g
from claudia import CX, Skin, tailored
from gerbera import placed
from santa import HEM, SIDE, recolored, unwarped

BK, BKS, BKH, BKL = '#33374C', '#212436', '#5D6482', '#0F111C'  # 黒（紺を含む）
WH, WHS, WHD, WHL = '#FFFFFF', '#DEE1EC', '#C3C8D9', '#74788F'  # エプロン

SLEEVE = dict(W=BK, WS=BKS, WD=BKS, WL=BKL, NVL=WHL, NV=WH, GD=WHS, FR=WH, FRS=WHS, FRL=WHL)
BOOTS = dict(W='#3B3338', WS='#282226', WD='#1D181B', WL='#0F0C0E', NVL='#0F0C0E', OR='#6E6268', ORS='#544A50')


def dressed(f, colors=SLEEVE):
    """gerbera.py の部品を、この衣装の色で描く。"""
    def h(*a, **k):
        with recolored(**colors):
            f(*a, **k)
    return h


boots = dressed(g.boots, BOOTS)
dangling_boots = dressed(g.dangling_boots, BOOTS)
sleeves = dressed(g.sleeves)
cuff_over = dressed(g.cuff_over)


class Sleeve:
    """腕を曲げた姿の長袖。"""
    down, up, elbow, limb = (staticmethod(dressed(getattr(g.Sleeve, k))) for k in ('down', 'up', 'elbow', 'limb'))

    @staticmethod
    @g.unposed
    def upper(m, swing=0):
        # 二の腕と前腕の継ぎ目。黒い布では、わずかな透けが明るい筋に見えるので、下に布の色を敷く
        t = c.turn(swing, 400, 566)
        seam = [t(352, 716), t(396, 716)]
        ink(mir(seam, CX) if m else seam, BKS, 14, 0, 0)
        dressed(g.Sleeve.upper)(m, swing)


# ---------------------------------------------------------------- スカートとエプロン
@tailored
def petticoat():
    ruffle([(150, 1370), (240, 1412), (350, 1425), (500, 1425), (650, 1425), (752, 1412), (847, 1370)],
           [(146, 1412), (240, 1452), (350, 1464), (500, 1462), (650, 1464), (757, 1452), (851, 1412)], 22, 8, WH, WHS, WHL)


APRON = [(424, 786), (398, 900), (358, 1060), (322, 1200), (306, 1290), (330, 1338), (404, 1354), (CX, 1360)]  # エプロンの縁（画面左の半分）
FRILL = [(412, 782), (370, 892), (326, 1052), (288, 1194), (264, 1300), (304, 1374), (396, 1396), (CX, 1402)]  # 縁のフリルの先


@tailored
def skirt():
    with shape(SIDE + HEM[1:6] + mir(SIDE, CX)[::-1], BK, BKL, 3):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            for z in ([(424, 780), (300, 1060), (190, 1440), (236, 1440), (330, 1080)], [(410, 770), (240, 1040), (120, 1400), (150, 1420), (262, 1060)],
                      [(400, 1300), (380, 1380), (372, 1450), (410, 1450), (424, 1380)]):
                fill(sp(q([z[0] + ('c',)] + z[1:])), BKS, .85)
            ink(q([(352, 900), (262, 1130), (212, 1370)]), BKH, 13, .5, .5, .6)
            ink(q([(290, 1130), (258, 1270), (244, 1400)]), BKH, 9, .5, .5, .5)
    folds = c.now['look'].get('folds')
    if folds:
        keep, warp[0] = warp[0], None
        folds()
        warp[0] = keep
    keep = pose[0]
    if folds:
        # お辞儀でつまむのは黒い布だけ。エプロンの縁は、つまんだ所からずらして動かし、ふくらませない
        def calm(x, y):
            d = 70 * min(1, max(0, (CX - x) / 60)) * min(1, max(0, (1260 - y) / 260))
            u, v = keep(x + d, y)
            return u - d, v
        pose[0] = calm
    apron()
    pose[0] = keep


def apron():
    whole = lambda p: p + mir(p[-2::-1], CX)
    # スカートに落ちる影
    fill(sp(whole([(x - 5, y + 13) for x, y in FRILL])), BKL, .45)
    ruffle(whole(APRON), whole(FRILL), 34, 7, WH, WHS, WHL)
    with shape([APRON[0] + ('c',)] + whole(APRON)[1:-1] + [mir(APRON[:1], CX)[0] + ('c',)], WH, WHL, 2.6):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            # 腰のギャザーから落ちるひだ
            for z in ([(446, 780), (412, 960), (372, 1200), (356, 1360), (392, 1360), (412, 1180), (434, 960)], [(474, 780), (462, 980), (444, 1200), (438, 1370), (464, 1370), (472, 1180), (478, 980)]):
                fill(sp(q([z[0] + ('c',)] + z[1:])), WHS, .8)
            for z in ([(440, 790), (428, 850), (414, 920)], [(458, 796), (452, 850), (446, 900)], [(480, 800), (478, 850), (476, 890)]):
                ink(q(z), WHL, 2.4, .05, .8, .8)
            ink(q([(416, 1000), (388, 1140), (372, 1280)]), WHL, 2.2, .5, .5, .5)
        fill(sp([(410, 770), (CX, 790), (586, 770), (580, 800), (CX, 826), (416, 800)]), WHD, .8)
        # 裾に沿った二本の縫いひだ
        for d in (26, 38):
            ink([(x + (CX - x) * d / 300, y - d) for x, y in APRON[4:]] + [(x + (CX - x) * d / 300, y - d) for x, y in mir(APRON[-2:3:-1], CX)], WHL, 2.2, .05, .05, .7)


# ---------------------------------------------------------------- 胴
@tailored
def bodice():
    B = [(462, 512, 'c'), (430, 526), (404, 541), (396, 580), (402, 650), (414, 700), (429, 745), (428, 768, 'c')]
    with shape(B + [(CX, 780)] + mir(B, CX)[::-1], BK, BKL, 2.8):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(390, 560), (416, 600), (424, 680), (440, 740), (440, 810), (390, 800)])), BKS, .9)
    # 胸当て
    bib = [(446, 622, 'c'), (450, 690), (456, 760, 'c')]
    ruffle([(446, 622), (CX, 628), (550, 622)], [(444, 604), (CX, 610), (552, 604)], 9, 4, WH, WHS, WHL, 2)
    with shape(bib + mir(bib, CX)[::-1], WH, WHL, 2.6):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(440, 615), (456, 660), (464, 770), (440, 770)])), WHS)
            for x in (474, 487):
                ink(q([(x, 634), (x + 1, 690), (x + 2, 756)]), WHL, 2.2, .05, .2, .75)
        fill(sp([(440, 684), (470, 694), (CX, 686), (526, 694), (556, 684), (540, 706), (CX, 700), (456, 706)]), WHS, .8)
    # 腰の帯
    belt = [(425, 752, 'c'), (460, 759), (CX, 761), (536, 759), (571, 752, 'c')]
    with shape(belt + [(x, y + 32) + tuple(k) for x, y, *k in belt][::-1], WH, WHL, 2.8):
        fill(sp([(420, 774), (CX, 782), (576, 774), (576, 800), (CX, 806), (420, 800)]), WHS)


def strap():
    """肩のふくらみと、腰から肩へ広がる、エプロンのフリル。"""
    puff = [(402, 536, 'c'), (372, 552), (346, 588), (336, 624), (342, 654), (380, 664), (416, 656, 'c'), (426, 610), (422, 560)]
    with shape(puff, BK, BKL, 2.8):
        fill(sp([(424, 560), (406, 610), (396, 640), (360, 650), (336, 636), (346, 674), (440, 674)]), BKS, .9)
        ink([(376, 566), (356, 596), (350, 626)], BKH, 9, .5, .5, .6)
        for z in ([(364, 660), (362, 640), (368, 622)], [(388, 663), (388, 642), (392, 626)]):
            ink(z, BKL, 2.4, .1, .7)
    line = [(446, 528), (434, 580), (440, 650), (454, 754)]
    ruffle(line, [(382, 536), (376, 596), (404, 668), (446, 756)], 9, 6, WH, WHS, WHL, 2.2)
    with shape([(438, 524, 'c'), (426, 580), (432, 650), (447, 756, 'c'), (460, 756, 'c'), (450, 650), (446, 580), (458, 518, 'c')], WH, WHL, 2.4):
        fill(sp([(452, 516), (440, 580), (446, 650), (456, 760), (470, 760), (460, 520)]), WHS)


@tailored
def straps():
    swing = c.now['look']['swing'][0]
    keep = warp[0]

    def lifted(x, y):
        """腕を開いた側（画面左）の、肩から先を持ち上げる。"""
        k = min(1, max(0, (440 - x) / 70)) if swing else 0
        return keep(*c.turn(swing * .8 * k, 410, 548)(x, y))
    warp[0] = lifted
    g.both(strap)
    warp[0] = keep


def collar():
    """白い丸襟と、琥珀のブローチ。"""
    warp[0] = c.fit
    with shape([(464, 500, 'c'), (501, 512), (538, 500, 'c'), (541, 524, 'c'), (501, 538), (461, 524, 'c')], WH, WHL, 2.4):
        fill(sp([(460, 516), (501, 528), (542, 516), (542, 544), (460, 544)]), WHS)
    for m in (0, 1):
        q = (lambda p: p) if not m else (lambda p: mir(p, 501))
        with shape(q([(501, 530, 'c'), (478, 527), (460, 516, 'c'), (440, 532), (436, 556), (456, 576), (482, 572), (501, 536, 'c')]), WH, WHL, 2.6):
            fill(sp(q([(501, 526), (480, 540), (456, 536), (462, 526), (480, 532)])), WHS)
            ink(q([(446, 540), (445, 556), (460, 567), (480, 563)]), WHL, 2, .2, .2, .7)
    warp[0] = None
    unwarped(501, 542, c.gem, 8.5, 11)


# ---------------------------------------------------------------- 髪飾り
def arc(top, side, w=132, n=9):
    """頭に沿う弧。中央の高さ top、両端の高さ side、半分の幅 w。"""
    return [(500 + w * u, top + (side - top) * abs(u) ** 2.3) for u in (-1 + 2 * i / (n - 1) for i in range(n))]


def brim():
    """ホワイトブリム。頭に渡した帯に、上向きのフリルを立てる。"""
    ruffle(arc(178, 240, 134), arc(134, 220, 160), 17, 9, WH, WHS, WHL, 2.6)
    low, high = arc(196, 256, 130), arc(174, 238, 136)
    with shape([low[0] + ('c',)] + low[1:-1] + [low[-1] + ('c',), high[-1] + ('c',)] + high[-2:0:-1] + [high[0] + ('c',)], WH, WHL, 2.8):
        ink(arc(193, 254, 130), WHS, 9, 0, 0)
    ink(arc(185, 247, 131), BKL, 7.5, 0, 0)
    ink(arc(185, 247, 131), BK, 4.5, 0, 0)


def mobcap():
    """メイドキャップ。髪を包む丸いふくらみを、黒いリボンで絞り、縁にフリルを出す。"""
    dome = [(364, 244, 'c'), (352, 208), (356, 164), (384, 122), (434, 98), (500, 90), (566, 98), (616, 122), (644, 164), (648, 208), (636, 244, 'c'), (570, 204), (500, 194), (430, 204)]
    with shape(dome, WH, WHL, 3.2):
        fill(sp([(566, 90), (606, 136), (612, 190), (600, 240), (680, 250), (680, 100)]), WHS)
        fill(sp([(340, 226), (420, 186), (500, 176), (580, 186), (660, 226), (640, 260), (500, 214), (360, 260)]), WHS)
        # 絞った所から上へ伸びるしわ
        for x, y, u, v in ((384, 228, 368, 176), (410, 212, 394, 140), (440, 202, 430, 154), (474, 196, 470, 120), (508, 195, 511, 156), (542, 199, 552, 124), (576, 208, 590, 160), (608, 224, 628, 168)):
            ink([(x, y), ((x + u) / 2 - 2, (y + v) / 2), (u, v)], WHL, 3, .05, .8, .85)
    ink(arc(197, 254, 140), BKL, 17, .03, .03)
    ink(arc(197, 254, 140), BK, 12.5, .03, .03)
    ink(arc(194, 251, 139), BKH, 3, .3, .3, .8)
    # 額から耳の上まで、顔を囲むフリル
    ruffle(arc(204, 262, 142), arc(243, 302, 160), 15, 10, WH, WHS, WHL, 2.6, folds=.7)
    bow(414, 214)


def bow(x, y):
    """リボンの、小さな結び目。"""
    emit(f'<g transform="rotate(-20 {x} {y})">')
    for k in (-1, 1):
        q = lambda p: [(x + k * u, y + v) + tuple(r) for u, v, *r in p]
        with shape(q([(0, 2, 'c'), (10, 20), (14, 40, 'c'), (24, 32), (34, 32, 'c'), (22, 14), (8, 0, 'c')]), BK, BKL, 2.6):
            pass
        with shape(q([(0, -5), (18, -17), (36, -16, 'c'), (33, 0), (37, 15, 'c'), (18, 11), (0, 6)]), BK, BKL, 2.6):
            fill(sp(q([(-4, -4), (14, 0), (28, 20), (-4, 20)])), BKS)
            ink(q([(11, -7), (20, -11), (30, -10)]), BKH, 4, .3, .5)
    emit(f'<rect x="{x - 7}" y="{y - 8}" width="14" height="16" rx="4" fill="{BK}" stroke="{BKL}" stroke-width="2.2"/></g>')


c.HATS['brim'] = brim
c.HATS['mobcap'] = mobcap
c.OUTFITS['maid'] = dict(feet=[boots], body=[petticoat, skirt, bodice], gloves=[sleeves], arms=[straps, collar], fan=True, wrist=[cuff_over], hand=Skin, skirt=True,
                         roles={c.shoes: boots, c.underskirt: petticoat, c.overskirt: skirt}, sleeve=Sleeve, cloth=(BKS, BKL, WHS), dangling=dangling_boots)
