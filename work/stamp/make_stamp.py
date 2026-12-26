"""スタンプ帳プラグイン用のスタンプ（封蝋）を描く。出力: ghost/master/stamp/<名前>.png（32x32、24bit PNG）

python work/stamp/make_stamp.py

左上 1px の色（羊皮紙）が、スタンプ帳の中で透明になる。色は docs/design-system.md の色見本から取る。
押すのは ghost/master/dic/normal/yaya_stampbook.dic。名前を変えるときは、そちらの StampBook.Seal も直す。
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'ghost/master/stamp'
S = 16                      # 描くときの倍率
PAPER = (250, 245, 234)     # 羊皮紙 vellum
SEALS = {
    'winter': (109, 31, 44),    # 封蝋 wine
    'spring': (155, 35, 53),    # しくじり の深い紅（薔薇）
    'summer': (30, 116, 121),   # 翠 brooch
    'autumn': (180, 83, 47),    # 赤土 clay
    'gold': (185, 141, 74),     # 古金 gold
}


def shade(color, k):
    """k > 0 で羊皮紙に、k < 0 で墨に寄せる"""
    to = PAPER if k > 0 else (31, 18, 24)
    return tuple(round(c + (t - c) * abs(k)) for c, t in zip(color, to))


def blob(cx, cy, r, wobble):
    """押しつぶされて縁がはみ出した蝋の形"""
    pts = []
    for i in range(240):
        a = math.tau * i / 240
        d = wobble * (math.sin(3 * a + 0.6) * 0.5 + math.sin(5 * a + 2.1) * 0.35 + math.sin(8 * a) * 0.15)
        pts.append(((cx + (r + d) * math.cos(a)) * S, (cy + (r + d) * math.sin(a)) * S))
    return pts


def circle(d, cx, cy, r, **kw):
    d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], **kw)


def seal(color):
    im = Image.new('RGB', (32 * S, 32 * S), PAPER)
    d = ImageDraw.Draw(im)
    d.polygon(blob(16, 16.2, 14.2, 1.3), fill=shade(color, -0.45))          # 厚みの影
    d.polygon(blob(16, 15.7, 13.8, 1.3), fill=color)
    d.polygon(blob(15.7, 15.3, 12.6, 1.0), fill=shade(color, 0.16))         # 盛り上がった縁
    circle(d, 16, 15.8, 10.4, fill=shade(color, -0.28))                     # 印の面の段差
    circle(d, 16.2, 16.1, 9.9, fill=color)
    light, dark = shade(color, 0.72), shade(color, -0.5)
    for dx, dy, c in ((0.5, 0.6, dark), (0, 0, light)):
        # 家の頭文字 C
        box = [(9.6 + dx) * S, (9.6 + dy) * S, (22.4 + dx) * S, (22.4 + dy) * S]
        d.arc(box, 48, 312, fill=c, width=round(3.0 * S))
        # C の口に、菱をひと粒
        x, y = 20.0 + dx, 16.0 + dy
        d.polygon([((x - 2.1) * S, y * S), (x * S, (y - 2.1) * S), ((x + 2.1) * S, y * S), (x * S, (y + 2.1) * S)], fill=c)
    d.arc([4.2 * S, 3.8 * S, 27.2 * S, 26.8 * S], 200, 262, fill=shade(color, 0.6), width=round(0.9 * S))   # つや
    out = im.resize((32, 32), Image.LANCZOS)
    out.putpixel((0, 0), PAPER)
    return out


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for name, color in SEALS.items():
        seal(color).save(OUT / f'{name}.png', optimize=True)
        print(OUT / f'{name}.png')
