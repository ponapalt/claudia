"""クローディアの扇の種類。着せ替え「扇」で持ち替えるもの。

種類ごとに、開いた形と閉じた形（27 番。先を口元に当てる）を描く。引数はどの種類も同じ。
  開いた形: (cx, cy) は要（手で握る所）、a0 から a1 は開く向き（度。右が 0、上が 90）、R は大きさ
  閉じた形: (x, y) は握る所、deg は左への倒れ、L は握る所から先までの長さ
扇を握る手は、このあとに手前へ重ねて描かれる（claudia.py の LOOK の hand）。
種類を足すときは、ここの FANS に描き方を、build_shell.py の FANS と、シェルの descript.txt と surfacetable.txt に番号と名前を足す。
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


# 名前 → (開いた形, 閉じた形)
c.FANS.update(western=(c.fan, closed_fan), sensu=(sensu, sensu_closed), harisen=(harisen, harisen_closed),
              hotate=(hotate, hotate_closed), icho=(icho, icho_closed), pizza=(pizza, pizza_closed))
