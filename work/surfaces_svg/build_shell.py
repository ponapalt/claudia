"""surfaces/ の絵から、シェル shell/master/ の画像と surfaces.txt を作る。

python build_shell.py          全部を作る（numpy、opencv-python、Pillow、playwright が要る）
python build_shell.py --hits   当たり判定の塗り分け図（surfaces/hits.png）も作る

- 画像: クローディアは 1024x1536 を 333x500 に縮小する。アンソニーは高さ 300 に縮小し、333x500 の下端中央に置く。
  表情だけの差分は、土台の絵と違う画素だけを切り出したパーツにする（重ねると、元の絵と 1 画素も違わない）
- 当たり判定: 部品ごとに 1 色で塗った絵を SVG から描かせ、見えている形を多角形（collisionex の polygon）に起こす。
  手前の部品に隠れた所は、手前の判定になる。どの部品がどの判定かは TAGS と regions にある
- surfaces.txt はこのスクリプトが書く。手で直さないこと（descript.txt と surfacetable.txt は手で書く）
"""
import os
import sys

import cv2
import numpy as np
from PIL import Image

import pen
import claudia as c
import surfaces as s
import anthony as a

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'surfaces')
OUT = os.path.normpath(os.path.join(HERE, '..', '..', 'shell', 'master'))
W, H = 333, 500
CLAUDIA = (H / 1536, 0, 0)  # 倍率、置く位置
ANTHONY = (300 / 1536, 66, 200)
FACE = (115, 90, 205, 165)  # 表情だけの差分で、絵が変わってよい範囲


# ---------------------------------------------------------------- 画像
def place(im, how):
    """1024x1536 の絵を縮小して 333x500 に置く。im は PIL の画像、返すのは配列。"""
    k, ox, oy = how
    w, h = min(W, int(1024 * k)), round(1536 * k)
    small = im.resize((w, h), Image.LANCZOS, box=(0, 0, w / k, h / k))
    full = Image.new(im.mode, (W, H))
    full.paste(small, (ox, oy))
    return np.array(full)


def load(n):
    p = place(Image.open(os.path.join(SRC, f'surface{n:02}.png')).convert('RGBA'), ANTHONY if n in s.ANTHONY else CLAUDIA)
    al = p[..., 3]
    al[al >= 240] = 255  # 部品の継ぎ目の、わずかな透け
    p[al <= 8] = 0  # SSP が描かない薄さ
    return p


def save(p, name):
    Image.fromarray(p, 'RGBA').save(os.path.join(OUT, name + '.png'), optimize=True)


def over(base, part):
    """SSP の overlay と同じ重ね方。パーツは不透明の画素だけでできている。"""
    o = base.copy()
    h, w = part.shape[:2]
    m = part[..., 3] == 255
    o[:h, :w][m] = part[m]
    return o


def part(base, new, face=FACE):
    """base に重ねると new になるパーツ。左上から、違う画素の右下までの大きさで、0,0 に重ねる。

    顔の外の差は、ブラウザの描画の揺らぎ（値で数段まで）なので捨てる。"""
    x0, y0, x1, y1 = face
    away = np.ones((H, W), bool)
    away[y0:y1, x0:x1] = False
    assert np.abs(base.astype(int) - new)[away].max() <= 10, '顔の外が違う'
    new = np.where(away[..., None], base, new)
    d = (base != new).any(-1)
    assert (new[d][:, 3] == 255).all() and (base[d][:, 3] == 255).all(), '輪郭が動いている'
    ys, xs = np.nonzero(d)
    p = np.where(d[..., None], new, 0).astype(np.uint8)[:ys.max() + 1, :xs.max() + 1]
    assert (over(base, p) == new).all()
    return p


# ---------------------------------------------------------------- 当たり判定
# 塗り分けの色。元の絵に出てこない色にする
INK = dict(fan='#00FF01', face='#FF00FE', hair='#0100FF', crown='#FF8001', rose='#01FFA0', torso='#00FFFE', skirt='#FEFF00', foot='#FF0001',
           tray='#00FE80', horn='#8000FE', head='#FE0080', body='#80FE01')
COLLISION_ORDER = ('Fan', 'Rose', 'Tray', 'Face', 'Head', 'Hair', 'Bust', 'Foot', 'Body', 'Skirt')


def flat(name):
    """中身を 1 色で塗りつぶすフィルター。縁もぼかさない。"""
    return (f'<filter id="flat-{name}" x="-.2" y="-.2" width="1.4" height="1.4" color-interpolation-filters="sRGB">'
            f'<feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="discrete" tableValues="0 1"/></feComponentTransfer>'
            f'<feFlood flood-color="{INK[name]}"/><feComposite in2="a" operator="in"/></filter>')


def tag(name, f):
    def g(*p, **k):
        pen.emit(f'<g filter="url(#flat-{name})">')
        f(*p, **k)
        pen.emit('</g>')
    return g


def bracket(before, f, after=''):
    def g(*p, **k):
        pen.emit(before)
        f(*p, **k)
        if after:
            pen.emit(after)
    return g


def dye():
    """部品の関数を、1 色で塗るものに差し替える。このあとに描く絵は、全部が塗り分け図になる。"""
    for n in ('back_hair', 'big_curls', 'curl_rolls', 'front_locks', 'sweeps'):
        setattr(c, n, tag('hair', getattr(c, n)))
    # 頭の中は、後ろ側の髪 → 耳、顔、目鼻 → 前髪の順に描かれるので、部品の切れ目で色を替える
    c.strays = bracket('<g filter="url(#flat-hair)">', c.strays)
    c.ears = bracket('</g><g filter="url(#flat-face)">', c.ears)
    c.bangs = bracket('</g><g filter="url(#flat-hair)">', c.bangs, '</g>')
    c.upper_lash = tag('face', c.upper_lash)
    c.tiara, c.rose = tag('crown', c.tiara), tag('rose', c.rose)
    fan = tag('fan', c.fan)
    s.fan, s.closed_fan = fan, tag('fan', s.closed_fan)
    kinds = {c.shoes: 'foot', c.underskirt: 'skirt', c.overskirt: 'skirt', c.bodice: 'torso', c.bow: 'torso'}
    dyed = {f: tag(k, f) for f, k in kinds.items()}
    dyed[c.fan] = fan
    c.trunk = tag('torso', c.trunk)
    o = dict(c.OUTFITS['dress'])
    for layer in ('feet', 'body', 'arms', 'item'):
        o[layer] = [dyed.get(f, f) for f in o[layer]]
    c.OUTFITS['dress'] = o
    for names, k in ((('tray', 'saucer', 'cup', 'cookie'), 'tray'), (('horn',), 'horn'), (('head',), 'head'),
                     (('feet',), 'foot'), (('belly', 'coat', 'shirt', 'lapels', 'flap', 'bow_tie', 'brooch'), 'body')):
        for n in names:
            setattr(a, n, tag(k, getattr(a, n)))


def dyed_pictures(ns, tmp):
    """塗り分け図を描いて、番号 → 1024x1536 の配列にする。"""
    dye()
    files = []
    for n in ns:
        c.start()
        pen.defs.extend(map(flat, INK))
        a.draw(n) if n in s.ANTHONY else c.draw('dress', s.SURFACES[n])
        files.append(os.path.join(tmp, f'hit{n}.svg'))
        with open(files[-1], 'w', encoding='utf-8') as fp:
            fp.write(pen.svg())
    c.render(files)
    return {n: np.array(Image.open(f[:-3] + 'png').convert('RGBA')) for n, f in zip(ns, files)}


def regions(pic, n):
    """塗り分け図から、判定の名前 → 1024x1536 での形。"""
    is_ = {k: (pic == [*bytes.fromhex(v[1:]), 255]).all(-1) for k, v in INK.items()}
    y = np.arange(1536)[:, None]
    if n in s.ANTHONY:
        brow = 415  # 眉のすぐ上。ここから上とひれが Head、下が Face
        # 目鼻は塗り分けの外なので、頭の形の穴として埋める
        head = close(is_['head'], 91)
        return dict(Tray=close(is_['tray'], 9), Head=is_['horn'] | head & (y < brow), Face=head & (y >= brow),
                    Foot=is_['foot'], Body=close(is_['body'], 9))
    front = close(is_['fan'], 9)
    rose = close(is_['rose'], 9) & ~front
    hair = close(is_['hair'], 11) & ~front & ~rose & ~is_['torso'] & ~is_['crown']
    dip = s.SURFACES[n].get('head', '')
    brow = 338 + (float(dip.split('translate(0 ')[1].split(')')[0]) if 'translate' in dip else 0)
    # 目のあいだに垂れる前髪は、顔として扱う（顔の凸包の内側で、眉より下）
    pts = np.argwhere(is_['face'])[:, ::-1].astype(np.int32)
    hull = cv2.fillConvexPoly(np.zeros((1536, 1024), np.uint8), cv2.convexHull(pts), 1).astype(bool)
    face = (close(is_['face'], 15) | hull & hair & (y >= brow)) & ~front & ~rose & ~is_['crown']
    hair &= ~face
    # バラで分けられて頭のてっぺんとつながらない髪の切れ端は、下の髪に入れる
    top = close(hair & (y < brow) | is_['crown'], 9) & ~face & ~rose
    _, lab, stat, _ = cv2.connectedComponentsWithStats(top.astype(np.uint8))
    head = lab == 1 + stat[1:, cv2.CC_STAT_AREA].argmax()
    return dict(Fan=front, Rose=rose, Face=face, Head=head, Hair=hair & (y >= brow) | top & ~head,
                Bust=close(is_['torso'], 9) & (y > 560) & (y < 735), Foot=is_['foot'],
                Skirt=close(is_['skirt'], 9) & (y > 1230))


def close(m, k):
    pad = cv2.copyMakeBorder(m.astype(np.uint8), k, k, k, k, cv2.BORDER_CONSTANT)
    el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(pad, cv2.MORPH_CLOSE, el)[k:-k, k:-k].astype(bool)


def polygons(m, how, eps=.9):
    """形を、シェルの座標の多角形にする。穴は、外周から細い切れ込みを入れてつなぐ。"""
    m = place(Image.fromarray((m * 255).astype(np.uint8)), how) > 127
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    K = 4  # 画素の中心ではなく境目を通るように、拡大してから輪郭を取る
    cs, tree = cv2.findContours(np.kron(m, np.ones((K, K), np.uint8)), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    if tree is None:
        return out
    slim = lambda z: [tuple(int(v) for v in p[0]) for p in np.round((cv2.approxPolyDP(z, eps * K, True) + .5) / K)]
    for i, z in enumerate(cs):
        if tree[0][i][3] >= 0 or cv2.contourArea(z) < 40 * K * K:
            continue
        ring = slim(z)
        j = tree[0][i][2]
        while j >= 0:
            if cv2.contourArea(cs[j]) >= 40 * K * K:
                hole = slim(cs[j])
                _, p, q = min(((x - u) ** 2 + (y - v) ** 2, p, q) for p, (x, y) in enumerate(ring) for q, (u, v) in enumerate(hole))
                ring = ring[:p + 1] + hole[q:] + hole[:q + 1] + ring[p:]
            j = tree[0][j][0]
        out.append(ring)
    return sorted(out, key=lambda r: min(r))


def collisions(pic, n):
    r = regions(pic, n)
    lines = []
    for name in COLLISION_ORDER:
        if name in r:
            for ring in polygons(r[name], ANTHONY if n in s.ANTHONY else CLAUDIA):
                lines.append(f'collisionex{len(lines)},{name},polygon,' + ','.join(f'{x},{y}' for x, y in ring))
    return lines


# ---------------------------------------------------------------- surfaces.txt
def blink(half, shut):
    return ['animation0.interval,sometimes'] + [f'animation0.pattern{i},overlay,{p},{t},0,0' for i, (p, t) in enumerate(((half, 0), (shut, 30), (half, 50), (-1, 80)))]


BOW = ['animation100.interval,runonce', 'animation100.option,exclusive'] + [
    f'animation100.pattern{i},base,{p},{t},0,0' for i, (p, t) in enumerate(((1010, 100), (1011, 150), (1010, 1200), (-1, 150)))]
# 表情だけの差分: 番号 → (0 番に順に重ねるパーツ, アニメーション)
LAYERS = {
    1: (['claudia_eyes_1'], []), 3: (['claudia_eyes_3'], []), 6: (['surface1000'], []),
    7: (['claudia_eyes_7'], blink(1701, 1700)), 9: (['claudia_eyes_7', 'surface1910'], blink(1901, 1900)),
    25: (['claudia_eyes_25'], []), 26: (['claudia_eyes_26'], []), 28: ([], blink(1001, 1000) + [''] + BOW),
}


def main():
    os.makedirs(OUT, exist_ok=True)
    whole = (0, 2, 4, 5, 8, 27, 29, 1010, 1011, 10, 19)
    im = {n: load(n) for n in (*s.SURFACES, *s.ANTHONY)}
    for n in whole:
        save(im[n], f'surface{n}')
    parts = {'claudia_eyes_1': (0, 1), 'claudia_eyes_3': (0, 3), 'claudia_eyes_7': (0, 7), 'claudia_eyes_25': (0, 25), 'claudia_eyes_26': (0, 26),
             'surface1000': (0, 1000), 'surface1001': (0, 1001), 'surface1700': (7, 1700), 'surface1701': (7, 1701),
             'surface1900': (9, 1900), 'surface1901': (9, 1901), 'surface1910': (7, 9), 'anthony_eyes11': (10, 11)}
    cut = {name: part(im[b], im[n], *[(125, 265, 210, 330)] * (b == 10)) for name, (b, n) in parts.items()}
    for name, p in cut.items():
        save(p, name)
        print(name, p.shape[1::-1], int((p[..., 3] > 0).sum()), 'px')
    assert (im[6] == im[1000]).all()

    import tempfile
    posed = (0, 2, 4, 5, 8, 27, 10)
    with tempfile.TemporaryDirectory() as tmp:
        pics = dyed_pictures(posed, tmp)
    hits = {n: collisions(pics[n], n) for n in posed}
    blocks = []
    for n in (*range(10), 25, 26, 27, 28, 29, 10, 11, 19):
        els, anim, at = [], [], n
        if n in LAYERS:
            layers, anim = LAYERS[n]
            els, at = ['surface0'] + layers, 0
        elif n == 0:
            anim = blink(1001, 1000)
        elif n == 11:
            els, at = ['surface10', 'anthony_eyes11'], 10
        elif n in (29, 19):
            els = [f'surface{n}']
        groups = [[f'element{i},{"overlay" if i else "base"},{e}.png,0,0' for i, e in enumerate(els)], hits.get(at, []), anim]
        blocks.append(f'surface{n}\n{{\n' + '\n\n'.join('\n'.join(g) for g in groups if g) + '\n}\n')
        print(n, '当たり判定', len(groups[1]), '頂点', sum(x.count(',') // 2 - 1 for x in groups[1]))
    head = ('charset,UTF-8\n\n// work/surfaces_svg/build_shell.py が書き出すファイル。手で直さないこと\n'
            '// 当たり判定は、立ち絵の部品の見えている形を多角形にしたもの\n\ndescript\n{\nversion,1\n}\n\n')
    with open(os.path.join(OUT, 'surfaces.txt'), 'w', encoding='utf-8', newline='\n') as fp:
        fp.write(head + '\n'.join(blocks))

    if '--hits' in sys.argv:
        hue = dict(Fan='#1DB954', Rose='#FF7A00', Tray='#1DB954', Face='#FF4FA3', Head='#8A5BFF', Hair='#2F7BFF', Bust='#00C2D1', Foot='#E53935', Body='#7CB342', Skirt='#FFB300')
        from PIL import ImageDraw
        o = Image.new('RGBA', (W * 2 * len(posed), H * 2), '#dde4ea')
        for i, n in enumerate(posed):
            big = Image.fromarray(im[n], 'RGBA').resize((W * 2, H * 2), Image.LANCZOS)
            o.alpha_composite(big, (i * W * 2, 0))
            lay = Image.new('RGBA', big.size)
            d = ImageDraw.Draw(lay)
            for line in hits[n][::-1]:
                _, name, _, *v = line.split(',')
                pts = [(2 * int(x), 2 * int(y)) for x, y in zip(v[::2], v[1::2])]
                d.polygon(pts, fill=hue[name] + '80')
                d.line(pts + pts[:1], fill=hue[name], width=1)
            o.alpha_composite(lay, (i * W * 2, 0))
        o.convert('RGB').save(os.path.join(SRC, 'hits.png'))


if __name__ == '__main__':
    main()
