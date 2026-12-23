"""ワードアート風の飾り文字。draw-free.py の "wordart" の層が使う（単体では動かない）。

書体の輪郭を細かい折れ線にして、形（SHAPES）に沿って点を動かし、影、立体の側面、縁、塗りの順に重ねる。
飾り方は STYLES に 1 行足せば増える。
"""
import functools
import itertools
import math
import os

STYLES = {
    # label: 説明、fill: 塗りの色（上から下。across なら左から右）、edge: 縁 [(色, 太さ)]（外側から。太さは文字の大きさとの比）、
    # side: 立体の側面 (手前, 奥)、depth: 立体の厚み（比）、shadow: drop（真後ろ）/ cast（床に倒れた影）、glow: 光の色、texture: 石などの質感
    'rainbow': dict(label='虹。学級新聞の王者', across=True, fill=['#e6007e', '#ff3b1f', '#ffc800', '#2fb344', '#1478e0', '#7a2fd0'], edge=[('#ffffff', .05)], shadow='cast'),
    'blue': dict(label='水色に倒れた影。企画書の表紙', fill=['#dff3ff', '#5aa9f0', '#1f5fc4'], edge=[('#123a80', .03)], shadow='cast'),
    'gold': dict(label='金の立体', fill=['#fff7c9', '#f6cf57', '#a9660f', '#ffe48a', '#c98a1e'], edge=[('#5b3208', .06), ('#fff1b0', .025)], side=('#a4671a', '#3f2205'), depth=.2),
    'chrome': dict(label='銀の立体。地平線入り', fill=['#2f6fc0', '#d9f0ff', '#ffffff', '#4a3a30', '#c9a77c', '#fff6e4'], edge=[('#17233d', .06), ('#ffffff', .025)], side=('#6b7c98', '#141c30'), depth=.2),
    'fire': dict(label='炎', fill=['#fff6a0', '#ffc21a', '#ff5a00', '#b30000'], edge=[('#4a0000', .06)], side=('#a01800', '#2a0000'), depth=.16, glow='#ff7a1a'),
    'ice': dict(label='氷', fill=['#ffffff', '#bdeaff', '#4fb0e8', '#e8fbff'], edge=[('#1d5f9a', .05), ('#ffffff', .02)], side=('#5aa6d6', '#174a78'), depth=.14),
    'sale': dict(label='特売のちらし', fill=['#ff2a1a', '#d40000'], edge=[('#111111', .3), ('#ffe600', .22), ('#ffffff', .09)], shadow='drop'),
    'candy': dict(label='桃色の飴', fill=['#ffd9ec', '#ff7fc0', '#e83e9a'], edge=[('#a01866', .13), ('#ffffff', .07)], side=('#c2347f', '#7a124c'), depth=.1),
    'neon': dict(label='ネオン管（暗い所で）', fill=['#2b0822', '#2b0822'], edge=[('#ff3fb4', .1), ('#fff0fa', .045)], glow='#ff3fb4'),
    'marble': dict(label='緑の大理石', fill=['#1f6b4f', '#1f6b4f'], edge=[('#0a2a1e', .05)], side=('#174f3a', '#06150f'), depth=.18, texture='marble'),
    'wood': dict(label='木目', fill=['#a9682f', '#a9682f'], edge=[('#3a1d08', .05)], side=('#6e3e17', '#271304'), depth=.18, texture='wood'),
}
# 形: (u, v) は文字全体の枠の中の位置（どちらも -1〜1、v は下が正）。b は曲がりの強さ。返すのは (x の倍率, y の倍率, y のずれ（全体の幅の半分との比）)
SHAPES = {
    'flat': ('まっすぐ', lambda u, v, b: (1, 1, 0)),
    'arch': ('上へ反る', lambda u, v, b: (1, 1, -b * .5 * (1 - u * u))),
    'valley': ('下へ反る', lambda u, v, b: (1, 1, b * .5 * (1 - u * u))),
    'chevron': ('山形', lambda u, v, b: (1, 1, -b * .5 * (1 - abs(u)))),
    'wave': ('波', lambda u, v, b: (1, 1, b * .25 * math.sin(math.pi * u))),
    'flag': ('はためく（2 波）', lambda u, v, b: (1, 1, b * .16 * math.sin(2 * math.pi * u))),
    'slant': ('右上がり', lambda u, v, b: (1, 1, -b * .5 * u)),
    'bulge': ('真ん中が膨らむ', lambda u, v, b: (1, 1 + 1.6 * b * (1 - u * u), 0)),
    'pinch': ('真ん中が縮む', lambda u, v, b: (1, 1 + 1.6 * b * u * u, 0)),
    'grow': ('右ほど大きい', lambda u, v, b: (1, 1 + b * 1.1 * u, 0)),
    'shrink': ('右ほど小さい', lambda u, v, b: (1, 1 - b * 1.1 * u, 0)),
    'crawl': ('奥へ遠ざかる台形', lambda u, v, b: (1 + b * .9 * (v - 1) / 2, 1, 0)),
    'loom': ('上が広い台形', lambda u, v, b: (1 - b * .9 * (v + 1) / 2, 1, 0)),
}
# 書体: 文字があるものを前から順に使う。(ファイル, ttc の中の番号, 可変書体の太さ)
JP = [('NotoSansJP-VF.ttf', 0, 900), ('BIZ-UDGothicB.ttc', 0, None), ('meiryob.ttc', 0, None), ('msgothic.ttc', 0, None)]
FONTS = {
    'gothic': JP, 'mincho': [('NotoSerifJP-VF.ttf', 0, 900), ('yumindb.ttf', 0, None)], 'kyokasho': [('UDDigiKyokashoN-B.ttc', 0, None)],
    'latin': [('palab.ttf', 0, None)], 'script': [('segoescb.ttf', 0, None)], 'ink': [('Inkfree.ttf', 0, None)], 'impact': [('impact.ttf', 0, None)], 'comic': [('comicbd.ttf', 0, None)],
}
FOLDERS = [os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts'), os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Windows', 'Fonts')]
EM = 1000
ids = itertools.count()


@functools.lru_cache(None)
def load(file, number, weight):
    from fontTools.ttLib import TTFont
    path = next((p for d in FOLDERS if os.path.isfile(p := os.path.join(d, file))), None)
    if not path:
        return None
    font = TTFont(path, fontNumber=number, lazy=True)
    return font.getBestCmap(), font.getGlyphSet(location={'wght': weight} if weight else None), EM / font['head'].unitsPerEm


@functools.lru_cache(None)
def glyph(ch, family):
    """1 文字の (送り幅, 折れ線の輪郭)。1000 を文字の大きさとし、y は下が正、ベースラインが 0。無い文字は None。"""
    from fontTools.pens.basePen import BasePen

    class Flat(BasePen):
        def __init__(self, glyphs):
            super().__init__(glyphs)
            self.paths = []

        def _moveTo(self, p):
            self.paths.append([p])

        def _lineTo(self, p):
            a = self.paths[-1][-1]
            n = max(1, math.ceil(math.dist(a, p) * k / 40))  # 曲げても角張らないように、直線も刻む
            self.paths[-1] += [(a[0] + (p[0] - a[0]) * i / n, a[1] + (p[1] - a[1]) * i / n) for i in range(1, n + 1)]

        def _curveToOne(self, b, c, d):
            a = self.paths[-1][-1]
            n = max(3, math.ceil((math.dist(a, b) + math.dist(b, c) + math.dist(c, d)) * k / 30))
            for i in range(1, n + 1):
                t, s = i / n, 1 - i / n
                self.paths[-1].append(tuple(s ** 3 * a[j] + 3 * s * s * t * b[j] + 3 * s * t * t * c[j] + t ** 3 * d[j] for j in (0, 1)))

        def _closePath(self):
            self._lineTo(self.paths[-1][0])

    for source in [*FONTS[family], *JP]:
        if not (font := load(*source)) or ord(ch) not in font[0]:
            continue
        cmap, glyphs, k = font
        pen = Flat(glyphs)
        g = glyphs[cmap[ord(ch)]]
        g.draw(pen)
        return g.width * k, [[(x * k, -y * k) for x, y in p] for p in pen.paths]
    return None


def outline(lines, family, spacing, shape, bend, die):
    """文字全体を中央に置き、形に沿って曲げた輪郭。戻り値は 1000 を文字の大きさとした (パス, 左, 上, 右, 下)。"""
    rows = []
    for n, line in enumerate(lines):
        x, paths = 0, []
        for ch in line:
            if not (g := glyph(ch, family)):
                die(f'ワードアートの書体に「{ch}」がない')
            paths += [[(px + x, py + n * EM * 1.12) for px, py in p] for p in g[1]]
            x += g[0] + spacing
        rows += [[(px - (x - spacing) / 2, py) for px, py in p] for p in paths]
    points = [p for path in rows for p in path]
    if not points:
        die('ワードアートに描く文字がない')
    w = max(abs(x) for x, _ in points)
    top, bottom = min(y for _, y in points), max(y for _, y in points)
    mid, h = (top + bottom) / 2, max((bottom - top) / 2, 1)
    out = []
    for path in rows:
        moved = []
        for x, y in path:
            kx, ky, dy = SHAPES[shape][1](x / w, (y - mid) / h, bend)
            moved.append((x * kx, (y - mid) * ky + dy * w))
        out.append(moved)
    xs, ys = zip(*(p for path in out for p in path))
    # 曲げたあとも、枠の中央を原点に置く
    cy = (min(ys) + max(ys)) / 2
    d = ''.join('M' + 'L'.join(f'{x:.0f} {y - cy:.0f}' for x, y in path) + 'Z' for path in out)
    return d, min(xs), min(ys) - cy, max(xs), max(ys) - cy


def mix(a, b, t):
    a, b = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#' + ''.join(f'{round(p + (q - p) * t):02x}' for p, q in zip(a, b))


def draw(text, style, shape, family, size, bend, spacing, depth, angle, colors, edge, die):
    st = STYLES[style]
    n = f'wa{next(ids)}'
    d, x0, y0, x1, y1 = outline(text.split('\n'), family, spacing / size * EM, shape, bend, die)
    use = lambda extra: f'<use href="#{n}" {extra}/>'
    defs, s = f'<path id="{n}" d="{d}"/>', ''
    fill = colors or st['fill']
    edges = [(edge if edge and i == 0 else c, w) for i, (c, w) in enumerate(st['edge'])]
    widest = edges[0][1] * EM
    stops = ''.join(f'<stop offset="{i / max(len(fill) - 1, 1):.3f}" stop-color="{c}"/>' for i, c in enumerate(fill))
    direction = '' if st.get('across') else 'x2="0" y2="1"'
    defs += f'<linearGradient id="{n}f" {direction}>{stops}</linearGradient>'
    stroke = lambda c, w: f'fill="{c}" stroke="{c}" stroke-width="{w * EM:.0f}" stroke-linejoin="round"'
    if st.get('shadow') == 'cast':
        s += f'<g transform="translate(0 {y1:.0f}) skewX(-42) scale(1 .5) translate(0 {-y1:.0f})" opacity=".32"><use href="#{n}" fill="#30303a"/></g>'
    if st.get('shadow') == 'drop':
        s += f'<g transform="translate(45 60)" opacity=".35">{use(stroke("#000000", edges[0][1]))}</g>'
    if st.get('glow'):
        for blur, w, o in ((110, .16, .75), (40, .08, .9)):
            defs += f'<filter id="{n}g{blur}" x="-50%" y="-100%" width="200%" height="300%"><feGaussianBlur stdDeviation="{blur}"/></filter>'
            s += f'<g filter="url(#{n}g{blur})" opacity="{o}">{use(stroke(st["glow"], w))}</g>'
    depth = st.get('depth', 0) if depth is None else depth
    if depth > 0:
        near, far = st.get('side', ('#666666', '#202020'))
        steps = max(2, min(60, math.ceil(depth * size / 1.2)))
        dx, dy = math.cos(math.radians(angle)) * depth * EM, math.sin(math.radians(angle)) * depth * EM
        for i in range(steps, 0, -1):
            t = i / steps
            s += f'<g transform="translate({dx * t:.1f} {dy * t:.1f})">{use(stroke(mix(near, far, t), widest / EM))}</g>'
    for c, w in edges:
        s += use(stroke(c, w))
    s += use(f'fill="url(#{n}f)"')
    if kind := st.get('texture'):
        # 濃淡の模様を、文字の形で切り抜いて重ねる
        freq, tone = {'marble': ('.004 .007', '0 0 0 0 .85  0 0 0 0 1  0 0 0 0 .92  -9 0 0 0 1.5'), 'wood': ('.0012 .02', '0 0 0 0 .22  0 0 0 0 .1  0 0 0 0 .03  4 0 0 0 -1.7')}[kind]
        defs += (f'<clipPath id="{n}c"><use href="#{n}"/></clipPath><filter id="{n}t" x="0" y="0" width="100%" height="100%">'
                 f'<feTurbulence type="{"turbulence" if kind == "marble" else "fractalNoise"}" baseFrequency="{freq}" numOctaves="4" seed="7"/><feColorMatrix values="{tone}"/></filter>')
        s += f'<g clip-path="url(#{n}c)"><rect x="{x0:.0f}" y="{y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" filter="url(#{n}t)"/></g>'
    return f'<defs>{defs}</defs><g transform="scale({size / EM:.5f})">{s}</g>'
