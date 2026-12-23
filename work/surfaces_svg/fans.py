"""クローディアの扇の種類。着せ替え「扇」で持ち替えるもの。杖も、扇の一種として持つ。

種類ごとに、開いた形と閉じた形（27 番。先を口元に当てる）を描く。引数はどの種類も同じ。
  開いた形: (cx, cy) は要（手で握る所）、a0 から a1 は開く向き（度。右が 0、上が 90）、R は大きさ
  閉じた形: (x, y) は握る所、deg は左への倒れ、L は握る所から先までの長さ
扇を握る手は、このあとに手前へ重ねて描かれる（claudia.py の LOOK の hand）。
トランプや噴水などは props.py が足す。
種類を足すときは、ここか props.py の FANS に描き方を、build_shell.py の FANS と、シェルの descript.txt と surfacetable.txt に番号と名前を足す。
"""
from pen import *
import claudia as c
from claudia import BR, BRH, BRL, BRS, GO, GOH, GOL


class polar:
    """要を原点にして、向きと距離で点を決める。"""

    def __init__(self, cx, cy, mid):
        self.cx, self.cy, self.mid = cx, cy, mid

    def __call__(self, a, r):
        """a は中心線からの角度（反時計回り）、r は要からの距離。"""
        t = math.radians(self.mid + a)
        return self.cx + r * math.cos(t), self.cy - r * math.sin(t)

    def at(self, u, v):
        """v は中心線に沿った距離、u はそこから右へのずれ。"""
        t = math.radians(self.mid)
        return self.cx + v * math.cos(t) + u * math.sin(t), self.cy - v * math.sin(t) + u * math.cos(t)

    def arc(self, a, b, r, n=24):
        return [self(a + (b - a) * i / n, r) for i in range(n + 1)]

    def glow(self, R, stops):
        """要を中心に、外へ向かって変わる色。"""
        i = nid('g')
        st = ''.join(f'<stop offset="{o}" stop-color="{k}"/>' for o, k in stops)
        defs.append(f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{f(self.cx)}" cy="{f(self.cy)}" r="{f(R)}">{st}</radialGradient>')
        return f'url(#{i})'


def upright(draw):
    """閉じた形に付ける印。握る所を原点に、先を真上へ向けて描いた絵を、握る所へ運んで倒す。"""
    def g(x, y, deg, L=142):
        emit(f'<g transform="translate({x} {y}) rotate({-deg})">')
        draw(L)
        emit('</g>')
    return g


def spot(p, r, col, line=None, w=2):
    emit(f'<circle cx="{f(p[0])}" cy="{f(p[1])}" r="{r}" fill="{col}"' + (f' stroke="{line}" stroke-width="{w}"' if line else '') + '/>')


# ---------------------------------------------------------------- 洋扇（開いた形は claudia.py の fan）
@upright
def closed_fan(L):
    """閉じた扇。先から根元まで、幅のある棒として描く。"""
    body = [(-9.5, 34, 'c'), (-14, 6), (-15.5, -L, 'c'), (13, -L - 3, 'c'), (12, 6), (8, 34, 'c')]
    with shape(body, BR, BRL, 3):
        fill(poly([(4, 40), (6, -L - 8), (20, -L - 8), (20, 40)]), BRS)
        for u in (7.6, 10.2):
            ink([(u * .7, 34), (u, -L)], BRL, 1.5, .1, .1, .8)
        ink([(-10.5, 0), (-11.5, -L + 14)], BRH, 3.4, .3, .3, .8)
        for a, b in ((-L - 8, -L + 8), (-24, -8)):
            fill(poly([(-22, a), (22, a), (22, b), (-22, b)]), GO)
            for v in (a, b):
                ink([(-22, v), (22, v)], GOL, 2.2, 0, 0)
            ink([(-12, (a + b) / 2 + 1), (2, (a + b) / 2 - 1)], GOH, 3, .3, .5)
        # 蔓の飾り
        ink([(-4, -36), (-6.5, -58), (-2.5, -80), (-6, -104), (-4, -120)], GO, 2.4, .3, .3)
        for v, a in ((-46, -150), (-58, -35), (-72, -145), (-86, -35), (-100, -150), (-112, -40)):
            leaf(-4.5, v, a, 10, 6, GO)


# ---------------------------------------------------------------- 和扇: 藤色のぼかしに桜と金の砂子。親骨は黒塗り
VI, VIS, VIL = '#5B3A86', '#3F2766', '#2C1A48'
BAM, BAML = '#E2BE84', '#8A6233'
SAK = '#FFE3E6'


def blossom(x, y, r, a=0):
    for i in range(5):
        leaf(x, y, a + 72 * i, r, r * .95, SAK, '#D98FA6', 1.1)
    spot((x, y), r * .2, '#E58BA2')
    for i in range(5):
        t = math.radians(a + 72 * i)
        spot((x + r * .42 * math.cos(t), y + r * .42 * math.sin(t)), 1.3, GO)


def sensu(cx, cy, a0, a1, R):
    P = polar(cx, cy, (a0 + a1) / 2)
    h, n = abs(a1 - a0) / 2, 10
    st, r = 2 * h / n, R * .4
    # 骨。紙の下では細く、あいだは透ける
    for i in range(1, n):
        a = -h + st * i
        q = [P(a - 1.5, r + 6), P(a + 1.5, r + 6), P(a + 5, 14), P(a, -3), P(a - 5, 14)]
        emit(f'<path d="{poly(q)}" fill="{BAM}" stroke="{BAML}" stroke-width="1.5" stroke-linejoin="round"/>')
    # 地紙。折り山と折り谷で、縁がわずかに波打つ
    edge = [P(-h + st * i / 2, R + (3 if i % 2 else -2)) for i in range(2 * n + 1)]
    with shape(None, P.glow(R, [(.4, '#F3E6F2'), (.58, '#C9A9D6'), (.8, '#7B559F'), (1, VI)]), VIL, 3, d=poly(edge + P.arc(h, -h, r))):
        for i in range(n):
            a = -h + st * i
            fill(poly([P(a, r - 4), P(a, R + 8), P(a + st / 2, R + 8), P(a + st / 2, r - 4)]), VIS, .2)
            ink([P(a + st / 2, r), P(a + st / 2, R + 3)], VIL, 1.3, 0, .1, .45)
        k = R / 152
        # 金の砂子と霞
        for u, v, z in ((-.86, .6, 2), (-.7, .54, 1.5), (-.5, .62, 2.2), (-.22, .55, 1.6), (.02, .66, 2), (.3, .53, 1.8), (.55, .6, 2.2), (.8, .56, 1.5), (-.62, .7, 1.4), (.7, .7, 1.6), (.16, .78, 1.6), (-.1, .9, 1.8)):
            spot(P(-u * h, v * R), z, GO)
        for u, v, z, t in ((-.6, .84, 17, 10), (-.27, .72, 12, 40), (.32, .84, 19, 0), (.66, .77, 12, 25), (.05, .93, 9, 5), (-.86, .72, 9, 60)):
            x, y = P(-u * h, v * R)
            blossom(x, y, z * k, t)
        emit(f'<path d="{poly(edge, False)}" fill="none" stroke="{GO}" stroke-width="6"/>')
    # 親骨
    for m in (-1, 1):
        q = [P(m * h - 2, R + 2), P(m * h + 2, R + 2), P(m * h + 6, 18), P(m * h, -4), P(m * h - 6, 18)]
        emit(f'<path d="{poly(q)}" fill="#33252B" stroke="#1C1216" stroke-width="2" stroke-linejoin="round"/>')
        ink([P(m * h + .6, 26), P(m * h + .6, R - 8)], '#8A7078', 2, .2, .2)
    spot(P(0, 0), 4.5, GO, GOL)


@upright
def sensu_closed(L):
    with shape([(-8, 38, 'c'), (-11, 4), (-13, -L, 'c'), (11, -L - 2, 'c'), (10, 4), (7, 38, 'c')], '#33252B', '#1C1216', 3):
        # 二枚の親骨のあいだに、畳んだ地紙が覗く
        fill(poly([(-4, -L * .3), (-5.5, -L - 8), (5.5, -L - 8), (4, -L * .3)]), VI)
        fill(poly([(-4, 44), (-4, -L * .3), (4, -L * .3), (3, 44)]), BAM)
        for u in (-1.7, 1.7):
            ink([(u, 38), (u * 1.4, -L)], VIL, 1.5, .1, .1, .8)
        ink([(-8, 0), (-9.5, -L + 10)], '#8A7078', 2.4, .3, .3)
        fill(poly([(-5.5, -L - 8), (5.5, -L - 8), (5.5, -L + 4), (-5.5, -L + 4)]), GO)
    # 房
    spot((0, 30), 3.6, GO, GOL)


# ---------------------------------------------------------------- ハリセン: 厚紙の蛇腹。握りは朱の布テープ
PA, PAS, PAL = '#FFFBF3', '#DDD3CB', '#80685C'
TP, TPS, TPL = '#C9402F', '#97291F', '#64170F'


def pleats(P, h, R, n=8, foot=46, tail=52, w=15):
    """蛇腹に折った厚紙。h は開く角度の半分、foot は紙が開き始める所、tail は握りの端。"""
    lo = [P.at(w * (2 * i / n - 1), foot - 6) for i in range(n + 1)]
    hi = [P(h - 2 * h * i / n, R + (6 if i % 2 else -7) * min(1, h / 20)) for i in range(n + 1)]
    with shape(None, PA, PAL, 3, d=poly(hi + lo[::-1])):
        for i in range(n):
            if i % 2:
                fill(poly([lo[i], hi[i], hi[i + 1], lo[i + 1]]), PAS)
        # 握りの際は、折り目が詰まって暗い
        fill(poly([P.at(-60, foot - 8), P.at(60, foot - 8), P.at(60, foot + 10), P.at(-60, foot + 10)]), PAS, .7)
        for i in range(1, n):
            ink([lo[i], hi[i]], PAL, 2.4 if i % 2 else 1.8, .1, .05)
    with shape(None, TP, TPL, 3, d=poly([P.at(-w - 1, foot), P.at(w + 1, foot), P.at(w - 2, -tail), P.at(2 - w, -tail)])):
        fill(poly([P.at(w * .35, foot + 4), P.at(w + 6, foot + 4), P.at(w + 6, -tail - 4), P.at(w * .35, -tail - 4)]), TPS)
        # 斜めに巻いたテープの重なり
        for v in range(-tail - 6, foot + 8, 14):
            ink([P.at(-w - 4, v), P.at(w + 4, v + 9)], TPL, 1.8, 0, 0, .8)
        ink([P.at(-w * .55, foot - 6), P.at(-w * .5, -tail + 6)], '#EE8A74', 3, .2, .2, .8)


def harisen(cx, cy, a0, a1, R):
    h = min(abs(a1 - a0) / 2, 37)
    pleats(polar(cx, cy, (a0 + a1) / 2), h, R * 1.1, tail=52 if R > 140 else 40 if R > 130 else 26)


@upright
def harisen_closed(L):
    pleats(polar(0, 0, 90), 7.5, L, n=6, tail=36, w=12)


# ---------------------------------------------------------------- ホタテ貝
SH, SHH, SHS, SHD, SHL = '#F4AE98', '#FFE6D8', '#DE8A78', '#C46A60', '#7E3B38'


def hotate(cx, cy, a0, a1, R):
    P = polar(cx, cy, (a0 + a1) / 2)
    h, n = min(abs(a1 - a0) / 2 + 6, 62), 11
    st = 2 * h / n
    R *= .98
    rim = lambda a, r: r * (1 - .17 * abs(a / h) ** 2.4)
    # 蝶番の耳
    for m in (-1, 1):
        with shape([P.at(0, 8) + ('c',), P.at(m * 34, 12) + ('c',), P.at(m * 33, 34), P.at(m * 40, 52) + ('c',), P.at(0, 60) + ('c',)], SH, SHL, 2.8):
            for v in (20, 30, 40):
                ink([P.at(m * 6, v - 4), P.at(m * 38, v)], SHS, 2, .1, .1)
    edge = [P.at(-13, 10), P(h, R * .42)]
    for i in range(n):
        a = h - st * i
        for t in range(7):
            b = a - st * t / 6
            edge.append(P(b, rim(b, R) + 6.5 * math.sin(t / 6 * math.pi)))
    edge += [P(-h, R * .42), P.at(13, 10)]
    with shape(None, P.glow(R, [(0, '#FBE3D2'), (.3, '#F8C4AE'), (.62, SH), (.86, '#EE9C88'), (1, '#FAD2C0')]), SHL, 3, d=poly(edge)):
        # 成長の輪
        for q, op in ((.46, .5), (.68, .6), (.84, .5)):
            z = [P(a, rim(a, R * q)) for a in [h - 2 * h * i / 40 for i in range(41)]]
            emit(f'<path d="{poly(z, False)}" fill="none" stroke="{SHD}" stroke-width="{f(R * .045)}" opacity="{op * .7:.2f}"/>')
        for i in range(n):
            a = h - st * (i + .5)
            fill(poly([P(a - st * .5, 12), P(a - st * .5, R + 9), P(a - st * .2, R + 9), P(a - st * .3, 12)]), SHD, .5)
            ink([P(a + st * .12, R * .3), P(a + st * .12, rim(a, R) - 3)], SHH, R * .034, .5, .2, .85)
        for i in range(1, n):
            a = h - st * i
            ink([P(a, 16), P(a, rim(a, R) + 2)], SHL, 2.2, .3, .05, .8)


@upright
def hotate_closed(L):
    """横から見た、口を閉じた二枚貝。"""
    top, k = -L, L + 10
    for m, w in ((1, 30), (-1, 25)):
        with shape([(0, top, 'c'), (m * w * .72, top + k * .2), (m * w, top + k * .5), (m * w * .62, top + k * .82), (0, top + k, 'c')], SH, SHL, 3):
            fill(sp([(m * w * .5, top), (m * w * .5, top + k * .5), (m * w * .2, top + k), (m * w * 1.4, top + k), (m * w * 1.4, top)]), SHS, .6)
            for u in (.3, .55, .8):
                ink([(0, top + 3), (m * w * u * .8, top + k * .26), (m * w * u, top + k * .52), (m * w * u * .5, top + k * .86)], SHL, 1.7, .2, .3, .75)
            ink([(m * w * .1, top + k * .16), (m * w * .19, top + k * .5), (m * w * .1, top + k * .74)], SHH, 4, .4, .4, .85)
    ink([(0, top), (1.5, top + k * .3), (-1.5, top + k * .6), (0, top + k)], SHL, 3.2, .05, .1)


# ---------------------------------------------------------------- イチョウの葉
IC, ICH, ICS, ICL = '#EDB321', '#FFE06A', '#CC8C14', '#7A4E0C'


def ginkgo(P, h, R, stalk=72, cleft=.34):
    # 葉柄
    q = [P.at(0, 26), P.at(1, 0), P.at(-3, -stalk * .55), P.at(-12, -stalk)]
    ink(q, ICL, 12, 0, 0)
    ink(q, '#A9A431', 7, 0, 0)
    n = 40
    top = []
    for i in range(n + 1):
        t = 1 - 2 * i / n  # 左の端が 1、右の端が -1
        r = R * (1 - .1 * abs(t) ** 3 - cleft * math.exp(-(t / .07) ** 2)) + 3.2 * math.sin(t * 17 + 1) + 2 * math.sin(t * 31)
        top.append(P(h * t, r))
    side = lambda m: [P(m * h * k, R * r) for k, r in ((.16, .13), (.5, .26), (.8, .5), (.95, .74))]
    d = sp([P.at(-3, 6) + ('c',)] + side(1) + [top[0]] + top[1:-1] + [top[-1]] + side(-1)[::-1] + [P.at(3, 6) + ('c',)])
    with shape(None, P.glow(R, [(0, '#A8AC3A'), (.22, '#D3B52E'), (.5, IC), (1, '#F7C93A')]), ICL, 3, d=d):
        # 切れ込みの右側は、少し伏せて暗い
        fill(poly([P(0, 10), P(-1, R * 1.1), P(-h * .5, R * 1.1), P(-h * .22, R * .4)]), ICS, .4)
        fill(poly([P(-h * .72, 10), P(-h * .74, R * 1.1), P(-h * 1.2, R * 1.1), P(-h * 1.2, 10)]), ICS, .4)
        for i in range(1, 22):
            t = 1 - 2 * i / 22
            ink([P(h * t * .55, R * .16), P(h * t * .88, R * .5), P(h * t, R * (.95 if abs(t) > .1 else .62))], ICS, 1.7, .3, .4, .85)
        for t in (.72, .45, .2, -.3, -.6):
            ink([P(h * t * .9, R * .5), P(h * t, R * .9)], ICH, 4, .5, .4, .8)


def icho(cx, cy, a0, a1, R):
    ginkgo(polar(cx, cy, (a0 + a1) / 2), min(abs(a1 - a0) / 2 + 6, 62), R, 72 if R > 140 else 56)


@upright
def icho_closed(L):
    ginkgo(polar(0, 0, 90), 24, L, 46, .16)


# ---------------------------------------------------------------- ピザ
CH, CHH, CHS = '#F7C95C', '#FFE9A6', '#E39A34'
CR, CRH, CRS, CRL = '#D08A45', '#EDBB78', '#A8622B', '#6B3716'


def slice_(P, h, R):
    """ひと切れのピザ。P の原点が先で、外側が耳。"""
    C, w = R - 15, R * .8
    # 生地の厚み
    with shape(None, CR, CRL, 3, d=poly([P(0, 2)] + P.arc(-h - 1.5, h + 1.5, C))):
        pass
    side = lambda m: [P(m * h * k, C * r) for k, r in ((.98, .9), (1.06, .72), (.88, .58), (1.02, .42), (.8, .28))]
    with shape([P(0, 7) + ('c',)] + side(-1)[::-1] + [P(-h, C) + ('c',), P(h, C) + ('c',)] + side(1), CH, CRL, 2):
        fill(poly(P.arc(-h - 4, h + 4, C - 14) + P.arc(h + 4, -h - 4, C + 4)), '#D2502C')  # 耳の際のソース
        for a, r, s in ((.5, .8, 8), (-.1, .5, 7), (-.75, .62, 6), (.1, .26, 5)):
            spot(P(h * a, C * r), s, CHH)
        for a, r in ((.1, .8), (-.4, .4), (.7, .5)):
            spot(P(h * a, C * r), 4, CHS)
        # サラミとバジル
        for a, r, s in ((-.52, .76, .1), (.5, .62, .1), (-.02, .42, .085)):
            x, y = P(h * a, C * r)
            s *= w * 1.05
            spot((x + 1.5, y + 2), f(s + 1.5), CHS)
            spot((x, y), f(s), '#C4412B', '#7E1F16', 2)
            for u, v in ((-.4, -.3), (.35, .1), (-.1, .5)):
                spot((x + s * u, y + s * v), 1.8, '#E98A62')
        for a, r, t in ((.05, .64, 20), (.68, .84, 100), (-.55, .56, -50)):
            x, y = P(h * a, C * r)
            leaf(x - 8, y, t, 19, 11, '#4F8A3A', '#2C5522', 1.5)
    # 耳。ふくらみと焦げ目
    H = h + 3
    with shape([P(H, C - 9), P(H + 2, C + 6)] + [P(H - 2 * H * i / 8, R + (4 if i % 2 else 1)) for i in range(1, 8)] + [P(-H - 2, C + 6), P(-H, C - 9)] + P.arc(-H + 5, H - 5, C - 8, 6), CR, CRL, 3):
        fill(poly(P.arc(-H - 6, H + 6, C - 14) + P.arc(H + 6, -H - 6, C - 3)), CRS, .7)
        ink(P.arc(-H + 6, H - 8, R - 5, 10), CRH, 6, .3, .3)
        for a in (-.6, .15, .72):
            ink(P.arc(H * a - 4, H * a + 4, C + 2, 4), CRS, 7, .5, .5, .8)


def pizza(cx, cy, a0, a1, R):
    slice_(polar(cx, cy, (a0 + a1) / 2), min(abs(a1 - a0) / 2, 31), R * 1.04)


@upright
def pizza_closed(L):
    """耳を持って、先を口元へ運ぶ。"""
    slice_(polar(0, -L, -90), 21, L + 22)


# ---------------------------------------------------------------- 杖。開いた形でも閉じた形でも、同じ物を向きを変えて持つ
def wand(draw):
    """先を真上へ向けて描いた絵から、(開いた形, 閉じた形) を作る。draw の引数は、握る所から先までと、握る所から下の端までの長さ。"""
    def whole(cx, cy, a0, a1, R):
        emit(f'<g transform="translate({cx} {cy}) rotate({f(90 - (a0 + a1) / 2)})">')
        draw(R * 1.12, 66 if R > 140 else 50 if R > 130 else 30)
        emit('</g>')
    return whole, upright(lambda L: draw(L, 52))


def twinkle(x, y, r, col='#FFF6C8', line=None):
    """四方へ伸びる光。"""
    d = 'M' + 'L'.join(f'{f(x + (r if i % 2 == 0 else r * .3) * math.cos(math.pi * i / 4))} {f(y + (r if i % 2 == 0 else r * .3) * math.sin(math.pi * i / 4))}' for i in range(8)) + 'Z'
    fill(d, col, 1, f'stroke="{line}" stroke-width="1.8" stroke-linejoin="round"' if line else '')


WO, WOS, WOH, WOL = '#7D5134', '#54331F', '#B98355', '#2E1A10'


def staff(L, tail):
    """魔法の杖。節くれだった古木の先が巻いて、紫の宝珠を抱く。"""
    y = 40 - L  # 宝珠の中心
    shaft = [(3, tail), (-3, tail * .4), (3, -L * .16), (-4, -L * .36), (2, y + 40)]
    crook = [(2, y + 48), (-20, y + 30), (-33, y + 4), (-24, y - 27), (4, y - 38), (30, y - 24), (35, y + 2), (24, y + 17)]
    for p, w, a, b in ((shaft, 15, .02, 0), (crook, 17, 0, .55)):
        ink(p, WOL, w + 7, a, b)
    for p, w, a, b in ((shaft, 15, .02, 0), (crook, 17, 0, .55)):
        ink(p, WO, w, a, b)
    ink([(x + 3.5, v) for x, v in shaft], WOS, 4.5, .1, .1)
    ink([(x - 3.5, v) for x, v in shaft], WOH, 3, .2, .2)
    ink([(-29, y + 6), (-21, y - 24), (3, y - 34), (22, y - 25)], WOH, 3.4, .3, .5)
    # 節と、宝珠へ伸びる小枝
    for v, m in ((-L * .3, 1), (-L * .5, -1)):
        ink([(m * 2, v + 6), (m * 13, v - 7)], WOL, 13, 0, .2)
        ink([(m * 2, v + 5), (m * 11, v - 5)], WO, 7, 0, .2)
    emit(f'<circle cx="0" cy="{f(y - 2)}" r="30" fill="{rgrad([(0, "#C9A2FF", .9), (.6, "#B58CF5", .45), (1, "#B58CF5", 0)])}"/>')
    spot((0, y - 2), 18.5, '#7B45C9', '#2F1660', 2.8)
    fill(sp([(-15, y + 4), (0, y + 9), (15, y + 2), (10, y + 14), (-9, y + 14)]), '#B98BFF', .9)
    spot((-6, y - 9), 5, '#F3E8FF')
    # 金の留め輪
    for v in (y + 50, y + 57):
        ink([(-10, v), (11, v)], GOL, 7, 0, 0)
        ink([(-9, v), (10, v)], GO, 4, 0, 0)
    twinkle(40, y - 30, 12, '#E9D8FF', '#7B45C9')


PI, PIS, PIH, PIL = '#F58DB5', '#D65C90', '#FFD3E4', '#8E2F5C'


def heart(x, y, r, col, line, w=2.4):
    p = [(x, y - r * .45, 'c'), (x + r * .5, y - r * .95), (x + r, y - r * .4), (x + r * .62, y + r * .35), (x, y + r, 'c'), (x - r * .62, y + r * .35), (x - r, y - r * .4), (x - r * .5, y - r * .95)]
    fill(sp(p), col, 1, f'stroke="{line}" stroke-width="{w}" stroke-linejoin="round"')


def stick(L, tail):
    """魔女っ子ステッキ。大きな星に、小さな羽とリボン。"""
    y = 42 - L  # 星の中心
    with shape([(-6.5, y + 30, 'c'), (6.5, y + 30, 'c'), (6.5, tail - 6, 'c'), (-6.5, tail - 6, 'c')], '#FFFBFD', PIL, 3):
        for v in range(int(y) + 40, tail + 14, 22):
            fill(poly([(-10, v), (10, v - 10), (10, v), (-10, v + 10)]), PI)
        fill(poly([(3, y), (10, y), (10, tail), (3, tail)]), PIS, .35)
    heart(0, tail, 10, PI, PIL)
    # 羽
    for m in (-1, 1):
        with shape([(m * 8, y + 36, 'c'), (m * 26, y + 12), (m * 54, y + 4, 'c'), (m * 51, y + 18), (m * 45, y + 24, 'c'), (m * 42, y + 34), (m * 34, y + 37, 'c'), (m * 28, y + 46), (m * 8, y + 46, 'c')], '#FFFFFF', '#8A7FA8', 2.6):
            ink([(m * 14, y + 40), (m * 28, y + 26), (m * 45, y + 23)], '#CFC8E2', 3, .1, .3)
    star = []
    for i in range(10):
        t = math.radians(-90 + 36 * i)
        r = 42 if i % 2 == 0 else 22
        star.append((r * math.cos(t), y + r * math.sin(t)))
    emit(f'<path d="{poly(star)}" fill="{GOL}" stroke="{GOL}" stroke-width="13" stroke-linejoin="round"/>')
    emit(f'<path d="{poly(star)}" fill="#FFD34F" stroke="#FFD34F" stroke-width="7" stroke-linejoin="round"/>')
    for i in range(0, 10, 2):
        fill(poly([star[i], star[(i + 1) % 10], (0, y)]), '#F2AE2E', .75)
    ink([(-3, y - 38), (-13, y - 17), (-34, y - 12)], '#FFF4C0', 5, .3, .4)
    heart(0, y + 1, 15, '#F0508F', PIL)
    spot((-5, y - 5), 3.4, '#FFE3EE')
    # リボン
    for m in (-1, 1):
        with shape([(0, y + 47, 'c'), (m * 14, y + 36), (m * 30, y + 37, 'c'), (m * 27, y + 49), (m * 31, y + 62, 'c'), (m * 14, y + 60), (0, y + 53, 'c')], PI, PIL, 2.6):
            fill(sp([(0, y + 46), (m * 12, y + 49), (m * 24, y + 64), (0, y + 64)]), PIS)
    spot((0, y + 50), 6.5, PIH, PIL, 2.4)
    twinkle(47, y - 34, 11, '#FFF6C8', '#D99A1E')


# ---------------------------------------------------------------- 工具と台所道具。扇形ですらない
SL, SLS, SLH, SLL = '#B9C2D0', '#7F8A9E', '#F4F8FF', '#3C4354'  # 鋼


def crowbar(L, tail):
    """バールのようなもの。赤く塗った鋼の棒。先は鉤に曲がって釘抜きになり、下の端は平たい。"""
    R, RS, RH, RL = '#C22A35', '#841A28', '#EE7A74', '#3E0A14'
    y = 34 - L
    bar = [(0, tail - 8), (0, y + 62), (1, y + 26), (12, y + 4), (34, y - 4), (54, y + 8)]
    claw = [(26, y - 22, 'c'), (46, y - 20), (66, y - 2), (77, y + 28, 'c'), (66, y + 30, 'c'), (62, y + 20), (56, y + 31, 'c'), (45, y + 30, 'c'), (44, y + 18), (28, y + 10, 'c')]
    with shape([(-9, tail - 18, 'c'), (9, tail - 18, 'c'), (13, tail + 12, 'c'), (-7, tail + 16, 'c')], SL, SLL, 3):
        fill(poly([(2, tail - 20), (16, tail - 20), (18, tail + 20), (4, tail + 20)]), SLS)
    for p, w, col in ((bar[:-1], 25, RL), (bar[:-1], 18.5, R)):
        ink(p, col, w, 0, 0)
    with shape(claw, SL, SLL, 3):
        fill(sp([(24, y + 12), (44, y + 4), (60, y + 14), (74, y + 34), (40, y + 36), (24, y + 16)]), SLS)
        ink([(34, y - 15), (52, y - 7), (64, y + 10)], SLH, 5, .3, .4)
    # 塗りの切れ目と、棒の角の照り
    ink([(24, y - 20), (27, y + 10)], RL, 4, 0, 0)
    ink([(4.6, tail - 20), (4.6, y + 60), (6, y + 28), (15, y + 9)], RS, 7, .05, .1)
    ink([(-4.6, tail - 24), (-4.6, y + 60), (-3, y + 24), (8, y + 1), (22, y - 8)], RH, 4, .1, .2)


def spanner(L, tail):
    """スパナ。上は開いた口、下は輪。柄の溝に、公爵家の紫を差してある。"""
    y = 36 - L
    with shape([(-11, y + 30, 'c'), (11, y + 30, 'c'), (10, tail - 12, 'c'), (-10, tail - 12, 'c')], SL, SLL, 3):
        fill(poly([(4, y), (14, y), (14, tail), (4, tail)]), SLS)
        ink([(-7, y + 36), (-7, tail - 16)], SLH, 3.4, .1, .1)
    with shape([(-4.5, y + 58), (0, y + 54), (4.5, y + 58), (4.5, -26), (0, -22), (-4.5, -26)], '#5B4691', '#281B3B', 1.8):
        pass
    # 下の輪
    emit(f'<circle cx="0" cy="{f(tail)}" r="15.5" fill="none" stroke="{SLL}" stroke-width="16"/><circle cx="0" cy="{f(tail)}" r="15.5" fill="none" stroke="{SL}" stroke-width="11"/>')
    ink([(-15, tail - 5), (-9, tail - 14), (2, tail - 17)], SLH, 4, .3, .4)
    # 口。少し傾けて開く
    emit(f'<g transform="translate(0 {f(y)}) rotate(15)">')
    head = [(-10, 36, 'c'), (-32, 22), (-41, -4), (-36, -30), (-20, -44, 'c'), (-15.5, -34, 'c'), (-15.5, -5, 'c'), (0, 6), (15.5, -5, 'c'), (15.5, -34, 'c'), (20, -44, 'c'), (36, -30), (41, -4), (32, 22), (10, 36, 'c')]
    with shape(head, SL, SLL, 3.2):
        fill(sp([(16, -50), (28, -16), (18, 14), (-10, 26), (-10, 50), (60, 50), (60, -50)]), SLS)
        ink([(-28, -30), (-34, -6), (-26, 16)], SLH, 6, .3, .4)
    emit('</g>')


def tongs(L, tail, spread):
    """トング。握りの下の端（ばね）でつながった 2 本の腕を、途中で握る。握ると、先が閉じる。spread は先の開き。"""
    y, n = 16 - L, tail + 2  # 先の高さ、ばねの高さ
    x = lambda v: 2 + (spread - 2) * (n - v) / (n - y)  # 高さ v での、中心から腕までの距離。ばねから先まで、まっすぐ開く
    ink([(-3, n - 10), (-6, n + 3), (0, n + 10), (6, n + 3), (3, n - 10)], SLL, 13, 0, 0)
    ink([(-3, n - 10), (-6, n + 3), (0, n + 10), (6, n + 3), (3, n - 10)], SL, 7.5, 0, 0)
    for m in (1, -1):
        at = lambda u, v: (m * (x(v) + u), v)
        with shape(None, SL if m < 0 else '#A5AFC0', SLL, 2.8, d=poly([at(5.5, n), at(5.5, y + 40), at(-5.5, y + 40), at(-3.5, n)])):
            ink([at(1.5, n - 6), at(1.5, y + 44)], SLH, 3, .1, .1)
        # 握る所の、紫の樹脂
        with shape(None, '#5B4691', '#281B3B', 2.6, d=poly([at(8, tail - 12), at(8, -40), at(-5, -40), at(-3, tail - 12)])):
            ink([at(4.5, tail - 18), at(4.5, -34)], '#8D78C4', 3, .1, .1)
            ink([at(-9, -33), at(12, -33)], GO, 3.6, 0, 0)
        # 波形の先。内側へ噛み合う
        tip = [at(-5.5, y + 44) + ('c',), at(-10, y + 32), at(-5, y + 25), at(-10, y + 16), at(-5, y + 8), at(-8, y - 3), at(2, y - 13), at(12, y - 3), at(14, y + 18), at(6, y + 46) + ('c',)]
        with shape(tip, SL, SLL, 2.8):
            fill(sp([at(4, y - 20), at(6, y + 20), at(2, y + 50), at(30, y + 50), at(30, y - 20)]), SLS, .9 if m > 0 else .55)
            ink([at(-1, y), at(0, y + 18), at(-2, y + 34)], SLH, 3.6, .3, .4)


# 名前 → (開いた形, 閉じた形)
c.FANS.update(western=(c.fan, closed_fan), sensu=(sensu, sensu_closed), harisen=(harisen, harisen_closed),
              hotate=(hotate, hotate_closed), icho=(icho, icho_closed), pizza=(pizza, pizza_closed), staff=wand(staff), stick=wand(stick),
              crowbar=wand(lambda L, tail: crowbar(L * 1.28 if L > 155 else L, tail * 1.4)),  # 顔に掛からない姿では長く持つ
              spanner=wand(spanner), tongs=(wand(lambda L, tail: tongs(L, tail, 38))[0], wand(lambda L, tail: tongs(L, tail, 12))[1]))
