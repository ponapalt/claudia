# -*- coding: utf-8 -*-
"""記事「悪役令嬢Claudia様のススメ」の図と挿絵を作る。

python make_figures.py            ../img/ に全部書き出す（Playwright と Chrome が要る）
python make_figures.py 01 06      番号を選んで書き出す

- 立ち絵は work/surfaces_svg/surfaces/ の SVG から、緞帳は site/img/stage.webp から取る
- 書体は Windows の標準（BIZ UD 明朝・ゴシック、游明朝、Palatino Linotype）だけを使う
- 大きさは幅 960px で組み、2 倍で書き出す。スマートフォンで読めるよう、字は 24px より小さくしない（注記を除く）
- 04 は画面の再現図、06 は紹介ページの吹き出しの台詞をもとに描き起こしたもの
色は docs/design-system.md の表の値だけを使う。
"""
import os
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[1]
OUT = ROOT / 'img'
SURF = REPO / 'work' / 'surfaces_svg' / 'surfaces'
SV = SURF.as_uri() + '/surface%s.svg'
STAGE = (REPO / 'site' / 'img' / 'stage.webp').as_uri()

CSS = '''*{box-sizing:border-box;margin:0;padding:0}
body{width:960px;font-family:"BIZ UDMincho","BIZ UDPMincho",serif;color:#3A2419;font-size:28px;line-height:1.55;background:#FAF5EA}
.f{position:relative;width:960px;height:HHpx;background:linear-gradient(#FAF5EA,#F0E4CE);border:3px solid #B4532F;border-radius:14px;padding:34px 40px;overflow:hidden}
.f:before{content:"";position:absolute;inset:8px;border:1px solid #B98D4A;opacity:.8;border-radius:8px;pointer-events:none}
h1{font-family:"Yu Mincho Demibold","Yu Mincho",serif;font-weight:600;font-size:34px;letter-spacing:.1em;text-align:center;line-height:1.4}
.hr{height:1px;background:linear-gradient(90deg,transparent,#B98D4A 20%,#B98D4A 80%,transparent);margin:12px 120px 24px;position:relative}
.hr:after{content:"";position:absolute;left:50%;top:-4px;width:9px;height:9px;margin-left:-4px;background:#B98D4A;transform:rotate(45deg)}
.g{font-family:"BIZ UDPGothic",sans-serif}.m{font-family:"BIZ UDGothic",monospace}
.card{position:absolute;background:#FAF5EA;border:1px solid #E3D2B3;border-radius:10px;box-shadow:0 1px 2px rgba(58,36,25,.12),0 8px 24px rgba(58,36,25,.10)}
.t{position:absolute}.c{text-align:center}.s{font-size:25px;color:#6B4E3D}.k{color:#8C3B1F}
.term{position:absolute;background:#2E1A22;color:#F3E6D0;border-radius:10px;font-family:"BIZ UDGothic",monospace;font-size:26px}
.term .bar{height:34px;background:#4A2E36;border-radius:10px 10px 0 0;padding:10px 14px}.term .bar i{display:inline-block;width:12px;height:12px;border-radius:6px;background:#B8A48C;margin-right:8px;float:left}
.p{position:absolute;overflow:hidden}.p img{position:absolute}
.ar{position:absolute;font-family:"BIZ UDPGothic";color:#B98D4A;font-size:40px;line-height:1}
.b{position:absolute;background:linear-gradient(#FAF5EA,#F0E4CE);border:2px solid #B4532F;border-radius:14px;padding:18px 24px}
.b.a{background:linear-gradient(#EEF2FA,#D6DFF3);border-color:#262A3B;color:#22263A}
'''


def anthony_box(height):
    """アンソニーの絵の余白を測り、高さ height に収める幅と位置を返す。"""
    im = Image.open(SURF / 'surface10.png').convert('RGBA')
    x0, y0, _, y1 = im.getchannel('A').getbbox()
    k = height / (y1 - y0)
    return round(im.width * k), round(4 - x0 * k), round(2 - y0 * k)


def port(x, y, w, h, face, iw, ix, iy):
    """立ち絵を窓 (x, y, w, h) から覗かせる。iw は絵の幅、ix と iy は窓の中での位置。"""
    return (f'<div class="p" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px">'
            f'<img src="{SV % face}" style="width:{iw}px;left:{ix}px;top:{iy}px"></div>')


ANW, ANX, ANY = anthony_box(264)

bar = '<div class="bar"><i></i><i></i><i></i></div>'
F = {}
F['01_before_after']=(620,f'''<h1>同じ仕事、違う口ぶり</h1><div class="hr"></div>
<div class="t c g s" style="left:50px;top:122px;width:400px">いつもの Claude Code</div><div class="t c k" style="left:510px;top:120px;width:400px">Claudia</div>
<div class="term" style="left:50px;top:170px;width:400px;height:290px">{bar}<div style="padding:26px 24px">テストが 2 件<br>失敗しました。<br>原因を調査します。</div></div>
<div class="card" style="left:510px;top:170px;width:400px;height:290px"></div>
{port(722,172,186,286,'03',430,-118,2)}
<div class="t" style="left:528px;top:190px;width:215px;font-size:25px">テストが 2 件<br>落ちましたわ。<br>わたくしと<br>したことが。<br>原因を突き<br>止めますわよ</div>
<div class="card c" style="left:50px;top:492px;width:860px;height:82px;line-height:80px;background:#E7D3A8;font-size:27px">していることは同じ：失敗を見つけて、原因を調べる</div>''')
st = lambda i,x,ti,tx:f'<div class="card" style="left:{x}px;top:140px;width:205px;height:330px"></div><div class="t c" style="left:{x}px;top:152px;width:205px;font-family:Palatino Linotype;font-style:italic;font-size:44px;color:#8C3B1F">{i}</div><div class="t c" style="left:{x}px;top:228px;width:205px;font-size:29px">{ti}</div><div class="t c s" style="left:{x+8}px;top:320px;width:189px;font-size:24px;line-height:1.5">{tx}</div>'
F['02_steps']=(520,'<h1>お迎えまでの流れ</h1><div class="hr"></div>'+st('i',36,'頼み文を<br>貼る','Claude Code が<br>この記事を<br>読みに行く')+st('ii',262,'中身を見て<br>「よい」','書き込む前に<br>あなたが<br>確かめる')+st('iii',488,'再起動する','定義書は<br>起動時に<br>読み込まれる')+f'<div class="card" style="left:714px;top:140px;width:205px;height:330px;border:2px solid #B4532F"></div>{port(716,222,201,246,"25",400,-100,2)}<div class="t c k" style="left:714px;top:168px;width:205px;font-size:29px">お迎え完了</div>'+''.join(f'<div class="ar" style="left:{x}px;top:285px;font-size:26px">▶</div>' for x in(239,465,691)))
F['03_same_claude']=(640,f'''<h1>演じるのではなく、着替える</h1><div class="hr"></div>
<div class="card" style="left:70px;top:130px;width:330px;height:280px"></div><div class="t c" style="left:70px;top:205px;width:330px;font-family:Palatino Linotype;font-size:58px;line-height:1.2">Claude</div><div class="t c s" style="left:70px;top:290px;width:330px">普段着</div>
<div class="ar" style="left:452px;top:262px;font-size:44px">▶</div><div class="t c" style="left:400px;top:190px;width:160px;font-size:26px">口調と装い<br>だけ替える</div>
<div class="card" style="left:560px;top:130px;width:330px;height:280px"></div>{port(562,132,326,278,'00',420,-47,-38)}
<div class="t c k" style="left:560px;top:352px;width:330px"><span style="background:#FAF5EA;padding:2px 18px;border-radius:4px;font-family:Palatino Linotype;font-size:32px">Claudia</span></div>
<div class="card c" style="left:70px;top:446px;width:820px;height:140px;background:#E7D3A8;padding-top:20px"><div style="font-size:33px;letter-spacing:.08em">判断力　・　誠実さ　・　知識</div><div class="s">中身は Claude のまま。どちらも同じ</div></div>''')
F['04_screen']=(560,f'''<h1>独り言と小言は、ここに出ます</h1><div class="hr"></div>
<div class="term" style="left:50px;top:215px;width:860px;height:215px">{bar}<div style="padding:22px 26px;line-height:1.7;white-space:nowrap">&gt; テストを直して<br><span style="color:#D98A63">✻ 床下を覗いておりますの…</span><br><span style="color:#B8A48C">　⎿ 令嬢の小言: 断罪の場では、泣くより先にログを出しなさい</span></div></div>
<div class="t" style="left:470px;top:122px;width:440px;text-align:right;line-height:1.35"><span class="k">独り言</span>　<span class="m" style="font-size:26px">spinnerVerbs</span><br><span class="s">くるくる回る印の横</span></div>
<svg class="t" style="left:0;top:0" width="960" height="560"><path d="M600 200 V318 H440" fill="none" stroke="#B98D4A" stroke-width="3"/><path d="M452 311 L438 318 L452 325Z" fill="#B98D4A"/><path d="M300 446 V400" stroke="#B98D4A" stroke-width="3"/><path d="M293 412 L300 398 L307 412Z" fill="#B98D4A"/></svg>
<div class="t" style="left:70px;top:450px;width:800px;line-height:1.35"><span class="k">小言</span>　<span class="m" style="font-size:26px">spinnerTipsOverride</span>　<span class="s">その下の一行</span></div>
<div class="t s" style="right:44px;top:506px;font-size:20px">※ 画面の再現図です</div>''')


def col(x,t,a,acls,b,res,face):
    return f'<div class="t c" style="left:{x}px;top:112px;width:410px;font-size:27px">{t}</div><div class="card" style="left:{x}px;top:164px;width:410px;height:110px;{acls}"></div><div class="t c" style="left:{x}px;top:174px;width:410px;line-height:1.5"><span class="s">このプロジェクトの設定</span><br>{a}</div><div class="card" style="left:{x}px;top:326px;width:410px;height:110px;{b}"></div><div class="t c" style="left:{x}px;top:336px;width:410px;line-height:1.5"><span class="s">全体の設定</span><br><span class="m" style="font-size:26px">Ojousama</span></div>{res}'
F['05_precedence']=(720,'<h1>プロジェクトの設定が、先に効きます</h1><div class="hr" style="margin-bottom:0"></div>'+
col(50,'ふつうのプロジェクト','指定なし','background:transparent;border:2px dashed #8A7560;box-shadow:none','border:2px solid #B4532F;background:#E7D3A8',
 f'<div class="ar" style="left:235px;top:282px">▼</div><div class="ar" style="left:235px;top:444px">▼</div><div class="card" style="left:50px;top:494px;width:410px;height:180px"></div>{port(52,496,170,177,"26",330,-80,-6)}<div class="t" style="left:240px;top:540px;font-size:28px;line-height:1.5"><span class="k">✓ 令嬢が<br>出てくる</span></div>','26')+
col(500,'昔、スタイルを選んだ所','<span class="m" style="font-size:26px">Claudia</span>（古い名前）','border:2px solid #9B2335','opacity:.45',
 '<div class="t c" style="left:500px;top:276px;width:410px;color:#9B2335;font-size:26px">ここで決まり、下は見ない</div><svg class="t" style="left:0;top:0" width="960" height="720"><path d="M910 219 H934 V584 H922" fill="none" stroke="#9B2335" stroke-width="3"/><path d="M924 577 L910 584 L924 591Z" fill="#9B2335"/></svg><div class="term" style="left:500px;top:494px;width:410px;height:180px">'+bar+'<div style="padding:22px 24px;line-height:1.6">× 普段着のまま<br>エラーも出ない</div></div>',''))
F['06_watch']=(640,f'''<h1>わたくしが、見張って差し上げます</h1><div class="hr"></div>
<div class="term" style="left:44px;top:140px;width:330px;height:200px">{bar}<div style="padding:18px 22px;font-size:25px;line-height:1.6">npm test を<br>実行しますか？<br><span style="color:#E3B35C">返事を待っています</span></div></div>
<div class="b" style="left:318px;top:284px;width:350px;height:164px;font-size:26px">許可をお待ちですわよ。<br>「npm test を<br>実行」ですって。</div>
{port(655,120,290,500,'08',330,-20,6)}
<div class="b a" style="left:280px;top:474px;width:356px;height:112px;font-size:26px">よろしければ、<br>お通しくださいませ。</div>
{port(40,352,240,272,'10',ANW,ANX,ANY)}''')
F['07_closing']=(443,f'''<img src="{STAGE}" style="position:absolute;left:0;top:0;width:960px"><div class="t" style="left:120px;top:120px;color:#F3E6D0;font-family:'Yu Mincho Demibold','Yu Mincho';font-size:44px;letter-spacing:.1em;line-height:1.7">それでは皆様、<br>よき令嬢暮らしを</div><div class="t" style="left:122px;top:290px;color:#C9A15E;font-family:Palatino Linotype;font-style:italic;font-size:32px">Claudia</div>''')


def main():
    picks = [n for n in F if len(sys.argv) < 2 or n.startswith(tuple(sys.argv[1:]))]
    OUT.mkdir(exist_ok=True)
    tmp = ROOT / 'tools' / '_page.html'  # file:// の絵を読むため、ページもファイルにして開く
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel='chrome')
            for n in picks:
                h, body = F[n]
                css = CSS.replace('HH', str(h))
                if n == '07_closing':
                    css += '.f{border:0;border-radius:0;padding:0;background:#1F1218}.f:before{display:none}'
                tmp.write_text(f'<!doctype html><meta charset="utf-8"><style>{css}</style><div class="f">{body}</div>', encoding='utf-8')
                page = browser.new_page(viewport={'width': 960, 'height': h}, device_scale_factor=2)
                page.goto(tmp.as_uri())
                page.evaluate('document.fonts.ready')
                page.screenshot(path=str(OUT / (n + '.png')))
                page.close()
                print(n)
            browser.close()
    finally:
        if tmp.exists():
            os.remove(tmp)


if __name__ == '__main__':
    main()
