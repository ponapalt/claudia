"""クローディアの表情と姿勢の差分を描く。番号と種類は work/surfaces/ の基本原画と同じ。

python surfaces.py            全部を描く（surfaces/surface00.svg と .png など）
python surfaces.py 5 1011     指定した番号だけを描く
python surfaces.py --sheet    描いてある絵を並べた見本 surfaces/sheet.png を作り直す
python surfaces.py --no-tiara [番号...]
                              ティアラを外した姿で描く（surfaces_plain/、surfaces_<衣装>_plain/ に出す）
python surfaces.py --no-rose [番号...]
                              髪の白薔薇を外した姿で描く（surfaces_norose/ などに出す）
python surfaces.py --hat witch  ティアラの代わりに帽子をかぶせる（claudia.py の HATS の名前。surfaces_hat_witch/ などに出す）
python surfaces.py --glasses    眼鏡を掛けさせる（surfaces_glasses/ などに出す）
python surfaces.py --outfit base [番号...]
                              ほかの衣装で描く（claudia.py の OUTFITS の名前。surfaces_base/ に出す）
python surfaces.py --fan harisen [番号...]
                              ほかの扇で描く（fans.py の FANS の名前。surfaces_harisen/ に出す）

表情だけの差分は、素の絵に目、眉、口、頬の指定（claudia.py の LOOK）を渡して描く。
姿勢の差分は、さらに腕、扇、手、頭の傾き、スカートの形をここで描いて差し替える。
衣装ごとの違い（手の色、スカートの有無、着ている部品）は OUTFITS から読むので、衣装を足してもここは直さなくてよい。
ドレスに無いもの（長袖など）は、衣装の側（gerbera.py）に描き方がある。
腕と手の座標は、姿勢の補正（posture）が掛かったあとの見た目の座標で書く。
"""
import math
import os
import sys
from pen import *
import claudia as c
import gerbera  # 衣装を OUTFITS に足す
import furisode  # 同じく、振袖
import santa  # 同じく、サンタと、サンタ帽
import witch  # 同じく、魔女と、魔女帽
import maid  # 同じく、メイド服と、ホワイトブリム、メイドキャップ
import juni  # 同じく、十二単
import saint  # 同じく、聖女と、ウィンプル
import military  # 同じく、軍服と、軍帽
import headwear  # 猫耳、犬耳、麦わら帽子を HATS に、眼鏡を GLASSES に足す
import fans  # 扇の種類を FANS に足す
import props  # noqa: F401  同じく、扇の代わりに持つ物を足す
from claudia import BR, BRH, BRL, BRS, DRD, DRS, GO, GOH, GOL, Skin, turn, wearing

MID = c.CX  # 左右を裏返す軸
# 着せ替えの土台。素体に、どの衣装でも同じ白薔薇を足したもの。扇は持たない。build_shell.py が、この上に衣装を重ねる
c.OUTFITS['body'] = dict(c.OUTFITS['base'], ornaments=True)


def ease(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def seen(f):
    """見た目の座標で描く部品に付ける印。体の補正を外す。"""
    def g(*a, **k):
        keep, pose[0] = pose[0], None
        f(*a, **k)
        pose[0] = keep
    return g


def moved(f, part):
    """部品の点を f で動かして描く。"""
    def g():
        keep, warp[0] = warp[0], f
        part()
        warp[0] = keep
    return g


# ---------------------------------------------------------------- 腕と手
def upper_arm(m, swing=0):
    """袖の下から覗く、素肌の二の腕。"""
    t = turn(swing, 400, 566)
    q = lambda p: (lambda r: r if not m else mir(r, MID))([t(x, y) for x, y in p])
    with strand(q(c.ARM_L_OUT[:5] + [(368, 712)] + c.ARM_L_IN[3::-1]), (q(c.ARM_L_OUT[:5]), q(c.ARM_L_IN[:4])), Skin.fill, Skin.line, 2.6):
        pass


@seen
def limb(a, b, end=(), shade=1, creases=(), cuff=.84):
    """腕。a と b は肘から手首への左右の縁、end は肘の先で b から a へ回る点。影は shade の側（1 が b、0 が a）に付ける。cuff は長袖を絞る所（肘が 0、手首が 1）。"""
    C = wearing('hand')
    edge = b[::-1] + list(end) + a if end else None
    body = edge or a[:-1] + [a[-1] + ('c',), b[-1] + ('c',)] + b[-2::-1]
    with strand([body[0] + ('c',)] + body[1:-1] + [body[-1] + ('c',)], (), C.fill, C.line, 2.6):
        # 影は手首の手前と、肘の先で縁へすぼめる
        u = .03 if edge else 0
        if shade:
            c.tone(a, b, .72, 1.1, C.shade, u0=u, u1=.9)
        else:
            c.tone(a, b, -.1, .28, C.shade, u0=u, u1=.9)
        for z in creases:
            ink(z, C.soft, 2.2, .15, .6)
    # 線は手首まで太さを保ち、手の線とつなぐ
    for z in (edge,) if edge else (a, b):
        ink(z, C.line, 2.6, 0, 0)
    if wearing('sleeve'):
        wearing('sleeve').limb(a, b, end, cuff)


def elbow(x, y, m=0):
    """袖から肘の先 (x, y) までの、曲げた前腕の後ろに隠れる部分。m は画面左の腕。"""
    @seen
    def f():
        q = (lambda p: mir(p, MID)) if m else (lambda p: p)
        if wearing('sleeve'):
            return wearing('sleeve').elbow(x, y, m)
        C = wearing('hand')
        a = q([(597, 686), (601, 712), (x - 16, y - 20), (x, y)])
        with strand([a[0] + ('c',)] + a[1:] + q([(x + 2, y - 14), (644, 716), (644, 686, 'c')]), (a,), C.fill, C.line, 2.6):
            c.tone(a, q([(644, 686), (644, 716), (x + 2, y - 14)]), -.1, .4, C.shade)
    return f


def finger(p, w, lo=True):
    """指。p は付け根から指先への中心線、w は付け根の太さ。指先は丸く閉じ、付け根は開けておく。"""
    C = wearing('hand')
    s = resample(sample(p), 16)
    L, R = [], []
    for i, (x, y) in enumerate(s):
        a, b = s[max(0, i - 1)], s[min(16, i + 1)]
        d = math.hypot(b[0] - a[0], b[1] - a[1]) or 1
        t = i / 16
        k = w / 2 * (1 - .22 * t) * (1 if t < .82 else math.sqrt(max(0, 1 - ((t - .82) / .18) ** 2)))
        nx, ny = -(b[1] - a[1]) / d * k, (b[0] - a[0]) / d * k
        L.append((x + nx, y + ny))
        R.append((x - nx, y - ny))
    edge = L + R[-2::-1]
    fill(poly(edge), C.fill)
    if lo:  # 下の側の影
        low = L if sum(p[1] for p in L) > sum(p[1] for p in R) else R
        fill(poly(low[4:] + [(a + (x - a) * .55, b + (y - b) * .55) for (x, y), (a, b) in zip(low, s)][:3:-1]), C.shade)
    ink(edge, C.finger, 2.1, .12, .12, raw=True)


@seen
def grip(x, y, deg=0, flip=False):
    """立てた腕の先で、扇の要を握った手。(x, y) は指が要を掴む所。四本の指が左へ巻き付く。"""
    C = wearing('hand')
    emit(f'<g transform="translate({x} {y}) rotate({deg}) scale({-1 if flip else 1} 1)">')
    back = [(-6, 0), (4, -6), (17, -5), (28, 3), (34, 16), (37, 34), (39, 54), (43, 76)]
    low = [(-10, 53), (-2, 60), (2, 68), (3, 80)]
    fill(sp(back[:-1] + [(39, 66), (32, 84), (14, 84), (4, 66)] + low[-3::-1] + [(-8, 24)]), C.fill)
    fill(poly([(0, 58), (3, 80), (10, 88), (36, 86), (43, 76), (39, 54)]), C.fill)  # 手首。腕の線の端とちょうど合う
    fill(sp([(36, 26, 'c'), (30, 50), (18, 60), (-4, 56, 'c'), (3, 68), (16, 69), (30, 60), (39, 48, 'c')]), C.shade, .9)
    for p, w in (([(16, 47), (2, 49), (-11, 47.5)], 13), ([(18, 36), (0, 37.5), (-17, 36)], 14), ([(18, 24), (0, 25), (-20, 23.5)], 14.5), ([(18, 11), (0, 11), (-19, 11)], 14.5)):
        finger(p, w)
    # 指の付け根を隠す手の甲
    fill(sp([(9, -2, 'c'), (18, -4), (27, 4), (33, 16), (36, 34), (30, 50), (16, 54, 'c'), (13, 42), (15, 30), (11, 18), (12, 8)]), C.fill)
    for z in ([(10, 17.5), (17, 18), (22, 20)], [(12, 30), (18, 30.5), (23, 32)], [(12, 42.5), (17, 43), (21, 44)]):
        ink(z, C.finger, 1.9, .05, .8)
    ink([(-14, 4)] + back, C.line, 2.6, .25, 0)
    ink(low, C.line, 2.6, .2, 0)
    emit('</g>')


# ---- 2 驚き: 左手を胸元に当て、扇を肩の高さに上げる
@seen
def hand_on_chest():
    limb([(349, 728), (351, 700), (362, 664), (378, 630), (392, 602)], [(404, 726), (412, 700), (422, 668), (432, 642), (442, 624)],
         [(396, 744), (380, 755), (362, 752), (352, 742)], creases=([(352, 706), (362, 712), (374, 712)],), cuff=.62)
    C = wearing('hand')
    # 甲から指へ。小指から順に重ねる
    for p, w in (([(424, 616), (448, 614), (474, 606)], 13), ([(424, 604), (454, 594), (484, 580)], 14), ([(420, 594), (450, 576), (478, 556)], 14.5), ([(412, 590), (434, 568), (454, 545)], 14.5)):
        finger(p, w)
    fill(sp([(393, 600), (400, 588), (412, 577, 'c'), (424, 580), (434, 590), (438, 604), (436, 620), (442, 624, 'c'), (430, 648), (384, 622)]), C.fill)
    fill(sp([(441, 622, 'c'), (428, 620), (421, 632), (414, 660, 'c'), (426, 654), (436, 634)]), C.shade)
    # 親指は甲に添う
    finger([(400, 600), (406, 578), (416, 556)], 14.5, False)
    fill(sp([(388, 608), (394, 594), (404, 590), (414, 600), (404, 622)]), C.fill)
    ink([(380, 626), (386, 614), (392, 602), (394.5, 594), (397, 585)], C.line, 2.6, .1, .2)
    ink([(425, 660), (432, 642), (438, 630), (441, 622), (440, 617)], C.line, 2.4, .2, .3)


@seen
def raised_arm():
    """扇を肩の高さに掲げた右腕（画面右）。"""
    limb([(598, 736), (612, 716), (640, 699), (664, 690), (680, 677)], [(656, 768), (690, 734), (709, 708), (720, 681)],
         [(640, 776), (622, 774), (604, 758)], creases=([(612, 722), (624, 730), (638, 731)],))


# ---- 5 高笑い: 左手を腰に当て、扇を頬の横に掲げる
@seen
def hand_on_hip():
    limb([(306, 640), (292, 668), (279, 694), (280, 710), (298, 726), (336, 748), (370, 766), (394, 775)],
         [(366, 666), (355, 690), (346, 704), (358, 716), (376, 730), (398, 741)], creases=([(344, 706), (332, 708), (322, 704)],))
    C = wearing('hand')
    for p, w in (([(408, 772), (426, 778), (440, 787)], 12.5), ([(416, 764), (438, 768), (455, 776)], 13.5), ([(418, 754), (442, 754), (462, 761)], 14), ([(412, 744), (434, 739), (454, 742)], 14)):
        finger(p, w)
    fill(sp([(388, 738, 'c'), (402, 739), (414, 736, 'c'), (424, 746), (424, 760), (416, 774), (404, 779, 'c'), (386, 773, 'c')]), C.fill)
    ink([(386, 735.5), (394, 739.5), (402, 741), (412, 737.5), (424, 734)], C.line, 2.5, .3, .3)
    ink([(376, 769.5), (388, 773.5), (399, 776.5), (412, 780), (424, 784)], C.line, 2.5, .3, .3)


@seen
def arm_aloft():
    """扇を頬に添えて掲げた右腕。"""
    limb([(620, 724), (624, 704), (634, 678), (638, 650), (638, 627)], [(686, 736), (690, 706), (688, 672), (682, 646), (678, 622.5)],
         [(676, 752), (657, 756), (634, 745)], creases=([(684, 716), (672, 722), (660, 721)],))


# ---- 8 冷笑: 扇で口元を隠す。27 考え中: 閉じた扇を口元に当てる
@seen
def arm_across():
    """胸の前へ曲げた右腕。"""
    limb([(600, 744), (588, 718), (572, 686), (558, 666), (550, 647)], [(652, 746), (650, 712), (630, 682), (606, 660), (590, 641)],
         [(646, 764), (630, 773), (612, 764)], shade=0, creases=([(646, 722), (634, 728), (622, 727)],))


@seen
def arm_to_chin():
    limb([(622, 758), (614, 728), (606, 698), (599, 672), (594, 654)], [(676, 756), (672, 722), (658, 692), (644, 667), (633, 647)],
         [(668, 774), (652, 782), (634, 775)], shade=0, creases=([(669, 734), (657, 740), (645, 739)],))


def left_down():
    """素の姿の、下ろした左腕（画面左）。"""
    c.arm_down(wearing('hand'), bare=wearing('hand') is Skin)
    if wearing('sleeve'):
        wearing('sleeve').down()


def right_up():
    """素の姿の、曲げた右腕（画面右）。"""
    c.arm_up(wearing('hand'), bare=wearing('hand') is Skin)
    if wearing('sleeve'):
        wearing('sleeve').up()


# ---- 4 落胆: 両腕を下ろし、扇を力なく下げる
def hang_left(x, y):
    return turn(-11.5, 384, 590)(x, y)


def hang_right(x, y):
    u, v = hang_left(x, y)
    return 2 * MID - u, v


def arms_hanging():
    moved(hang_left, left_down)()
    moved(hang_right, left_down)()


def hanging_hand():
    """下ろした右手。扇の手前に、手首から先だけを同じ形で描き直す。"""
    keep, pose[0] = pose[0], c.now['worn']
    i = nid('c')
    defs.append(f'<clipPath id="{i}"><path d="M560 900H760V1040H560Z"/></clipPath>')
    emit(f'<g clip-path="url(#{i})">')
    c.now['hand only'] = True  # 長い袂は、扇より手前に描き直さない
    moved(hang_right, left_down)()
    c.now['hand only'] = False
    emit('</g>')
    pose[0] = keep


# ---- 29 ドラッグ中: 左手を握って上げ、足が宙に浮く
@seen
def startled_arm():
    limb([(344, 726), (342, 696), (347, 670), (348, 645)], [(397, 724), (401, 696), (395, 672), (387.5, 652)],
         [(388, 746), (371, 756), (354, 748)], creases=([(394, 706), (384, 712), (373, 711)],))


# 浮いた足。(靴の外側の縁, 履き口の縁, 照りの位置)。縁はどちらも画面左の上から爪先を回って右の上まで。上の端は裾に隠れる
DANGLING = [
    ([(441, 1376), (439, 1424), (443, 1456), (456, 1482), (474, 1491), (491, 1483), (500, 1458), (500, 1424), (496, 1376)],
     [(449, 1376), (451, 1418), (460, 1441), (472, 1447.5), (484, 1440), (491, 1418), (490, 1376)], (463, 1466)),
    ([(511, 1376), (510, 1420), (507, 1454), (506, 1484), (514, 1508), (531, 1517), (549, 1509), (561, 1484), (567, 1450), (571, 1420), (566, 1376)],
     [(518, 1376), (518, 1420), (519, 1450), (524, 1468), (535, 1474), (546, 1465), (554, 1444), (560, 1418), (558, 1376)], (525, 1492)),
]


@seen
def dangling_shoes():
    """つま先を下へ向けて垂れた足。足首は履き口にそのまま収まる。"""
    if wearing('dangling'):
        return wearing('dangling')(DANGLING)
    for out_, mouth, (hx, hy) in DANGLING:
        x0, x1 = mouth[0][0], mouth[-1][0]
        with shape([mouth[0] + ('c',)] + mouth[1:-1] + [mouth[-1] + ('c',)], Skin.fill):
            # 裾の落ち影と、足首の陰
            fill(sp([(x0 - 9, 1370), (x1 + 9, 1370), (x1 + 9, 1412), ((x0 + x1) / 2, 1420), (x0 - 9, 1412)]), '#F7C9B5')
            fill(sp([(x1 + 4, 1376), (x1 + 6, 1440), (x1 - 14, 1470), (x1 - 8, 1420), (x1 - 8, 1376)]), Skin.shade)
        with shape([out_[0] + ('c',)] + out_[1:-1] + [out_[-1] + ('c',), mouth[-1] + ('c',)] + mouth[-2:0:-1] + [mouth[0] + ('c',)], BR, BRL, 3):
            n = len(out_) // 2
            bx, by = out_[n]
            fill(sp([(out_[1][0] - 8, by - 30), (bx - 18, by - 12), (bx, by - 7), (bx + 18, by - 13), (out_[-2][0] + 8, by - 34), (out_[-2][0] + 8, by + 10), (out_[1][0] - 8, by + 10)]), BRS)
            fill(sp([(out_[-1][0] + 10, 1376), (out_[-1][0] - 5, 1430), (bx + 16, by - 32), (bx + 10, by - 6), (bx + 50, by - 6)]), BRS, .6)
            ink([(p[0] + 3.5, p[1]) for p in out_[1:4]], BRH, 3, .4, .5, .8)
            fill(sp([(hx - 7, hy), (hx - 2, hy - 6), (hx + 5, hy - 5), (hx + 3, hy + 3), (hx - 4, hy + 5)]), '#C99B88')


def pointed_foot(x, y):
    """宙に浮いた素足。つま先を下へ向けて細め、垂れた靴の中に収める。"""
    m = x > 499
    cx, foot = (539, 538) if m else (469, 462)
    k = ease((y - 1300) / 90)
    w = 1 - .22 * k - .38 * ease((y - 1440) / 60)
    return x + (cx + (x - foot) * w - x) * k, y - (6 if m else 26) * ease((y - 1300) / 200)


def stepped_foot(x, y):
    """お辞儀の素足。画面左は後ろへ引き、右は中央へ寄せる。curtsy の靴と同じだけ動かす。"""
    k = ease((y - 1230) / 190)
    if x > 499:
        return x - 38 * k, y
    u, v = turn(9, 447, 1492)(447 + (x - 462) * .8, 1488 + (y - 1511) * .88)
    return x + (u - x) * k, y + (v - y) * k


def ground_shadow():
    g = rgrad([(0, '#000', .62), (.45, '#000', .34), (1, '#000', 0)])
    emit(f'<ellipse cx="498" cy="1512" rx="150" ry="15" fill="{g}"/>')


# ---- 1010、1011 お辞儀: 左手でスカートをつまみ、膝を曲げる
def pinched_arm(dx, dy, elbow):
    """つまむ手。dx, dy は 1010 の位置からのずれ、elbow は肘の開き。"""
    @seen
    def f():
        e = lambda p: [(x + dx * k - elbow * math.sin(k * math.pi) , y + dy * k) for (x, y), k in zip(p, [i / (len(p) - 1) for i in range(len(p))])]
        limb(e([(344, 698), (341, 730), (332, 762), (315, 795), (298, 824), (284, 846)]), e([(398, 702), (394, 736), (380, 772), (356, 808), (334, 836), (318, 856)]),
             creases=(e([(343, 742), (354, 749), (366, 748)]),))
        C = wearing('hand')
        emit(f'<g transform="translate({dx} {dy})">')
        # つまんだ布の先
        for p, w in (([(288, 852), (272, 868), (266, 890)], 12), ([(291, 854), (276, 874), (272, 900)], 13), ([(296, 858), (283, 878), (281, 906)], 13.5), ([(303, 860), (293, 878), (292, 900)], 13.5)):
            finger(p, w)
        fill(sp([(284, 846, 'c'), (276, 857), (278, 868), (290, 876), (306, 876), (314, 866), (316, 857, 'c'), (304, 842)]), C.fill)
        fill(sp([(316, 856, 'c'), (308, 864), (302, 880), (308, 880), (314, 868)]), C.shade)
        finger([(309, 858), (306, 876), (297, 896)], 14, False)
        fill(sp([(300, 850), (312, 855), (312, 864), (303, 866)]), C.fill)
        ink([(284, 846), (276, 855), (268, 866)], C.line, 2.6, 0, .3)
        ink([(318, 856), (315.5, 863), (313.5, 874)], C.line, 2.6, 0, .4)
        emit('</g>')
    return f


CLOTH = (DRS, DRD, '#CDB9AB')  # ドレスの布の、影、線、裏地の色


def curtsy(sink, grab, hem, feet):
    """お辞儀の体。sink は腰を落とす量、grab は布をつまんで動かす量、hem は左の裾を上げる量。feet は靴の (x, 底の y, 大きさ, 傾き)。足は動かさない。"""
    P = (312, 938)  # つまむ所の、動かす前の位置

    def skirt(x, y):
        k = math.exp(-((x - P[0]) / 120) ** 2 - ((y - P[1]) / (130 if y < P[1] else 210)) ** 2) * ease((y - 790) / 90)
        k *= ease((470 - (y - 762) * .246 - x) / 80)  # 前の縁取りは引っぱられない
        h = ease((490 - x) / 260) * ease((y - 900) / 420)
        return x + grab[0] * k - hem * .22 * h, y + grab[1] * k - hem * h

    def body(x, y):
        if y > 790 and wearing('skirt') and not wearing('slim'):
            x, y = skirt(x, y)
        return x, y - sink * ease((y - 820) / 560)

    def folds():
        """つまんだ所から垂れる布のひだ。"""
        px, py = P[0] + grab[0] + 4, P[1] + grab[1] + 4
        g = hem / 90
        SH, LN, _ = wearing('cloth') or CLOTH
        @seen
        def f():
            for (x1, y1), (x2, y2), w, col, op in (((342, 878), (405, 800), 13, SH, .75), ((330, 930), (391, 838), 15, SH, .75), ((316, 988), (368, 896), 16, SH, .6)):
                mx, my = x1 - 14 * g, y1 + 10 * g
                a = [(px + 6, py), ((px + mx) / 2 + 2, (py + my) / 2 + 12), (mx, my), ((mx + x2) / 2 + 12, (my + y2) / 2 + 8), (x2, y2)]
                ink(a, col, w, .5, .6, op)
                ink([(x, y + w * .4) for x, y in a], LN, 2.6, .3, .6)
            for z in ([(px, py + 8), (px - 14, py + 90), (px - 40, py + 210)], [(px + 6, py + 10), (px + 10, py + 100), (px - 2, py + 230)], [(px + 12, py + 8), (px + 32, py + 84), (px + 40, py + 165)]):
                ink(z, SH, 11, .15, .8, .7)
                ink(z, LN, 2.6, .1, .7)
        f()

    @c.tailored
    def lining():
        """上げた裾の下から覗く、スカートの裏側。"""
        fill(sp([(190, 1350, 'c'), (356, 1340, 'c'), (350, 1425, 'c'), (190, 1418, 'c')]), (wearing('cloth') or CLOTH)[2])

    def shoes():
        # 裾の変形には巻き込まず、腰を落とした分だけ戻して床に置く
        keep, pose[0] = pose[0], lambda x, y: (x, y - sink)
        for x, y, s, a in feet:
            t = turn(a, x, y)
            moved(lambda px, py: t(x + (px - 462) * s, y + (py - 1511) * s), lambda: c.original(c.shoes)((462,)))()
        pose[0] = keep

    return dict(body=body, swap={c.shoes: shoes, c.underskirt: lambda: (lining(), c.original(c.underskirt)()), c.overskirt: lambda: (c.original(c.overskirt)(), wearing('cloth') or folds())}, folds=folds, stage=f'translate(0 {sink})')


# ---------------------------------------------------------------- 一覧
def arms(left=None, right=None, swing=0):
    """腕の差し替え。None の側は素の姿の腕。swing は、画面左の腕を外へ開く角度。"""
    def g():
        if wearing('hand') is Skin or wearing('sleeve'):
            # 長袖と素肌の腕。肩から手首まで描く腕には、二の腕を別に描かない
            upper = wearing('sleeve').upper if wearing('sleeve') else upper_arm
            if left not in (None, arms_hanging):
                upper(0, swing)
            if right not in (None, none):
                upper(1)
        else:
            upper_arm(0, swing)
            upper_arm(1)
        (left or left_down)()
        (right or right_up)()
    return g


none = lambda: None


def flare(x, y):
    """ふわりと広がった髪。毛先ほど外へ、上へ動かす。"""
    t = ease((y - 430) / 330)
    return x + math.copysign(46 * t * min(1, abs(x - 500) / 160), x - 500), y - 44 * t


def float_body(x, y):
    """浮いて広がったスカート。"""
    if y < 800 or not wearing('skirt'):
        return x, y
    t = (y - 800) / 600
    return MID + (x - MID) * (1 + .1 * t), 800 + (y - 800) * .915


FACES = {
    0: {},
    1: dict(gaze=(6, -.5), brow='worried', mouth='shy', blush=2.1),
    3: dict(lid='worried', gaze=(2, 0), brow='anxious', mouth='downturned'),
    6: dict(lid='closed'),
    7: dict(lid='cross', brow='cross', mouth='pout'),
    9: dict(lid='cross', brow='cross', mouth='pout', blush=2.1),
    25: dict(lid='smile', brow='raised', blush=1.3),
    26: dict(lid='proud', gaze=(-4, 0), brow=('flat', 'arched'), mouth='smug'),
    1000: dict(lid='closed'),
    1001: dict(lid='drowsy'),
    1700: dict(lid='closed', brow='cross', mouth='pout'),
    1701: dict(lid='glare', brow='cross', mouth='pout'),
    1900: dict(lid='closed', brow='cross', mouth='pout', blush=2.1),  # 9 のまばたき
    1901: dict(lid='glare', brow='cross', mouth='pout', blush=2.1),
}

POSES = {
    2: dict(lid='wide', brow='raised', mouth='open', blush=1.3, dip=-2, head='translate(0 -5)', fan=(704, 613, 125, 16, 152), hand=(lambda: grip(694, 598, 12),),
            arms=arms(elbow(2 * MID - 356, 746, 1), elbow(614, 764)), front=(hand_on_chest, raised_arm)),
    4: dict(lid='sad', brow='sad', mouth='frown', gloom=.62, dip=8, head='translate(0 15)', fan=(655, 958, -33, -122, 128), hand=(hanging_hand,),
            arms=arms(arms_hanging, none)),
    5: dict(lid='smile', brow='calm', mouth='laugh', blush=1.4, dip=-6, head='translate(0 -4) rotate(-11 500 490)', swing=(24, 0), fan=(646, 562, 124, 15, 146), hand=(lambda: grip(637, 546, 1),),
            arms=arms(hand_on_hip, elbow(646, 748), 24), front=(arm_aloft,)),
    8: dict(lid='drowsy', brow='flat', fan=(541, 588, 151, 29, 132), hand=(lambda: grip(543, 567, -3),),
            arms=arms(None, elbow(620, 766)), front=(arm_across,)),
    27: dict(lid='musing', gaze=(8, -8), brow=('calm', 'arched'), mouth='tiny', closed=(584, 592, 32), hand=(lambda: grip(585, 574, -4),),
             arms=arms(None, elbow(644, 774)), front=(arm_to_chin,)),
    29: dict(lid='wide', brow='worried', mouth='o', blush=1.3, stage='translate(0 -74)', body=float_body, foot=pointed_foot, hair=flare, fan=(731, 786, 112, 3, 152),
             arms=arms(elbow(2 * MID - 362, 750, 1), None),
             swap={c.shoes: dangling_shoes},
             front=(startled_arm, lambda: grip(396, 572, 4, True))),
    1010: dict(curtsy(6, (-14, -44), 26, ((462, 1511, 1, 0), (538, 1511, 1, 0))), dip=2, head='translate(0 3)'),
    1011: dict(curtsy(20, (-62, -56), 84, ((447, 1492, .88, 9), (500, 1511, 1.04, 0))), dip=5, head='translate(0 9)', foot=stepped_foot),
}
POSES[1010]['arms'] = arms(pinched_arm(0, 0, 0))
POSES[1011]['arms'] = arms(pinched_arm(-48, -12, 6))

SURFACES = {**FACES, **POSES}
ANTHONY = (10, 11, 12, 19)
UNDER = {29: ground_shadow}  # 絵のいちばん下に、動かさずに描くもの


def sheet(here):
    """描いてある絵を並べた見本。上の段に顔、下の段に全身を置く。アンソニー（anthony.py）の絵もあれば最後に並べる。"""
    from PIL import Image, ImageDraw
    ims = {}
    for n in (*SURFACES, *ANTHONY):
        p = os.path.join(here, f'surface{n:02}.png')
        if os.path.exists(p):
            im = Image.open(p).convert('RGBA')
            ims[n] = Image.alpha_composite(Image.new('RGBA', im.size, '#dde4ea'), im).convert('RGB')
    W, box, cols = 256, (330, 250, 670, 530), 6
    fh, ph = round(W * 280 / 340), round(W * 1.5)
    faces, poses = [n for n in ims if n in FACES], [n for n in ims if n not in FACES]
    pw = W * cols // 4
    ph = round(pw * 1.5)
    rows = lambda k, n: (len(k) + n - 1) // n
    o = Image.new('RGB', (W * cols, fh * rows(faces, cols) + ph * rows(poses, 4)), '#fff')
    d = ImageDraw.Draw(o)
    for i, n in enumerate(faces):
        x, y = i % cols * W, i // cols * fh
        o.paste(ims[n].crop(box).resize((W, fh), Image.LANCZOS), (x, y))
        d.text((x + 6, y + 4), str(n), fill='#333')
    for i, n in enumerate(poses):
        x, y = i % 4 * pw, fh * rows(faces, cols) + i // 4 * ph
        o.paste(ims[n].resize((pw, ph), Image.LANCZOS), (x, y))
        d.text((x + 6, y + 4), str(n), fill='#333')
    o.save(os.path.join(here, 'sheet.png'))


if __name__ == '__main__':
    args = sys.argv[1:]
    outfit = 'dress'
    if '--outfit' in args:
        i = args.index('--outfit')
        outfit = args[i + 1]
        del args[i:i + 2]
    item = 'western'
    if '--fan' in args:
        i = args.index('--fan')
        item = args[i + 1]
        del args[i:i + 2]
    hat = None
    if '--hat' in args:
        i = args.index('--hat')
        hat = args[i + 1]
        del args[i:i + 2]
    plain = '--no-tiara' in args
    if plain:
        args.remove('--no-tiara')
    glasses = '--glasses' in args
    if glasses:
        args.remove('--glasses')
    bare = '--no-rose' in args
    if bare:
        args.remove('--no-rose')
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'surfaces' + (f'_{outfit}' if outfit != 'dress' else '') + (f'_{item}' if item != 'western' else '') + ('_plain' if plain else '') + ('_norose' if bare else '') + ('_glasses' if glasses else '') + (f'_hat_{hat}' if hat else ''))
    os.makedirs(here, exist_ok=True)
    done = []
    for n in [] if args == ['--sheet'] else map(int, args or SURFACES):
        c.start()
        UNDER.get(n, none)()
        c.draw(outfit, dict(SURFACES[n], tiara=not plain, rose=not bare, hat=hat, glasses=glasses, item=item))
        s = os.path.join(here, f'surface{n:02}.svg')
        with open(s, 'w', encoding='utf-8', newline='\n') as fp:
            fp.write(svg())
        done.append(s)
    if done:
        c.render(done)
    sheet(here)
