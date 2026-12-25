"""紹介ページ（site/index.html）の立ち絵と顔の画像を、work/surfaces_svg/ の絵から作る。

python work/site/make-portraits.py

- site/img/s0.png: 全身（シェルと同じ大きさで、余白を切り落とす）
- site/img/f<番号>.png: 顔のまわり。表情が見えるように、もとの大きい絵から寄って切り抜く。
  クローディアは 140px、アンソニーは 120px 四方
大きさが変わったら、index.html と wardrobe/index.html の width と height も合わせる。
"""
import os
import sys

import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'work', 'surfaces_svg'))
import build_shell as b  # noqa: E402

OUT = os.path.join(ROOT, 'site', 'img')
# 顔を切り抜く左上と幅（シェルの座標）、書き出す大きさ。小さく出しても表情が読めるように寄る。
# アンソニーは、これより寄ると頭の丸みが切れる
FACE, BUTLER = (123, 96, 77, 140), (126, 246, 82, 120)


def save(im, name):
    im.save(os.path.join(OUT, name + '.png'), optimize=True)
    print(name, im.size)


for n in (0,):
    im = Image.fromarray(b.load(n), 'RGBA')
    save(im.crop(im.getchannel('A').getbbox()), f's{n}')
for n in (*range(10), 25, 26, 27, 10, 11, 12):
    (x, y, w, size), (k, ox, oy) = (BUTLER, b.ANTHONY) if n in b.s.ANTHONY else (FACE, b.CLAUDIA)
    x, y, w = (x - ox) / k, (y - oy) / k, w / k  # もとの絵の座標
    im = Image.open(os.path.join(b.SRC, f'surface{n:02}.png')).convert('RGBA')
    im = im.resize((size, size), Image.LANCZOS, box=(x, y, x + w, y + w))
    save(Image.fromarray(b.tidy(np.array(im)), 'RGBA'), f'f{n}')
# お辞儀だけは、つまんだ裾が見えるように上半身を縮めて入れる
bow = Image.open(os.path.join(b.SRC, 'surface1011.png')).convert('RGBA')
save(bow.resize((140, 140), Image.LANCZOS, box=(100, 120, 940, 960)), 'f28')
