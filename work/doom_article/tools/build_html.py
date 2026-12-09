# -*- coding: utf-8 -*-
"""article.md から claudia の紹介サイト用の記事ページ(site/doom/index.html)を作る。

python build_html.py [出力先フォルダ]
既定の出力先は、リポジトリの site/doom(work/doom_article/ から見て ../../site/doom)。img/ もそこへ写す。
"""
import os, re, sys, shutil, html
import markdown

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(ROOT, "..", "..", "site", "doom"))
URL = "https://ponadocs.shillest.net/claudia/doom/"

src = open(os.path.join(ROOT, "article.md"), encoding="utf-8").read()

# ---- 最終章の紙の外(フッターの上)に置く表紙。<!--cover--> と <!--/cover--> のあいだを切り出す ----
_m = re.search(r"<!--cover-->(.*?)<!--/cover-->", src, re.S)
cover_html = _m.group(1).strip() if _m else ""
src = re.sub(r"<!--cover-->.*?<!--/cover-->", "", src, flags=re.S)

MD_EXT = ["tables", "md_in_html", "sane_lists", "nl2br"]

def md(text):
    return markdown.markdown(text, extensions=MD_EXT)

# ---- さくらスクリプトの \ を Markdown のエスケープとして消されないようにする(コードの外だけ) ----
def keep_backslash(text):
    return "".join(seg if i % 2 else seg.replace("\\", "\\\\") for i, seg in enumerate(re.split(r"(`[^`]*`)", text)))

src = "\n".join(keep_backslash(l) for l in src.split("\n"))

# ---- 吹き出し(顔アイコンつきの表)を .talk に置き換える ----
def talk_repl(m):
    face, inner = m.group(1), m.group(2)
    cls = "talk anthony" if face.startswith("face_anthony") else "talk"
    return '\n<div class="%s"><img class="f" src="img/%s.png" alt=""><div class="b">%s</div></div>\n' % (cls, face, md(inner.strip()))

src = re.sub(r'<table><tr>\s*<td width="80"><img src="img/(face_\w+)\.png" width="72"></td>\s*<td>\s*(.*?)\s*</td></tr></table>',
             talk_repl, src, flags=re.S)

# ---- <details> の中も Markdown として読む ----
src = src.replace("<details>", '<details markdown="1">')

# ---- 題・冒頭画像・前口上と、## ごとの節に分ける ----
title = re.search(r"^# (.+)$", src, re.M).group(1)
body = src.split("\n", 1)[1]
parts = re.split(r"^## (.+)$", body, flags=re.M)
intro, sections = parts[0], list(zip(parts[1::2], parts[2::2]))

def strip_rules(t):
    return re.sub(r"^---\s*$", "", t, flags=re.M)

def figures(h):
    # 単独の段落の画像を <figure> にし、alt を説明に出す
    def rep(m):
        alt, s = m.group(1), m.group(2)
        return '<figure class="fig"><img src="%s" alt="%s" loading="lazy"><figcaption>%s</figcaption></figure>' % (s, alt, alt)
    return re.sub(r'<p><img alt="([^"]*)" src="([^"]+)" ?/?></p>', rep, h)

intro = strip_rules(intro)
intro = re.sub(r"^!\[[^\]]*\]\(img/hero\.jpg\)\s*$", "", intro, flags=re.M)
intro_html = figures(md(intro))

toc, secs = [], []
for i, (head, text) in enumerate(sections):
    sid = "s%d" % i
    is_credit = head.startswith("クレジット")
    # 見出しの末尾の <!--notoc--> は、目次に載せない(アンカー #sN と Chapter の表記は残す)印
    no_toc = "<!--notoc-->" in head
    head = head.replace("<!--notoc-->", "").strip()
    m = re.match(r"(\d+)\.\s*(.+)", head)
    num, name = (m.group(1), m.group(2)) if m else ("", head)
    if num and not no_toc:
        toc.append('<li><a href="#%s"><span class="n">%s</span>%s</a></li>' % (sid, num, html.escape(name)))
    h = figures(md(strip_rules(text)))
    label = '<span class="chap latin">Chapter %s</span>' % num if num else ""
    cls = "paper chapter credit" if is_credit else "paper chapter"
    secs.append('<section id="%s" class="%s"><i class="corner tl"></i><i class="corner tr"></i><i class="corner bl"></i><i class="corner br"></i>%s<h2>%s</h2>'
                '<div class="divider"><i class="s"></i><i class="l"></i><i class="s"></i></div>%s</section>'
                % (sid, cls, label, html.escape(name), h))

CSS = open(os.path.join(HERE, "article.css"), encoding="utf-8").read()

page = """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} | 悪役令嬢クローディア</title>
<meta name="description" content="デスクトップマスコットで DOOM が動いた。58 体のキャラ窓と 1,250 万の管理票に立ち向かった、SSP と YAYA の改修の苦労話を、悪役令嬢クローディアが語ります。">
<meta property="og:title" content="{title}">
<meta property="og:description" content="伺かDOOM を軽くするための SSP / YAYA 改修の苦労話。語り手は悪役令嬢クローディア。">
<meta property="og:type" content="article">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{url}img/hero.jpg">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="../img/f5.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=BIZ+UDPGothic&family=BIZ+UDPMincho&family=Cormorant+Garamond:ital,wght@1,500&family=Shippori+Mincho+B1:wght@600;800&display=swap" rel="stylesheet">
<style>
{css}
</style>
</head>
<body>
<header class="hero-banner">
  <img src="img/hero.jpg" alt="モザイクタイルの地獄に扇を向ける令嬢">
  <div class="hero-text">
    <p class="kicker">SSP 開発こぼれ話</p>
    <h1>{title_html}</h1>
    <p class="latin">Claudia versus DOOM</p>
  </div>
</header>
<div class="wrap">
<nav class="crumb"><a href="../">悪役令嬢クローディア</a> ／ 開発こぼれ話</nav>
<section class="paper prologue"><i class="corner tl"></i><i class="corner tr"></i><i class="corner bl"></i><i class="corner br"></i>
{intro}
<nav class="toc"><p class="toc-title latin">Contents</p><ol>{toc}</ol></nav>
</section>
{sections}
{cover}
</div>
<footer>
  <p><a href="../">悪役令嬢クローディア 紹介ページへ戻る</a></p>
  <p>伺かDOOM の画像素材は Freedoom(BSD 3-Clause)です。</p>
</footer>
</body>
</html>
"""

title_html = html.escape(title).replace("～", "<br><small>～", 1) + ("</small>" if "～" in title else "")
out = page.format(title=html.escape(title), title_html=title_html, url=URL, css=CSS, intro=intro_html,
                  toc="".join(toc), sections="\n".join(secs), cover=cover_html)

os.makedirs(os.path.join(OUT, "img"), exist_ok=True)
open(os.path.join(OUT, "index.html"), "w", encoding="utf-8", newline="\n").write(out)
used = set(re.findall(r'src="img/([^"]+)"', out))
for f in sorted(used):
    shutil.copy2(os.path.join(ROOT, "img", f), os.path.join(OUT, "img", f))
missing = [f for f in used if not os.path.exists(os.path.join(ROOT, "img", f))]
print("wrote", os.path.join(OUT, "index.html"), "images:", len(used), "missing:", missing)
