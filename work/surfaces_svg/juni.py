"""着せ替え「十二単」。雛人形の女雛を兼ねる。

公爵家の橙の唐衣（からぎぬ）を、萌黄の表着（うわぎ）の上に羽織る。その下に、紅から白へ重ねた五衣（いつつぎぬ）、いちばん下に緋の長袴。
十二単らしく見せる要は、次の四つ。柄は控えめにする。
  - 前を閉じた表着が、膝のあたりから左右に分かれて（襟から斜めに下りた上前の縁が、角を作って水平に折れ、そこから裾が開く）、床へ大きく広がる。重ねの色は、その縁に並べる（layered）
  - 唐衣は腰までの短い上着で、前を合わせずに羽織る。首の後ろから裾まで、幅広の折り返し襟が続く。袖は無地に近くして、重ねの色を描かない。長く垂れて手の甲までかぶさり、指先だけが覗く（drape）。重ねの色は襟と裾に任せる
  - 後ろへ引いた白い裳と、赤い糸を通した飾り紐（引腰）が、両脇に見える
  - 前に垂らした白い紐（小腰）
頭には何も足さない。女雛の天冠の代わりは、ティアラが務める。

広い袖は furisode.py の袖の形を借り、袂を短く、広く、丸くする。裾は引きずるので、お辞儀では袖を持つ（slim）。

import すると claudia.py の OUTFITS に juni が加わる。

python surfaces.py --outfit juni [番号...]
"""
import math
from contextlib import contextmanager
from pen import *
import claudia as c
import furisode as fu
from claudia import CX, GO, GOH, GOL, Skin, tailored
from gerbera import both, placed, unposed

K, KS, KH, KL = '#E98540', '#BF5D22', '#F9B071', '#5A2410'  # 唐衣
UW, UWS, UWH, UWL = '#A9CF73', '#7FAA4E', '#CDE7A0', '#2F4A1E'  # 表着
HK, HKS, HKH, HKL = '#D23B32', '#9F2329', '#EC6A55', '#4F0E16'  # 長袴
MO, MOS, MOL = '#FFFAF0', '#E3D8DC', '#8D7364'  # 裳、白い小袖
# 重ねの色目。上から順に (色, 幅)
KASANE = [('#FFF7EC', 9), ('#F6A9B4', 9), ('#E4607A', 9), ('#B9243F', 11)]

@contextmanager
def sleeved():
    """with の中だけ、furisode.py の袖を、十二単の袖にする。"""
    new = dict(R=K, RS=KS, RH=KH, RL=KL, DEEP=K, D=262, WIDE=62, LONG=drape, blossoms=lambda x, y, k=1: crests(((x - 14 * k, y - 142, 21),)))
    keep = {k: getattr(fu, k) for k in new}
    for k, v in new.items():
        setattr(fu, k, v)
    yield
    for k, v in keep.items():
        setattr(fu, k, v)


def layered(path, colors, line='#4A1A16'):
    """縁に沿って、重ねの色を内側へ順に並べる。colors は内側（上の衣）から縁へ。面で切り抜いた中で使う（縁の外側の半分は捨てられる）。"""
    d = sp(path, False)
    k = sum(w for _, w in colors)
    for col, w in colors:
        emit(f'<path d="{d}" fill="none" stroke="{line}" stroke-width="{2 * k + 3:.1f}" stroke-linejoin="miter"/>')
        emit(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{2 * k:.1f}" stroke-linejoin="miter"/>')
        k -= w


def drape(P, Q):
    """手の甲までかぶさる袖の先。手を描いたあとに重ねるように、描き方を now['cuffs'] に入れる。"""
    mid = lambda k: ((P[k][0] + Q[k][0]) / 2, (P[k][1] + Q[k][1]) / 2)
    (x0, y0), (x1, y1) = mid(-6), mid(-1)
    l = math.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / l, (y1 - y0) / l

    def tip(p, k):
        # 口へ向けて、わずかに広がる
        return p[0] + ux * k + (p[0] - x1) * .16, p[1] + uy * k + (p[1] - y1) * .16

    def f():
        a, b = [*P[-7:], tip(P[-1], 46)], [*Q[-7:], tip(Q[-1], 46)]
        m = ((a[-1][0] + b[-1][0]) / 2 + ux * 7, (a[-1][1] + b[-1][1]) / 2 + uy * 7)
        with shape([a[0] + ('c',)] + a[1:-1] + [a[-1] + ('c',), m, b[-1] + ('c',)] + b[-2:0:-1] + [b[0] + ('c',)], K):
            # 影の側は、腕の筒（furisode.py の limb）とそろえる
            c.tone(a, b, *((.76, 1.05) if sum(p[1] for p in Q) > sum(p[1] for p in P) else (-.05, .24)), KS, .7)
        ink(a, KL, 2.8, .7, 0)
        ink(b, KL, 2.8, .7, 0)
        ink([a[-1], m, b[-1]], KL, 3, 0, 0)
        for p, q in ((a, .3), (b, .3)):
            ink([(p[-1][0] * (1 - q) + m[0] * q, p[-1][1] * (1 - q) + m[1] * q), (p[-3][0] * .72 + x1 * .28, p[-3][1] * .72 + y1 * .28)], KS, 5, .05, .7, .8)
    c.now['cuffs'].append(f)


def crest(x, y, r, col=GO, core=None):
    """有職文様の代わりの、薔薇の丸紋。位置だけが布に付いて動く。"""
    x, y = placed(x, y)
    for i in range(5):
        t = math.radians(72 * i - 90)
        emit(f'<circle cx="{x + r * .55 * math.cos(t):.1f}" cy="{y + r * .55 * math.sin(t):.1f}" r="{r * .4:.1f}" fill="{col}"/>')
    emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .3:.1f}" fill="{core or KS}"/><circle cx="{x:.1f}" cy="{y:.1f}" r="{r * .15:.1f}" fill="{col}"/>')
    emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.16:.1f}" fill="none" stroke="{col}" stroke-width="{r * .13:.1f}"/>')


def crests(ps, col=GO, core=None):
    for p in ps:
        crest(*p, col, core)


# ---------------------------------------------------------------- 裾
@tailored
def train():
    """後ろへ引いた白い裳と、赤い糸を通した引腰。表着の両脇に覗く。"""
    for q in (lambda p: p, lambda p: mir(p, CX)):
        with shape(q([(380, 1060, 'c'), (270, 1190), (150, 1290), (44, 1356, 'c'), (74, 1396), (92, 1440, 'c'), (260, 1470), (420, 1470, 'c')]), MO, MOL, 2.8):
            for z in ([(330, 1140), (220, 1290), (110, 1410), (150, 1430), (262, 1310)], [(372, 1160), (300, 1300), (230, 1450), (270, 1450), (330, 1310)]):
                fill(sp(q([z[0] + ('c',)] + z[1:])), MOS)
            ink(q([(290, 1212), (180, 1312), (78, 1376)]), '#C9BDC6', 3, .3, .1)
        # 引腰
        with shape(q([(330, 1150, 'c'), (222, 1258), (84, 1330, 'c'), (100, 1356, 'c'), (240, 1284), (352, 1172, 'c')]), MO, MOL, 2.6):
            for d in (7, 18):
                ink(q([(334 + d * .6, 1152 + d), (226 + d * .6, 1260 + d), (88 + d * .6, 1330 + d)]), '#D8463C', 3.6, 0, 0)


@tailored
def hakama():
    """緋の長袴。表着の割れ目から覗き、床で足を隠す。"""
    with shape([(470, 1040, 'c'), (420, 1200), (366, 1400), (344, 1500, 'c'), (420, 1521), (CX, 1525), (576, 1521), (652, 1500, 'c'), (630, 1400), (576, 1200), (526, 1040, 'c')], HK, HKL, 3):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            for x0, x1 in ((486, 452), (474, 400)):
                fill(sp(q([(x0, 1080, 'c'), ((x0 + x1) / 2, 1300), (x1, 1530, 'c'), (x1 + 24, 1530, 'c'), ((x0 + x1) / 2 + 12, 1300)])), HKS, .8)
                ink(q([(x0 + 4, 1160), ((x0 + x1) / 2 + 20, 1330), (x1 + 36, 1500)]), HKH, 7, .4, .3, .6)
        ink([(CX, 1130), (CX, 1520)], HKS, 9, .2, 0)


def robe():
    """表着と五衣の身頃（画面左）。襟から斜めに下りた縁が、反対側で角を作って水平に折れ、そこから裾が床へ開く。

    左右とも同じ形で、画面右の身頃（上前）を上に重ねる。画面左の身頃の角と斜めの縁は、その下に隠れる。"""
    out_ = [(404, 770, 'c'), (384, 860), (362, 980), (326, 1110), (258, 1250), (160, 1370), (62, 1456, 'c')]
    hem = [(62, 1456, 'c'), (92, 1490), (180, 1510), (290, 1518), (380, 1512, 'c')]
    front = [(380, 1512, 'c'), (400, 1420), (426, 1300), (456, 1136, 'c'), (551, 1136, 'c'), (538, 960), (523, 770, 'c')]
    with shape(out_ + hem[1:] + front[1:], grad([(0, UW), (.75, UW), (1, '#97C062')]), UWL, 3):
        for z in ([(420, 800), (392, 1010), (320, 1200), (190, 1420), (236, 1430), (352, 1220), (412, 1010)], [(462, 820), (444, 1040), (392, 1230), (300, 1450), (336, 1450), (420, 1230), (464, 1040)]):
            fill(sp([z[0] + ('c',)] + z[1:]), UWS, .75)
        ink([(400, 940), (354, 1110), (266, 1270)], UWH, 12, .5, .5, .8)
        for x, y, r in ((420, 1000, 15), (366, 1190, 19), (262, 1376, 22), (388, 1330, 15)):
            crest(x, y, r, '#8DB75A', UW)
        layered([(50, 1440), (62, 1456)] + [p[:2] for p in hem[1:4]] + [(380, 1512, 'c')] + front[1:], KASANE)


@tailored
def robes():
    both(robe)


# ---------------------------------------------------------------- 胴
def cross(bands, ends):
    """打ち合わせた襟。bands は (内側の縁, 外側の縁, 色, 線の色) を、肌に近いものから並べる。画面右から下りる側が上。"""
    for q, end in ((lambda p: p, ends[0]), (lambda p: mir(p, 500), ends[1])):
        inner = [(464, 498), (462, 524), (478, 562), (506, 612), end]
        for a, b, col, line in bands[::-1]:
            # 肩の端では細くする（唐衣の外へはみ出させない）
            e0, e1 = ([(x - w * .9 * k, y + w * .42 * k) for (x, y), k in zip(inner, (.55, .8, 1, 1, 1))] for w in (a, b))
            with shape(q([e0[0] + ('c',)] + e0[1:-1] + [e0[-1] + ('c',), e1[-1] + ('c',)] + e1[-2:0:-1] + [e1[0] + ('c',)]), col, line, 2.2):
                pass


@tailored
def eri():
    """表着の胴と、幾重にも重ねた襟。"""
    B = [(440, 522, 'c'), (404, 540), (394, 600), (398, 700), (404, 790, 'c')]
    with shape(B + mir(B, CX)[::-1] + [(540, 590), (CX, 660, 'c'), (456, 590)], UW, UWL, 2.6):
        for q in (lambda p: p, lambda p: mir(p, CX)):
            fill(sp(q([(380, 640), (440, 690), (448, 800), (380, 800)])), UWS, .8)
    cross([(0, 11, MO, MOL), (10, 19, HK, HKL)] + [(18 + 8 * i, 27 + 8 * i, col, '#6E2030') for i, (col, _) in enumerate(KASANE[::-1][1:])] + [(41, 72, UW, UWL)], ((538, 744), (526, 740)))


@tailored
def karaginu():
    """いちばん上に羽織る、腰までの短い唐衣。前は合わせず、首の後ろから裾まで続く幅広の折り返し襟を見せる。"""
    for q in (lambda p: p, lambda p: mir(p, CX)):
        edge = [(452, 516, 'c'), (440, 570), (438, 660), (440, 780), (432, 956, 'c')]
        body = [(452, 516, 'c'), (404, 537), (390, 580), (388, 680), (382, 800), (352, 934, 'c')]
        # 表着に落ちる影
        ink(q([(x + 7, y + 4) for x, y, *_ in edge]), KL, 15, .3, 0, .26)
        with shape(q(body + edge[::-1]), K, KL, 3):
            fill(sp(q([(380, 560), (404, 640), (402, 780), (384, 960), (340, 960)])), KS, .85)
            layered(q([(348, 934), (436, 957)]), [('#D8463C', 7)], KL)
        # 折り返した襟。裏地の淡い橙に、菱の地紋
        far = [(x - w, y - d) for (x, y, *_), w, d in zip(edge, (24, 32, 33, 33, 33), (-4, 2, 0, 0, 7))]
        with shape(q(edge + [far[-1] + ('c',)] + far[-2:0:-1] + [far[0] + ('c',)]), '#F8BE86', KL, 2.6):
            for y in range(540, 970, 26):
                x = 422 if y > 560 else 430
                for m in (-1, 1):
                    ink(q([(x - 24, y - 24 * m), (x + 24, y + 24 * m)]), KH, 2.6, 0, 0, .9)


@tailored
def cord():
    """前で結んで長く垂らした、白い小腰。赤い糸を二筋通す。"""
    belt = [(404, 748, 'c'), (450, 756), (CX, 758), (546, 756), (592, 748, 'c')]
    with shape(belt + [(x, y + 25) + tuple(r) for x, y, *r in belt][::-1], MO, MOL, 2.8):
        for d in (8, 17):
            ink([(404, 748 + d), (450, 756 + d), (CX, 758 + d), (546, 756 + d), (592, 748 + d)], '#D8463C', 3.6, 0, 0)
    x, y = placed(CX, 772)
    keep, warp[0], pose[0] = (warp[0], pose[0]), None, None
    for k in (-1, 1):
        q = lambda p: [(x + k * u, y + v) + tuple(r) for u, v, *r in p]
        with shape(q([(2, 0, 'c'), (8, 110), (10, 226, 'c'), (36, 222, 'c'), (33, 110), (24, -4, 'c')]), MO, MOL, 2.8):
            for u in (0, 11):
                ink(q([(9 + u * .8, 6), (15 + u, 120), (17 + u, 230)]), '#D8463C', 3.6, 0, 0)
        with shape(q([(0, -8), (20, -20), (42, -17), (50, -2), (42, 13), (20, 15), (0, 8)]), MO, MOL, 2.8):
            fill(sp(q([(-4, 0), (20, 2), (42, 8), (20, 22), (-4, 20)])), MOS)
            ink(q([(8, -5), (24, -11), (40, -9)]), '#D8463C', 3.6, .1, .3)
    emit(f'<rect x="{x - 10:.1f}" y="{y - 12:.1f}" width="20" height="24" rx="5" fill="{MO}" stroke="{MOL}" stroke-width="2.3"/>')
    warp[0], pose[0] = keep


# ---------------------------------------------------------------- 袖
def borrowed(f_):
    def g(*a, **k):
        with sleeved():
            f_(*a, **k)
    return g


TUBE_L = [(400, 541, 'c'), (374, 558), (350, 604), (335, 655), (324, 706), (310, 752), (292, 800), (270, 850), (250, 910), (236, 966, 'c'), (274, 982), (322, 990, 'c'), (350, 920), (380, 850), (396, 800), (406, 740), (412, 660), (416, 600, 'c')]
BAG_L = [(306, 770, 'c'), (268, 850), (240, 940), (228, 1030), (228, 1100), (246, 1146), (300, 1164), (356, 1160), (386, 1144, 'c'), (390, 1060), (394, 940), (398, 800, 'c')]


def shade_l():
    fill(sp([(414, 590), (404, 680), (396, 760), (376, 820), (340, 905), (420, 905), (440, 600)]), KS, .8)
    for z in ([(392, 750), (372, 760), (352, 758)], [(388, 772), (366, 786), (346, 786)]):
        ink(z, KL, 2.4, .1, .7)
    ink([(366, 590), (346, 660), (332, 720)], KH, 9, .4, .5, .7)


@borrowed
def sleeve_down():
    """下ろした腕。袖は手の後ろへ下がり、口は手の甲までかぶさる。袖、腕、筒の順に描く。"""
    if not c.now.get('hand only'):
        def inside():
            fill(sp([(380, 860), (366, 1000), (362, 1180), (420, 1180), (420, 800)]), KS, .8)
            ink([(300, 960), (292, 1050), (300, 1130)], KS, 11, .5, .4, .7)
            crest(336, 1072, 21)
        fu.merged([BAG_L], K, inside)
        # 口の内側
        fill(sp([(254, 940), (250, 984), (268, 1004), (300, 1006), (322, 986), (330, 950)]), KL)
        c.arm_down(Skin, bare=True)
    with strand(TUBE_L, (TUBE_L[:10], TUBE_L[9:12], TUBE_L[11:]), K, KL, 2.8):
        shade_l()
        for z in ([(258, 974), (266, 930), (284, 886)], [(300, 986), (312, 940), (330, 896)]):
            ink(z, KS, 6, .05, .7, .85)


@borrowed
def sleeve_up():
    """曲げた腕。袖は前腕の下へ下がる。"""
    tube = [(596, 541, 'c'), (624, 558), (648, 604), (661, 655), (668, 700), (678, 726), (696, 740), (716, 748, 'c'), (724, 794), (722, 848, 'c'), (684, 848), (650, 838), (604, 800), (590, 740), (584, 660), (580, 600, 'c')]
    bag = [(590, 740, 'c'), (590, 860), (594, 980), (606, 1070), (650, 1098), (706, 1094), (742, 1064), (750, 1000), (740, 920), (722, 846, 'c'), (700, 760, 'c')]

    def inside():
        fill(sp([(580, 620), (596, 720), (612, 790), (616, 1000), (618, 1120), (570, 1120), (570, 620)]), KS, .8)
        fill(sp([(606, 800), (650, 838), (724, 846), (730, 874), (650, 870), (600, 830)]), KS, .8)
        for z in ([(654, 734), (640, 746), (622, 746)], [(656, 752), (640, 766), (620, 764)]):
            ink(z, KL, 2.4, .1, .7)
        ink([(640, 604), (652, 660), (658, 700)], KH, 9, .4, .5, .7)
        ink([(694, 900), (704, 980), (696, 1060)], KS, 11, .5, .4, .7)
        crest(652, 1004, 21)
        for z in ([(717, 768), (700, 766), (680, 756)], [(721, 822), (700, 818), (676, 804)]):
            ink(z, KS, 6, .05, .7, .85)
    fu.merged([bag, tube], K, inside)


def cuff_over():
    """曲げた腕の袖口。握った手を描いたあとに、手首へかぶせ直す。"""
    keep, pose[0] = pose[0], c.now['worn']
    i = nid('c')
    defs.append(f'<clipPath id="{i}"><path d="M600 778H655L676 742L690 730H730V850H600Z"/></clipPath>')
    emit(f'<g clip-path="url(#{i})">')
    sleeve_up()
    emit('</g>')
    pose[0] = keep


class Sleeve:
    """腕を曲げた姿の袖。"""
    down, up = staticmethod(sleeve_down), staticmethod(sleeve_up)
    upper, elbow, limb = (staticmethod(borrowed(getattr(fu.Sleeve, k))) for k in ('upper', 'elbow', 'limb'))


@unposed
def socks(shapes):
    """宙に浮いた足。白い襪（しとうず）。"""
    for o, _, _ in shapes:
        cx, by = sum(p[0] for p in o) / len(o), max(p[1] for p in o)
        with shape([(cx - 24, 1370, 'c'), (cx - 24, by - 60), (cx - 25, by - 28), (cx - 13, by - 2), (cx, by + 2), (cx + 13, by - 2), (cx + 25, by - 28), (cx + 24, by - 60), (cx + 24, 1370, 'c')], MO, MOL, 2.8):
            fill(sp([(cx + 8, 1370), (cx + 14, by - 40), (cx + 4, by + 4), (cx + 40, by + 4), (cx + 40, 1370)]), MOS)


def feet(at=()):
    """立っているときの足は、裾にすべて隠れる。"""


c.OUTFITS['juni'] = dict(feet=[feet], body=[train, hakama, robes, eri, cord, karaginu], gloves=[lambda: (sleeve_down(), sleeve_up())], arms=[], fan=True, wrist=[cuff_over], hand=Skin, skirt=True, slim=True, long=True,
                         roles={c.shoes: feet}, sleeve=Sleeve, dangling=socks)
