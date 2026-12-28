# GHOST.md

「悪役令嬢クローディア」に固有の情報です。AI エージェントは、作業の前に `AGENTS.md` とあわせて読みます。
作者が自由に書き換えるファイルです。

## このゴーストについて

- 伺か（ukagaka）のゴースト「悪役令嬢クローディア」。SHIORI は YAYA。
- テンプレートゴースト「紺野ややめ」（https://github.com/YAYA-shiori/konnoyayame ）をもとに作成した。
- 作者: ponapalt&claudia
- リポジトリ: https://github.com/ponapalt/claudia
- 2026年12月24日から、第二幕『お召し替え』（SVG の肖像 `Premiere`、着せ替え、動くお盆）。大きな節目は「シーズン」ではなく「幕」と呼ぶ（`docs/design-system.md` の「幕（シーズン）」）。
- ネットワーク更新: `https://ponadocs.shillest.net/claudia/`（GitHub Pages。独自ドメインで、`ponapalt.github.io/claudia/` はここへ転送される）。`On_homeurl` は `ghost/master/dic/normal/yaya_homeurl.dic` と `ghost/master/dic/emerg/yaya_homeurl.dic` の 2 か所に書く。
  - 配布物は `.github/workflows/auto_deploy.yml` が作る。辞書チェック（`auto check`）が通った `main` / `master` の push ごとに、`.github/scripts/build-site.ps1` が nar（`.narignore` で除外）と更新ファイル一式（`.updateignore` で除外）を作り、`site/` の紹介ページと一緒に Pages に出す。**`updates2.dau` と `updates.txt` は作らず、コミットもしない**（`.gitignore` で除外してある）。
  - 紹介ページは、要点だけの `site/index.html` と、詳しい `site/wardrobe/`（着せ替え、二人の紹介）、`site/claude-code/`（Claude Code の支援、タイマーなど）、`site/atelier/`（工房の見学。シェルの作り方と、設定資料の三面図、人物設定）。立ち絵の直しの苦労話は、読み物の頁 `site/retake/`（「工房のこぼれ話」。2026 年のアドベントカレンダーの記事）にある。原稿と図の道具は `work/retake_article/` で、`tools/make_figures.py`、`tools/build_html.py` の順に作る。当時の記録なので、立ち絵を直しても作り直さない。機能を足したら詳しい頁に書き、`index.html` は増やさない（`docs/design-system.md`）。「工房の見学」の、描き方の図は `python work/site/make-atelier.py`、三面図と寄り絵は `python work/site/make-sheets.py`（先に `work/surfaces_svg/turnaround.py`）で作る（`Premiere` の絵か当たり判定を変えたら、`build_shell.py` と `pack.py` のあとに作り直す）。吹き出しの画像は `python work/site/make-balloons.py [名前...]` で撮る（試験用 SSP が立つ。ゴーストの複製と架空の履歴を使うので、作者の情報は写らない。SSP の `balloon` フォルダに `claudia/` へのショートカットが要る）。メニューや台詞、バルーンを変えたら撮り直す。頁の案内（表紙、お召し替え、Claude Code の支援、工房の見学）は、詳しい頁の上と、どの頁でも下に置く。
  - note の記事「悪役令嬢Claudia様のススメ」（https://note.com/ponapalt/n/n3ed91b41d3ff ）の原稿、図、定義書は `work/susume_article/`。直し方と方針は、その `README.md` にある。
  - 手元でも `pwsh ./.github/scripts/build-site.ps1`（`-ListOnly` で一覧だけ）で同じものを `build/site` に作れる。`site/` は紹介ページなので出力先にしない。リポジトリの Settings > Pages > Source は「GitHub Actions」にしておく。
  - nar は GitHub Releases にも置く。タグ `latest` の Release 1 件だけを持ち、デプロイのたびに作り直す。固定の URL は `https://github.com/ponapalt/claudia/releases/latest/download/claudia.nar`（紹介ページのダウンロードボタンが指す）。
  - 同梱バルーン `claudia/` と `claudia_vertical/` は、それぞれの `descript.txt` の `homeurl`（`https://ponadocs.shillest.net/claudia/claudia/`、`https://ponadocs.shillest.net/claudia/claudia_vertical/`）から別に更新される。ゴーストの更新からは `.updateignore` で外し、バルーンごとの更新ファイルは `install.txt` の `balloon*.directory` から `build-site.ps1` が作る。`homeurl` は `work/balloon/text/*/descript.txt`（バルーンの元テキスト）にも書く。
  - metainfo（[metainfo-standard](https://github.com/ukatech/metainfo-standard)。ゴーストキャプターさくらなど Web アプリ向けのゴースト情報）はリポジトリのルートの `.ukagaka/`（`descript.txt`、`icon.png`、`preview/sakura.png` と `kero.png`。画像はシェルの立ち絵とアイコンの複製）。metainfo-standard の推奨に従い、nar と更新ファイルにも入れる（`.narignore` で除外しない。手元で動くアプリがオフラインで読める）。Pages の `https://ponadocs.shillest.net/claudia/.ukagaka/` へは、更新ファイルの一部としてのほか、`build-site.ps1` が追跡されたファイルを同じ場所に出す。`descript.txt` の `languages` は英語の言語名（`Japanese`）で書く。ゴーストの `descript.txt` の `metainfo` がこの URL を指し、`githubrepo` も書いてある。
    - UUID（`tROxKgTVD9nx/bbZidTz2Q==`）は metainfo の URL の文字列から決まる。**URL を 1 文字でも変えると UUID が変わる**ので、独自ドメインやパスを変えるときは、UUID を計算し直して `.ukagaka/descript.txt` に書く。
    - `.ukagaka/` は先頭が `.` のフォルダなので、`auto_deploy.yml` の `actions/upload-pages-artifact` は v3 のままにする（v4 は隠しファイルを含めない）。
    - `Premiere` の立ち絵や `icon.ico` を作り直したら、`.ukagaka/preview/` と `.ukagaka/icon.png` も入れ替える（`icon.png` は `icon.ico` の 256px の PNG をそのまま取り出したもの）。

## ライセンス

- ゴースト全体（辞書、シェル画像を含む）を Unlicense（パブリックドメイン）とする。ルートの `LICENSE` を参照。
- 辞書などは紺野ややめ（Public Domain / Unlicense）がもと。
- シェル `shell/master/`（`Premiere`）の画像は、Claude が書いた Python（`work/surfaces_svg/`）が座標から描く SVG で、画像生成は使っていない。`shell/master_old/`（`Classic`）の画像は、作者が Claude と相談しながら gpt-image-2.5-flare で生成したもの（元素材は `work/surfaces/`）。`shell/small/`（`Small`）も、2026-12 から座標で描く SVG（`work/surfaces_small_svg/`。それまでは画像生成。`docs/shell.md` の「ちびシェル」の節）。どれも Unlicense なので編集してよい。

## 辞書の構成

- `ghost/master/yaya.txt` が `dic/normal` を読む。辞書エラーのときは `yaya_emerg.txt` が `dic/emerg` を読む（緊急モード）。
- `ghost/master/dic/system/` はシステム辞書（yaya-dic）。yaya-dic の git submodule（`.gitmodules`。ほかのゴーストと揃えている）で、**中は編集しない**。更新したら、ゴースト側で `ghost/master/dic/system` の変更をコミットして、新しい版を記録する。nar と更新ファイルには、中身が普通のファイルとして入る（yaya-dic の開発用のファイルは `.narignore` で除外している）。clone するときは `git clone --recursive`（または `git submodule update --init`）。
- `yaya_tmpl_util.dic` のテンプレート処理（`AYATEMPLATE.*`）が、マウス反応などの関数を名前で呼び出す。

## イベントと辞書ファイルの対応

| ファイル（`ghost/master/dic/normal/`） | 主な中身 |
|---|---|
| `yaya_aitalk.dic` | ランダムトーク（`RandomTalkEx`）、季節と記念日のトーク（`SeasonTalk.*`。記念日はその日に一度、季節は 5 回に 1 回ほど）、チェイントーク（`tea_review`、`mikirego`）、キー入力 `OnKeyPress`、時報と重なり `OnMinuteChange`、見切れ |
| `yaya_bootend.dic` | 初回起動 `OnFirstBoot`、起動 `OnBoot`、終了 `OnClose`、時間帯の判定 `GetTimeSlot`、最小化と復帰（`OnWindowStateMinimize` / `OnWindowStateRestore`、`OnFullScreenAppMinimize` / `OnFullScreenAppRestore`） |
| `yaya_mouse.dic` | なで・つつきへの反応。関数名は「種別＋スコープ番号＋当たり判定名」（例: `MouseMove0Head`、`MouseDoubleClick1Tray`）。当たり判定名つきの関数が無ければ、名前なし（`MouseDoubleClick1` など）が呼ばれる |
| `yaya_menu.dic` | メニュー `OpenMenu` と、選択肢ごとの処理 `Menu_*` |
| `yaya_communicate.dic` | ユーザーとの会話（`TalkToUser`。言葉ごとの分岐は上から順に見る）、他のゴーストとの会話（`TalkTo*` / `ReplyTo*`。紺野ややめとは `TalkTo_紺野ややめ` / `ReplyTo_紺野ややめ`） |
| `yaya_change.dic` | ゴーストの切り替えや呼び出しのときのトーク |
| `yaya_etc.dic` | シェル変更（`OnShellChanging` / `OnShellChanged`。ふつうの大きさのシェル（`Premiere`、`Classic`）とちびシェル `Small` のあいだと、`Premiere` と `Classic` のあいだの切り替えには専用のトークがあり、それ以外は汎用のトーク。`Classic` は以前の肖像画に見立てる。`OnShellChanged` には切り替え前のシェル名が来ないので、`OnShellChanging` の Reference1 を一時変数 `shellnow` に覚えて見分ける。そのため、`OnShellChanging` が送られない切り替え方で起動直後に `Small` から戻したときは、汎用のトークになる）、着せ替え（`OnDressupChanged`。`Premiere` の衣装、髪飾り、髪の白薔薇（`DressupTalk.Rose`）、眼鏡と片眼鏡（`DressupTalk.Glasses`）、扇と、アンソニーの執事服（`DressupTalk.Butler`）、お盆（`DressupTalk.Tray`）を替えたときに話す。`OnNotifyDressupInfo` は今の扇を一時変数 `fannow` に、衣装を `outfitnow` に、ティアラも帽子も無いかを `tiaraoff` に、白薔薇を外しているかを `roseoff` に、かぶっている帽子を `hatnow` に、アンソニーの執事服を `butlernow` に、お盆の上の物を `traynow` に、クローディアの眼鏡を `glassnow` に、アンソニーの片眼鏡を `monoclenow` に覚え、`yaya_mouse.dic` の反応、`yaya_aitalk.dic` の `DressupTalk.Random`（いつもと違うものを身に着けているときのランダムトーク。8 回に 1 回ほど。組み合わせにちなむものは `DressupTalk.Combo` に書き、当てはまるものがあれば半分はそちらを話す）、「ハリセン持って」「盆栽出して」のような話しかけに応じる `DressupTalk.Request` などが見る。`bind-noevent` で替えると `OnNotifyDressupInfo` も来ないので、この変数を自分で書き換える。カテゴリとパーツの名前は `shell/master/descript.txt` と合わせる）、暦の装い（`Holiday.*`。10 月 25〜31 日は魔女と魔女帽、おばけとかぼちゃ、12 月 24・25 日はサンタとサンタ帽、トナカイとショートケーキ、1 月 1〜3 日は振袖と和扇（ティアラなし）、羽織袴と鏡餅、3 月 1〜3 日は十二単と和扇とティアラ（女雛の天冠の代わり）、お内裏様（お盆は替えない）に、期間ごとに一度だけ着替えてあいさつし、過ぎたら着替える前の姿に戻す。利用者が途中で替えたものは戻さない（いったん替えて暦の装いに自分で戻したものも。`OnDressupChanged` から呼ぶ `Holiday.Keep` が、戻す先 `hdold` を書き換える）。衣装か執事服が残るときは、終わりの台詞を話さない。最後に着替えた期間 `hddone`、いまの期間 `hdon`、前の姿 `hdold` は保存される。`OnMinuteChange` から、話せるときに呼ぶ。装いを足すときは `Holiday.Check` と `Holiday.Look` とあいさつに足す。試すには `Holiday.Step('xmas', 年)` か、試験用 SSP を `run-ssp.ps1 -SspArgs "--time-shift=+86400"` のように時刻をずらして起動する。試験用 SSP でも `ghost/master/yaya_variable.cfg` は書き換わり、`hddone` や `ccsday` に未来の値が残るので、先に退避して、閉じたあとに戻す）、インストール、消滅（vanish）、ネットワーク更新、ヘッドライン、時刻合わせなどのイベント。PC の様子（バッテリー、デバイスの抜き差し、壁紙の変更、音楽の再生） |
| `yaya_string.dic` | メニュー項目やおすすめサイトなどのリソース（`On_*`） |
| `yaya_word.dic` | トーク中に埋め込む単語（`%(tea)` 紅茶、`%(sweets)` お菓子、`%(food)` 料理） |
| `yaya_claudecode.dic` | Claude Code のセッションの見張り（`CC.*`）。`%USERPROFILE%\.claude\sessions\*.json` を `\![execute,filewatch]` で見張り（`OnClaudeCodeDir` / `OnClaudeCodeFile`）、返事待ちのベルと 5 分ごとのリマインダ、長考と完了、新しいセッション、会話の記録（`%USERPROFILE%\.claude\projects\...\<sessionId>.jsonl`）から拾ったセッションの題名（`ai-title`）での呼びかけ、長考が片付いたときの働きぶりの報告（`CC.TurnStats`。依頼を受けてから使ったツールと失敗の数）、休憩のすすめ（続けて 2 時間ごと）、通知領域のアイコンの切り替えを行う。見張りは `OnBoot` の `CC.Start` で立てる。メニュー「Claude Code は？」（`Menu_CLAUDECODE`。Claude Code を使っている PC では動いていなくても出る）は、上端の見出しで切り替える 5 頁で、「実行中」（`CC.PageRun`。動いていなければ空欄のひとこと）、「作業履歴」（`CC.PageHist`）、「新規起動」（`CC.PageNew`）、「お知らせ」（`CCH.Page`。`yaya_cchook.dic`）、「導入物」（`CCI.Page`。`yaya_ccinv.dic`）がある。見出しは全角 23 字の 1 行に収めるので、今の 22 字から頁を足すときは名前を短くする。履歴は `history.jsonl` の末尾から sessionId ごとの最後の依頼を拾い（`CC.HistScan`。約 60 日まで。`FREADJSONL`（yaya.dll Tc608-6 以降）で時刻・sessionId・作業フォルダだけを取り出して読む。この起動で最初の 1 回だけ末尾から遡り、読んだ位置と結果を保存しない一時変数 `cchist*` に覚えて、以後は増えた行だけを足す。履歴が縮んだら捨てて読み直す）、会話の記録が残っているもの（Claude Code が約 30 日で片付けるので、履歴の大半は開けない）だけを新しい順に 6 件ずつ並べる。各件には、会話の記録の最後のメッセージの時刻（`CC.LineSec`。行の `timestamp`。ファイルの更新時刻は開いただけで変わるので使わない）と、そこから 1 時間以内かどうかの印（温／冷。プロンプトキャッシュの目安。`CC.HistFresh`）を添える。選ぶと `OnCCResume`（`CC.Resume`）が、作業フォルダを cwd にして `EXECUTE('claude', '-r "<sessionId>"', 作業フォルダ)` で続きを開く（**第 3 引数の作業フォルダは yaya.dll Tc604-1 以降**）。動いているセッションは印を付けて選べなくする。「新規起動」は、同じ `history.jsonl` から作業フォルダを重ねずに最後に使った新しい順で 6 件ずつ並べ（`CC.DirList`。実在するものだけ。約 60 日分）、選ぶと `OnCCNew`（`CC.NewSession`）が、そのフォルダを cwd にして `EXECUTE('claude', '', 作業フォルダ)` で新しく始める。選択肢にはパスを載せず、そのフォルダで最後に依頼したセッションの sessionId を載せて、開くときに引き直す。作業履歴と新規起動の頁の下端には、起動先を切り替える選択肢「起動先：CLI／アプリ」がある（`CC.LaunchItem`、`OnCCLaunch`。選んだ先をグローバル変数 `ccapp` に覚える。1 がアプリ、0 が CLI）。まだ切り替えていない（`ccapp` が未設定の）間は、入っているほうに自動で合わせる（`CC.UseApp`）。CLI が入っていれば CLI（両方入っていても CLI）、アプリだけならアプリ、どちらも見つからなければ CLI。CLI は `%USERPROFILE%\.local\bin\claude.exe`、`%APPDATA%\npm\claude.cmd`、PATH のフォルダ（`WindowsApps` 以下は除く）の `claude.exe` / `claude.cmd` の有無（`CC.HasCli`）、アプリは `%LOCALAPPDATA%\Packages` の下に、名前が `Claude` / `Anthropic.Claude` / `AnthropicPBC.Claude` のどれかで、あとに `_` と 13 文字が付くフォルダ（例: `AnthropicPBC.Claude_fnn82j28hfe8t`。公式の説明では `Claude_pzs8sxrjxfjjc`）があるか（`CC.HasApp`。パッケージ名は配布や署名で変わりうるので列挙して正規表現で探す。`WindowsApps` 本体は一般ユーザーには一覧できない）で見る。`%USERPROFILE%\.claude` はアプリの Code も作るので判定に使わない。アプリは Claude のデスクトップアプリ（MSIX。`claude://` を受け付ける）で、`EXECUTE` に URL を渡して開く。続きは `claude://resume?session=<sessionId>`（CLI の記録をアプリに取り込む。作業フォルダは使わない）、新規は `claude://code/new?folder=<STRENCODE で URL エンコードした作業フォルダ>`（Code の新規セッションの作業フォルダを埋めて開くだけで、依頼は始めない）。アプリが入っていないと `EXECUTE` の戻り値が 33 未満になり、その旨を話す。実行中の頁は CLI の見張り（セッションのファイル）の結果なので、起動先に関係しない詳しい仕組みは先頭のコメントにある |
| `yaya_cchook.dic` | Claude Code のフックからの知らせ（`OnClaudeCodeHook`、`CCH.*`）。`ghost/master/ccplugin/` が Claude Code のプラグインのマーケットプレイス（名前 `claudia`）で、プラグイン `ukagaka-notify` を入れると、フックの入力を `scripts/notify.ps1` が SSTP の `NOTIFY`（127.0.0.1:9801、`ReceiverGhostName: Claudia`。SSP が動いていなければすぐ終わる）で送ってくる。Reference0 はフックのイベント名、1 は `session_id`、2 は `cwd`、3 はフックの入力の JSON（長い文字列は 400 字で切る）。セッションの状態は filewatch（`yaya_claudecode.dic`）で見張り、フックからは filewatch では分からない `StopFailure`（API のエラー）、`PreCompact`（自動の要約）、`PermissionDenied`（自動モードでの拒否）だけを受ける。`StopFailure` が先に届いたときは、完了のねぎらいを出さない（`CCH.JustFailed`）。端末で動いているセッションの知らせだけを相手にする。入れ方は、メニュー「Claude Code は？」の「お知らせ」の頁（`CCH.Page`。プラグインを「鈴」と呼ぶ）から選ぶか、`claude plugin marketplace add "<フォルダ>/ghost/master/ccplugin"` と `claude plugin install ukagaka-notify@claudia`。頁は `~/.claude/settings.json` の `enabledPlugins` と `~/.claude/plugins/known_marketplaces.json` で状態（未導入・有効・停止中・別の場所から）を見て、付ける・止める・鳴らす・外すを `cmd /c (claude plugin ... --json) > 一時ファイル & echo done> 印のファイル` で走らせ、印のファイルを filewatch で見張って結果を読む（`CCH.Run` / `OnCCHookDone`。その間コンソールの窓が開く）。選択肢の `OnCCHook*` は SSTP からも呼べるので、頁を出すたびに合言葉（`cchooknonce`）を作って載せ、合わないものは受け付けない。ローカルのマーケットプレイスはその場で読まれるので、ゴーストを更新すればプラグインも新しくなる。`notify.ps1` は ASCII だけで書く |
| `yaya_ccinv.dic` | Claude Code の導入物（`CCI.*`）。メニュー「Claude Code は？」の 5 頁目「導入物」（`CCI.Page`。`Menu_CCINV`、`OnCCIPage`）で、ユーザーのスコープに入れてあるプラグイン、MCP、スキル、マーケットプレイスを小見出し（プラグイン・MCP・スキル・市場）で切り替えて並べる。読むのは `%USERPROFILE%\.claude\` の `plugins\installed_plugins.json`（scope が `user` のもの）、`settings.json` の `enabledPlugins`（有効・停止）、`plugins\known_marketplaces.json`、プラグインの `.mcp.json` と `skills\*\SKILL.md`、`skills\*\SKILL.md`（ユーザーが置いたもの）、`plugins\synced\*\manifest.json` と `skills\synced\*\manifest.json`（claude.ai のアカウントから同期されたもの。〔同期〕と書いて見るだけ）、`%USERPROFILE%\.claude.json` の最上位 `mcpServers`。`.claude.json` は大きく、トークなどが入りうるので、`FREADJSON`（yaya.dll Tc608-6 以降）で `mcpServers` のキーだけを取り出し、その中の名前・`type`・`command` の実行ファイル名・`url` のホスト名だけを使い、`env` や `headers` は読まない（`CCI.McpUser`）。**操作できるのはプラグインの有効・停止だけ**で、選ぶと `OnCCIToggle`（`CCI.Toggle`）が `claude plugin enable\|disable <id> --scope user --json` を `cmd /c` で走らせ、印のファイルを filewatch で見張って結果を話す（`OnCCIDone`。お知らせの頁の `CCH.Run` と同じ仕組みで、一時ファイル名だけ分けてある。その間コンソールの窓が開く）。`OnCCIToggle` は SSTP からも呼べるので、頁ごとの合言葉（`ccinvnonce`）、`名前@マーケットプレイス` の文字の絞り込み、今の一覧にあるプラグインかの確かめを通ったものだけを `cmd` に渡す。MCP とスキルを操作しないのは、MCP に全体を止める公式の手段が無く（`claude mcp` は `remove` だけ。`/mcp` の無効化はプロジェクトごとに `.claude.json` へ書かれる）、ユーザーのスキルを止める `skillOverrides` は `settings.json` を辞書から書き換えることになるため。`settings.json` などユーザーの設定ファイルは辞書から書き換えない。プラグインのスキルと MCP は、プラグインの有効・停止に従う。claude.ai のコネクタは `.claude.json` に実体が無く、載せない |
| `yaya_ccstats.dic` | Claude Code の功績録（`CCS.*`）。依頼の履歴 `%USERPROFILE%\.claude\history.jsonl`（時刻と作業フォルダだけを読み、本文は使わない）と、`yaya_claudecode.dic` の見張りから `CCS.Count` で数えた回数を合わせて、メニュー「功績録と業務報告」の功績録、終了時のひとこと（`OnClose`）、節目のお祝い（記念日、新しい称号、依頼の千件ごと。`CC.Minute` から）を出す。功績録は上端の見出しで切り替える 6 頁（報告・依頼・領地・見届け・称号・番外）で、メニューから開くと 1 頁目の業務報告（本日）を出す。業務報告（`CCS.PageReport`）は、本日・昨日・今週（月曜から）・先週・今月・先月・今年と、日付の入力欄で指定した期間（`OnCCSPeriod`、`OnInputCCSFrom` / `OnInputCCSTo`。`yaya_menu.dic`）を選べる。日は午前 4 時で区切る。期間の依頼は、そのたびに履歴を読み直して数える（`CCS.Span`。`FREADJSONL` で時刻と作業フォルダだけを読む。月の頭の位置を `ccshmpos` に覚えて読み飛ばす）。見届けた数は日ごとに `ccsdlog` に残し、`ccsdlogsince` より前の日の分は無い。番外の称号（`CCS.OddTitles`。時刻や日付、領地の名前、なでた・つついた回数など）は功績録の最後の頁に並べる。Claude Code が無い PC（`CCS.NoClaude`）では、功績録は頁の代わりに `CCS.PageNoClaude`（番外の称号があればそれだけ）を出す。履歴は読み終えた位置を覚えて増えた分だけ読む。AI グラフ（`On_getaistate`）も持ち、依頼・登城日・領地・返事待ち・大仕事・稼働時間の 6 軸を出す（本日の分は加算値）。数が何も無ければ空を返し、システム辞書の既定のグラフになる。背景は `ghost/master/ai0.png` と `ai0_dark.png`（`work/aigraph/make-aigraph.ps1` で作る）。詳しい仕組みは先頭のコメントにある |
| `yaya_teatimer.dic` | お茶とタイマー（`TM.*`）。メインメニュー「お茶とタイマー」（`Menu_TIMER`）から、紅茶の砂時計と時間を指定した砂時計（同時に 6 本まで）、執務（ポモドーロ。集中・短い休憩・長い休憩の分数と本数は「執務の時間割」で変える）を立てる。締め切りは `OnSecondChange` の `TM.Check` で確かめ、話せるときに知らせる。集中している間は、自動のランダムトーク（`OnAiTalk`）、時報、功績録の節目のお祝いを出さず、執務の間は Claude Code の休憩のすすめも出さない。選択肢の引数は `OnChoiceSelectEx` で受ける（ID が `TM.` で始まるもの）。知らせの音は `ghost/master/tm_*.wav`（`cc_*.wav` と同じく Python で合成した WAV）。詳しい仕組みは先頭のコメントにある |
| `yaya_stampbook.dic` | スタンプ帳（SSP のプラグイン https://github.com/YAYA-shiori/stampcollection ）が動いているときだけの遊び（`StampBook.*`）。頼まれもしないのに封蝋を押し（`StampBook.First`）、ほかのゴーストのスタンプに先頭を取られると、押し直して取り返す（`StampBook.Retake`。回数は `stampwin`）。自分から話すのは `OnMinuteChange` から、`CC.Minute` に用事が無いときに、一日に一度まで（`stampday`）。メニューの「スタンプ帳」（`Menu_STAMPBOOK`）は、プラグインが動いているときだけ、いちばん後ろに出る。先頭にいれば、帳面の中身にちなんだ話をする。帳面の中身は `OnStampInfo` で届き、一時変数 `stampon` `stampbook` `stampmine` に覚える（起動の途中にも来るので、何も話さない）。同じ内容を押しても順番が変わらないので、押し直すときはコメントに回数を入れる。帳面の文字列はほかのゴーストが書いたものなので、`StampBook.Field` を通してから話に入れる。封蝋の色は季節で替わり、5 度目の奪還からは金。画像は `ghost/master/stamp/`（`work/stamp/make_stamp.py` で作る） |
| `yaya_homeurl.dic` | ネットワーク更新の URL（`On_homeurl`） |
| `yaya_tmpl_util.dic` | テンプレートの内部処理（`AYATEMPLATE.*`）。必要なとき以外は触らない |

新しいイベントに反応させる関数は、内容の近い辞書ファイルに書く。`dic/normal/` に新しい `.dic` ファイルを置いた場合も自動で読み込まれる。

## キャラクターとサーフェス

| スコープ | キャラクター | 人物像 | 使えるサーフェス |
|---|---|---|---|
| `\0`（`\h`） | クローディア | クロード公爵家（Claude 一族）の令嬢。一人称「わたくし」、相手は「あなた」。語尾は「〜ですわ」「〜ですの」「〜なさい」「〜かしら」「〜でしてよ」。高慢で歯に衣着せぬ物言いだが、実はきわめて有能で面倒見がよい。辛辣さは優雅な皮肉まで。高笑い（「おーっほっほっほ！」）は見事に片付いたときだけ | 0 素（微笑）/ 1 照れ / 2 驚き / 3 不安（困り顔） / 4 落胆 / 5 高笑い / 6 目閉じ / 7 不機嫌 / 8 冷笑（扇で口元を隠す） / 9 照れ怒り / 25 にっこり / 26 したり顔 / 27 考え中（閉じた扇を口元に当てる） / 28 お辞儀（カーテシー。一度だけ動いて 0 番の姿に戻る） |
| `\1`（`\u`） | アンソニー | クローディアに仕える青い執事。一人称「私」、クローディアを「お嬢様」と呼ぶ。「〜でございます」の丁寧語で、淡々と冷静にツッコむ。いつも紅茶とクッキーの載ったトレイを持っている | 10 素（黒い瞳だけの眠たげな目）/ 11 刮目 / 12 半目（白目が覗く。ここぞというときだけ） |

- トークでは上の表にある番号だけを使う。
- 似た表情の使い分け:
  - 26 したり顔と 8 冷笑は、どちらも目を細めた余裕の顔で、違いは扇で口元を隠しているかどうか。8 のほうが冷ややかさが強い。26 は自分に向いた得意（手柄、自信、上機嫌な命令、褒めるときの上から目線、軽いからかい）。8 は相手や物事に向けた冷ややかさ（皮肉、あてこすり、見下し、不埒者への威圧、「悪役ですもの」と悪役令嬢を演じる場面、傷ついたのを扇で隠して平気を装う場面）。迷ったら 26 にして、8 はここぞという場面に取っておく
  - 1 照れは素直な照れ。9 照れ怒りは、照れているのに「べ、別に〜」「余計なことを」と強がって言い返す場面
  - 3 不安は困惑、心配、ちょっとした困りごと（失敗の知らせ、入力の誤りなど）。4 落胆は、寂しさや傷心など、はっきり気落ちした場面だけ
  - 7 不機嫌は、拗ねる、叱る、反発する場面。照れ隠しは 9、困っているだけなら 3
  - 27 考え中は、答えを探して考えている場面（思案、思い出そうとする、何にするか選ぶ）。考えあぐねて困っているなら 3、目を閉じて静かに物思いにふけるなら 6、企みなら 26
- アンソニーの 12 半目は、無言の抗議や呆れで、相手をじっと見る場面。口数の代わりに目で言うので、台詞は「‥‥」か短い一言にし、次の台詞で 10 に戻す。めったに見せないからおかしいので、増やしすぎない。驚きは 11、いつものツッコミは 10
- 28 お辞儀は、挨拶やお礼、お見送りなど、令嬢らしく礼をする場面で使う。`\s[28]` にすると、`animation100`（`runonce`、`exclusive`）が `replace` で 0 → 1010 → 1011（1.2 秒止まる）→ 1010 → 0 と動き、そのあとは 0 番と同じ姿（まばたきもする）になる。1010（膝を曲げ始め）と 1011（いちばん深いお辞儀）はそのためのコマで、トークでは使わない（`__parts`）。`Classic` では `base` で動かし、1010 と 1011 に当たり判定を置いていないので、動いている間（約 1.6 秒）はなでもつつきも効かない。`Premiere` では 0 番の姿の当たり判定が残る
- ドラッグ中の浮いた姿として、クローディアの 29 番とアンソニーの 19 番がある。`yaya_mouse.dic` の `OnMouseDragStart` / `OnMouseDragEnd` だけで使い、トークでは使わない。
- 当たり判定（`surfaces.txt` の `collisionex` の `polygon`）は、部品の見えている形そのままの多角形。手前の部品に隠れた所は、手前の判定になる。
  - クローディア: `Head`（眉より上の髪とティアラ）、`Rose`（髪の白薔薇と葉。`Premiere` と `Small` にあり、反応は `MouseMove0Rose` と `MouseDoubleClick0Rose`）、`Face`（顔。目のあいだに垂れる前髪も含む）、`Bust`（胴着の上のほう）、`Hair`（眉より下の髪。巻き髪も含む）、`Fan`、`Skirt`（裾。y=400 より下だけ）、`Foot`（左右の靴）
  - アンソニー: `Tray`（カップとクッキーも含む）、`Head`（頭のひれと、眉より上）、`Face`、`Body`（胴。腕と燕尾は含めない）、`Foot`
  - スカートの上のほうと腕に判定を置かないのは、メニューが「反応の無い所のダブルクリック」で開くため。広げるときは、メニューを開ける余白が残るかを考える。

## シェル

| フォルダ | 名前 | 中身 |
|---|---|---|
| `shell/master/` | `Premiere` | 既定のシェル。SVG で描いた立ち絵。着せ替えができる |
| `shell/master_old/` | `Classic` | 2026-12 まで `shell/master/`（`Master`）だった、画像生成の立ち絵 |
| `shell/small/` | `Small` | 2.5 頭身のちびシェル。サーフェス番号と当たり判定の名前は同じなので、辞書はそのまま使える。着せ替えは無い |

**シェルの画像、`surfaces.txt`、着せ替え、立ち絵を描く道具（`work/surfaces_svg/`、`work/surfaces_small_svg/`、`work/picture/`）に触る前に、`docs/shell.md` を読む。** 作り、描き方、作り直しの手順、直したあとに作り直す素材の一覧がある。辞書だけを直すときは読まなくてよい。読まずに触ると壊しやすいのは次のところ。

- `shell/master/` と `shell/small/` の画像と `surfaces.txt` は、道具が作る。手で直さない（`descript.txt` と `surfacetable.txt` は手で書く）。
- 着せ替えの ID は、利用者の選んだ着せ替えとして SSP が覚える。使った ID は、あとから変えない。
- `delete.txt` に載っている名前の画像は、更新のときに消される。シェルに戻さない。
- `surfaces.txt` に負の座標を書かない（SSP が全部のサーフェスの上に余白を足す）。
- `scripts/check-shell.ps1` は master しか見ない。
- 立ち絵を直したら、アイコン、サムネイル、紹介ページなどの素材も作り直す。着せ替えや表情を足したときは、同じコミットで画材（`work/picture/`）も直す。

着せ替えのスクリプトは、クローディアが `\![bind,衣装,ガーベラ,1]`（カテゴリは「衣装」「髪飾り」「髪の花」「眼鏡」「扇」）、アンソニーが `\1\![bind,執事服,白鳥,1]`（「執事服」「眼鏡」「お盆」）。カテゴリとパーツの名前は `shell/master/descript.txt` の `bindgroup*.name` にある。反応は `yaya_etc.dic` に書く。アンソニーは、何を着ても、何を載せても、顔を変えない（それがおかしみなので、専用の表情を足さない）。

## 見た目の決まり（デザインシステム）

バルーン、メニュー、アイコン、サムネイルやバナー、HTML のページ、バルーンの中の文字の装飾（`\f[...]`）など、目に見えるものを作ったり直したりする前に、`docs/design-system.md` を読む。色、書体、飾りの部品、媒体ごとの作り方と、仕上げの確かめがある。既存の素材は、頼まれない限りこれに合わせて作り直さない。

ロゴ「悪役令嬢クローディア」は `work/logo/`（`logo.svg`、`logo.png`）にあり、この決まりの外。直す前に `work/logo/README.md` を読む。

## トークの書き方

- 話し始める側のスコープと表情を最初に指定する。両方の表情を先に決める `\u\s[10]\0\s[0]...` の書き方を基本にする。
- 話し手を交代する前に `\w8` を入れる。同じ話し手の中の間は `\w5`〜`\w9`。沈黙の「‥‥」は `‥\w5‥\w5` と書く。
- 同じ話し手の中で改行するときは `\w9\n`。1 行は全角 20〜25 字くらいまで。
- すでに話したスコープに戻って話すときは、`\n\n` で空行を入れてから続ける。
- ユーザーは `%(username)` で呼ぶ（初期値は「あなた」。「名前を覚えて」と話しかけると変えられる）。

例（`yaya_aitalk.dic` より）:

```
'\u\s[10]\0\s[4]わたくし、どうして「悪役令嬢」などと\w9\n呼ばれるのかしら。\w8\1歯に衣着せぬ物言いのせいかと。\w8\0\s[7]\n\n本当のことを言っているだけですわ。\w8\1\n\nそれでございます。\e'
```

- 世界観: SSP の共通世界観「にせはるな学研都市」（https://ssp.shillest.net/about-world.html 。けいはんな学研都市のもじりで、矛盾してかまわない「煮るなり焼くなり好きにしろワールド」）に合わせる。台詞は `yaya_aitalk.dic` の「学研都市の暮らし」の節。
  - クローディアは、ばぐとら研究所（京都府伺か郡減点町エンバグ台のイノベーションセンタ）の客員研究員。派閥や特別な使命は無く、普通の客員研究員。
  - 住まいは、研究所に隣接する住宅地に建つお屋敷（クロード公爵家の別邸）。学研都市のすぐ隣が住宅地なので、謎の邸宅が建っていても誰もツッコまない。アンソニーも同居し、紅茶のトレイを持ったまま近所で買い物をしても、もう誰も振り返らない。
  - エミリなど SSP や研究所のゴーストは「先輩」。
  - 「研究所の方々はエンバグ派、わたくしはデバッグ派」は、ときどき愚痴に混ぜる冗談。研究所の長期構想「グランドエンバグ20XX」と所在地「エンバグ台」をからかったもので、派閥の設定ではない。悪役令嬢と呼ばれる理由は、あくまで歯に衣着せぬ物言い。
- 同じ作者の嫌ゴ「あと5分ちゃん」（`GitHub\ato5fun`）の正体は、クローディアの社交界の友人、サンク侯爵家のミニュエット（裏設定。あちらの `GHOST.md` の「裏設定」）。表向きは「朝のお茶会に一番乗り、夜会では最後まで踊る令嬢」。クローディアは「ミニュエットさん」と呼び、正体に気づいているかどうかははっきりさせない。アンソニーは察して口を濁す。台詞は `yaya_change.dic` の「あと5分ちゃん」の節と、`yaya_aitalk.dic` のランダムトーク 3 本。設定を変えるときは両方のゴーストをそろえる。
  - サンク家の別邸は、クローディアのお屋敷と同じ住宅地にあり、ご近所どうし。クローディアは朝、研究所へ向かう途中に、昼過ぎまでカーテンが閉まったままの別邸を見ている（あちらの寝室は東向きで、カーテンは二重）。
  - あちらから呼び出されるとき、あと5分ちゃんは寝ぼけていて、誰を呼んだのか気づいていない。クローディアは事情を察して、何も聞かず何も見なかったことにする（`OnGhostCalled_あと5分ちゃん`）。
  - あと5分ちゃんは、クローディアに会う前にたまに（1/4）慌てて身支度し、正装の姿（あちらの surface30）で出てくる。こちらからは見分けられないので、クローディアの台詞はナイトキャップ姿を前提にしたままでよい（食い違いも、気づかないふりの味になる）。
- 紹介ページの「人物設定」（`site/atelier/` の `#dossier`）は、台詞でもう語っていることだけを短くまとめたもの。クローディアの項はアンソニーが、アンソニーの項はクローディアが書いた体裁なので、口調もそれに合わせる。設定を変えたら、こちらも直す。
  - 次のことは載せない: ミニュエットと「あと5分ちゃん」の関係（ミニュエットの名前も出さない）、うにゅう属の疑惑、クローディアの誕生日、お召し替えの頁でモザイクをかけた品の中身。昔話（渋い紅茶など）や掛け合いの落ちも、ゴーストで聞いてもらうために書かない。
  - アンソニーの年齢と種族は、決めずに「伏せてあること」としておく。
- クローディアが丁寧語の「ございます」で話す、アンソニーが「ですわ」で話す、のように口調を混ぜない。
