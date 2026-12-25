# -*- coding: utf-8 -*-
"""記事「工房のこぼれ話」の図、挿絵、顔アイコンを作る。

python make_figures.py で ../img/ に書き出す（Playwright と Chrome が要る）。
- 描き直しの途中の絵は ../drafts/（作業の記録に残っていたものの切り抜き。作り直せないので消さない）
- いまの絵は work/surfaces_svg/surfaces/ の SVG から取る。立ち絵を直しても、この記事の図は作り直さなくてよい
- 1 ドットは、シェルの大きさ（333x500）での 1 画素。SVG の座標では 1536/500
色は docs/design-system.md の表の値だけを使う。
"""
import base64
import io
import os

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..'))
REPO = os.path.normpath(os.path.join(ROOT, '..', '..'))
OUT, DRAFTS = os.path.join(ROOT, 'img'), os.path.join(ROOT, 'drafts')
SURF = os.path.join(REPO, 'work', 'surfaces_svg', 'surfaces')
DOT = 1536 / 500

CSS = '''*{margin:0;box-sizing:border-box}
body{background:#FAF5EA;color:#3A2419;font-family:"BIZ UDPMincho Medium","BIZ UDPMincho",serif;line-height:1.6}
.g{display:grid;gap:16px;padding:20px}.g figure{background:#F0E4CE;border-radius:10px;padding:12px;text-align:center}
.g img{width:100%;display:block;border-radius:4px;background:#FAF5EA}
.g b{display:block;font:600 19px "Yu Mincho",serif;margin-top:8px}.g span{display:block;font-size:15px;color:#6B4E3D}'''


def uri(im):
    if isinstance(im, str):
        im = Image.open(im)
    b = io.BytesIO()
    im.save(b, 'PNG')
    return 'data:image/png;base64,' + base64.b64encode(b.getvalue()).decode()


def draft(name):
    return uri(os.path.join(DRAFTS, name + '.webp'))


class Studio:
    def __init__(self, browser):
        self.b = browser

    def shot(self, html, w, h=100, scale=2, full=True, clear=False, js=None):
        g = self.b.new_page(viewport=dict(width=w, height=h), device_scale_factor=scale)
        g.set_content(html)
        if js:
            g.evaluate(js)
        im = Image.open(io.BytesIO(g.screenshot(full_page=full, omit_background=clear)))
        im.load()
        g.close()
        return im

    def svg(self, name, box, k, js=None):
        """SVG の一部（左上 x, y と幅、高さ）を k 倍で描く"""
        with open(os.path.join(SURF, name + '.svg'), encoding='utf-8') as fp:
            s = fp.read()
        x, y, w, h = box
        s = s.replace('width="1024" height="1536" viewBox="0 0 1024 1536"', f'width="{w * k}" height="{h * k}" viewBox="{x} {y} {w} {h}"', 1)
        return self.shot(f'<style>*{{margin:0}}svg{{display:block}}</style>{s}', round(w * k), round(h * k), 1, False, True, js).convert('RGBA')


def save(im, name):
    im.convert('RGB').save(os.path.join(OUT, name), quality=88, method=6)
    print('wrote', name, im.size)


def grid(st, name, cols, items, width=820):
    cells = ''.join(f'<figure><img src="{src}"><b>{t}</b><span>{s}</span></figure>' for src, t, s in items)
    save(st.shot(f'<style>{CSS}.g{{grid-template-columns:repeat({cols},1fr)}}</style><div class="g">{cells}</div>', width), name)


# ---- 目: 上まつげだけを外す。面の色と位置で見分ける（右の目の帯、筋、跳ね） ----
def lash_js(keep):
    """右の目の上まつげは、目元のいちばん最後に描く 2 組（跳ねと、帯とその筋）。二重の線（#B9785F）は残す"""
    return '''()=>{const all=[...document.querySelectorAll('svg path,svg ellipse,svg circle,svg rect')].filter(e=>!e.closest('defs')&&!e.closest('clipPath'));
 const v=document.querySelector('svg'),vb=v.viewBox.baseVal,k=v.getBoundingClientRect().width/vb.width;
 const hit=e=>{const r=e.getBoundingClientRect(),x=r.x/k+vb.x,w=r.width/k,y=r.y/k+vb.y,h=r.height/k,f=e.getAttribute('fill')||'';
  return x>510&&x+w<600&&y>345&&y+h<395&&(f==='#35201F'||f==='#94603A'||(f.startsWith('url')&&w>70))};
 let n=0;for(const e of all){const l=hit(e);n+=l;if(l!==%s)e.style.visibility='hidden'}return n}''' % ('true' if keep else 'false')


# ---- 挿絵: まつげの据え付け（表紙と、動く図で共用する） ----
W, H, K, FX, X0, Y0 = 1536, 864, 2.2, 400, 230, 150


def lattice(x0, y0, x1, y1, step, upright):
    """クレーンの塔と腕。二本の主材を斜め材でつなぐ"""
    s = ''
    if upright:
        s += f'<path d="M{x0} {y0}V{y1}M{x1} {y0}V{y1}" stroke-width="6"/>'
        for i, y in enumerate(range(y0, y1, step)):
            a, b = (x0, x1) if i % 2 else (x1, x0)
            s += f'<path d="M{a} {y}L{b} {y + step}M{x0} {y}H{x1}" stroke-width="3"/>'
    else:
        s += f'<path d="M{x0} {y0}H{x1}M{x0} {y1}H{x1}" stroke-width="6"/>'
        for i, x in enumerate(range(x0, x1, step)):
            a, b = (y0, y1) if i % 2 else (y1, y0)
            s += f'<path d="M{x} {a}L{x + step} {b}" stroke-width="3"/>'
    return s


def helmet_anthony():
    """10 番の姿に安全帽。ひれは帽子から突き抜ける"""
    im = Image.open(os.path.join(SURF, 'surface10.png')).convert('RGBA')
    x0, y0, x1, y1 = im.getbbox()
    top = im.crop((x0, y0, x1, y1))
    hat = Image.new('RGBA', top.size)
    d = ImageDraw.Draw(hat)
    a = top.getchannel('A')
    # ひれの付け根の高さは、上から見て幅が急に広がる所
    base = next(y for y in range(top.height) if sum(1 for v in a.crop((0, y, top.width, y + 1)).tobytes() if v > 128) > 130)
    row = [x for x in range(top.width) if a.getpixel((x, base + 105)) > 128]
    l, r = row[0] - 10, row[-1] + 10
    d.pieslice((l, base - 16, r, base + 226), 180, 360, fill='#E7D3A8', outline='#3A2419', width=6)
    d.rounded_rectangle((l - 22, base + 92, r + 22, base + 114), 11, fill='#E7D3A8', outline='#3A2419', width=6)
    c = (l + r) // 2
    d.rectangle((c - 26, base + 50, c + 26, base + 66), fill='#4F6B45')
    d.rectangle((c - 8, base + 32, c + 8, base + 84), fill='#4F6B45')
    fin = top.crop((0, 0, top.width, base + 6))
    top.alpha_composite(hat)
    top.alpha_composite(fin)
    return top


def scene(face, lash, anthony, pona, dy, say, reply):
    cx = FX + (555 - X0) * K        # 吊り荷の中心
    ends = [FX + (520 - X0) * K, FX + (589 - X0) * K]
    ly = (357 - Y0) * K + dy        # まつげの上の縁
    beam = ly - 74
    poles = ''.join(f'<path d="M{x} 210V864" stroke-width="9"/>' for x in (222, 486))
    return f'''<style>{CSS}body{{width:{W}px;height:{H}px;overflow:hidden;position:relative;
 background:#FAF5EA repeating-linear-gradient(0deg,#EEDFC2 0 1px,transparent 1px 32px);}}
 body::before{{content:"";position:absolute;inset:0;background:repeating-linear-gradient(90deg,#EEDFC2 0 1px,transparent 1px 32px)}}
 body>*{{position:absolute}}.say{{left:196px;top:170px;width:330px;background:#FAF5EA;border:3px solid #B98D4A;border-radius:12px;padding:12px 18px;font:600 34px/1.35 "Yu Mincho",serif}}
 .say small{{display:block;font:15px "BIZ UDPGothic";color:#6B4E3D}}.rep{{left:196px;top:716px;width:310px;background:#EEF2FA;color:#22263A;border:2px solid #A9B1C4;border-radius:10px;padding:8px 14px;font-size:21px;line-height:1.45}}</style>
<img src="{face}" style="left:{FX}px;top:0"><img src="{lash}" style="left:{FX}px;top:{dy:.2f}px">
<svg width="{W}" height="{H}" fill="none" stroke="#6B4E3D" stroke-linecap="round">
 <g stroke="#8C3B1F">{lattice(96, 100, 146, 864, 48, True)}{lattice(20, 58, 1500, 94, 40, False)}</g>
 <path d="M121 8L30 58M121 8L900 58M121 8V100" stroke="#3A2419" stroke-width="3"/>
 <rect x="150" y="98" width="58" height="50" rx="5" fill="#E7D3A8" stroke="#3A2419" stroke-width="4"/><rect x="172" y="106" width="28" height="22" fill="#D6DFF3" stroke="#3A2419" stroke-width="2"/>
 <rect x="24" y="92" width="52" height="58" fill="#6B4E3D" stroke="#3A2419" stroke-width="4"/>
 <rect x="{cx - 26}" y="90" width="52" height="16" rx="4" fill="#3A2419" stroke="none"/>
 <path d="M{cx - 8} 104V{beam - 24}M{cx + 8} 104V{beam - 24}" stroke="#3A2419" stroke-width="2.5"/>
 <circle cx="{cx}" cy="{beam - 20}" r="11" fill="#B4532F" stroke="#3A2419" stroke-width="3"/>
 <path d="M{ends[0]} {beam}L{cx} {beam - 12}L{ends[1]} {beam}" stroke="#3A2419" stroke-width="3"/>
 <rect x="{ends[0] - 14}" y="{beam}" width="{ends[1] - ends[0] + 28}" height="10" rx="3" fill="#B4532F" stroke="#3A2419" stroke-width="3"/>
 <path d="M{ends[0]} {beam + 10}V{ly + 18}M{ends[1]} {beam + 10}V{ly + 14}" stroke="#3A2419" stroke-width="2.5"/>
 <g stroke="#8A7560">{poles}</g><rect x="196" y="686" width="316" height="16" fill="#E3D2B3" stroke="#6B4E3D" stroke-width="3"/>
</svg>
<img src="{anthony}" style="left:250px;top:400px;height:288px">
<div class="say"><small><img src="{pona}" style="width:34px;vertical-align:middle;display:inline"> 監督（ぽな）</small>{say}</div>
<div class="rep">{reply}</div>'''


def crane(st):
    box = (X0, Y0, (W - FX) / K, H / K)
    face, lash = (uri(st.svg('surface00', box, K, lash_js(keep))) for keep in (False, True))
    anthony, pona = uri(helmet_anthony()), uri(os.path.join(OUT, 'face_pona_normal.png'))
    d = DOT * K
    shot = lambda dy, say, reply: st.shot(scene(face, lash, anthony, pona, dy * d, say, reply), W, H, 1, False).convert('RGB')
    hero = shot(-9, 'もうちょい下！', '風が出てまいりました。')
    hero.save(os.path.join(OUT, 'hero.jpg'), quality=90, optimize=True)
    low, one, half, back, stop, again = 'おろしてー！', 'あと 1 ドット！', 'あと半ドット！', 'もどーせー！', 'ストップ！', '……やっぱり、<br>あと半ドット'
    steps = [(-15, low, 'まつげ、まいります。', 500), (-12, low, 'まつげ、まいります。', 300), (-9, low, 'まつげ、まいります。', 300), (-6, low, 'まつげ、まいります。', 300),
             (-3, low, 'まつげ、まいります。', 500), (-1, one, '1 ドット、了解。', 1500), (-.5, half, '半ドット、了解。', 1500), (.7, back, '行き過ぎました。', 1500),
             (0, stop, '据え付け、完了です。', 1700), (0, again, 'お嬢様、運転士が泣いております。', 2200), (-5, low, 'まつげ、まいります。', 300), (-10, low, 'まつげ、まいります。', 300)]
    crop, size = (170, 120, 1330, 860), (928, 592)
    ims = [shot(*s[:3]).crop(crop).resize(size, Image.LANCZOS) for s in steps]
    ims[0].save(os.path.join(OUT, 'fig05_crane.webp'), save_all=True, append_images=ims[1:], duration=[s[3] for s in steps], loop=0, quality=86, method=6)
    save(ims[7], 'fig05_still.webp')
    print('wrote hero.jpg, fig05_crane.webp')


# ---- 据付図: 右の目を 8 倍で。方眼の 1 マスが、画面の 1 ドット ----
def plan(st):
    k, x0, y0, w, h, ox, oy = 8, 500, 332, 112, 90, 40, 76
    eye = uri(st.svg('surface00', (x0, y0, w, h), k))
    P = lambda x, y: (ox + (x - x0) * k, oy + (y - y0) * k)
    g, n = '', DOT * k
    i = 0
    while i * n < w * k:
        g += f'M{ox + i * n:.1f} {oy}v{h * k}'
        i += 1
    i = 0
    while i * n < h * k:
        g += f'M{ox} {oy + i * n:.1f}h{w * k}'
        i += 1
    notes = [((579.5, 355.5), 118, '一', '目尻の跳ね: 1.1 ドット', '0.75 で一度据えたが、足りず'),
             ((551, 351.5), 222, '二', '二重の線: まつげへ寄せる', '下げ過ぎに注意'),
             ((556.5, 390.6), 326, '三', '瞳の色の境: 1 ドット上げ', '下の照りに、わずかに重ねる'),
             ((566, 391), 430, '四', '下の照り: 白目へ少しはみ出す', '手が滑ったのではない'),
             ((552, 405), 534, '五', '下まぶた: 白目の端に固定', '瞳が動いても、つられないこと')]
    s = ''
    for (x, y), ty, num, t, sub in notes:
        a, b = P(x, y)
        s += (f'<path d="M{a:.0f} {b:.0f}L948 {ty}H976" fill="none" stroke="#B4532F" stroke-width="2.5"/><circle cx="{a:.0f}" cy="{b:.0f}" r="6" fill="#B4532F" stroke="#FAF5EA" stroke-width="2"/>'
              f'<text x="986" y="{ty + 8}" font-size="23" font-family="Yu Mincho" font-weight="600">{num}、{t}</text><text x="1022" y="{ty + 36}" font-size="18" fill="#6B4E3D">{sub}</text>')
    rows = [('図名', '令嬢目元据付図（右）'), ('方眼', '1 マス = 画面の 1 ドット'), ('公差', '半ドット'), ('製図', 'クローディア'), ('検図', 'ぽな')]
    tb = ''.join(f'<path d="M960 {604 + i * 38}H1380" stroke="#6B4E3D"/><text x="974" y="{631 + i * 38}" font-size="18" fill="#6B4E3D">{a}</text><text x="1040" y="{631 + i * 38}" font-size="20">{b}</text>' for i, (a, b) in enumerate(rows))
    html = f'''<style>{CSS}</style><svg width="1420" height="830" font-family="BIZ UDPMincho Medium,BIZ UDPMincho" fill="#3A2419">
<text x="40" y="50" font-size="30" font-family="Yu Mincho" font-weight="600" letter-spacing="3">第 1 号図　目元据付図</text>
<image href="{eye}" x="{ox}" y="{oy}" width="{w * k}" height="{h * k}"/><path d="{g}" stroke="#3456A8" stroke-opacity=".3" fill="none"/>
<rect x="{ox}" y="{oy}" width="{w * k}" height="{h * k}" fill="none" stroke="#3A2419" stroke-width="3"/>{s}
<rect x="960" y="604" width="420" height="190" fill="none" stroke="#3A2419" stroke-width="3"/><path d="M1028 604V794" stroke="#6B4E3D"/>{tb}
<g transform="translate(1296 736) rotate(-12)" fill="none" stroke="#9B2335" stroke-width="4"><rect x="-74" y="-30" width="148" height="60" rx="6"/><text x="0" y="12" font-size="32" fill="#9B2335" stroke="none" text-anchor="middle" font-family="Yu Mincho" font-weight="600" letter-spacing="4">再提出</text></g>
</svg>'''
    save(st.shot(html, 1420, 830, 1, False), 'fig06_plan.webp')


# ---- 顔アイコン。クローディアは金の輪、アンソニーは銀の輪 ----
def faces():
    def ring(src, box, name, inner, rim, bg):
        face = src.crop(box).resize((144, 144), Image.LANCZOS)
        base = Image.new('RGBA', face.size, bg)
        base.alpha_composite(face)
        mask = Image.new('L', (576, 576), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 575, 575), fill=255)
        out = Image.new('RGBA', face.size)
        out.paste(base, (0, 0), mask.resize(face.size, Image.LANCZOS))
        d = ImageDraw.Draw(out)
        d.ellipse((0, 0, 143, 143), outline=rim, width=2)
        d.ellipse((2, 2, 141, 141), outline=inner, width=4)
        out.save(os.path.join(OUT, f'face_{name}.png'), optimize=True)
    for name, n in dict(normal='00', shy='01', surprised='02', trouble='03', down='04', laugh='05', close='06', angry='07', cold='08', smile='25', smug='26', think='27').items():
        ring(Image.open(os.path.join(SURF, f'surface{n}.png')).convert('RGBA'), (316, 222, 670, 576), 'claudia_' + name, '#B98D4A', '#8C3B1F', '#FAF5EA')
    for name, n in dict(normal='10', wide='11', half='12').items():
        im = Image.open(os.path.join(SURF, f'surface{n}.png')).convert('RGBA')
        x0, y0, x1, _ = im.getbbox()
        w = x1 - x0
        ring(im, (int(x0 + w * .19), int(y0 + w * .09), int(x1 - w * .19), int(y0 + w * .71)), 'anthony_' + name, '#A9B1C4', '#262A3B', '#EEF2FA')


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', args=['--disable-gpu'])
        st = Studio(b)
        now = uri(st.svg('surface00', (262, 88, 480, 480), 2))
        iris = uri(st.svg('surface00', (378, 322, 232, 96), 5))
        grid(st, 'fig01_faces.webp', 3, [
            (draft('face1'), '一、初稿', '目が、顔からこぼれそう'), (draft('face2'), '二、ひと回り小さく', '編み込みは、ばっさり'),
            (draft('face3'), '三、作例に学ぶ', '前髪が鋭くなる'), (draft('face4'), '四、数字の刑', '% で詰めては戻す'),
            (draft('face5'), '五、赤線の指導', '耳も生える'), (now, '六、いまの姿', 'ここまで、ずっと同じ人物です')])
        grid(st, 'fig02_hands.webp', 2, [(draft('hand1'), '指摘の前', '手袋というより、餃子'), (draft('hand2'), '描き直し', '扇を、指で握れるように')], 680)
        grid(st, 'fig03_iris.webp', 2, [
            (draft('iris1'), '楕円', '「瞳が楕円に近すぎるので」'), (draft('iris2'), '赤線のとおりに直した図', '台形'),
            (draft('iris3'), '台形を直した図', '下側を増やす'), (iris, 'いま', 'ここへ来るまでに、さらに何度も')])
        grid(st, 'fig08_hill.webp', 2, [(draft('iris4'), '竣工（自称）', '谷。上下が逆さま'), (iris, '最終版', '山。上へふくらむ')])
        grid(st, 'fig04_profile.webp', 2, [
            (draft('chin1'), '顎令嬢', '顎が、前へ出ている'), (draft('chin2'), 'ふつう令嬢', '顎を引きました')], 680)
        grid(st, 'fig07_fan.webp', 3, [
            (draft('fan1'), '一度目', '刀の柄'), (draft('fan2'), '二度目', '鋸'), (draft('fan3'), '三度目', '扇')])
        crane(st)
        plan(st)
        b.close()
    faces()


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    main()
