# 記事「悪役令嬢Claudia様のススメ」

Claude Code の Output style で、口調を悪役令嬢にする方法の記事（第三版）。公開先は https://note.com/ponapalt/n/n3ed91b41d3ff で、版を改めても URL は変えない。

| ファイル | 中身 |
|---|---|
| `article.md` | 原稿。図は差し込む位置に置いてある |
| `Ojousama.md` | 定義書。記事に載せるものと、`~/.claude/output-styles/Ojousama.md` に置くものの元 |
| `img/` | 図 5 枚（01〜05）と挿絵 2 枚（06、07） |
| `tools/make_figures.py` | `img/` を作る（Windows、Playwright、Chrome、Pillow が要る） |
| `tools/check.py` | 原稿の点検。定義書との一致、JSON、note に貼ると崩れる書き方 |
| `tools/mock_page.py` | 「記事ごと丸投げする」の頼み文を、公開前に手元の模擬ページで試す |

## 直すとき

1. 定義書を変えるなら、`Ojousama.md` と `article.md` のコードブロックを両方直す。
2. 図を変えるなら `python tools/make_figures.py`（番号を付けると、その図だけ）。
3. `python tools/check.py` を通す。
4. 章の番号や見出しを変えたら、第一章の頼み文（「わたくしの定義書」「第三章の spinnerVerbs」など）も合わせ、`tools/mock_page.py` で試す。

## note に貼るとき

- 題（先頭の `#` の行）は note の題の欄に入れる。図の行（`![...](img/...)`）は消して、その位置に画像を入れる。
- 地の文のバックスラッシュは、バッククォートで囲んでも貼ると消える。コードブロックに入れるか、言葉で書く（`tools/check.py` が見つける）。
- 貼ったあと、Windows のパスが崩れていないか、`CLAUDE.md` などが勝手にリンクになっていないかを見る。第二版では両方起きた。

## 内容の方針

- はじめて読む人に向けて書く。内輪の話は入れず、その設定を入れる理由を書く。
- 名前を Claude に近い Claudia にしてあるのは、別人を演じさせず、Claude のまま力を伸ばすため。定義書の「別人格ではなく、Claude が纏う姿のひとつ」と「令嬢の矜持」は弱めない。
- 設定は `~/.claude/settings.json` の一か所にまとめる。`/config` と `/output-style` は、そのプロジェクトの `.claude/settings.local.json` に保存するので、先に勧めない。

## 仕様を確かめた所（2026-12-28、Claude Code v2.1.358）

- [Output styles](https://code.claude.com/docs/en/output-styles)、[設定の一覧](https://code.claude.com/docs/en/settings-reference)、[環境変数](https://code.claude.com/docs/en/env-vars)（`CLAUDE_CODE_SIMPLE_SYSTEM_PROMPT`: `keep-coding-instructions` が働くモデル）
- [変更履歴](https://github.com/anthropics/claude-code/blob/main/CHANGELOG.md)（記事の中のバージョン番号）
- 実際に試したこと: ないスタイルの名前を指定してもエラーは出ない（`claude -p`）。記事ごとの丸投げは、模擬ページで Opus、Sonnet、Haiku とも定義書と設定を正しく写した。Haiku は確認を待たずに書き込んだ。そのあと強めた「そこで止まって」の文面は、公開した記事で試し、Opus も Sonnet も書き込む前に止まって確認を求めた（Haiku では試していない）。
