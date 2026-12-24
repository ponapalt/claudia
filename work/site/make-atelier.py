"""紹介ページ（site/atelier/「工房の見学」）の「描き方」の図を、立ち絵の SVG とシェルの部品から作る。

python work/site/make-atelier.py

- site/img/a-points、a-lines、a-paint.png: 顔のまわりを、打った点、結んだ線、塗った絵の三段階で。
  もとの SVG（work/surfaces_svg/surfaces/surface00.svg）の見せ方だけを CSS で替えるので、点も線も本物の座標
- site/img/a-layer-<番号>.png: 部品の重ね順。薄い影絵の上に、その段の部品だけを色つきで置く
- site/img/a-hits.png: 当たり判定の多角形を立ち絵に重ねた図
- site/img/a-face-<番号>.png: 土台の顔、表情のパーツ、重ねた顔
立ち絵を直したら作り直す。大きさが変わったら、atelier/index.html の width と height も合わせる。
"""
import os
import re
import sys

from PIL import Image, ImageDraw

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SHELL = os.path.join(ROOT, 'shell', 'master')
sys.path.insert(0, os.path.join(ROOT, 'work', 'surfaces_svg'))
import pack  # noqa: E402  種類ごとにまとめた画像から、1 枚ずつ取り出す
OUT = os.path.join(ROOT, 'site', 'img')
FACE = (290, 215, 420)  # 顔を切り出す左上と幅（SVG の座標）
SHADOW = (107, 78, 61, 46)  # 影絵。薄墨を薄く

ZONES = dict(Head=(109, 31, 44), Rose=(30, 116, 121), Face=(180, 83, 47), Hair=(134, 89, 26), Bust=(52, 86, 168), Fan=(79, 107, 69), Skirt=(52, 86, 168), Foot=(109, 31, 44))


def save(im, name):
    im.save(os.path.join(OUT, name + '.png'), optimize=True)
    print(name, im.size)


def steps():
    """曲線の path（C を含む）は通過点を、そのまま節に持っている。marker で節に点を置く"""
    from playwright.sync_api import sync_playwright
    with open(os.path.join(ROOT, 'work', 'surfaces_svg', 'surfaces', 'surface00.svg'), encoding='utf-8') as fp:
        svg = fp.read()
    x, y, w = FACE
    svg = svg.replace('width="1024" height="1536" viewBox="0 0 1024 1536"', f'width="420" height="420" viewBox="{x} {y} {w} {w}"', 1)
    svg = svg.replace('<defs>', '<defs><marker id="dot" markerUnits="userSpaceOnUse" markerWidth="8" markerHeight="8" refX="4" refY="4"><circle cx="4" cy="4" r="2.1" style="fill:#8C3B1F;stroke:none"/></marker>', 1)
    line = 'path,ellipse,circle:not(marker circle),rect{fill:none!important;stroke:#3A2419!important;stroke-width:%s!important;opacity:1!important}'
    views = {
        'a-points': (line % .5) + 'path,ellipse{stroke-opacity:.3}path[d*="C"]{marker:url(#dot)}path:not([d*="C"]){display:none}clipPath path{marker:none}',
        'a-lines': line % 1.1,
        'a-paint': '',
    }
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--disable-gpu'])
        g = b.new_page(viewport=dict(width=w, height=w))
        for name, css in views.items():
            g.set_content(f'<style>*{{margin:0}}svg{{display:block}}{css}</style>{svg}')
            path = os.path.join(OUT, name + '.png')
            g.screenshot(path=path, omit_background=True)
            save(Image.open(path).convert('RGBA'), name)
        b.close()


def part(name):
    return pack.load(name)


def layers():
    # 素体は、仕上がりで見えている所（顔と髪）だけを色つきで見せる
    head = part('surface0')
    for n in ('dress_0', 'dress_front_0', 'fan_western_0', 'dress_hand_0'):
        head.paste((0, 0, 0, 0), (0, 0), part(n).getchannel('A').point(lambda v: 255 if v > 40 else 0))
    stages = [[head], [part('dress_0')], [part('dress_front_0')], [part('tiara_0'), part('rose_0')], [part('fan_western_0'), part('dress_hand_0')]]
    whole = Image.new('RGBA', (333, 500))
    for n in ('surface0', 'dress_0', 'dress_front_0', 'tiara_0', 'rose_0', 'fan_western_0', 'dress_hand_0'):
        whole.alpha_composite(part(n))
    box = whole.getbbox()
    shadow = Image.new('RGBA', whole.size, SHADOW[:3] + (0,))
    shadow.putalpha(whole.getchannel('A').point(lambda v: v * SHADOW[3] // 255))
    for n, parts in enumerate(stages, 1):
        im = shadow.copy()
        for p in parts:
            im.alpha_composite(p)
        save(im.crop(box), f'a-layer-{n}')
    save(whole.crop(box), 'a-layer-6')
    hits(whole, box)


def hits(whole, box):
    """surfaces.txt の 0 番の当たり判定（素体、ドレス、白薔薇、洋扇の多角形）を、立ち絵に重ねる"""
    with open(os.path.join(SHELL, 'surfaces.txt'), encoding='utf-8') as fp:
        block = re.search(r'(?m)^surface0\n\{\n(.*?)^\}', fp.read(), re.S)[1]
    k = 3  # 大きく描いて縮める
    im = whole.resize((333 * k, 500 * k), Image.LANCZOS)
    im.putalpha(im.getchannel('A').point(lambda v: v * 70 // 255))
    for own, name, pts in re.findall(r'(?m)^(?:animation(\d+)\.)?collisionex\d+,(\w+),polygon,([\d,-]+)', block):
        if own not in ('', '10', '25', '30'):
            continue
        v = [int(x) * k for x in pts.split(',')]
        xy = list(zip(v[::2], v[1::2]))
        lay = Image.new('RGBA', im.size)
        d = ImageDraw.Draw(lay)
        d.polygon(xy, fill=ZONES[name] + (120,))
        d.line(xy + xy[:1], fill=ZONES[name] + (255,), width=k, joint='curve')
        im.alpha_composite(lay)
    save(im.resize((333, 500), Image.HAMMING).crop(box), 'a-hits')


def faces():
    base = Image.new('RGBA', (333, 500))
    for n in ('surface0', 'dress_0', 'dress_front_0', 'rose_0'):
        base.alpha_composite(part(n))
    eyes = Image.new('RGBA', base.size)
    eyes.alpha_composite(Image.open(os.path.join(SHELL, 'claudia_eyes_25.png')).convert('RGBA'))
    done = Image.new('RGBA', base.size)
    for im in (part('surface0'), eyes, part('dress_0'), part('dress_front_0'), part('rose_0')):
        done.alpha_composite(im)
    box = (106, 66, 226, 186)
    # パーツだけの図には、どこに載るかがわかるように、顔の影絵を敷く
    alone = Image.new('RGBA', base.size, SHADOW[:3] + (0,))
    alone.putalpha(base.getchannel('A').point(lambda v: v * SHADOW[3] // 255))
    alone.alpha_composite(eyes)
    for n, im in enumerate((base, alone, done), 1):
        save(im.crop(box).resize((240, 240), Image.HAMMING), f'a-face-{n}')


steps()
layers()
faces()
