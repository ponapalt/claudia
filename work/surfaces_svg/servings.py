"""お盆の上の物の続き（trays.py の TRAYS に足す。trays.py が最後に読み込む）。

ボウリングのピン、金の延べ棒、雪だるま、鳥の巣、富士山、ピラミッド、観覧車、扇風機、樽の海賊、見覚えのあるカニ、シュールストレミング、別邸（建設中）。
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


# ---------------------------------------------------------------- シュールストレミング。発酵で膨らんだ缶の、蓋を開けてしまったところ
def reek(x, y, h, sway=13):
    """立ちのぼる臭気。見えてはいけない色をしている。"""
    p = [(x + sway * math.sin(math.tau * u / 10), y - h * u / 12) for u in range(13)]
    ink(p, '#4F5A1E', 20, .25, .4, .55)
    ink(p, '#C6D84A', 11.5, .25, .4, .95)


def surstromming():
    shade(150, 808, 16)
    ST, STS, STH = '#C9CDD8', '#8B91A3', '#F4F6FA'
    # 奥へ起き上がった蓋。裏がこちらを向き、切り口はぎざぎざ
    c_ = [(222 + (126 if i % 2 else 117) * math.cos(math.tau * i / 44), 640 + (57 if i % 2 else 51) * math.sin(math.tau * i / 44)) for i in range(44)]
    with shape(None, ST, LN, W, d=poly(c_)):
        fill(sp([(90, 650), (220, 682), (356, 640), (356, 710), (90, 710)]), STS, .7)
        ell(222, 637, 92, 37, 'none', f'stroke="{STS}" stroke-width="6"')
        ink([(140, 628), (178, 609), (226, 603)], STH, 11, .3, .4)
        for x, y, r in ((186, 640, 8), (262, 626, 6), (284, 648, 8)):  # 蓋の裏の汁
            ell(x, y, r, r * .8, '#A98A4C')
    # 胴。中のガスで、横腹が膨らんでいる
    with shape([(98, 780, 'c'), (150, 804), (228, 811), (306, 804), (358, 780, 'c'), (360, 792, 'c'), (306, 815), (228, 822), (150, 815), (96, 792, 'c')], ST, LN, W):  # 底の巻き締め
        fill(poly([(290, 770), (370, 770), (370, 830), (290, 830)]), STS)
    with shape([(97, 702, 'c'), (91, 728), (91, 756), (98, 782, 'c'), (150, 804), (228, 811), (306, 804), (358, 782, 'c'), (365, 756), (365, 728), (359, 702, 'c')], '#FFCB2E', LN, W):
        for q, w in (([(70, 712), (150, 740), (228, 745), (306, 740), (386, 712)], 17), ([(70, 772), (150, 794), (228, 801), (306, 794), (386, 772)], 14)):
            emit(f'<path d="{sp(q, False)}" fill="none" stroke="#C8262F" stroke-width="{w}"/>')
        # 札の魚
        fill(sp([(166, 770, 'c'), (194, 757), (228, 755), (258, 770, 'c'), (228, 785), (194, 783)]), '#1F4E9A')
        fill(poly([(250, 770), (284, 755), (276, 770), (284, 785)]), '#1F4E9A')
        ell(186, 768, 4, 4, '#FFFFFF')
        fill(sp([(326, 690), (346, 740), (322, 820), (390, 820), (390, 690)]), '#7A3A12', .38)
        ink([(106, 730), (102, 752), (110, 776)], '#FFF3B8', 9, .3, .4)
    # 口。縁と、濁った汁
    with shape(None, ST, LN, W, d=oval(228, 700, 132, 34)):
        ell(228, 698, 119, 26, LN)
        ell(228, 701, 115, 23, '#B08A62')
        ell(214, 706, 84, 12, '#CDAA7C')
    # ニシン。尾と、うつろな顔
    N, NS, NH = '#8FA3BC', '#566A88', '#E6EDF5'
    with shape([(258, 708, 'c'), (262, 676), (270, 650), (250, 618, 'c'), (282, 632), (312, 612, 'c'), (300, 654), (302, 682), (306, 706, 'c')], N, LN, L):
        fill(sp([(286, 640), (290, 720), (330, 720), (330, 600)]), NS, .8)
        ink([(270, 700), (274, 672)], NH, 7, .3, .4)
    with shape([(126, 704, 'c'), (118, 676), (132, 644), (160, 622), (176, 634, 'c'), (170, 642), (184, 652, 'c'), (188, 684), (184, 710, 'c')], N, LN, L):
        fill(sp([(110, 720), (122, 660), (150, 624), (140, 670), (144, 720)]), NS, .8)
        ink([(172, 664), (174, 690), (172, 706)], NH, 8, .3, .4)
    ell(156, 654, 11, 11, '#FFFFFF', f'stroke="{LN}" stroke-width="4.5"')
    ell(156, 657, 4, 4, LN)
    # 魚の手前の汁と、泡、縁から垂れたしずく
    fill(sp([(114, 702, 'c'), (150, 699), (200, 707), (250, 699), (312, 701), (342, 702, 'c'), (310, 719), (228, 725), (146, 719)]), '#B08A62')
    for x, y, r in ((212, 706, 9), (232, 713, 6), (326, 706, 6)):
        ell(x, y, r, r * .8, '#E8D2A6', 'stroke="#6E4F2E" stroke-width="3"')
    d = [(178, 716, 'c'), (190, 726), (194, 750), (203, 762), (212, 750), (215, 728), (232, 718, 'c')]
    ink([d[0][:2], *d[1:-1], d[-1][:2]], '#5B4024', 5, .1, .1)
    fill(sp(d), '#B08A62')
    ink([(201, 732), (202, 748)], '#E8D2A6', 5, .3, .3)
    for x, y, h in ((76, 670, 96), (220, 596, 84)):
        reek(x, y, h)


# ---------------------------------------------------------------- 別邸（建設中）。顔の形をした一階半の建物の、頭のてっぺんからタワークレーンが生えている
WL, WLH, WLS, WLD = '#E3D6B2', '#F4EBD0', '#BFB08A', '#94865F'
CR, CRS = '#FFC928', '#D08A12'
JIB = 528  # 腕の高さ
EYE = 158  # まつげを据え付ける、向かって左の窓の中央


def girder(p, q, w, n):
    """組んだ鉄骨。p から q へ、幅 w、筋交い n 本。"""
    (x0, y0), (x1, y1) = p, q
    d = math.hypot(x1 - x0, y1 - y0)
    nx, ny = -(y1 - y0) / d * w / 2, (x1 - x0) / d * w / 2
    fill(poly([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny), (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)]), CR, 1, f'stroke="{LN}" stroke-width="7" stroke-linejoin="round"')
    for i in range(n):
        s = 1 if i % 2 else -1
        a_, b = i / n, (i + 1) / n
        line([(x0 + (x1 - x0) * a_ + nx * s * .7, y0 + (y1 - y0) * a_ + ny * s * .7), (x0 + (x1 - x0) * b - nx * s * .7, y0 + (y1 - y0) * b - ny * s * .7)], 4, '#7A4A08', 'butt')


def drill(x, m):
    """縦ロール。m は外側の向き。"""
    for i, (y, r) in enumerate(((786, 11), (764, 18), (738, 24), (710, 27), (682, 25))):
        with shape([(x - r, y - 10 + 5 * m), (x, y - 17), (x + r, y - 10 - 5 * m), (x + r - 2, y + 10 - 5 * m), (x, y + 17), (x - r + 2, y + 10 + 5 * m)], '#EDBE66', '#80501F', L * .9):
            fill(sp([(x + 4, y - 22), (x + 34, y - 22), (x + 34, y + 22), (x - 4, y + 22), (x + 10, y + 4)]), '#C98F3C', .8)
            ink([(x - r * .7, y + 3), (x - r * .3, y - 5), (x + 2, y - 7)], '#FFEFB8', 7, .3, .4)


def pane(x, m, lit, shut=False):
    """目の窓。m は外側の向き。鼻の側の下の角を落とした五角形。"""
    p = [(x + m * 37, 664), (x - m * 35, 664), (x - m * 35, 692), (x - m * 8, 722), (x + m * 37, 722)]
    with shape(None, '#A77BEA' if lit else '#3B3550', LN, L, d=poly(p)):
        if shut:
            fill(poly([(x - 50, 650), (x + 50, 650), (x + 50, 713), (x - 50, 713)]), WLS)
            for y in (677, 691, 705):
                line([(x - 50, y), (x + 50, y)], 3.5, WLD)
        elif lit:
            fill(poly([(x - 50, 650), (x + 50, 650), (x + 50, 677), (x - 50, 677)]), '#6E45B8')
            ell(x + m * 4, 696, 13, 17, '#4B2A8C')
            ell(x + m * 4 - 7, 687, 7, 7, '#FFFFFF')
        else:  # まだ空洞。奥に鉄骨が見える
            line([(x - 40, 726), (x + 40, 672)], 5, '#77708F')


def lash(x, y, m, halo=False):
    """まつげの形の庇。(x, y) は窓の上の縁の中央、m は目尻の向き。目尻に毛先が二本。halo は、吊っているあいだの白い縁。"""
    p = [(x - m * 42, y + 4, 'c'), (x - m * 22, y - 9), (x + m * 14, y - 11), (x + m * 34, y - 9), (x + m * 47, y - 26, 'c'), (x + m * 46, y - 8, 'c'), (x + m * 64, y - 13, 'c'), (x + m * 54, y + 6), (x + m * 42, y + 16, 'c'), (x + m * 32, y + 6), (x + m * 6, y + 3)]
    if halo:
        fill(sp(p), '#FFFDF6', 1, 'stroke="#FFFDF6" stroke-width="9" stroke-linejoin="round"')
    fill(sp(p), '#3A2530', 1, 'stroke="#3A2530" stroke-width="3" stroke-linejoin="round"')


def residence(load=-80, lit=False, lamp=False, shut=False):
    """load は、吊ったまつげの、据え付ける位置からの高さ（None なら、吊り荷もフックも描かない）。"""
    shade(168, 812)
    # クレーン。支柱、腕、釣り合いの錘、てっぺん
    girder((222, 648), (222, 540), 24, 6)
    line([(222, 486), (48, JIB - 6)], 4)
    line([(222, 486), (254, JIB - 6)], 4)
    girder((222, JIB - 6), (34, JIB), 17, 13)
    girder((222, JIB), (258, JIB), 15, 3)
    with shape(None, '#8B92A3', LN, L, d=poly([(242, JIB - 4), (261, JIB - 4), (261, JIB + 26), (242, JIB + 26)])):
        pass
    with shape(None, CR, LN, L, d=poly([(217, 484), (227, 484), (236, JIB + 6), (208, JIB + 6)])):
        pass
    with shape(None, '#E5343C', LN, L, d=poly([(204, JIB), (240, JIB), (240, JIB + 28), (204, JIB + 28)])):
        fill(poly([(200, JIB + 5), (222, JIB + 5), (222, JIB + 19), (200, JIB + 19)]), '#CDEBFA')
    if lamp:
        ell(222, 482, 17, 17, '#FF5A4A', 'opacity=".45"')
    ell(222, 482, 8, 8, '#FF3B30' if lamp else '#8E2A2A', f'stroke="{LN}" stroke-width="3.5"')
    drill(82, -1)
    drill(374, 1)
    # 一階。歯の帯のあいだが、入り口と窓
    with shape(None, '#FFFFFF', LN, W, d=poly([(116, 744), (340, 744), (340, 806), (116, 806)])):
        fill(poly([(110, 773), (350, 773), (350, 789), (110, 789)]), '#5E8F96')
        fill(poly([(203, 773), (253, 773), (253, 789), (203, 789)]), '#2A2C3A')
        for y in (773, 789):
            line([(110, y), (350, y)], 4.5)
        for x in (138, 160, 182, 205, 228, 251, 274, 296, 318):
            line([(x, 740), (x, 773)], 4.5)
            line([(x, 789), (x, 810)], 4.5)
    # 頭。上が丸い
    with shape([(116, 740, 'c'), (116, 660, 'c'), (134, 645), (180, 634), (228, 631), (276, 634), (322, 645), (340, 660, 'c'), (340, 740, 'c')], WL, LN, W):
        fill(poly([(326, 620), (350, 620), (350, 760), (326, 760)]), WLS)
        ink([(136, 652), (180, 641), (240, 638)], WLH, 8, .3, .4)
    # 張り出した頬
    with shape(None, WL, LN, W, d=poly([(104, 722), (190, 722), (204, 738), (252, 738), (266, 722), (352, 722), (352, 744), (330, 758), (126, 758), (104, 744)])):
        fill(poly([(100, 744), (356, 744), (356, 764), (100, 764)]), WLS)
        fill(poly([(330, 715), (356, 715), (356, 764), (330, 764)]), WLS)
    fill(poly([(192, 716), (264, 716), (258, 741), (198, 741)]), WL)
    pane(EYE, -1, lit)
    pane(456 - EYE, 1, True, shut)
    lash(456 - EYE, 664, 1)
    # 三角の鼻と、その下の窓
    fill(poly([(208, 742), (248, 742), (254, 753), (202, 753)]), '#4A4660', 1, f'stroke="{LN}" stroke-width="4"')
    with shape(None, '#FFFDF6', LN, L * .8, d=poly([(228, 688), (249, 740), (207, 740)])):
        fill(poly([(230, 680), (260, 745), (234, 745)]), WLS)
    # 工事の縞
    with shape(None, CR, LN, L, d=poly([(92, 804), (364, 804), (372, 822), (84, 822)])):
        for x in range(70, 390, 32):
            fill(poly([(x, 826), (x + 15, 826), (x + 29, 800), (x + 14, 800)]), '#26242C')
    if load is not None:
        y = 664 + load
        line([(EYE, JIB + 6), (EYE, y - 38)], 4)
        line([(EYE - 34, y - 8), (EYE, y - 38), (EYE, y - 38), (EYE + 34, y - 6)], 3.5)
        lash(EYE, y, -1, load < -20)
        ell(EYE, y - 38, 8, 8, '#E5343C', f'stroke="{LN}" stroke-width="3.5"')
        fill(poly([(EYE - 13, JIB - 2), (EYE + 13, JIB - 2), (EYE + 9, JIB + 12), (EYE - 9, JIB + 12)]), '#E5343C', 1, f'stroke="{LN}" stroke-width="4"')


a.TRAYS.update(pins=[pins], gold=[gold], snowman=[snowman], nest=[nest], fuji=[fuji], pyramid=[pyramid], wheel=[wheel], electric_fan=[electric_fan], pirate=[pirate], crab=[crab], surstromming=[surstromming], residence=[residence])
