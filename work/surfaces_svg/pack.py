"""parts/ の 1 枚ずつの画像を、種類ごとに 1 枚にまとめて、シェル shell/master/ を作る。描くほう（build_shell.py）とは独立した工程。

python pack.py                 parts/ をまとめて shell/master/ に書く
python pack.py --split         逆に、shell/master/ から parts/ を戻す（描き直さないので、画素は変わらない）
python pack.py --split 名前... その画像だけを取り出す（例: dress_0、fan_sensu、tray_crab）。--out で置き場を変えられる

- parts/ は、まとめる前のシェル。<種類>_<姿の番号>.png と tray_<種類>_move<コマ>.png が 1 枚ずつあり、surfaces.txt の element は「ファイル名,X,Y」だけ。
  コミットしない（build_shell.py か --split で作れる）
- まとめた画像は <種類>.png と tray_<種類>_move.png。描いてある範囲だけを切り、姿やコマの順に横へ並べる。surfaces.txt では --clipping で切り出す。
  種類に 1 枚しか無いもの、立ち絵（surface*）、表情のパーツ（*_eyes*）は、まとめずにそのまま写す
- 並べた位置は pack.json に書く（コミットする）。ほかの道具は、load('dress_0') で 1 枚ずつ読める
- surfaces.txt に負の座標を書くと、SSP がシェルの全部のサーフェスの上に余白を足す。parts/ の側では書いてよく、ここで、はみ出す透明な所を切り落として 0 に直す
"""
import argparse
import collections
import functools
import glob
import hashlib
import json
import os
import re
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = os.path.join(HERE, 'parts')
SHELL = os.path.normpath(os.path.join(HERE, '..', '..', 'shell', 'master'))
INDEX = os.path.join(HERE, 'pack.json')
STAMP = os.path.join(PARTS, 'stamp.txt')  # parts/ が、どのシェルから続いているか
W, H = 333, 500
OTHERS = ('thumbnail',)  # shell/master/ にある、立ち絵ではない画像
ELEMENT = re.compile(r'^(element\d+,\w+),([^,\n]+)\.png,(-?\d+),(-?\d+)(?:,--clipping,(\d+),(\d+),(\d+),(\d+))?$', re.M)


def names(folder):
    return sorted(n for n in (os.path.basename(p)[:-4] for p in glob.glob(os.path.join(folder, '*.png'))) if n not in OTHERS)


def kind(name):
    """まとめ先の名前と、並べる順。まとめないものは None。"""
    m = re.fullmatch(r'(.+_move)(\d+)|(.+)_(\d+)', name)
    if not m or name.startswith('surface') or '_eyes' in name:
        return None
    return (m[1], int(m[2])) if m[1] else (m[3], int(m[4]))


def picture(folder, name):
    with Image.open(os.path.join(folder, name + '.png')) as im:
        return im.convert('RGBA')


def index():
    """まとめた画像 → {元の名前: [左, 幅, 高さ, 置く X, 置く Y]}"""
    with open(INDEX, encoding='utf-8') as fp:
        return json.load(fp)


@functools.lru_cache(None)
def places():
    return {n: (sheet, at) for sheet, cells in index().items() for n, at in cells.items()}


@functools.lru_cache(8)
def opened(sheet):
    return picture(SHELL, sheet)


def load(name):
    """まとめる前の名前の画像を、shell/master/ から取り出して、立ち絵の大きさで返す。まとめていない画像も読める。"""
    full = Image.new('RGBA', (W, H))
    if name in places():
        sheet, (left, w, h, x, y) = places()[name]
        full.paste(opened(sheet).crop((left, 0, left + w, h)), (x, y))
    else:
        full.paste(picture(SHELL, name), (0, 0))
    return full


def mark():
    """シェルの今の中身を表す値。使わなくなって残っている画像は数えない（あとで消しても変わらない）。"""
    h = hashlib.md5()
    text = os.path.join(SHELL, 'surfaces.txt')
    used = {m[2] for m in ELEMENT.finditer(read(text))}
    for p in [text, INDEX, *(os.path.join(SHELL, n + '.png') for n in names(SHELL) if n in used or n.startswith('surface'))]:
        with open(p, 'rb') as fp:
            h.update(hashlib.md5(fp.read()).digest())
    return h.hexdigest()


def stamp():
    with open(STAMP, 'w', encoding='utf-8', newline='\n') as fp:
        fp.write(mark() + '\n')


def read(path):
    with open(path, encoding='utf-8', newline='') as fp:
        return fp.read()


def write(path, text):
    with open(path, 'w', encoding='utf-8', newline='\n') as fp:
        fp.write(text)


# ---------------------------------------------------------------- まとめる
def put(name, im):
    """シェルに画像を書く。絵が変わらなければファイルに触らず、圧縮の違いだけで利用者に更新させない。"""
    path = os.path.join(SHELL, name + '.png')
    if os.path.exists(path):
        old = picture(SHELL, name)
        if old.size == im.size and old.tobytes() == im.tobytes():
            return
    im.save(path, optimize=True)


def pack(force=False):
    source = os.path.join(PARTS, 'surfaces.txt')
    if not os.path.exists(source):
        raise SystemExit('parts/ が無い。先に python pack.py --split か python build_shell.py を実行する')
    if not force and os.path.exists(STAMP) and read(STAMP).strip() != mark():
        raise SystemExit('parts/ を作ったあとに shell/master/ が変わっている。--split で作り直すか、parts/ のほうが正しいなら --force を付ける')
    groups = collections.defaultdict(list)
    for n in names(PARTS):
        if kind(n):
            groups[kind(n)[0]].append(n)
    groups = {k: sorted(v, key=lambda n: kind(n)[1]) for k, v in sorted(groups.items()) if len(v) > 1}
    alone = [n for n in names(PARTS) if n not in {n for v in groups.values() for n in v}]
    assert not set(groups) & set(alone), '同じ名前の画像がある'

    def join(item):
        sheet, members = item
        ims = [picture(PARTS, n) for n in members]
        boxes = [im.getchannel('A').getbbox() for im in ims]
        out = Image.new('RGBA', (sum(b[2] - b[0] for b in boxes), max(b[3] - b[1] for b in boxes)))
        cells, left = {}, 0
        for n, im, (x0, y0, x1, y1) in zip(members, ims, boxes):
            out.paste(im.crop((x0, y0, x1, y1)), (left, 0))
            cells[n] = [left, x1 - x0, y1 - y0, x0, y0]
            left += x1 - x0
        put(sheet, out)
        return sheet, cells

    def copy(n):
        im = picture(PARTS, n)
        put(n, im)
        return n, im

    with ThreadPoolExecutor(6) as ex:
        table = dict(ex.map(join, groups.items()))
        plain = dict(ex.map(copy, alone))
    where = {n: (sheet, at) for sheet, cells in table.items() for n, at in cells.items()}

    def element(m):
        head, n, dx, dy = m[1], m[2], int(m[3]), int(m[4])
        assert m[5] is None, f'parts/ の surfaces.txt に --clipping は書かない: {m[0]}'
        if n in where:
            sheet, (left, w, h, x, y) = where[n]
            x, y = x + dx, y + dy
            assert x >= 0 and y >= 0, f'{n} を ({dx}, {dy}) ずらすと、絵が画面の外に出る'
            return f'{head},{sheet}.png,{x},{y},--clipping,{left},0,{left + w},{h}'
        if dx >= 0 and dy >= 0:
            return m[0]
        im = plain[n]
        x0, y0, *_ = im.getchannel('A').getbbox()
        cx, cy = max(0, -dx), max(0, -dy)
        assert x0 >= cx and y0 >= cy, f'{n} を ({dx}, {dy}) ずらすと、絵が画面の外に出る'
        return f'{head},{n}.png,{max(0, dx)},{max(0, dy)},--clipping,{cx},{cy},{im.width},{im.height}'

    write(os.path.join(SHELL, 'surfaces.txt'), ELEMENT.sub(element, read(source)))
    write(INDEX, '{\n' + ',\n'.join(f'"{s}": {json.dumps(c)}' for s, c in table.items()) + '\n}\n')
    places.cache_clear()
    opened.cache_clear()
    stamp()
    print(f'{len(names(PARTS))} 枚 → {len(table) + len(alone)} 枚')
    stale = [n for n in names(SHELL) if n not in table and n not in plain]
    if stale:
        print('もう使わない画像が shell/master/ にある。消して、公開済みなら delete.txt に足す:', *stale, sep='\n  ')


# ---------------------------------------------------------------- 戻す
def wanted(name, only):
    """only（名前か、その頭）に当てはまるか。None なら全部。"""
    return only is None or any(name == o or name.startswith(o + '_') or name.startswith(o + '_move') or re.fullmatch(re.escape(o) + r'\d+', name) for o in only)


def split(only=None, out=PARTS):
    os.makedirs(out, exist_ok=True)
    table = index()
    todo = [n for n in [*places(), *(n for n in names(SHELL) if n not in table)] if wanted(n, only)]
    if not todo:
        raise SystemExit('その名前の画像は無い: ' + ' '.join(only))
    for n in names(out) if only is None else ():
        os.remove(os.path.join(out, n + '.png'))
    for n in todo:
        if n in places():
            im = load(n)
            _, _, x1, y1 = im.getchannel('A').getbbox()
            im.crop((0, 0, x1, y1)).save(os.path.join(out, n + '.png'))
        else:
            with open(os.path.join(SHELL, n + '.png'), 'rb') as a, open(os.path.join(out, n + '.png'), 'wb') as b:
                b.write(a.read())
    if only is None:
        cell = {(sheet, left): (n, x, y) for sheet, cells in table.items() for n, (left, w, h, x, y) in cells.items()}

        def element(m):
            head, n, x, y = m[1], m[2], int(m[3]), int(m[4])
            if m[5] is None:
                return m[0]
            left, top = int(m[5]), int(m[6])
            if n in table:
                n, x0, y0 = cell[n, left]
                return f'{head},{n}.png,{x - x0},{y - y0}'
            return f'{head},{n}.png,{x - left},{y - top}'

        write(os.path.join(out, 'surfaces.txt'), ELEMENT.sub(element, read(os.path.join(SHELL, 'surfaces.txt'))))
        if out == PARTS:
            stamp()
    print(f'{len(todo)} 枚を {out} に出した')


if __name__ == '__main__':
    p = argparse.ArgumentParser(description='1 枚ずつの画像を種類ごとにまとめて、シェルを作る')
    p.add_argument('--split', nargs='*', metavar='名前', help='逆に、まとめた画像から 1 枚ずつを戻す')
    p.add_argument('--out', default=PARTS, help='--split の置き場（既定は parts/）')
    p.add_argument('--force', action='store_true', help='shell/master/ が変わっていても、parts/ で上書きする')
    o = p.parse_args()
    if o.split is None:
        pack(o.force)
    else:
        split(o.split or None, os.path.abspath(o.out))
