"""紹介ページ（site/index.html）の「衣装部屋」の画像を、shell/master/ の着せ替えのパーツを重ねて作る。

python work/site/make-wardrobe.py

- site/img/w-<名前>.png: 二人の組み合わせ。どれも同じ大きさで、足元をそろえてある
- site/img/t-<名前>.webp: お盆の上の物が動く絵。コマと間は shell/master/surfaces.txt の動きに合わせてある。
  t-<名前>.png は止まった絵で、動きを減らす設定の人に見せる
- site/img/classic.png: 以前の肖像（shell/master_old/）。s0.png（make-portraits.py）と並べる
- site/img/g-<名前>.png: 小物を替えた上半身
- site/img/d-<名前>.png: 着替えた姿の顔。吹き出しの横に置く
- site/img/small.png: ちびシェル（shell/small/）の二人。等倍
- site/img/x<番号>.png: 見てのお楽しみの品。着せ替えたパーツの所に、モザイクをかけてから書き出す
  （CSS で隠すだけだと、もとの画像を開けば見えてしまう。ファイル名にも中身を書かない）
大きさが変わったら、index.html と wardrobe/index.html の width と height も合わせる。
"""
import os
import re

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

def crop(name, im, x, y, w):
    save(im.crop((x, y, x + w, y + w)), name)


crop('g-glasses', claudia(26, glasses=True), 76, 20, 215)
crop('g-cat', claudia(7, 'maid', 'hat_cat'), 76, 20, 215)
crop('g-straw', claudia(25, 'gerbera', 'hat_straw'), 76, 20, 215)
crop('g-paddle', claudia(0, 'furisode', None, 'paddle'), 76, 20, 215)
crop('d-saint', claudia(6, 'saint', 'hat_wimple'), 96, 58, 130)
crop('d-military', claudia(26, 'military', 'hat_peaked'), 96, 52, 130)
crop('d-monk', anthony(suit='monk'), 104, 222, 126)
crop('d-battle', anthony(suit='battle'), 104, 222, 126)

# お盆の動き。(コマ, ミリ秒) の列。コマが None なら、重ねない
TRAYS = {
    'tea': [(None, 1600)] + [(k, 190) for k in range(7)],
    'bonfire': [(k, 130) for k in range(4)],
    'snowman': [(None, 900)] + [(k, 260) for k in range(5)],
    'wheel': [(k, 200) for k in range(24)],
}
with open(os.path.join(SHELL, 'surfaces.txt'), encoding='utf-8') as fp:
    CLIPS = re.findall(r'element0,base,tray_(\w+)_move[.]png,([0-9]+),([0-9]+),--clipping,([0-9]+),([0-9]+),([0-9]+),([0-9]+)', fp.read())


def frame(name, k):
    """お盆の k 番目のコマ。1 枚にまとめた絵から、surfaces.txt の切り抜きの四角で取り出す。"""
    x, y, *box = map(int, [c[1:] for c in CLIPS if c[0] == name][k])
    im = Image.new('RGBA', (W, H))
    im.paste(Image.open(os.path.join(SHELL, f'tray_{name}_move.png')).convert('RGBA').crop(box), (x, y))
    return im


for name, play in TRAYS.items():
    still = anthony(tray=name)
    box = (62, 192, 272, H)
    ims = []
    for k, _ in play:
        im = still.copy()
        if k is not None:
            im.alpha_composite(frame(name, k))
        ims.append(im.crop(box))
    save(ims[0], 't-' + name)
    ims[0].save(os.path.join(OUT, f't-{name}.webp'), save_all=True, append_images=ims[1:], duration=[ms for _, ms in play], loop=0, lossless=True, method=6)

old = Image.open(os.path.join(ROOT, 'shell', 'master_old', 'surface0.png')).convert('RGBA')
save(old.crop(old.getchannel('A').getbbox()), 'classic')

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
