# -*- coding: utf-8 -*-
"""article.md から紹介サイトの記事ページ(site/retake/index.html)を作る。

python build_html.py [出力先フォルダ]
既定の出力先は、リポジトリの site/retake。使っている img/ の画像もそこへ写す。

article.md の書き方(Markdown に足したもの):
- `## N. 題` が章。`## 題`(番号なし)は番号を付けない章(クレジットなど)。
- `## ？？？` は、クレジットのあとのおまけ。目次には載せず、クレジットの前の章と同じ見た目にする。
- `@顔の名前: 台詞` の行が吹き出し(img/face_顔の名前.png)。続けて書いた行は一続きの掛け合いになる。
- 引用(`> `)は、ぽなの言葉の札になる。
- 単独の段落の画像は <figure> になり、alt が説明になる。題（"…"）を付けると、題が説明、alt が絵の中身になる。
- 名前に crane を含む動く図は、動きを減らす設定の人には fig05_still.webp を見せる。
"""
import os, re, sys, shutil, html
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(ROOT, "..", "..", "site", "retake"))
URL = "https://ponadocs.shillest.net/claudia/retake/"
ROMAN = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

src = open(os.path.join(ROOT, "article.md"), encoding="utf-8").read()
MD_EXT = ["tables", "md_in_html", "sane_lists"]


def md(text):
    return markdown.markdown(text, extensions=MD_EXT)


# ---- 吹き出し: 続いた @ の行を 1 つの掛け合いにまとめる ----
def talks(text):
    out, buf = [], []
    def flush():
        if buf:
            items = []
            for face, line in buf:
                who = "anthony" if face.startswith("anthony") else ("pona" if face.startswith("pona") else "claudia")
                items.append('<div class="talk %s"><img class="f" src="img/face_%s.png" alt="" width="56" height="56">'
                             '<p class="b">%s</p></div>' % (who, face, md(line)[3:-4]))
            out.append('\n<div class="dialog">%s</div>\n' % "".join(items))
            buf.clear()
    for line in text.split("\n"):
        m = re.match(r"^@(\w+):\s*(.+)$", line)
        if m:
            buf.append((m.group(1), m.group(2)))
        else:
            flush()
            out.append(line)
    flush()
    return "\n".join(out)


def figures(h):
    def rep(m):
        alt, src, cap = m.group(1), m.group(2), m.group(3) or m.group(1)
        img = '<img src="%s" alt="%s" loading="lazy">' % (src, alt)
        if 'crane' in src:
            img = '<picture><source media="(prefers-reduced-motion: reduce)" srcset="img/fig05_still.webp">%s</picture>' % img
        return '<figure class="fig wide"><a href="%s">%s</a><figcaption>%s</figcaption></figure>' % (src, img, cap)
    return re.sub(r'<p><img alt="([^"]*)" src="([^"]+)"(?: title="([^"]*)")? ?/?></p>', rep, h)


def memos(h):
    # 引用は、ぽなの言葉の札にする
    return re.sub(r"<blockquote>\s*(.*?)\s*</blockquote>",
                  lambda m: '<aside class="memo"><img class="f" src="img/face_pona_normal.png" alt="" width="48" height="48">'
                            '<div><p class="from latin">%s</p>%s</div></aside>' % ("a note, relayed by Pona" if "おまえたち" in m.group(1) else "a note from Pona", m.group(1)), h, flags=re.S)


def render(text):
    return memos(figures(md(talks(text))))


title = re.search(r"^# (.+)$", src, re.M).group(1)
body = src.split("\n", 1)[1]
parts = re.split(r"^## (.+)$", body, flags=re.M)
intro, sections = parts[0], list(zip(parts[1::2], parts[2::2]))

toc, secs = [], []
for i, (head, text) in enumerate(sections):
    sid = "s%d" % (i + 1)
    m = re.match(r"(\d+)\.\s*(.+)", head)
    num, name = (int(m.group(1)), m.group(2)) if m else (0, head)
    credit, extra = name.startswith("クレジット"), name == "？？？"
    mark = ROMAN[num] if num else ("" if credit else "P.S." if extra else "Fin")
    if not credit and not extra:
        toc.append('<li><a href="#%s"><span class="n latin">%s</span>%s</a></li>' % (sid, mark, html.escape(name)))
    label = '<p class="num latin">%s</p>' % mark if mark else ""
    cls = "chapter credit" if credit else "chapter"
    divider = '' if credit else '<div class="divider" aria-hidden="true"><i class="s"></i><i class="l"></i><i class="s"></i></div>'
    secs.append('<section id="%s" class="%s">%s<h2>%s</h2>%s%s</section>'
                % (sid, cls, label, html.escape(name), divider, render(text)))

CSS = open(os.path.join(HERE, "article.css"), encoding="utf-8").read()

page = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | 悪役令嬢クローディア</title>
<meta name="description" content="立ち絵を座標で描いたら、お絵かきではなく建設工事になりました。半ドット刻みの直しの記録から、描いた AI 令嬢と、直させた作者の悪戦苦闘を振り返ります。伺か・伺的 [第2会場] Advent Calendar 2026 の 17 日目（25 日提出）。">
<meta property="og:title" content="{title}">
<meta property="og:description" content="あと 1 ドット！ あと半ドット！ もどーせー！ ストップ！">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}img/hero.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../img/f7.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic&family=BIZ+UDPMincho&family=Cormorant+Garamond:ital,wght@1,500&family=Shippori+Mincho+B1:wght@600;800&display=swap" rel="stylesheet">
<style>
{css}
</style>
</head>
<body>
<header class="cover">
  <div class="art"><img src="img/hero.jpg" alt="クレーンで吊ったまつげを、令嬢の大きな顔に据え付ける工事現場。足場の上に、安全帽の執事" width="1536" height="864"></div>
  <div class="card">
    <i class="corner tl"></i><i class="corner tr"></i><i class="corner bl"></i><i class="corner br"></i>
    <p class="kicker"><a href="https://adventar.org/calendars/13030">伺か・伺的 [第2会場] Advent Calendar 2026</a></p>
    <p class="day">17 日目の記事</p>
    <h1>{title_html}</h1>
    <div class="divider" aria-hidden="true"><i class="s"></i><i class="l"></i><i class="s"></i></div>
    <p class="latin byline">Claudia, on being built half a dot at a time</p>
    <p class="postmark" aria-label="消印 12月25日"><span class="pm-d">12.25</span><span class="pm-t">八日遅れ</span></p>
  </div>
</header>
<div class="layout">
<nav class="toc" aria-label="目次"><p class="toc-title latin">Contents</p><ol>{toc}</ol>
<p class="back"><a href="../">紹介ページへ</a></p></nav>
<main class="letter">
<nav class="crumb"><a href="../">悪役令嬢クローディア</a> ／ <a href="../atelier/">工房の見学</a> ／ こぼれ話</nav>
<section class="prologue">{intro}</section>
{sections}
</main>
</div>
<footer>
  <p><a href="../">悪役令嬢クローディア 紹介ページへ戻る</a> ／ <a href="../atelier/">工房の見学</a> ／ <a href="../platform/">前の記事「伺かの土台に感謝している理由」</a> ／ <a href="https://adventar.org/calendars/13030">伺か・伺的 [第2会場] Advent Calendar 2026</a></p>
</footer>
</body>
</html>
"""

title_html = html.escape(title).replace("、", "、<br>", 1)
out = page.format(title=html.escape(title), title_html=title_html, url=URL, css=CSS, intro=render(intro),
                  toc="".join(toc), sections="\n".join(secs))

os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(out)
used = set(re.findall(r'(?:src|srcset)="img/([^"]+)"', out))
missing = sorted(f for f in used if not os.path.exists(os.path.join(ROOT, "img", f)))
for f in sorted(used - set(missing)):
    shutil.copy2(os.path.join(ROOT, "img", f), os.path.join(OUT, "img", f))
print("wrote", os.path.join(OUT, "index.html"), "images:", len(used), "missing:", missing)
