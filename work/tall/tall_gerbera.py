"""約 5.5 頭身のクローディアの「ガーベラ」。素体（tall_body.py）の輪郭に、ゆとりを足して仕立てる。

体に付く所（ブラウス、コルセット、袖、ケープ、ブーツ）は、素体の縁からの隔たりで形を決める。
スカートだけは体から離れるので、くびれから裾までの外形の線を決め、work/surfaces_svg/gerbera.py の型紙をその線に合わせて写す。

python tall_gerbera.py          # 立ち絵
python tall_gerbera.py --fit    # 服の下の素体を線で透かした確認図
"""
import sys
from tall_body import *
import gerbera as g
from gerbera import W, WS, WD, NV, NVS, NVH, NVL, OR, ORS, GD

WL = g.WL = g.FRL = '#54435F'


def grow(line, e):
    """縁の線を、進む向きの右手側（画面左の腕や脚では体の外側）へ e だけ離す。"""
    r = []
    for i, p in enumerate(line):
        a, q = line[max(0, i - 1)], line[min(len(line) - 1, i + 1)]
        dx, dy = q[0] - a[0], q[1] - a[1]
        l = math.hypot(dx, dy)
        k = e[i] if isinstance(e, (list, tuple)) else e
        r.append((p[0] - dy / l * k, p[1] + dx / l * k))
    return r


# ---------------------------------------------------------------- スカートの型紙を写す
# (型紙の高さ, 型紙の半身の幅, この絵の高さ, この絵の半身の幅)。裾はブーツの履き口のすぐ上で終わり、タイツが少しだけ覗く
SKIRT = [(700, 66, 838, 98), (758, 68, 899, 116), (780, 96, 916, 128), (830, 128, 950, 149), (915, 178, 1021, 174), (1015, 236, 1107, 192), (1130, 293, 1209, 215), (1255, 338, 1325, 239), (1381, 374, 1442, 261), (1470, 392, 1529, 273)]


def skirt(x, y):
    for (a, p, s, u), (d, q, t, v) in zip(SKIRT, SKIRT[1:]):
        if y <= d:
            break
    k = (y - a) / (d - a)
    return CX + (x - CX) * (u + (v - u) * k) / (p + (q - p) * k), s + (t - s) * k


def cut(f):
    """型紙で描く部品を、この絵のスカートに合わせる。"""
    def h():
        keep, c.fit = c.fit, skirt
        warp[0] = skirt
        f()
        warp[0], c.fit = None, keep
    return h


def still(f, size):
    """花や若枝の形は歪めず、位置だけを布に合わせる。"""
    def h(x, y, r, *a, **k):
        x, y = g.placed(x, y)
        keep, warp[0], pose[0] = (warp[0], pose[0]), None, None
        f(x, y, r * size, *a, **k)
        warp[0], pose[0] = keep
    return h


PRINTED, SPRIG = g.printed, g.sprig


def ear(x, y, h, col, lean=0, w=4):
    """若枝。橙の布に付くものは、帯の幅に収まる大きさにして、右の布では傾きも裏返す。"""
    if col == '#FFD27A':
        m = -1 if x > CX else 1
        x, h, lean, w = x + 4 * m, h * .82, lean * .7 * m, w * .85
    SPRIG(x, y, h, col, lean, w)


def along(depth, w, col):
    """垂れる布の、裾に沿う金の線。布の折り目から外へはみ出さないように、折り目の分だけ内側から始める。"""
    def f(a, b, ext):
        dx, dy = b[0] - a[0], b[1] - a[1]
        l = math.hypot(dx, dy)
        n = (dy / l * depth, -dx / l * depth)
        s = -.1 if ext else (depth + 6) * 1.1 / l
        ink([(a[0] + n[0] + dx * s, a[1] + n[1] + dy * s), ((a[0] + b[0]) / 2 + n[0], (a[1] + b[1]) / 2 + n[1] + 3), (b[0] + n[0] + dx * .1, b[1] + n[1] + dy * .1)], col, w, 0, 0)
    return f


def inner(f):
    """tailored の付いた関数の中身。"""
    return next(q.cell_contents for q in f.__closure__ if callable(q.cell_contents))


# ---------------------------------------------------------------- ブーツ
def boot():
    """ふくらはぎの下で止まる編み上げ。脚の縁から 5 ほど離す。"""
    T = 1590  # 履き口の高さ
    o = [(x - 5, y) for x, y in [(at(LEG_OUT, y), y) for y in (T, 1650, 1710, 1765, 1812)]]
    i = [(x + 5, y) for x, y in [(at(LEG_IN, y), y) for y in (T, 1650, 1710, 1765, 1812)]]
    foot = [(379, 1846), (370, 1874), (365, 1896), (368, 1918, 'c'), (396, 1925), (429, 1927), (465, 1923, 'c'), (473, 1902), (469, 1876), (458, 1846)]
    with shape([o[0] + ('c',)] + o[1:] + foot + i[:0:-1] + [i[0] + ('c',)], W, NVL, 3):
        fill(sp([(437, 1580), (439, 1700), (431, 1800), (439, 1850), (449, 1930), (485, 1930), (485, 1580)]), WS)
        fill(sp([(335, 1580, 'c'), (485, 1580, 'c'), (485, 1638, 'c'), (409, 1654), (335, 1638, 'c')]), WD, .7)
        fill(sp([(353, 1893), (382, 1877), (418, 1870), (454, 1877), (485, 1893), (485, 1940), (353, 1940)]), NV)
        fill(sp([(455, 1880), (463, 1902), (453, 1940), (490, 1940), (490, 1890)]), NVS)
        ink([(383, 1899), (395, 1888), (411, 1884)], NVH, 7, .4, .5)
        ink([(353, 1893), (382, 1877), (418, 1870), (454, 1877), (485, 1893)], GD, 3.6, 0, 0)
        fill(sp([(353, 1908), (391, 1916), (431, 1918), (485, 1908), (485, 1940), (353, 1940)]), '#4A2F3A')
        ink([(353, 1908), (391, 1916), (431, 1918), (485, 1908)], NVL, 2.6, 0, 0)
        ink([(376, 1800), (387, 1807), (398, 1808)], WL, 2.2, .1, .7)
        ink([(453, 1806), (444, 1813), (436, 1814)], WL, 2.2, .1, .7)
    rows = []
    for y in range(1660, 1861, 25):
        m = (at(LEG_OUT, y) + at(LEG_IN, y)) / 2 if y < 1812 else 416
        w = 17 if y < 1780 else 17 + (y - 1780) * .06
        rows.append(((m - w, y), (m + w, y)))
    for (p, q), (r, s) in zip(rows, rows[1:]):
        ink([q, r], ORS, 4.6, .05, .05)
        ink([p, s], OR, 4.6, .05, .05)
    for r in rows:
        for x, y in r:
            g.stud(x, y, 2.4)
    (a, _), (z, _) = o[0], i[0]
    ruffle([(a + 3, T), (408, T + 8), (z - 3, T)], [(a - 6, T - 18), (408, T - 12), (z + 6, T - 18)], 7, 4, W, WS, WL, 2)
    with shape([(a - 4, T - 2, 'c'), (408, T + 7), (z + 4, T - 2, 'c'), (z + 2, T + 36, 'c'), (408, T + 45), (a - 2, T + 36, 'c')], NV, NVL, 3):
        fill(sp([(z - 20, T - 8), (z + 20, T - 8), (z + 20, T + 60), (z - 24, T + 60)]), NVS)
        ink([(a + 8, T + 7), (a + 24, T + 12)], NVH, 6, .3, .5)
        ink([(a - 9, T + 28), (408, T + 37), (z + 9, T + 28)], GD, 4.2, 0, 0)


TW, TWS, TWD = '#F6F0F5', '#DDD0E0', '#C7B6CF'  # 白タイツ。フリルの白と見分けが付くように、わずかに落とす


def tights():
    """冬物の厚い白タイツ。素足をすっかり覆う。"""
    line = LEG_OUT + FOOT[1:-1] + LEG_IN[::-1]
    with strand(sharp(line), (), TW, WL):
        c.tone(LEG_OUT, LEG_IN, .74, 1.1, TWS)
        for t in (.12, .26, .4, .54, .68):  # 縦の編み目
            c.ink(c.across(LEG_OUT, LEG_IN, t, .1, .98), TWS, 2.2, .1, .1, .9, raw=True)
        fill(sp([(320, 1300), (352, 1544), (380, 1536), (409, 1533), (438, 1536), (468, 1544), (500, 1300)]), TWD, .75)  # 裾の落ち影
    ink(line, WL, 2.8, .02, .02)


def feet():
    for m in (False, True):
        f = lambda: contour(tights, boot)
        mirrored(f) if m else f()


# ---------------------------------------------------------------- 胴
WAIST = [(376, 902, 'c'), (416, 921), (459, 952), (CX, 972, 'c')]
TOP = [(CX - half(772) - 5, 772, 'c'), (414, 762), (459, 762), (CX, 780, 'c')]


def blouse():
    e = 5
    B = [(463, 512, 'c'), (460, 526), (438, 536), (408, 545), (380, 555), (372, 580), (386, 622)] + eased([(660, e), (700, e + 2), (745, e), (768, e - 1)])
    B[-1] += ('c',)
    with shape(B + R(B)[::-1], W, WL, 2.8):
        def half_(q):
            fill(sp(q([(370, 600), (404, 650), (414, 710), (440, 790), (360, 800)])), WS)
            fill(sp(q([(414, 738), (448, 756), (486, 750), (494, 792), (404, 792)])), WS)
            for z in ([(428, 774), (420, 730), (424, 688)], [(452, 774), (446, 726), (452, 676)]):
                ink(q(z), WL, 2.2, .1, .7)
        both(half_)
        fill(sp([(462, 508), (534, 508), (538, 534), (CX, 546), (460, 534)]), WS)
    for m, q in enumerate((lambda p: p, R)):
        ruffle(q([(491, 570), (490, 660), (491, 776)]), q([(476, 570), (471, 660), (475, 776)]), 10, 4, W, WS, WL, 1.8, m)
    fill(poly([(489, 570), (507, 570), (507, 778), (489, 778)]), W, 1, f'stroke="{WL}" stroke-width="1.8"')
    for y in (672, 706, 740):
        g.stud(CX, y, 4.6)


def corset():
    """胸の下からくびれを締めて、腰骨に掛かる所まで。脇の線は素体の縁そのままに、3 ほど離す。"""
    side = eased([(794, 3), (815, 3), (834, 3), (856, 3), (880, 3)])
    low = [(CX - half(902) - 4, 902, 'c')] + WAIST[1:]
    top, waist = TOP + R(TOP[:-1])[::-1], low + R(low[:-1])[::-1]
    with shape(top + R(side) + waist[::-1] + side[::-1], NV, NVL, 3.2):
        def half_(q):
            fill(sp(q([(376, 756), (412, 792), (426, 826), (420, 866), (420, 930), (360, 930), (360, 890)])), NVS)
            ink(q([(437, 768), (446, 812), (444, 858), (450, 942)]), NVL, 2.6, 0, .1)
            ink(q([(445, 780), (454, 820), (452, 862), (457, 926)]), NVH, 4, .4, .4, .8)
        both(half_)
        for z in (top, waist):
            for k, col in ((11, GD), (6, NV)):
                emit(f'<path d="{sp(z, False)}" fill="none" stroke="{col}" stroke-width="{2 * k}" stroke-linejoin="miter"/>')
        ink([(CX, 788), (CX, 958)], NVL, 2.4, 0, 0)
    for y in (814, 853, 892):
        for x in (480, 516):
            g.stud(x, y, 5.6)


def chain():
    p = resample(sample([(380, 905), (424, 933), (506, 951), (588, 924)]), 17)
    for i, ((x, y), (x1, y1)) in enumerate(zip(p, p[1:])):
        a = math.degrees(math.atan2(y1 - y, x1 - x))
        for col, w in ((g.GOL, 6.4), (g.GO, 3.4)):
            emit(f'<ellipse cx="{(x + x1) / 2:.1f}" cy="{(y + y1) / 2:.1f}" rx="7" ry="{4.6 if i % 2 else 2.4}" fill="none" stroke="{col}" stroke-width="{w}" transform="rotate({a:.1f} {(x + x1) / 2:.1f} {(y + y1) / 2:.1f})"/>')
    x, y = p[-1]
    for col, w in ((g.GOL, 8.5), (g.GO, 5.5), (g.GOH, 1.6)):
        emit(f'<circle cx="{x + 4:.1f}" cy="{y + 13:.1f}" r="13" fill="none" stroke="{col}" stroke-width="{w}"/>')
    g.tassel(x + 5, y + 27, .92)


# ---------------------------------------------------------------- 袖、ケープ
def sleeve():
    """上腕は腕に沿わせ、肘から先をふくらませて手首で絞る。"""
    o = grow(ARM_OUT[1:-1], [5, 6, 5.5, 5.5, 5.5, 6, 8, 11, 14.5, 11])
    i = grow(ARM_IN[:-1], [-4, -4, -3.5, -4.5, -6, -9, -11, -8])
    n, m = ARM_OUT[-1], ARM_IN[-1]
    cuff = [(n[0] - 4, n[1] - 11), (m[0] + 4, m[1] - 5)]
    end = [(n[0] - 13, n[1] + 13), (m[0] + 7, m[1] + 21)]
    g.sleeve([o[0] + ('c',)] + o[1:], [i[0] + ('c',)] + i[1:], cuff, end,
             ([(262, 1031), (259, 1001), (267, 967)], [(276, 1034), (279, 1003), (289, 971)], [(289, 1036), (300, 1009), (313, 982)], [(352, 834), (337, 843), (320, 842)]))


def limb():
    """袖から出た手。腕は袖の下に収まるので、手首から先だけを見せる。"""
    i = nid('c')
    defs.append(f'<clipPath id="{i}"><path d="M200 1040H345V1200H200Z"/></clipPath>')
    emit(f'<g clip-path="url(#{i})">')
    arm()
    emit('</g>')
    sleeve()


def cape_half(q):
    """肩に掛けた短いケープ。肩先から 7 離し、上腕の中ほどで終わる。外側の縁は、腕の開きに付いて動く。"""
    k = OPEN / 6
    outer = [(470, 526, 'c'), (438, 531), (408, 540), (373, 549), (344 - 2 * k, 571), (329 - 6 * k, 613), (320 - 11 * k, 668)]
    hem = [(312 - 14 * k, 708, 'c'), (346 - 10 * k, 728), (390, 727), (430, 702), (460, 660, 'c')]
    with shape(q(outer + hem + [(480, 600), (490, 546, 'c')]), W, WL, 2.8):
        fill(sp(q([(484, 520), (456, 580), (440, 640), (428, 716), (470, 680), (496, 570)])), WS)
        fill(sp(q([(388, 556), (368, 610), (360, 736), (388, 736), (390, 620)])), WS, .8)
        ink(q([(420, 566), (406, 630), (406, 712)]), WL, 2.2, .6, .1, .7)
        ink(q([(292 - 16 * k, 684)] + [(x + 2, y - 13) for x, y, *_ in hem[1:-1]] + [(452, 652), (473, 594), (484, 540)]), GD, 4.8, 0, 0)
        if q is R:
            x, y = q([(348 - 10 * k, 672)])[0]
        else:
            x, y = 348 - 10 * k, 672
        PRINTED(x, y, 17, OR, GD, 8)


def cape_shadow(q):
    fill(sp(q([(284, 700), (312, 742), (366, 748), (404, 740), (438, 716), (466, 676), (440, 640), (350, 640)])), WD, .7)


def collar():
    emit('<g transform="translate(-3 14)">')
    g.collar()
    emit('</g>')


# ---------------------------------------------------------------- 全体
g.printed, g.sprig, g.along = still(PRINTED, .82), still(ear, .85), along


def hips():
    fill(sp([(410, 850, 'c'), (586, 850, 'c'), (600, 915, 'c'), (396, 915, 'c')]), NV)


def layers():
    """(部位の名前, 描き方) を奥から順に並べる。"""
    side = lambda: group(SWING, limb)
    return [
        ('後ろ髪', behind),
        ('足', feet),
        ('体', lambda: contour(trunk)),
        ('スカート', lambda: contour(hips, cut(inner(g.petticoat)), cut(inner(g.drapes)))),
        ('胴', lambda: contour(blouse, corset, chain)),
        ('右手', lambda: contour(side)),
        ('左手', lambda: contour(lambda: mirrored(side))),
        ('ケープ', lambda: (contour(lambda: both(cape_half)), collar())),
        ('頭', face(True)),
    ]


def dressed():
    for _, f in layers():
        f()


def fitted():
    """服を薄くして、素体の縁を青い線で重ねる。"""
    group('opacity=".45"', dressed)
    for q in (lambda p: p, R):
        for z in (NECK, SIDE, LEG_OUT + FOOT[1:-1] + LEG_IN[::-1]):
            emit(f'<path d="{sp(q(z), False)}" fill="none" stroke="#1560C8" stroke-width="2.4"/>')
    lines = lambda: [emit(f'<path d="{sp(z, False)}" fill="none" stroke="#1560C8" stroke-width="2.4"/>') for z in (ARM_OUT, ARM_IN)]
    group(SWING, lines)
    mirrored(lambda: group(SWING, lines))


if __name__ == '__main__':
    jobs = [(source(dressed, 'gerbera'), 'tall-gerbera')]
    if '--fit' in sys.argv:
        jobs.append((source(fitted, 'gerbera'), 'tall-fit'))
    render(jobs)
