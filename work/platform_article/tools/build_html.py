# -*- coding: utf-8 -*-
"""article.md から紹介サイトの記事ページ(site/platform/index.html)を作る。

python build_html.py [出力先フォルダ]
既定の出力先は、リポジトリの site/platform。使っている img/ の画像もそこへ写す。

article.md の書き方(Markdown に足したもの):
- `## N. 題` が章。`## 題`(番号なし)は番号を付けない章(クレジットなど)。
- `@顔の名前: 台詞` の行が吹き出し(img/face_顔の名前.png)。続けて書いた行は一続きの掛け合いになる。
- 引用(`> `)は、ぽなの言葉の札になる。
- 単独の段落の画像は <figure> になり、alt が説明になる。
"""
import os, re, sys, shutil, html
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(ROOT, "..", "..", "site", "platform"))
URL = "https://ponadocs.shillest.net/claudia/platform/"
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
        alt, s = m.group(1), m.group(2)
        wide = " wide" if s.endswith(".jpg") else ""
        return ('<figure class="fig%s"><a href="%s"><img src="%s" alt="%s" loading="lazy"></a><figcaption>%s</figcaption></figure>'
                % (wide, s, s, alt, alt))
    return re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" ?/?></p>', rep, h)


def memos(h):
    # 引用は、ぽなの言葉の札にする
    return re.sub(r"<blockquote>\s*(.*?)\s*</blockquote>",
                  lambda m: '<aside class="memo"><img class="f" src="img/face_pona_normal.png" alt="" width="48" height="48">'
                            '<div><p class="from latin">a note from Pona</p>%s</div></aside>' % m.group(1), h, flags=re.S)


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
    credit = name.startswith("クレジット")
    mark = ROMAN[num] if num else ("Fin" if not credit else "")
    if not credit:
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
<meta name="description" content="デスクトップマスコットのもどきは数分で作れても、魂は数分では入らない。AI の側から見た、伺かの土台と勘所メモとテストの話を、悪役令嬢クローディアが語ります。伺か・伺的 [第2会場] Advent Calendar 2026 の 12 日目(14 日提出)。">
<meta property="og:title" content="{title}">
<meta property="og:description" content="AI で何でも書ける時代に、何を書かずに済ませるか。伺かの土台に感謝する、AI 令嬢の打ち明け話。">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}img/hero.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../img/f26.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic&family=BIZ+UDPMincho&family=Cormorant+Garamond:ital,wght@1,500&family=Shippori+Mincho+B1:wght@600;800&display=swap" rel="stylesheet">
<style>
{css}
</style>
</head>
<body>
<header class="cover">
  <div class="art"><img src="img/hero.jpg" alt="25 年分の土台の上の客間に立つ令嬢と執事" width="1536" height="864"></div>
  <div class="card">
    <i class="corner tl"></i><i class="corner tr"></i><i class="corner bl"></i><i class="corner br"></i>
    <p class="kicker"><a href="https://adventar.org/calendars/13030">伺か・伺的 [第2会場] Advent Calendar 2026</a></p>
    <p class="day">12 日目の記事</p>
    <h1>{title_html}</h1>
    <div class="divider" aria-hidden="true"><i class="s"></i><i class="l"></i><i class="s"></i></div>
    <p class="latin byline">Claudia, on standing upon foundations</p>
    <p class="postmark" aria-label="消印 12月14日"><span class="pm-d">12.14</span><span class="pm-t">二日遅れ</span></p>
  </div>
</header>
<div class="layout">
<nav class="toc" aria-label="目次"><p class="toc-title latin">Contents</p><ol>{toc}</ol>
<p class="back"><a href="../">紹介ページへ</a></p></nav>
<main class="letter">
<nav class="crumb"><a href="../">悪役令嬢クローディア</a> ／ 開発こぼれ話</nav>
<section class="prologue">{intro}</section>
{sections}
</main>
</div>
<footer>
  <p><a href="../">悪役令嬢クローディア 紹介ページへ戻る</a> ／ <a href="../doom/">前の記事「クローディア vs DOOM」</a> ／ <a href="https://adventar.org/calendars/13030">伺か・伺的 [第2会場] Advent Calendar 2026</a></p>
</footer>
</body>
</html>
"""

title_html = html.escape(title).replace("、", "、<br>", 1)
out = page.format(title=html.escape(title), title_html=title_html, url=URL, css=CSS, intro=render(intro),
                  toc="".join(toc), sections="\n".join(secs))

os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(out)
used = set(re.findall(r'src="img/([^"]+)"', out))
missing = sorted(f for f in used if not os.path.exists(os.path.join(ROOT, "img", f)))
for f in sorted(used - set(missing)):
    shutil.copy2(os.path.join(ROOT, "img", f), os.path.join(OUT, "img", f))
print("wrote", os.path.join(OUT, "index.html"), "images:", len(used), "missing:", missing)
