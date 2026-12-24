"""surfaces/ の絵から、シェルの画像を 1 枚ずつと、surfaces.txt を、parts/ に作る。

python build_shell.py                  全部を作る（numpy、opencv-python、Pillow、playwright が要る）
python build_shell.py --hits           当たり判定の塗り分け図（surfaces/hits.png）も作る
python build_shell.py --only 名前...   その品の画像だけを描く（例: fan_sensu、dress、tray_crab、butler_haori）。--out で置き場を変えられる

シェル shell/master/ には書かない。種類ごとに 1 枚にまとめてシェルにするのは、独立した工程の pack.py。
--only は画像だけを直す。形が変わって当たり判定も変わるときや、品を足したときは、全部を作り直す。

- 画像: クローディアは 1024x1536 を 333x500 に縮小する。アンソニーは高さ 300 に縮小し、333x500 の下端中央に置く。
  表情だけの差分は、土台の絵と違う画素を GROW だけ広げた範囲で切り出したパーツにする（重ねると、元の絵と 1 画素も違わない）
- 着せ替え: 素体の上に、服と腕、服より手前の髪の先と腕、ティアラ、白薔薇、眼鏡、扇、扇を握る手の順に重ねる。
  握る手は衣装で違う（手袋か素手か、袖口）ので、衣装の addid（descript.txt）で一緒に出す。
  アンソニーは、素体の上に、執事服、お盆（トレイと上の物）の順に重ねる
- 当たり判定: 部品ごとに 1 色で塗った絵を SVG から描かせ、見えている形を多角形（collisionex の polygon）に起こす。
  手前の部品に隠れた所は、手前の判定になる。どの部品がどの判定かは TAGS と regions にある
- surfaces.txt はこのスクリプトが書く。手で直さないこと（descript.txt と surfacetable.txt は手で書く）
"""
import argparse
import glob
import os
import tempfile

import cv2
import numpy as np
from PIL import Image

import pen
import gerbera as g
import furisode as fu
import santa as sa
import witch as wi
import maid as md
import juni as jn
import saint as sn
import military as ml
import claudia as c
import surfaces as s
import anthony as a
import butler  # noqa: F401  anthony の OUTFITS に服を足す
import motion  # お盆の上の物の、動くコマ
import pack
import trays  # noqa: F401  anthony の TRAYS に、お盆の上の物を足す

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'surfaces')
OUT = pack.PARTS  # まとめる前の画像の置き場
WHOLE = (0, 2, 4, 5, 8, 27, 29, 1010, 1011)  # 着せ替えの画像を作る、クローディアの姿
W, H = 333, 500
CLAUDIA = (H / 1536, 0, 0)  # 倍率、置く位置
ANTHONY = (a.SHRINK, 66, 200)
FACE = (115, 90, 205, 165)  # 表情だけの差分で、絵が変わってよい範囲
GROW = 3  # 表情のパーツの切り抜きを、違う画素から広げる幅（px）。たまたま土台と同じ色の画素が穴にならず、切り抜きを目で確かめやすい
# 着せ替え。アニメーション ID、衣装のパーツのサーフェス番号（+ 姿の番号）、ファイル名の頭。メニューの名前は descript.txt に書く
OUTFITS = {'dress': (10, 10000), 'gerbera': (11, 20000), 'furisode': (12, 70000), 'santa': (13, 80000), 'witch': (14, 90000), 'maid': (15, 100000), 'juni': (16, 110000), 'saint': (17, 120000), 'military': (18, 130000)}
TIARA = (20, 30000)
HATS = {'santa': (21, 32000), 'witch': (22, 34000), 'brim': (23, 38000), 'mobcap': (24, 52000), 'cat': (1, 140000), 'dog': (2, 142000), 'straw': (3, 144000), 'wimple': (4, 146000), 'peaked': (5, 148000)}  # 帽子と耳。21〜24 のあとは、髪の白薔薇（25）の奥になるように、衣装より小さい ID を使う（SSP は選んだ着せ替えを ID で覚えるので、使った ID は変えない）
HAT_FILE = {'santa': 'hat', 'witch': 'hat_witch', 'brim': 'hat_brim', 'mobcap': 'hat_mobcap', 'cat': 'hat_cat', 'dog': 'hat_dog', 'straw': 'hat_straw', 'wimple': 'hat_wimple', 'peaked': 'hat_peaked'}  # ファイル名の頭
# 髪と体の後ろへ回る部分。帽子か衣装の名前 → (アニメーション ID, 番号, ファイル名の頭)。background のアニメーションにして、帽子や衣装の addid（descript.txt）で一緒に出す
BACKS = {'wimple': (50, 150000, 'hat_wimple_back'), 'military': (51, 160000, 'military_back')}
GLASSES = (26, 152000)  # 眼鏡
ROSE = (25, 36000)  # 髪の白薔薇。ティアラと帽子の手前、扇の奥に重ねる
CHIN = 466  # 1024x1536 での、表情のパーツより下で、服より上の高さ。手前のパーツの髪はここから下だけを使う
FRONT = 5000  # 衣装のパーツの番号に足すと、服より手前のパーツ（髪の先、腕）の番号になる
CHIN_LINE = {'dress': (4,), 'gerbera': (4, 1010, 1011), 'furisode': (4, 1010, 1011), 'santa': (4, 1010, 1011), 'witch': (4, 1010, 1011), 'maid': (4, 1010, 1011), 'juni': (4, 1010, 1011), 'saint': (4, 1010, 1011), 'military': (4, 1010, 1011)}  # 襟があごに深く重なり、輪郭線が隠れる姿。服のパーツに線を描き足す
FANS = {'western': (30, 40000), 'sensu': (31, 42000), 'harisen': (32, 44000), 'hotate': (33, 46000), 'icho': (34, 48000), 'pizza': (35, 50000), 'staff': (36, 54000), 'stick': (37, 56000), 'crowbar': (27, 154000), 'spanner': (28, 156000), 'tongs': (29, 158000),
        'cards': (60, 162000), 'shower': (61, 164000), 'peacock': (62, 166000), 'protractor': (63, 168000), 'knife': (64, 170000), 'fountain': (65, 172000), 'plunger': (66, 174000), 'shamoji': (67, 176000), 'roller': (68, 178000), 'paddle': (69, 180000), 'maracas': (70, 182000), 'vane': (71, 184000)}  # 空きは 38、39、72〜89（扇は、眼鏡の 26 より大きく、握る手の 90 より小さい ID にする。40〜48 は、以前の握る手の番号なので使わない）
# アンソニーの着せ替え。執事服とお盆の画像は 10 番の姿だけを作る。11 と 12 はそのまま、19（ドラッグ中）は a.LIFT だけずらして使う。片眼鏡は、19 で目の大きさが変わるので別に作る
BUTLER = {'tailcoat': (10, 60000), 'white': (11, 60100), 'lab': (12, 60200), 'haori': (13, 60300), 'swan': (14, 60400), 'reindeer': (15, 60500), 'ghost': (16, 60600), 'gown': (17, 60700), 'hina': (18, 60800), 'monk': (19, 60900), 'battle': (9, 63100)}
MONOCLE = (20, 63000)  # 片眼鏡。執事服の手前、お盆の奥
TRAYS = {'tea': (30, 61000), 'cake': (31, 61100), 'lunch': (32, 61200), 'takoyaki': (33, 61300), 'object_x': (34, 61400), 'bonsai': (35, 61500), 'bomb': (36, 61600), 'server': (37, 61700), 'kagamimochi': (38, 61800), 'pumpkin': (39, 61900), 'kadomatsu': (40, 62000), 'rocket': (41, 62100), 'spamon': (42, 62200), 'runway': (43, 62300), 'carrier': (44, 62400), 'old_carrier': (45, 62500), 'tubes': (46, 62600), 'yakiimo': (47, 62700), 'bonfire': (48, 62800),
         'pins': (49, 62900), 'gold': (50, 63200), 'snowman': (51, 63300), 'nest': (52, 63400), 'fuji': (53, 63500), 'pyramid': (54, 63600), 'wheel': (55, 63700), 'electric_fan': (56, 63800), 'pirate': (57, 63900), 'crab': (58, 64000), 'surstromming': (59, 68000), 'residence': (60, 68100)}  # 64100〜67999 は動くコマ（FRAME）なので、59 からの画像は 68000 番から
# お盆の上の物の動き（motion.py）。アニメーション ID は、お盆の ID に 100（二つ目の動きは 200）を足したもの。コマのサーフェス番号は、お盆ごとに 50 個ずつ取る。
# descript.txt の addid（お盆の ID,足した ID）で、本体と一緒に出す
MOVE = lambda item, j: TRAYS[item][0] + 100 * (j + 1)
FRAME = lambda item, k: 64100 + 50 * (TRAYS[item][0] - 30) + k
HAND = (80, 8000)  # 扇を握る手。衣装のアニメーション ID とパーツの番号に足す。扇より手前で、お辞儀の 100 より小さい ID にする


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
    return tidy(p)


def tidy(p):
    al = p[..., 3]
    al[al >= 240] = 255  # 部品の継ぎ目の、わずかな透け
    p[al <= 8] = 0  # SSP が描かない薄さ
    return p


def save(p, name, out=None):
    Image.fromarray(p, 'RGBA').save(os.path.join(out or OUT, name + '.png'))


def over(base, part):
    """SSP の overlay と同じ重ね方。パーツは不透明の画素だけでできている。"""
    o = base.copy()
    h, w = part.shape[:2]
    m = part[..., 3] == 255
    o[:h, :w][m] = part[m]
    return o


def part(base, new, face=FACE):
    """base に重ねると new になるパーツ。左上から、描いてある画素の右下までの大きさで、0,0 に重ねる。

    違う画素を GROW だけ広げて切り抜く。アルファは 0 か 255 だけ。広げた先が土台の半透明の縁なら、そこは含めない。

    顔の外の差は、ブラウザの描画の揺らぎ（値で数段まで）なので捨てる。"""
    x0, y0, x1, y1 = face
    away = np.ones((H, W), bool)
    away[y0:y1, x0:x1] = False
    assert np.abs(base.astype(int) - new)[away].max() <= 10, '顔の外が違う'
    new = np.where(away[..., None], base, new)
    d = (base != new).any(-1)
    assert (new[d][:, 3] == 255).all() and (base[d][:, 3] == 255).all(), '輪郭が動いている'
    d = cv2.dilate(d.astype(np.uint8), np.ones((GROW * 2 + 1,) * 2, np.uint8)).astype(bool) & (new[..., 3] == 255)
    p = crop(np.where(d[..., None], new, 0).astype(np.uint8))
    assert (over(base, p) == new).all()
    return p


def crop(p):
    """左上から、描いてある画素の右下まで。"""
    ys, xs = np.nonzero(p[..., 3])
    return p[:ys.max() + 1, :xs.max() + 1]


def costume_pictures(ns, tmp, only=None):
    """着せ替えの絵を描いて、(名前, 番号) → 配列にする。

    素体の上に、服と腕（cloth）、その手前に来る髪の先と腕（front。顔は含めない）、扇（fan）、扇を握る手（hand）を、そのまま重ねる。
    顔は素体のものを見せるので、服の、顔の肌（face）に隠れる所は抜いておく。輪郭線の所は抜かず、
    CHIN_LINE の姿では、服の上に線を描き足す。ティアラ、帽子、髪の白薔薇は、素体には描かない。"""
    jobs = [('surface', 'body', None), ('face', 'body', 'face'), ('outline', 'body', 'outline'), ('tiara_', 'body', 'ornament'), ('rose_', 'body', 'ornament'), *((f'{f}_', 'body', 'ornament') for f in HAT_FILE.values()), ('hat_wimple_back_', 'body', 'behind'), ('military_back_', 'military', 'back'), ('glasses_', 'body', 'glasses')] + [(name + part, name, look) for name in OUTFITS for part, look in (('_', 'cloth'), ('_front_', 'front'), ('_hand_', 'hand'))] + [(f'fan_{k}_', 'body', 'fan') for k in FANS]
    keep = [j for j in jobs if pack.wanted(j[0].rstrip('_'), only)]
    # 服を切り抜くのに、顔の形と輪郭線も要る
    jobs = [j for j in jobs if j in keep or j[0] in ('face', 'outline') and any(k[2] == 'cloth' for k in keep)]
    hats = {f'{f}_': h for h, f in HAT_FILE.items()} | {'hat_wimple_back_': 'wimple'}
    files = {}
    for n in ns:
        for name, outfit, layer in jobs:
            c.start()
            if name == 'surface':
                s.UNDER.get(n, s.none)()
            c.draw(outfit, dict(s.SURFACES[n], tiara=name == 'tiara_', rose=name == 'rose_', hat=hats.get(name), layer=layer, item=name[4:-1] if layer == 'fan' else 'western'))
            files[name, n] = os.path.join(tmp, f'{name}{n}.svg')
            with open(files[name, n], 'w', encoding='utf-8') as fp:
                fp.write(pen.svg())
    c.render(files.values())
    pics = {k: tidy(place(Image.open(f[:-3] + 'png').convert('RGBA'), CLAUDIA)) for k, f in files.items()}
    for (name, n), p in pics.items():
        if name.endswith('_front_'):
            # 髪の上のほうは素体と同じ絵で、表情のパーツが重なる所なので捨てる。縮小の前に切ると、切り口に明るい線が出る
            stage = s.SURFACES[n].get('stage', '')
            dy = float(stage.split()[1].rstrip(')')) if stage else 0
            p[:round((CHIN + dy) * CLAUDIA[0]) + 1] = 0
        elif name[:-1] in OUTFITS:
            if n in CHIN_LINE.get(name[:-1], ()):
                # 服のある所にだけ載せる。外側の線は素体のものが見える
                line = pics['outline', n]
                k = line[..., 3:] / 255
                p[..., :3] = np.round(p[..., :3] * (1 - k) + line[..., :3] * k)
            p[..., 3] = np.round(p[..., 3] * (1 - pics['face', n][..., 3] / 255))
            tidy(p)
    return {k: p for k, p in pics.items() if k[0] not in ('face', 'outline')}


def face_pictures(ns, tmp):
    """表情のパーツの元にする、髪飾りの無いドレス姿を描いて、番号 → 配列にする。パーツは髪の白薔薇の下まで届くので、薔薇を外しても残らないようにする。"""
    files = {}
    for n in ns:
        c.start()
        c.draw('dress', dict(s.SURFACES[n], tiara=False, rose=False))
        files[n] = os.path.join(tmp, f'face_{n}.svg')
        with open(files[n], 'w', encoding='utf-8') as fp:
            fp.write(pen.svg())
    c.render(files.values())
    return {n: tidy(place(Image.open(f[:-3] + 'png').convert('RGBA'), CLAUDIA)) for n, f in files.items()}


def butler_pictures(tmp, only=None):
    """アンソニーの着せ替えの絵を描いて、(名前, 番号) → 配列にする。"""
    files = {}
    for n in (10, 19):
        for name, look in [('surface', dict(layer='body')), ('monocle_', dict(layer='glass'))] + ([(f'butler_{o}_', dict(outfit=o, layer='wear')) for o in BUTLER] + [(f'tray_{t}_', dict(item=t, layer='tray')) for t in TRAYS] if n == 10 else []):
            if not pack.wanted(name.rstrip('_'), only):
                continue
            c.start()
            a.draw(n, **look)
            files[name, n] = os.path.join(tmp, f'{name}{n}.svg')
            with open(files[name, n], 'w', encoding='utf-8') as fp:
                fp.write(pen.svg())
    c.render(files.values())
    return {k: tidy(place(Image.open(f[:-3] + 'png').convert('RGBA'), ANTHONY)) for k, f in files.items()}


def motion_pictures(tmp, only=None):
    """お盆の上の物の動くコマを描いて、(お盆, コマ) → 配列にする。コマの None は、動く所を抜いた本体。"""
    files = {}
    for item, m in motion.MOTIONS.items():
        if not pack.wanted(f'tray_{item}', only):
            continue
        for k in (*([None] if 'base' in m else []), *range(len(m['frames']))):
            c.start()
            motion.draw(item, k)
            files[item, k] = os.path.join(tmp, f'move_{item}_{k}.svg')
            with open(files[item, k], 'w', encoding='utf-8') as fp:
                fp.write(pen.svg())
    c.render(files.values())
    return {k: tidy(place(Image.open(f[:-3] + 'png').convert('RGBA'), ANTHONY)) for k, f in files.items()}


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
    for k, fs in c.FANS.items():
        c.FANS[k] = tuple(tag('fan', f) for f in fs)
    kinds = {c.shoes: 'foot', c.underskirt: 'skirt', c.overskirt: 'skirt', c.bodice: 'torso', c.bow: 'torso',
             g.boots: 'foot', g.petticoat: 'skirt', g.drapes: 'skirt', g.blouse: 'torso', g.chain: 'torso', g.collar: 'torso',
             fu.zori: 'foot', fu.skirt: 'skirt', fu.bodice: 'torso', fu.eri: 'torso', fu.obi: 'torso',
             sa.boots: 'foot', sa.petticoat: 'skirt', sa.skirt: 'skirt', sa.bodice: 'torso', sa.collar: 'torso',
             wi.boots: 'foot', wi.petticoat: 'skirt', wi.skirt: 'skirt', wi.bodice: 'torso', wi.collar: 'torso',
             md.boots: 'foot', md.petticoat: 'skirt', md.skirt: 'skirt', md.bodice: 'torso', md.collar: 'torso',
             jn.train: 'skirt', jn.hakama: 'skirt', jn.robes: 'skirt', jn.karaginu: 'torso', jn.eri: 'torso', jn.cord: 'torso',
             sn.boots: 'foot', sn.petticoat: 'skirt', sn.skirt: 'skirt', sn.bodice: 'torso', sn.cincture: 'torso', sn.collar: 'torso',
             ml.boots: 'foot', ml.petticoat: 'skirt', ml.skirt: 'skirt', ml.bodice: 'torso', ml.chain: 'torso', ml.collar: 'torso'}
    dyed = {f: tag(kind, f) for f, kind in kinds.items()}
    c.trunk = tag('torso', c.trunk)
    for name in OUTFITS:
        o = dict(c.OUTFITS[name])
        for layer in ('feet', 'body', 'arms'):
            o[layer] = [dyed.get(f, f) for f in o[layer]]
        o['fan'] = False  # 扇は種類ごとに別の図にする
        c.OUTFITS[name] = o
    a.head, a.horn = tag('head', a.head), tag('horn', a.horn)
    for o, layers in a.OUTFITS.items():
        a.OUTFITS[o] = tuple([tag(k, f) if (k := a.KINDS.get(f, 'body')) else f for f in fs] for fs in layers)
    a.BODY = [tag(k, f) if (k := a.KINDS.get(f, 'body')) else f for f in a.BODY]
    a.tray = tag('tray', a.tray)
    for o, fs in a.TRAYS.items():
        a.TRAYS[o] = [tag('tray', f) for f in fs]


def dyed_pictures(ns, tmp):
    """塗り分け図を描いて、(衣装か扇の種類か 'rose', 番号) → 1024x1536 の配列にする。アンソニーは、執事服かお盆の種類。

    衣装の図に扇と髪の白薔薇は、執事服の図にトレイは描かない。どちらの判定も着せ替えの側に書き、ほかの判定より手前になる。"""
    dye()
    files = {}
    for o, n in [(o, n) for n in ns for o in ([*BUTLER, *TRAYS] if n in s.ANTHONY else [*OUTFITS, *FANS, 'rose'])]:
        c.start()
        pen.defs.extend(map(flat, INK))
        if o in FANS:
            # 扇と、その手前の手
            c.draw('body', dict(s.SURFACES[n], layer='fan', item=o))
            c.draw('body', dict(s.SURFACES[n], layer='hand'))
        elif o == 'rose':
            c.draw('body', dict(s.SURFACES[n], layer='ornament', tiara=False))
        elif o in TRAYS:
            a.draw(n, item=o, layer='tray')
        elif o in BUTLER:
            a.draw(n, o, item=None)
        else:
            c.draw(o, dict(s.SURFACES[n], rose=False))
        files[o, n] = os.path.join(tmp, f'hit_{o}_{n}.svg')
        with open(files[o, n], 'w', encoding='utf-8') as fp:
            fp.write(pen.svg())
    c.render(files.values())
    return {k: np.array(Image.open(f[:-3] + 'png').convert('RGBA')) for k, f in files.items()}


def regions(pic, n):
    """塗り分け図から、判定の名前 → 1024x1536 での形。"""
    is_ = {k: (pic == [*bytes.fromhex(v[1:]), 255]).all(-1) for k, v in INK.items()}
    y = np.arange(1536)[:, None]
    if n in s.ANTHONY:
        brow = 415  # 眉のすぐ上。ここから上とひれが Head、下が Face
        # 目鼻は塗り分けの外なので、頭の形の穴として埋める
        head = close(is_['head'], 91)
        return dict(Head=is_['horn'] | head & (y < brow), Face=head & (y >= brow),
                    Foot=is_['foot'], Body=close(is_['body'], 9))
    hair = close(is_['hair'], 11) & ~is_['torso'] & ~is_['crown']
    dip = s.SURFACES[n].get('head', '')
    brow = 338 + (float(dip.split('translate(0 ')[1].split(')')[0]) if 'translate' in dip else 0)
    # 目のあいだに垂れる前髪は、顔として扱う（顔の凸包の内側で、眉より下）
    pts = np.argwhere(is_['face'])[:, ::-1].astype(np.int32)
    hull = cv2.fillConvexPoly(np.zeros((1536, 1024), np.uint8), cv2.convexHull(pts), 1).astype(bool)
    face = (close(is_['face'], 15) | hull & hair & (y >= brow)) & ~is_['crown']
    hair &= ~face
    # 頭のてっぺんとつながらない髪の切れ端は、下の髪に入れる
    top = close(hair & (y < brow) | is_['crown'], 9) & ~face
    _, lab, stat, _ = cv2.connectedComponentsWithStats(top.astype(np.uint8))
    head = lab == 1 + stat[1:, cv2.CC_STAT_AREA].argmax()
    return dict(Face=face, Head=head, Hair=hair & (y >= brow) | top & ~head,
                Bust=close(is_['torso'], 9) & (y > 560) & (y < 735), Foot=is_['foot'],
                Skirt=close(is_['skirt'], 9) & (y > 1230))


def close(m, k):
    pad = cv2.copyMakeBorder(m.astype(np.uint8), k, k, k, k, cv2.BORDER_CONSTANT)
    el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
    return cv2.morphologyEx(pad, cv2.MORPH_CLOSE, el)[k:-k, k:-k].astype(bool)


def polygons(m, how, eps=.9):
    """形を、シェルの座標の多角形にする。穴は、外周から細い切れ込みを入れてつなぐ。"""
    return trace(place(Image.fromarray((m * 255).astype(np.uint8)), how) > 127, eps)


def trace(m, eps=.9, least=40):
    """縮小済みの形を多角形にする。least より小さい切れ端と穴は捨てる（ちびシェルの build.py も使う）。"""
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    K = 4  # 画素の中心ではなく境目を通るように、拡大してから輪郭を取る
    cs, tree = cv2.findContours(np.kron(m, np.ones((K, K), np.uint8)), cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    out = []
    if tree is None:
        return out
    slim = lambda z: [tuple(int(v) for v in p[0]) for p in np.round((cv2.approxPolyDP(z, eps * K, True) + .5) / K)]
    for i, z in enumerate(cs):
        if tree[0][i][3] >= 0 or cv2.contourArea(z) < least * K * K:
            continue
        ring = slim(z)
        j = tree[0][i][2]
        while j >= 0:
            if cv2.contourArea(cs[j]) >= least * K * K:
                hole = slim(cs[j])
                _, p, q = min(((x - u) ** 2 + (y - v) ** 2, p, q) for p, (x, y) in enumerate(ring) for q, (u, v) in enumerate(hole))
                ring = ring[:p + 1] + hole[q:] + hole[:q + 1] + ring[p:]
            j = tree[0][j][0]
        out.append(ring)
    return sorted(out, key=lambda r: min(r))


def collisions(pic, n, held=None):
    """(名前, 座標) の列。上にあるものほど手前。held は、それだけの着せ替えの判定の名前（Fan、Tray、Rose）で、図にはそれだけが描いてある。"""
    r = {held: close((pic == [*bytes.fromhex(INK[held.lower()][1:]), 255]).all(-1), 9)} if held else regions(pic, n)
    lines = []
    for name in COLLISION_ORDER:
        if name in r:
            for ring in polygons(r[name], ANTHONY if n in s.ANTHONY else CLAUDIA):
                lines.append(f'{name},polygon,' + ','.join(f'{x},{y}' for x, y in ring))
    return lines


# ---------------------------------------------------------------- surfaces.txt
def blink(half, shut):
    return ['animation0.interval,sometimes'] + [f'animation0.pattern{i},overlay,{p},{t},0,0' for i, (p, t) in enumerate(((half, 0), (shut, 30), (half, 50), (-1, 80)))]


# base だと、28 番の着せ替え（立ち姿の服）がコマの上に重なる。replace なら、着せ替えより大きい ID で、透明な所も含めて上書きする
BOW = ['animation100.interval,runonce', 'animation100.option,exclusive'] + [
    f'animation100.pattern{i},replace,{p},{t},0,0' for i, (p, t) in enumerate(((1010, 100), (1011, 150), (1010, 1200), (-1, 150)))]
# 表情だけの差分: 番号 → (0 番に順に重ねるパーツ, アニメーション)
LAYERS = {
    1: (['claudia_eyes_1'], []), 3: (['claudia_eyes_3'], []), 6: (['surface1000'], []),
    7: (['claudia_eyes_7'], blink(1701, 1700)), 9: (['claudia_eyes_7', 'surface1910'], blink(1901, 1900)),
    25: (['claudia_eyes_25'], []), 26: (['claudia_eyes_26'], []), 28: ([], blink(1001, 1000) + [''] + BOW),
}


def draw_parts(tmp, only=None, out=None):
    """素体と着せ替えの画像を、1 枚ずつ out に書く。only は pack.wanted の名前。書いた名前の列を返す。"""
    done = []

    def put(p, name):
        save(p, name, out)
        done.append(name)
    for (name, n), p in costume_pictures(WHOLE, tmp, only).items():
        put(p if name == 'surface' else crop(p), f'{name}{n}')
    served = butler_pictures(tmp, only)
    moves = motion_pictures(tmp, only)
    for item, m in motion.MOTIONS.items():
        if (item, 0) not in moves:
            continue
        if 'base' in m:
            served[f'tray_{item}_', 10] = moves[item, None]
        for k in range(len(m['frames'])):
            p = moves[item, k]
            if m.get('how') == 'whole':
                p = tidy(motion.changed(p, served[f'tray_{item}_', 10]))
            put(crop(p), f'tray_{item}_move{k}')
    for (name, n), p in served.items():
        put(p if name == 'surface' else crop(p), f'{name}{n}')
    return done


def main():
    ap = argparse.ArgumentParser(description='シェルの画像を 1 枚ずつ描く')
    ap.add_argument('--hits', action='store_true', help='当たり判定の塗り分け図も作る')
    ap.add_argument('--only', nargs='+', metavar='名前', help='その品の画像だけを描く')
    ap.add_argument('--out', help='--only の置き場（既定は parts/）')
    o = ap.parse_args()
    if o.only:
        out = os.path.abspath(o.out or OUT)
        if out == OUT and not os.path.exists(os.path.join(OUT, 'surfaces.txt')):
            pack.split()  # ほかの画像は、今のシェルから戻しておく
        os.makedirs(out, exist_ok=True)
        with tempfile.TemporaryDirectory() as tmp:
            done = draw_parts(tmp, o.only, out)
        if not done:
            raise SystemExit('その名前の品は無い: ' + ' '.join(o.only))
        print(*done, f'{len(done)} 枚を {out} に描いた', sep='\n')
        return
    if o.out:
        ap.error('--out は --only と一緒に使う')
    os.makedirs(OUT, exist_ok=True)
    for f in glob.glob(os.path.join(OUT, '*')):  # なくした品の画像を残さない。印も消すと、pack.py は今のシェルに関係なくまとめる
        os.remove(f)
    im = {n: load(n) for n in s.ANTHONY}
    with tempfile.TemporaryDirectory() as tmp:
        im |= face_pictures(s.FACES, tmp)
        draw_parts(tmp)
    parts = {'claudia_eyes_1': (0, 1), 'claudia_eyes_3': (0, 3), 'claudia_eyes_7': (0, 7), 'claudia_eyes_25': (0, 25), 'claudia_eyes_26': (0, 26),
             'surface1000': (0, 1000), 'surface1001': (0, 1001), 'surface1700': (7, 1700), 'surface1701': (7, 1701),
             'surface1900': (9, 1900), 'surface1901': (9, 1901), 'surface1910': (7, 9), 'anthony_eyes11': (10, 11), 'anthony_eyes12': (10, 12)}
    cut = {name: part(im[b], im[n], *[(125, 265, 210, 330)] * (b == 10)) for name, (b, n) in parts.items()}
    for name, p in cut.items():
        save(p, name)
        print(name, p.shape[1::-1], int((p[..., 3] > 0).sum()), 'px')
    assert (im[6] == im[1000]).all()

    posed = (0, 2, 4, 5, 8, 27, 10)
    with tempfile.TemporaryDirectory() as tmp:
        pics = dyed_pictures(posed, tmp)
    hits = {k: collisions(p, k[1], 'Fan' if k[0] in FANS else 'Tray' if k[0] in TRAYS else 'Rose' if k[0] == 'rose' else None) for k, p in pics.items()}

    def dress(n):
        """姿 n の着せ替え。衣装で形の変わる当たり判定は、衣装の側に書く。"""
        out = []
        if n in s.ANTHONY:
            for name, (i, k) in (*BUTLER.items(), *TRAYS.items()):
                mine = [h for h in hits.get((name, n), []) if h not in shared(n)]
                out.append([f'animation{i}.interval,bind', f'animation{i}.pattern0,add,{k + n},0,0,0'] + [f'animation{i}.collisionex{j},{h}' for j, h in enumerate(mine)])
            out.append([f'animation{MONOCLE[0]}.interval,bind', f'animation{MONOCLE[0]}.pattern0,add,{MONOCLE[1] + n},0,0,0'])
            for item, m in motion.MOTIONS.items() if n != 19 else ():
                for j, (when, play) in enumerate(m['play']):
                    i = MOVE(item, j)
                    out.append([f'animation{i}.interval,bind+{when}'] + [f'animation{i}.pattern{q},overlay,{-1 if k is None else FRAME(item, k)},{t},0,0' for q, (k, t) in enumerate(play)])
            return out
        for name, (i, k) in OUTFITS.items():
            mine = [h for h in hits.get((name, n), []) if h not in shared(n)]
            out.append([f'animation{i}.interval,bind', f'animation{i}.pattern0,add,{k + n},0,0,0', f'animation{i}.pattern1,add,{k + FRONT + n},0,0,0'] + [f'animation{i}.collisionex{j},{h}' for j, h in enumerate(mine)])
        for i, k in (TIARA, *HATS.values(), GLASSES):
            out.append([f'animation{i}.interval,bind', f'animation{i}.pattern0,add,{k + n},0,0,0'])
        for i, k, _ in BACKS.values():
            out.append([f'animation{i}.interval,bind', f'animation{i}.option,background', f'animation{i}.pattern0,add,{k + n},0,0,0'])
        for name, (i, k) in (('rose', ROSE), *FANS.items()):
            out.append([f'animation{i}.interval,bind', f'animation{i}.pattern0,add,{k + n},0,0,0'] + [f'animation{i}.collisionex{j},{h}' for j, h in enumerate(hits.get((name, n), []))])
        for i, k in OUTFITS.values():
            out.append([f'animation{i + HAND[0]}.interval,bind', f'animation{i + HAND[0]}.pattern0,add,{k + HAND[1] + n},0,0,0'])
        return out

    def shared(n):
        """どの衣装でも同じ当たり判定。"""
        first, *rest = [hits.get((name, n), []) for name in (BUTLER if n in s.ANTHONY else OUTFITS)]
        return [h for h in first if all(h in b for b in rest)]
    blocks = []
    for n in (*range(10), 25, 26, 27, 28, 29, 10, 11, 12, 19):
        els, anim, at = [], [], n
        if n in LAYERS:
            layers, anim = LAYERS[n]
            els, at = ['surface0'] + layers, 0
        elif n == 0:
            anim = blink(1001, 1000)
        elif n in (11, 12):
            els, at = ['surface10', f'anthony_eyes{n}'], 10
        elif n in (29, 19):
            els = [f'surface{n}']
        groups = [[f'element{i},{"overlay" if i else "base"},{e}.png,0,0' for i, e in enumerate(els)], [f'collisionex{j},{h}' for j, h in enumerate(shared(at))], anim]
        groups += dress(at)
        blocks.append(f'surface{n}\n{{\n' + '\n\n'.join('\n'.join(g) for g in groups if g) + '\n}\n')
        print(n, '当たり判定', *[sum('collisionex' in x for x in k) for k in groups])
    for n in (1010, 1011):  # お辞儀のコマ。コマの側に書いた着せ替えも SSP が重ねる
        blocks.append(f'surface{n}\n{{\n' + '\n\n'.join('\n'.join(k) for k in [[f'element0,base,surface{n}.png,0,0']] + dress(n)) + '\n}\n')
    for name, k in (*((o + f, k + x) for o, (_, k) in OUTFITS.items() for f, x in (('', 0), ('_front', FRONT), ('_hand', HAND[1]))), ('tiara', TIARA[1]), ('rose', ROSE[1]), *((HAT_FILE[h], k) for h, (_, k) in HATS.items()), *((f, k) for _, k, f in BACKS.values()), ('glasses', GLASSES[1]), *((f'fan_{o}', k) for o, (_, k) in FANS.items())):
        for n in WHOLE:
            blocks.append(f'surface{k + n}\n{{\nelement0,base,{name}_{n}.png,0,0\n}}\n')
    for n in (10, 19):
        blocks.append(f'surface{MONOCLE[1] + n}\n{{\nelement0,base,monocle_{n}.png,0,0\n}}\n')
    # 19 番の服とお盆は、10 番の画像を a.LIFT だけずらす。負の座標は、pack.py が切り抜きに直す
    dx, dy = a.LIFT
    for name, k in (*((f'butler_{o}', k) for o, (_, k) in BUTLER.items()), *((f'tray_{o}', k) for o, (_, k) in TRAYS.items())):
        blocks.append(f'surface{k + 10}\n{{\nelement0,base,{name}_10.png,0,0\n}}\n')
        els = [f'element0,base,{name}_10.png,{dx},{dy}']
        if 'base' in motion.MOTIONS.get(name[5:], ()):  # 動く所を抜いてある本体には、止まったコマを添える
            els.append(f'element1,overlay,{name}_move0.png,{dx},{dy}')
        blocks.append(f'surface{k + 19}\n{{\n' + '\n'.join(els) + '\n}\n')
    for item, m in motion.MOTIONS.items():
        for k in range(len(m['frames'])):
            blocks.append(f'surface{FRAME(item, k)}\n{{\nelement0,base,tray_{item}_move{k}.png,0,0\n}}\n')
    head = ('charset,UTF-8\n\n// work/surfaces_svg/ の build_shell.py が書き、pack.py がまとめたファイル。手で直さないこと\n'
            '// 当たり判定は、立ち絵の部品の見えている形を多角形にしたもの\n\ndescript\n{\nversion,1\n}\n\n')
    with open(os.path.join(OUT, 'surfaces.txt'), 'w', encoding='utf-8', newline='\n') as fp:
        fp.write(head + '\n'.join(blocks))

    if o.hits:
        hue = dict(Fan='#1DB954', Rose='#FF7A00', Tray='#1DB954', Face='#FF4FA3', Head='#8A5BFF', Hair='#2F7BFF', Bust='#00C2D1', Foot='#E53935', Body='#7CB342', Skirt='#FFB300')
        from PIL import ImageDraw
        # 衣装は洋扇と、扇はドレスと組み合わせる。執事服は紅茶と、お盆は燕尾服と
        def stack(name, n):
            if n in s.ANTHONY:
                wear, held = (name, 'tea') if name in BUTLER else ('tailcoat', name)
                return wear, held, (f'surface{n}', f'butler_{wear}_{n}', f'tray_{held}_{n}')
            wear, held = (name, 'western') if name in OUTFITS else ('dress', name)
            return wear, held, (f'surface{n}', f'{wear}_{n}', f'{wear}_front_{n}', f'tiara_{n}', f'rose_{n}', f'fan_{held}_{n}', f'{wear}_hand_{n}')
        shown = [k for k in hits if k[0] not in ('western', 'tea', 'rose')]
        cols = len(OUTFITS) + len(FANS) - 1  # 姿ごとに 1 段
        art = Image.new('RGBA', (W * 2 * cols, H * 2 * -(-len(shown) // cols)), '#dde4ea')
        for i, (name, n) in enumerate(shown):
            at = (i % cols * W * 2, i // cols * H * 2)
            wear, held, files = stack(name, n)
            big = Image.new('RGBA', (W, H))
            for part_ in files:
                big.alpha_composite(Image.open(os.path.join(OUT, part_ + '.png')).convert('RGBA'))
            big = big.resize((W * 2, H * 2), Image.LANCZOS)
            art.alpha_composite(big, at)
            lay = Image.new('RGBA', big.size)
            d = ImageDraw.Draw(lay)
            for line in (hits[held, n] + hits.get(('rose', n), []) + hits[wear, n])[::-1]:
                part_, _, *v = line.split(',')
                pts = [(2 * int(x), 2 * int(y)) for x, y in zip(v[::2], v[1::2])]
                d.polygon(pts, fill=hue[part_] + '80')
                d.line(pts + pts[:1], fill=hue[part_], width=1)
            art.alpha_composite(lay, at)
        art.convert('RGB').save(os.path.join(SRC, 'hits.png'))


if __name__ == '__main__':
    main()
