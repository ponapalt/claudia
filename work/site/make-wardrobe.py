"""紹介ページ（site/index.html）の「衣装部屋」の画像を、shell/master/ の着せ替えのパーツを重ねて作る。

python work/site/make-wardrobe.py

- site/img/w-<名前>.png: 二人の組み合わせ。どれも同じ大きさで、足元をそろえてある
- site/img/small.png: ちびシェル（shell/small/）の二人。等倍
- site/img/x<番号>.png: 見てのお楽しみの品。着せ替えたパーツの所に、モザイクをかけてから書き出す
  （CSS で隠すだけだと、もとの画像を開けば見えてしまう。ファイル名にも中身を書かない）
大きさが変わったら、index.html の width と height も合わせる。
"""
import os

import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
SHELL = os.path.join(ROOT, 'shell', 'master')
OUT = os.path.join(ROOT, 'site', 'img')
W, H = 333, 500
BLOCK = 10  # モザイクの 1 マス
EYES = {1: 'claudia_eyes_1', 3: 'claudia_eyes_3', 6: 'surface1000', 7: 'claudia_eyes_7', 25: 'claudia_eyes_25', 26: 'claudia_eyes_26'}


def stack(names):
    im = Image.new('RGBA', (W, H))
    for n in names:
        p = Image.open(os.path.join(SHELL, n + '.png')).convert('RGBA')
        im.alpha_composite(p.crop((0, 0, W, H)))
    return im


BACKS = {'hat_wimple': 'hat_wimple_back', 'military': 'military_back'}  # 髪と体の後ろへ回る部分


def claudia(n, outfit='dress', hat='tiara', fan='western', rose=True, glasses=False):
    """n はサーフェス番号。表情だけの番号は、0 番に表情のパーツを重ねる。"""
    k = 0 if n in EYES else n
    names = [f'{BACKS[p]}_{k}' for p in (outfit, hat) if p in BACKS] + [f'surface{k}'] + ([EYES[n]] if n in EYES else []) + [f'{outfit}_{k}', f'{outfit}_front_{k}']
    names += ([f'{hat}_{k}'] if hat else []) + ([f'rose_{k}'] if rose else []) + ([f'glasses_{k}'] if glasses else [])
    return stack(names + [f'fan_{fan}_{k}', f'{outfit}_hand_{k}'])


def anthony(n=10, suit='tailcoat', tray='tea', monocle=False):
    return stack(['surface10'] + ([f'anthony_eyes{n}'] if n in (11, 12) else []) + [f'butler_{suit}_10'] + (['monocle_10'] if monocle else []) + [f'tray_{tray}_10'])


def save(im, name):
    im.save(os.path.join(OUT, name + '.png'), optimize=True)
    print(name, im.size)


def pair(name, lady, butler):
    im = Image.new('RGBA', (490, H))
    im.alpha_composite(butler, (490 - W + 26, 0))
    im.alpha_composite(lady, (0, 0))
    save(im.crop((14, 10, 454, H)), 'w-' + name)


def mosaic(im, part, box, keep=None):
    """box を切り抜き、part（隠すパーツ）が掛かるマスを塗りつぶす。keep（残す四角。シェルの座標）の中はそのまま。"""
    x, y, w = box
    a = np.array(im.crop((x, y, x + w, y + w))).astype(float)
    hide = np.array(stack([part]).crop((x, y, x + w, y + w)))[..., 3] > 0
    for j in range(0, w, BLOCK):
        for i in range(0, w, BLOCK):
            s = np.s_[j:j + BLOCK, i:i + BLOCK]
            if not hide[s].any():
                continue
            if keep and keep[0] <= x + i and x + i + BLOCK <= keep[2] and keep[1] <= y + j and y + j + BLOCK <= keep[3]:
                continue
            al = a[s][..., 3:]
            rgb = (a[s][..., :3] * al).sum((0, 1)) / max(al.sum(), 1)
            a[s] = [*rgb, al.mean()]
    return Image.fromarray(a.round().astype(np.uint8), 'RGBA')


pair('dress', claudia(0), anthony(suit='lab'))
pair('gerbera', claudia(25, 'gerbera'), anthony(suit='white', tray='cake'))
pair('furisode', claudia(1, 'furisode', None, 'sensu'), anthony(suit='haori', tray='kagamimochi'))
pair('maid', claudia(26, 'maid', 'hat_brim'), anthony())
pair('witch', claudia(26, 'witch', 'hat_witch'), anthony(suit='ghost', tray='pumpkin'))
pair('santa', claudia(5, 'santa', 'hat'), anthony(suit='reindeer', tray='cake'))
pair('juni', claudia(0, 'juni', fan='sensu'), anthony(suit='hina'))
pair('saint', claudia(6, 'saint', 'hat_wimple'), anthony(suit='monk', tray='cake'))
pair('military', claudia(26, 'military', 'hat_peaked'), anthony(suit='battle'))

# ちびシェル。高笑い、にっこり、アンソニー。足元（クローディアは y=204、アンソニーは y=124）をそろえる
small = Image.new('RGBA', (496, 208))
for names, at in (((('surface5', (0, 0)),), (0, 0)), ((('surface0', (0, 0)), ('claudia_eyes_25', (70, 41))), (192, 0)), ((('surface10', (0, 0)),), (384, 80))):
    for n, (dx, dy) in names:
        small.alpha_composite(Image.open(os.path.join(ROOT, 'shell', 'small', n + '.png')).convert('RGBA'), (at[0] + dx, at[1] + dy))
save(small, 'small')

FACE = (110, 270, 230, 310)  # アンソニーの顔。何を着ても変わらないので、隠さない
BODY = (62, 200, 210)
secrets = [
    (anthony(suit='swan'), 'butler_swan_10', BODY, FACE),
    (claudia(8, fan='harisen'), 'fan_harisen_8', (80, 45, 180), None),
    (anthony(suit='gown'), 'butler_gown_10', BODY, FACE),
    (claudia(5, fan='pizza'), 'fan_pizza_5', (95, 45, 180), None),
    (anthony(11, tray='rocket'), 'tray_rocket_10', BODY, FACE),
    (claudia(2, fan='hotate'), 'fan_hotate_2', (95, 45, 180), None),
    (anthony(tray='spamon'), 'tray_spamon_10', BODY, FACE),
]
for n, (im, part, box, keep) in enumerate(secrets, 1):
    save(mosaic(im, part, box, keep), f'x{n}')
# 料理の失敗作は、シェルの絵にはじめからモザイクが付いているので、手を加えない
x, y, w = BODY
save(anthony(11, tray='object_x').crop((x, y, x + w, y + w)), 'x8')
