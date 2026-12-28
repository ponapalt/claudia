"""自由帳。out/<名前>.json に書いた場面を描いて、out/<名前>.png（動くものは .gif）にする。

python work/picture/draw-free.py <名前>
python work/picture/draw-free.py --list      使える名前の一覧

書き方は README.md。置き場は、環境変数 PICTURE_DIR で変えられる。JSON は絵のデータだけで、プログラムは書けない。生の SVG は、絵の要素だけを通し、
外のファイルや URL を読む書き方とスクリプトを断る（ページにも CSP を付けて、通信とスクリプトを止める）。
描画には work/surfaces_svg/ を使う（読むだけ）。
"""
import base64
import html
import importlib.util
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True


def sibling(name):
    s = importlib.util.spec_from_file_location(name.replace('-', '_'), os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '.py'))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


dp, wa = sibling('draw-picture'), sibling('wordart')
sys.path.insert(0, os.path.join(dp.REPO, 'work', 'surfaces_svg'))

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

import pen  # noqa: E402
import claudia as c  # noqa: E402
import surfaces  # noqa: E402
import anthony as a  # noqa: E402
import butler  # noqa: E402,F401
import trays  # noqa: E402,F401

MAX_COPIES, MAX_FRAMES, MAX_SIDE = 300, 48, 2000
FACES = {**dp.FACES, 28: 'お辞儀', 29: '宙に浮いてびっくり'}
EYES = {'normal': None, 'closed': 'closed', 'drowsy': 'drowsy', 'glare': 'glare', 'cross': 'cross', 'smile': 'smile', 'proud': 'proud',
        'worried': 'worried', 'wide': 'wide', 'sad': 'sad', 'musing': 'musing'}
BROWS = ['worried', 'anxious', 'cross', 'raised', 'flat', 'arched', 'calm', 'sad']
MOUTHS = ['shy', 'downturned', 'pout', 'smug', 'open', 'frown', 'laugh', 'tiny', 'o']
BUTLER_FACES = {10: '素（半目）', 11: '刮目', 12: '半目（白目が覗く）', 19: '宙に浮いて刮目'}
BLENDS = ['multiply', 'screen', 'overlay', 'difference', 'exclusion', 'hard-light', 'color-dodge', 'luminosity', 'color']
FONTS = {'mincho': "'Yu Mincho Demibold','Yu Mincho',serif", 'gothic': "'Noto Sans JP Black','Noto Sans JP',sans-serif", 'kyokasho': "'UD Digi Kyokasho NK',serif",
         'pixel': "'MS Gothic',monospace", 'latin': "'Palatino Linotype',serif", 'script': "'Segoe Script',cursive", 'ink': "'Ink Free',cursive",
         'impact': "Impact,'Noto Sans JP Black',sans-serif", 'comic': "'Comic Sans MS',cursive"}
PLACE = {'x', 'y', 'rotate', 'flip', 'flop', 'opacity', 'stretch', 'skew', 'hue', 'saturate', 'bright', 'blur', 'silhouette', 'sticker', 'blend', 'repeat', 'scatter'}
KINDS = {
    'claudia': {'height', 'face', 'eyes', 'brow', 'mouth', 'blush', 'gloom', 'gaze', 'tilt', 'simple', 'outfit', 'hat', 'fan', 'glasses', 'tiara', 'rose'},
    'anthony': {'height', 'face', 'outfit', 'tray', 'monocle'},
    'prop': {'height'}, 'text': {'size', 'color', 'font', 'vertical', 'outline', 'spacing', 'align'},
    'bubble': {'w', 'h', 'to', 'shape', 'size', 'color', 'fill', 'font', 'vertical'},
    'wordart': {'style', 'shape', 'size', 'font', 'bend', 'spacing', 'depth', 'angle', 'color', 'outline'},
    'svg': set(), 'logo': {'height'}, 'picture': {'height'}, 'scene': set(),
}


def die(msg):
    sys.exit('描けない: ' + msg)


def num(v, where, lo=-1e5, hi=1e5):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or not lo <= v <= hi:
        die(f'{where} は {lo:g}〜{hi:g} の数: {v!r}')
    return v


def pick(v, choices, where):
    if isinstance(v, (list, dict)) or v not in choices:
        die(f'{where} に {v!r} はない（{"、".join(map(str, choices))}）')
    return v


def color(v, where):
    if not isinstance(v, str) or not re.fullmatch(r'#[0-9a-fA-F]{3,8}|[a-zA-Z]{3,20}|(rgb|hsl)a?\([\d., %]+\)', v):
        die(f'{where} は色: {v!r}')
    return v


# ---------------------------------------------------------------- 生の SVG
TAGS = set('g path rect circle ellipse line polyline polygon text tspan textPath defs symbol use linearGradient radialGradient stop clipPath mask pattern marker filter '
           'feGaussianBlur feTurbulence feDisplacementMap feColorMatrix feOffset feMerge feMergeNode feFlood feComposite feBlend feMorphology feConvolveMatrix '
           'feComponentTransfer feFuncR feFuncG feFuncB feFuncA feDiffuseLighting feSpecularLighting fePointLight feDistantLight feTile title'.split())


def clean_svg(text, where):
    if not isinstance(text, str) or len(text) > 200_000:
        die(f'{where} は 20 万字までの文字列')
    if '<!' in text or '<?' in text:
        die(f'{where} に宣言は書けない')
    try:
        root = ET.fromstring(f'<g>{text}</g>')
    except ET.ParseError as e:
        die(f'{where} の書き方が壊れている: {e}')
    for el in root.iter():
        if el.tag not in TAGS:
            die(f'{where} に <{el.tag}> は使えない')
        for k, v in el.attrib.items():
            flat = re.sub(r'\s|\\', '', v).lower()
            if k.lower().startswith('on') or '{' in k or k == 'src' or (k == 'href' and not v.startswith('#')):
                die(f'{where} に {k} は使えない')
            if 'url(' in re.sub(r'url\(["\']?#[\w-]+["\']?\)', '', flat) or '@import' in flat or 'image-set' in flat or 'script:' in flat or '\\' in v:
                die(f'{where} から外は読めない: {v[:60]}')
    return ''.join(ET.tostring(e, encoding='unicode') for e in root) if len(root) else ''


# ---------------------------------------------------------------- 絵の部品
symbols = {}


def symbol(key, view, draw):
    """人物や小物を 1 回だけ描いて、使い回す。戻り値は (id, 幅/高さ)。"""
    key = json.dumps(key, sort_keys=True, ensure_ascii=False)
    if key not in symbols:
        n = len(pen.out)
        draw()
        body = '\n'.join(pen.out[n:])
        del pen.out[n:]
        x, y, w, h = view
        sid = f'fig{len(symbols)}'
        symbols[key] = (sid, w / h, f'<symbol id="{sid}" viewBox="{x} {y} {w} {h}" overflow="visible">{body}</symbol>')
    return symbols[key][:2]


def claudia(l, where):
    n = pick(l.get('face', 0), FACES, where + ' の face')
    look = dict(surfaces.SURFACES[1011 if n == 28 else n])
    if 'eyes' in l:
        look.pop('lid', None)
        if lid := EYES[pick(l['eyes'], EYES, where + ' の eyes')]:
            look['lid'] = lid
    if 'brow' in l:
        b = l['brow'] if isinstance(l['brow'], list) else [l['brow']]
        if len(b) not in (1, 2):
            die(f'{where} の brow は名前 1 つか、左右の 2 つ')
        b = [pick(v, BROWS, where + ' の brow') for v in b]
        look['brow'] = b[0] if len(b) == 1 else tuple(b)
    if 'mouth' in l:
        look['mouth'] = pick(l['mouth'], MOUTHS, where + ' の mouth')
    if 'blush' in l:
        look['blush'] = num(l['blush'], where + ' の blush', 0, 6)
    if 'gloom' in l:
        look['gloom'] = num(l['gloom'], where + ' の gloom', 0, 1)
    if 'gaze' in l:
        if not isinstance(l['gaze'], list) or len(l['gaze']) != 2:
            die(f'{where} の gaze は [横, 縦]')
        look['gaze'] = tuple(num(v, where + ' の gaze', -40, 40) for v in l['gaze'])
    if 'tilt' in l:
        look['head'] = f'{look.get("head") or ""} rotate({num(l["tilt"], where + " の tilt", -360, 360)} 500 560)'
    hat = pick(l['hat'], dp.HATS, where + ' の hat') if l.get('hat') else None
    look.update(hat=hat, tiara=bool(l.get('tiara', not hat)), rose=bool(l.get('rose', True)), glasses=bool(l.get('glasses', False)),
                item=pick(l.get('fan', 'western'), dp.FANS, where + ' の fan'))
    outfit, simple = pick(l.get('outfit', 'dress'), dp.OUTFITS, where + ' の outfit'), bool(l.get('simple'))

    def draw():
        if not simple:
            return c.draw(outfit, look)
        # 目を点にした簡略な顔（work/surfaces_svg/icon.py と同じ描き方）。差し替えた関数は元に戻す
        import icon
        keep = {k: getattr(c, k) for k in ('eye', 'upper_lash', 'mouth', 'ink', 'draw')}
        real = c.draw
        c.draw = lambda _, k: real(outfit, dict(look, **k))
        try:
            icon.claudia()
        finally:
            for k, v in keep.items():
                setattr(c, k, v)
    return symbol(['claudia', outfit, simple, {k: v for k, v in l.items() if k in KINDS['claudia'] - {'height'}}], (0, 0, 1024, 1536), draw)


def anthony(l, where):
    n = pick(l.get('face', 10), BUTLER_FACES, where + ' の face')
    outfit = pick(l.get('outfit', 'tailcoat'), dp.BUTLERS, where + ' の outfit')
    tray = pick(l.get('tray', 'tea'), dp.TRAYS, where + ' の tray') if l.get('tray', 'tea') else None
    return symbol(['anthony', n, outfit, tray, bool(l.get('monocle'))], (0, 0, 1024, 1536), lambda: a.draw(n, outfit, tray, glass=bool(l.get('monocle'))))


def prop(name, where):
    if name in dp.TRAYS:
        return symbol(['tray', name], (134, 400, 360, 440), lambda: a.draw(10, 'tailcoat', name, layer='tray'))
    pick(name, {**dp.TRAYS, **dp.FANS}, where)
    return symbol(['fan', name], (520, 590, 400, 260), lambda: c.FANS[name][0](731, 786, 125, 16, 152))


def picture(name, where):
    if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,39}', name):
        die(f'{where} は置き場にある絵の名前（拡張子なし）')
    path = os.path.join(dp.STOCK, name + '.png')
    if not os.path.isfile(path):
        die(f'{where} の絵がない: {name}.png')
    w, h = Image.open(path).size
    if name not in symbols:
        with open(path, 'rb') as fp:
            data = base64.b64encode(fp.read()).decode()
        symbols[name] = (f'pic{len(symbols)}', w / h, f'<symbol id="pic{len(symbols)}" viewBox="0 0 {w} {h}"><image width="{w}" height="{h}" href="data:image/png;base64,{data}"/></symbol>')
    return symbols[name][:2]


def logo(name, where):
    pick(name, dp.LOGOS, where + ' の logo')
    if ('logo', name) not in symbols:
        (x, y, w, h), body = dp.logo(name)
        symbols['logo', name] = (f'logo-{name}', w / h, f'<symbol id="logo-{name}" viewBox="{x} {y} {w} {h}" overflow="visible">{body}</symbol>')
    return symbols['logo', name][:2]


def lettering(l, get, where, size=None):
    lines = str(l['text'] if 'text' in l else l['bubble']).split('\n')
    size = size or get('size', 40, 1, 1500)
    font = l.get('font', 'mincho')
    family = FONTS.get(font) or (f"'{font}',serif" if isinstance(font, str) and re.fullmatch(r'[\w -]{1,40}', font) else die(f'{where} の font: {font!r}'))
    col = color(l.get('color', '#3A2419' if 'bubble' in l else '#F3E6D0'), where + ' の color')
    out = f'stroke="{color(l["outline"], where + " の outline")}" stroke-width="{size * .16:.1f}" paint-order="stroke" stroke-linejoin="round"' if l.get('outline') else ''
    anchor = pick(l.get('align', 'middle'), ['start', 'middle', 'end'], where + ' の align')
    mode = 'writing-mode:vertical-rl;' if l.get('vertical') else ''
    s = ''
    for i, t in enumerate(lines):
        off = (i - (len(lines) - 1) / 2) * size * 1.4
        pos = f'x="{-off:.1f}" y="0"' if mode else f'x="0" y="{off + size * .36:.1f}"'
        s += (f'<text {pos} text-anchor="{anchor}" xml:space="preserve" font-size="{size}" font-weight="600" fill="{col}" {out} '
              f'style="font-family:{html.escape(family)};{mode}letter-spacing:{num(l.get("spacing", 0), where + " の spacing", -100, 500)}px">{html.escape(t)}</text>')
    return s, lines, size


def bubble(l, get, where):
    size = get('size', 30, 1, 400)
    body, lines, _ = lettering(l, get, where, size)
    long, short = max(map(len, lines)) * size + size * 2.2, len(lines) * size * 1.4 + size * 1.6
    w, h = (short, long) if l.get('vertical') else (long, short)
    w, h = get('w', w, 1, 5000) / 2, get('h', h, 1, 5000) / 2
    fill = color(l.get('fill', '#FAF5EA'), where + ' の fill')
    shape = pick(l.get('shape', 'round'), ['round', 'oval', 'shout', 'think', 'box'], where + ' の shape')
    line = f'fill="{fill}" stroke="#3A2419" stroke-width="3" stroke-linejoin="round"'
    tail = ''
    if 'to' in l:
        if not isinstance(l['to'], list) or len(l['to']) != 2:
            die(f'{where} の to は [x, y]（絵の座標）')
        tx, ty = num(l['to'][0], where) - get('x', 0), num(l['to'][1], where) - get('y', 0)
        d = math.hypot(tx, ty) or 1
        nx, ny = -ty / d * size * .5, tx / d * size * .5
        if shape == 'think':
            edge = 1 / max(math.hypot(tx / (w * 1.1), ty / (h * 1.1)), 1e-6)
            for k, r in ((.25, .45), (.6, .3), (.95, .18)):
                m = edge + (1 - edge) * k
                tail += f'<circle cx="{tx * m:.1f}" cy="{ty * m:.1f}" r="{size * r:.1f}" {line}/>'
        else:
            tail = f'M{nx:.1f} {ny:.1f}L{tx:.1f} {ty:.1f}L{-nx:.1f} {-ny:.1f}Z'
    if shape == 'oval':
        d_ = f'<ellipse rx="{w * 1.2:.1f}" ry="{h * 1.2:.1f}" @/>'
    elif shape == 'shout':
        pts = ' '.join(f'{math.cos(i * math.pi / 14) * w * k:.1f},{math.sin(i * math.pi / 14) * h * k:.1f}' for i in range(28) for k in ((1.75 if i % 2 else 1.25),))
        d_ = f'<polygon points="{pts}" @/>'
    elif shape == 'think':
        d_ = ''.join(f'<ellipse cx="{math.cos(i * math.pi / 5) * w * .8:.1f}" cy="{math.sin(i * math.pi / 5) * h * .75:.1f}" rx="{w * .42:.1f}" ry="{h * .55:.1f}" @/>' for i in range(10)) + f'<ellipse rx="{w:.1f}" ry="{h:.1f}" @/>'
    else:
        d_ = f'<rect x="{-w:.1f}" y="{-h:.1f}" width="{2 * w:.1f}" height="{2 * h:.1f}" rx="{0 if shape == "box" else min(w, h) * .55:.1f}" @/>'
    if shape == 'think':
        return tail + d_.replace('@', line) + d_.replace('@', f'fill="{fill}"') + body
    # 縁を先に描き、塗りを重ねて、しっぽと本体の境の線を消す
    path = f'<path d="{tail}" @/>' if tail else ''
    return (path + d_).replace('@', line) + (path + d_).replace('@', f'fill="{fill}"') + body


def wordart(l, get, where):
    text = l['wordart']
    if not isinstance(text, str) or not 1 <= len(text) <= 60:
        die(f'{where} の wordart は 60 字までの文字列')
    colors = l.get('color')
    if colors is not None:
        colors = [color(v, where + ' の color') for v in (colors if isinstance(colors, list) else [colors])]
        if not 1 <= len(colors) <= 12:
            die(f'{where} の color の列は 1〜12 色')
        colors *= 2 if len(colors) == 1 else 1
    return wa.draw(text, pick(l.get('style', 'rainbow'), wa.STYLES, where + ' の style'), pick(l.get('shape', 'flat'), wa.SHAPES, where + ' の shape'),
                   pick(l.get('font', 'gothic'), wa.FONTS, where + ' の font'), get('size', 120, 8, 1000), get('bend', .5, -1, 1), get('spacing', 0, -200, 500),
                   get('depth', 0, 0, 1) if 'depth' in l else None, get('angle', 60, -3600, 3600), colors, color(l['outline'], where + ' の outline') if 'outline' in l else None, die)


# ---------------------------------------------------------------- 場面
def at(v, t, where, lo=-1e5, hi=1e5):
    """数はそのまま。列なら、動く絵の途中の値（等間隔のキーフレーム）。"""
    if not isinstance(v, list):
        return num(v, where, lo, hi)
    if not 1 <= len(v) <= 48:
        die(f'{where} の列は 1〜48 個')
    v = [num(q, where, lo, hi) for q in v]
    p = t * (len(v) - 1)
    i = min(int(p), max(len(v) - 2, 0))
    return v[i] + (v[min(i + 1, len(v) - 1)] - v[i]) * (p - i)


def layer(l, i, t, W, H, extra, count):
    where = f'{i + 1} 番目の層'
    if not isinstance(l, dict):
        die(f'{where} は {{...}} で書く')
    kind = next((k for k in KINDS if k in l), None)
    if l.get('figure') in ('claudia', 'anthony'):
        kind = l['figure']
    if not kind:
        die(f'{where} に figure / prop / text / wordart / logo / bubble / svg / picture / scene のどれかが要る')
    unknown = set(l) - KINDS[kind] - PLACE - {'figure', kind}
    if unknown:
        die(f'{where}（{kind}）に知らない項目: {"、".join(sorted(unknown))}')

    def get(k, default, lo=-1e5, hi=1e5):
        return at(l.get(k, default), t, f'{where} の {k}', lo, hi)

    if kind in ('claudia', 'anthony', 'prop', 'logo', 'picture'):
        sid, ratio = {'claudia': claudia, 'anthony': anthony}[kind](l, where) if kind in ('claudia', 'anthony') else {'prop': prop, 'logo': logo, 'picture': picture}[kind](l[kind], where)
        h = get('height', {'claudia': 660, 'anthony': 400, 'prop': 220, 'logo': 300, 'picture': 300}[kind], 1, 20000)
        body = f'<use href="#{sid}" x="{-h * ratio / 2:.2f}" y="{-h / 2:.2f}" width="{h * ratio:.2f}" height="{h:.2f}"/>'
        x, y = get('x', W / 2), get('y', H / 2)
    elif kind == 'text':
        body, x, y = lettering(l, get, where)[0], get('x', W / 2), get('y', H / 2)
    elif kind == 'wordart':
        body, x, y = wordart(l, get, where), get('x', W / 2), get('y', H / 2)
    elif kind == 'bubble':
        body, x, y = bubble(l, get, where), get('x', W / 2), get('y', H / 2)
    elif kind == 'scene':
        pick(l['scene'], dp.SCENES, where + ' の scene')
        body = f'<g transform="scale({W / dp.W:.4f} {H / dp.H:.4f}) translate({-dp.W / 2} {-dp.H / 2})">{dp.scene(l["scene"], random.Random(i), dp.W / 2)}</g>'
        x, y = get('x', W / 2), get('y', H / 2)
    else:
        body, x, y = clean_svg(l['svg'], where), get('x', 0), get('y', 0)

    st = l.get('stretch', [1, 1])
    if not isinstance(st, list) or len(st) != 2:
        die(f'{where} の stretch は [横, 縦]')
    sx = at(st[0], t, where + ' の stretch', -50, 50) * (-1 if l.get('flip') else 1)
    sy = at(st[1], t, where + ' の stretch', -50, 50) * (-1 if l.get('flop') else 1)
    fx = []
    if 'silhouette' in l:
        extra.append(f'<filter id="sil{i}" x="-50%" y="-50%" width="200%" height="200%"><feFlood flood-color="{color(l["silhouette"], where)}"/><feComposite in2="SourceAlpha" operator="in"/></filter>')
        fx.append(f'url(#sil{i})')
    for k, css, d in (('hue', 'hue-rotate({}deg)', 0), ('saturate', 'saturate({})', 1), ('bright', 'brightness({})', 1), ('blur', 'blur({}px)', 0)):
        if k in l:
            fx.append(css.format(round(get(k, d, -3600 if k == 'hue' else 0, 3600), 3)))
    if 'sticker' in l:
        extra.append(f'<filter id="stk{i}" x="-50%" y="-50%" width="200%" height="200%"><feMorphology in="SourceAlpha" operator="dilate" radius="{num(l["sticker"], where, 0, 60)}" result="m"/>'
                     '<feFlood flood-color="#FAF5EA"/><feComposite in2="m" operator="in" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')
        fx.append(f'url(#stk{i})')
    style = f'filter:{" ".join(fx)};' if fx else ''
    if 'blend' in l:
        style += f'mix-blend-mode:{pick(l["blend"], BLENDS, where + " の blend")};'
    inner = f'<g transform="skewX({get("skew", 0, -89, 89):.2f}) scale({sx:.4f} {sy:.4f})">{body}</g>'

    def copy(cx, cy, rot, k, h):
        return f'<g transform="translate({cx:.2f} {cy:.2f}) rotate({rot:.2f}) scale({k:.4f})"' + (f' style="filter:hue-rotate({h:.1f}deg)"' if h else '') + f'>{inner}</g>'

    rot, copies = get('rotate', 0), []
    if 'repeat' in l:
        r = l['repeat']
        if not isinstance(r, dict) or set(r) - {'count', 'dx', 'dy', 'rotate', 'scale', 'hue'}:
            die(f'{where} の repeat は count、dx、dy、rotate、scale、hue')
        r = {k: at(v, t, f'{where} の repeat.{k}') for k, v in r.items()}
        for n in range(int(num(r.get('count', 2), where + ' の repeat.count', 1, MAX_COPIES))):
            copies.append(copy(x + n * r.get('dx', 0), y + n * r.get('dy', 0), rot + n * r.get('rotate', 0), max(min(r.get('scale', 1) ** n, 100), 1e-4), n * r.get('hue', 0)))
    elif 'scatter' in l:
        r = l['scatter']
        if not isinstance(r, dict) or set(r) - {'count', 'seed', 'rotate', 'scale', 'hue'}:
            die(f'{where} の scatter は count、seed、rotate、scale、hue')
        rnd = random.Random(str(r.get('seed', i)))
        lo, hi = r['scale'] if isinstance(r.get('scale'), list) and len(r['scale']) == 2 else (1, 1)
        spin, dye = num(r.get('rotate', 0), where, 0, 360), num(r.get('hue', 0), where, 0, 360)
        for _ in range(int(num(r.get('count', 10), where + ' の scatter.count', 1, MAX_COPIES))):
            # x、y は、ばらまいた全体のずらし（動く絵で流せる。端から出たら反対側から出る）
            copies.append(copy((rnd.uniform(0, W) + get('x', 0)) % W, (rnd.uniform(0, H) + get('y', 0)) % H, rot + rnd.uniform(-spin, spin),
                               rnd.uniform(num(lo, where, .001, 100), num(hi, where, .001, 100)), rnd.uniform(-dye, dye)))
    else:
        copies.append(copy(x, y, rot, 1, 0))
    count[0] += len(copies)
    if count[0] > MAX_COPIES:
        die(f'絵の数は全部で {MAX_COPIES} まで')
    return f'<g opacity="{get("opacity", 1, 0, 1):.3f}" style="{style}">{"".join(copies)}</g>'


# ---------------------------------------------------------------- 仕上げの効果
def effect(im, name, v, t):
    h, w = im.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    move = lambda mx, my: cv2.remap(im, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    rng = np.random.default_rng(int(t * 1000) + 7)
    f = im.astype(np.float32)
    grey = f @ np.array([.299, .587, .114], np.float32)
    if name == 'pixel':
        n = max(int(v), 1)
        return cv2.resize(cv2.resize(im, (max(w // n, 1), max(h // n, 1)), interpolation=cv2.INTER_AREA), (w, h), interpolation=cv2.INTER_NEAREST)
    if name == 'sepia':
        s = np.stack([grey * 1.07 + 18, grey * .92 + 8, grey * .72], -1)
        return np.clip(f * (1 - v) + s * v, 0, 255).astype(np.uint8)
    if name == 'mono':
        return np.clip(f * (1 - v) + grey[..., None] * v, 0, 255).astype(np.uint8)
    if name == 'invert':
        return np.clip(f * (1 - v) + (255 - f) * v, 0, 255).astype(np.uint8)
    if name == 'poster':
        q = 255 / max(int(v) - 1, 1)
        return np.clip(np.round(f / q) * q, 0, 255).astype(np.uint8)
    if name == 'halftone':
        n = max(v, 3)
        u, w_ = (xx + yy) * .7071, (xx - yy) * .7071
        dots = np.hypot((u % n) - n / 2, (w_ % n) - n / 2)
        ink = dots < np.sqrt(1 - cv2.GaussianBlur(grey, (0, 0), n / 3) / 255) * n * .75
        return np.where(ink[..., None], np.array([58, 36, 25]), np.array([250, 245, 234])).astype(np.uint8)
    if name == 'glitch':
        out = im.copy()
        for _ in range(int(6 + v)):
            y, hh = int(rng.integers(0, h)), int(rng.integers(3, max(h // 9, 4)))
            out[y:y + hh] = np.roll(out[y:y + hh], int(rng.normal(0, v * 2 + 1)), axis=1)
        out[..., 0], out[..., 2] = np.roll(out[..., 0], int(v), 1), np.roll(out[..., 2], -int(v), 1)
        return out
    if name == 'wave':
        return move(xx + v * np.sin(yy / 28 + t * 2 * np.pi), yy + v * .5 * np.sin(xx / 40 + t * 2 * np.pi))
    if name in ('swirl', 'bulge', 'fisheye'):
        dx, dy = xx - w / 2, yy - h / 2
        r, big = np.hypot(dx, dy), min(w, h) * .6
        k = np.clip(1 - r / big, 0, 1)
        if name == 'swirl':
            an = np.deg2rad(v) * k ** 2
            return move(w / 2 + dx * np.cos(an) - dy * np.sin(an), h / 2 + dx * np.sin(an) + dy * np.cos(an))
        z = 1 - np.clip(v, -2, .95) * k ** (1 if name == 'bulge' else .5)
        return move(w / 2 + dx * z, h / 2 + dy * z)
    if name == 'kaleido':
        n = max(int(v), 2)
        an, r = np.arctan2(yy - h / 2, xx - w / 2), np.hypot(xx - w / 2, yy - h / 2)
        an = np.abs((an % (2 * np.pi / n)) - np.pi / n) - np.pi / 2
        return move(w / 2 + r * np.cos(an), h / 2 + r * np.sin(an))
    if name == 'mirror':
        out = im.copy()
        out[:, w - w // 2:] = out[:, :w // 2][:, ::-1]
        return out
    if name == 'crt':
        lines = 1 - .35 * v * (np.arange(h) % 3 == 0)
        vig = 1 - .6 * v * (np.hypot((xx - w / 2) / w, (yy - h / 2) / h)) ** 2 * 2
        return np.clip(f * lines[:, None, None] * vig[..., None], 0, 255).astype(np.uint8)
    if name == 'noise':
        return np.clip(f + rng.normal(0, v, (h, w, 1)), 0, 255).astype(np.uint8)
    if name == 'oil':
        n = max(int(v), 1)
        return cv2.pyrMeanShiftFiltering(im, n, n * 3)
    if name == 'sketch':
        g = grey.astype(np.uint8)
        s = cv2.divide(g, 255 - cv2.GaussianBlur(255 - g, (0, 0), max(v, 1)), scale=256)
        return np.clip(s[..., None] / 255 * np.array([250, 245, 234]), 0, 255).astype(np.uint8)
    if name == 'melt':
        drip = v * np.abs(np.sin(np.arange(w) / 23) + .6 * np.sin(np.arange(w) / 9.1 + 1))
        return move(xx, yy - drip[None, :] * (yy / h) ** 1.5)


EFFECTS = {'pixel': (12, 'ドット絵（粒の大きさ）'), 'sepia': (1, '古写真'), 'mono': (1, '白黒'), 'invert': (1, '色の反転'), 'poster': (4, '色数を減らす'),
           'halftone': (8, '印刷の網点'), 'glitch': (12, '画面の乱れ'), 'wave': (12, '波打つ'), 'swirl': (180, '渦（度）'), 'bulge': (.6, '膨らむ。負でへこむ'),
           'fisheye': (.5, '魚眼'), 'kaleido': (8, '万華鏡（枚数）'), 'mirror': (1, '左右の鏡写し'), 'crt': (1, 'ブラウン管'), 'noise': (25, 'ざらつき'),
           'oil': (12, '油絵'), 'sketch': (14, '鉛筆画'), 'melt': (90, '溶ける')}


def shoot(job):
    svgs, W, H = job
    page_svg = ''.join(svgs)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page, shot = os.path.join(tmp, 'page.html'), os.path.join(tmp, 'shot.png')
        with open(page, 'w', encoding='utf-8') as fp:
            fp.write('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; img-src data:">'
                     '<style>*{margin:0}svg{display:block}body{overflow:hidden}</style>' + page_svg)
        browser = next((b for b in dp.BROWSERS if os.path.isfile(b)), None) or die('Chrome も Edge も見つからない')
        subprocess.run([browser, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={W},{H * len(svgs)}',
                        '--user-data-dir=' + os.path.join(tmp, 'user'), '--screenshot=' + shot, 'file:///' + page.replace('\\', '/')],
                       check=True, timeout=150, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        im = np.array(Image.open(shot).convert('RGB'))
    if im.shape[:2] != (H * len(svgs), W):
        die(f'撮れた大きさが違う: {im.shape}')
    return [im[k * H:(k + 1) * H] for k in range(len(svgs))]


def listing():
    dp.listing()
    for title, d in (('claudia の face（追加）', {28: FACES[28], 29: FACES[29]}), ('anthony の face', BUTLER_FACES), ('wordart の style', {k: v['label'] for k, v in wa.STYLES.items()}), ('wordart の shape', {k: v[0] for k, v in wa.SHAPES.items()}), ('効果 effects（既定の強さ）', {k: f'{d} {v}' for k, (v, d) in EFFECTS.items()})):
        print(title + '\n' + '\n'.join(f'  {k}: {v}' for k, v in d.items()))
    for title, d in (('eyes', EYES), ('brow', BROWS), ('mouth', MOUTHS), ('blend', BLENDS), ('wordart の font', wa.FONTS), ('font（ほかに、Windows にある書体の名前も書ける）', FONTS)):
        print(f'{title}: {", ".join(d)}')


def main():
    if len(sys.argv) != 2 or sys.argv[1] in ('-h', '--help'):
        sys.exit(__doc__)
    name = sys.argv[1]
    if name == '--list':
        return listing()
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,39}', name):
        die('名前は半角の小文字、数字、ハイフンで 40 字まで')
    try:
        with open(os.path.join(dp.STOCK, name + '.json'), encoding='utf-8-sig') as fp:
            spec = json.load(fp)
    except FileNotFoundError:
        die(f'{name}.json が置き場にない')
    except ValueError as e:
        die(f'JSON の書き方が壊れている: {e}')
    if not isinstance(spec, dict) or set(spec) - {'size', 'background', 'layers', 'effects', 'frames', 'fps', 'border', 'memo'}:
        die('いちばん外は size、background、layers、effects、frames、fps、border、memo')
    frames = int(num(spec.get('frames', 1), 'frames', 1, MAX_FRAMES))
    size = spec.get('size', [600, 338] if frames > 1 else [1200, 675])
    if not isinstance(size, list) or len(size) != 2:
        die('size は [横, 縦]')
    W, H = (int(num(v, 'size', 16, 800 if frames > 1 else MAX_SIDE)) for v in size)
    layers = spec.get('layers', [])
    if not isinstance(layers, list) or len(layers) > 100:
        die('layers は 100 までの列')
    bg = color(spec.get('background', '#1F1218'), 'background')
    fx = []
    for e in spec.get('effects', []):
        k, v = next(iter(e.items())) if isinstance(e, dict) and len(e) == 1 else (e, None)
        pick(k, EFFECTS, 'effects')
        fx.append((k, EFFECTS[k][0] if v is None else v))

    c.start()
    svgs, times = [], []
    for n in range(frames):
        # 動きは輪になるように、最後のコマの次が最初のコマに続く
        t = n / frames if frames > 1 else 0
        times.append(t)
        extra = []
        count = [0]
        body = ''.join(layer(l, i, t, W, H, extra, count) for i, l in enumerate(layers))
        if spec.get('border'):
            body += ''.join(dp.rect(m, m, W - 2 * m, H - 2 * m, 'none', 'stroke="#C9A15E"') for m in (12.5, 18.5))
        svgs.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{"".join(extra)}</defs>{dp.rect(0, 0, W, H, bg)}{body}</svg>')
    shared = f'<svg width="0" height="0" style="position:absolute"><defs>{dp.GRADIENTS}{"".join(pen.defs)}{"".join(s[2] for s in symbols.values())}</defs></svg>'
    per = max(1, 6000 // H)
    groups = [svgs[k:k + per] for k in range(0, frames, per)]
    for g in groups:
        g[0] = shared + g[0]
    with ThreadPoolExecutor(3) as pool:
        shots = [im for part in pool.map(shoot, [(g, W, H) for g in groups]) for im in part]
    for n, t in enumerate(times):
        for k, v in fx:
            shots[n] = np.ascontiguousarray(effect(shots[n], k, at(v, t, 'effects の ' + k), t))
    out = os.path.join(dp.STOCK, name + ('.gif' if frames > 1 else '.png'))
    if frames == 1:
        Image.fromarray(shots[0]).save(out, optimize=True)
    else:
        fps = num(spec.get('fps', 12), 'fps', 1, 25)
        ims = [Image.fromarray(s).quantize(255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE) for s in shots]
        ims[0].save(out, save_all=True, append_images=ims[1:], duration=round(100 / fps) * 10, loop=0, optimize=False)
        # 動く絵は Read で 1 コマしか見えないので、コマを並べた見本も作る
        step = max(1, math.ceil(frames / 12))
        cells = shots[::step][:12]
        cols = min(4, len(cells))
        cw, ch = 320, round(320 * H / W)
        sheet = Image.new('RGB', (cols * cw, math.ceil(len(cells) / cols) * ch))
        for i, s in enumerate(cells):
            sheet.paste(Image.fromarray(s).resize((cw, ch)), (i % cols * cw, i // cols * ch))
        os.makedirs(os.path.join(dp.STOCK, 'check'), exist_ok=True)
        look = os.path.join(dp.STOCK, 'check', name + '.png')
        sheet.save(look)
        print('コマの見本:', look.replace('\\', '/'))
    print('描いた:', out.replace('\\', '/'), f'{os.path.getsize(out) // 1024}KB')


if __name__ == '__main__':
    main()
