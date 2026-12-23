"""ちびシェルの画像を、座標から描いて作る（Python に numpy、opencv-python、Pillow、playwright と、Chrome が要る）。

python work/surfaces_small_svg/build.py            surfaces/（SVG と大きい PNG）と preview/（シェルと同じ画像）を作る
python work/surfaces_small_svg/build.py 0 5 10     指定した番号だけを surfaces/ に描き、見本を作り直す
python work/surfaces_small_svg/build.py --install  preview/ と同じ画像と surfaces.txt を shell/small/ に書く
                                                   当たり判定の塗り分け図 hits.png も作る

縮め方と置き方は画像生成の版と同じ。クローディアは 148/1024 で 192x208 の足元 y=204、アンソニーは 104/1024 で 112x128 の足元 y=124。
表情のパーツは、どれも同じ矩形で切り出し、重ねる位置を 1 つにそろえる。
当たり判定は、work/surfaces_svg/build_shell.py と同じく、部品ごとに 1 色で塗った絵を描かせて、見えている形を多角形にする
（どの部品がどの判定かは、chibi.py と chibi_anthony.py の area と、下の regions）。
surfaces.txt はこのスクリプトが書く。手で直さないこと（descript.txt と surfacetable.txt は手で書く）。
"""
import os
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import chibi  # noqa: E402
import chibi_anthony  # noqa: E402
import build_shell as bs  # noqa: E402  chibi が work/surfaces_svg をパスに入れる

BIG = os.path.join(HERE, 'surfaces')
PREVIEW = os.path.join(HERE, 'preview')
SHELL = os.path.join(HERE, '..', '..', 'shell', 'small')
CL = (148, (192, 208), (21, -4))  # 縮小後の幅、キャンバス、貼る位置
AN = (104, (112, 128), (4, -15))
FULL = {0: 0, 2: 2, 4: 4, 5: 5, 7: 7, 8: 8, 27: 27, 29: 29, 1010: 1010, 1011: 1011}
PARTS = {1: 'claudia_eyes_1', 3: 'claudia_eyes_3', 9: 'claudia_eyes_9', 25: 'claudia_eyes_25', 26: 'claudia_eyes_26', 1000: 'surface1000', 1001: 'surface1001'}
ON7 = {1700: 'surface1700', 1701: 'surface1701'}


def cell(n):
    """描いた絵を縮めて、シェルのキャンバスに置く。アルファは 15 以下を透明、240 以上を不透明にする。"""
    width, (w, h), (ox, oy) = AN if n in chibi_anthony.FACES else CL
    f = np.asarray(Image.open(os.path.join(BIG, f'surface{n:02}.png')).convert('RGBA'), np.float32) / 255
    f = np.dstack([f[..., :3] * f[..., 3:], f[..., 3:]])
    size = (width, width * 3 // 2)
    r = np.dstack([np.asarray(Image.fromarray(f[..., i]).resize(size, Image.Resampling.LANCZOS)) for i in range(4)]).clip(0, 1)
    a = r[..., 3:]
    r = np.round(np.dstack([np.where(a > 0, r[..., :3] / np.maximum(a, 1e-6), 0).clip(0, 1), a]) * 255).astype(np.uint8)
    r[r[..., 3] < 16] = 0
    r[r[..., 3] >= 240, 3] = 255
    im = Image.new('RGBA', (w, h))
    im.paste(Image.fromarray(r), (ox, oy))
    lost = int((r[..., 3] > 0).sum() - (np.asarray(im)[..., 3] > 0).sum())
    if lost:
        print(f'surface{n}: {lost} px fall outside the canvas')
    return im


def box(pairs):
    """差のある範囲。周りに 1px の余裕を付ける。"""
    m = np.any([np.any(np.asarray(a) != np.asarray(b), -1) for a, b in pairs], 0)
    ys, xs = np.nonzero(m)
    return int(xs.min()) - 1, int(ys.min()) - 1, int(xs.max()) + 2, int(ys.max()) + 2


def cut(base, im, r, name, d):
    """im から矩形を切り出す。矩形の隅が体の外に掛かるときは、そこを透明にする。"""
    p, b = np.array(im.crop(r)), np.asarray(base.crop(r))
    out = p[..., 3] < 255
    if (p[out] != b[out]).any():
        raise SystemExit(f'{name}: the part changes the outline of the figure')
    p[out] = 0
    Image.fromarray(p).save(os.path.join(d, name + '.png'))


def make(d):
    """画像を書き、(画像, クローディアのパーツの位置, アンソニーのパーツの位置) を返す。"""
    os.makedirs(d, exist_ok=True)
    ims = {n: cell(n) for n in (*chibi.SURFACES, *chibi_anthony.FACES)}
    for n in (*FULL, 10, 19):
        ims[n].save(os.path.join(d, f'surface{n}.png'))
    r = box([(ims[0], ims[n]) for n in PARTS] + [(ims[7], ims[n]) for n in ON7])
    for n, name in {**PARTS, **ON7}.items():
        cut(ims[7 if n in ON7 else 0], ims[n], r, name, d)
    q = box([(ims[10], ims[n]) for n in (11, 12)])
    for n in (11, 12):
        cut(ims[10], ims[n], q, f'anthony_eyes{n}', d)
    print(d, 'parts at', r[:2], q[:2])
    return ims, r[:2], q[:2]


# ---------------------------------------------------------------- 当たり判定
POSED = (0, 2, 4, 5, 8, 27, 10)  # 判定を付ける姿。ほかの表情は 0 と同じ。ドラッグ中（29、19）とお辞儀のコマには付けない
SKIRT_TOP = 1200  # ここから下の裾だけを Skirt にする。上を空けておくのは、判定の無い所のダブルクリックでメニューを開くため


def regions(n):
    """塗り分け図を描いた surface の、判定の名前 → 1024x1536 での形。"""
    pic = np.asarray(Image.open(os.path.join(tempfile.gettempdir(), f'chibi_hit_{n}.png')).convert('RGBA'))
    is_ = {k: (pic == [*bytes.fromhex(v[1:]), 255]).all(-1) for k, v in bs.INK.items()}
    y = np.arange(1536)[:, None]
    close = bs.close
    if n in chibi_anthony.FACES:
        brow = 415  # 眉のすぐ上。ここから上とつのが Head、下が Face
        head = close(is_['head'], 121)  # 目鼻は塗り分けの外なので、穴として埋める
        return dict(Tray=close(is_['tray'], 9), Head=is_['horn'] | head & (y < brow), Face=head & (y >= brow), Foot=is_['foot'], Body=close(is_['body'], 9))
    k = chibi.POSE.get(n, {})
    rose = close(is_['rose'], 9)
    hair = close(is_['hair'], 11) & ~rose & ~is_['torso'] & ~is_['crown'] & ~is_['fan']
    brow = 385 + k.get('dip', 0) + (float(k['head'].split('translate(')[1].split(')')[0].split()[1]) if 'head' in k else 0)
    # 目のあいだに垂れる前髪は、顔として扱う（顔の凸包の内側で、眉より下）
    pts = np.argwhere(is_['face'])[:, ::-1].astype(np.int32)
    hull = cv2.fillConvexPoly(np.zeros((1536, 1024), np.uint8), cv2.convexHull(pts), 1).astype(bool)
    face = (close(is_['face'], 15) | hull & hair & (y < 640)) & (y >= brow) & ~rose & ~is_['crown'] & ~is_['fan']
    hair = (hair | is_['face']) & ~face
    top = close(hair & (y < brow) | is_['crown'], 9) & ~face & ~rose
    return dict(Fan=close(is_['fan'], 9), Rose=rose, Face=face, Head=top, Hair=hair & (y >= brow),
                Bust=close(is_['torso'], 9) & (y > 690) & (y < 830), Foot=is_['foot'], Skirt=close(is_['skirt'], 9) & (y > SKIRT_TOP))


def collisions():
    """番号 → [(判定の名前, 多角形)]。上にあるものほど手前。"""
    done = []
    chibi.dyeing[0] = True
    for n in POSED:
        done.append(os.path.join(tempfile.gettempdir(), f'chibi_hit_{n}.svg'))
        chibi.write(done[-1], lambda: (chibi_anthony if n in chibi_anthony.FACES else chibi).draw(n), map(bs.flat, bs.INK))
    chibi.dyeing[0] = False
    chibi.c.render(done)
    hits = {}
    for n in POSED:
        width, (w, h), at = AN if n in chibi_anthony.FACES else CL
        hits[n] = []
        shapes = regions(n)
        for name in bs.COLLISION_ORDER:
            if name in shapes:
                m = Image.new('L', (w, h))
                m.paste(Image.fromarray((shapes[name] * 255).astype(np.uint8)).resize((width, width * 3 // 2), Image.Resampling.BOX), at)
                hits[n] += [(name, ring) for ring in bs.trace(np.asarray(m) > 127, .7, 16)]
    for f in done:
        os.remove(f)
        os.remove(f[:-3] + 'png')
    return hits


def surfaces_txt(eyes, anthony, hits):
    def blink(half, shut):
        return ['animation0.interval,sometimes'] + [f'animation0.pattern{i},overlay,{p},{t},{x},{y}' for i, (p, t, (x, y)) in enumerate(((half, 0, eyes), (shut, 30, eyes), (half, 50, eyes), (-1, 80, (0, 0))))]
    bow = ['animation100.interval,runonce', 'animation100.option,exclusive'] + [f'animation100.pattern{i},base,{p},{t},0,0' for i, (p, t) in enumerate(((1010, 100), (1011, 150), (1010, 1200), (-1, 150)))]
    anim = {0: [blink(1001, 1000)], 7: [blink(1701, 1700)], 28: [blink(1001, 1000), bow]}
    out = ['charset,UTF-8\n\n// work/surfaces_small_svg/build.py が作る。手で直さないこと\n\ndescript\n{\nversion,1\n}\n']
    for n in (*range(10), 25, 26, 27, 28, 29, 10, 11, 12, 19):
        at = 10 if n in (11, 12) else n if n in FULL or n in (10, 19) else 0
        els = [f'element0,base,surface{at}.png,0,0']
        name = {**PARTS, 6: 'surface1000', 11: 'anthony_eyes11', 12: 'anthony_eyes12'}.get(n)
        if name:
            x, y = anthony if n in (11, 12) else eyes
            els.append(f'element1,overlay,{name}.png,{x},{y}')
        h = hits.get(0 if at == 7 else at, [])
        groups = [els, [f'collisionex{i},{k},polygon,' + ','.join(f'{x},{y}' for x, y in ring) for i, (k, ring) in enumerate(h)]] + anim.get(n, [])
        out.append(f'surface{n}\n{{\n' + '\n\n'.join('\n'.join(g) for g in groups if g) + '\n}\n')
    return '\n'.join(out)


def hit_sheet(ims, hits, zoom=4):
    """当たり判定の塗り分け図。"""
    o = Image.new('RGB', (192 * zoom * 4, 208 * zoom * 2), '#fff')
    ink = dict(Fan='#00a040', Rose='#00d0b0', Tray='#00a040', Face='#ff40c0', Head='#ff8000', Hair='#4060ff', Bust='#00c0e0', Foot='#e00000', Body='#80c000', Skirt='#d0b000')
    for i, (n, h) in enumerate(hits.items()):
        im = ims[n].resize((ims[n].width * zoom, ims[n].height * zoom), Image.Resampling.NEAREST)
        d = Image.new('RGBA', im.size)
        p = ImageDraw.Draw(d)
        for name, ring in h[::-1]:
            p.polygon([(x * zoom, y * zoom) for x, y in ring], fill=ink[name] + '90', outline=ink[name])
        t = Image.new('RGBA', im.size, '#fff')
        t.alpha_composite(im)
        t.alpha_composite(d)
        o.paste(t.convert('RGB'), (i % 4 * 192 * zoom, i // 4 * 208 * zoom))
        ImageDraw.Draw(o).text((i % 4 * 192 * zoom + 4, i // 4 * 208 * zoom + 2), str(n), fill='#c00')
    o.save(os.path.join(HERE, 'hits.png'))


def sheet(ims, path, bg='#ffffff', zoom=2, cols=8):
    o = Image.new('RGB', (cols * 192 * zoom, -(-len(ims) // cols) * 208 * zoom), bg)
    d = ImageDraw.Draw(o)
    for i, (n, im) in enumerate(ims.items()):
        x, y = i % cols * 192 * zoom, i // cols * 208 * zoom
        t = Image.new('RGBA', im.size, bg)
        t.alpha_composite(im)
        o.paste(t.convert('RGB').resize((im.width * zoom, im.height * zoom), Image.Resampling.NEAREST), (x, y))
        d.text((x + 4, y + 2), str(n), fill='#c00')
    o.save(path)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if a != '--install']
    os.makedirs(BIG, exist_ok=True)
    done = []
    for n in map(int, args or (*chibi.SURFACES, *chibi_anthony.FACES)):
        p = os.path.join(BIG, f'surface{n:02}.svg')
        chibi.write(p, lambda: (chibi_anthony if n in chibi_anthony.FACES else chibi).draw(n))
        done.append(p)
    chibi.c.render(done)
    ims, eyes, anthony = make(PREVIEW)
    hits = collisions()
    for n, h in hits.items():
        print(n, *(f'{k}({len(r)})' for k, r in h))
    hit_sheet(ims, hits)
    txt = surfaces_txt(eyes, anthony, hits)
    sheet(ims, os.path.join(HERE, 'review.png'))
    sheet(ims, os.path.join(HERE, 'review_dark.png'), '#30343c')
    if '--install' in sys.argv:
        make(SHELL)
        with open(os.path.join(SHELL, 'surfaces.txt'), 'w', encoding='utf-8', newline='\n') as fp:
            fp.write(txt)
