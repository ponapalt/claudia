"""アンソニーの着せ替え「執事服」。燕尾服（anthony.py）のほかの服。

白燕尾、白衣、羽織袴と、なぜか混ざっている「白鳥」。どれを着ても、顔は 1 画素も変えない。
シェルでは幅 200px ほどに縮むので、5 より細い模様は描かない。

import すると anthony.py の OUTFITS に加わる。足すときは、build_shell.py の BUTLER、シェルの descript.txt と surfacetable.txt にも足す。

python anthony.py --outfit haori [番号...]
"""
from pen import *
import anthony as a
from anthony import AX, LN, W, corner, ell, line, m


both = (lambda p: p, m)  # 左右対称のものを、画面の左、右の順に描くため


# ---------------------------------------------------------------- 白燕尾: 白い上着に、濃い紫のシャツと藤色のタイ
WHITE = dict(CT='#EDEAF2', CTS='#BDB6CE', CTH='#FFFFFF', CT1='#F6F4F9', CT2='#DCD7E6', CT3='#D3CDE0', CTI='#6B5A94',
             SH='#4B3C70', SHS='#33284F', SHL='#1D1630', SHE='#3D3060', SHH='#7C6AA8')
LILAC = dict(CT='#9A82C8', CTS='#6F59A0', CTH='#C3B0E6')


def recolor(f, colors):
    def g():
        with a.dyed(**colors):
            f()
    return g


# ---------------------------------------------------------------- 白衣: 前を 2 つ留めた長い上着。下はシャツとネクタイ、胸に名札
LAB = dict(WHITE, CT='#F3F5F7', CTS='#C3CCD6', CT1='#FBFCFD', CT2='#E3E8ED', CT3='#D8DFE6', SH='#CFE0EC', SHS='#A6BFD2', SHL='#4A5C6C', SHE='#C2D6E4', SHH='#EEF6FB')
LAB_OUT = [(263, 602), (254, 630), (228, 690), (180, 800), (172, 930), (158, 1000), (142, 1090), (138, 1180), (150, 1262)]


def lab_coat():
    inner = [(505, 1012), (452, 1070), (392, 1160), (340, 1290)]
    for q in both:
        hem = [(150, 1262), (210, 1284), (280, 1294), (340, 1290)]
        with shape(q(corner(LAB_OUT) + hem[1:-1] + corner(inner)[::-1] + [(AX, 1013, 'c'), (AX, 832, 'c')] + corner(a.VL)[-2::-1]), grad([(0, '#FBFCFD'), (.5, '#F1F4F7'), (1, '#DDE4EA')])):
            fill(sp(q([(170, 860), (230, 960), (214, 1080), (190, 1280), (120, 1280), (130, 960)])), LAB['CTS'], .4)
            for z in ([(300, 1010), (276, 1120), (268, 1280)], [(400, 1080), (352, 1180), (322, 1290)]):
                ink(q(z), LAB['CTS'], 12, .6, .1, .6)
        for e in (LAB_OUT[4:], hem, inner):
            line(q(e))
    # 画面右の身頃が上に重なる
    line([(AX, 832), (500, 870), (497, 940), (505, 1012)])
    for y in (892, 968):
        ell(528, y + 2, 11, 11, '#8E9AA8')
        ell(528, y, 10, 10, '#FFFFFF')
        ell(528, y, 3.4, 3.4, '#8E9AA8')


def lab_pocket():
    """胸ポケットの筆記具と、首から提げた名札。"""
    for x, col in ((640, '#D8453E'), (664, '#2F6FC2')):
        with shape([(x - 7, 850, 'c'), (x + 7, 850, 'c'), (x + 7, 920, 'c'), (x - 7, 920, 'c')], col, LN, 3.4):
            pass
    with shape([(610, 878, 'c'), (704, 872, 'c'), (706, 962, 'c'), (658, 976, 'c'), (614, 964, 'c')], '#F6F8FA', '#5E6B78', 4.4):
        fill(poly([(600, 866), (712, 866), (712, 892), (600, 896)]), '#D5DDE5')
    for e in ([(352, 690), (384, 780), (410, 870)], [(478, 838), (448, 850), (420, 872)]):
        line(e, 6.5, '#6B4FA0')
    with shape([(372, 872, 'c'), (458, 872, 'c'), (458, 986, 'c'), (372, 986, 'c')], '#FFFFFF', LN, 4):
        fill(poly([(368, 868), (462, 868), (462, 896), (368, 896)]), '#6B4FA0')
        # 名札の写真も、いつもの顔
        with shape([(392, 950, 'c'), (392, 926), (415, 908), (438, 926), (438, 950, 'c')], '#9DB7F3', LN, 2.6):
            ink([(400, 930), (411, 930)], LN, 5, 0, 0)
            ink([(420, 930), (431, 930)], LN, 5, 0, 0)
        ink([(386, 968), (444, 968)], '#8E9AA8', 7, 0, 0)


def necktie():
    with shape([(484, 716, 'c'), (539, 716, 'c'), (548, 800), (AX, 850, 'c'), (475, 800)], '#1F7F80', LN, W * .9):
        for y in (742, 786):
            fill(poly([(460, y + 26), (560, y - 18), (560, y), (460, y + 44)]), '#7FD0C8')
    with shape([(482, 664, 'c'), (541, 664, 'c'), (532, 716, 'c'), (491, 716, 'c')], '#1F7F80', LN, W * .9):
        fill(poly([(524, 660), (545, 660), (538, 720), (516, 720)]), '#125657')


# ---------------------------------------------------------------- 羽織袴: 京都に合わせた和装。羽織は公爵家の紫
HA, HAS, HAH = '#573B78', '#3B2656', '#7C5DA3'
KI, KIS = '#A9A3B8', '#837C97'
HK, HKS, HKH = '#6A6577', '#4A4557', '#8D889B'
STR = '#F7F3EA'


def hakama():
    side = [(196, 930), (172, 1040), (158, 1160), (156, 1260), (166, 1322)]
    hem = [(166, 1322), (260, 1344), (380, 1352), (498, 1346), (AX, 1322)]
    pts = corner(side) + hem[1:-1] + [(AX, 1322, 'c')] + m(hem)[-2:0:-1] + corner(m(side))[::-1]
    with shape(pts, grad([(0, HK), (.6, HK), (1, HKS)])):
        for x0, x1 in ((236, 206), (300, 276), (368, 350), (438, 428)):
            for q in both:
                fill(sp(q([(x0, 930, 'c'), (x0 + 24, 930, 'c'), (x1 + 34, 1360, 'c'), (x1, 1360, 'c')])), HKH, .55)
                ink(q([(x0, 930), ((x0 + x1) / 2 - 4, 1150), (x1, 1358)]), HKS, 9, .1, 0)
        fill(sp([(AX - 8, 1010, 'c'), (AX + 8, 1010, 'c'), (AX + 26, 1370, 'c'), (AX - 26, 1370, 'c')]), HKS)
    for q in both:
        line(q(side))
        line(q(hem))
    line([(AX, 1050), (AX, 1322)], 4)


def kimono():
    # 襟元は開けておき、素体の首を見せる
    edge = [(268, 588), (296, 630), (352, 676), (430, 716), (AX, 752), (596, 818), (644, 915)]
    vee = corner(edge[:5])
    with shape(vee + m(vee)[-2::-1] + [(724, 700, 'c'), (770, 980, 'c'), (256, 980, 'c'), (300, 700, 'c')], KI):
        fill(poly([(230, 880), (800, 880), (800, 990), (230, 990)]), KIS, .5)
    # 右前: 画面右から下りる襟が、上に重なる
    for q, along in zip(both, (edge[:5], edge)):
        for w0, w1, col in ((0, 30, STR), (26, 74, KIS)):
            # 肩の端では細くする（羽織の外へはみ出させない）
            band = [(x - w0 * .55 * k, y + w0 * .85 * k) for (x, y), k in zip(along, (.1, .7, 1, 1, 1, 1, 1))]
            far = [(x - w1 * .55 * k, y + w1 * .85 * k) for (x, y), k in zip(along, (.1, .7, 1, 1, 1, 1, 1))]
            with shape(q(corner(band) + corner(far)[::-1]), col):
                pass
            line(q(band), W * .8)
            line(q(far), W * .8)
    # 袴の腰帯と結び目
    with shape([(300, 940, 'c'), (724, 940, 'c'), (724, 996, 'c'), (300, 996, 'c')], HKH, LN, W):
        pass
    for q in both:
        with shape(q([(AX, 950, 'c'), (450, 936), (436, 968), (450, 1000), (AX, 986, 'c')]), STR, LN, W * .8):
            pass
        with shape(q([(505, 985, 'c'), (478, 1060, 'c'), (504, 1066, 'c'), (AX, 990, 'c')]), STR, LN, W * .8):
            pass
    with shape([(490, 944), (533, 944), (533, 992), (490, 992)], STR, LN, W * .8):
        pass


def haori():
    out_ = [(263, 596), (250, 640), (214, 720), (184, 830), (170, 960), (152, 1070), (150, 1140)]
    inn = [(298, 660), (354, 760), (384, 860), (388, 1000), (372, 1156)]
    for q in both:
        with shape(q(corner(out_) + [(260, 1160)] + corner(inn)[::-1]), grad([(0, HA), (1, HAS)])):
            ink(q([(250, 900), (232, 1020), (226, 1160)]), HAS, 16, .6, .1, .8)
            # 前の縁の襟
            fill(sp(q([(298, 660, 'c'), (354, 760), (384, 860), (388, 1000), (372, 1170, 'c'), (330, 1170, 'c'), (346, 1000), (342, 870), (312, 780), (262, 690, 'c')])), HAH)
            ink(q([(270, 700), (312, 780), (342, 870), (346, 1000), (330, 1160)]), LN, 4, 0, 0)
        for e in (out_, inn, [(150, 1140), (260, 1162), (372, 1156)]):
            line(q(e))
    # 薔薇を丸くまとめた紋
    ell(716, 826, 27, 27, STR)
    ell(716, 826, 18, 18, HA)
    ell(716, 826, 10, 10, STR)


def haori_cord():
    for e in ([(384, 890), (430, 924), (486, 926)], [(639, 890), (592, 924), (537, 926)]):
        line(e, 12, LN)
        line(e, 6.5, STR)
    for x, y, r in ((AX, 926, 27), (494, 966, 15), (529, 966, 15)):
        ell(x, y, r + 2.4, r + 2.4, LN)
        ell(x, y, r, r, STR)
        ell(x + r * .2, y + r * .3, r * .6, r * .55, '#D9D0C2')


def sleeves():
    out_ = [(776, 636), (822, 690), (872, 780), (912, 880), (930, 980), (934, 1070)]
    inn = [(806, 826), (822, 920), (834, 1086)]
    with shape(corner(out_) + [(890, 1090)] + corner(inn)[::-1] + [(790, 720)], grad([(0, HA), (1, HAS)])):
        ink([(850, 800), (880, 920), (884, 1080)], HAS, 18, .5, .1, .8)
    for e in (out_, inn, [(934, 1070), (890, 1090), (834, 1086)]):
        line(e)
    # トレイを支える腕の袖。袂が下へ垂れる
    out_ = [(250, 636), (208, 676), (160, 736), (116, 810), (84, 900), (74, 1000), (84, 1046)]
    with shape(corner(out_) + [(150, 1062), (232, 1040, 'c'), (262, 940), (290, 830, 'c'), (290, 740)], grad([(0, HA), (1, HAS)])):
        ink([(140, 960), (134, 1010), (140, 1060)], HAS, 16, .5, .1, .8)
    line(out_ + [(150, 1062), (232, 1040), (254, 960), (268, 890)])
    # 袖口と手
    with shape([(150, 826, 'c'), (142, 876), (164, 922), (206, 938), (250, 918), (282, 866), (292, 826, 'c')], KIS, LN, W * .8):
        fill(sp([(140, 820), (300, 820), (290, 860), (200, 870), (150, 860)]), '#4C465E', .8)
    with shape([(168, 826, 'c'), (166, 858), (178, 884), (200, 898), (226, 896), (252, 876), (270, 826, 'c')], '#7D96D8', LN, W * .8):
        fill(sp([(160, 826), (284, 826), (276, 846), (220, 842), (176, 850)]), '#647DBE', .55)


# ---------------------------------------------------------------- 白鳥: なぜか箪笥に入っていた舞台衣装。腰の白鳥も、着ている本人と同じ目をしている
PK, PKS, PKL = '#FFFDFE', '#F3C9D9', '#8A5670'
BAL, BALS = '#F7A8C2', '#D97E9F'


def toe_shoes():
    for q in (lambda p: p, lambda p: m(p, 512.5)):
        with shape(q(corner([(352, 1346), (353, 1366), (366, 1381), (400, 1386), (446, 1384), (472, 1366), (484, 1342)]) + [(420, 1362)]), BAL, LN, W):
            ink(q([(366, 1370), (400, 1378), (440, 1374)]), '#FFD5E2', 8, .4, .4)
        for e in ([(354, 1322), (420, 1334), (486, 1340)], [(486, 1322), (430, 1340), (360, 1346)]):
            line(q(e), 10, BALS)


def leotard():
    side = [(239, 700), (222, 780), (212, 880), (204, 960), (182, 1040), (188, 1088)]
    neck = [(288, 640, 'c'), (330, 704), (420, 752), (AX, 766)]
    pts = [(244, 676, 'c')] + side[1:] + [(300, 1130), (AX, 1146)]
    with shape(pts + m(pts)[-2::-1] + m(neck) [:-1] + neck[::-1], grad([(0, PK), (.6, '#FFF3F7'), (1, PKS)])):
        for q in both:
            fill(sp(q([(170, 700), (236, 700), (232, 860), (222, 1000), (240, 1140), (150, 1140)])), PKS, .6)
        ink([(AX, 772), (AX, 940)], PKS, 5, .1, .4)
    for q in both:
        line(q([(244, 676)] + side[1:]))
        line(q([(244, 676), (288, 640)]))
    for e, w in ((neck + m(neck)[-2::-1], 17), ):
        line(e, w + 9, LN)
        line(e, w, BAL)
    # 胸の飾り
    for x, y, r in ((AX, 800, 17), (476, 792, 9), (547, 792, 9)):
        ell(x, y, r + 2.4, r + 2.4, LN)
        ell(x, y, r, r, BAL)
        ell(x - r * .3, y - r * .3, r * .35, r * .35, '#FFE9F0')


def tutu():
    top = [(176, 966), (300, 1004), (AX, 1016), (723, 1004), (850, 966)]
    for drop, wide, n, amp, col, sh in ((132, 104, 17, 26, '#F9DCE7', '#E7A9C0'), (92, 122, 15, 24, '#FFF0F5', '#F0C0D2'), (50, 134, 13, 22, PK, PKS)):
        bot = [(176 - wide, 958 + drop * .62), (272, 1016 + drop), (AX, 1036 + drop), (751, 1016 + drop), (850 + wide, 958 + drop * .62)]
        ruffle(top, bot, n, amp, col, sh, PKL, 4.4, seed=n, folds=.6)
    line(top, 24, LN)
    line(top, 15, BAL)


def swan():
    """腰の前から首を伸ばす白鳥。"""
    neck = [(566, 1064), (508, 1010), (500, 946), (552, 900), (600, 862), (604, 818)]
    s = sample(neck)
    n = len(s) - 1
    left, right = [], []
    for i, (x, y) in enumerate(s):
        p, q = s[max(0, i - 1)], s[min(n, i + 1)]
        d = math.hypot(q[0] - p[0], q[1] - p[1]) or 1
        h = 38 - 16 * min(1, i / n * 1.4)
        nx, ny = -(q[1] - p[1]) / d * h, (q[0] - p[0]) / d * h
        left.append((x + nx, y + ny))
        right.append((x - nx, y - ny))
    d_ = poly(left + right[::-1])
    with shape(None, PK, LN, W + 1, d=d_):
        ink([(x + 10, y + 6) for x, y in neck], '#D9D3E4', 15, .1, .2)
    # くちばし、頭
    with shape([(634, 786, 'c'), (684, 800), (706, 822, 'c'), (672, 832), (632, 830, 'c')], '#F28A2E', LN, W):
        ink([(640, 814), (672, 816), (704, 822)], '#A9500F', 4, .1, .1)
    with shape([(578, 834), (568, 800), (588, 766), (624, 758), (652, 778), (656, 812), (634, 838), (604, 846)], PK, LN, W + 1):
        fill(sp([(570, 826), (610, 838), (660, 816), (650, 850), (580, 860)]), '#D9D3E4', .8)
    # 首と頭の継ぎ目を消す
    fill(sp([(586, 822), (624, 824), (618, 850), (584, 852)]), PK)
    # 本人と同じ、まっすぐな瞼
    with shape(None, LN, d='M610 794V799A11 11 0 0 0 632 799V794Z'):
        pass
    a.bar((602, 793), (640, 793), 7, LN)


def plume():
    """ひれの両脇の羽根飾り。"""
    for q in both:
        for x, y, ang, l, w in ((462, 312, -168, 118, 58), (464, 308, -142, 112, 56), (468, 304, -116, 92, 50)):
            c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
            p = [(x + c * u * l - s * v * w, y + s * u * l + c * v * w) for u, v in ((0, 0), (.35, .46), (.75, .46), (1, 0), (.75, -.46), (.35, -.46))]
            with shape(q([p[0] + ('c',)] + p[1:]), PK, LN, W):
                ink(q([p[0], (x + c * l * .5, y + s * l * .5), (x + c * l * .85, y + s * l * .85)]), PKS, 9, .1, .5)
        ell(q([(470, 0)])[0][0], 312, 15.5, 15.5, LN)
        ell(q([(470, 0)])[0][0], 312, 12, 12, BAL)


a.OUTFITS['white'] = ([recolor(a.tails, WHITE), a.feet, a.belly], [recolor(f_, WHITE) for f_ in (a.coat, a.shirt, a.arm_right, a.arm_left, a.lapels, a.flap)] + [recolor(a.bow_tie, LILAC), a.brooch])
a.OUTFITS['lab'] = ([a.feet, a.belly], [lab_coat, recolor(a.shirt, LAB), necktie, recolor(a.arm_right, LAB), recolor(a.arm_left, LAB), recolor(a.lapels, LAB), lab_pocket])
a.OUTFITS['haori'] = ([a.feet, hakama], [kimono, haori, haori_cord, sleeves])
a.OUTFITS['swan'] = (a.BODY, [toe_shoes, leotard, swan, tutu, plume])
# 当たり判定の塗り分けで、胴（Body）にしないもの。None はどこにもしない（下の部品を隠すだけ）
a.KINDS = {a.feet: 'foot', toe_shoes: 'foot', plume: 'horn', a.tails: None, a.arm_right: None, a.arm_left: None, a.bare_arms: None, sleeves: None, tutu: None}
for f_, g_ in ((a.OUTFITS['white'][0][0], None), (a.OUTFITS['white'][1][2], None), (a.OUTFITS['white'][1][3], None), (a.OUTFITS['lab'][1][3], None), (a.OUTFITS['lab'][1][4], None)):
    a.KINDS[f_] = g_
