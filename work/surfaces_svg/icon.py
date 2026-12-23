"""アイコンとメニューに使う、目を点にした簡略な絵を描く。

python icon.py    work/ の icon_c_full.png、icon_a_full.png（全身。1024x1536）と、icon_c.png、icon_a.png（顔のまわりの正方形）、
                  icon_a_bust.png（アイコン用に、トレイと左腕を外したアンソニー）を作る

体と服は立ち絵と同じ部品で描き、顔だけを、16px に縮めても読めるように簡略にする。
作ったあと、work/icon/make-icon.ps1 と work/menu/make-menu.ps1 を実行する。
"""
import os
import tempfile

from PIL import Image

import pen
import claudia as c
import anthony as a

WORK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DOT = '#3A3033'
CROPS = {'icon_c_full': ('icon_c', 500, 335, 480), 'icon_a_bust': ('icon_a', 490, 480, 600)}  # 顔のまわりの正方形: 名前、中心 x、中心 y、一辺


def dot(x, y, w, h):
    pen.emit(f'<rect x="{x - w / 2}" y="{y - h / 2}" width="{w}" height="{h}" rx="{w / 2}" fill="{DOT}"/>')


def cheek(x, y, rx, ry, col):
    pen.emit(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{col}"/>')


def claudia():
    none = lambda *p, **k: None
    ink = c.ink
    c.eye = lambda x, y, *p: (dot(x + (-7 if x > c.FACE_CX else 7), y + 4, 26, 62), cheek(x + (8 if x > c.FACE_CX else -8), y + 48, 17, 9, '#FFC4B4'))
    c.upper_lash = c.mouth = none
    c.ink = lambda p, col, *q, **k: None if col == '#D58A74' or (q and q[0] == 3.2 and col == '#8E5F38') else ink(p, col, *q, **k)  # 鼻と眉
    c.draw('dress', dict(blush=0))


def anthony(tray=True):
    if not tray:
        a.OUTFITS['tailcoat'][1].remove(a.arm_left)
    def face():
        for m in (-1, 1):
            dot(a_eye[0] + m * a_eye[2], a_eye[1], 33, 84)
            cheek(a_eye[0] + m * (a_eye[2] + 44), a_eye[1] + 48, 24, 11, '#C9B8F0')
    a_eye = (513, 486, 92)
    a.SURFACES['icon'] = (face, '', None)
    a.draw('icon', item='tea' if tray else None)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        files = []
        for key, f in (('icon_c_full', claudia), ('icon_a_full', anthony), ('icon_a_bust', lambda: anthony(False))):
            c.start()
            f()
            files.append(os.path.join(tmp, key + '.svg'))
            with open(files[-1], 'w', encoding='utf-8') as fp:
                fp.write(pen.svg())
        c.render(files)
        for s in files:
            key = os.path.basename(s)[:-4]
            im = Image.open(s[:-3] + 'png').convert('RGBA')
            im.save(os.path.join(WORK, key + '.png'), optimize=True)
            if key not in CROPS:
                continue
            name, x, y, w = CROPS[key]
            im.crop((x - w // 2, y - w // 2, x - w // 2 + w, y - w // 2 + w)).save(os.path.join(WORK, name + '.png'), optimize=True)
            print(key, im.getchannel('A').getbbox())
