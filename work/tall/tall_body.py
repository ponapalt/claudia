"""クローディアの、約 5.5 頭身の素体。服（tall_gerbera.py）は、ここの輪郭を基準に仕立てる。

高さの割り付けは、参考の立ち絵の頭（帽子を除く）と関節の位置を測って決めた。平面の絵は奥行きが消えるので、その分を幅で補い、参考に近い太さにする（健康的に見せる）。
頭は work/surfaces_svg のものを同じ大きさで使い、首から下はすべてこの座標で描く。引き伸ばしはしない。

  頭頂 175 / あご 492 / 肩先 562 / 胸の下 745 / くびれ 815 / 腰のいちばん張る所 1050 / 股 1116 / 膝 1430 / 足首 1812 / 足の裏 1914

python tall_body.py
"""
import math
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'surfaces_svg'))
from pen import *
import pen
import claudia as c
import surfaces  # noqa: F401
from claudia import CX, Skin, H, WH, WHS, WHL, BR, BRL

c.HL = H['line'] = '#74492B'
c.SKL = Skin.line = '#7E4435'
VIEW = (98, 84, 800, 1870)
EDGE = '#33202B'

# ---------------------------------------------------------------- 素体の輪郭（画面左。右は CX で折り返す）
NECK = [(466, 470), (466, 510), (459, 528), (438, 540), (408, 550)]
ARM_OUT = [(408, 550), (378, 557), (353, 577), (340.5, 613), (332, 665), (322, 722), (308, 785), (298, 828), (288, 872), (274, 930), (261, 995), (254, 1046)]
ARM_IN = [(402, 640), (391, 690), (373, 750), (358.5, 808), (347, 848), (338.5, 890), (324.5, 950), (305.5, 1012), (292.5, 1050)]
SIDE = [(398, 640), (391, 685), (393, 735), (399, 775), (403, 815), (397, 852), (380, 898), (360, 950), (347, 1005), (341, 1050), (341, 1110)]
OPEN = 1.5  # 腕を開く角度（度）。腕と手の形は変えず、肩から回す。6 で、手がスカートから離れた A ポーズになる
SWING = f'transform="rotate({OPEN} 392 585)"'
LEG_OUT = [(341, 1110), (343, 1175), (350, 1255), (361, 1335), (369, 1395), (370, 1440), (363, 1490), (358, 1550), (361, 1615), (371, 1690), (383, 1760), (389, 1812)]
LEG_IN = [(494, 1116), (488, 1175), (479, 1255), (470, 1335), (461, 1395), (458, 1440), (459, 1490), (459, 1545), (455, 1615), (448, 1690), (444, 1760), (443, 1812)]
FOOT = [(389, 1812), (387, 1838), (381, 1862), (373, 1886), (375, 1903), (396, 1912), (429, 1914), (458, 1909), (468, 1894), (464, 1868), (450, 1840), (443, 1812)]


def at(line, y):
    """縁の線 line の、高さ y での x。"""
    p = sample(line)
    for (a, b), (d, e) in zip(p, p[1:]):
        if b <= y <= e:
            return a + (d - a) * (y - b) / ((e - b) or 1)
    return p[0][0] if y < p[0][1] else p[-1][0]


def half(y):
    """胴から腿までの、中心から外側の縁までの幅。"""
    return CX - at(SIDE if y < 1110 else LEG_OUT, y)


def eased(pairs):
    """(高さ, ゆとり) の並びを、体の外側をなぞる縁にする。"""
    return [(CX - half(y) - e, y) for y, e in pairs]


R = lambda p: mir(p, CX)
sharp = lambda p: [p[0][:2] + ('c',)] + list(p[1:-1]) + [p[-1][:2] + ('c',)]


def both(f):
    """画面左の片側を、裏返して右にも描く。"""
    f(lambda p: p)
    f(R)


# ---------------------------------------------------------------- 描く道具
def group(t, *parts):
    emit(f'<g {t}>')
    for p in parts:
        p()
    emit('</g>')


def contour(*parts):
    """部品のまとまりの外側に、太い輪郭を回す。"""
    group('filter="url(#edge)"', *parts)


def mirrored(*parts):
    """画面左の部品を、裏返して右に描く。"""
    group(f'transform="translate({2 * CX} 0) scale(-1 1)"', *parts)


def blush(x, y, rx, ry, op=.4):
    emit(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{rgrad([(0, "#F79C88", op), (1, "#FFC2B2", 0)])}"/>')


# ---------------------------------------------------------------- 脚
def leg():
    line = LEG_OUT + FOOT[1:-1] + LEG_IN[::-1]
    with strand(sharp(line), (), Skin.fill, Skin.line):
        c.tone(LEG_OUT, LEG_IN, .76, 1.1, Skin.shade, 1, 0, 1.0)
        fill(sp([(432, 1800, 'c'), (435, 1846), (441, 1880), (469, 1920), (485, 1880), (465, 1800, 'c')]), Skin.shade)
        fill(sp([(367, 1893), (397, 1902), (433, 1903), (477, 1892), (477, 1925), (367, 1925)]), Skin.shade)
        for x in (391, 404, 418, 435):
            ink([(x, 1912), (x + 1, 1900)], Skin.finger, 1.8, .1, .6)
        blush(413, 1424, 28, 20)
        ink([(396, 1441), (413, 1450), (431, 1442)], Skin.soft, 2.4, .4, .4)
        ink([(395, 1834), (400, 1838), (401, 1844)], Skin.soft, 2, .3, .5)
    ink(line, Skin.line, 2.8, .02, .02)


# ---------------------------------------------------------------- 胴
def trunk():
    body = NECK[:-1] + [(404, 551.5), (385, 561)]
    hips = SIDE + [(CX, 1140)]
    with strand([body[0] + ('c',)] + body[1:] + [(392, 610)] + hips[:-1] + [hips[-1] + ('c',)] + R(hips[:-1])[::-1] + R([(392, 610)]) + R(body)[:0:-1] + [R(body)[0] + ('c',)],
                (NECK, R(NECK), SIDE, R(SIDE)), Skin.fill, Skin.line, 2.8):
        fill(sp([(464, 470), (467, 514), (482, 527), (506, 528), (526, 516), (533, 470)]), '#F0B5A2')

        def half_(q):
            fill(sp(q([(390, 640), (412, 690), (424, 740), (437, 780), (440, 820), (434, 860), (420, 905), (404, 960), (396, 1110), (360, 1110), (370, 900)])), Skin.shade)
            ink(q([(432, 556), (450, 556), (468, 561), (484, 570)]), Skin.soft, 2.8, .45, .3)
        both(half_)


# ---------------------------------------------------------------- 腕と手
HAND = (273, 1047), 5, .95, 1.05  # 手首の中心、回す角度、幅と長さの倍率


def hand_pose(x, y):
    """手の点（手首の中心が原点、下が指先、右が体の側）を、腕の先へ置く。"""
    (p, q), t, k, l = HAND
    s, r = math.sin(math.radians(t)), math.cos(math.radians(t))
    x, y = x * k, y * l
    return p + x * r - y * s, q + x * s + y * r


PALM = '#F6C6B4'  # 陰になる掌


def hand():
    """自然に下ろした手。掌は腿を向くので、手前に人差し指と親指が見え、残りの指は体の側へ軽く曲がって奥に重なる。"""
    keep, pose[0] = pose[0], hand_pose
    # 奥の小指から順に、薬指、中指
    for pts in ([(4, 34), (16, 47), (28, 56), (36, 58), (39, 53), (35, 46), (24, 36), (12, 26)],
                [(-2, 42), (10, 58), (23, 69), (31, 72), (35, 67), (31, 59), (21, 48), (10, 34)],
                [(-9, 46), (-1, 64), (10, 78), (18, 83), (23, 79), (21, 70), (14, 58), (6, 42)]):
        with shape(pts, Skin.shade, Skin.finger, 2.2):
            fill(sp([(a - 5, b + 4) for a, b in pts]), PALM, .7)
    fill(sp([(-12, 10), (-10, 40), (-6, 50), (4, 48), (12, 38), (16, 20), (10, 6)]), PALM)
    # 手の甲から人差し指。手首から指先まで、一本の輪郭で落とす
    back = [(-20, -4), (-21, 12), (-23, 28), (-24, 42), (-21, 56), (-15, 71), (-10, 85), (-6, 93), (-1, 94), (2, 88), (1, 76), (-3, 62), (-9, 49), (-9, 38), (-5, 26), (2, 14)]
    fill(sp(sharp(back + [(8, -4)])), Skin.fill)
    fill(sp([(-1, 95), (2, 88), (1, 76), (-3, 62), (-9, 49), (-10, 54), (-7, 66), (-4, 78), (-4, 90)]), Skin.shade)
    ink(back[8:-1], Skin.line, 2.2, .1, .5)
    ink(back[:10], Skin.line, 2.8, 0, .08)
    # 親指。手首の内側から、人差し指に添って下りる
    thumb = [(-3, 16), (-4, 30), (-4, 43), (-1, 51), (4, 52), (8, 46), (11, 34), (15, 20), (19, 8), (20, -4)]
    fill(sp(sharp(thumb) + [(0, -4, 'c')]), Skin.fill)
    fill(sp([(4, 52), (8, 46), (11, 34), (15, 20), (19, 8), (20, -5, 'c'), (9, -5, 'c'), (9, 12), (7, 28), (5, 40)]), Skin.shade)
    ink(thumb[:6], Skin.line, 2.3, .5, .1)
    ink(thumb[4:], Skin.line, 2.8, .08, 0)
    pose[0] = keep


def arm():
    """腕は手首まで。手を先に描いて、手首で輪郭をつなぐ。"""
    hand()
    with strand(sharp(ARM_OUT) + sharp(ARM_IN)[::-1], (), Skin.fill, Skin.line):
        c.tone(ARM_OUT[2:], ARM_IN, .74, 1.1, Skin.shade)
        ink([(348, 833), (336, 840), (322, 839)], Skin.soft, 2.4, .1, .7)
    ink(ARM_IN, Skin.line, 2.8, .12, 0)
    ink(ARM_OUT, Skin.line, 2.8, .04, 0)


# ---------------------------------------------------------------- 肌着
def drawers():
    """腿に沿う膝上のドロワーズ。"""
    def one(q):
        a, b = CX - half(1318) - 7, 478
        ruffle(q([(a + 1, 1312), (414, 1322), (b - 1, 1314)]), q([(a - 5, 1342), (412, 1353), (b + 3, 1344)]), 9, 6, WH, WHS, WHL, 2.2)
        side = eased([(870, 3), (950, 4), (1050, 7), (1110, 8), (1170, 7), (1240, 8)]) + [(a, 1318, 'c')]
        with shape([side[0] + ('c',)] + side[1:] + [(414, 1327), (b, 1319, 'c'), (489, 1220), (CX - .5, 1126, 'c'), (CX, 860, 'c')], WH, WHL, 2.6):
            fill(sp([(500, 1090), (478, 1140), (464, 1230), (456, 1330), (510, 1330)]), WHS)
            for z in ([(380, 1316), (374, 1270), (374, 1230)], [(420, 1322), (415, 1280), (418, 1245)], [(442, 1320), (445, 1285), (452, 1255)]):
                ink(z, WHL, 2, .1, .7)
        d = sp([(a, 1316), (414, 1325), (b, 1317)], False)
        emit(f'<path d="{d}" fill="none" stroke="{BRL}" stroke-width="8"/><path d="{d}" fill="none" stroke="{BR}" stroke-width="5.6"/>')
    one(lambda p: p)
    mirrored(lambda: one(lambda p: p))


def chemise():
    """肩紐の付いた肌着。腰までは体に沿わせ、裾を腰骨に掛ける。"""
    side = eased([(650, 2), (690, 3), (740, 4), (780, 5), (815, 6), (855, 6), (900, 5), (948, 5)])
    both(lambda q: emit(f'<path d="{sp(q([(441, 541), (436, 590), (430, 652)]), False)}" fill="none" stroke="{WHL}" stroke-width="13"/><path d="{sp(q([(441, 541), (436, 590), (430, 652)]), False)}" fill="none" stroke="{WH}" stroke-width="9"/>'))
    low = side[-1]
    hem = [low, (430, 958), (CX, 964)]
    ruffle(hem + R(hem[:-1])[::-1], [(x, y + 20) for x, y in hem + R(hem[:-1])[::-1]], 17, 6, WH, WHS, WHL, 2.2)
    neck = [(side[0][0], 646), (430, 640), (466, 648), (CX, 660)]
    top = neck + R(neck[:-1])[::-1]
    with shape(sharp(top) + R(side)[1:-1] + sharp(R(hem) + hem[-2::-1]) + side[-2:0:-1], WH, WHL, 2.6):
        def half_(q):
            fill(sp(q([(370, 640), (408, 690), (416, 740), (426, 790), (422, 850), (400, 910), (384, 970), (330, 970)])), WHS)
            ink(q([(414, 738), (434, 748), (456, 746)]), WHL, 2, .3, .6, .5)
            for z in ([(410, 956), (420, 905), (436, 850)], [(456, 961), (459, 910), (467, 860)], [(404, 805), (424, 812), (444, 810)]):
                ink(q(z), WHL, 2, .1, .7)
        both(half_)
        ink([(CX, 676), (CX, 780), (CX, 962)], WHL, 2, .1, .1, .7)
        for y in (712, 756, 800):
            emit(f'<circle cx="{CX + 6}" cy="{y}" r="3.4" fill="{WHS}" stroke="{WHL}" stroke-width="1.4"/>')
    ruffle(top, [(x, y + 13) for x, y in top], 15, 4, WH, WHS, WHL, 1.8)
    for a in (-155, -25, 62, 118):
        leaf(CX + 1, 674, a, 17, 10, BR, BRL, 1.8)


# ---------------------------------------------------------------- 髪
def curls():
    """開いた腕の外側へ垂れる縦ロール。巻きの先が腕に隠れず、外側に見える長さで止める。"""
    keep = c.curl
    c.curl = lambda rolls, tail, m=None, *a: keep([(217, 319, 637, 809), (220, 314, 752, 900)], (214, 284, 850, 950), m, *a)
    c.big_curls()
    c.curl = keep


def behind():
    contour(c.back_hair, curls)


def face(ornaments):
    return lambda: contour(c.curl_rolls, lambda: c.head(ornaments, c.now['look']))


def bare():
    """肌だけの体。服の下に透かして、仕立てを確かめるのにも使う。"""
    contour(leg)
    contour(lambda: mirrored(leg))
    contour(trunk)


def arms():
    side = lambda: group(SWING, arm)
    contour(side)
    contour(lambda: mirrored(side))


def underwear():
    behind()
    bare()
    contour(drawers, chemise)
    arms()
    face(False)()


EDGE_FILTER = (f'<filter id="edge" x="-10%" y="-10%" width="120%" height="120%"><feComponentTransfer in="SourceAlpha"><feFuncA type="linear" slope="12" intercept="-11"/></feComponentTransfer><feGaussianBlur stdDeviation="1.4"/><feComponentTransfer result="d"><feFuncA type="linear" slope="9" intercept="-.45"/></feComponentTransfer>'
               f'<feFlood flood-color="{EDGE}"/><feComposite in2="d" operator="in"/><feMerge><feMergeNode/><feMergeNode in="SourceGraphic"/></feMerge></filter>')


def source(draw, outfit='base'):
    """描き方を呼んで、SVG の文字列にする。"""
    c.start()
    c.now.update(outfit=c.OUTFITS[outfit], look=dict(c.LOOK), cuffs=[], worn=c.posture)
    defs.append(EDGE_FILTER)
    draw()
    x, y, w, h = VIEW
    return svg(w, h).replace('viewBox="0 0 1024 1536"', f'viewBox="{x} {y} {w} {h}"')


def render(jobs):
    """(SVG, 出力名) を、縦横 2 倍の透過 PNG と、地の色を敷いた見本にする。"""
    from playwright.sync_api import sync_playwright
    from PIL import Image
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--disable-gpu'])
        t = b.new_page(viewport=dict(width=VIEW[2], height=VIEW[3]), device_scale_factor=2)
        for s, name in jobs:
            path = os.path.join(HERE, name)
            with open(path + '.svg', 'w', encoding='utf-8', newline='\n') as fp:
                fp.write(s)
            t.set_content('<style>*{margin:0}svg{display:block}</style>' + s)
            t.screenshot(path=path + '.png', omit_background=True)
            im = Image.open(path + '.png').convert('RGBA')
            bg = Image.new('RGBA', im.size, '#FAF5EA')
            bg.alpha_composite(im)
            bg.convert('RGB').save(path + '-preview.png')
        b.close()


if __name__ == '__main__':
    render([(source(underwear), 'tall-body')])
