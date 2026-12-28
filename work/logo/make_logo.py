"""ロゴ「悪役令嬢クローディア」を描く。画像生成は使わず、「クローディア」の字は座標から起こす（字の形は letters.py）。
添え字の「悪役令嬢」「Claudia」だけは、Windows の書体の輪郭を使う。

python work/logo/make_logo.py [--draft]

出力（同じフォルダ）:
  logo.svg            背景が透明。書体に頼らない（文字も輪郭にしてある）
  logo.png            背景が透明。幅 2400px
  logo-preview.png    羊皮紙と夜会の地に置いた見本
--draft は、logo.png を省く。

名前そのものが、クローディアの装いをしている。
  ク  ティアラを戴く。払いの先は巻き毛
  ー  縦ロール
  デ  濁点は、意匠の菱を石にしたもの
  ィ  控えて立つ執事（青、銀の細罫、燕尾の切れ込み）
  ア  白薔薇を挿す。終わりの払いは、名前全体を掬う曳き裾
ティアラ、薔薇、縦ロールは、シェルの立ち絵（work/surfaces_svg/）の部品をそのまま使う。立ち絵を直したら描き直す。
字は立ち絵のドレスの色、台座は瞳とリボンの紫。ロゴは docs/design-system.md の決まりの外なので、艶、模様、きらめきも使う。
字の大きさと傾きは、わざとそろえていない（letters.py の PLACE）。

必要なもの: numpy、scipy、opencv-python、fonttools、shapely、playwright（Chrome）、Windows の游明朝と Palatino Linotype
"""
import argparse
import math
import sys
from pathlib import Path

import cv2
import numpy as np
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from playwright.sync_api import sync_playwright
from scipy.ndimage import gaussian_filter1d
from shapely import affinity
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / 'surfaces_svg')]
import claudia as c  # noqa: E402
import letters as L  # noqa: E402
import pen  # noqa: E402

W, H = 1900, 1040
RISE = -.045        # 右上がりの傾き（x に対する y の増え方）
SHIFT = (60, 100)    # 傾けたあとの、画面の中での位置合わせ

VELLUM, VELLUM_DEEP = '#FAF5EA', '#F0E4CE'
NIGHT, INK = '#1F1218', '#3A2419'
GOLD_LIT = '#EDC277'
TAIL = '#262A3B'

defs, out = [], []


def tilt(g):
    return affinity.affine_transform(g, [1, 0, RISE, 1, SHIFT[0], SHIFT[1] + 40])


def at(x, y, k=None):
    """字の座標から、画面の座標へ。k を渡すと、その字の大きさと傾きに従う。"""
    if k:
        x, y = L.put(k, x, y)
    return x + SHIFT[0], y + RISE * x + SHIFT[1] + 40


# ---------------------------------------------------------------- 描く道具
def grad(stops, x1, y1, x2, y2):
    i = f'lg{len(defs)}'
    defs.append(f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
                + ''.join(f'<stop offset="{o}" stop-color="{k}"/>' for o, k in stops) + '</linearGradient>')
    return f'url(#{i})'


def paint(g, col, op=1):
    if not g.is_empty:
        out.append(f'<path d="{L.path(g)}" fill="{col}" fill-rule="evenodd"' + (f' opacity="{op}"' if op < 1 else '') + '/>')


def line(g, col, w, op=1):
    if not g.is_empty:
        out.append(f'<path d="{L.path(g)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"' + (f' opacity="{op}"' if op < 1 else '') + '/>')


def solid(g, hole=0):
    """hole より小さい穴を埋める。"""
    return unary_union([Polygon(q.exterior, [r for r in q.interiors if Polygon(r).area > hole]) for q in getattr(g, 'geoms', [g])])


def rimmed(core, w=17, gap=5):
    """字のまわりの羊皮紙。画に囲まれた所は台座が見えるように抜き、幅が gap の 2 倍に満たない細い隙間だけを埋める。"""
    p = core.buffer(w, 24)
    p = p.buffer(gap, 24).buffer(-gap, 24)
    p = solid(p, 250)
    # 縁どうしが触れかけている所を知らせる。台座の見えている所を少し痩せさせて、離れ離れになれば、そこに細いくびれがある
    ground = p.envelope.buffer(60).difference(p)
    count = lambda g: sum(q.area > 300 for q in getattr(g, 'geoms', [g]))
    print('necks', {w: count(ground.buffer(-w / 2)) - count(ground) for w in (4, 8, 12)})
    return p


def relax(g, sigma):
    """輪郭の折れを、道のりに沿ってならす。"""
    e = g.exterior
    n = int(e.length)
    p = np.array([e.interpolate(i / n, normalized=True).coords[0] for i in range(n)])
    return Polygon(gaussian_filter1d(p, sigma, axis=0, mode='wrap'))


def parts_over(g, area):
    return unary_union([q for q in getattr(g, 'geoms', [g]) if q.area > area])


# ---------------------------------------------------------------- 立ち絵の部品
class Ornament:
    """pen で描く部品を SVG の断片にし、縁取りのための影の形も持つ。place は部品の座標から画面への変換。"""

    def __init__(self, draw, place):
        c.start()
        pen._n[0] = 1000 * (1 + Ornament.count)  # id が重ならないように
        Ornament.count += 1
        draw()
        self.body, self.defs, self.place = '\n'.join(pen.out), list(pen.defs), place
        c.start()

    count = 0

    def svg(self):
        return f'<g transform="{self.place}">{self.body}</g>'


def silhouettes(items, page):
    """部品を 3 倍で描いて、不透明な範囲の輪郭を取る。"""
    k = 3
    for o in items:
        page.set_content(f'<style>*{{margin:0}}svg{{display:block}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W * k}" height="{H * k}" viewBox="0 0 {W} {H}"><defs>{"".join(o.defs)}</defs>{o.svg()}</svg>')
        a = cv2.imdecode(np.frombuffer(page.screenshot(omit_background=True), np.uint8), cv2.IMREAD_UNCHANGED)[:, :, 3]
        cs, _ = cv2.findContours((a > 127).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        o.shape = unary_union([Polygon(q[:, 0] / k).buffer(0) for q in cs if len(q) > 20]).simplify(.3).buffer(.4)


def ringlet():
    """横に寝かせた縦ロール。"""
    pen.curl([(213, 311, 640, 798), (211, 313, 722, 880), (213, 311, 804, 962), (218, 306, 884, 1036)], (228, 290, 1012, 1092), None, pen.HAIR, 2.6)


# ---------------------------------------------------------------- 文字の輪郭
class Flat(BasePen):
    """書体の字の輪郭を折れ線にする。"""

    def __init__(self, gs):
        super().__init__(gs)
        self.rings = []

    def _moveTo(self, p):
        self.rings.append([p])

    def _lineTo(self, p):
        self.rings[-1].append(p)

    def _curveToOne(self, a, b, q):
        p = self.rings[-1][-1]
        for i in range(1, 17):
            t, m = i / 16, 1 - i / 16
            self.rings[-1].append(tuple(m**3 * p[j] + 3 * m * m * t * a[j] + 3 * m * t * t * b[j] + t**3 * q[j] for j in (0, 1)))

    def _closePath(self):
        pass


def text(s, font, size, x, y, space=0):
    """(x, y) は左端とベースライン。"""
    f = TTFont(f'C:/Windows/Fonts/{font}')
    gs, cm, k = f.getGlyphSet(), f.getBestCmap(), size / f['head'].unitsPerEm
    r = []
    for ch in s:
        g = gs[cm[ord(ch)]]
        p = Flat(gs)
        g.draw(p)
        q = Polygon()
        for ring in p.rings:
            if len(ring) > 2:
                q = q.symmetric_difference(Polygon(ring).buffer(0))
        r.append(affinity.affine_transform(q, [k, 0, 0, -k, x, y]))
        x += g.width * k + space
    return unary_union(r), x - space


# ---------------------------------------------------------------- 部品
def stone(g, tones):
    """菱の石。面を四つに割り、中央に台を置く。"""
    p = list(g.exterior.coords)[:4]
    cx, cy = g.centroid.coords[0]
    paint(g.buffer(5, join_style=2), INK)
    paint(g.buffer(2.6, join_style=2), GOLD_LIT)
    for i, t in enumerate(tones[:4]):
        paint(Polygon([p[i], p[(i + 1) % 4], (cx, cy)]).buffer(.3), t)
    paint(affinity.scale(g, .5, .5), tones[4])
    paint(affinity.translate(affinity.scale(g, .16, .22), -4, -5), VELLUM)


def vine(spine, s=1.0, s1=.68):
    """ドレスの裾と同じ、金糸の蔓。spine は (x, y) の列。葉の大きさは s から s1 へ、先に向かって小さくなる。"""
    xy, _ = L.centre([(x, y, 1) for x, y in spine])
    n = L.normal(xy)
    last = len(xy) - 1
    r = [LineString(xy[i:i + 5]).buffer(1.6 * (s + (s1 - s) * i / last)) for i in range(0, last, 4)]
    i, m = int(20 * s / L.STEP), 1
    while i <= last:
        z = s + (s1 - s) * i / last
        t = np.array([n[i][1], -n[i][0]])
        o = xy[i]
        tip = o + t * 17 * z + n[i] * m * 13 * z if i < last - 12 else o + t * 24 * z
        v = (tip - o) / np.hypot(*(tip - o))
        q, mid = np.array([-v[1], v[0]]) * 5.2 * z, (o + tip) / 2
        r.append(Polygon([o, mid + q - v * 3 * z, mid + q * .7 + v * 4 * z, tip, mid - q * .7 + v * 4 * z, mid - q - v * 3 * z]).buffer(1.2 * z).buffer(-.6 * z))
        step = int(23 * z / L.STEP)
        i, m = last if i < last < i + step * 1.6 else i + step, -m
    return unary_union(r)


def flower(x, y, r):
    return unary_union([affinity.rotate(affinity.scale(Point(x, y - r * .62).buffer(1, 24), r * .34, r * .46), a, origin=(x, y)) for a in range(0, 360, 72)]).difference(Point(x, y).buffer(r * .24, 24)).union(Point(x, y).buffer(r * .13, 24))


# ---------------------------------------------------------------- 組み立て
def compose(page):
    glyphs = {k: tilt(g) for k, g in L.build().items()}
    stones = [tilt(g) for g in L.dakuten()]

    deg = math.degrees(math.atan(RISE))
    tx, ty = at(302, 235, 'ku')
    rx, ry = at(1662, 226, 'a')
    bx, by = at(700, 494)
    tiara = Ornament(c.tiara, f'translate({tx:.1f} {ty:.1f}) rotate({deg - 11:.2f}) scale(1.2) translate(-500 -214)')
    rose = Ornament(lambda: c.rose(0, 0), f'translate({rx:.1f} {ry:.1f}) rotate({deg + 4:.2f}) scale(1.62)')
    curl = Ornament(ringlet, f'translate({bx:.1f} {by:.1f}) rotate({deg - 90:.2f}) scale(1.06 .528) translate(-262 -640)')
    deco = [curl, tiara, rose]
    silhouettes(deco, page)

    # 添え字は、まわりの紙との間を 14 ほど残して、空いた所いっぱいの大きさにする。上は横が先につかえるので、縦へ伸ばす
    title, _ = text('悪役令嬢', 'yumindb.ttf', 101, 0, 0, 1)
    title = tilt(affinity.translate(affinity.scale(title, 1, 1.18, origin=(0, 0)), 460, 274)).buffer(1.8)
    latin, _ = text('Claudia', 'palai.ttf', 150, 0, 0, 12)
    latin = tilt(affinity.translate(latin, 578, 921)).buffer(1.5)

    word = unary_union(list(glyphs.values()))
    things = unary_union([word, *[o.shape for o in deco]])
    core = unary_union([things, *stones])

    # 縁取り。字を羊皮紙で縁取り、瞳の色の台座に載せて、金で締める
    paper = rimmed(core)
    hull = unary_union([paper, title.convex_hull.buffer(4), latin.convex_hull.buffer(4)])
    plate = relax(solid(hull.buffer(330, 64).buffer(-338, 64), 1e9).buffer(30, 48), 24)
    print('text', round(title.distance(paper), 1), round(latin.distance(paper), 1))
    print('margin', round(plate.exterior.distance(paper), 1), round(plate.exterior.distance(unary_union([title, latin])), 1))
    x0, y0, x1, y1 = plate.bounds
    outer = plate.buffer(15, 32)
    paint(outer, NIGHT)
    paint(plate.buffer(9.5, 32), grad([(0, '#FFE9A8'), (.35, '#E2AC4F'), (.6, '#A96F2B'), (1, '#F0C878')], x0, y0, x1, y1))
    paint(plate.buffer(3.5, 32), NIGHT)
    paint(plate, grad([(0, '#6A4796'), (.5, '#46295F'), (1, '#24122F')], 0, y0, 0, y1))
    # 菱の格子
    lattice = unary_union([LineString([(x, y0 - 50), (x + m * (y1 - y0 + 100) * .62, y1 + 50)]).buffer(.8) for m in (1, -1) for x in np.arange(x0 - 700, x1 + 700, 46)])
    paint(lattice.intersection(plate), '#B79BE0', .2)
    paint(affinity.translate(paper, 0, 12).intersection(plate), '#150A1C', .55)
    paint(paper, grad([(0, '#FFFFFF'), (.55, VELLUM), (1, VELLUM_DEEP)], 0, y0, 0, y1))

    # 羊皮紙に落ちる、字の厚み
    paint(affinity.translate(things, 4, 10).buffer(5, 24).intersection(paper), '#D9BE97')

    # 縦ロールは「ロ」の後ろから出す
    for o in deco:
        if o is curl:
            wear(o)
    for k, g in glyphs.items():
        letter(k, g)
    for g in stones:
        stone(g, ('#FF7A5C', '#A3201A', '#6D1F2C', '#DB3B22', '#F0502F'))
    for o in deco:
        if o is not curl:
            wear(o)

    lit = grad([(0, '#FFF3C4'), (.5, '#F6CE7E'), (1, '#D99A45')], 0, title.bounds[1], 0, title.bounds[3])
    lit2 = grad([(0, '#FFF3C4'), (.5, '#F6CE7E'), (1, '#D99A45')], 0, latin.bounds[1], 0, latin.bounds[3])
    for g, col in ((title, lit), (latin, lit2)):
        paint(affinity.translate(g, 1.5, 4).buffer(4, 16), '#1A0C22')
        paint(g, col)

    for x, y, z in GLINTS:
        glint(x, y, z)
    return outer


def wear(o):
    paint(o.shape.buffer(3.4, 24), '#4A1D12')
    defs.extend(o.defs)
    out.append(o.svg())


# 画面の上での、きらめきの位置と大きさ。紙や縁に掛けると欠けて見えるので、台座の紫の上に置く
GLINTS = [(836, 470, 22), (1130, 712, 30), (1096, 748, 13), (300, 552, 25), (270, 518, 12)]


def glint(x, y, r):
    """四方へ伸びる光。"""
    pts = []
    for i in range(4):
        a = i * math.pi / 2
        for t in np.linspace(0, 1, 24, False):
            b = a + t * math.pi / 2
            pts.append((x + math.copysign(abs(math.cos(b)) ** 3.4, math.cos(b)) * r * .72, y + math.copysign(abs(math.sin(b)) ** 3.4, math.sin(b)) * r))
    paint(Polygon(pts).buffer(1.2), '#FFFFFF')


# 字に刺す金糸の蔓。ドレスの裾の刺繍と同じ。(蔓の通り道, 花の位置と大きさ)
VINES = {
    'ku': ([(389, 330), (372, 400), (326, 494), (262, 572), (212, 612)], [(392, 316, 17)]),
    'a': ([(1465, 424), (1464, 480), (1432, 582), (1330, 685), (1180, 737), (1060, 750)], [(1464, 408, 17)]),
}


def gloss(k, g, y0):
    """上のほうに掛かる艶。下の縁をゆるい弧にする。"""
    x0, _, x1, _ = g.bounds
    h = {'ku': 190, 'ro': 105, 'de': 175, 'i': 96, 'a': 205}[k]
    band = Polygon([(x0 - 20, y0 - 20)] + [(x, y0 + h - 34 * math.sin((x - x0) / (x1 - x0) * math.pi) * (1 if k != 'a' else .6)) for x in np.linspace(x0 - 20, x1 + 20, 60)] + [(x1 + 20, y0 - 20)])
    paint(g.buffer(-6, 24).intersection(band), '#FFFFFF', .2)


def letter(k, g):
    butler = k == 'i'
    x0, y0, x1, y1 = g.bounds
    edge = TAIL if butler else '#4A1D12'
    tones = [(0, '#C3D4FF'), (.45, '#7F9BDD'), (1, '#3F5CAE')] if butler else [(0, '#FFB25E'), (.4, '#EA7434'), (.75, '#C24A22'), (1, '#8E2A18')]
    paint(affinity.translate(g, 1.5, 5).buffer(4.5, 24), edge)
    paint(g.buffer(4.5, 24), edge)
    paint(g, grad(tones, 0, y0, 0, y1 if k != 'a' else y0 + 560))
    gloss(k, g, y0)
    # 左上の照りと、右下の影
    paint(g.difference(affinity.translate(g, 3.2, 3.6)), '#D3DEFA' if butler else '#F6B27A', .85)
    paint(g.difference(affinity.translate(g, -3.4, -4)), '#3B5497' if butler else '#77301A', .75)
    if k in VINES:
        spine, blossoms = VINES[k]
        v = vine([at(*p, k) for p in spine], 1.15).union(unary_union([flower(*at(x, y, k), z * 1.1) for x, y, z in blossoms]))
        paint(v.intersection(g.buffer(-7)), '#FFE9B4')
    line(parts_over(g.buffer(-9.5, 24), 300), '#F2F6FF' if butler else '#FFE3A0', 2, .95)


def document(plate):
    x0, y0, x1, y1 = plate.bounds
    m = 12
    vb = (math.floor(x0 - m), math.floor(y0 - m), math.ceil(x1 - x0 + 2 * m), math.ceil(y1 - y0 + 2 * m))
    return vb, (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb[0]} {vb[1]} {vb[2]} {vb[3]}" width="{vb[2]}" height="{vb[3]}" role="img" aria-label="悪役令嬢クローディア">'
                f'<title>悪役令嬢クローディア</title><defs>{"".join(defs)}</defs>\n' + '\n'.join(out) + '\n</svg>\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--draft', action='store_true')
    draft = ap.parse_args().draft
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--disable-gpu'])
        page = b.new_page(viewport=dict(width=W * 3, height=H * 3))
        vb, svg = document(compose(page))
        (HERE / 'logo.svg').write_text(svg, encoding='utf-8', newline='\n')
        show = '<style>*{margin:0}body{width:max-content}svg{display:block}</style>'

        def shot(name, w, html, h, clear=False):
            page.set_viewport_size(dict(width=w, height=h))
            page.set_content(show + html)
            page.screenshot(path=str(HERE / name), omit_background=clear)

        def sized(w):
            return svg.replace(f'width="{vb[2]}" height="{vb[3]}"', f'width="{w}" height="{round(w * vb[3] / vb[2])}"', 1)
        if not draft:
            shot('logo.png', 2400, sized(2400), round(2400 * vb[3] / vb[2]), True)
        w, pad = 1400, 50
        h = round(w * vb[3] / vb[2]) + 2 * pad
        shot('logo-preview.png', w + 2 * pad, ''.join(f'<div style="background:{k};padding:{pad}px">{sized(w)}</div>' for k in (VELLUM, '#2E1A22')), 2 * h)
        b.close()
    print('viewBox', vb, 'svg', len(svg) // 1024, 'KB')


if __name__ == '__main__':
    main()
