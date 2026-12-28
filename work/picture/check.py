"""画材の点検。着せ替えを足したり、work/surfaces_svg/ の関数を変えたりしたあとに実行する。

python work/picture/check.py

1. draw-picture.py の名前の表と、シェルの着せ替えの表（build_shell.py）を比べ、漏れと余りを挙げる
2. 表の名前を全部 1 度ずつ描いて、一覧の絵 out/check-*.png を作る（目で見る）
3. 早描き、自由帳の見本、効果、動く絵を 1 枚ずつ描く
どれかに失敗すると、終了コード 1 で終わる。
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out')
os.environ['PICTURE_DIR'] = OUT
spec = importlib.util.spec_from_file_location('draw_free', os.path.join(HERE, 'draw-free.py'))
df = importlib.util.module_from_spec(spec)
spec.loader.exec_module(df)
dp = df.dp
import build_shell  # noqa: E402
import surfaces  # noqa: E402

CELL_W, CELL_H, COLS = 200, 300, 9


def names():
    bad = []
    for title, mine, shell in (('OUTFITS', dp.OUTFITS, build_shell.OUTFITS), ('HATS', dp.HATS, build_shell.HATS), ('FANS', dp.FANS, build_shell.FANS),
                               ('BUTLERS', dp.BUTLERS, build_shell.BUTLER), ('TRAYS', dp.TRAYS, build_shell.TRAYS)):
        bad += [f'{title} に {k} がない（シェルにはある）' for k in shell if k not in mine]
        bad += [f'{title} の {k} は、シェルにない' for k in mine if k not in shell]
    bad += [f'FACES の {n} は、surfaces.py にない' for n in dp.FACES if n not in surfaces.SURFACES]
    return bad


def sheet(name, items):
    layers = []
    for i, (label, layer) in enumerate(items):
        x, y = (i % COLS + .5) * CELL_W, i // COLS * CELL_H
        layers.append({**layer, 'x': x, 'y': y + 140})
        layers.append({'text': label, 'x': x, 'y': y + 283, 'size': 19, 'font': 'gothic', 'color': '#3A2419'})
    rows = -(-len(items) // COLS)
    write(name, {'size': [COLS * CELL_W, rows * CELL_H], 'background': '#FAF5EA', 'layers': layers})


def write(name, scene):
    with open(os.path.join(OUT, name + '.json'), 'w', encoding='utf-8', newline='\n') as fp:
        json.dump(scene, fp, ensure_ascii=False, indent=1)


def run(args):
    p = subprocess.run([sys.executable, *args], cwd=HERE, capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
    return args[-1] if args[0].endswith('free.py') else 'draw-picture', p.returncode, (p.stdout + p.stderr).strip()


def main():
    os.makedirs(OUT, exist_ok=True)
    bad = names()
    lady = lambda **k: {'figure': 'claudia', 'height': 260, **k}
    servant = lambda **k: {'figure': 'anthony', 'height': 230, **k}
    sheet('check-claudia', [(k, lady(outfit=k)) for k in dp.OUTFITS] + [(k, lady(hat=k)) for k in dp.HATS] + [('glasses', lady(glasses=True))])
    sheet('check-face', [(f'face {k}', lady(face=k)) for k in df.FACES] + [(f'eyes {k}', lady(eyes=k)) for k in df.EYES])
    sheet('check-expression', [(f'brow {k}', lady(brow=k)) for k in df.BROWS] + [(f'mouth {k}', lady(mouth=k)) for k in df.MOUTHS] + [('simple', lady(simple=True))])
    sheet('check-anthony', [(k, servant(outfit=k)) for k in dp.BUTLERS] + [(f'face {k}', servant(face=k)) for k in df.BUTLER_FACES] + [('monocle', servant(monocle=True))])
    # 1 枚に描ける層は 100 までなので、扇とお盆は分ける
    sheet('check-fan', [(k, {'prop': k, 'height': 120}) for k in dp.FANS])
    sheet('check-tray', [(k, {'prop': k, 'height': 200}) for k in dp.TRAYS])
    art = [(f'{k}', {'wordart': '祝開店', 'style': k}) for k in df.wa.STYLES] + [(k, {'wordart': 'お茶会です', 'style': 'gold', 'shape': k, 'size': 62}) for k in df.wa.SHAPES] \
        + [(k, {'wordart': 'Tea 茶', 'style': 'blue', 'font': k}) for k in df.wa.FONTS]
    layers = []
    for i, (label, layer) in enumerate(art):
        x, y = (i % 5 + .5) * 380, i // 5 * 230
        layers += [{'size': 95, **layer, 'x': x, 'y': y + 95}, {'text': label, 'x': x, 'y': y + 205, 'size': 19, 'font': 'gothic', 'color': '#3A2419'}]
    write('check-wordart', {'size': [1900, -(-len(art) // 5) * 230], 'background': '#d8d4dc', 'layers': layers})
    # ロゴ。立ち絵と一緒に描いて、id が重なっていないかも見る
    write('check-logo', {'layers': [{'scene': 'night'}, lady(height=600, x=230, y=370), servant(height=380, x=470, y=480)]
                         + [{'logo': k, 'height': 330, 'x': 860, 'y': 210 + 300 * i} for i, k in enumerate(dp.LOGOS)]
                         + [{'logo': 'claudia', 'height': 150, 'x': 740 + 270 * i, 'y': 540, **k} for i, k in enumerate(({'sticker': 6}, {'rotate': -8, 'hue': 180}))]})
    shutil.copyfile(os.path.join(HERE, 'example.json'), os.path.join(OUT, 'check-example.json'))
    write('check-effect', {'layers': [{'scene': 'garden'}, lady(height=600)], 'effects': [{k: v} for k, (v, _) in df.EFFECTS.items()]})
    write('check-move', {'frames': 6, 'layers': [{'scene': 'snow'}, servant(rotate=[0, 360])]})
    scenes = ['check-claudia', 'check-face', 'check-expression', 'check-anthony', 'check-fan', 'check-tray', 'check-wordart', 'check-logo', 'check-example', 'check-effect', 'check-move']
    jobs = [['draw-free.py', n] for n in scenes] + [['draw-picture.py', '--name', 'check-quick', '--scene', 'study', '--tray', 'bonsai', '--logo', '--text', '点検']]
    with ThreadPoolExecutor(3) as pool:
        for name, code, said in pool.map(run, jobs):
            if code:
                bad.append(f'{name} が描けない: {said[-400:]}')
            else:
                print('ok', name)
    for b in bad:
        print('NG', b)
    print('一覧の絵:', OUT.replace('\\', '/') + '/check-*.png')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
