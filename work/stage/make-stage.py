"""第二幕の「舞台」の絵を作る。緞帳を開いた舞台に、二人が立つ。

python work/stage/make-stage.py [thumbnail] [ogp] [hero] [hero-small]

- work/stage/thumbnail.png: work/thumbnail/make-thumbnail.ps1 が、枠と文字の下に敷く
- work/stage/ogp.png: work/ogp/make-ogp.ps1 が、同じく下に敷く
- site/img/stage.webp、stage-small.webp: 紹介ページの表紙（広い画面用と、スマートフォン用。文字は HTML で載せる）

人物は画材（work/picture/draw-free.py）が立ち絵の部品から描く。緞帳の決まりは docs/design-system.md の「飾りの部品」。
"""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
IMG = os.path.join(ROOT, 'site', 'img')
NIGHT, WINE, GOLD, CLAY = '#1F1218', '#6D1F2C', '#C9A15E', '#B4532F'


def curtain(edge, top, w, h, folds, line):
    """片側の緞帳。edge は画面の端の x、w は上端での幅（負なら左へ開く）。途中を房掛けで絞り、裾は床まで垂れる。"""
    def reach(v):  # 高さ v（0〜1）での、端からの幅の割合
        tie = .62
        if v < tie:
            t = v / tie
            return 1 - .62 * t ** 1.7
        t = (v - tie) / (1 - tie)
        return .38 + .17 * (1 - (1 - t) ** 2)

    steps = [k / 40 for k in range(41)]
    def side(u):
        return [f'{edge + w * reach(v) * u:.1f},{top + h * v:.1f}' for v in steps]

    shape = f'M{edge},{top} L{" ".join(side(1))} L{edge},{top + h} Z'
    out = [f'<path fill="{NIGHT}" d="{shape}"/>', f'<path fill="{WINE}" fill-opacity=".5" d="{shape}"/>']
    for k in range(folds):
        a, m, b = k / folds, (k + .55) / folds, (k + 1) / folds
        out.append(f'<polygon fill="{WINE}" fill-opacity=".55" points="{" ".join(side(a) + side(m)[::-1])}"/>')
        out.append(f'<polygon fill="{NIGHT}" fill-opacity=".45" points="{" ".join(side(m + .3 / folds) + side(b)[::-1])}"/>')
    out.append(f'<polyline fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="{line}" points="{" ".join(side(1))}"/>')
    y, x = top + h * .62, edge + w * .38
    out.append(f'<path fill="none" stroke="{GOLD}" stroke-width="{line * 2}" d="M{edge},{y - h * .035} Q{(edge + x) / 2},{y + h * .02} {x},{y}"/>')
    return ''.join(out)


def valance(x0, x1, y, h, n, line):
    """上端の飾り幕。弧を n 個つなげる。"""
    w, out = (x1 - x0) / n, []
    for k in range(n):
        a = x0 + k * w
        for d, fill, op in ((1, NIGHT, 1), (1, WINE, .75), (.7, NIGHT, .3), (.4, NIGHT, .3)):
            out.append(f'<path fill="{fill}" fill-opacity="{op}" d="M{a:.1f},{y} C{a + w * .15:.1f},{y + h * d * 1.33:.1f} {a + w * .85:.1f},{y + h * d * 1.33:.1f} {a + w:.1f},{y} Z"/>')
        out.append(f'<path fill="none" stroke="{GOLD}" stroke-opacity=".8" stroke-width="{line}" d="M{a:.1f},{y} C{a + w * .15:.1f},{y + h * 1.33:.1f} {a + w * .85:.1f},{y + h * 1.33:.1f} {a + w:.1f},{y}"/>')
    return ''.join(out)


def glow(cx, cy, rx, ry):
    return {'svg': f'<defs><radialGradient id="glow"><stop offset="0" stop-color="{CLAY}" stop-opacity=".26"/><stop offset="1" stop-color="{CLAY}" stop-opacity="0"/></radialGradient></defs>'
                   f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="url(#glow)"/>'}


def lady(x, foot, tall, **look):
    """足元と身長で置く。立ち絵は 1024x1536 で、頭から足元までがおよそ 1400。"""
    h = tall * 1536 / 1400
    return {'figure': 'claudia', 'height': h, 'x': x, 'y': foot - h * (1470 / 1536 - .5), **look}


def butler(x, foot, tall, **look):
    h = tall * 1536 / 1400
    return {'figure': 'anthony', 'height': h, 'x': x, 'y': foot - h * (1470 / 1536 - .5), **look}


def drapes(w, h, side, drop, n, line):
    return {'svg': curtain(0, 0, side, h, 6, line) + curtain(w, 0, -side, h, 6, line) + valance(0, w, 0, drop, n, line)}


SCENES = {
    # 720x405 の座標で組んだ make-thumbnail.ps1 の、2 倍の大きさ
    'thumbnail': (os.path.join(HERE, 'thumbnail.png'), [1440, 810], [
        glow(480, 470, 560, 430),
        drapes(1440, 810, 108, 62, 7, 2.6),
        lady(330, 770, 670, face=5), butler(680, 766, 402),
    ]),
    # 端から 80px は切られることがあるので、顔と文字はその内側に置く
    'ogp': (os.path.join(HERE, 'ogp.png'), [1280, 640], [
        glow(400, 380, 500, 360),
        drapes(1280, 640, 104, 52, 8, 2),
        lady(290, 612, 510, face=5), butler(556, 608, 306),
    ]),
    # 1040x480 で見せる
    'hero': (os.path.join(IMG, 'stage.webp'), [1664, 768], [
        glow(1130, 450, 620, 400),
        drapes(1664, 768, 116, 60, 10, 2.4),
        lady(1290, 722, 630, face=5), butler(960, 718, 378),
    ]),
    'hero-small': (os.path.join(IMG, 'stage-small.webp'), [900, 640], [
        glow(450, 380, 460, 340),
        drapes(900, 640, 90, 54, 6, 2.4),
        lady(560, 612, 520, face=5), butler(292, 608, 312),
    ]),
}


def draw(name):
    out, size, layers = SCENES[name]
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'stage.json'), 'w', encoding='utf-8') as fp:
            json.dump({'size': size, 'background': NIGHT, 'layers': layers}, fp)
        subprocess.run([sys.executable, os.path.join(ROOT, 'work', 'picture', 'draw-free.py'), 'stage'], check=True, env={**os.environ, 'PICTURE_DIR': tmp, 'PYTHONIOENCODING': 'utf-8'}, stdout=subprocess.DEVNULL)
        Image.open(os.path.join(tmp, 'stage.png')).save(out, **(dict(quality=90, method=6) if out.endswith('.webp') else dict(optimize=True)))
    print(name, size, f'{os.path.getsize(out) // 1024}KB')


if __name__ == '__main__':
    for name in sys.argv[1:] or SCENES:
        draw(name)
