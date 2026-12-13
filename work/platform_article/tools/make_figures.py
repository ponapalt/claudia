# -*- coding: utf-8 -*-
"""記事「AI のわたくしが、伺かの土台に感謝している理由」の図と顔アイコンを作る。

python make_figures.py で ../img/ に書き出す。
色は docs/design-system.md の表の値だけ、書体は Windows 標準のもの(声は明朝、数字の帳簿だけゴシック、欧文はイタリック)。
図は 2 倍の大きさで描き、ページでは半分の幅で表示する。
"""
import os, math, random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "img"))
REPO = os.path.normpath(os.path.join(HERE, "..", "..", ".."))
SURF = os.path.join(REPO, "work", "surfaces")          # 立ち絵の元素材(1024x1536)
PONA = r"D:\seibihan\housekeeper\couperin\ponapalt\shell\master"  # ぽなさんの立ち絵(リポジトリの外。ご本人の許可を得て使用)

# ---- docs/design-system.md の色 ----
P = dict(
    vellum=(250, 245, 234), vellum_deep=(240, 228, 206), edge=(227, 210, 179),
    ink=(58, 36, 25), ink_soft=(107, 78, 61), ink_faint=(138, 117, 96),
    clay=(180, 83, 47), clay_deep=(140, 59, 31), gold=(185, 141, 74), gold_pale=(231, 211, 168),
    wine=(109, 31, 44),
    card=(238, 242, 250), card_deep=(214, 223, 243), tailcoat=(38, 42, 59), ink_a=(34, 38, 58),
    ink_a_soft=(74, 82, 112), blue_ink=(52, 86, 168), silver=(169, 177, 196), brooch=(30, 116, 121),
    ok=(79, 107, 69), warn=(134, 89, 26), bad=(155, 35, 53),
)

FONTS = "C:/Windows/Fonts/"
def f_voice(size):  return ImageFont.truetype(FONTS + "BIZ-UDMinchoM.ttc", size, index=1)   # BIZ UDP明朝 Medium
def f_title(size):  return ImageFont.truetype(FONTS + "yumindb.ttf", size)                   # 游明朝 Demibold
def f_ledger(size, bold=False):
    return ImageFont.truetype(FONTS + ("BIZ-UDGothicB.ttc" if bold else "BIZ-UDGothicR.ttc"), size, index=1)  # BIZ UDPゴシック
def f_latin(size):  return ImageFont.truetype(FONTS + "palai.ttf", size)                     # Palatino Linotype Italic

S = 2  # 描く倍率


def canvas(w, h):
    im = Image.new("RGB", (w * S, h * S), P["vellum"])
    return im, ImageDraw.Draw(im)


def header(d, title, latin=None, x=32, y=24):
    d.text((x * S, y * S), title, font=f_title(26 * S), fill=P["ink"])
    if latin:
        tw = d.textlength(title, font=f_title(26 * S))
        d.text((x * S + tw + 14 * S, y * S + 8 * S), latin, font=f_latin(17 * S), fill=P["ink_soft"])


def note(d, w, h, text):
    d.text(((w - 24) * S, (h - 14) * S), text, font=f_ledger(12 * S), fill=P["ink_soft"], anchor="rs")


def box(d, x0, y0, x1, y1, fill, outline, width=1, r=10):
    d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill, outline=outline, width=width * S)


def ctext(d, x, y, text, font, fill, anchor="mm"):
    d.text((x * S, y * S), text, font=font, fill=fill, anchor=anchor)


def mtext(d, x, y, text, font, fill, spacing=8, align="left", anchor="la"):
    d.multiline_text((x * S, y * S), text, font=font, fill=fill, spacing=spacing * S, align=align, anchor=anchor)


def arrow(d, x0, y0, x1, y1, color, width=2, head=9):
    d.line([x0 * S, y0 * S, x1 * S, y1 * S], fill=color, width=width * S)
    a = math.atan2(y1 - y0, x1 - x0)
    pts = [(x1, y1), (x1 - head * math.cos(a - .45), y1 - head * math.sin(a - .45)),
           (x1 - head * math.cos(a + .45), y1 - head * math.sin(a + .45))]
    d.polygon([(px * S, py * S) for px, py in pts], fill=color)


def diamond(d, cx, cy, r, color):
    d.polygon([(cx * S, (cy - r) * S), ((cx + r) * S, cy * S), (cx * S, (cy + r) * S), ((cx - r) * S, cy * S)], fill=color)


def save(im, name):
    im.save(os.path.join(OUT, name), optimize=True)
    print("wrote", name, im.size)


# ------------------------------------------------------------
# 1. 伺かの層: 作者が書くのは上の段だけ
# ------------------------------------------------------------
def fig_layers():
    W, H = 760, 520
    im, d = canvas(W, H)
    header(d, "伺かの三階建て", "the house of ukagaka")
    L, R = 40, 560
    # 上: ゴースト
    box(d, L, 86, R, 206, P["vellum"], P["clay"], 3)
    ctext(d, L + 24, 112, "ゴースト", f_title(22 * S), P["ink"], "lm")
    ctext(d, L + 128, 113, "キャラクターの中身(性格・会話・反応)", f_voice(15 * S), P["ink_soft"], "lm")
    for i, (a, b) in enumerate([("辞書", "何を言い、何を言わないか"), ("シェル", "見た目(立ち絵と表情)")]):
        x = L + 24 + i * 250
        box(d, x, 140, x + 230, 192, P["vellum_deep"], P["edge"], 1, 6)
        ctext(d, x + 14, 157, a, f_title(17 * S), P["ink"], "lm")
        ctext(d, x + 14, 179, b, f_voice(13 * S), P["ink_soft"], "lm")
    # 中: SHIORI
    box(d, L, 222, R, 318, P["vellum"], P["ink_soft"], 1)
    ctext(d, L + 24, 248, "SHIORI(栞)", f_title(20 * S), P["ink"], "lm")
    ctext(d, L + 170, 249, "ゴーストの頭脳。辞書を読んで、何を話すかを決める", f_voice(14 * S), P["ink_soft"], "lm")
    for i, a in enumerate(["里々", "YAYA", "華和梨", "ほかにも何種類も"]):
        x = L + 24 + i * 118
        wdt = 104 if i < 3 else 140
        box(d, x, 270, x + wdt, 302, P["vellum_deep"], P["edge"], 1, 4)
        ctext(d, x + wdt / 2, 286, a, f_voice(14 * S), P["ink"])
    # 下: SSP(土台)
    box(d, L, 334, R, 474, P["vellum_deep"], P["gold"], 2)
    ctext(d, L + 24, 360, "SSP(本体)", f_title(20 * S), P["ink"], "lm")
    ctext(d, L + 170, 361, "ゴーストを動かすランタイム。ぽなが開発", f_voice(14 * S), P["ink_soft"], "lm")
    items = ["窓を出す・透かす", "吹き出しを描く", "時刻やクリックに反応", "ネットワーク更新", "表情のアニメーション", "ゴースト同士の会話"]
    for i, a in enumerate(items):
        x = L + 24 + (i % 3) * 166
        y = 384 + (i // 3) * 42
        box(d, x, y, x + 152, y + 32, P["vellum"], P["edge"], 1, 4)
        ctext(d, x + 76, y + 16, a, f_voice(13 * S), P["ink"])
    # 右の括弧
    def bracket(y0, y1, label, sub, color):
        x = R + 18
        d.line([x * S, y0 * S, (x + 10) * S, y0 * S, (x + 10) * S, y1 * S, x * S, y1 * S], fill=color, width=2 * S)
        ym = (y0 + y1) / 2
        ctext(d, x + 22, ym - 12, label, f_title(18 * S), color, "lm")
        ctext(d, x + 22, ym + 14, sub, f_voice(13 * S), P["ink_soft"], "lm")
    bracket(86, 206, "作者が書く", "魂を刻むのはここ", P["clay_deep"])
    bracket(222, 474, "書かなくて済む", "25 年分の土台", P["ink_soft"])
    note(d, W, H, "どの SHIORI を選ぶかは作者が決める。選んだあとは、SHIORI の書き方で辞書を書くだけ")
    save(im, "fig01_layers.png")


# ------------------------------------------------------------
# 2. 手間の配分(イメージ図)
# ------------------------------------------------------------
def fig_effort():
    W, H = 760, 330
    im, d = canvas(W, H)
    header(d, "手間はどこへ消えるか", "where the effort goes")
    rows = [
        ("自前のデスクトップマスコット", [("窓・透過・吹き出し", .30, P["edge"]), ("時刻・クリック", .18, P["gold_pale"]),
                                         ("更新の配信", .17, P["vellum_deep"]), ("不具合の後始末", .20, P["edge"]), ("魂", .15, P["clay"])]),
        ("伺か", [("土台", .06, P["edge"]), ("魂(性格・言うこと・言わないこと)", .94, P["clay"])]),
    ]
    x0, x1 = 40, 720
    for i, (name, segs) in enumerate(rows):
        y = 104 + i * 98
        ctext(d, x0, y - 14, name, f_title(17 * S), P["ink"], "lm")
        x = x0
        for lab, frac, col in segs:
            w = (x1 - x0) * frac
            d.rectangle([x * S, y * S, (x + w) * S, (y + 44) * S], fill=col, outline=P["vellum"], width=2 * S)
            on_clay = col == P["clay"]
            fnt = f_voice(13 * S) if w > 60 else f_voice(11 * S)
            if w > 34:
                ctext(d, x + w / 2, y + 22, lab, fnt, P["vellum"] if on_clay else P["ink"])
            x += w
    ctext(d, x0 + (x1 - x0) * .03, 300, "↑ SSP と SHIORI が済ませてある", f_voice(13 * S), P["ink_soft"], "lm")
    note(d, W, H, "イメージ図。割合は実測ではありません")
    save(im, "fig02_effort.png")


# ------------------------------------------------------------
# 3. 居候: わたくしの机(コンテキスト)の取られ方(イメージ図)
# ------------------------------------------------------------
def fig_context():
    W, H = 820, 430
    im, d = canvas(W, H)
    header(d, "わたくしの机の上", "what fills my context")
    panels = [
        ("自前の土台を抱える", [("自前の土台のコード\n(窓・描画・更新…)", .72, P["edge"], P["ink"])], .14, True),
        ("仕様書を丸ごと読む", [("25 年分の決まりごと\n(全部)", .80, P["vellum_deep"], P["ink"])], .10, True),
        ("勘所メモ＋MCP＋テスト", [("勘所メモ", .12, P["gold_pale"], P["ink"]), ("MCP で引いた所", .08, P["vellum_deep"], P["ink"]),
                                     ("テスト", .06, P["edge"], P["ink"])], .52, False),
    ]
    pw, ph, top = 228, 270, 96
    for i, (title, blocks, chara, squeezed) in enumerate(panels):
        x = 34 + i * 276
        ctext(d, x + pw / 2, top - 14, title, f_title(16 * S), P["ink"])
        box(d, x, top, x + pw, top + ph, P["vellum"], P["ink_soft"], 2, 6)
        y = top + 6
        for lab, frac, col, fc in blocks:
            h = (ph - 12) * frac
            d.rectangle([(x + 6) * S, y * S, (x + pw - 6) * S, (y + h) * S], fill=col)
            mtext(d, x + pw / 2, y + h / 2, lab, f_voice(13 * S), fc, 4, "center", "mm")
            y += h + 2
        h = (ph - 12) * chara
        if squeezed:
            # キャラクターの設定が机の端からはみ出す
            d.rectangle([(x + 6) * S, (y + 2) * S, (x + pw + 16) * S, (y + h + 2) * S], fill=P["clay"])
            ctext(d, x + 14, y + 2 + h / 2, "キャラの設定", f_voice(13 * S), P["vellum"], "lm")
            arrow(d, x + pw - 40, top + ph + 14, x + pw + 12, top + ph + 14, P["clay_deep"], 2, 8)
            ctext(d, x + pw - 4, top + ph + 32, "押しやられる", f_voice(12 * S), P["clay_deep"], "rm")
        else:
            d.rectangle([(x + 6) * S, (y + 2) * S, (x + pw - 6) * S, (y + h + 2) * S], fill=P["clay"])
            mtext(d, x + pw / 2, y + 2 + h / 2, "キャラクターの設定\nこの子の口調、意地、\n触れない話題", f_voice(14 * S), P["vellum"], 6, "center", "mm")
    note(d, W, H, "イメージ図。枠の大きさは、一度に抱えていられる作業の文脈(コンテキスト)")
    save(im, "fig03_context.png")


# ------------------------------------------------------------
# 4. 三点セット(ukagaka-developer スキルの中身。名前は実物)
# ------------------------------------------------------------
def fig_kit():
    W, H = 860, 520
    im, d = canvas(W, H)
    header(d, "知識と道具の三点セット", "ukagaka-developer")
    cols = [
        ("一", "勘所メモ", "推測すると外す点だけを書いたもの",
         [("SKILL.md", "全体の地図(約 25KB)", 0), ("references/yaya/", "YAYA の書き方・確かめ方", 1),
          ("references/satori/", "里々の", 1), ("references/kawari/", "華和梨の", 1), ("references/workflows/", "作業ごとの手順書", 1)],
         "YAYA なら、地図と yaya/ の 5 本で\n約 65KB。全部なら約 330KB"),
        ("二", "MCP", "伺かの技術文書を、引きたい所だけ引く",
         [("ukagaka-doc", "search_docs / get_doc", 0), ("UKADOC", "SSP の公式仕様書", 1), ("SSP ヘルプ", "", 1),
          ("YAYA / 里々 / 華和梨", "各 SHIORI の文書", 1), ("ほか 3 つ", "蒼空・湊・Pasta", 1)],
         "8 つの資料を、\n単語 1 つで検索できる"),
        ("三", "テスト", "書いたものが動くかを、自分で確かめる",
         [("check.ps1", "辞書とシェルのチェック", 0), ("shiori.ps1", "SHIORI を直に呼んで返事を見る", 0),
          ("run-ssp.ps1", "試験用の SSP を立てる", 0), ("sstp.ps1", "その SSP でトークを再生", 0), ("dump-surface.ps1", "表情を SSP に合成させて画像に", 0)],
         "通れば信じてよい。\n落ちれば、疑う場所が分かる"),
    ]
    cw = 256
    for i, (num, name, desc, items, foot) in enumerate(cols):
        x = 32 + i * (cw + 20)
        box(d, x, 80, x + cw, 478, P["vellum"], P["gold"], 1, 10)
        ctext(d, x + 20, 108, num, f_title(22 * S), P["clay_deep"] if i == 0 else P["ink_soft"], "lm")
        ctext(d, x + 52, 108, name, f_title(21 * S), P["ink"], "lm")
        ctext(d, x + 20, 138, desc, f_voice(12 * S), P["ink_soft"], "lm")
        y = 160
        for a, b, indent in items:
            xi = x + 20 + indent * 18
            if indent:
                d.line([(xi - 10) * S, (y - 6) * S, (xi - 10) * S, (y + 10) * S, (xi - 3) * S, (y + 10) * S], fill=P["edge"], width=2 * S)
            ctext(d, xi, y + 10, a, f_ledger(14 * S, True), P["ink"], "lm")
            if b:
                ctext(d, xi, y + 32, b, f_voice(12 * S), P["ink_soft"], "lm")
            y += 50
        d.line([(x + 20) * S, 410 * S, (x + cw - 20) * S, 410 * S], fill=P["edge"], width=1 * S)
        mtext(d, x + 20, 422, foot, f_voice(12 * S), P["ink"], 6)
    note(d, W, H, "大きさは手元の ukagaka-developer の .md を数えたもの(2026年12月)")
    save(im, "fig04_kit.png")


# ------------------------------------------------------------
# 5. メモを削る手順
# ------------------------------------------------------------
def fig_prune():
    W, H = 800, 300
    im, d = canvas(W, H)
    header(d, "勘所メモの剪定", "pruning the notes")
    y = 150
    def step(x, w, text, fill, outline, fc=P["ink"]):
        box(d, x, y - 34, x + w, y + 34, fill, outline, 1, 6)
        mtext(d, x + w / 2, y, text, f_voice(14 * S), fc, 6, "center", "mm")
    step(40, 170, "メモの節を\nひとつ外す", P["vellum_deep"], P["edge"])
    arrow(d, 214, y, 252, y, P["ink_soft"])
    step(256, 160, "テストを\n回す", P["vellum_deep"], P["edge"])
    arrow(d, 420, y - 10, 500, y - 66, P["ok"]); arrow(d, 420, y + 10, 500, y + 66, P["bad"])
    box(d, 504, 50, 760, 116, P["vellum"], P["ok"], 2, 6)
    mtext(d, 632, 83, "✓ 通った → その節は削除\nわたくしへの信頼 ＋1", f_voice(14 * S), P["ok"], 6, "center", "mm")
    box(d, 504, 184, 760, 250, P["vellum"], P["bad"], 2, 6)
    mtext(d, 632, 217, "× 落ちた → すぐ元に戻す\nまだ言わないと分からない", f_voice(14 * S), P["bad"], 6, "center", "mm")
    note(d, W, H, "モデルが賢くなるほど、メモは短くなる")
    save(im, "fig05_prune.png")


# ------------------------------------------------------------
# 6. 丸投げされた人格の行き先(イメージ図)
# ------------------------------------------------------------
def fig_bland():
    W, H = 800, 400
    im, d = canvas(W, H)
    header(d, "人格を丸投げされると", "regression to the pleasant")
    x0, x1, base = 60, 740, 320
    # 釣り鐘の曲線
    pts = []
    for i in range(0, 341):
        t = i / 340
        x = x0 + (x1 - x0) * t
        yv = math.exp(-((t - .38) ** 2) / (2 * .09 ** 2))
        pts.append((x * S, (base - 200 * yv) * S))
    d.polygon(pts + [(x1 * S, base * S), (x0 * S, base * S)], fill=P["vellum_deep"])
    d.line(pts, fill=P["ink_soft"], width=2 * S)
    d.line([x0 * S, base * S, x1 * S, base * S], fill=P["ink"], width=2 * S)
    ctext(d, x0, base + 22, "角が取れている", f_voice(13 * S), P["ink_soft"], "lm")
    ctext(d, x1, base + 22, "偏っている(作者にしか決められない)", f_voice(13 * S), P["ink_soft"], "rm")
    arrow(d, x0 + 150, base + 22, x1 - 270, base + 22, P["edge"], 2, 8)
    # 丸投げの着地点
    px = x0 + (x1 - x0) * .38
    diamond(d, px, base - 200, 6, P["ink"])
    mtext(d, px + 16, base - 218, "「面白いお嬢様を」とだけ頼まれた\nわたくしの着地点:感じのよい案内係", f_voice(13 * S), P["ink"], 6)
    # ぽなの指定
    qx = x0 + (x1 - x0) * .88
    d.line([qx * S, (base - 6) * S, qx * S, (base - 150) * S], fill=P["clay"], width=3 * S)
    d.polygon([(qx * S, (base - 150) * S), ((qx - 64) * S, (base - 136) * S), (qx * S, (base - 122) * S)], fill=P["clay"])
    ctext(d, qx - 6, base - 136, "ツン", f_title(13 * S), P["vellum"], "rm")
    mtext(d, qx - 12, base - 108, "ぽなの指定\n「ツン気味お嬢」", f_voice(13 * S), P["clay_deep"], 6, "right", "ra")
    note(d, W, H, "イメージ図")
    save(im, "fig06_bland.png")


# ------------------------------------------------------------
# 7. 見積もりと実績(ぽなさんの記事の副題)
# ------------------------------------------------------------
def fig_estimate():
    W, H = 800, 260
    im, d = canvas(W, H)
    header(d, "開発者の見積もり", "estimate versus reality")
    x0, scale = 170, 3.5
    rows = [("副題の見積もり", 48, P["edge"], "48 時間"), ("実際の記録", 120, P["clay"], "120 時間(5 日間)")]
    for i, (lab, v, col, txt) in enumerate(rows):
        y = 98 + i * 66
        ctext(d, x0 - 16, y + 20, lab, f_voice(15 * S), P["ink"], "rm")
        d.rectangle([x0 * S, y * S, (x0 + v * scale) * S, (y + 40) * S], fill=col)
        ctext(d, x0 + v * scale + 12, y + 20, txt, f_ledger(15 * S, True), P["ink"], "lm")
    ctext(d, x0 + 48 * scale + 100, 118, "× 2.5", f_title(22 * S), P["clay_deep"], "lm")
    note(d, W, H, "「クローディア vs DOOM ～外れたネジを数える 48 時間～」より")
    save(im, "fig07_estimate.png")


# ------------------------------------------------------------
# 8. SSP 2.9.45 → 2.9.46 のメモリ
# ------------------------------------------------------------
def fig_memory():
    W, H = 760, 330
    im, d = canvas(W, H)
    header(d, "伺かDOOM を動かしたときのメモリ", "private bytes")
    x0, scale = 150, .26
    rows = [("SSP 2.9.45", 1762, P["edge"]), ("SSP 2.9.46", 945, P["gold_pale"])]
    for i, (lab, v, col) in enumerate(rows):
        y = 96 + i * 72
        ctext(d, x0 - 16, y + 22, lab, f_ledger(16 * S, True), P["ink"], "rm")
        d.rectangle([x0 * S, y * S, (x0 + v * scale) * S, (y + 44) * S], fill=col)
        ctext(d, x0 + v * scale + 12, y + 22, "{:,}MB".format(v), f_ledger(16 * S, True), P["ink"], "lm")
    xa, xb = x0 + 945 * scale, x0 + 1762 * scale
    d.line([xa * S, 250 * S, xb * S, 250 * S], fill=P["clay_deep"], width=2 * S)
    for xx in (xa, xb):
        d.line([xx * S, 242 * S, xx * S, 258 * S], fill=P["clay_deep"], width=2 * S)
    ctext(d, (xa + xb) / 2, 272, "−817MB(約 46%)", f_ledger(15 * S, True), P["clay_deep"])
    note(d, W, H, "プライベートメモリ。「クローディア vs DOOM」第 14 章の表より")
    save(im, "fig08_memory.png")


# ------------------------------------------------------------
# 9. 土台の改修は、みんなに効く(約 1500 組を点で)
# ------------------------------------------------------------
def fig_freelunch():
    W, H = 860, 446
    im, d = canvas(W, H)
    header(d, "土台を直すと、みんなに効く", "the free lunch")
    box(d, 40, 150, 230, 290, P["vellum_deep"], P["gold"], 2, 10)
    ctext(d, 135, 196, "SSP の改修", f_title(20 * S), P["ink"])
    mtext(d, 135, 240, "管理票は\n使う分だけ作る\n同じ定義は共有", f_voice(13 * S), P["ink_soft"], 6, "center", "mm")
    arrow(d, 238, 220, 296, 220, P["ink_soft"], 2, 10)
    # 1500 の点
    cols, rows_, gx, gy, step = 50, 30, 312, 86, 10.4
    for r in range(rows_):
        for c in range(cols):
            cx, cy = gx + c * step, gy + r * step
            if r == 0 and c == 0:
                diamond(d, cx + 3, cy + 3, 5, P["clay"])
            else:
                d.ellipse([cx * S, cy * S, (cx + 6) * S, (cy + 6) * S], fill=P["ink_faint"])
    ctext(d, gx - 2, gy - 18, "◆ 伺かDOOM(1 組)", f_voice(13 * S), P["clay_deep"], "lm")
    ctext(d, gx + cols * step, gy - 18, "● ネットワーク更新が生きているゴースト 約 1500 組", f_voice(13 * S), P["ink_soft"], "rm")
    note(d, W, H, "点ひとつがゴースト 1 組。どの点も、SSP を更新するだけで同じ改修を受け取る")
    save(im, "fig09_freelunch.png")


# ------------------------------------------------------------
# 顔アイコン(吹き出し用)。クローディアは金の輪に深赤土の縁、アンソニーは銀の輪に燕尾の縁
# ------------------------------------------------------------
def ring_face(src, box_, name, ring, rim, bg):
    face = src.crop(box_).resize((144, 144), Image.LANCZOS)
    base = Image.new("RGBA", face.size, bg + (255,))
    base.alpha_composite(face)
    mask = Image.new("L", face.size, 0)
    ImageDraw.Draw(mask).ellipse([0, 0, 143, 143], fill=255)
    out = Image.new("RGBA", face.size, (0, 0, 0, 0))
    out.paste(base, (0, 0), mask)
    dd = ImageDraw.Draw(out)
    dd.ellipse([0, 0, 143, 143], outline=rim + (255,), width=2)
    dd.ellipse([2, 2, 141, 141], outline=ring + (255,), width=4)
    out.save(os.path.join(OUT, "face_%s.png" % name), optimize=True)


def faces():
    k = 1024 / 333.0
    cbox = tuple(int(v * k) for v in (70, 10, 270, 210))   # master の顔の切り抜き(333x500 での座標)を元素材の大きさに
    for name, n in {"claudia_normal": "00", "claudia_shy": "01", "claudia_surprised": "02", "claudia_trouble": "03",
                    "claudia_down": "04", "claudia_laugh": "05", "claudia_cold": "08", "claudia_smile": "25",
                    "claudia_smug": "26", "claudia_think": "27"}.items():
        im = Image.open(os.path.join(SURF, "surface%s.png" % n)).convert("RGBA")
        ring_face(im, cbox, name, P["gold"], P["clay_deep"], P["vellum"])
    for name, n in {"anthony_normal": "10", "anthony_wide": "11"}.items():
        im = Image.open(os.path.join(SURF, "surface%s.png" % n)).convert("RGBA")
        bb = im.getbbox()
        w = bb[2] - bb[0]
        b = (int(bb[0] + w * .04), bb[1] - 50, int(bb[2] - w * .04), int(bb[1] - 50 + w * .92))
        ring_face(im, b, name, P["silver"], P["tailcoat"], P["card"])
    # ぽなさん: (0,0) の色が透過色
    for name, n in {"pona_normal": 0, "pona_trouble": 3}.items():
        rgb = Image.open(os.path.join(PONA, "surface%d.png" % n)).convert("RGB")
        key = rgb.getpixel((0, 0))
        im = rgb.convert("RGBA")
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][:3] == key:
                    px[x, y] = (0, 0, 0, 0)
        ring_face(im, (70, 28, 230, 188), name, P["edge"], P["ink_soft"], P["vellum_deep"])
    print("wrote faces")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig_layers(); fig_effort(); fig_context(); fig_kit(); fig_prune(); fig_bland()
    fig_estimate(); fig_memory(); fig_freelunch(); faces()
