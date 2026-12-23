"""クローディアが扇の代わりに持つ物の続き（fans.py の FANS に足す）。

描き方と引数の決まりは fans.py と同じ。棒の先に付いた物は wand、扇形に開く物は polar を使う。
  トランプ、シャワーヘッド、クジャクの尾羽、分度器、十徳ナイフ、噴水、ラバーカップ、しゃもじ、
  ペイントローラー、卓球ラケット、マラカス、風見鶏
"""
from pen import *
import claudia as c
from claudia import GO, GOH, GOL
from fans import SL, SLH, SLL, SLS, polar, spot, upright, wand

VT, VTH, VTL = '#5B4691', '#8D78C4', '#281B3B'  # 公爵家の紫
WD, WDS, WDH, WDL = '#D9A566', '#B27C42', '#F3D09B', '#6B4320'  # 木
WA, WAH, WAL = '#8FD0F2', '#E8F8FF', '#3D84B4'  # 水


def oval(x, y, rx, ry, col, line=None, w=2.4, op=1):
    emit(f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(rx)}" ry="{f(ry)}" fill="{col}"' + (f' stroke="{line}" stroke-width="{w}"' if line else '') + (f' opacity="{op}"' if op < 1 else '') + '/>')


def turned(x, y, deg, draw, k=1):
    """原点を (x, y) へ運び、右へ deg 度倒して描く。"""
    emit(f'<g transform="translate({f(x)} {f(y)}) rotate({f(deg)}) scale({k:.3f})">')
    draw()
    emit('</g>')


def rod(x, y0, y1, w, col, shade, hi, line):
    """まっすぐな棒。"""
    with shape([(x - w, y0, 'c'), (x + w, y0, 'c'), (x + w, y1, 'c'), (x - w, y1, 'c')], col, line, 3):
        fill(poly([(x + w * .3, y0 - 9), (x + w + 4, y0 - 9), (x + w + 4, y1 + 9), (x + w * .3, y1 + 9)]), shade)
        ink([(x - w * .5, y0 + 4), (x - w * .5, y1 - 4)], hi, w * .45, .1, .1)


def drop(x, y, r, deg=0):
    """しずく。deg は、尖った先の傾き。"""
    turned(x, y, deg, lambda: fill(sp([(0, -r * 1.7, 'c'), (r, 0), (0, r), (-r, 0)]), WA, 1, f'stroke="{WAL}" stroke-width="1.8" stroke-linejoin="round"'))


# ---------------------------------------------------------------- トランプ。ババ抜きの持ち方で、こちらには裏が見える。1 枚だけ、取ってほしそうに高い
CW, CH = 34, 104  # 札の幅の半分と、高さ


def box(w, top, bottom, r=7):
    return sp([(-w, top + r), (-w + r, top), (w - r, top), (w, top + r), (w, bottom - r), (w - r, bottom), (-w + r, bottom), (-w, bottom - r)])


def card_back():
    """下の端の中央が原点。"""
    with shape(None, '#FFFDF8', '#5A4650', 2.8, d=box(CW, -CH, 0)):
        with shape(None, '#A92B3C', '#6E1522', 1.6, d=box(CW - 8, -CH + 8, -8, 4)):
            for i in range(-6, 12):
                for m in (-1, 1):
                    ink([(-30, -i * 15), (30, -i * 15 - m * 60)], '#E58A8C', 1.7, 0, 0, .75)
            oval(0, -CH / 2, 13, 17, '#FFF3E6', '#6E1522', 2)
            spot((0, -CH / 2), 6.5, '#A92B3C')


def card_joker():
    with shape(None, '#FFFDF8', '#5A4650', 2.8, d=box(CW, -CH, 0)):
        for x, y in ((-23, -CH + 17), (23, -17)):
            fill(poly([(x, y - 9), (x + 6, y), (x, y + 9), (x - 6, y)]), '#A92B3C')
        # 二股の帽子の道化
        with shape([(-15, -48, 'c'), (-24, -66), (-23, -77, 'c'), (-10, -76), (0, -66, 'c'), (10, -76), (23, -77, 'c'), (24, -66), (15, -48, 'c')], VT, VTL, 2.2):
            fill(poly([(0, -90), (30, -90), (30, -40), (0, -40)]), '#C9402F')
        for m in (-1, 1):
            spot((m * 23, -75), 4.6, GO, GOL, 1.5)
        oval(0, -40, 13.5, 13, '#FFE9DA', '#5A4650', 2)
        for m in (-1, 1):
            spot((m * 5, -42), 2.2, '#3A2A33')
        ink([(-7, -36), (0, -31), (7, -36)], '#A92B3C', 3, .2, .2)
        with shape([(-17, -26, 'c'), (17, -26, 'c'), (11, -15, 'c'), (5, -22, 'c'), (0, -12, 'c'), (-5, -22, 'c'), (-11, -15, 'c')], GO, GOL, 1.8):
            pass


def cards(cx, cy, a0, a1, R):
    mid, k = (a0 + a1) / 2, R / 152
    for i, a in enumerate((-46, -23, 0, 23, 46)):
        P = polar(cx, cy, mid - a)
        x, y = P(0, (50 if i == 3 else 22) * k)
        turned(x, y, 90 - mid + a, card_back, k * 1.04)


@upright
def cards_closed(L):
    """引いてしまった 1 枚。"""
    turned(4, -L + 118, 9, card_back)
    turned(-4, -L + 108, -4, card_joker)


# ---------------------------------------------------------------- シャワーヘッド
def shower(L, tail, hosed=True):
    y = 40 - L
    # 蛇腹の管。閉じた形では、腕の向こうから切れ端だけが覗くので描かない
    hose = [(0, tail - 6), (1, tail + 14), (15, tail + 31), (36, tail + 25), (45, tail + 4)]
    if hosed:
        ink(hose, SLL, 17, 0, 0)
        ink(hose, SL, 11, 0, 0)
        for x, v in sample(hose, k=4)[2:]:
            spot((x, v), 2.4, SLS)
    with shape([(-9, tail - 4, 'c'), (-11, 0), (-9, y + 36), (-20, y + 20, 'c'), (20, y + 20, 'c'), (9, y + 36), (11, 0), (9, tail - 4, 'c')], '#F2F4F8', SLL, 3):
        fill(poly([(3, y), (24, y), (24, tail + 4), (3, tail + 4)]), '#C5CCD8')
    with shape([(-12, tail - 13, 'c'), (12, tail - 13, 'c'), (11, tail + 3, 'c'), (-11, tail + 3, 'c')], SL, SLL, 2.6):
        ink([(-6, tail - 12), (-6, tail + 2)], SLH, 3, 0, 0)
    # 散水板
    spot((0, y), 41, SL, SLL, 3)
    ink([(-36, y + 6), (-30, y - 20), (-6, y - 37)], SLH, 5, .3, .4)
    spot((0, y), 31.5, '#F7F9FC', SLS, 2)
    for r, n in ((0, 1), (11.5, 6), (22.5, 11)):
        for i in range(n):
            t = 2 * math.pi * i / n + r
            spot((r * math.cos(t), y + r * math.sin(t)), 3, '#54627C')
    for x, v, r, a in ((-52, y - 22, 6.5, 118), (-26, y - 53, 7.5, 152), (12, y - 60, 6.5, 190), (45, y - 40, 7.5, 228)):
        drop(x, v, r, a)


# ---------------------------------------------------------------- クジャクの尾羽
def plume(L, k=1):
    """根元が原点の 1 本。先は真上。"""
    y = -L + 34 * k
    vane = [(0, -L * .2, 'c'), (-13 * k, -L * .5), (-26 * k, y + 14 * k), (-24 * k, y - 16 * k), (0, y - 34 * k), (24 * k, y - 16 * k), (26 * k, y + 14 * k), (13 * k, -L * .5)]
    with shape(vane, '#2E8B57', '#123F33', 2.8):
        for i in range(12):
            v = -L * .24 + (y - 22 * k + L * .24) * i / 11
            for m in (-1, 1):
                ink([(0, v), (m * 16 * k, v - 13 * k), (m * 32 * k, v - 20 * k)], '#7CC465' if i % 2 else '#176046', 2.6, 0, .2, .9)
        oval(0, y, 18 * k, 21 * k, '#D59B32', '#6E4A12', 1.6)
        oval(0, y + 1.5 * k, 13.5 * k, 15.5 * k, '#27B7BE')
        fill(sp([(0, y + 13 * k), (-9 * k, y + 5 * k), (-8 * k, y - 5 * k), (0, y - 3 * k, 'c'), (8 * k, y - 5 * k), (9 * k, y + 5 * k)]), '#1D2C7E')
    ink([(0, 4), (0, y + 18 * k)], '#F1E3B4', 3.6, 0, .4)


def peacock(cx, cy, a0, a1, R):
    mid, k = (a0 + a1) / 2, R / 152
    h = min(abs(a1 - a0) / 2 + 6, 60)
    for q, l in ((.83, .86), (.5, .92), (.17, .92), (1, 1.06), (.67, 1.12), (.33, 1.14), (0, 1.16)):  # 奥の列、手前の列
        for m in (-1, 1) if q else (1,):
            turned(cx, cy, 90 - mid + m * q * h, lambda: plume(R * l, k))


@upright
def peacock_closed(L):
    ink([(0, 48), (0, -L * .5)], '#5E4A1C', 10, .2, 0)
    ink([(0, 46), (0, -L * .5)], '#D9C07A', 5, .2, 0)
    plume(L + 4, 1.05)


# ---------------------------------------------------------------- 分度器: 透けた樹脂の半円
PR, PRL = '#BFEAF0', '#2B7384'


def half(P, r):
    """P の原点を中心にした半円の目盛り板。"""
    ring = lambda q, a=90: P.arc(a, -a, q, 40)
    d = poly(ring(r) + [P.at(r, -13), P.at(-r, -13)]) + poly(ring(r * .52, 84)[::-1])
    emit(f'<path d="{d}" fill="{PR}" fill-rule="evenodd" opacity=".8"/>')
    ink(ring(r * .93), '#FFFFFF', r * .05, .2, .3, .9)
    for i in range(1, 36):
        a = 90 - 5 * i
        l, w = (.27, 4) if i % 6 == 0 else (.18, 2.8) if i % 2 == 0 else (.1, 2)
        ink([P(a, r), P(a, r * (1 - l))], '#C9402F' if i == 18 else PRL, w, 0, 0)
    ink([P.at(-r, 0), P.at(r, 0)], PRL, 2.4, 0, 0)
    emit(f'<path d="{d}" fill="none" stroke="{PRL}" stroke-width="3" stroke-linejoin="round"/>')


def protractor(cx, cy, a0, a1, R):
    half(polar(cx, cy, (a0 + a1) / 2), R * .84)


@upright
def protractor_closed(L):
    """直線の辺を立てて、角を口元に当てる。"""
    half(polar(0, -L / 2 + 6, 0), L / 2 + 6)


# ---------------------------------------------------------------- 十徳ナイフ。柄の先の軸から、道具が扇形に開く
RD, RDS, RDH, RDL = '#C4283A', '#8E1526', '#F08A88', '#3E0A14'


def t_blade(l):
    with shape([(-9, 0, 'c'), (-10, -l * .7), (4, -l, 'c'), (9, -l * .6), (9, 0, 'c')], SL, SLL, 2.6):
        fill(poly([(-14, 0), (-14, -l), (-3, -l), (-3, 0)]), SLH)
    ink([(4.5, -l * .72), (4.5, -l * .45)], SLL, 2.4, .2, .2)


def t_saw(l):
    n = 8
    teeth = [(8 + (5 if i % 2 else 0), -l * .25 - l * .7 * i / (2 * n)) for i in range(2 * n + 1)]
    with shape(None, SLS, SLL, 2.4, d=poly([(-7, 0), (-7, -l), (8, -l), *teeth[::-1], (8, 0)])):
        ink([(-3, -4), (-3, -l + 4)], SLH, 3.4, 0, 0)


def t_scissors(l):
    for m in (-1, 1):
        turned(0, -l * .45, m * 11, lambda: fill(sp([(-m * 2, 6, 'c'), (m * 7, 0), (m * 5, -l * .3), (-m * 1, -l * .56, 'c'), (-m * 3, -l * .3)]), SL if m < 0 else SLH, 1, f'stroke="{SLL}" stroke-width="2.2" stroke-linejoin="round"'))
    with shape([(-8, 0, 'c'), (-8, -l * .45), (0, -l * .54), (8, -l * .45), (8, 0, 'c')], SL, SLL, 2.4):
        pass
    spot((0, -l * .42), 3.2, SLL)


def t_screw(l):
    """コルク抜き。"""
    ink([(0, 0), (0, -l * .38)], SLL, 9, 0, 0)
    pts = [(9 * math.sin(i * math.pi / 5), -l * .34 - l * .66 * i / 35) for i in range(36)]
    ink(pts, SLL, 8.6, 0, .1, raw=True)
    ink(pts, SLH, 3.8, 0, .1, raw=True)


def t_driver(l):
    with shape([(-7, 0, 'c'), (-7, -l * .62, 'c'), (-9, -l * .74), (-7, -l, 'c'), (7, -l, 'c'), (9, -l * .74), (7, -l * .62, 'c'), (7, 0, 'c')], SL, SLL, 2.4):
        ink([(-2, -4), (-2, -l + 4)], SLH, 3.4, 0, 0)


def t_spoon(l):
    rod(0, -l * .55, 0, 4.5, SL, SLS, SLH, SLL)
    oval(0, -l * .76, 13.5, l * .25, SL, SLL, 2.4)
    oval(1, -l * .74, 8.5, l * .17, SLS)
    ink([(-7, -l * .68), (-7, -l * .85), (0, -l * .95)], SLH, 3, .3, .4)


def handle(top, bottom):
    with shape(None, RD, RDL, 3, d=box(16, top, bottom, 15)):
        fill(poly([(6, top - 4), (20, top - 4), (20, bottom + 4), (6, bottom + 4)]), RDS)
        ink([(-9.5, top + 12), (-9.5, bottom - 12)], RDH, 4, .2, .2)
    for v in (top + 12, bottom - 12):
        spot((0, v), 4.2, SLH, SLL, 1.8)


def knife(L, tail):
    k = L / 170
    y = -34 * k
    for a, t, l in ((-88, t_driver, 74), (88, t_screw, 78), (-59, t_saw, 104), (59, t_spoon, 104), (30, t_scissors, 118), (-29, t_blade, 134)):
        turned(0, y, a, lambda: t(l * k))
    turned(0, y, 0, lambda: t_driver(98 * k))
    handle(y - 14, tail)


@upright
def knife_closed(L):
    """畳んで、匙だけを出す。"""
    turned(0, -76, 0, lambda: t_spoon(L - 70))
    handle(-92, 48)


# ---------------------------------------------------------------- 噴水: 大理石の二段の水盤。柱を握る
MA, MAS, MAL = '#F3EFE9', '#CFC6C2', '#6E6270'


def basin(y, w, h):
    """水をたたえた皿。y は縁の高さ。"""
    with shape([(-w, y, 'c'), (-w * .82, y + h * .55), (-w * .2, y + h), (w * .2, y + h), (w * .82, y + h * .55), (w, y, 'c')], MA, MAL, 2.8):
        fill(sp([(w * .15, y), (w * .3, y + h * .6), (0, y + h + 5), (w * 1.2, y + h + 5), (w * 1.2, y - 5)]), MAS)
    oval(0, y, w, w * .17, MA, MAL, 2.6)
    oval(0, y, w * .86, w * .11, WA, WAL, 1.6)


def jet(pts, w):
    ink(pts, WAL, w + 4, .1, .3)
    ink(pts, WA, w, .1, .3)
    ink(pts, WAH, w * .4, .2, .4)


def fountain(L, tail):
    k = L / 170
    low, up = -48 * k, -96 * k
    with shape([(-9, low + 14, 'c'), (-7, 0), (-10, tail - 12), (-22, tail - 4, 'c'), (-22, tail + 8, 'c'), (22, tail + 8, 'c'), (22, tail - 4, 'c'), (10, tail - 12), (7, 0), (9, low + 14, 'c')], MA, MAL, 3):
        fill(poly([(2, low), (30, low), (30, tail + 12), (2, tail + 12)]), MAS)
    basin(low, 66 * k, 26 * k)
    rod(0, up + 10 * k, low, 6 * k, MA, MAS, '#FFFFFF', MAL)
    # 上の皿から下の皿へ落ちる水
    for m in (-1, 1):
        for u, w in ((36, 6), (24, 4.5)):
            jet([(m * u * k, up), (m * (u + 9) * k, up + 14 * k), (m * (u + 12) * k, low - 1)], w * k)
    basin(up, 38 * k, 18 * k)
    # 噴き上がって、左右へ開く水
    top = -L - 6
    for m in (-1, 1):
        jet([(m * 2, up - 2), (m * 9 * k, top + 24 * k), (m * 27 * k, top + 12 * k), (m * 41 * k, top + 34 * k), (m * 46 * k, top + 58 * k)], 7 * k)
        jet([(m * 1, up - 2), (m * 5 * k, top + 36 * k), (m * 15 * k, top + 28 * k), (m * 23 * k, top + 54 * k)], 5.5 * k)
    jet([(0, up), (0, up - 30 * k), (0, top)], 11 * k)
    for x, v, r in ((-17, top - 1, 5), (17, top - 3, 5), (0, top - 13, 5.5)):
        drop(x * k, v, r * k)


# ---------------------------------------------------------------- ラバーカップ
def plunger(L, tail):
    y = 64 - L
    rod(0, y - 4, tail + 8, 8, WD, WDS, WDH, WDL)
    G, GS, GH, GD = '#C6492F', '#8E2A1C', '#F39A7C', '#40100C'
    with shape([(-12, y + 14, 'c'), (-14, y), (-38, y - 14), (-47, y - 42), (-47, y - 56, 'c'), (47, y - 56, 'c'), (47, y - 42), (38, y - 14), (14, y), (12, y + 14, 'c')], G, GD, 3.2):
        fill(sp([(12, y + 20), (14, y - 4), (26, y - 24), (28, y - 64), (70, y - 64), (60, y + 20)]), GS)
        ink([(-37, y - 50), (-35, y - 28), (-22, y - 13)], GH, 7, .3, .4)
        ink([(-15, y + 3), (0, y + 6), (15, y + 3)], GD, 2.6, .1, .1)
    oval(0, y - 56, 48, 12, G, GD, 3)
    oval(0, y - 56, 38, 7.5, '#5A1510')


# ---------------------------------------------------------------- しゃもじ。飯粒つき
def shamoji(L, tail):
    y = 52 - L
    with shape([(0, y - 54), (-31, y - 40), (-41, y - 4), (-30, y + 34), (-10, y + 60), (-8, 0), (-11, tail - 6), (0, tail + 6), (11, tail - 6), (8, 0), (10, y + 60), (30, y + 34), (41, y - 4), (31, y - 40)], WD, WDL, 3.2):
        fill(sp([(18, y - 60), (26, y - 10), (15, y + 40), (3, y + 70), (4, tail + 10), (30, tail + 10), (60, y + 50), (60, y - 60)]), WDS, .6)
        for u in (-20, -7, 8):
            ink([(u, y - 44), (u * 1.2, y), (u * .5, y + 50)], WDS, 2, .3, .4, .7)
        ink([(-31, y + 8), (-31, y - 20), (-18, y - 42)], WDH, 6, .3, .4)
    # よそいかけのご飯。粒だけだと、縮めたときに穴に見える
    with shape([(-30, y - 6), (-36, y - 24), (-26, y - 45), (-12, y - 57), (2, y - 65), (18, y - 58), (31, y - 43), (35, y - 22), (27, y - 4), (12, y + 3), (-4, y - 2), (-17, y + 4)], '#FFFFFF', '#8A7A70', 3):
        fill(sp([(38, y - 50), (24, y - 20), (0, y - 10), (-34, y - 12), (-30, y + 12), (40, y + 12)]), '#E3DEE2')
        for x, v, a in ((-17, -36, 30), (2, -46, -20), (17, -32, 60), (-4, -26, 0), (-22, -17, -40), (10, -14, 25)):
            turned(x, y + v, a, lambda: oval(0, 0, 8, 4.6, '#FFFFFF', '#B9AEB2', 1.7))


# ---------------------------------------------------------------- ペイントローラー
def roller(L, tail):
    y = 26 - L
    wire = [(0, -26), (0, y + 66), (66, y + 48), (68, y), (44, y)]
    for col, w in ((SLL, 10), (SL, 5.5)):
        emit(f'<path d="{poly(wire, False)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"/>')
    with shape([(-7, -36, 'c'), (7, -36, 'c'), (11, 0), (10, tail), (0, tail + 8), (-10, tail), (-11, 0)], VT, VTL, 3):
        ink([(-5, -26), (-6, tail - 6)], VTH, 4, .1, .2)
        ink([(-14, -26), (14, -26)], GO, 5, 0, 0)
    # 塗料を含んだ筒
    P, PS, PH, PL = '#3F9BDC', '#2670B0', '#B4E0FA', '#143A5E'
    with shape([(-58, y - 21, 'c'), (54, y - 21, 'c'), (59, y), (54, y + 21, 'c'), (34, y + 22), (31, y + 40), (26, y + 22, 'c'), (-22, y + 22, 'c'), (-26, y + 34), (-31, y + 50), (-36, y + 34), (-40, y + 22, 'c'), (-58, y + 21, 'c'), (-63, y)], P, PL, 3):
        fill(poly([(-70, y + 7), (70, y + 7), (70, y + 24), (-70, y + 24)]), PS)
        ink([(-50, y - 11), (44, y - 11)], PH, 7, .1, .2)
    oval(54, y, 5.5, 20, '#F6E7D2', PL, 2.4)


# ---------------------------------------------------------------- 卓球ラケット
def paddle(L, tail):
    y = 52 - L
    with shape([(-9, y + 40, 'c'), (9, y + 40, 'c'), (9, 0), (13, tail, 'c'), (-13, tail, 'c'), (-9, 0)], WD, WDL, 3):
        fill(poly([(3, y), (16, y), (16, tail + 4), (3, tail + 4)]), WDS)
        ink([(-4.5, y + 48), (-6, tail - 6)], WDH, 3.6, .1, .1)
    blade = [(0, y - 52), (-34, y - 40), (-48, y - 4), (-38, y + 30), (-16, y + 47), (-10, y + 62, 'c'), (10, y + 62, 'c'), (16, y + 47), (38, y + 30), (48, y - 4), (34, y - 40)]
    with shape(blade, '#D2303A', '#3E0A14', 3.4):
        fill(sp([(30, y - 60), (32, y - 5), (12, y + 40), (60, y + 50), (70, y - 40)]), '#A31D2C')
        ink([(-37, y + 6), (-36, y - 22), (-20, y - 41)], '#F58E86', 7, .3, .4)
        fill(poly([(-60, y + 33), (60, y + 33), (60, y + 70), (-60, y + 70)]), WD)
        ink([(-60, y + 33), (60, y + 33)], '#3E0A14', 3, 0, 0)
    spot((42, y - 58), 12.5, '#FFFDF6', '#6E6270', 2.6)
    ink([(35, y - 56), (38, y - 65)], '#FFD9A8', 3, .2, .2)


# ---------------------------------------------------------------- マラカス。開いた形では、片手に 2 本
def maraca(L, tail, col, shade, zig, line):
    y = 42 - L
    rod(0, y + 34, tail, 6.5, WD, WDS, WDH, WDL)
    spot((0, tail), 9, WD, WDL, 2.8)
    with shape([(0, y - 43), (-28, y - 30), (-34, y), (-22, y + 28), (-9, y + 44, 'c'), (9, y + 44, 'c'), (22, y + 28), (34, y), (28, y - 30)], col, line, 3.2):
        fill(sp([(20, y - 50), (24, y), (8, y + 50), (50, y + 50), (50, y - 50)]), shade)
        fill(poly([(-40, y - 14), (40, y - 14), (40, y + 14), (-40, y + 14)]), zig)
        emit(f'<path d="{poly([(-40 + 10 * i, y + (9 if i % 2 else -9)) for i in range(9)], False)}" fill="none" stroke="{line}" stroke-width="4.5" stroke-linejoin="round"/>')
        for v in (-14, 14):
            ink([(-40, y + v), (40, y + v)], line, 2.6, 0, 0)
        ink([(-23, y - 20), (-15, y - 32), (-4, y - 37)], '#FFFFFF', 5, .3, .4, .85)


RED = ('#E2453C', '#B02A2C', '#FFD34F', '#4A0E14')
GREEN = ('#36A05F', '#1F7244', '#FFF0C8', '#0E3521')


def maracas(cx, cy, a0, a1, R):
    mid, k = (a0 + a1) / 2, R / 152
    tail = 50 if R > 140 else 40 if R > 130 else 28
    for a, col in ((21, GREEN), (-17, RED)):
        turned(cx, cy, 90 - mid + a, lambda: maraca(R * 1.08, tail, *col))


@upright
def maraca_closed(L):
    maraca(L, 50, *RED)


# ---------------------------------------------------------------- 風見鶏
def vane(L, tail):
    k = L / 170
    I, IH, IL = '#3F4A5C', '#8FA0B8', '#171C28'  # 鉄
    y = -78 * k  # 矢の高さ
    rod(0, y, tail, 5, I, IL, IH, IL)
    spot((0, tail), 8, GO, GOL, 2.4)
    # 方位の腕
    v = -42 * k
    ink([(-42 * k, v), (42 * k, v)], IL, 9, 0, 0)
    ink([(-42 * k, v), (42 * k, v)], IH, 3.4, 0, 0)
    for x in (-44 * k, 0, 44 * k):
        spot((x, v), 7.5, GO, GOL, 2.4)
    # 矢
    ink([(-60 * k, y), (58 * k, y)], IL, 10, 0, 0)
    ink([(-60 * k, y), (58 * k, y)], GO, 5, 0, 0)
    q = lambda *p: [(x * k, y + w * k, *r) for x, w, *r in p]
    for d in (q((-82, 0), (-56, -14), (-56, 14)), q((46, 0), (58, -13), (76, -13), (66, 0), (76, 13), (58, 13))):
        fill(poly(d), GO, 1, f'stroke="{GOL}" stroke-width="2.6" stroke-linejoin="round"')
    # 雄鶏
    for x in (-8, 6):
        ink(q((x, -18), (x, 0)), IL, 6, 0, 0)
    T, TL = '#2C7A74', '#0F302F'
    for a in ((22, -34, 34, -84, 62, -74), (20, -28, 50, -68, 74, -50), (18, -22, 50, -44, 70, -24)):  # 尾
        x0, y0, x1, y1, x2, y2 = a
        d = q((x0 - 10, y0 + 2, 'c'), (x0 + 4, y0 - 26), (x1, y1), (x2, y2, 'c'), (x1 + 6, y1 + 18), (x0 + 6, y0 + 8, 'c'))
        fill(sp(d), T, 1, f'stroke="{TL}" stroke-width="2.6" stroke-linejoin="round"')
    fill(sp(q((-40, -84, 'c'), (-40, -98), (-33, -91, 'c'), (-28, -102), (-23, -92, 'c'), (-14, -98), (-16, -82, 'c'))), '#D93A34', 1, 'stroke="#4A0E14" stroke-width="2.4" stroke-linejoin="round"')
    with shape(q((-44, -70, 'c'), (-39, -84), (-27, -90), (-15, -82), (-10, -62), (6, -48), (26, -40, 'c'), (28, -26), (14, -12), (-6, -9), (-26, -18), (-36, -38), (-37, -56), (-40, -64, 'c')), '#E8A33A', '#4F2A0A', 3):
        fill(sp(q((-20, -6), (6, -14), (30, -30), (40, 0), (-10, 6))), '#B86F1E')
        fill(sp(q((-10, -34, 'c'), (6, -38), (22, -32, 'c'), (10, -20), (-4, -22))), '#B8451F', 1, 'stroke="#4F2A0A" stroke-width="2"')
        ink(q((-31, -40), (-31, -58), (-28, -72)), '#FFDF94', 5, .3, .4)
    fill(poly(q((-42, -77), (-57, -70), (-42, -66))), GOH, 1, f'stroke="{GOL}" stroke-width="2.2" stroke-linejoin="round"')
    fill(sp(q((-40, -65, 'c'), (-34, -58), (-39, -48), (-45, -56))), '#D93A34', 1, 'stroke="#4A0E14" stroke-width="2"')
    spot((-31 * k, y - 77 * k), 3.6, '#1A1216')


c.FANS.update(cards=(cards, cards_closed), shower=(wand(shower)[0], upright(lambda L: shower(L, 40, False))), peacock=(peacock, peacock_closed), protractor=(protractor, protractor_closed),
              knife=(wand(knife)[0], knife_closed), fountain=(wand(fountain)[0], upright(lambda L: fountain(L, 30))), plunger=wand(plunger), shamoji=wand(shamoji), roller=wand(roller),
              paddle=wand(paddle), maracas=(maracas, maraca_closed), vane=wand(vane))
