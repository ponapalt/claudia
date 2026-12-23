"""お盆の上の物の続き（trays.py の TRAYS に足す。trays.py が最後に読み込む）。

ボウリングのピン、金の延べ棒、雪だるま、鳥の巣、富士山、ピラミッド、観覧車、扇風機、樽の海賊、見覚えのあるカニ。
トレイの面の位置と、描いてよい範囲（x が 270 より右で y が 600 より上は顔に掛かる）は trays.py と同じ。
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from pen import *
import anthony as a
from anthony import LN, W, ell, line, oval
from trays import L


def shade(rx, y=806, ry=15):
    """トレイに落ちる影。"""
    ell(228, y, rx, ry, '#3A3C45', 'opacity=".5"')


def glint(x, y, r, col='#FFFFFF'):
    """四方へ伸びる光。"""
    p = [(x + (r if i % 2 == 0 else r * .24) * math.cos(math.pi * i / 4), y + (r if i % 2 == 0 else r * .24) * math.sin(math.pi * i / 4)) for i in range(8)]
    fill(poly(p), col, 1, 'stroke="#D9901E" stroke-width="3.5" stroke-linejoin="round"')


# ---------------------------------------------------------------- ボウリングのピン。4、3、2、1 と奥から並ぶ
def pin(x, y, k, dim):
    """(x, y) は底の中央。"""
    def t(p):
        return [(x + u * k, y + v * k, *r) for u, v, *r in p]
    half = [(-17, 0, 'c'), (-27, -34), (-31, -66), (-22, -104), (-12.5, -134), (-15, -156), (-13, -170), (0, -179)]
    pts = half + [(-u, v, *r) for u, v, *r in half[-2::-1]]
    with shape(t(pts), dim, LN, L):
        fill(sp(t([(8, -185), (4, -134), (12, -80), (6, 6), (40, 6), (40, -185)])), '#B9BCCB', .75)
        for v in (-127, -113):
            line(t([(-26, v), (26, v)]), 8.5 * k, '#D9303C')
        ink(t([(-20, -72), (-18, -48), (-13, -20)]), '#FFFFFF', 7 * k, .3, .4)


def pins():
    shade(162)
    for y, k, xs, dim in ((750, .8, (99, 185, 271, 357), '#D3D6E2'), (770, .82, (142, 228, 314), '#E4E6EF'), (791, .84, (185, 271), '#F1F2F7'), (813, .86, (228,), '#FFFFFF')):
        for x in xs:
            pin(x, y, k, dim)


# ---------------------------------------------------------------- 金の延べ棒。山積みで、光っている
G, GH, GS, GD, GLN = '#F6BE36', '#FFE98A', '#D89220', '#A9690F', '#5C3406'


def ingot(x, y):
    """(x, y) は手前の面の下の中央。上の面と、右の側面が見える。"""
    f0, f1 = [(x - 60, y), (x - 47, y - 46), (x + 41, y - 46), (x + 54, y)], [(x - 47, y - 46), (x - 32, y - 65), (x + 53, y - 65), (x + 41, y - 46)]
    with shape(None, GD, GLN, L, d=poly([(x + 54, y), (x + 41, y - 46), (x + 53, y - 65), (x + 68, y - 20)])):
        pass
    with shape(None, G, GLN, L, d=poly(f0)):
        fill(poly([(x - 60, y), (x - 60, y - 14), (x + 60, y - 14), (x + 60, y)]), GS)
        fill(poly([(x - 34, y - 50), (x - 14, y - 50), (x - 32, y + 4), (x - 52, y + 4)]), GH, .85)
        # 刻印は、公爵家の薔薇のつもりの丸
        ell(x + 10, y - 24, 11, 10, 'none', f'stroke="{GD}" stroke-width="4.5"')
    with shape(None, GH, GLN, L, d=poly(f1)):
        fill(poly([(x - 10, y - 70), (x + 8, y - 70), (x - 6, y - 40), (x - 26, y - 40)]), '#FFFBE0')


def gold():
    emit(f'<ellipse cx="228" cy="706" rx="196" ry="150" fill="{rgrad([(0, "#FFE36A", .8), (.55, "#FFD84A", .34), (1, "#FFD84A", 0)])}"/>')
    # 放射状の光。右上は顔があるので短い
    for t, r in ((180, 176), (202, 172), (226, 166), (248, 158), (270, 150), (292, 116), (316, 124), (338, 158), (0, 176)):
        u = math.radians(t)
        p = [(228 + r_ * math.cos(u + d_), 706 + r_ * .92 * math.sin(u + d_)) for r_, d_ in ((96, -.07), (r, 0), (96, .07))]
        fill(poly(p), '#FFE98A', .9)
    shade(158)
    for x, y in ((112, 808), (228, 810), (344, 808), (168, 746), (286, 746), (226, 684)):
        ingot(x, y)
    for x, y, r in ((186, 616, 30), (92, 742, 22), (346, 690, 26), (262, 774, 17), (128, 672, 13)):
        glint(x, y, r)


# ---------------------------------------------------------------- 雪だるま
def snowman():
    S, SS = '#FFFFFF', '#C9DBF0'
    with shape([(70, 800), (104, 780), (160, 774), (228, 770), (300, 774), (354, 782), (388, 800), (330, 816), (228, 820), (126, 816)], S, LN, L):
        fill(sp([(60, 806), (228, 802), (396, 804), (330, 826), (126, 826)]), SS)
    for m in (-1, 1):  # 枝の腕
        ink([(228 + m * 56, 722), (228 + m * 98, 694), (228 + m * 124, 672)], LN, 13, 0, .2)
        ink([(228 + m * 102, 692), (228 + m * 126, 698)], LN, 10, 0, .3)
        ink([(228 + m * 56, 722), (228 + m * 98, 694), (228 + m * 121, 675)], '#8A5A34', 6, 0, .2)
    for x, y, r in ((228, 736, 68), (228, 645, 49)):
        with shape(None, S, LN, W, d=oval(x, y, r, r * .96)):
            fill(oval(x + r * .3, y + r * .32, r, r), SS)
            fill(oval(x - r * .13, y - r * .13, r * .95, r * .93), S)
    for y in (726, 756):
        ell(228, y, 6.5, 6.5, LN)
    # 襟巻き
    with shape([(248, 686, 'c'), (278, 684, 'c'), (290, 742, 'c'), (262, 748, 'c')], '#7B4FB8', LN, L):
        line([(258, 728), (292, 722)], 7, '#C9A9F0')
    with shape([(184, 672), (228, 688), (272, 672), (280, 688), (228, 708), (176, 688)], '#7B4FB8', LN, L):
        for x in (200, 228, 256):
            line([(x - 4, 670), (x + 4, 710)], 6, '#C9A9F0')
    # 顔
    for x in (210, 244):
        ell(x, 636, 5.6, 7, LN)
    ink([(206, 662), (227, 671), (248, 662)], LN, 6, .2, .2)
    fill(poly([(226, 644), (226, 658), (180, 654)]), '#F2882E', 1, f'stroke="{LN}" stroke-width="{L * .7:.1f}" stroke-linejoin="round"')
    # 逆さのバケツ
    with shape([(200, 562, 'c'), (250, 558, 'c'), (263, 604, 'c'), (190, 610, 'c')], '#D9414A', LN, L):
        fill(poly([(234, 550), (270, 550), (270, 615), (240, 615)]), '#A2242F')
        ink([(208, 572), (203, 598)], '#FF9A94', 6, .2, .2)
    line([(184, 610), (268, 603)], 14)
    line([(187, 609.5), (265, 603.5)], 6, '#D9414A')


# ---------------------------------------------------------------- 鳥の巣。口を開けた雛が 2 羽と、まだの卵がひとつ
def chick(x, y, k, tilt):
    emit(f'<g transform="translate({x} {y}) rotate({tilt}) scale({k})">')
    ink([(-6, -46), (-10, -64)], LN, 7, 0, .3)
    ink([(4, -46), (8, -66)], LN, 7, 0, .3)
    with shape([(-40, 40), (-42, 0), (-26, -36), (0, -48), (26, -36), (42, 0), (40, 40)], '#FFD94F', LN, W):
        fill(sp([(20, -50), (26, 0), (10, 50), (60, 50), (60, -50)]), '#E8AE2A')
    for m in (-1, 1):
        ell(m * 23, -14, 5.5, 7, LN)
        ell(m * 23 - 1.5, -17, 1.8, 2.2, '#FFFFFF')
    with shape([(-20, 0, 'c'), (0, -22, 'c'), (20, 0, 'c'), (0, 24, 'c')], '#F28A2E', LN, L):
        fill(poly([(-13, 1), (0, -12), (13, 1), (0, 15)]), '#C2304A')
    emit('</g>')


def nest():
    shade(150)
    ell(228, 736, 142, 27, LN)
    ell(228, 736, 137, 22, '#4A2E1A')
    chick(162, 694, 1.08, -9)
    chick(256, 688, 1.12, 5)
    with shape(None, '#A9DCE2', LN, L, d=oval(328, 714, 27, 34)):
        fill(oval(342, 726, 25, 32), '#6FB3C2')
        for x, y in ((318, 704), (334, 698), (326, 722), (314, 722)):
            ell(x, y, 3.6, 3, '#4E8391')
    B, BS, BH = '#A8743F', '#6B431F', '#DDB173'
    with shape([(82, 730, 'c'), (152, 752), (228, 757), (304, 752), (374, 730, 'c'), (362, 776), (318, 806), (228, 816), (138, 806), (94, 776)], B, LN, W):
        fill(sp([(90, 780), (228, 794), (366, 780), (330, 826), (126, 826)]), BS)
        for i, (x, y, w, h) in enumerate(((76, 748, 96, 24), (130, 772, 110, 12), (190, 754, 120, 22), (250, 780, 104, -20), (296, 760, 92, -18), (100, 790, 90, 14), (200, 798, 110, -8), (150, 748, 80, 26), (286, 792, 66, -14))):
            ink([(x, y), (x + w / 2, y + h * .8), (x + w, y + h)], (BS, BH)[i % 2], 7, .2, .3)
            ink([(x + 8, y + h), (x + w / 2, y + h * .4), (x + w - 6, y - 2)], (BH, BS)[i % 2], 6, .2, .3)
    for p in ([(96, 752), (62, 736), (46, 740)], [(360, 750), (392, 728), (410, 728)], [(330, 800), (364, 800), (386, 788)], [(120, 800), (86, 802), (70, 794)]):
        ink(p, LN, 13, 0, .3)
        ink(p, B, 6, 0, .3)


# ---------------------------------------------------------------- 富士山。赤い日の出と雲、勘亭流の「決算」
KANTEI = os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', 'jkan00h.ttc')  # AR勘亭流H（Office に付いてくる書体）


def signboard(text, x, y, size):
    """勘亭流の文字の輪郭。(x, y) は中心。Chrome がこの書体を読めないので、描いた字の縁をなぞってパスにする。

    書体の無い PC では None を返す（行書体で代える）。"""
    if not os.path.exists(KANTEI):
        print('AR勘亭流H が無いので、「' + text + '」を行書体で描きます', file=sys.stderr)
        return None
    K = 5
    font = ImageFont.truetype(KANTEI, size * K)
    x0, y0, x1, y1 = font.getbbox(text)
    im = Image.new('L', (x1 - x0 + 20, y1 - y0 + 20))
    ImageDraw.Draw(im).text((10 - x0, 10 - y0), text, font=font, fill=255)
    rings, _ = cv2.findContours((np.array(im) > 127).astype(np.uint8), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    w, h = im.size
    return ''.join(poly([(x + (u - w / 2) / K, y + (v - h / 2) / K) for u, v in cv2.approxPolyDP(z, 1.2, True)[:, 0]]) for z in rings if len(z) > 8)


def fuji():
    shade(166)
    ell(124, 660, 47, 47, LN)
    ell(124, 660, 42, 42, '#E8413A')
    side = [(48, 806, 'c'), (112, 764), (162, 690), (192, 610, 'c'), (208, 603), (222, 609), (240, 602), (262, 611, 'c'), (294, 690), (344, 764), (408, 806, 'c'), (228, 818)]
    with shape(side, grad([(0, '#3F6FB5'), (.7, '#4F87C9'), (1, '#4E9A66')]), LN, W):
        fill(sp([(250, 596), (262, 680), (300, 760), (330, 830), (430, 830), (330, 700)]), '#274C86', .6)
        with shape([(180, 590, 'c'), (274, 590, 'c'), (304, 704, 'c'), (284, 690), (272, 712, 'c'), (256, 676), (244, 726, 'c'), (226, 684), (210, 716, 'c'), (198, 684), (182, 704, 'c'), (170, 684), (150, 708, 'c')], '#FFFFFF', LN, L):
            fill(sp([(248, 590), (258, 650), (272, 720), (330, 720), (290, 590)]), '#C8D6EC')
        line([(188, 611), (208, 605), (222, 610), (240, 604), (266, 612)], 4)
    # 裾の雲
    for x, y, k in ((92, 786, .95), (366, 782, .85)):
        for g_, col in ((4.5, LN), (0, '#FFFFFF')):
            for u, v, r in ((-34, 5, 15), (-12, -5, 21), (16, -2, 18), (38, 6, 13)):
                ell(x + u * k, y + v * k, r * k + g_, r * .8 * k + g_, col)
        ink([(x - 32 * k, y + 13 * k), (x, y + 13 * k), (x + 34 * k, y + 13 * k)], '#BFD0E8', 6, .3, .3)
    d = signboard('決算', 228, 753, 112)
    for col, w in ((LN, 24), ('#FFFFFF', 15), ('#E0202C', 0)):
        look = f'fill="{col}" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"'
        emit(f'<path d="{d}" fill-rule="evenodd" {look}/>' if d else f'<text x="229" y="791" font-family="HGP行書体, serif" font-size="122" text-anchor="middle" {look}>決算</text>')


# ---------------------------------------------------------------- ピラミッド。砂とヤシの木
def pyramid():
    with shape([(52, 798), (100, 778), (228, 770), (356, 778), (404, 798), (330, 818), (228, 822), (126, 818)], '#F0D08A', LN, L):
        ink([(80, 802), (150, 810), (240, 806)], '#C99C4E', 6, .3, .3)
        ink([(270, 814), (330, 806), (380, 800)], '#C99C4E', 6, .3, .3)
    top, l, m, r = (236, 588), (92, 784), (272, 804), (376, 772)
    mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    for p, q, col, seam, n in ((l, m, '#EDBE62', '#A87630', 5), (m, r, '#B98440', '#7A5020', 3)):
        with shape(None, col, LN, W, d=poly([top, p, q])):
            for i in range(1, 7):
                t = i / 7
                a_, b_ = mix(top, p, t), mix(top, q, t)
                line([a_, b_], 4.6, seam)
                for j in range(n + 1):  # 石の縦の継ぎ目。段ごとにずらす
                    u = (j + (.5 if i % 2 else 0)) / n
                    if 0 < u < 1 and i > 1:
                        line([mix(a_, b_, u), mix(mix(top, p, t + 1 / 7), mix(top, q, t + 1 / 7), u)], 3.6, seam)
    # 入り口
    with shape(None, '#4A2E12', LN, L * .8, d=poly([(172, 792), (174, 762), (200, 765), (199, 795)])):
        pass
    # ヤシ
    ink([(94, 806), (86, 762), (98, 716)], LN, 20, 0, 0)
    ink([(94, 804), (86, 762), (98, 716)], '#A8743F', 11, 0, 0)
    for t, r_ in ((-160, 58), (-122, 50), (-62, 48), (-24, 58), (172, 54), (12, 50)):
        u = math.radians(t)
        x, y = 98 + r_ * math.cos(u), 712 + r_ * math.sin(u) + 12
        fill(sp([(98, 714, 'c'), ((98 + x) / 2, (712 + y) / 2 - 18), (x, y, 'c'), ((98 + x) / 2, (712 + y) / 2 + 2)]), '#4E9F45', 1, f'stroke="{LN}" stroke-width="{L * .75:.1f}" stroke-linejoin="round"')
    for x, y in ((90, 720), (106, 722)):
        ell(x, y, 8, 8, '#8A5A34', f'stroke="{LN}" stroke-width="3"')


# ---------------------------------------------------------------- 観覧車
def wheel():
    shade(140)
    x, y, R = 228, 690, 89
    for m in (-1, 1):  # 奥の脚
        line([(x, y), (x + m * 48, 800)], 11, '#5B5F70')
    for r, w, col in ((R, 13, LN), (R, 6, '#F4F5FA'), (R * .62, 9, LN), (R * .62, 4, '#F4F5FA')):
        ell(x, y, r, r, 'none', f'stroke="{col}" stroke-width="{w}"')
    for i in range(8):
        t = math.pi * i / 4
        line([(x, y), (x + R * math.cos(t), y + R * math.sin(t))], 8)
        line([(x, y), (x + R * math.cos(t), y + R * math.sin(t))], 3, '#F4F5FA')
    for i, col in enumerate(('#E5343C', '#FFB52E', '#FFE04A', '#5DB94F', '#3FA9DC', '#3E63C4', '#8A5BC8', '#F07FB0')):
        t = math.pi * i / 4
        u, v = x + R * math.cos(t), y + R * math.sin(t)
        with shape([(u - 19, v + 4, 'c'), (u - 13, v - 12), (u + 13, v - 12), (u + 19, v + 4, 'c'), (u + 14, v + 24), (u - 14, v + 24)], col, LN, L):
            fill(poly([(u - 13, v - 6), (u + 13, v - 6), (u + 16, v + 6), (u - 16, v + 6)]), '#E9F7FF')
    for m in (-1, 1):  # 手前の脚
        line([(x, y), (x + m * 70, 806)], 19)
        line([(x, y), (x + m * 70, 805)], 10, '#D9414A' if m < 0 else '#B02A38')
    ell(x, y, 17, 17, LN)
    ell(x, y, 12, 12, '#EDB948')
    with shape([(138, 798, 'c'), (318, 798, 'c'), (328, 818, 'c'), (128, 818, 'c')], '#7B4FB8', LN, L):
        line([(120, 803), (340, 803)], 5, '#B79AE0')


# ---------------------------------------------------------------- 扇風機。昔ながらの青い羽根
def electric_fan():
    shade(112)
    x, y, R = 228, 672, 86
    with shape([(214, 730, 'c'), (242, 730, 'c'), (246, 792, 'c'), (210, 792, 'c')], '#DDE1EA', LN, L):
        fill(poly([(232, 720), (250, 720), (250, 800), (234, 800)]), '#A9B0C2')
    with shape([(134, 806), (144, 786), (180, 778), (276, 778), (312, 786), (322, 806), (290, 818), (166, 818)], '#EEF1F6', LN, W):
        fill(sp([(130, 806), (228, 804), (326, 806), (300, 826), (150, 826)]), '#A9B0C2')
        for i, col in enumerate(('#D9414A', '#F4F5FA', '#F4F5FA', '#F4F5FA')):
            ell(190 + 25 * i, 793, 9, 6, col, f'stroke="{LN}" stroke-width="3.4"')
    ell(x, y, R, R, '#E8F4FA', 'opacity=".72"')
    for i in range(4):  # 羽根
        emit(f'<g transform="rotate({i * 90 + 20} {x} {y})">')
        with shape([(x + 6, y - 14, 'c'), (x + 2, y - 52), (x + 26, y - 74), (x + 56, y - 50), (x + 46, y - 22), (x + 14, y - 4, 'c')], '#4FA8E0', '#1F5F94', L):
            fill(sp([(x + 30, y - 80), (x + 34, y - 40), (x + 8, y - 6), (x + 70, y - 6), (x + 70, y - 80)]), '#2F7FBE', .7)
        emit('</g>')
    for i in range(16):  # かご
        t = math.pi * i / 8 + .1
        line([(x + 20 * math.cos(t), y + 20 * math.sin(t)), (x + R * math.cos(t + .16), y + R * math.sin(t + .16))], 3.2, '#5B6478')
    ell(x, y, R * .64, R * .64, 'none', 'stroke="#5B6478" stroke-width="3.2"')
    ell(x, y, R, R, 'none', f'stroke="{LN}" stroke-width="13"')
    ell(x, y, R, R, 'none', 'stroke="#DDE1EA" stroke-width="5.5"')
    ell(x, y, 22, 22, LN)
    ell(x, y, 17, 17, '#7B4FB8')
    ell(x - 5, y - 6, 5, 4, '#D9C2F5')
    # 風になびくリボン
    for p, col in (([(x - 4, y + 12), (182, 712), (140, 700), (98, 724), (66, 714)], '#E5343C'), ([(x + 2, y + 14), (196, 738), (152, 734), (112, 756), (82, 748)], '#FFC93A')):
        ink(p, LN, 16, 0, .1)
        ink(p, col, 8.5, 0, .1)


# ---------------------------------------------------------------- 樽の海賊。剣を刺すと、いつか飛び出す
def sword(x, y, deg, col):
    """(x, y) は樽に刺さった所。deg は柄の向き（0 で右、90 で下）。"""
    emit(f'<g transform="translate({x} {y}) rotate({deg})">')
    ell(0, 0, 7, 13, '#2A170C')
    with shape(None, '#E6EAF2', LN, L, d=poly([(0, -6.5), (40, -6.5), (40, 6.5), (0, 6.5)])):
        fill(poly([(0, 1), (40, 1), (40, 8), (0, 8)]), '#9AA3B6')
    with shape(None, col, LN, L, d='M50 -6.5H78V6.5H50Z'):
        pass
    with shape(None, col, LN, L, d='M38 -20H51V20H38Z'):
        pass
    ell(82, 0, 9, 9, col, f'stroke="{LN}" stroke-width="{L * LINE:.1f}"')
    emit('</g>')


def pirate():
    shade(112)
    SK, SKS = '#F2B98C', '#D08A5C'
    ell(228, 690, 80, 14, LN)  # 樽の口
    # 顔。樽の縁より下は隠れる
    with shape([(184, 690), (180, 640), (194, 604), (228, 592), (262, 604), (276, 640), (272, 690)], SK, LN, W):
        fill(sp([(256, 590), (258, 650), (246, 700), (290, 700), (290, 590)]), SKS)
    with shape([(180, 646, 'c'), (194, 658), (212, 652), (228, 658), (244, 652), (262, 658), (276, 646, 'c'), (284, 700), (228, 716), (172, 700)], '#6B3A22', LN, L):
        ink([(194, 672), (200, 700)], '#A5673F', 6, .2, .3)
        ink([(262, 672), (256, 700)], '#A5673F', 6, .2, .3)
    fill(sp([(210, 668), (228, 672), (246, 668), (240, 684), (228, 688), (216, 684)]), '#FFFFFF', 1, f'stroke="{LN}" stroke-width="{L * .7:.1f}"')
    ell(228, 644, 12, 10, '#E89A6E', f'stroke="{LN}" stroke-width="4"')
    ell(207, 630, 6, 8, LN)
    line([(176, 612), (282, 636)], 6)
    ell(249, 629, 14, 13, LN)
    ink([(194, 618), (207, 612), (218, 618)], LN, 7, .2, .2)
    # 赤い頭巾
    with shape([(174, 618, 'c'), (178, 586), (204, 560), (236, 556), (262, 572), (280, 606), (284, 622, 'c'), (228, 604)], '#D9303C', LN, W):
        fill(sp([(250, 556), (262, 590), (264, 624), (300, 624), (290, 560)]), '#9C1C2B')
        for x, y in ((200, 588), (228, 578), (254, 594)):
            ell(x, y, 6, 6, '#FFFFFF')
    with shape([(178, 606, 'c'), (150, 594), (138, 606, 'c'), (152, 616), (142, 632, 'c'), (166, 630), (182, 616, 'c')], '#D9303C', LN, L):
        pass
    # 樽
    for x, y, d_, col in ((146, 712, 200, '#3FA9DC'), (310, 712, -20, '#5DB94F')):
        sword(x, y, d_, col)
    with shape([(148, 690, 'c'), (188, 702), (228, 705), (268, 702), (308, 690, 'c'), (324, 750), (308, 808, 'c'), (268, 818), (228, 820), (188, 818), (148, 808, 'c'), (132, 750)], '#B9783A', LN, W):
        fill(sp([(272, 690), (284, 750), (270, 826), (340, 826), (340, 690)]), '#7E4A1E', .75)
        for u in (-.62, -.24, .14, .52):
            line([(228 + u * 80, 690), (228 + u * 96, 752), (228 + u * 80, 822)], 4.4, '#5B3212')
        for v, w in ((716, 90), (790, 90)):
            for s_, col in ((19, LN), (10, '#8D93A2')):
                emit(f'<path d="M{228 - w - 14} {v - 8}Q228 {v + 18} {228 + w + 14} {v - 8}" fill="none" stroke="{col}" stroke-width="{s_}"/>')
        for x, y in ((176, 756), (262, 764)):
            ell(x, y, 6, 14, '#2A170C')
    sword(216, 758, 62, '#FFC93A')


# ---------------------------------------------------------------- 見覚えのあるカニ。どこかのドット絵に似ているが、別人
# 本物に寄せすぎない。ハサミが立派で、足が 6 本あり、目の高さが一段ずれていて、口がある
CRAB = (
    'B.B.............B.B',
    'BBB.............BBB',
    'BBB.HHHHHHHHHHH.BBB',
    '.B..BBBBBBBBBBB..B.',
    '.B..BBEBBBBBBBB..B.',
    '.BBBBBEBBBBBEBBBBB.',
    '....BBBBBBBBEBB....',
    '....BBBBMMMBBBB....',
    '....BBBBBBBBBBB....',
    '....S.S.S.S.S.S....',
    '....S.S.S.S.S.S....',
)
DOT = 1536 / 300 * 3  # シェルでちょうど 3px


CRAB_COLORS = dict(B='#DF7059', H='#EE9179', S='#BC5243', E='#1E1215', M='#7A2A2E')


def dots(cells):
    """(列, 行, 色) のドットを、外側に縁を付けて描く。"""
    x0, y0 = DOT * 16 / 3, DOT * 125 / 3  # シェルの画素の境目に合わせる
    box = lambda x, y, g=0: f'M{x0 + x * DOT - g:.2f} {y0 + y * DOT - g:.2f}h{DOT + 2 * g:.2f}v{DOT + 2 * g:.2f}h{-DOT - 2 * g:.2f}Z'
    emit('<g shape-rendering="crispEdges">')
    emit(f'<path d="{"".join(box(x, y, 5) for x, y, _ in cells)}" fill="#4A1B1C"/>')
    for ch, col in CRAB_COLORS.items():
        if d := "".join(box(x, y) for x, y, c_ in cells if c_ == ch):
            emit(f'<path d="{d}" fill="{col}"/>')
    emit('</g>')


def crab():
    shade(118, 808, 13)
    dots([(x, y, ch) for y, row in enumerate(CRAB) for x, ch in enumerate(row) if ch != '.'])


# 動くコマ。本体の上に重ねるので、描き足すだけで済む動きにする（まばたきは目を胴の色で塗り、ハサミは切れ込みを埋める）
def patch(x0, y0, x1, y1, col):
    """ドット単位の四角。"""
    emit(f'<rect x="{DOT * (16 / 3 + x0):.2f}" y="{DOT * (125 / 3 + y0):.2f}" width="{DOT * (x1 - x0):.2f}" height="{DOT * (y1 - y0):.2f}" fill="{col}" shape-rendering="crispEdges"/>')


def wink(*xs):
    """目を閉じる。xs は閉じる目の列。閉じた目は、下の段だけの線にする。"""
    def f():
        for x in xs:
            y = next(y for y, row in enumerate(CRAB) if row[x] == 'E')
            patch(x - 1 / 3, y - 1 / 3, x + 4 / 3, y + 1, CRAB_COLORS['B'])  # 縮小の滲みが残らないように、まわり 1px も塗る
    return f


def snip(*xs):
    """ハサミを閉じる。xs は切れ込みの列。"""
    def f():
        for x in xs:
            patch(x - 1 / 3, -1 / 3, x + 4 / 3, 0, '#4A1B1C')
            patch(x - 2 / 3, 0, x + 5 / 3, 4 / 3, CRAB_COLORS['B'])
    return f


FRAMES = dict(crab_wink_l=wink(6), crab_wink=wink(6, 12), crab_wink_r=wink(12), crab_snip_l=snip(1), crab_snip_r=snip(17))
a.PLATELESS |= {*FRAMES}
a.TRAYS.update(pins=[pins], gold=[gold], snowman=[snowman], nest=[nest], fuji=[fuji], pyramid=[pyramid], wheel=[wheel], electric_fan=[electric_fan], pirate=[pirate], crab=[crab])
a.TRAYS.update({k: [f] for k, f in FRAMES.items()})
