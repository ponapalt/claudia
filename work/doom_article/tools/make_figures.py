# -*- coding: utf-8 -*-
"""claudia_vs_doom の図表を作る。python make_figures.py で img/ に出力する。"""
import os, glob
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "img")
DOOM = r"D:/ssp_src_set/ssp/ghost/ssp_doom"
CLAU = os.path.normpath(os.path.join(HERE, "..", "..", "..", "shell", "master"))

for f in ["C:/Windows/Fonts/NotoSansJP-VF.ttf"]:
    font_manager.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans JP"
plt.rcParams["axes.unicode_minus"] = False

# 配色: 令嬢(橙・金・茶)と地獄(赤・黒)
ORANGE = "#D9772B"; GOLD = "#E3B341"; BROWN = "#5B3A1E"; CREAM = "#FFF6E6"
RED = "#B3121B"; DARK = "#1E1414"; GRAY = "#8A7F78"; BLUE = "#4A78C8"; GREEN = "#3E8E5A"

def pil_font(size, bold=False):
    f = ImageFont.truetype("C:/Windows/Fonts/NotoSansJP-VF.ttf", size)
    f.set_variation_by_name("Bold" if bold else "Regular")
    return f

def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=110, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)
    print("wrote", name)

def style(ax, title=None):
    ax.set_facecolor(CREAM)
    for s in ax.spines.values():
        s.set_color(BROWN)
    if title:
        ax.set_title(title, fontsize=16, color=BROWN, fontweight="bold", pad=12)

# ------------------------------------------------------------
# 1. タイル方式の解剖図: 本物のゲーム画面 → 16 色 3x3 タイル → 窓 56 枚
# ------------------------------------------------------------
def fig_tiles():
    src = Image.open(os.path.join(DOOM, "shell/master/surface12.png")).convert("RGB")  # 480x252
    pal = []
    for i in range(16):
        im = Image.open(os.path.join(DOOM, "shell/tiles/surface%d.png" % (1000 + i))).convert("RGB")
        pal.append(im.getpixel((1, 1)))
    small = src.resize((160, 84), Image.BOX)
    pimg = Image.new("P", (1, 1))
    flat = []
    for c in pal:
        flat += list(c)
    flat += [0] * (768 - len(flat))
    pimg.putpalette(flat)
    q = small.quantize(palette=pimg, dither=Image.Dither.NONE).convert("RGB")
    big = q.resize((480, 252), Image.NEAREST)

    S = 2
    W = 480 * S
    canvas = Image.new("RGB", (W * 2 + 60, 252 * S + 150), CREAM)
    d = ImageDraw.Draw(canvas)
    canvas.paste(src.resize((W, 252 * S), Image.NEAREST), (20, 90))
    mos = big.resize((W, 252 * S), Image.NEAREST)
    canvas.paste(mos, (W + 40, 90))
    # 窓の境界 8x7(1 窓 = 20x12 タイル = 60x36 px)
    ox, oy = W + 40, 90
    for i in range(9):
        x = ox + i * 60 * S
        d.line([(x, oy), (x, oy + 252 * S)], fill=GOLD, width=3)
    for j in range(8):
        y = oy + j * 36 * S
        d.line([(ox, y), (ox + W, y)], fill=GOLD, width=3)
    n = 1
    for j in range(7):
        for i in range(8):
            d.text((ox + i * 120 + 6, oy + j * 72 + 4), str(n), fill="white", font=pil_font(16, True),
                   stroke_width=2, stroke_fill="black")
            n += 1
    d.text((20, 20), "原作どおりの画面(480×252)", fill=BROWN, font=pil_font(30, True))
    d.text((W + 40, 20), "伺かDOOMの tiles 方式: 3×3 ドット・16 色のタイルで描き直し、キャラ窓 56 体で敷き詰める",
           fill=BROWN, font=pil_font(22, True))
    d.text((W + 40, 54), "1 窓 = 20×12 タイル(240 マス)。窓の境目を金の線で描きました(ここにステータスバー窓など 2 体が加わって 58 体)",
           fill=BROWN, font=pil_font(17))
    d.text((20, 252 * S + 105), "※左の絵はゴーストに入っている画像を、右はそれをわたくしが tiles 方式の 16 色に変換してみたもの",
           fill=GRAY, font=pil_font(18))
    canvas.save(os.path.join(OUT, "fig01_tiles_anatomy.png"))
    print("wrote fig01")

    # パレット図
    pal_img = Image.new("RGB", (16 * 70 + 20, 150), CREAM)
    d = ImageDraw.Draw(pal_img)
    for i, c in enumerate(pal):
        d.rectangle([10 + i * 70, 40, 10 + i * 70 + 60, 100], fill=c, outline=BROWN, width=2)
        d.text((10 + i * 70 + 8, 106), "%d" % (1000 + i), fill=BROWN, font=pil_font(16))
    d.text((10, 8), "tiles 方式の全タイル(各 3×3 ドット。surface1000〜1015)。これで DOOM を描く", fill=BROWN, font=pil_font(20, True))
    pal_img.save(os.path.join(OUT, "fig02_palette.png"))
    print("wrote fig02")

# ------------------------------------------------------------
# 3. 数字のスケール(対数)
# ------------------------------------------------------------
def fig_scale():
    items = [
        ("キャラ窓(sakura・kero・char2〜57)", 58),
        ("1 窓のタイル(マス)", 240),
        ("1 surface の animation 定義", 3840),
        ("1 フレームに流れる \\i", 13440),
        ("シェル全体の animation 定義", 215430),
        ("surfaces.txt の大きさ(KB)", 24824),
        ("アニメーション管理情報(task)", 12500000),
    ]
    items.sort(key=lambda x: x[1])
    fig, ax = plt.subplots(figsize=(11, 5.6))
    fig.patch.set_facecolor(CREAM)
    style(ax, "伺かは万里を超える ―― 伺かDOOM の数字(対数目盛)")
    cols = [GOLD if v < 1e6 else RED for _, v in items]
    ax.barh([n for n, _ in items], [v for _, v in items], color=cols, edgecolor=BROWN)
    ax.set_xscale("log")
    for i, (_, v) in enumerate(items):
        ax.text(v * 1.15, i, "{:,}".format(v), va="center", fontsize=12, color=BROWN, fontweight="bold")
    ax.set_xlim(10, 1e9)
    ax.axvline(1, color="k")
    ax.text(2e7, 0.2, "ふつうのゴーストは\nanimation 数十〜数百", fontsize=11, color=GRAY, ha="center")
    ax.tick_params(colors=BROWN)
    save(fig, "fig03_scale.png")

# ------------------------------------------------------------
# 4. 厨房のたとえ: task の作り置き vs 注文が来てから
# ------------------------------------------------------------
def fig_kitchen():
    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    fig.patch.set_facecolor(CREAM)
    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(-1.2, 10); ax.axis("off")
    # 左: 作り置き
    ax = axes[0]
    ax.set_title("改修前: 全テーブルに全メニューを作り置き", fontsize=15, color=RED, fontweight="bold")
    import random
    random.seed(4)
    for t in range(12):
        x = 0.6 + (t % 4) * 2.3; y = 6.3 - (t // 4) * 2.6
        ax.add_patch(FancyBboxPatch((x, y), 1.9, 1.9, boxstyle="round,pad=0.05", fc="#F2D7B6", ec=BROWN))
        for k in range(60):
            ax.add_patch(Rectangle((x + 0.1 + (k % 10) * 0.17, y + 0.1 + (k // 10) * 0.28), 0.13, 0.2,
                                   fc=random.choice([RED, ORANGE, GOLD, "#C9A27E"]), ec="none"))
    ax.text(5, -0.9, "テーブル 58 卓 × メニュー 21.5 万品 = 約 1,250 万皿\n(配布記事に書かれた所要メモリは約 2.7GB)",
            ha="center", fontsize=12, color=BROWN)
    # 右: 注文制
    ax = axes[1]
    ax.set_title("改修後: 注文(表示)が来た皿だけ作る", fontsize=15, color=GREEN, fontweight="bold")
    for t in range(12):
        x = 0.6 + (t % 4) * 2.3; y = 6.3 - (t // 4) * 2.6
        ax.add_patch(FancyBboxPatch((x, y), 1.9, 1.9, boxstyle="round,pad=0.05", fc="#F2D7B6", ec=BROWN))
        for k in range(random.choice([0, 1, 2, 3])):
            ax.add_patch(Rectangle((x + 0.25 + k * 0.5, y + 0.7), 0.4, 0.45, fc=ORANGE, ec=BROWN))
    ax.text(5, -0.9, "その surface を初めて表示したときに作る\n(SSP 2.9.42「task の遅延生成」)",
            ha="center", fontsize=12, color=BROWN)
    save(fig, "fig04_kitchen.png")

# ------------------------------------------------------------
# 5. 同じ電話帳 56 冊 → 1 冊
# ------------------------------------------------------------
def fig_share():
    fig, ax = plt.subplots(figsize=(13, 5.2))
    fig.patch.set_facecolor(CREAM)
    ax.set_xlim(0, 13); ax.set_ylim(0, 5.2); ax.axis("off")
    for i in range(56):
        x = 0.3 + (i % 14) * 0.42; y = 3.6 - (i // 14) * 0.95
        ax.add_patch(Rectangle((x, y), 0.34, 0.8, fc=RED if i % 7 else "#8E0E15", ec=DARK, lw=0.8))
        ax.text(x + 0.17, y + 0.4, "3840", rotation=90, ha="center", va="center", color="white", fontsize=6)
    ax.text(3.2, 4.75, "surface20, 30, 40 … 570 の 56 冊", ha="center", fontsize=13, color=BROWN, fontweight="bold")
    ax.text(3.2, 0.25, "中身は 1 文字残らず同じ(計 21.5 万の animation 定義)", ha="center", fontsize=12, color=BROWN)
    ax.add_patch(FancyArrowPatch((6.5, 2.5), (8.6, 2.5), arrowstyle="simple", mutation_scale=40, color=GOLD))
    ax.text(7.55, 3.1, "中身を比べて\n寄せる", ha="center", fontsize=12, color=BROWN, fontweight="bold")
    ax.add_patch(Rectangle((9.6, 1.0), 1.4, 3.0, fc=GOLD, ec=BROWN, lw=2))
    ax.text(10.3, 2.5, "3840\n\n共有", ha="center", va="center", fontsize=16, color=BROWN, fontweight="bold")
    ax.text(10.3, 0.4, "SSP 2.9.42", ha="center", fontsize=11, color=BROWN)
    ax.text(12.0, 2.5, "書き換えたい人は\n自分用に複写してから", ha="center", va="center", fontsize=10, color=GRAY)
    save(fig, "fig05_share.png")

# ------------------------------------------------------------
# 6. 線形探索 vs 二分探索
# ------------------------------------------------------------
def fig_lookup():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5), gridspec_kw={"width_ratios": [1.4, 1]})
    fig.patch.set_facecolor(CREAM)
    ax = axes[0]
    style(ax, "\\i[3839] を探すのに何回見る?")
    ax.bar(["改修前\n(頭から順に)", "改修後\n(二分探索)"], [3840, 12], color=[RED, GREEN], edgecolor=BROWN)
    ax.set_yscale("log")
    ax.text(0, 3840 * 1.2, "最悪 3,840 回", ha="center", fontsize=13, color=RED, fontweight="bold")
    ax.text(1, 12 * 1.3, "12 回", ha="center", fontsize=13, color=GREEN, fontweight="bold")
    ax.set_ylim(1, 20000)
    ax.tick_params(colors=BROWN)
    ax = axes[1]
    style(ax, "1 フレーム(57ms)あたりの探し物")
    ax.axis("off")
    txt = ("\\i が 13,440 個\n× 毎回 3,840 件を頭から\n\n= 模型の見積もりで\n   1 フレーム 54〜70ms\n\n"
           "…1 フレームは 57ms ですのよ?\n探し物だけで時間切れ。")
    ax.text(0.05, 0.5, txt, fontsize=14, color=BROWN, va="center", transform=ax.transAxes)
    save(fig, "fig06_lookup.png")

# ------------------------------------------------------------
# 7. embed の雪だるま
# ------------------------------------------------------------
def fig_embed():
    fig, ax = plt.subplots(figsize=(11, 5))
    fig.patch.set_facecolor(CREAM)
    style(ax, "\\![embed] の雪だるま ―― 実行済みの台本を抱えたまま膨らむ")
    t = list(range(0, 61))
    ax.plot(t, [219 * x / 60 for x in t], color=RED, lw=4, label="\\![embed] を繰り返す(1 分で約 219MB)")
    ax.plot(t, [0.208] * len(t), color=GREEN, lw=4, label="\\![embedrestart](常に 1 フレーム分 約 208KB)")
    ax.set_xlabel("プレイ時間(秒)", color=BROWN); ax.set_ylabel("スクリプトの大きさ(MB)", color=BROWN)
    ax.legend(loc="upper left", fontsize=12, facecolor="white")
    ax.annotate("ここまで来ると\nもはや台本ではなく\n電話帳の山", xy=(50, 182), xytext=(12, 150), fontsize=12, color=BROWN,
                arrowprops=dict(arrowstyle="->", color=BROWN))
    ax.tick_params(colors=BROWN)
    save(fig, "fig07_embed.png")

# ------------------------------------------------------------
# 8. ビフォーアフターまとめ(マイクロ秒/秒)
# ------------------------------------------------------------
def fig_speedups():
    data = [
        ("バルーンの文字幅を測る\n(1 回, μs)", 12.2, 3.6),
        ("拡縮面の後片付け\n(1 回, ×100μs)", 5.45, 4.05),
        ("debounce の Trigger\n(1 回, ×0.01μs)", 63, 4),
        ("YAYA 辞書の読み込み\n(秒)", 7.8, 2.1),
        ("YAYA RE_REPLACE 104K字\n(ms)", 8.6, 3.1),
        ("YAYA REPLACE 104K字\n(×10ms)", 12.5, 0.1),
        ("SSP のフルリビルド\n(×10 秒)", 15.6, 5.0),
    ]
    fig, ax = plt.subplots(figsize=(16, 6.5))
    fig.patch.set_facecolor(CREAM)
    style(ax, "ネジを締め直した成果(左: 改修前 / 右: 改修後)")
    import numpy as np
    x = np.arange(len(data))
    ax.bar(x - 0.2, [d[1] for d in data], 0.4, color=RED, label="改修前", edgecolor=BROWN)
    ax.bar(x + 0.2, [d[2] for d in data], 0.4, color=GREEN, label="改修後", edgecolor=BROWN)
    for i, d in enumerate(data):
        ax.text(i, max(d[1], d[2]) + 1.5, "×%.1f" % (d[1] / d[2]) if d[1] / d[2] < 100 else "×125+",
                ha="center", fontsize=13, color=BROWN, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels([d[0] for d in data], fontsize=10, color=BROWN)
    ax.set_ylim(0, 72)
    ax.legend(fontsize=12)
    ax.text(6.5, 66, "※単位は項目ごとにバラバラですわ。\n  比べるのは同じ項目の左右だけになさい", ha="right", fontsize=10, color=GRAY)
    save(fig, "fig08_speedups.png")

# ------------------------------------------------------------
# 9. 拡縮面の後片付け: 全面塗り vs 帯だけ
# ------------------------------------------------------------
def fig_scalesurface():
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    fig.patch.set_facecolor(CREAM)
    for ax, title, mode in [(axes[0], "改修前: 毎回キャンバス全部を塗りつぶす", 0), (axes[1], "改修後: 前回はみ出した帯だけ消す", 1)]:
        ax.set_xlim(0, 10); ax.set_ylim(0, 7); ax.axis("off")
        ax.set_title(title, fontsize=14, color=RED if mode == 0 else GREEN, fontweight="bold")
        ax.add_patch(Rectangle((0.5, 0.5), 9, 6, fc="#F4C9C9" if mode == 0 else "white", ec=BROWN, lw=2))
        ax.add_patch(Rectangle((0.5, 3.0), 3.5, 3.5, fc=ORANGE, ec=BROWN))
        ax.text(2.25, 4.75, "今回の絵", ha="center", fontsize=12, color="white", fontweight="bold")
        if mode == 1:
            ax.add_patch(Rectangle((4.0, 2.0), 1.5, 4.5, fc="#F4C9C9", ec=RED, ls="--"))
            ax.add_patch(Rectangle((0.5, 2.0), 3.5, 1.0, fc="#F4C9C9", ec=RED, ls="--"))
            ax.add_patch(Rectangle((0.5, 2.0), 5.0, 4.5, fc="none", ec=GRAY, ls=":", lw=2))
            ax.text(7.5, 1.3, "点線 = 前回までに汚した範囲\n赤 = 今回消す帯", ha="center", fontsize=10, color=BROWN)
        else:
            ax.text(5, 1.3, "ピンク = 毎フレーム塗る範囲(全面)", ha="center", fontsize=10, color=BROWN)
        ax.text(9.3, 6.7, "全 surface の外接枠で作った大きなキャンバス", ha="right", fontsize=9, color=GRAY)
    save(fig, "fig09_scalesurface.png")

# ------------------------------------------------------------
# 10. タイマの張り直し
# ------------------------------------------------------------
def fig_debounce():
    fig, ax = plt.subplots(figsize=(12, 3.8))
    fig.patch.set_facecolor(CREAM)
    style(ax, "2 秒間に 201 回つつかれたとき、目覚まし時計を何回かけ直す?")
    ax.barh(["改修前", "改修後"], [201, 13], color=[RED, GREEN], edgecolor=BROWN)
    ax.text(203, 0, "201 回(つつかれるたびに)", va="center", fontsize=12, color=RED, fontweight="bold")
    ax.text(15, 1, "11〜14 回(本当に必要なときだけ)", va="center", fontsize=12, color=GREEN, fontweight="bold")
    ax.set_xlim(0, 300)
    ax.tick_params(colors=BROWN)
    save(fig, "fig10_debounce.png")

# ------------------------------------------------------------
# 11. 時系列
# ------------------------------------------------------------
def fig_timeline():
    ev = [
        ("12/03", "ゴースト公開\n(Advent Calendar 3 日目)", RED),
        ("12/04", "task 遅延生成\n+ 同じ定義の共有", ORANGE),
        ("12/04", "SSP 2.9.42", GOLD),
        ("12/04", "番号引きを二分探索\n\\![embedrestart] 新設", ORANGE),
        ("12/04", "表の部品を新設\n(1 種類に統一)", ORANGE),
        ("12/05", "文字幅の測り方", ORANGE),
        ("12/05", "拡縮面の後片付け", ORANGE),
        ("12/05", "debounce", ORANGE),
        ("12/05", "YAYA Tc608-7 / Tc608-8\n辞書読み込み・正規表現", BLUE),
        ("12/05", "SSP 2.9.43", GOLD),
    ]
    fig, ax = plt.subplots(figsize=(15, 5))
    fig.patch.set_facecolor(CREAM)
    ax.set_xlim(-0.5, len(ev) - 0.5); ax.set_ylim(-3, 3); ax.axis("off")
    ax.axhline(0, color=BROWN, lw=3)
    for i, (d, t, c) in enumerate(ev):
        up = 1 if i % 2 == 0 else -1
        ax.plot(i, 0, "o", ms=16, color=c, mec=BROWN)
        ax.plot([i, i], [0, up * 0.9], color=BROWN, lw=1)
        ax.text(i, up * 1.0, t, ha="center", va="bottom" if up > 0 else "top", fontsize=10, color=BROWN, fontweight="bold")
        ax.text(i, -up * 0.35, d, ha="center", va="center", fontsize=9, color=GRAY)
    ax.set_title("令嬢の 48 時間 ―― 公開から 2 日でバージョンが 2 つ上がりましたわ", fontsize=16, color=BROWN, fontweight="bold")
    save(fig, "fig11_timeline.png")

# ------------------------------------------------------------
# 12. 外れたネジのスコアボード
# ------------------------------------------------------------
def fig_scoreboard():
    rows = [
        ("1,250 万個の task を全部作り置き", "注文制(遅延生成)", "SSP 2.9.42"),
        ("同じ定義を 56 冊も持つ", "1 冊を共有", "SSP 2.9.42"),
        ("3,840 件を毎回頭から探す", "二分探索", "SSP 2.9.43"),
        ("台本が 1 分で 219MB に膨らむ", "\\![embedrestart]", "SSP 2.9.43"),
        ("文字 1 つ測るたびに窓の DC を借りる", "測定専用 DC", "SSP 2.9.43"),
        ("毎フレーム全面を塗りつぶす", "はみ出した帯だけ", "SSP 2.9.43"),
        ("つつかれるたびにタイマをかけ直す", "必要なときだけ", "SSP 2.9.43"),
        ("辞書の長い行で 2 乗の時間", "位置を進めて読む", "YAYA Tc608-7"),
        ("REPLACE が後ろを詰め直す", "一度に組み立てる", "YAYA Tc608-8"),
    ]
    W, H = 1200, 90 + 62 * len(rows) + 40
    im = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(im)
    d.text((30, 22), "外れたネジ・締め直したネジ 一覧", fill=GOLD, font=pil_font(34, True))
    for i, (a, b, r) in enumerate(rows):
        y = 90 + i * 62
        d.rounded_rectangle([20, y, W - 20, y + 54], 10, fill="#3A2420", outline=GOLD, width=2)
        d.text((40, y + 13), "🔩" if False else "×", fill="#FF5A5A", font=pil_font(26, True))
        d.text((80, y + 14), a, fill="white", font=pil_font(22))
        d.text((640, y + 14), "→ " + b, fill="#9BE39B", font=pil_font(22, True))
        d.text((1040, y + 17), r, fill=GOLD, font=pil_font(16))
    d.text((30, H - 34), "ほかに、途中で見つけた昔からのバグも 4 件ほど直しましたの(本文を参照)", fill=GRAY, font=pil_font(16))
    im.save(os.path.join(OUT, "fig12_scoreboard.png"))
    print("wrote fig12")

# ------------------------------------------------------------
# 13. プロファイラの容疑者一覧
# ------------------------------------------------------------
def fig_suspects():
    rows = [
        ("文字幅を測るたびに窓の道具箱(DC)を借りて返す", 17, "balloon", "逮捕"),
        ("yaya_base が毎回 208KB にかけるタグ除去の正規表現", 11, "tiles", "ゴースト側の宿題"),
        ("そのたびのフォントの選び直し", 8, "balloon", "逮捕"),
        ("アニメーションの管理票の全件巡回", 7.6, "tiles", "見逃し(危険が大きい)"),
        ("キャンバスの全面塗りつぶし", 4.7, "tiles", "半分逮捕"),
        ("タイマのかけ直し", 1.5, "balloon", "逮捕"),
        ("作業フォルダの切り替え", 0.6, "共通", "放免"),
    ]
    fig, ax = plt.subplots(figsize=(13, 5.6))
    fig.patch.set_facecolor(CREAM)
    style(ax, "自前のサンプリングプロファイラが挙げた容疑者(全サンプルに占める割合)")
    rows = rows[::-1]
    cols = [GREEN if r[3].startswith("逮捕") else (GOLD if "半分" in r[3] else (GRAY if r[3] in ("放免",) or "見逃し" in r[3] else RED)) for r in rows]
    ax.barh(["%s [%s]" % (r[0], r[2]) for r in rows], [r[1] for r in rows], color=cols, edgecolor=BROWN)
    for i, r in enumerate(rows):
        ax.text(r[1] + 0.3, i, "%g%%  %s" % (r[1], r[3]), va="center", fontsize=11, color=BROWN)
    ax.set_xlim(0, 27)
    ax.tick_params(colors=BROWN)
    save(fig, "fig13_suspects.png")

# ------------------------------------------------------------
# 顔アイコン(本文の吹き出し用)
# ------------------------------------------------------------
def faces():
    spec = {"claudia_normal": 0, "claudia_surprised": 2, "claudia_trouble": 4, "claudia_laugh": 5, "claudia_smug": 8,
            "anthony_normal": 10, "anthony_surprised": 19}
    for name, n in spec.items():
        im = Image.open(os.path.join(CLAU, "surface%d.png" % n)).convert("RGBA")
        if name.startswith("claudia"):
            box = (70, 10, 270, 210)
        else:
            bb = im.getbbox(); box = (bb[0] - 10, bb[1] - 10, bb[2] + 10, bb[1] + (bb[2] - bb[0]) + 10)
        face = im.crop(box).resize((140, 140), Image.LANCZOS)
        bg = Image.new("RGBA", face.size, (255, 246, 230, 255))
        bg.alpha_composite(face)
        mask = Image.new("L", face.size, 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 139, 139], fill=255)
        out = Image.new("RGBA", face.size, (0, 0, 0, 0))
        out.paste(bg, (0, 0), mask)
        ImageDraw.Draw(out).ellipse([1, 1, 138, 138], outline=(217, 119, 43, 255), width=4)
        out.save(os.path.join(OUT, "face_%s.png" % name))
    print("wrote faces")

PONA = r"D:\seibihan\housekeeper\couperin\ponapalt\shell\master"  # ぽなさんの立ち絵(リポジトリの外。(0,0) のマゼンタが透過色)

def pona_face():
    # ぽなさんの立ち絵(ご本人の許可を得て使用)から、顔アイコンを作る。0 = 素、3 = 困惑
    for name, n in {"pona_normal": 0, "pona_trouble": 3}.items():
        rgb = Image.open(os.path.join(PONA, "surface%d.png" % n)).convert("RGB")
        key = rgb.getpixel((0, 0))
        im = rgb.convert("RGBA")
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                if px[x, y][:3] == key:
                    px[x, y] = (0, 0, 0, 0)
        face = im.crop((70, 28, 230, 188)).resize((140, 140), Image.LANCZOS)
        bg = Image.new("RGBA", face.size, (255, 246, 230, 255))
        bg.alpha_composite(face)
        mask = Image.new("L", face.size, 0)
        ImageDraw.Draw(mask).ellipse([0, 0, 139, 139], fill=255)
        out = Image.new("RGBA", face.size, (0, 0, 0, 0))
        out.paste(bg, (0, 0), mask)
        ImageDraw.Draw(out).ellipse([1, 1, 138, 138], outline=(217, 119, 43, 255), width=4)
        out.save(os.path.join(OUT, "face_%s.png" % name))
    print("wrote pona faces")

# ------------------------------------------------------------
# ゴーストの素材(表情・数字)を並べた飾り
# ------------------------------------------------------------
def doom_strip():
    fs = ["shell/master/surface59%02d.png" % i for i in range(1, 14)]
    ims = [Image.open(os.path.join(DOOM, f)).convert("RGBA") for f in fs if os.path.exists(os.path.join(DOOM, f))]
    sc = 3
    W = sum(i.width * sc + 6 for i in ims)
    out = Image.new("RGBA", (W, 46 * sc), (30, 20, 20, 255))
    x = 0
    for i in ims:
        out.alpha_composite(i.resize((i.width * sc, i.height * sc), Image.NEAREST), (x, 0)); x += i.width * sc + 6
    out.save(os.path.join(OUT, "doom_faces_strip.png"))
    # 状態表示バー
    bar = Image.open(os.path.join(DOOM, "shell/master/surface5.png")).convert("RGBA")
    bar.resize((bar.width * 2, bar.height * 2), Image.NEAREST).save(os.path.join(OUT, "doom_statusbar.png"))
    title = Image.open(os.path.join(DOOM, "shell/master/surface0.png")).convert("RGB")
    title.resize((960, 504), Image.NEAREST).save(os.path.join(OUT, "doom_title.png"))
    print("wrote doom strips")

# ------------------------------------------------------------
# 14. 延長戦: 点呼 5 周(手を挙げているのは 240 人だけ)
# ------------------------------------------------------------
def fig_rollcall():
    import numpy as np
    rng = np.random.default_rng(6)
    W_, H_ = 256, 240                       # 61,440 人
    grid = np.zeros((H_, W_), dtype=np.uint8)
    grid.flat[rng.choice(W_ * H_, 240, replace=False)] = 1
    img = np.zeros((H_, W_, 3))
    base = np.array([0xE6, 0xD2, 0xB8]) / 255.0
    hot = np.array([0xD9, 0x77, 0x2B]) / 255.0
    img[:] = base
    # 手を挙げている人は 1 セルでは見えないので、3x3 に太らせて描く
    ys, xs = np.nonzero(grid)
    for y, x in zip(ys, xs):
        img[max(0, y - 1):y + 2, max(0, x - 1):x + 2] = hot

    fig = plt.figure(figsize=(13, 5.6))
    fig.patch.set_facecolor(CREAM)
    ax1 = fig.add_axes([0.02, 0.06, 0.40, 0.76])
    ax1.imshow(img, interpolation="nearest")
    ax1.set_xticks([]); ax1.set_yticks([])
    for s in ax1.spines.values():
        s.set_color(BROWN)
    ax1.set_title("改修前: 先生は 61,440 人の名前を 1 フレームに約 5 周呼ぶ", fontsize=13, color=RED, fontweight="bold")
    fig.text(0.22, 0.015, "橙 = 手を挙げている(動いている)人は 240 人、全体の 0.39%", ha="center", fontsize=11, color=BROWN)

    ax2 = fig.add_axes([0.52, 0.16, 0.45, 0.66])
    style(ax2, "tiles256 の CPU(プロファイラの実測)")
    labels = ["全体", "点呼だけ"]
    before = [5.9, 3.8]
    after = [1.59, 0.05]
    x = np.arange(2)
    ax2.bar(x - 0.19, before, 0.36, color=RED, edgecolor=BROWN, label="改修前")
    ax2.bar(x + 0.19, after, 0.36, color=GREEN, edgecolor=BROWN, label="改修後: 手を挙げた人の名簿だけ呼ぶ")
    for i in range(2):
        ax2.text(x[i] - 0.19, before[i] + 0.12, "%.2g コア" % before[i] if before[i] >= 1 else "%.2f" % before[i], ha="center", fontsize=12, color=BROWN)
        ax2.text(x[i] + 0.19, after[i] + 0.12, ("約 %.2f コア" % after[i]) if after[i] < 0.1 else "約 %.1f コア" % after[i], ha="center", fontsize=12, color=BROWN)
    ax2.set_xticks(x); ax2.set_xticklabels(labels, fontsize=13, color=BROWN)
    ax2.set_ylim(0, 7.2)
    ax2.set_ylabel("CPU コア数", color=BROWN)
    ax2.tick_params(colors=BROWN)
    ax2.legend(loc="upper right", fontsize=11, facecolor=CREAM, edgecolor=BROWN)
    fig.text(0.745, 0.015, "ゲームの速さ(FPS)は測っていません。空いた分は YAYA が律速になりました", ha="center", fontsize=10.5, color=GRAY)
    save(fig, "fig14_rollcall.png")

# ------------------------------------------------------------
# 15. 延長戦: 名刺を作るのに A3 の台紙を塗っていた(窓 60x36、画用紙 480x252)
# ------------------------------------------------------------
def fig_canvas56():
    fig, ax = plt.subplots(figsize=(13, 5.4))
    fig.patch.set_facecolor(CREAM)
    ax.set_facecolor(CREAM)
    ax.set_xlim(0, 13); ax.set_ylim(0, 5.6); ax.axis("off")
    s = 0.0125                              # 1px = 0.0125 単位(480px = 6)
    # 左: 改修前の画用紙 480x252
    ax.add_patch(Rectangle((0.4, 0.8), 480 * s, 252 * s, fc="#F4C9C9", ec=RED, lw=2.5))
    ax.add_patch(Rectangle((0.4, 0.8 + (252 - 36) * s), 60 * s, 36 * s, fc=ORANGE, ec=BROWN, lw=1.5))
    ax.text(0.4 + 480 * s / 2, 0.8 + 252 * s / 2 - 0.1, "毎フレーム、ここを全部塗る\n480 × 252", ha="center", va="center", fontsize=17, color=RED, fontweight="bold")
    ax.annotate("実際の窓は 60 × 36", xy=(0.4 + 60 * s, 0.8 + (252 - 18) * s), xytext=(0.4 + 60 * s + 0.35, 0.8 + 252 * s + 0.55),
                fontsize=12, color=BROWN, arrowprops=dict(arrowstyle="->", color=BROWN))
    ax.text(0.4 + 480 * s / 2, 0.35, "改修前: 窓の大きさは名刺なのに、台紙は A3", ha="center", fontsize=13, color=RED, fontweight="bold")
    # 右: 改修後
    rx = 8.2
    ax.add_patch(Rectangle((rx, 0.8 + (252 - 36) * s), 60 * s, 36 * s, fc=ORANGE, ec=BROWN, lw=1.5))
    ax.text(rx + 60 * s + 0.2, 0.8 + (252 - 18) * s, "← 60 × 36。ここだけ塗る", va="center", fontsize=13, color=GREEN, fontweight="bold")
    ax.text(rx + 0.0, 3.0, "面積 56 分の 1", fontsize=30, color=GREEN, fontweight="bold")
    ax.text(rx, 1.55, "CPU 1.443 → 1.395 コア\nメモリ 1,081 → 961MB\n(メモリが減った理由は確かめていません)", fontsize=12, color=BROWN, linespacing=1.6)
    ax.text(rx + 2.2, 0.35, "改修後: 台紙も名刺の大きさに合わせる", ha="center", fontsize=13, color=GREEN, fontweight="bold")
    save(fig, "fig15_canvas56.png")

# ------------------------------------------------------------
# 16. 延長戦: 第 9 章「見逃した怪物たち」その後
# ------------------------------------------------------------
def fig_overtime_board():
    # (項目, 当時の扱い, 結末, 補足, 判子, 判子の色)
    G = "#FF5A5A"; Y = "#F2C94C"; B = "#7FB5FF"; P = "#C9A0FF"
    rows = [
        ("アニメの管理票を毎回全部点呼", "見送り", "手を挙げた人の名簿だけ呼ぶ", "全体 5.9 → 1.6 コア", "回収", G),
        ("毎フレーム、台紙を全面塗りつぶす", "見送り", "台紙を窓の大きさに合わせる", "塗る面積 56 分の 1", "回収", G),
        ("キャラ窓ごとの大きなキャンバス", "放置", "なぜか約 120MB 減った", "減った理由は未確認", "謎", Y),
        ("タグ除去の正規表現(ゴースト側)", "宿題", "作者さんが提出", "伺かDOOM ver1.1", "回収", G),
        ("embed の膨張(ゴースト側)", "宿題", "作者さんが提出", "伺かDOOM ver1.1", "回収", G),
        ("YAYA の辞書のメモリ", "未着手", "205MB → 76MB(yaya.exe 単体)", "同梱 yaya.dll は Tc608-8 のまま", "宿題", B),
        ("読み込み途中のメモリの山(約 230MB)", "放置", "放置のまま", "手を付けていません", "据置", P),
        ("全部まとめての測り直し", "未実施", "実施(条件が違うので参考値)", "tiles 1.74→1.54 コア", "回収", G),
    ]
    W, H = 1300, 130 + 66 * len(rows) + 56
    im = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(im)
    d.text((30, 20), "第 9 章「見逃した怪物たち」その後", fill=GOLD, font=pil_font(34, True))
    d.text((30, 70), "延長戦で、表のほぼ全部に判子が押されましたわ(押されていない行もあります)", fill="#E8D8C0", font=pil_font(19))
    for i, (a_, st, b_, note, stamp, col) in enumerate(rows):
        y = 118 + i * 66
        d.rounded_rectangle([20, y, W - 20, y + 58], 10, fill="#3A2420", outline=GOLD, width=2)
        d.text((40, y + 15), a_, fill="white", font=pil_font(21))
        d.text((430, y + 17), st, fill="#FF8A8A", font=pil_font(17, True))
        d.text((520, y + 13), "→ " + b_, fill="#9BE39B", font=pil_font(21, True))
        d.text((985, y + 19), note, fill=GOLD, font=pil_font(15))
        cx = W - 62
        d.ellipse([cx - 30, y + 2, cx + 30, y + 56], outline=col, width=3)
        d.text((cx - 18, y + 15), stamp, fill=col, font=pil_font(18, True))
    d.text((30, H - 40), "ただし、ゲームの速さ(FPS)を測ったのは作者さんだけで、わたくしは測っていませんの", fill=GRAY, font=pil_font(16))
    im.save(os.path.join(OUT, "fig16_overtime_board.png"))
    print("wrote fig16")

# ------------------------------------------------------------
# 17. 延長戦 2: 無料の昼食の献立表
# ------------------------------------------------------------
def fig_lunch_menu():
    rows = [
        ("一皿目", "本編", "SSP 2.9.42〜43\nYAYA Tc608-7・8", "ver1.1",
         "yaya.dll と SSP の差し替え\n＋ 宿題 2 つを作者さんが提出", "平均 FPS +27.6%〜+39.2%\n(作者さんの測定)"),
        ("二皿目", "延長戦", "SSP 2.9.44\nYAYA Tc608-9・10", "ver1.2",
         "yaya.dll を差し替えただけ", "10.08 → 12.29 FPS\nCPU 7.93 → 1.39 コア\n(作者さんの測定。SSP も同時に更新)"),
        ("三皿目", "延長戦 2", "YAYA Tc608-11", "まだ",
         "yaya.dll を差し替えるだけの\nはず(まだ配られていません)", "計算 98 → 25ms\n(yaya.exe 単体の実測)"),
    ]
    W, H = 1400, 150 + 150 * len(rows) + 60
    im = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(im)
    d.text((30, 18), "もう終わったはずの、無料の昼食", fill=GOLD, font=pil_font(36, True))
    d.text((30, 70), "クローディア嬢が、ゴースト達限定でまだ振る舞っていますの(数え方はぽなさん流)", fill="#E8D8C0", font=pil_font(19))
    heads = [(40, "皿"), (230, "中身(更新したもの)"), (520, "配られた版"), (680, "ゴースト側の手間"), (1000, "結果")]
    for x, t in heads:
        d.text((x, 112), t, fill=GRAY, font=pil_font(17, True))
    for i, (dish, ep, what, ver, effort, res) in enumerate(rows):
        y = 146 + i * 150
        last = (i == len(rows) - 1)
        d.rounded_rectangle([20, y, W - 20, y + 138], 12, fill="#3A2420", outline=(ORANGE if last else GOLD), width=(4 if last else 2))
        d.text((40, y + 22), dish, fill="white", font=pil_font(30, True))
        d.text((40, y + 74), ep, fill=GOLD, font=pil_font(21))
        d.multiline_text((230, y + 30), what, fill="white", font=pil_font(21), spacing=8)
        d.text((520, y + 46), ver, fill=("#FF9B6B" if last else "#9BE39B"), font=pil_font(28, True))
        d.multiline_text((680, y + 30), effort, fill="white", font=pil_font(19), spacing=8)
        d.multiline_text((1000, y + 26), res, fill=GOLD, font=pil_font(19), spacing=8)
    d.text((30, H - 42), "ver1.2 の nar に入っている yaya.dll は Tc608-10 です。Tc608-11 の恩恵は、配られるまで利用者には届きません", fill=GRAY, font=pil_font(16))
    im.save(os.path.join(OUT, "fig17_lunch_menu.png"))
    print("wrote fig17")

# ------------------------------------------------------------
# 18. 延長戦 2: 配列の要素を読むたびに「閲覧申込書」を書いていた
# ------------------------------------------------------------
def fig_slip():
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.8))
    fig.patch.set_facecolor(CREAM)
    for ax in axes:
        ax.set_xlim(0, 10); ax.set_ylim(0, 8); ax.axis("off"); ax.set_facecolor(CREAM)
        # 本棚(書庫の棚)
        for k in range(5):
            ax.add_patch(Rectangle((0.5 + k * 1.1, 5.2), 0.9, 1.7, fc=GOLD if k != 2 else ORANGE, ec=BROWN, lw=1.5))
        ax.text(3.0, 7.25, "配列(本棚)", ha="center", fontsize=13, color=BROWN, fontweight="bold")
        ax.text(2.75, 4.7, "↑ 3 番目の 1 冊がほしい", ha="center", fontsize=11, color=BROWN)
    # 左: 改修前
    ax = axes[0]
    ax.set_title("改修前: 1 冊取るたびに申込書を書く", fontsize=15, color=RED, fontweight="bold")
    ax.add_patch(FancyBboxPatch((0.6, 2.2), 3.4, 1.7, boxstyle="round,pad=0.05", fc="#FFFFFF", ec=RED, lw=2))
    ax.text(2.3, 3.3, "閲覧申込書(新品)", ha="center", fontsize=12, color=RED, fontweight="bold")
    ax.text(2.3, 2.6, "[ 3 番目 , 区切り文字 ]", ha="center", fontsize=11, color=BROWN)
    ax.annotate("", xy=(5.6, 3.05), xytext=(4.1, 3.05), arrowprops=dict(arrowstyle="->", color=BROWN, lw=2))
    ax.add_patch(Rectangle((5.7, 2.2), 1.7, 1.7, fc="#E6D2B8", ec=BROWN, lw=1.5))
    ax.text(6.55, 3.05, "受付", ha="center", va="center", fontsize=13, color=BROWN)
    ax.annotate("", xy=(8.7, 1.5), xytext=(7.5, 2.6), arrowprops=dict(arrowstyle="->", color=GRAY, lw=2))
    ax.text(8.85, 0.9, "すぐ捨てる", ha="center", fontsize=12, color=GRAY)
    ax.text(5.0, 0.35, "これを 1 フレームに何十万回も", ha="center", fontsize=13, color=RED, fontweight="bold")
    # 右: 改修後
    ax = axes[1]
    ax.set_title("改修後: 棚を指さして、そのまま取る", fontsize=15, color=GREEN, fontweight="bold")
    ax.annotate("", xy=(3.0, 5.15), xytext=(3.0, 3.2), arrowprops=dict(arrowstyle="->", color=GREEN, lw=3))
    ax.text(3.0, 2.7, "3 番目! (整数ならこれで足りる)", ha="center", fontsize=13, color=GREEN, fontweight="bold")
    ax.text(5.0, 1.2, "申込書は、複雑な指定のときだけ", ha="center", fontsize=13, color=BROWN)
    ax.text(5.0, 0.35, "整数で 1 冊取るだけなら、紙は 1 枚も使わない", ha="center", fontsize=13, color=GREEN, fontweight="bold")
    save(fig, "fig18_slip.png")

# ------------------------------------------------------------
# 19. 延長戦 2: 1 フレームの計算時間と、SSP 上のワーカーの速さ
# ------------------------------------------------------------
def fig_frame_budget():
    import numpy as np
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.6), gridspec_kw={"width_ratios": [1.15, 1]})
    fig.patch.set_facecolor(CREAM)
    style(a1, "1 フレームの計算(yaya.exe 単体、ms)")
    labels = ["全体", "3D 描画\n(render)", "文字列の組み立て\n(build)"]
    before = [98, 75, 21]
    after = [25, 21, 6]
    x = np.arange(3)
    a1.bar(x - 0.19, before, 0.36, color=RED, edgecolor=BROWN, label="Tc608-10 まで")
    a1.bar(x + 0.19, after, 0.36, color=GREEN, edgecolor=BROWN, label="Tc608-11")
    for i in range(3):
        a1.text(x[i] - 0.19, before[i] + 2, "約 %d" % before[i], ha="center", fontsize=12, color=BROWN)
        a1.text(x[i] + 0.19, after[i] + 2, "約 %d" % after[i], ha="center", fontsize=12, color=BROWN)
    a1.set_xticks(x); a1.set_xticklabels(labels, fontsize=12, color=BROWN)
    a1.set_ylim(0, 115); a1.tick_params(colors=BROWN)
    a1.legend(loc="upper right", fontsize=11, facecolor=CREAM, edgecolor=BROWN)
    a1.text(1.0, -26, "内訳の合計が全体にぴったり合わないのは、時計が約 15.6ms 刻みでゆらぐためです", ha="center", fontsize=10, color=GRAY)

    style(a2, "SSP 上の、ワーカーが絵を作る速さ(回/秒)")
    lab2 = ["tiles 方式", "balloon 方式"]
    b2 = [9.3, 8.4]
    n2 = [32.9, 31.3]
    x2 = np.arange(2)
    a2.bar(x2 - 0.19, b2, 0.36, color=RED, edgecolor=BROWN, label="Tc608-8 のころ")
    a2.bar(x2 + 0.19, n2, 0.36, color=GREEN, edgecolor=BROWN, label="Tc608-11")
    for i in range(2):
        a2.text(x2[i] - 0.19, b2[i] + 0.8, "%.1f" % b2[i], ha="center", fontsize=12, color=BROWN)
        a2.text(x2[i] + 0.19, n2[i] + 0.8, "%.1f" % n2[i], ha="center", fontsize=12, color=BROWN)
    a2.axhline(17.5, xmax=0.69, color=BLUE, ls="--", lw=2)
    a2.text(1.45, 17.5, "画面に出すのは\n約 17.5 回/秒\n(57ms ごと)", ha="left", va="center", fontsize=10.5, color=BLUE, fontweight="bold")
    a2.axhline(35, xmax=0.69, color=GRAY, ls=":", lw=2)
    a2.text(1.45, 35, "原作 DOOM の\n速さ 35 回/秒", ha="left", va="center", fontsize=10.5, color=GRAY)
    a2.set_xticks(x2); a2.set_xticklabels(lab2, fontsize=12, color=BROWN)
    a2.set_ylim(0, 46); a2.set_xlim(-0.6, 2.25); a2.tick_params(colors=BROWN)
    a2.legend(loc="upper left", fontsize=11, facecolor=CREAM, edgecolor=BROWN, ncol=2)
    a2.text(0.5, -7.5, "青い線より上の分は、作っても画面に出ない(約半分は捨てている見込み)。\n画面に出る回数そのものは、わたくしは測っていません", ha="center", fontsize=10, color=GRAY)
    save(fig, "fig19_frame_budget.png")

# ------------------------------------------------------------
# 20. 延長戦 2: 半解像度と、原作解像度の見積もり
# ------------------------------------------------------------
def fig_fullres():
    import numpy as np
    fig = plt.figure(figsize=(13, 5.8))
    fig.patch.set_facecolor(CREAM)
    ax1 = fig.add_axes([0.02, 0.1, 0.27, 0.72])
    ax1.set_xlim(0, 8); ax1.set_ylim(0, 6); ax1.set_aspect("equal"); ax1.axis("off")
    for i in range(8):
        for j in range(6):
            picked = (i % 2 == 1 and j % 2 == 1)
            ax1.add_patch(Rectangle((i, 5 - j), 1, 1, fc=ORANGE if picked else "#E6D2B8", ec=BROWN, lw=1))
    ax1.set_title("いまは 4 画素に 1 画素だけ拾う", fontsize=12, color=BROWN, fontweight="bold")
    ax1.text(4, -0.7, "橙 = 色を決めるマス(160×84)\n薄い色も、形の計算の座標には入っている(320×168)", ha="center", fontsize=9.5, color=GRAY)

    ax2 = fig.add_axes([0.60, 0.16, 0.37, 0.66])
    style(ax2, "1 フレームの長さ(ms)")
    cats = ["320×168\nTc608-8 のころ\n(作者さんが SSP 上で実測)", "320×168\nTc608-11\n(見積もり)", "いまの 160×84\nTc608-11\n(実測)"]
    ys = [2, 1, 0]
    ax2.barh(ys[0], 258, color=GRAY, edgecolor=BROWN)
    ax2.text(264, ys[0], "258ms\n約 4 回/秒", va="center", fontsize=12, color=BROWN)
    ax2.barh(ys[1], 37, color=GOLD, edgecolor=BROWN, label="計算(実測)")
    ax2.barh(ys[1], 25, left=37, color=GOLD, edgecolor=BROWN, hatch="//", alpha=0.7, label="組み立てなど(見積もり)")
    ax2.text(65, ys[1], "約 62ms = 約 16 回/秒", va="center", fontsize=12, color=BROWN, fontweight="bold")
    ax2.barh(ys[2], 18, color=GREEN, edgecolor=BROWN)
    ax2.barh(ys[2], 7, left=18, color=GREEN, edgecolor=BROWN, alpha=0.6)
    ax2.text(28, ys[2], "約 25ms = 約 40 回/秒", va="center", fontsize=12, color=BROWN, fontweight="bold")
    ax2.set_yticks(ys); ax2.set_yticklabels(cats, fontsize=11, color=BROWN)
    ax2.set_xlim(0, 400); ax2.tick_params(colors=BROWN)
    ax2.legend(loc="lower right", fontsize=10.5, facecolor=CREAM, edgecolor=BROWN)
    fig.text(0.70, 0.015, "「計算」は P_Ticker×2 + R_RenderPlayerView。組み立て(約 25ms)は、いまの約 7ms を、作者さんの測定の約 3.6 倍で換算した見積もり。\nSSP の描画の 4 倍化は含みません", ha="center", fontsize=9.5, color=GRAY)
    save(fig, "fig20_fullres.png")

if __name__ == "__main__":
    import sys
    os.makedirs(OUT, exist_ok=True)
    if "pona" in sys.argv[1:]:
        pona_face()
        raise SystemExit
    if "extra2" in sys.argv[1:]:
        # 延長戦 2 の図だけ作る
        fig_lunch_menu(); fig_slip(); fig_frame_budget(); fig_fullres()
        raise SystemExit
    if "extra" in sys.argv[1:]:
        # 延長戦の図だけ作る(ほかの図は、伺かDOOM が ver1.1 になった今の素材からは作り直さない)
        fig_rollcall(); fig_canvas56(); fig_overtime_board()
        raise SystemExit
    fig_tiles(); fig_scale(); fig_kitchen(); fig_share(); fig_lookup(); fig_embed()
    fig_speedups(); fig_scalesurface(); fig_debounce(); fig_timeline(); fig_scoreboard()
    fig_suspects(); faces(); doom_strip()
