"""お盆の上の物の、動くコマ。シェルを作る build_shell.py だけが読み込む。

本体の絵（trays.py、servings.py、anthony.py）は、一枚絵の画材（work/picture/）も使うので、ここから変えない。
静止した着せ替え（interval,bind）の上に、別のアニメーション（interval,bind+always か bind+random）で重ね、descript.txt の addid で一緒に出す。
重ねるだけなので、下の絵は消せない。次の三通りで描く。
  - extra: 描き足す（湯気、火花、泡など）。お盆も本体も描かない
  - whole: 本体を少し変えて全部描き直し、静止画と違う画素だけを使う（炎、羽根など）。輪郭の内側だけが変わるものに向く
  - base:  動く所を抜いた本体を、シェルの静止画の代わりにする（観覧車）
ドラッグ中（19 番）は動かさない。

コマを見るには python motion.py [名前...]（surfaces_motion/ に、静止画に重ねた一覧を出す）。
"""
import math
import re
from contextlib import contextmanager
from types import SimpleNamespace

from pen import *
import anthony as a
import servings
import trays
from anthony import LN, W, ell, line, oval
from servings import glint
from trays import L


@contextmanager
def swapped(module, **new):
    """with の中だけ、module の関数を差し替える。無かった名前（range などの組み込み）は、あとで消す。"""
    old = {k: module.__dict__[k] for k in new if k in module.__dict__}
    module.__dict__.update(new)
    try:
        yield
    finally:
        for k in new:
            if k in old:
                module.__dict__[k] = old[k]
            else:
                del module.__dict__[k]


# ---------------------------------------------------------------- 使い回す動き
def wisp(x, y, h, t, col='#FFFFFF', w=11, edge='#8794B0', op=.85):
    """立ちのぼる一筋の湯気。t は 0 から 1。"""
    k = math.sin(math.pi * min(1, max(0, t)))
    if k < .05:
        return
    p = []
    for i in range(9):
        v = t * .4 + i / 8 * .6
        p.append((x + 13 * math.sin(math.tau * (v * 1.5 + t * .2)), y - h * v))
    if edge:
        ink(p, edge, w + 7, .3, .4, op * .4 * k)
    ink(p, col, w, .3, .4, op * k)


def steam(at, h=120, n=6, **k):
    """at は (x, y, 遅れ)。n コマ。"""
    return [lambda t=t: [wisp(x, y, h, t - d, **k) for x, y, d in at] for t in ((i + 1) / (n + 1) * (1 + max(d for _, _, d in at)) for i in range(n))]


def dot(x, y, r, col, op=1):
    emit(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{col}" opacity="{op}"/>')


def once(n, wait, first=0):
    """n コマを順に出して消す。"""
    return [(i, first if i == 0 else wait) for i in range(n)] + [(None, wait)]


def loop(n, wait):
    """n コマを切れ目なく回す。"""
    return [(0, 0)] + [(i % n, wait) for i in range(1, n + 1)]


# ---------------------------------------------------------------- 食べ物
def flag(k):
    """お子様ランチの旗。はためいて、陰が竿の側から端へ流れる。"""
    def f():
        x = 224 + 22 * k
        with shape([(210, 562, 'c'), (250, 554), (286, 566), (306, 560, 'c'), (306, 622, 'c'), (284, 628), (250, 616), (210, 624, 'c')], '#FFFDF6', LN, L):
            ell(257, 591, 18, 18, '#8A5BC8')
            ell(257, 591, 7.5, 7.5, '#E9DBFF')
            fill(sp([(x - 9, 545), (x + 9, 545), (x + 13, 590), (x + 6, 640), (x - 12, 640), (x - 4, 590)]), '#A99BC4')
    return f


def mosaic(k):
    """物体X のモザイク。升目の色が入れ替わる。"""
    def f():
        C = trays.CELL
        x0, y0 = round(140 / C), round(676 / C)
        for j in range(6):
            for i in range(8):
                if (i in (0, 7) and j in (0, 5)) or (i == 7 and j == 4) or (i * 5 + j * 3 + k) % 3 == 0:
                    continue
                col = trays.MOSAIC[(i * 7 + j * 5 + i * j * 3 + i * i + 2 * k + 1) % len(trays.MOSAIC)]
                emit(f'<rect x="{(x0 + i) * C:.3f}" y="{(y0 + j) * C:.3f}" width="{C + .3:.3f}" height="{C + .3:.3f}" fill="{col}" shape-rendering="crispEdges"/>')
    return f


def stare(dx, dy, shut=False):
    """物体X の目。"""
    def f():
        ell(330, 736, 24, 24, LN)
        ell(330, 736, 20, 20, '#66308A' if shut else '#F7F3D8')
        if shut:
            line([(313, 739), (347, 739)], 7)
        else:
            ell(330 + dx, 736 + dy, 8.5, 10, '#B0202C')
    return f


def candle(col):
    """かぼちゃの中の灯り。"""
    def f():
        with swapped(trays, fill=lambda d, c_, *r, **k: fill(d, col if c_ == '#FFE36A' else c_, *r, **k)):
            trays.pumpkin()
    return f


# ---------------------------------------------------------------- 食べ物でないもの
def bubbles(k):
    """試験管とビーカーの中を昇る泡。"""
    for x, top, hi in ((86, 706, '#B7F2A6'), (136, 672, '#FFC4DF'), (186, 724, '#BFE3FF')):
        for j in (0, 1):
            t = (k / 4 + j * .5 + x * .013) % 1
            y = 770 - (762 - top) * t
            if not 704 < y < 744:  # 手前の横木の後ろは描かない
                dot(x + (4 if j else -4), y, 3.4 + 2 * t, hi)
    for j in range(3):
        t = (k / 4 + j / 3) % 1
        dot(332 + 14 * j, 798 - 60 * t, 4 + 3 * t, '#D9B8FF')


def falling(k):
    """盆栽から散る葉。"""
    x, y, ang = ((168, 700, 20), (150, 722, 80), (158, 744, 150), (140, 768, 210), (150, 792, 185))[k]
    leaf(x, y, ang, 24, 14, '#86C46A', LN, 3.4)


def spark(k):
    """爆弾の火花。"""
    turn, big = ((19, 54), (4, 60), (12, 48))[k]
    for s, col in ((1, '#E8452A'), (.74, '#FFB52E'), (.42, '#FFF6C8')):
        fill(poly([(192 + big * s * (1 if i % 2 == 0 else .5) * math.cos(math.radians(i * 22.5 + turn)), 560 + big * s * (1 if i % 2 == 0 else .5) * math.sin(math.radians(i * 22.5 + turn))) for i in range(16)]), col)
    for i in range(3):
        t = math.radians(turn * 7 + i * 120)
        dot(192 + (big + 12) * math.cos(t), 560 + (big + 12) * math.sin(t), 4.5, '#FFB52E')


def leds(k):
    """サーバーの表示灯。消えている所を描く。"""
    off = (((110, 0), (166, 2)), ((138, 1), (110, 2)), ((166, 0), (138, 1), (138, 2)), ((138, 0), (166, 1)))[k]
    for x, i in off:
        ell(x, (640, 696, 752)[i] + 31, 10.5, 10.5, '#1F3A2A' if (x, i) not in ((138, 1), (166, 2)) else '#4A1A18')


def fumes(k):
    """ロケットの煙。両脇へ膨らむ。"""
    t = (k + 1) / 5
    for m in (-1, 1):
        x, y, r = 228 + m * (150 + 34 * t), 780 - 26 * t, 17 + 11 * t
        emit(f'<g opacity="{1 - .7 * t * t:.2f}">')
        for g_, col in ((3.6, LN), (0, '#E9EBF1')):
            emit(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{r + g_:.1f}" ry="{r * .82 + g_:.1f}" fill="{col}"/>')
        emit('</g>')


def drowse(shut):
    """スパモンのまばたき。まぶたを、いつもの半目から、いちばん下まで下ろす。"""
    def f():
        for x, y in ((192, 592), (256, 606)):
            with shape(None, '#F6CF63', LN, W, d=oval(x, y, 24, 24)):
                line([(x - 26, y + shut), (x + 26, y + shut)], 7)
                if shut < 10:
                    fill(poly([(x - 30, y + shut + 3), (x + 30, y + shut + 3), (x + 30, y + 30), (x - 30, y + 30)]), '#FFFFFF')
                    ell(x, y + 11, 8.5, 5, LN)
    return f


# ---------------------------------------------------------------- 飛行場と甲板
def lights(k):
    """滑走路の灯り。手前の列を、灯りが流れる。管制塔の赤い灯りも点く。"""
    for i in range(6):
        if i % 3 == 2 - k:
            x, y = trays.deck(.06 + i * .176, .92)
            dot(x, y, 13, '#FFE98A', .55)
            dot(x, y, 7, '#FFFFFF')
    if k == 0:
        dot(364, 618, 15, '#FF5A4A', .45)
        dot(364, 620, 8, '#FF3B30')


def burner(k):
    """射出を待つジェット機の炎と、射出機の蒸気。"""
    with trays.craft(178, 712, 4, 1.1):
        for w, x, col in (((13, 200, '#FF7A2E'), (8, 180, '#FFD95A'), (4.5, 160, '#FFFFFF')), ((14, 190, '#FFB52E'), (8, 158, '#FFF6C8')), ((12, 208, '#E8452A'), (8, 188, '#FFB52E'), (4, 150, '#FFFFFF')))[k]:
            fill(sp([(128, -w * .8, 'c'), (142, -w * .8), (x, 0, 'c'), (142, w * .8), (128, w * .8, 'c')]), col)
    x = (56, 44, 34)[k]
    ell(x, 772 - 8 * k, 20 + 5 * k, 10 + 3 * k, '#FFFFFF', f'opacity="{(.8, .6, .35)[k]}"')
    ell(x + 52, 778 - 9 * k, 22 + 4 * k, 10 + 3 * k, '#FFFFFF', f'opacity="{(.7, .5, .3)[k]}"')


def propeller(k):
    """回るプロペラ。"""
    with trays.craft(190, 706, 9, 1.1):
        ell(-126, 0, 12, 62, '#D3DAE4')
        ell(-126, 0, 12, 62, 'none', f'stroke="{LN}" stroke-width="3.4"')
        ink(([(-121, -54), (-126, 0), (-131, 54)], [(-116, -26), (-126, 0), (-136, 26)], [(-136, -26), (-126, 0), (-116, 26)])[k], LN, 10, .3, .3)
        ell(-128, 0, 11, 10, '#E8B93A', f'stroke="{LN}" stroke-width="3.6"')


# ---------------------------------------------------------------- 焚き火
FLAME = {'#FF9A2E': .74, '#FFD95A': .5, '#FFF9D8': .27}


def flames(k):
    """焚き火の炎。いちばん外の赤い輪郭は動かさず、内側の三色だけが揺れる。"""
    def f():
        seen = set()

        def painted(d, col, *r, **q):
            if col in FLAME and col not in seen:
                seen.add(col)
                i = list(FLAME).index(col)
                lean, tall = ((-9, 1.1), (8, .9), (-4, 1.14), (10, 1.03))[(k + i) % 4]
                emit(f'<g transform="translate(228 802) skewX({lean}) scale({1.0 if i == 0 else .94 + .05 * ((k + i) % 3):.2f} {tall if i else min(tall, 1.06)}) translate(-228 -802)">')
                fill(d, col, *r, **q)
                emit('</g>')
            else:
                fill(d, col, *r, **q)
        with swapped(trays, fill=painted):
            trays.bonfire()
    return f


# ---------------------------------------------------------------- servings.py の品
def twinkle(at):
    return lambda: [glint(x, y, r) for x, y, r in at]


def flakes(k):
    """雪だるまに舞う雪。"""
    for x, y, r in ((92, 588, 7), (150, 560, 5.5), (300, 612, 6), (356, 640, 7), (120, 650, 5), (332, 700, 5.5)):
        u, v = x + 9 * math.sin(k * 1.4 + x), y + 24 * k + (x % 7) * 3
        op = (1, 1, 1, .8, .45)[k]
        dot(u, v, r + 2.6, '#8FA9CF', op)
        dot(u, v, r, '#FFFFFF', op)


def chicks(left, right, blink=False):
    """巣の雛。閉じた嘴は、開いた嘴と同じ輪郭の内側に描く。"""
    def f():
        for (x, y, k, tilt), shut in (((162, 694, 1.08, -9), left), ((256, 688, 1.12, 5), right)):
            emit(f'<g transform="translate({x} {y}) rotate({tilt}) scale({k})">')
            if shut:
                with shape([(-20, 0, 'c'), (0, -22, 'c'), (20, 0, 'c'), (0, 24, 'c')], '#F28A2E', LN, L):
                    line([(-20, 1), (0, 6), (20, 1)], 5, '#8E3F10')
            if blink:
                for m in (-1, 1):
                    ell(m * 23, -14, 8, 9.5, '#FFD94F')
                    ink([(m * 25 - 5, -13), (m * 25, -10), (m * 25 + 5, -13)], LN, 5, .1, .1)
            emit('</g>')
    return f


def peek(k):
    """ピラミッドの入り口の奥で、何かの目が光る。"""
    dx, h = ((0, 3), (0, 6), (3, 6), (3, 2))[k]
    for x in (180, 193):
        ell(x + dx - 1, 780, 4.6, h, '#FFE36A')


def bulge(shut):
    """樽の海賊の目配せ。"""
    def f():
        ell(207, 630, 9.5, 11, '#F2B98C')
        ink([(196, 630), (207, 635), (218, 630)], LN, 6.5, .1, .1)
        if shut:
            ink([(192, 616), (206, 606), (220, 613)], '#F2B98C', 11, 0, 0)
            ink([(194, 620), (207, 617), (219, 621)], LN, 7, .2, .2)
    return f


def spun(turn):
    """観覧車。turn 度回す。ゴンドラは傾かない。"""
    def f():
        r = math.radians(turn)
        with swapped(servings, math=SimpleNamespace(pi=math.pi, cos=lambda t: math.cos(t + r), sin=lambda t: math.sin(t + r))):
            servings.wheel()
    return f


def stand():
    """観覧車の、回る所を抜いた本体。"""
    with swapped(servings, range=lambda *_: (), enumerate=lambda *_: ()):
        servings.wheel()


def blades(turn):
    """扇風機。羽根だけを回す。かごの向こうは、静止画の羽根が透けないように塗りつぶす。"""
    def f():
        spin = lambda s: emit(re.sub(r'rotate\((\d+) 228 672\)', lambda m: f'rotate({int(m[1]) + turn} 228 672)', s))
        back = lambda x, y, rx, ry, col, extra='': ell(x, y, rx, ry, *(('#C3CED6', '') if extra == 'opacity=".72"' else (col, extra)))
        with swapped(servings, emit=spin, ell=back):
            servings.electric_fan()
    return f


# ---------------------------------------------------------------- 見覚えのあるカニ
def patch(x0, y0, x1, y1, col):
    """ドット単位の四角。"""
    D = servings.DOT
    emit(f'<rect x="{D * (16 / 3 + x0):.2f}" y="{D * (125 / 3 + y0):.2f}" width="{D * (x1 - x0):.2f}" height="{D * (y1 - y0):.2f}" fill="{col}" shape-rendering="crispEdges"/>')


def wink(*xs):
    """目を閉じる。xs は閉じる目の列。閉じた目は、下の段だけの線にする。"""
    def f():
        for x in xs:
            y = next(y for y, row in enumerate(servings.CRAB) if row[x] == 'E')
            patch(x - 1 / 3, y - 1 / 3, x + 4 / 3, y + 1, servings.CRAB_COLORS['B'])  # 縮小の滲みが残らないように、まわり 1px も塗る
    return f


def snip(x):
    """ハサミを閉じる。x は切れ込みの列。"""
    def f():
        patch(x - 1 / 3, -1 / 3, x + 4 / 3, 0, '#4A1B1C')
        patch(x - 2 / 3, 0, x + 5 / 3, 4 / 3, servings.CRAB_COLORS['B'])
    return f


# ---------------------------------------------------------------- シュールストレミング
def ferment(k):
    """汁から泡が膨らんで弾け、臭気が一筋ずつ立つ。"""
    n = 8
    t = (k + 1) / (n + 1) * 1.5
    for x, y, h, d in ((112, 664, 130, 0), (196, 640, 120, .25), (338, 690, 84, .5)):
        wisp(x, y, h, t - d, col='#C6D84A', w=11, edge='#4F5A1E')
    if k < 5:
        r = (5, 9, 13, 16, 18)[k]
        if k < 4:
            ell(250, 712 - r * .5, r, r * .85, '#E8D2A6', 'stroke="#6E4F2E" stroke-width="3.5"')
            ell(250 - r * .35, 712 - r * .85, r * .25, r * .2, '#FFFFFF')
        else:
            for a_ in (200, 235, 270, 305, 340):
                u = math.radians(a_)
                dot(250 + 24 * math.cos(u), 706 + 20 * math.sin(u), 4, '#E8D2A6')


# ---------------------------------------------------------------- 別邸（建設中）
def build(*r, **k):
    return lambda: servings.residence(*r, **k)


# ---------------------------------------------------------------- 振り付け
def each(f, n):
    return [lambda k=k: f(k) for k in range(n)]


# 名前: how（extra か whole）、frames（コマ）、play（いつ、(コマ、その前の待ち時間ミリ秒) の列。コマの None は消す）、base（本体の代わり）
MOTIONS = {
    'tea': dict(frames=steam(((176, 700, 0), (216, 700, .35)), 130, 7, w=9), play=[('random,6', once(7, 190))]),
    'cake': dict(frames=[twinkle([(196, 672, r)]) for r in (12, 22, 11)], play=[('random,8', once(3, 110))]),
    'lunch': dict(frames=[*map(flag, range(4))], play=[('random,5', once(4, 130))]),
    'takoyaki': dict(frames=steam(((158, 690, 0), (240, 682, .4)), 120, 7), play=[('random,3', once(7, 170))]),
    'object_x': dict(frames=[*map(mosaic, range(3)), stare(6, -4), stare(-5, -5), stare(0, 0, True)],
                     play=[('always', [(0, 260), (1, 260), (2, 260), (None, 260)]), ('random,7', [(3, 0), (4, 700), (5, 600), (3, 90), (None, 500)])]),
    'bonsai': dict(frames=each(falling, 5), play=[('random,12', once(5, 220))]),
    'bomb': dict(frames=each(spark, 3), play=[('always', [(0, 90), (1, 90), (2, 90), (None, 90)])]),
    'server': dict(frames=each(leds, 4), play=[('always', [(0, 300), (None, 200), (1, 250), (2, 180), (None, 420), (3, 220)])]),
    'pumpkin': dict(how='whole', frames=[candle(x) for x in ('#FFC23A', '#FFF3B0', '#F2A62E')], play=[('always', [(0, 420), (None, 160), (1, 300), (None, 200), (2, 350), (0, 110)])]),
    'rocket': dict(frames=each(fumes, 5), play=[('always', [(None, 0)] + [(i, 150) for i in range(5)] + [(None, 150), (None, 200)])]),
    'spamon': dict(frames=[drowse(6), drowse(13)], play=[('random,5', [(0, 0), (1, 60), (0, 160), (None, 60)])]),
    'runway': dict(frames=each(lights, 3), play=[('always', loop(3, 280))]),
    'carrier': dict(frames=each(burner, 3), play=[('always', loop(3, 110))]),
    'old_carrier': dict(frames=each(propeller, 3), play=[('always', loop(3, 70))]),
    'tubes': dict(frames=each(bubbles, 4), play=[('always', loop(4, 230))]),
    'yakiimo': dict(frames=steam(((156, 640, 0), (222, 636, .4)), 100, 7), play=[('random,3', once(7, 180))]),
    'bonfire': dict(how='whole', frames=[flames(k) for k in range(4)], play=[('always', loop(4, 130))]),
    'gold': dict(frames=[twinkle([(148, 716, 14)]), twinkle([(148, 716, 26), (318, 742, 12)]), twinkle([(148, 716, 12), (318, 742, 25)]), twinkle([(318, 742, 12), (226, 652, 20)])], play=[('random,3', once(4, 130))]),
    'snowman': dict(frames=each(flakes, 5), play=[('random,4', once(5, 260))]),
    'nest': dict(frames=[chicks(True, False), chicks(False, True), chicks(True, True), chicks(False, False, True)],
                 play=[('random,4', [(0, 0), (1, 160), (0, 160), (1, 160), (2, 160), (None, 420)]), ('random,6', [(3, 0), (None, 130)])]),
    'fuji': dict(frames=steam(((224, 606, 0),), 80, 6, w=13), play=[('random,14', once(6, 240))]),
    'pyramid': dict(frames=each(peek, 4), play=[('random,14', [(0, 0), (1, 80), (2, 700), (3, 500), (2, 90), (3, 600), (None, 80)])]),
    'wheel': dict(how='whole', base=stand, frames=[spun(15 * k) for k in range(24)], play=[('always', loop(24, 200))]),
    'electric_fan': dict(how='whole', frames=[blades(30 * k) for k in range(3)], play=[('always', loop(3, 70))]),
    'pirate': dict(frames=[bulge(False), bulge(True)], play=[('random,8', [(0, 0), (1, 60), (0, 420), (None, 70)])]),
    'crab': dict(frames=[wink(6), wink(6, 12), wink(12), snip(1), snip(17)],
                 play=[('random,5', [(0, 0), (1, 60), (2, 120), (None, 70)]), ('random,9', [(4, 0), (None, 130), (4, 110), (None, 130), (3, 260), (None, 150)])]),
    'surstromming': dict(frames=each(ferment, 8), play=[('random,3', once(8, 170))]),
    # まつげを下ろし、行き過ぎて、少し戻して、据え付ける。目が灯るが、また吊り上げてやり直す
    'residence': dict(how='whole', base=build(None), frames=[*(build(y) for y in (-80, -55, -30, 10, -5, 0)), build(0, True), build(None, lamp=True), build(None, shut=True)],
                      play=[('always', [(0, 0), (1, 1800), (2, 400), (3, 400), (4, 900), (5, 900), (6, 700), (5, 3600), (4, 250), (2, 500), (1, 400), (0, 400)]),
                            ('random,3', [(7, 0), (None, 600), (7, 600), (None, 600)]), ('random,7', [(8, 0), (None, 160)])]),
}


def draw(item, k):
    """item の k 番目のコマを、お盆の座標で描く。k が None なら、動く所を抜いた本体。"""
    m = MOTIONS[item]
    whole = k is None or m.get('how') == 'whole'
    a.TRAYS['motion'] = [m['base'] if k is None else m['frames'][k]]
    if not whole or item in a.PLATELESS:
        a.PLATELESS.add('motion')
    try:
        a.draw(10, item='motion', layer='tray')
    finally:
        del a.TRAYS['motion']
        a.PLATELESS.discard('motion')


def changed(frame, still):
    """how が whole のコマ（RGBA の配列）を、静止画に重ねるとコマと同じ見た目になる絵に直す。静止画より透けた所は再現できないので、そのままにする。"""
    import numpy as np
    f, s = frame.astype(float), still.astype(float)
    fa, sa = f[..., 3:] / 255, s[..., 3:] / 255
    need = (np.abs(f - s).max(-1, keepdims=True) > 4) & (fa >= sa - 1e-6) & (fa > 0)
    al = np.where(sa < 1, (fa - sa) / np.maximum(1 - sa, 1e-6), 1)
    al = np.where(need, al, 0)
    col = np.where(al > 0, (f[..., :3] * fa - s[..., :3] * sa * (1 - al)) / np.maximum(al, 1e-6), 0)
    return np.concatenate([np.clip(np.round(col), 0, 255), np.round(al * 255)], -1).astype(np.uint8)


if __name__ == '__main__':
    import os
    import sys
    import tempfile
    import numpy as np
    from PIL import Image
    import claudia as c
    here = os.path.dirname(os.path.abspath(__file__))
    out_ = os.path.join(here, 'surfaces_motion')
    os.makedirs(out_, exist_ok=True)
    names = sys.argv[1:] or [*MOTIONS]
    with tempfile.TemporaryDirectory() as tmp:
        jobs = {}
        for n in names:
            for k in ('coat', 'still', *([None] if 'base' in MOTIONS[n] else []), *range(len(MOTIONS[n]['frames']))):
                c.start()
                if k == 'coat':
                    a.draw(10, item=None)
                elif k == 'still':
                    a.draw(10, item=n, layer='tray')
                else:
                    draw(n, k)
                jobs[n, k] = os.path.join(tmp, f'{n}_{k}.svg')
                with open(jobs[n, k], 'w', encoding='utf-8') as fp:
                    fp.write(svg())
        c.render(jobs.values())
        small = lambda p: np.array(Image.open(p[:-3] + 'png').convert('RGBA').resize((200, 300), Image.LANCZOS))
        for n in names:
            still = small(jobs[n, 'still'])
            tiles = []
            for k in ('still', *range(len(MOTIONS[n]['frames']))):
                im = Image.new('RGBA', (200, 300), '#dde4ea')
                im.alpha_composite(Image.fromarray(small(jobs[n, 'coat'])))
                im.alpha_composite(Image.fromarray(small(jobs[n, None]) if k != 'still' and (n, None) in jobs else still))
                if k != 'still':
                    fr = small(jobs[n, k])
                    im.alpha_composite(Image.fromarray(changed(fr, small(jobs[n, None]) if (n, None) in jobs else still) if MOTIONS[n].get('how') == 'whole' else fr))
                tiles.append(im.crop((4, 96, 88, 176)).resize((252, 240), Image.NEAREST).convert('RGB'))
            sheet = Image.new('RGB', (256 * len(tiles), 244), 'white')
            for i, t in enumerate(tiles):
                sheet.paste(t, (i * 256, 0))
            sheet.save(os.path.join(out_, f'{n}.png'))
