"""着せ替え「聖女」。白い法衣に、黒に近い紫と金を差した、少しゴシックな聖女。髪飾りの「ウィンプル」も、ここで描く。

静かに見せたいので、飾りは少なくする。模様は、前身頃の尖頭窓の形の布と、その裾に金糸で刺した小さな薔薇窓だけ。後光や色硝子は付けない。
実在の宗教の印（十字架など）は使わない。胸元と頭巾の印は、公爵家の薔薇と、四方へ伸びる光にする。

スカートの外形は santa.py と同じ型紙なので、姿勢の変形も同じように掛かる。長袖とブーツは gerbera.py の形を色替えして使う。
ウィンプルは、髪に掛かる頭巾（HATS）と、髪も体も含めた全部の後ろへ回るベール（HAT_BACKS）に分けて描く。

import すると claudia.py の OUTFITS に saint が、HATS と HAT_BACKS に wimple が加わる。

python surfaces.py --outfit saint --hat wimple [番号...]
"""
import math
from pen import *
import claudia as c
import gerbera as g
from claudia import CX, GO, GOL, Skin, tailored
from santa import HEM, SIDE, recolored, unwarped
from witch import plain

W, WS, WD, WL = '#FFFEFC', '#E2DEEC', '#C8C1DA', '#6C6484'
NV, NVS, NVH, NVL = '#33284B', '#211834', '#63548A', '#140D22'  # 黒に近い紫

SLEEVE = dict(W=W, WS=WS, WD=WD, WL=WL, NVL=NVL, NV=NV, GD=GO, FR=NV, FRS=NVS, FRL=NVL)
BOOTS = dict(W='#3B3052', WS='#281F3B', WD='#1C152B', WL='#0F0A18', NVL='#0F0A18', OR=GO, ORS='#B9822F')


def dressed(f_, colors=SLEEVE):
    """gerbera.py の部品を、この衣装の色で描く。"""
    def h(*a, **k):
        with recolored(**colors):
            f_(*a, **k)
    return h


boots = dressed(g.boots, BOOTS)
dangling_boots = dressed(g.dangling_boots, BOOTS)
sleeves = dressed(g.sleeves)
cuff_over = dressed(g.cuff_over)


class Sleeve:
    """腕を曲げた姿の長袖。"""
    down, up, upper, elbow, limb = (staticmethod(dressed(getattr(g.Sleeve, k))) for k in ('down', 'up', 'upper', 'elbow', 'limb'))


# ---------------------------------------------------------------- 印
def rose_window(x, y, r):
    """薔薇窓の刺繍。金の線だけで刺す。"""
    ring = lambda q, w: emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{q:.1f}" fill="none" stroke="{GO}" stroke-width="{w}"/>')
    at = lambda a, q: (x + q * math.cos(math.radians(a)), y + q * math.sin(math.radians(a)))
    ring(r, 5)
    for i in range(8):
        a = 45 * i - 90
        p = [at(a, r * .3), at(a - 15, r * .56), at(a - 14, r * .74), at(a, r * .86), at(a + 14, r * .74), at(a + 15, r * .56)]
        fill(sp([p[0] + ('c',)] + p[1:]), 'none', 1, f'stroke="{GO}" stroke-width="4"')
    emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .2:.1f}" fill="{GO}"/>')


def star(x, y, r, col=GO, line=GOL):
    """四方へ長く、斜めに短く伸びる光。"""
    p = []
    for i in range(16):
        q = r if i % 4 == 0 else r * .5 if i % 4 == 2 else r * .2
        t = math.pi * i / 8
        p.append((x + q * math.cos(t), y + q * math.sin(t)))
    fill(poly(p), col, 1, f'stroke="{line}" stroke-width="2" stroke-linejoin="round"')


# ---------------------------------------------------------------- スカート
@tailored
def petticoat():
    ruffle([(136, 1370), (240, 1412), (350, 1425), (500, 1425), (650, 1425), (752, 1412), (861, 1370)],
           [(134, 1424), (236, 1466), (350, 1474), (500, 1470), (650, 1474), (761, 1466), (863, 1424)], 24, 10, NV, NVS, NVL)


@tailored
def skirt():
    with shape(SIDE + HEM[1:6] + mir(SIDE, CX)[::-1], W, WL, 3):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            for z in ([(424, 780), (300, 1060), (190, 1440), (236, 1440), (330, 1080)], [(410, 770), (240, 1040), (120, 1400), (150, 1420), (262, 1060)], [(446, 790), (376, 1080), (312, 1450), (346, 1450), (402, 1090)]):
                fill(sp(q([z[0] + ('c',)] + z[1:])), WS, .9)
            ink(q([(394, 880), (322, 1060), (272, 1230)]), WL, 2.2, .5, .5, .5)
            ink(q([(432, 900), (392, 1080), (366, 1240)]), WL, 2.2, .5, .5, .5)
        # 裾の細い帯
        d = sp(HEM, False)
        for col, w in ((GO, 92), (W, 82), (NV, 58)):
            emit(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}"/>')
    folds = c.now['look'].get('folds')
    if folds:
        keep, warp[0] = warp[0], None
        folds()
        warp[0] = keep
    keep = pose[0]
    if folds:
        # お辞儀でつまむのは脇の布だけ。前の窓は、つまんだ所からずらして動かし、ゆがませない
        def calm(x, y):
            d = 90 * min(1, max(0, (CX - x) / 60)) * min(1, max(0, (1260 - y) / 260))
            u, v = keep(x + d, y)
            return u - d, v
        pose[0] = calm
    front()
    pose[0] = keep


def front():
    """腰から裾まで届く、尖頭窓の形の黒い布。"""
    pane = [(CX, 812, 'c'), (470, 910), (446, 1020), (428, 1140), (418, 1260), (412, 1446, 'c'), (CX, 1452), (584, 1446, 'c'), (578, 1260), (568, 1140), (550, 1020), (526, 910)]
    with shape(pane, NV, NVL, 3):
        for x0, x1 in ((486, 456), (510, 540)):
            fill(sp([(x0, 860, 'c'), (x1 - 4, 1160), (x1 - 8, 1460, 'c'), (x1 + 12, 1460, 'c'), (x1 + 10, 1160)]), NVS, .8)
        d = sp(pane)
        for col, k in ((GO, 14), (NV, 9)):
            emit(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{k * 2}" stroke-linejoin="miter"/>')
    unwarped(CX, 1360, rose_window, 44)


# ---------------------------------------------------------------- 胴とケープ
@tailored
def bodice():
    B = [(462, 512, 'c'), (430, 526), (404, 541), (396, 580), (402, 650), (414, 700), (429, 745), (426, 786, 'c')]
    with shape(B + [(CX, 802)] + mir(B, CX)[::-1], W, WL, 2.8):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(390, 560), (418, 600), (428, 680), (446, 740), (446, 810), (390, 800)])), WS)
            ink(q([(440, 676), (447, 720), (448, 756)]), WL, 2.2, .1, .5, .7)
        ink([(CX, 600), (CX, 770)], WL, 2.4, 0, 0, .8)
        for y in (654, 686, 718):
            unwarped(CX, y, lambda x, v: g.stud(x, v, 5))


@tailored
def cincture():
    """腰の金の縄帯。"""
    for d, col, w in ((0, GOL, 17), (0, GO, 12.5)):
        ink([(424, 762 + d), (460, 771 + d), (CX, 774 + d), (536, 771 + d), (572, 762 + d)], col, w, 0, 0)
    p = plain([(424, 762), (460, 771), (CX, 774), (536, 771), (572, 762)], 15)
    for (x, y), (u, v) in zip(p, p[1:]):
        ink([(x + 1, y + 6), (u - 1, v - 6)], GOL, 3.4, 0, 0)


def cape_half():
    hem = [(326, 634, 'c'), (346, 656), (384, 664), (424, 654), (458, 626), (486, 580, 'c')]
    ruffle(hem, [(312, 652), (340, 678), (386, 686), (432, 674), (472, 640), (498, 588)], 11, 6, NV, NVS, NVL, 2.2)
    with shape([(466, 518, 'c'), (430, 524), (400, 536), (366, 558), (340, 594)] + hem + [(494, 536, 'c')], W, WL, 2.8):
        fill(sp([(490, 520), (456, 560), (434, 600), (420, 660), (450, 650), (500, 560)]), WS)
        fill(sp([(384, 545), (366, 590), (362, 664), (386, 668), (384, 600)]), WS, .9)
        ink([(412, 548), (402, 590), (402, 640)], WL, 2.2, .5, .1, .7)
        ink([(x + 2, y - 13) for x, y, *_ in [(300, 616)] + hem[1:]], GO, 6, 0, 0)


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
    """黒い立ち襟と、光の留め具。"""
    warp[0] = c.fit
    with shape([(462, 497, 'c'), (501, 509), (540, 497, 'c'), (544, 526, 'c'), (501, 541), (458, 526, 'c')], NV, NVL, 2.6):
        ink([(456, 503), (501, 516), (546, 503)], GO, 5, 0, 0)
    warp[0] = None
    unwarped(501, 562, clasp)


def clasp(x, y):
    star(x, y, 27)
    c.gem(x, y, 8, 10)


# ---------------------------------------------------------------- ウィンプル
def wimple():
    """額の白い布と、その上から掛けた黒いベール。横は髪の外側に沿って落ち、肩の後ろへ回る。"""
    top = [(303, 540, 'c'), (303, 430), (314, 340), (336, 250), (374, 176), (430, 130), (500, 116), (570, 130), (626, 176), (664, 250), (686, 340), (697, 430), (697, 540, 'c')]
    low = [(680, 480), (668, 420), (656, 340), (634, 268), (596, 222), (548, 200), (500, 194), (452, 200), (404, 222), (366, 268), (344, 340), (332, 420), (320, 480)]
    # 額の布
    band = [(x, y) for x, y, *_ in low[2:11]]
    inner = [(646, 356), (618, 296), (588, 262), (546, 240), (500, 233), (454, 240), (412, 262), (382, 296), (354, 356)]
    with shape([band[0] + ('c',)] + band[1:-1] + [band[-1] + ('c',)] + [(354, 356, 'c')] + inner[::-1][1:-1] + [(646, 356, 'c')], W, WL, 2.8):
        ink([(x, y + 4) for x, y in inner], WS, 17, .05, .05)
        for x, y, u, v in ((430, 256, 420, 216), (464, 242, 460, 204), (536, 242, 540, 204), (570, 256, 580, 216)):
            ink([(x, y), (u, v)], WL, 2.4, .05, .8, .8)
    with shape(top + low, NV, NVL, 3.4):
        fill(sp([(560, 110), (612, 190), (642, 300), (660, 420), (664, 540), (740, 540), (720, 300), (640, 130)]), NVS, .9)
        ink([(330, 330), (352, 250), (394, 186), (446, 152)], NVH, 13, .4, .5, .8)
        ink([(314, 480), (318, 410), (328, 340)], NVH, 8, .4, .5, .6)
        for z in ([(404, 210), (388, 176), (384, 150)], [(596, 210), (612, 176), (616, 150)]):
            ink(z, NVL, 3, .05, .8)
    e = [(x, y) for x, y, *_ in low]
    ink([(x + (x - 500) * .035, y - 8) for x, y in e], GOL, 11, .03, .03)
    ink([(x + (x - 500) * .035, y - 8) for x, y in e], GO, 7.5, .03, .03)


def veil():
    """背中へ落ちるベール。"""
    side = [(320, 300, 'c'), (296, 420), (266, 540), (226, 660), (192, 780), (176, 880, 'c')]
    hem = [(176, 880, 'c'), (250, 916), (360, 936), (500, 942)]
    ruffle(hem + mir(hem)[-2::-1], [(x, v + 26) for x, v, *_ in hem + mir(hem)[-2::-1]], 24, 9, W, WS, WL, 2.4)
    with shape(side + hem[1:] + mir(hem)[-2:0:-1] + mir(side)[::-1], NV, NVL, 3.4):
        for q in (lambda p: p, mir):
            fill(sp(q([(330, 300), (306, 480), (262, 680), (232, 940), (290, 940), (300, 700), (340, 480)])), NVS)
            ink(q([(296, 470), (252, 620), (212, 800)]), NVH, 10, .5, .5, .7)
        ink([(168, 862), (250, 899), (360, 919), (500, 925), (640, 919), (750, 899), (832, 862)], GO, 7, 0, 0)


c.HATS['wimple'] = wimple
c.HAT_BACKS['wimple'] = veil
c.OUTFITS['saint'] = dict(feet=[boots], body=[petticoat, skirt, bodice, cincture], gloves=[sleeves], arms=[cape, collar], fan=True, wrist=[cuff_over], hand=Skin, skirt=True,
                          roles={c.shoes: boots, c.underskirt: petticoat, c.overskirt: skirt}, sleeve=Sleeve, cloth=(WS, WL, NVS), dangling=dangling_boots)
