"""紹介ページ（site/atelier/）の三面図と寄り絵を、work/surfaces_svg/turnaround/ の絵から作る。

python work/site/make-sheets.py    先に work/surfaces_svg/turnaround.py で三面図を描いておく

- site/img/m-<名前>.webp: 三面を並べた図
- site/img/m-<名前>-<所>.png: 寄り絵。羊皮紙の地に載せた正方形
大きさが変わったら、atelier/index.html の width と height も合わせる。
"""
import os

from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SRC = os.path.join(ROOT, 'work', 'surfaces_svg', 'turnaround')
OUT = os.path.join(ROOT, 'site', 'img')
WIDTH, SIZE = 1800, 300
# 名前: (上端, 下端)。余白を切り落とす
SHEETS = {'claudia': (16, 1532), 'anthony': (16, 1410)}
# 名前: (面, 左, 上, 一辺)
DETAILS = {
    'claudia-hair': ('claudia_back', 230, 380, 540),
    'claudia-bow': ('claudia_back', 310, 660, 390),
    'claudia-rose': ('claudia_back', 280, 190, 220),
    'claudia-face': ('claudia_side', 330, 90, 440),
    'anthony-fins': ('anthony_side', 440, 140, 420),
    'anthony-back': ('anthony_back', 270, 140, 480),
    'anthony-tray': ('anthony_side', 20, 620, 330),
    'anthony-tails': ('anthony_back', 130, 800, 520),
}

for name, (top, bottom) in SHEETS.items():
    im = Image.open(os.path.join(SRC, name + '_turnaround.png')).convert('RGB')
    im = im.crop((0, top, im.width, bottom))
    im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, f'm-{name}.webp'), quality=90, method=6)
    print('m-' + name, im.size)
for name, (view, x, y, w) in DETAILS.items():
    im = Image.open(os.path.join(SRC, view + '.png')).convert('RGBA').crop((x, y, x + w, y + w))
    paper = Image.new('RGBA', im.size, '#FAF5EA')
    paper.alpha_composite(im)
    paper.convert('RGB').resize((SIZE, SIZE), Image.LANCZOS).save(os.path.join(OUT, f'm-{name}.png'), optimize=True)
    print('m-' + name, (SIZE, SIZE))
