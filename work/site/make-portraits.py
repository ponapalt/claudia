"""紹介ページ（site/index.html）の立ち絵と顔の画像を、work/surfaces_svg/ の絵から作る。

python work/site/make-portraits.py

- site/img/s0、s5、s10.png: 全身（シェルと同じ大きさで、余白を切り落とす）
- site/img/f<番号>.png: 顔のまわり。クローディアは 140px、アンソニーは 120px 四方
大きさが変わったら、index.html の width と height も合わせる。
"""
import os
import sys

from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'work', 'surfaces_svg'))
import build_shell as b  # noqa: E402

OUT = os.path.join(ROOT, 'site', 'img')
FACE, BUTLER = (97, 47), (110, 222)  # 切り抜く左上（シェルの座標）


def save(im, name):
    im.save(os.path.join(OUT, name + '.png'), optimize=True)
    print(name, im.size)


for n in (0, 5, 10):
    im = Image.fromarray(b.load(n), 'RGBA')
    save(im.crop(im.getchannel('A').getbbox()), f's{n}')
for n in (*range(10), 25, 26, 27, 10, 11):
    (x, y), w = (BUTLER, 120) if n in b.s.ANTHONY else (FACE, 140)
    save(Image.fromarray(b.load(n), 'RGBA').crop((x, y, x + w, y + w)), f'f{n}')
# お辞儀だけは、つまんだ裾が見えるように上半身を縮めて入れる
bow = Image.open(os.path.join(b.SRC, 'surface1011.png')).convert('RGBA')
save(bow.resize((140, 140), Image.LANCZOS, box=(100, 120, 940, 960)), 'f28')
