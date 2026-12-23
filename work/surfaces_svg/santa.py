"""着せ替え「サンタ」。赤いドレスとケープに白い毛皮の縁、黒い革帯と金のバックル。髪飾りの「サンタ帽」も、ここで描く。

スカートの外形は claudia.py のドレスと同じ型紙なので、姿勢の変形（お辞儀、浮いた姿）も同じように掛かる。
手袋はドレスと同じ白い長手袋、ブーツは gerbera.py の形を色替えして使う。

import すると claudia.py の OUTFITS に santa が加わる。

python surfaces.py --outfit santa [--hat santa] [番号...]
"""
import math
from contextlib import contextmanager
from pen import *
import claudia as c
import gerbera as g
from claudia import CX, GO, GOH, GOL, Glove, tailored
from gerbera import placed

R, RS, RH, RL = '#C9252F', '#93172A', '#E4555A', '#4E0E1A'
FU, FUS, FUL = '#FFFFFF', '#DCD5E4', '#8C7F95'  # 毛皮
BK, BKH = '#2B2430', '#5A4F62'  # 革帯
HO, HOS = '#2F7D46', '#1C5230'  # 柊


@contextmanager
def recolored(**colors):
    """with の中だけ、gerbera.py の色を替える。"""
    keep = {k: getattr(g, k) for k in colors}
    for k, v in colors.items():
        setattr(g, k, v)
    yield
    for k, v in keep.items():
        setattr(g, k, v)


BOOTS = dict(W='#5B3A2C', WS='#3F261C', WD='#2E1A13', WL='#24130D', NVL='#24130D', OR='#EDBE66', ORS='#B9822F')


def boots(at=(462, 538)):
    with recolored(**BOOTS):
        g.boots(at)


def dangling_boots(shapes):
    with recolored(**BOOTS):
        g.dangling_boots(shapes)


def fur(path, w, closed=False):
    """毛皮の縁。通過点に沿って、もこもこの丸を並べる。"""
    p = sample(path, closed)
    n = max(3, round(sum(math.dist(a, b) for a, b in zip(p, p[1:])) / (w * .52)))
    p = resample(p, n)
    r = [w / 2 * (1 + .13 * math.sin(i * 2.6)) for i in range(n + 1)]
    off = [w * .09 * (1 if i % 2 else -1) for i in range(n + 1)]
    for dx, dy, k, col in ((0, 0, 2.3, FUL), (0, 0, 0, FUS), (-w * .05, -w * .11, -w * .07, FU)):
        for (x, y), q, o in zip(p, r, off):
            emit(f'<circle cx="{x + dx:.1f}" cy="{y + dy + o:.1f}" r="{max(1, q + k):.1f}" fill="{col}"/>')


def flake(x, y, r, col=GO):
    """雪の結晶。"""
    x, y = placed(x, y)
    for i in range(6):
        t = math.radians(60 * i + 30)
        a, b = math.cos(t), math.sin(t)
        emit(f'<path d="M{x:.1f} {y:.1f}L{x + r * a:.1f} {y + r * b:.1f}" stroke="{col}" stroke-width="{r * .17:.1f}" stroke-linecap="round"/>')
        for s in (-1, 1):
            u = t + s * math.radians(48)
            px, py = x + r * .55 * a, y + r * .55 * b
            emit(f'<path d="M{px:.1f} {py:.1f}L{px + r * .34 * math.cos(u):.1f} {py + r * .34 * math.sin(u):.1f}" stroke="{col}" stroke-width="{r * .14:.1f}" stroke-linecap="round"/>')


def holly(x, y, k=1):
    """柊の葉と赤い実。"""
    for a in (200, -20):
        t = math.radians(a)
        p = []
        for u, v in ((0, 0), (.22, .3), (.34, .16), (.5, .42), (.64, .18), (.8, .3), (1, 0), (.8, -.3), (.64, -.18), (.5, -.42), (.34, -.16), (.22, -.3)):
            p.append((x + k * 44 * (u * math.cos(t) - v * math.sin(t)), y + k * 44 * (u * math.sin(t) + v * math.cos(t))))
        emit(f'<path d="{poly(p)}" fill="{HO}" stroke="{HOS}" stroke-width="{2.4 * k:.1f}" stroke-linejoin="round"/>')
        ink([(x, y), (x + k * 36 * math.cos(t), y + k * 36 * math.sin(t))], HOS, 2.6 * k, .1, .5)
    for dx, dy in ((-7, 5), (8, 6), (1, -6)):
        emit(f'<circle cx="{x + dx * k:.1f}" cy="{y + dy * k:.1f}" r="{8 * k:.1f}" fill="#E8333D" stroke="{RL}" stroke-width="{2 * k:.1f}"/>')
        emit(f'<circle cx="{x + (dx - 2.5) * k:.1f}" cy="{y + (dy - 2.5) * k:.1f}" r="{2.4 * k:.1f}" fill="#FFD0CC"/>')


def unwarped(x, y, f, *a):
    """布の補正を位置だけに掛けて描く。"""
    x, y = placed(x, y)
    keep, warp[0], pose[0] = (warp[0], pose[0]), None, None
    f(x, y, *a)
    warp[0], pose[0] = keep


# ---------------------------------------------------------------- スカート
SIDE = [(430, 758, 'c'), (402, 780), (370, 830), (320, 915), (262, 1015), (205, 1130), (160, 1255), (128, 1385, 'c')]
HEM = [(128, 1385), (240, 1424), (370, 1440), (CX, 1444), (627, 1440), (757, 1424), (869, 1385)]


@tailored
def petticoat():
    ruffle([(150, 1370), (240, 1412), (350, 1425), (500, 1425), (650, 1425), (752, 1412), (847, 1370)],
           [(150, 1424), (240, 1466), (350, 1474), (500, 1470), (650, 1474), (757, 1466), (847, 1424)], 22, 10, '#FFF9F0', '#E6D9D3', '#8D7364')


@tailored
def skirt():
    right = mir(SIDE, CX)[::-1]
    with shape(SIDE + [HEM[1], HEM[2], HEM[3], HEM[4], HEM[5]] + right, R, RL, 3):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            for z in ([(424, 780), (300, 1060), (190, 1440), (236, 1440), (330, 1080)], [(446, 790), (380, 1080), (330, 1450), (372, 1450), (404, 1090)], [(410, 770), (240, 1040), (120, 1400), (150, 1420), (262, 1060)]):
                fill(sp(q([z[0] + ('c',)] + z[1:])), RS, .75)
            ink(q([(372, 900), (290, 1130), (246, 1360)]), RH, 15, .5, .5, .6)
            ink(q([(452, 880), (430, 1100), (418, 1350)]), RH, 11, .5, .5, .5)
        for x, y, r in ((CX, 1330, 31), (398, 1296, 22), (598, 1296, 22), (298, 1322, 27), (698, 1322, 27), (214, 1272, 19), (782, 1272, 19), (448, 1222, 14), (548, 1222, 14), (340, 1206, 15), (656, 1206, 15)):
            flake(x, y, r, '#F6CE72')
    folds = c.now['look'].get('folds')
    if folds:
        keep, warp[0] = warp[0], None
        folds()
        warp[0] = keep
    fur(HEM, 46)


# ---------------------------------------------------------------- 胴とケープ
@tailored
def bodice():
    B = [(462, 516, 'c'), (430, 526), (404, 541), (396, 580), (402, 650), (414, 700), (429, 745), (428, 792, 'c')]
    with shape(B + [(CX, 806)] + mir(B, CX)[::-1], R, RL, 2.8):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(390, 560), (420, 600), (430, 680), (444, 740), (444, 810), (390, 800)])), RS, .8)
            ink(q([(462, 670), (464, 720), (470, 760)]), RH, 7, .5, .5, .6)
    for y in (686, 716):
        unwarped(CX, y, pompon, 10)
    belt = [(425, 748, 'c'), (460, 755), (CX, 757), (536, 755), (571, 748, 'c')]
    low = [(x, y + 34) + tuple(k) for x, y, *k in belt]
    with shape(belt + low[::-1], BK, '#0F0B12', 2.8):
        ink([(432, 758), (CX, 766), (564, 758)], BKH, 5, .3, .3)
    unwarped(CX, 773, buckle)


def buckle(x, y):
    for col, w in ((GOL, 13), (GO, 8.5), (GOH, 2.5)):
        emit(f'<rect x="{x - 23:.1f}" y="{y - 19:.1f}" width="46" height="38" rx="5" fill="none" stroke="{col}" stroke-width="{w}"/>')
    ink([(x - 20, y), (x + 8, y)], GOL, 7, 0, 0)
    ink([(x - 20, y), (x + 8, y)], GO, 4, 0, 0)


def pompon(x, y, r):
    for k, col in ((2.2, FUL), (0, FUS)):
        emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + k}" fill="{col}"/>')
    emit(f'<circle cx="{x - r * .15:.1f}" cy="{y - r * .18:.1f}" r="{r * .8:.1f}" fill="{FU}"/>')


def cape_half():
    hem = [(324, 634, 'c'), (346, 654), (384, 662), (424, 652), (456, 624), (484, 578, 'c')]
    with shape([(466, 518, 'c'), (430, 524), (400, 536), (366, 558), (340, 594)] + hem + [(494, 536, 'c')], R, RL, 2.8):
        fill(sp([(490, 520), (456, 560), (434, 600), (420, 660), (450, 650), (500, 560)]), RS, .8)
        fill(sp([(384, 545), (366, 590), (362, 664), (386, 668), (384, 600)]), RS, .7)
        ink([(412, 548), (402, 590), (402, 630)], RH, 9, .5, .5, .6)
    fur(hem, 25)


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
    """毛皮の襟と、柊、金の鈴。"""
    fur([(458, 516), (478, 526), (501, 530), (524, 526), (545, 515)], 25)
    unwarped(502, 542, holly, .8)
    unwarped(502, 572, bell, 15)


def bell(x, y, r):
    emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + 2.4}" fill="{GOL}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{GO}"/>')
    emit(f'<circle cx="{x - r * .35:.1f}" cy="{y - r * .4:.1f}" r="{r * .3:.1f}" fill="{GOH}"/>')
    ink([(x - r, y + r * .15), (x, y + r * .3), (x + r, y + r * .15)], GOL, 3.4, 0, 0)
    ink([(x, y + r * .35), (x, y + r)], GOL, 4, 0, .2)


# ---------------------------------------------------------------- サンタ帽。先が画面左へ折れて垂れる
def hat():
    cone = [(372, 226, 'c'), (378, 176), (408, 130), (452, 104), (500, 100), (548, 116), (590, 154), (616, 196), (628, 232, 'c'), (560, 196), (500, 188), (436, 196)]
    flop = [(462, 104, 'c'), (420, 104), (376, 122), (338, 158), (314, 206), (308, 240, 'c'), (330, 246, 'c'), (346, 214), (372, 184), (404, 166), (440, 160, 'c')]
    with shape(cone, R, RL, 3):
        fill(sp([(560, 110), (584, 170), (590, 230), (650, 240), (620, 150)]), RS, .8)
        fill(sp([(372, 226), (430, 186), (500, 176), (570, 186), (628, 232), (628, 200), (560, 168), (500, 160), (436, 168), (376, 200)]), RS, .6)
        ink([(486, 118), (524, 126), (558, 152)], RH, 10, .5, .5, .6)
    with strand(flop, (flop[:6], flop[6:]), R, RL, 3.4):
        fill(sp([(440, 170), (396, 160), (356, 186), (330, 250), (350, 250), (450, 190)]), RS, .8)
        ink([(430, 116), (384, 132), (348, 166), (328, 206)], RH, 9, .5, .5, .6)
    pompon(316, 254, 25)
    fur([(362, 256), (384, 222), (430, 200), (500, 192), (568, 200), (614, 222), (638, 254)], 42)


c.HATS['santa'] = hat
c.OUTFITS['santa'] = dict(feet=[boots], body=[petticoat, skirt, bodice], gloves=[c.gloves], arms=[cape, collar], fan=True, hand=Glove, skirt=True,
                          roles={c.shoes: boots, c.underskirt: petticoat, c.overskirt: skirt}, cloth=(RS, RL, '#E6D9D3'), dangling=dangling_boots)
