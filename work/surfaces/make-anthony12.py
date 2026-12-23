"""Classic（shell/master_old/）のアンソニーの 12 番（半目）の目のパーツを作る。

python work/surfaces/make-anthony12.py

画像生成は使わず、work/surfaces_svg/anthony.py の half_eyes（Premiere の 12 番と同じ目）を、10 番の目の上に描き足す。
原画の位置と縮尺は Premiere と同じなので、そのまま重なる。パーツの範囲は anthony_eyes11.png と同じ。
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'surfaces_svg'))
import anthony  # noqa: E402
import build_shell as bs  # noqa: E402
import claudia as c  # noqa: E402
import pen  # noqa: E402
from PIL import Image  # noqa: E402

SHELL = os.path.join(HERE, '..', '..', 'shell', 'master_old')
BOX = (130, 270, 201, 312)

with tempfile.TemporaryDirectory() as tmp:
    f = os.path.join(tmp, 'eyes.svg')
    c.start()
    anthony.half_eyes()
    with open(f, 'w', encoding='utf-8', newline='\n') as fp:
        fp.write(pen.svg())
    c.render([f])
    eyes = Image.fromarray(bs.place(Image.open(f[:-3] + 'png').convert('RGBA'), bs.ANTHONY))
face = Image.open(os.path.join(SHELL, 'surface10.png')).convert('RGBA')
face.alpha_composite(eyes)
face.crop(BOX).save(os.path.join(SHELL, 'anthony_eyes12.png'))
