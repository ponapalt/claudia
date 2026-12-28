"""早描き。二人が並んだ絵を 1 枚描いて、out/<名前>.png に置く（1200x675）。

python work/picture/draw-picture.py --name 1223-bonsai --scene study --face 26 --tray bonsai --text "盆栽の手入れは/執事の務め、ですって"

  --name     ファイル名（半角の小文字、数字、ハイフン。同じ名前があれば描き直す）
  --who      both（既定） / claudia / anthony
  --scene    背景（--list で一覧）
  --crop     full（全身、既定） / bust（上半身に寄る）
  --face     クローディアの表情の番号（GHOST.md の表。0〜9、25〜27）
  --outfit --hat --fan --glasses --no-tiara --no-rose          クローディアの装い
  --butler --tray --monocle --butler-face 10/11/12                アンソニーの装い
  --logo     絵の右にロゴ「悪役令嬢クローディア」（work/logo/）を入れる。--text と一緒なら、言葉はロゴの下
  --text     絵の右に入れる言葉（省ける）。/ で改行、3 行まで、1 行は全角 12 字まで
  --list     選べる名前の一覧だけを出す

絵は work/surfaces_svg/ の描画スクリプトで描く（読むだけ）。決まった名前の選択肢だけを受け付ける（SVG や HTML は受け取らない）。
置き場は、環境変数 PICTURE_DIR で変えられる。
下の名前の表は、着せ替えを足したら書き足す（手順は README.md の「着せ替えを足したとき」。check.py が漏れを見つける）。
肌着姿（base、body）は、選べる名前に入れない。
"""
import argparse
import html
import os
import random
import re
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True
for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__))
STOCK = os.path.abspath(os.environ.get('PICTURE_DIR') or os.path.join(HERE, 'out'))  # 場面の JSON を読み、絵を書き出すフォルダ
REPO = os.path.normpath(os.path.join(HERE, '..', '..'))
W, H = 1200, 675

FACES = {0: '素（微笑）', 1: '照れ', 2: '驚き', 3: '困り顔', 4: '落胆', 5: '高笑い', 6: '目閉じ', 7: '不機嫌', 8: '冷笑（扇で口元を隠す）',
         9: '照れ怒り', 25: 'にっこり', 26: 'したり顔', 27: '考え中（閉じた扇を口元に）'}
OUTFITS = {'dress': 'ドレス（いつもの）', 'gerbera': 'ガーベラ', 'furisode': '振袖', 'santa': 'サンタ', 'witch': '魔女', 'maid': 'メイド服',
           'juni': '十二単', 'saint': '聖女', 'military': '軍服'}
HATS = {'santa': 'サンタ帽', 'witch': '魔女帽', 'brim': 'ホワイトブリム', 'mobcap': 'メイドキャップ', 'cat': '猫耳', 'dog': '犬耳',
        'straw': '麦わら帽子', 'wimple': 'ウィンプル', 'peaked': '軍帽'}
FANS = {'western': '洋扇（いつもの）', 'sensu': '和扇', 'icho': 'イチョウ', 'staff': '魔法の杖', 'stick': '魔女っ子ステッキ',
        'crowbar': 'バールのようなもの', 'spanner': 'スパナ', 'tongs': 'トング', 'harisen': 'ハリセン', 'hotate': 'ホタテ貝', 'pizza': 'ピザ',
        'cards': 'トランプ', 'shower': 'シャワーヘッド', 'peacock': 'クジャクの尾羽', 'protractor': '分度器', 'knife': '十徳ナイフ', 'fountain': '噴水', 'plunger': 'ラバーカップ', 'shamoji': 'しゃもじ', 'roller': 'ペイントローラー', 'paddle': '卓球ラケット', 'maracas': 'マラカス', 'vane': '風見鶏'}
BUTLERS = {'tailcoat': '燕尾服（いつもの）', 'white': '白燕尾', 'lab': '白衣', 'haori': '羽織袴', 'reindeer': 'トナカイ', 'hina': 'お内裏様',
           'monk': '修道士服', 'battle': 'バトルジャケット', 'ghost': 'おばけ', 'swan': '白鳥', 'gown': 'お嬢様ドレス'}
TRAYS = {'tea': '紅茶とクッキー（いつもの）', 'cake': 'ショートケーキ', 'lunch': 'お子様ランチ', 'takoyaki': 'たこ焼き', 'bonsai': '盆栽', 'bomb': '爆弾',
         'server': 'サーバー', 'kagamimochi': '鏡餅', 'pumpkin': 'かぼちゃ', 'kadomatsu': '門松', 'runway': '滑走路', 'carrier': '現代の飛行甲板',
         'old_carrier': '戦時中の飛行甲板', 'tubes': '試験管', 'yakiimo': '焼き芋', 'bonfire': '焚き火',
         'rocket': 'ロケット', 'spamon': 'スパモン（空飛ぶスパゲティ）', 'object_x': '物体X（料理の失敗作。モザイク付き）',
         'pins': 'ボウリングのピン', 'gold': '金の延べ棒', 'snowman': '雪だるま', 'nest': '鳥の巣', 'fuji': '富士山', 'pyramid': 'ピラミッド', 'wheel': '観覧車', 'electric_fan': '扇風機', 'pirate': '樽の海賊', 'crab': '見覚えのあるカニ', 'surstromming': 'シュールストレミング（蓋の開いた缶）', 'residence': '建設中の別邸（クローディアの顔をした建物と、頭から生えたタワークレーン）'}
SCENES = {'day': '昼の茶会（羊皮紙の地）', 'night': '夜会（黒葡萄色の地）', 'snow': '雪の降る窓辺', 'garden': '白薔薇の庭', 'study': '本棚のある書斎',
          'stars': '星空のバルコニー'}
LOGOS = {'claudia': '「悪役令嬢クローディア」のロゴ（work/logo/logo.svg）'}
LOGO_FILES = {'claudia': os.path.join(REPO, 'work', 'logo', 'logo.svg')}
DARK = {'night', 'snow', 'study', 'stars'}

BROWSERS = [os.path.join(os.environ.get(v, ''), p) for v in ('ProgramFiles', 'ProgramFiles(x86)', 'LOCALAPPDATA')
            for p in (r'Google\Chrome\Application\chrome.exe', r'Microsoft\Edge\Application\msedge.exe')]


def listing():
    print('--logo（自由帳では "logo": 名前）\n' + '\n'.join(f'  {k}: {v}' for k, v in LOGOS.items()))
    for title, d in (('--scene', SCENES), ('--face', FACES), ('--outfit', OUTFITS), ('--hat', HATS), ('--fan', FANS), ('--butler', BUTLERS), ('--tray', TRAYS)):
        print(title + '\n' + '\n'.join(f'  {k}: {v}' for k, v in d.items()))


def rect(x, y, w, h, fill, extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def rose(x, y, r):
    turns = ''.join(f'<circle cx="{x + r * dx:.1f}" cy="{y + r * dy:.1f}" r="{r * k:.1f}" fill="#FAF5EA" stroke="#8C3B1F" stroke-opacity=".35" stroke-width="1.5"/>'
                    for dx, dy, k in ((-.45, -.1, .62), (.45, -.1, .62), (0, -.45, .62), (-.28, .38, .62), (.28, .38, .62), (0, 0, .5), (.05, -.03, .26)))
    leaf = f'<ellipse cx="{x + r * 1.05:.1f}" cy="{y + r * .75:.1f}" rx="{r * .6:.1f}" ry="{r * .28:.1f}" fill="#3F5A3A" transform="rotate(35 {x + r * 1.05:.1f} {y + r * .75:.1f})"/>'
    return leaf + turns


def cloud(x, y, k):
    return ''.join(f'<ellipse cx="{x + dx * k:.0f}" cy="{y + dy * k:.0f}" rx="{rx * k:.0f}" ry="{ry * k:.0f}" fill="#FAF5EA"/>'
                   for dx, dy, rx, ry in ((0, 0, 120, 20), (-45, -14, 48, 26), (15, -26, 58, 36), (68, -10, 42, 22)))


def scene(name, rnd, mid):
    if name == 'day':
        return rect(0, 0, W, H, 'url(#vellum)') + f'<ellipse cx="{mid:.0f}" cy="640" rx="430" ry="26" fill="#3A2419" opacity=".08"/>'
    if name == 'night':
        return rect(0, 0, W, H, '#1F1218') + rect(0, 0, W, H, 'url(#clay)')
    if name == 'snow':
        flakes = ''.join(f'<circle cx="{rnd.uniform(90, 850):.0f}" cy="{rnd.uniform(50, 500):.0f}" r="{rnd.uniform(1.5, 4.5):.1f}" fill="#F3E6D0" opacity="{rnd.uniform(.4, .9):.2f}"/>' for _ in range(110))
        hill = '<path d="M80 440Q280 370 470 430T860 400V520H80Z" fill="#B9C3DC"/><path d="M80 480Q330 430 560 475T860 455V520H80Z" fill="#D6DFF3"/>'
        bars = ''.join(rect(x, 40, 10, 480, '#6B4E3D') for x in (330, 600)) + rect(80, 270, 780, 10, '#6B4E3D')
        curtain = ''.join(f'<path d="M{a} 20H{b}Q{c_} 300 {d} 560H{a}Z" fill="#6D1F2C"/><path d="M{(a * 2 + b) / 3:.0f} 20Q{(a * 2 + c_) / 3:.0f} 300 {(a * 2 + d) / 3:.0f} 560" fill="none" stroke="#4A141E" stroke-width="5"/>' for a, b, c_, d in ((40, 190, 170, 95), (900, 750, 770, 845)))
        return (rect(0, 0, W, H, '#2E1A22') + rect(80, 40, 780, 480, 'url(#dusk)') + hill + flakes + bars
                + rect(74, 34, 792, 492, 'none', 'stroke="#6B4E3D" stroke-width="14"') + curtain + rect(50, 520, 840, 22, '#8A7560') + rect(0, 600, W, 75, '#1F1218'))
    if name == 'garden':
        hedge = ''.join(f'<circle cx="{x}" cy="{rnd.uniform(395, 425):.0f}" r="62" fill="#5E7A54"/>' for x in range(-20, W + 60, 62))
        blooms = ''.join(rose(x + rnd.uniform(-14, 14), rnd.uniform(395, 520), rnd.uniform(15, 24)) for x in range(40, W, 74))
        return (rect(0, 0, W, H, 'url(#morning)') + '<g opacity=".8">' + cloud(200, 150, 1) + cloud(960, 110, 1.25) + '</g>'
                + hedge + rect(0, 410, W, 160, '#5E7A54') + blooms + '<path d="M0 560H1200V675H0Z" fill="#E3D2B3"/><path d="M0 560H1200" stroke="#8A7560" stroke-width="3"/>')
    if name == 'study':
        spines = ['#6D1F2C', '#8C3B1F', '#4F6B45', '#3A4668', '#8A7560', '#4A2E36', '#B4532F']
        s = rect(0, 0, W, H, '#2E1A22')
        for row in range(4):
            y, x = 20 + row * 142, 24
            s += rect(0, y + 122, W, 14, '#6B4E3D')
            while x < W - 40:
                w, h = rnd.randint(18, 38), rnd.randint(84, 114)
                if rnd.random() < .9:
                    s += rect(x, y + 122 - h, w, h, rnd.choice(spines), 'rx="2"') + rect(x, y + 122 - h + 14, w, 3, '#B98D4A', 'opacity=".6"')
                x += w + 2
        return s + rect(0, 0, W, 588, '#1F1218', 'opacity=".45"') + rect(0, 588, W, 87, '#1F1218')
    stars = ''.join(f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(0, 430):.0f}" r="{rnd.uniform(.8, 2.4):.1f}" fill="#F3E6D0" opacity="{rnd.uniform(.4, 1):.2f}"/>' for _ in range(170))
    posts = ''.join(f'<path d="M{x - 7} 470C{x - 7} 500 {x - 17} 520 {x - 17} 548S{x - 9} 580 {x - 11} 600H{x + 11}C{x + 9} 580 {x + 17} 576 {x + 17} 548S{x + 7} 500 {x + 7} 470Z" fill="#8A7560"/>' for x in range(20, W, 58))
    return (rect(0, 0, W, H, 'url(#deep)') + stars + '<path d="M752 78A46 46 0 1 1 729 142A41 41 0 1 0 752 78Z" fill="#F0E4CE"/>'
            + posts + rect(0, 452, W, 20, '#B8A48C') + rect(0, 598, W, 77, '#4A2E36'))


GRADIENTS = ('<linearGradient id="vellum" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FAF5EA"/><stop offset="1" stop-color="#F0E4CE"/></linearGradient>'
             '<radialGradient id="clay" cx=".36" cy=".55" r=".5"><stop offset="0" stop-color="#B4532F" stop-opacity=".2"/><stop offset="1" stop-color="#B4532F" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="dusk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#22263A"/><stop offset="1" stop-color="#7F8DB5"/></linearGradient>'
             '<linearGradient id="morning" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#BFD0EC"/><stop offset="1" stop-color="#FAF5EA"/></linearGradient>'
             '<linearGradient id="deep" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#161B30"/><stop offset="1" stop-color="#4A4668"/></linearGradient>')


def logo(name):
    """ロゴの (viewBox, 中身)。立ち絵と同じ道具（pen.py）で描いてあって id が重なるので、頭に名前を付ける。"""
    with open(LOGO_FILES[name], encoding='utf-8') as fp:
        head, body = re.fullmatch(r'(<svg [^>]*>)(.*)</svg>\s*', fp.read(), re.S).groups()
    body = re.sub(r'<title>.*?</title>', '', body, flags=re.S)
    body = re.sub(r'(\bid="|url\(#|href="#)', rf'\g<1>logo-{name}-', body)
    return [float(v) for v in re.search(r'viewBox="([^"]+)"', head).group(1).split()], body


def words(lines, dark, y=338):
    ink, line = ('#F3E6D0', '#C9A15E') if dark else ('#3A2419', '#B98D4A')
    x, step = 985, 50
    y -= step * (len(lines) - 1) / 2
    card = rect(800, y - 78, 370, step * (len(lines) - 1) + 150, '#1F1218' if dark else '#FAF5EA', 'rx="10" opacity=".82"')
    s = card + f'<path d="M860 {y - 46:.0f}H1110" stroke="{line}"/><path d="M{x - 8} {y - 46:.0f}l8 -5l8 5l-8 5Z" fill="{line}"/>'
    for i, t in enumerate(lines):
        s += (f'<text x="{x}" y="{y + i * step + 10:.0f}" text-anchor="middle" font-family="\'Yu Mincho Demibold\',\'Yu Mincho\',\'BIZ UDPMincho\',serif" font-weight="600" '
              f'font-size="27" fill="{ink}">{html.escape(t)}</text>')
    return s


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--name')
    p.add_argument('--who', choices=['both', 'claudia', 'anthony'], default='both')
    p.add_argument('--scene', choices=SCENES, default='day')
    p.add_argument('--crop', choices=['full', 'bust'], default='full')
    p.add_argument('--face', type=int, choices=FACES, default=0)
    p.add_argument('--outfit', choices=OUTFITS, default='dress')
    p.add_argument('--hat', choices=HATS)
    p.add_argument('--fan', choices=FANS, default='western')
    p.add_argument('--glasses', action='store_true')
    p.add_argument('--no-tiara', action='store_true')
    p.add_argument('--no-rose', action='store_true')
    p.add_argument('--butler', choices=BUTLERS, default='tailcoat')
    p.add_argument('--tray', choices=TRAYS, default='tea')
    p.add_argument('--monocle', action='store_true')
    p.add_argument('--butler-face', type=int, choices=[10, 11, 12], default=10)
    p.add_argument('--logo', action='store_true')
    p.add_argument('--text', default='')
    p.add_argument('--list', action='store_true')
    o = p.parse_args()
    if o.list:
        return listing()
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,39}', o.name or ''):
        p.error('--name は半角の小文字、数字、ハイフンで 40 字まで')
    lines = [t.strip() for t in o.text.split('/') if t.strip()]
    if len(lines) > 3 or any(len(t) > 12 for t in lines):
        p.error('--text は / 区切りで 3 行まで、1 行 12 字まで')

    sys.path.insert(0, os.path.join(REPO, 'work', 'surfaces_svg'))
    import pen
    import claudia as c
    import surfaces
    import anthony as a
    import butler  # noqa: F401  執事服を足す
    import trays  # noqa: F401  お盆の上の物を足す

    # 1 枚の SVG に二人を描く。id が重ならないように、c.start() は 1 回だけ
    c.start()
    both = o.who == 'both'
    side = bool(lines or o.logo)  # 右に言葉かロゴを置く
    mid = 450 if side else W / 2

    def place(cx, height, view, draw):
        x, y, w, h = view
        width = height * w / h
        pen.emit(f'<svg x="{cx - width / 2:.0f}" y="{H - height:.0f}" width="{width:.0f}" height="{height:.0f}" viewBox="{x} {y} {w} {h}">')
        draw()
        pen.emit('</svg>')

    def lady():
        c.draw(o.outfit, dict(surfaces.SURFACES[o.face], hat=o.hat, tiara=not (o.no_tiara or o.hat), rose=not o.no_rose, glasses=o.glasses, item=o.fan))

    def servant():
        a.draw(o.butler_face, o.butler, o.tray, glass=o.monocle)

    full = o.crop == 'full'
    if o.who != 'anthony':
        place(225 if both and side and not full else mid - (165 if both else 0), 660 if full else 675, (0, 0, 1024, 1536) if full else (0, 60, 1024, 900), lady)
    if o.who != 'claudia':
        if both:
            place(598 if side and not full else mid + (165 if full else 225), 400 if full else 520, (0, 0, 1024, 1536) if full else (0, 130, 1024, 1070), servant)
        else:
            place(mid, 640, (0, 0, 1024, 1536) if full else (0, 130, 1024, 1070), servant)
    figures = '\n'.join(pen.out)
    if o.logo:
        (x, y, w, h), body = logo('claudia')
        wide = 380
        high = wide * h / w
        figures += f'<svg x="{980 - wide / 2:.0f}" y="{(215 if lines else 330) - high / 2:.0f}" width="{wide}" height="{high:.0f}" viewBox="{x} {y} {w} {h}">{body}</svg>'

    rnd = random.Random(o.name)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}"><defs>{GRADIENTS}{"".join(pen.defs)}</defs>'
           + scene(o.scene, rnd, mid)
           + ''.join(rect(m, m, W - 2 * m, H - 2 * m, 'none', f'stroke="{"#C9A15E" if o.scene in DARK else "#B98D4A"}"') for m in (12.5, 18.5))
           + figures + (words(lines, o.scene in DARK, 470 if o.logo else 338) if lines else '') + '</svg>')

    browser = next((b for b in BROWSERS if os.path.isfile(b)), None)
    if not browser:
        sys.exit('Chrome も Edge も見つからない')
    os.makedirs(STOCK, exist_ok=True)
    png = os.path.join(STOCK, o.name + '.png')
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        page, shot = os.path.join(tmp, 'page.html'), os.path.join(tmp, 'shot.png')
        with open(page, 'w', encoding='utf-8') as fp:
            fp.write('<!DOCTYPE html><meta charset="utf-8"><style>*{margin:0}svg{display:block}body{overflow:hidden}</style>' + svg)
        subprocess.run([browser, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', f'--window-size={W},{H}',
                        '--user-data-dir=' + os.path.join(tmp, 'user'), '--screenshot=' + shot, 'file:///' + page.replace('\\', '/')],
                       check=True, timeout=120, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        from PIL import Image
        im = Image.open(shot).convert('RGB')
        if im.size != (W, H):
            sys.exit(f'大きさが違う: {im.size}')
        im.save(png, optimize=True)
    print('描いた:', png.replace('\\', '/'))


if __name__ == '__main__':
    main()
