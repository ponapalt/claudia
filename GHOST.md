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
  - 紹介ページは、要点だけの `site/index.html` と、詳しい `site/wardrobe/`（着せ替え、二人の紹介）、`site/claude-code/`（Claude Code の支援、タイマーなど）、`site/atelier/`（工房の見学。シェルの作り方と、設定資料の三面図、人物設定）。機能を足したら詳しい頁に書き、`index.html` は増やさない（`docs/design-system.md`）。「工房の見学」の、描き方の図は `python work/site/make-atelier.py`、三面図と寄り絵は `python work/site/make-sheets.py`（先に `work/surfaces_svg/turnaround.py`）で作る（`Premiere` の絵か当たり判定を変えたら、`build_shell.py` と `pack.py` のあとに作り直す）。吹き出しの画像は `python work/site/make-balloons.py [名前...]` で撮る（試験用 SSP が立つ。ゴーストの複製と架空の履歴を使うので、作者の情報は写らない。SSP の `balloon` フォルダに `claudia/` へのショートカットが要る）。メニューや台詞、バルーンを変えたら撮り直す。頁の案内（表紙、お召し替え、Claude Code の支援、工房の見学）は、詳しい頁の上と、どの頁でも下に置く。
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
- シェル `shell/master/`（`Premiere`）の画像は、Claude が書いた Python（`work/surfaces_svg/`）が座標から描く SVG で、画像生成は使っていない。`shell/master_old/`（`Classic`）の画像は、作者が Claude と相談しながら gpt-image-2.5-flare で生成したもの（元素材は `work/surfaces/`）。`shell/small/`（`Small`）も、2026-12 から座標で描く SVG（`work/surfaces_small_svg/`。それまでは画像生成。「ちびシェル」の節）。どれも Unlicense なので編集してよい。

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

次は `shell/master/`（`Premiere`）の作り。画像と `surfaces.txt` は `work/surfaces_svg/` の `build_shell.py` が 1 枚ずつ描き、`pack.py` が種類ごとに 1 枚にまとめて作るので、手で直さない。この節の `dress_*.png` のような名前は、まとめる前の画像（`work/surfaces_svg/parts/`）のもので、シェルでは `dress.png` のような 1 枚になっている（「シェルの構成と作り方」の節）。

- 1000（目閉じ）と 1001（半目）は、0 番のまばたき（`animation0`、1001→1000→1001）に使うパーツ。1700（目閉じ）と 1701（半目）は 7 番の、1900 と 1901 は 9 番（頬紅つき）のまばたき（同じ順）に使うパーツ。1910 は 9 番の頬紅。どれもトークでは使わない（`surfacetable.txt` で `__parts` に入れている）。
- 着せ替え（SSP のオーナードローメニューの着せ替え。スクリプトは `\![bind,衣装,ガーベラ,1]`、`\![bind,髪飾り,ティアラ,0]` など）: 衣装は「ドレス」（既定）「ガーベラ」「振袖」「サンタ」「魔女」「メイド服」「十二単」「聖女」「軍服」のどれか一つ（`mustselect`）、髪飾りは「ティアラ」（既定で着ける）「サンタ帽」「魔女帽」「ホワイトブリム」「メイドキャップ」「猫耳」「犬耳」「麦わら帽子」「ウィンプル」「軍帽」のどれか一つで、外すこともできる。髪の花は「白薔薇」（既定で着ける。髪飾りとは別のカテゴリなので、ティアラや帽子と一緒に着けられる）で、これも外せる。眼鏡は「眼鏡」（既定では掛けない）。扇は「洋扇」（既定）「和扇」「ハリセン」「ホタテ貝」「イチョウ」「ピザ」「魔法の杖」「魔女っ子ステッキ」「バールのようなもの」「スパナ」「トング」「トランプ」「シャワーヘッド」「クジャクの尾羽」「分度器」「十徳ナイフ」「噴水」「ラバーカップ」「しゃもじ」「ペイントローラー」「卓球ラケット」「マラカス」「風見鶏」のどれか一つ（`mustselect`。`\![bind,扇,ハリセン,1]`）。名前と既定値は `descript.txt`、中身は `surfaces.txt` の `animation10`（ドレス）、`11`（ガーベラ）、`12`（振袖）、`13`（サンタ）、`14`（魔女）、`15`（メイド服）、`16`（十二単）、`17`（聖女）、`18`（軍服）、`20`（ティアラ）、`21`（サンタ帽）、`22`（魔女帽）、`23`（ホワイトブリム）、`24`（メイドキャップ）、`1`（猫耳）、`2`（犬耳）、`3`（麦わら帽子）、`4`（ウィンプル）、`5`（軍帽）、`25`（白薔薇）、`26`（眼鏡）、`30`〜`37` と `27`〜`29` と `60`〜`71`（扇）、`90`〜`98`（扇を握る手）、`50`（ウィンプルのベール）、`51`（軍服の外套）。
  - **SSP は、選んだ着せ替えを ID で覚える（`shell/master/profile/shell.dat`）。使った ID は、あとから変えない。** 重なりの順も ID で決まり、大きいほど手前。空きは、衣装が 19、髪飾りが 6〜9（白薔薇の 25 より奥にするため、衣装より小さい ID を使う）、扇が 38・39 と 72〜89、後ろへ回るものが 52〜59。扇を握る手は、扇より手前で、お辞儀（100）より小さい ID にする。40〜48 は 2026-12 まで握る手の番号だったので、使わない。
  - 髪と体の後ろへ回るもの（ベール、外套）は、`animation*.option,background` の別のアニメーションにして、`addid` で本体と一緒に出す（`build_shell.py` の `BACKS`）。お辞儀のコマ（`replace`）でも、後ろに立ち姿の分は残らない（SSP で確かめた）。
  - **`surface0.png` などの立ち絵は、素体（肌着姿。髪飾りも白薔薇も扇も無い）**。その上に、服と腕を丸ごと描いた `dress_*.png` / `gerbera_*.png`（サーフェス 10000 番台と 20000 番台。振袖の `furisode_*.png` は 70000 番台、サンタの `santa_*.png` は 80000 番台、魔女の `witch_*.png` は 90000 番台、メイド服の `maid_*.png` は 100000 番台、十二単の `juni_*.png` は 110000 番台、聖女の `saint_*.png` は 120000 番台、軍服の `military_*.png` は 130000 番台。下の桁が姿の番号）と、服より手前に来るものを描き直した `dress_front_*.png` / `gerbera_front_*.png`（番号は、服の番号に 5000 を足したもの。服に掛かる髪の先と、前に出した腕。顔は含めない）を、この順に重ねる。ベールと外套は `hat_wimple_back_*.png`（150000 番台）と `military_back_*.png`（160000 番台）。ティアラは `tiara_*.png`（30000 番台。サンタ帽も同じ作りの `hat_*.png`、32000 番台、魔女帽の `hat_witch_*.png`、34000 番台、ホワイトブリムの `hat_brim_*.png`、38000 番台、メイドキャップの `hat_mobcap_*.png`、52000 番台、猫耳・犬耳・麦わら帽子・ウィンプル・軍帽の `hat_*.png` は 140000 番から 2000 番おき）、白薔薇は `rose_*.png`（36000 番台。ティアラと帽子の手前）、眼鏡は `glasses_*.png`（152000 番台）。その手前に、扇 `fan_<種類>_*.png`（40000 番から 2000 番おき。「魔法の杖」は 54000、「魔女っ子ステッキ」は 56000、「バールのようなもの」「スパナ」「トング」は 154000 番から、「トランプ」から「風見鶏」までは 162000 番から、2000 番おき。杖と工具は、開いた形も閉じた形も同じ物を向きだけ変えて持つ）と、扇を握る手 `dress_hand_*.png` / `gerbera_hand_*.png`（服の番号に 8000 を足したもの）を重ねる。服を着た立ち絵として使いたい素材は、シェルの画像ではなく `work/surfaces_svg/surfaces/` から取る。
    - 握る手は衣装で違う（手袋か素手か、袖口）ので、扇には描き込まず、衣装の `addid`（`descript.txt`）で一緒に出す。扇より手前になるように、ID は扇より大きくする。メニューには出さない。
  - どのパーツも、画素の差分を取らずに、座標からそのまま描いて重ねる。同じ線が重なる輪郭は 1px ほど濃くなるが、見えないので合わせ込まない。素体は服からはみ出さない形にする（肌着の襟ぐりはドレスに合わせてある）。
    - 差分で切り抜く方式は試してやめた。服と肌着の色が同じ所に穴が開き、衣装を足すたびに土台まで変わる。服に掛かる髪は、服を切り抜かずに、服の上へ描き直す。
    - 手前のパーツは、あごの高さ（`build_shell.py` の `CHIN`）から下だけを使う（上には表情のパーツが重なる）。顔は描かず、素体の顔を見せる。襟があごに重なる姿もあるので、服のパーツのほうを、顔の肌の形（`claudia.py` の `face_shape`。輪郭線は含めない）で抜いてある。襟が深く重なって輪郭線が隠れる姿（`build_shell.py` の `CHIN_LINE`。「ドレス」の 4 と「ガーベラ」「振袖」「サンタ」「魔女」「メイド服」「十二単」「聖女」「軍服」の 4・1010・1011）では、服のパーツに輪郭線を描き足す。切るのは縮小のあと。縮小の前に切ると、切り口に明るい線が出て顔を横切る。
  - お辞儀のコマ（1010・1011）にも着せ替えを書いてある（SSP の多重着せ替え）。コマを `base` で出すと 28 番自身の服が上に重なるので、着せ替えより大きい ID の `replace` で全面を上書きする。
  - 衣装で形の変わる当たり判定（`Hair`、`Bust`、`Foot`、`Skirt`）は、`animation10` / `11` の `collisionex` に書く。扇の当たり判定（`Fan`）は `animation30`〜`37` と `27`〜`29` と `60`〜`71` に、白薔薇（`Rose`）は `animation25` に書く（どちらも、衣装の `Hair` などより ID が大きいので手前になる。外すと下の髪の判定が効く）。着せ替えの当たり判定は素体の当たり判定より手前になるので、素体の側の `Face` などは、扇に隠れる所も切り抜かずに書いてある。
- アンソニーの着せ替え（スクリプトは `\1` に切り替えてから。`\1\![bind,執事服,白鳥,1]`、`\1\![bind,お盆,盆栽,1]`）: どちらもどれか一つ（`mustselect`）。**何を着ても、何を載せても、顔は変えない**（それがおかしみなので、専用の表情を足さない）。
  - 執事服: 「燕尾服」（既定）「白燕尾」「白衣」「羽織袴」「白鳥」（ネタ枠。チュチュと、本人と同じ目をした白鳥）「トナカイ」（クリスマスの着ぐるみ。赤い付け鼻は服の側に描き、顔は変えない）「おばけ」（ハロウィン。シーツをかぶっただけで、顔は穴から出す）「お嬢様ドレス」（ネタ枠。クローディアの「ドレス」とティアラを、この体型の丈に詰めたもの。「メイド服」と組み合わせると主従逆転の台詞になる）「お内裏様」（「十二単」と対）「修道士服」（「聖女」と対。頭巾は背へ下ろしたまま。宗教の実在の印は使わず、首の木札は公爵家の薔薇）「バトルジャケット」（「軍服」と対。カーキの短い上着で、腰帯の下から腹が出る。実在の軍の印は使わない）。`animation10`〜`19` と `9`（バトルジャケット。片眼鏡の 20 より奥にするため、小さい ID を使う。次に足すときは `8` から下）、画像は `butler_*_10.png`（19 番の姿も同じ画像を使う。下の「19 番」の項。サーフェス 60000 番から 100 番おき、下の桁が姿の番号。バトルジャケットは 63100 番台）。
  - 眼鏡: 「片眼鏡」（既定では掛けない）。`animation20`、画像は `monocle_10.png` と `monocle_19.png`（63000 番台）。執事服の手前、お盆の奥。
  - お盆: 「紅茶とクッキー」（既定）「ショートケーキ」「お子様ランチ」「たこ焼き」「物体X」（料理の失敗作。モザイク付き。作ったのはクローディア）「盆栽」「爆弾」「サーバー」「鏡餅」「かぼちゃ」「門松」「ロケット」「スパモン」（空飛ぶスパゲティ・モンスターのパロディ。目つきはアンソニーと同じ）「滑走路」「現代の飛行甲板」「戦時中の飛行甲板」（この 3 つは銀のトレイの代わりに持つ。機体の印は公爵家の白薔薇で、実在の国籍標識や社章は描かない）「試験管」（試験管立てとビーカー）「焼き芋」「焚き火」「ボウリングのピン」「金の延べ棒」「雪だるま」「鳥の巣」「富士山」「ピラミッド」「観覧車」「扇風機」「樽の海賊」「見覚えのあるカニ」（どこかのドット絵のカニに似た別人。本物に寄せすぎないよう、足は 6 本、ハサミがあり、目の高さを一段ずらし、口を付けてある。1 ドットがシェルの 3px にぴったり合う。台詞でも本家の名前は出さない）「シュールストレミング」（蓋の開いた缶。札は架空のもので、実在の銘柄に似せない）。`animation30`〜`59`。次に足す ID は `60` から、画像は `tray_*_10.png`（19 番の姿も同じ画像。61000 番から 100 番おき。「金の延べ棒」からは、片眼鏡とバトルジャケットの番号を飛ばして 63200 番から。「シュールストレミング」からは、動くコマの番号を飛ばして 68000 番から）。「富士山」には、作者の希望で勘亭流の「決算」を書く。文字は `servings.py` が、描く PC の AR勘亭流H（`KANTEI`。Office に付いてくる）から輪郭を起こす。書体の無い PC で作り直すと行書体になるので、そのときの `tray_fuji_*.png` はコミットしない。トレイごと描いてある。
    - お盆の上の物は動く（鏡餅、門松、ボウリングのピンのほかは全部。湯気、炎、羽根、まばたきなど）。静止した着せ替え（`bind`）の上に、別のアニメーション（`bind+always` か `bind+random`）で動く所だけを重ね、`descript.txt` の `addid` で一緒に出す。アニメーション ID は、お盆の ID に 100（二つ目の動きは 200）を足した番号。画像は `tray_<種類>_move<コマ>.png`（サーフェス 64100 番から、お盆ごとに 50 番おき。シェルでは、お盆ごとに 1 枚の `tray_<種類>_move.png`）。ドラッグ中（19 番）は動かさない。
    - 動きは `work/surfaces_svg/motion.py` に書く（`MOTIONS`。見るのは `python motion.py wheel`）。読み込むのは `build_shell.py` だけ。お盆の絵（`trays.py`、`servings.py`）は一枚絵の画材（`work/picture/`）も使うので、動きのために変えない。重ねるだけでは下の絵を消せないので、観覧車だけは、`tray_wheel_10.png` を輪の無い本体にして、輪をコマの側に描く。動きを足したら、`descript.txt` の `addid` と `surfacetable.txt` にも足す。
  - 19 番（ドラッグ中）の執事服とお盆は、専用の画像を作らず、10 番の画像を `anthony.py` の `LIFT`（右へ 2px、上へ 14px）だけずらして使う。そのため、19 番の体には伸び縮みや傾きを付けない（顔、影、片眼鏡だけは別に描く）。**シェルの `surfaces.txt` に負の座標を書かない。**書くと、SSP がシェルの全部のサーフェスの上に余白を足し、立ち絵の高さが 514px になる（`--offline-dump` で確かめた）。`build_shell.py` は `2,-14` と書いてよく、`pack.py` が、はみ出す透明な 14 行を `--clipping` で落として `y=0` に直す。観覧車は、輪の無い本体に、0 番のコマを `element1` で重ねる。
  - `surface10.png` と `surface19.png` は、服もトレイも無い素体。その上に執事服、お盆の順に重ねる。11 番と 12 番は 10 番の着せ替えをそのまま使う。当たり判定は、`Tray` をお盆の側に、ほかは全部を執事服の側に書く。
- クローディアの 1・3・6・7・9・25・26 番は画像を持たず、`surfaces.txt` の `element` で 0 番の上に表情のパーツを重ねて作っている（1 は `claudia_eyes_1.png`、3 は `claudia_eyes_3.png`、6 は 1000、7 と 9 は `claudia_eyes_7.png`、25 は `claudia_eyes_25.png`、26 は `claudia_eyes_26.png`）。9 番は、さらに `element` で頬紅の 1910 を重ねている。
- 表情のパーツ（1000、1001、1700、1701、1900、1901、1910、`claudia_eyes_*.png`、`anthony_eyes11.png`、`anthony_eyes12.png`）は、土台の絵と違う画素を 3px 広げた範囲（`build_shell.py` の `GROW`）を不透明で持ち（アルファは 0 か 255 だけ）、立ち絵の左上からその範囲までを切り出した大きさで、どれも `0,0` に重ねる。
- アンソニーの 11 番と 12 番は画像を持たず、`surfaces.txt` の `element` で 10 番の上に目のパーツ（`anthony_eyes11.png` は眉も、`anthony_eyes12.png` は目だけ）を重ねて作っている。`Classic` の 12 番の目は、`work/surfaces/make-anthony12.py` が `Premiere` と同じ目を座標から描いて、10 番の目に重ねたもの（画像生成ではない）。
- 当たり判定（`surfaces.txt` の `collisionex` の `polygon`）は、部品の見えている形そのままの多角形。手前の部品に隠れた所は、手前の判定になる。
  - クローディア: `Head`（眉より上の髪とティアラ）、`Rose`（髪の白薔薇と葉。`Premiere` と `Small` にあり、反応は `MouseMove0Rose` と `MouseDoubleClick0Rose`）、`Face`（顔。目のあいだに垂れる前髪も含む）、`Bust`（胴着の上のほう）、`Hair`（眉より下の髪。巻き髪も含む）、`Fan`、`Skirt`（裾。y=400 より下だけ）、`Foot`（左右の靴）
  - アンソニー: `Tray`（カップとクッキーも含む）、`Head`（頭のひれと、眉より上）、`Face`、`Body`（胴。腕と燕尾は含めない）、`Foot`
  - スカートの上のほうと腕に判定を置かないのは、メニューが「反応の無い所のダブルクリック」で開くため。広げるときは、メニューを開ける余白が残るかを考える。
- シェルは `seriko.use_self_alpha,1` で PNG のアルファを使う。

## シェルの構成と作り方（`shell/master/`、`shell/master_old/`）

| フォルダ | 名前 | 中身 |
|---|---|---|
| `shell/master/` | `Premiere` | 既定のシェル。SVG で描いた立ち絵 |
| `shell/master_old/` | `Classic` | 2026-12 まで `shell/master/`（`Master`）だった、画像生成の立ち絵。nar と更新にも入れる |
| `shell/small/` | `Small` | ちびシェル（次の節） |

- SSP は、選択中のシェルを名前ではなくフォルダ（`ghost/master/profile/ghost.dat` の `shell,shell\master\`）で覚える。`Master` を使っていた利用者は、更新するとそのまま `Premiere` になる。
- `Premiere` の作り方（Python に numpy、opencv-python、Pillow、playwright と、Chrome が要る）:
  1. `work/surfaces_svg/` の `claudia.py`（素の絵、衣装）、`surfaces.py`（クローディアの表情と姿勢）、`anthony.py` で絵を直し、`python surfaces.py [番号...]` と `python anthony.py [番号...]` で `surfaces/` の SVG と PNG（1024x1536）を描く。
     - 着せ替えの絵（素体、服、手前のパーツ、ティアラ、白薔薇）と、クローディアの表情のパーツの元にする絵（髪飾りの無いドレス姿。パーツは白薔薇の下まで届くので、薔薇の無い絵から切り出す）は、次の `build_shell.py` が直接描く。`surfaces/` に描くのは、素材に使うドレス姿だけ（アンソニーは、表情のパーツにも使う）。ほかの衣装の姿を見たいときは `python surfaces.py --outfit gerbera`（`--no-tiara` でティアラなし、`--no-rose` で白薔薇なし。出力はコミットしない）。
     - 前髪（`BANGS`）と、顎の横で内へ巻いて毛先が二つに割れる横髪（`SWEEPS`）は、ちびシェルの髪型を写したもの。耳は横髪にほぼ隠れる。
     - 目の下の細い線（`FLOOR_LINE`、`FLOOR_END`）は、瞳の縁ではなく下まぶたの区切り線。目に固定し、瞳が上を向く 27 番では瞳から離れる。そのときは、見えるようになった瞳の底を丸くつなぎ（`IRIS_ROUND`）、下まぶたの線は浅い弧にする（`LID_LINE`、`LIFTED`）。4 番も、白目の下端が瞳の底より下に来るので同じ作りにし、線を白目の端へ下げる（`LID_DROP`）。線の弧を深くしない。目つきがきつくなるので、太くしない。
     - 上まつげは黒一色にせず、暗い髪色の筋を 2 本、目頭から目尻まで並行に通す（`LASH_STREAKS`、`LASH_HAIR`）。長さはまつげの全長より少し短くする。閉じた目にも入れる。縮めると線には見えず、半ドットほどの色味になる。ちびシェルにも同じ筋が入る。
     - 瞳の下半分の明るい帯は 2 段（`IRIS_BANDS`）。境目は下へふくらむ楕円の弧で、頂点の横の位置を瞳孔に合わせる。中の段を広く取り、下の段は、右下の照りの下端にわずかに重なる高さまで。右下の照りは横長で、瞳の縁を破って白目へ抜ける。
     - 目尻の手前の跳ね（`LASH_TWIG`）は、シェルの大きさで 1.1 ドットほど出す。大きくすると棘に見えて、目つきがきつくなる。二重の線（`CREASE`）は、上まつげのすぐ上に添わせる。閉じた目の二重の線（`CLOSED` の 3 つ目）も、まつげの弧に沿わせて 2 ドットほど上に置く。この 2 つと瞳の帯は `Premiere` だけのもので、ちびシェルは `chibi.py` で以前の形に据え置いてある。
     - 7 番と 9 番の眉（`BROWS` の `cross`）は、眉頭を下げて不機嫌に見せる。眉尻は吊り上げない（きつく見える）。26 番は、瞳を画面の左へ 4 だけ流して、口元と合わせて得意げに見せる。6 では目頭に寄って見え、10 では瞳の底が切れる。実寸では、眉は前髪に沈んで読みにくいので、表情の差は目と口でも付ける。
     - 「ガーベラ」は `gerbera.py`。白いケープ付きのブラウスと、黒に近い紫のコルセット、白と橙の垂れ布の服で、裾の外形はドレスと同じ。「振袖」は `furisode.py`（裾が細い筒形なので、`OUTFITS` の `slim` で裾をつまむ変形を止め、お辞儀では袂をつまむ。袂は腕の形から位置を決めて、真下へ下げる）。「サンタ」と「サンタ帽」は `santa.py`（帽子は `claudia.py` の `HATS`。見るのは `--hat santa`。足すときは `build_shell.py` の `HATS` と `HAT_FILE` にも足す）。「魔女」と「魔女帽」は `witch.py`。「メイド服」と「ホワイトブリム」「メイドキャップ」は `maid.py`（英国の給仕服にならった長い丈と、飾りを抑えたエプロン。丈を詰めたり、リボンを増やしたりしない。長袖は `gerbera.py` の色替えで、袖口のフリルの色は `FR`。お辞儀では、エプロンの縁をつまんだ所からずらして、ふくらませない）。「十二単」は `juni.py`（橙の唐衣、萌黄の表着、緋の長袴。上前の縁が襟から斜めに下りて膝のあたりで角を作り、水平に折れてから裾が床へ開く形と、両脇に覗く白い裳が、十二単らしさの要。袖は `furisode.py` の形を借りて広くし、長く垂れて手の甲までかぶさり、指先だけが覗く。袖口は広袖で、手首から袖の底の角まですべて開ける（振袖は上の三分の一ほどだけが開き、その下の袂は縫い閉じてある。手首の筒と袂に分けて描くと振袖に見える。作者の指摘）。袖に重ねの色は並べず、襟と裾に任せる。袖の表側に、口に沿って表着の緑の太い帯を付け、口の中はすべて、いちばん下の衣の暗い赤にする（作者の指示）。頭には何も足さない）。「聖女」と「ウィンプル」は `saint.py`（作者の希望で、飾りと模様は少なくしてある。後光や色硝子を足さない。宗教の実在の印は使わない）。「軍服」と「軍帽」は `military.py`（作者の希望で「軍ロリ」風。足元まで届く裾広がりのプリーツスカートに、裾のフリル、胸元のジャボとリボン。長いスカートと、後ろに羽織る深紅の裏地の外套は、クローディアらしさとして変えない。外套の丈は膝の上まで（作者の指示。長くしない）で、表の黒が両脇で前へ回り込み、先が尖って裏地の裾より下へ垂れる。スカートは外套より細くして、両脇に裏地を見せる。軍帽は小さく、かぶらずに頭へ傾けて乗せる。傾き `HAT_TILT` は「帽子の角度」の台詞と合わせる。実在の軍や組織の印は使わない）。猫耳、犬耳、麦わら帽子と、眼鏡（`claudia.py` の `GLASSES`。見るのは `--glasses`）は `headwear.py`。衣装を足すときは、このファイルを手本に `claudia.py` の `OUTFITS` へ足し、`build_shell.py` の `OUTFITS`、`descript.txt`、`surfacetable.txt` にも足す（扇を握る手の番号と `addid` も）。
     - 扇の種類は `fans.py`。要の位置、向き、大きさを受け取って、開いた形と閉じた形（27 番で口元に当てる）を描く。「トランプ」から「風見鶏」までは `props.py`（作りは同じ。トランプは持ち主の側が表なので、こちらには裏を見せ、27 番だけジョーカーの表を見せる）。姿勢ごとの位置は `surfaces.py` の `fan` と `closed`。足すときは、`fans.py` か `props.py` の `FANS`、`build_shell.py` の `FANS`、`descript.txt`（`menuitem*` も）、`surfacetable.txt`、辞書（`yaya_etc.dic`、`yaya_aitalk.dic`、`yaya_mouse.dic`、`yaya_ccstats.dic` の称号の数）に足す。姿を見るのは `python surfaces.py --fan harisen`（出力はコミットしない）。
     - アンソニーの執事服は `butler.py`、お盆の上の物は `trays.py`（「ボウリングのピン」から「シュールストレミング」までは `servings.py`）。足すときは、`anthony.py` の `OUTFITS` か `TRAYS` に加え（銀のトレイを描かない物は `PLATELESS` にも。執事服は、当たり判定の対応 `KINDS` も）、`build_shell.py` の `BUTLER` か `TRAYS`、`descript.txt`（`bindgroup*.name` と、着せ替えのメニューに出す `menuitem*` の両方。扇や衣装も同じ）、`surfacetable.txt`、辞書（`yaya_etc.dic`、`yaya_aitalk.dic`、`yaya_mouse.dic`、`yaya_ccstats.dic` の称号の数）にも足す。素体が服からはみ出さないことを確かめる。片眼鏡は `butler.py` の `monocle`（見るのは `--glass`）。姿を見るのは `python anthony.py --outfit haori --tray bonsai 10`（出力はコミットしない）。シェルでは 5 分の 1 に縮むので、細かい模様より大きな形と色で見分けさせる。
  2. `python build_shell.py --hits` で、画像を 1 枚ずつと、まとめる前の `surfaces.txt` を、`work/surfaces_svg/parts/`（コミットしない）に作る（3 分ほど）。シェルには書かない。クローディアは 333x500 に縮小、アンソニーは高さ 300px に縮小して 333x500 の下端中央に置く。`--hits` を付けると、当たり判定の塗り分け図 `surfaces/hits.png` も作る。
     - 一品だけ描くときは `python build_shell.py --only fan_sensu tray_crab`（`--out <フォルダ>` で別の場所に出せる）。`parts/` が無ければ、今のシェルから戻してから描く。画像だけを直すので、形が変わって当たり判定も変わるときや、品を足したときは、全部を作り直す。
  3. `python pack.py` で、`parts/` を種類ごとに 1 枚にまとめて、`shell/master/` を作る。描く工程とは独立していて、描くほうの道具はまとめ方を知らない。
     - 描いてある範囲だけを切り、姿やコマの順に横へ並べ、`surfaces.txt` の `element` の `--clipping` で切り出す。まとめないのは、立ち絵（`surface*.png`）、表情のパーツ（`*_eyes*.png`）、1 枚しか無い種類（執事服とお盆の `*_10.png`）。絵が変わらない画像のファイルには触らない。配布のファイルが減るほか、SSP は 1 枚の画像を使い回して切り出すので、メモリの消費も減る。
     - 並べた位置は `pack.json`（コミットする）にある。シェルの画像を使う道具は、`import pack` して `pack.load('dress_0')` で 1 枚ずつ読む（`work/site/make-wardrobe.py` が手本）。まとめた PNG を直接開かない。
     - 逆に 1 枚ずつへ戻すのは `python pack.py --split`（`--split dress_0 tray_crab --out <フォルダ>` で一部だけ）。描き直さないので、画素は変わらない。
     - `parts/` を作ったあとにシェルが変わっている（pull したときなど）と、古い `parts/` で上書きしないように止まる。
     - 品をなくしたときは、使わなくなった画像の名前が出るので、消して `delete.txt` に足す。
  - 当たり判定は、部品を描く関数ごとに 1 色で塗った絵（`dye`）を Chrome に描かせ、その色の範囲を多角形にする。部品を足したら `dye` に色を、`regions` に判定の名前との対応を足す。
  - Chrome は `--disable-gpu` で起動する（`claudia.py` の `render`）。GPU で描くと、同じ SVG でも起動のたびに画素が変わることがあり、直していない画像まで差分に出る。CPU で描いても、Chrome の版や PC が変われば変わりうる。表情のパーツは顔の外の揺らぎを捨て、値で 10 を超える差があれば止まる。
  - `descript.txt` と `surfacetable.txt` は手で書く。
  - `delete.txt` に載っている名前（`shell\master\surface1.png`、`6`、`7`、`11`、`25`、`26`）の画像は、更新のときに消されるので作らない。種類ごとにまとめる前の画像（`dress_0.png`、`tray_tea_move0.png` など）も載せてあるので、その名前の画像はシェルに戻さない。画像をやめるときは、ここに足す。
- 各シェルの `thumbnail.png`（SSP のシェルのメニューで、カーソルを重ねると出る）は、`work/thumbnail/make-shell-thumbnails.ps1` がシェルのフォルダの `surface0.png` と `surface10.png` から作る。名前は `descript.txt`、添え書きは `work/thumbnail/shell-text.txt` から取る。シェルを足したら、添え書きの行とスクリプトの `-Shell` の既定値にも足す。
- 立ち絵を直したら、それを使う素材も作り直す: `work/surfaces_svg/icon.py`（アイコンとメニューの元の絵）のあとに `work/icon/make-icon.ps1` と `work/menu/make-menu.ps1`、`work/stage/make-stage.py`（緞帳の舞台。サムネイル、OGP、紹介ページの表紙の下絵）のあとに `work/thumbnail/make-thumbnail.ps1` と `work/ogp/make-ogp.ps1`、ほかに `work/thumbnail/make-shell-thumbnails.ps1`、`work/aigraph/make-aigraph.ps1`、`work/site/make-portraits.py`、`work/site/make-wardrobe.py`（紹介ページの `site/wardrobe/` と、表紙の着せ替え。`shell/master/` のパーツと `shell/small/` の画像を重ねるので、それぞれの `pack.py` と `build.py --install` のあとに。ネタ枠の品は、画像にモザイクをかけて中身を明かさない。着せ替えは増えるので、紹介ページに数を書かない）。`site/img/thumbnail.png` と `site/img/ogp.png` は、ルートの `thumbnail.png` と `work/ogp/social-preview.png` の複製。
- 三面図（正面、側面、背面）は `python work/surfaces_svg/turnaround.py` が `work/surfaces_svg/turnaround/` に描く（いつものドレスと燕尾服だけ）。正面は立ち絵そのもの。側面と背面は立ち絵から決まらない所が多く、横顔、後ろ髪、背中の編み上げ、腰の後ろの紫のリボンは、この図で決めた形。髪は束ねていない。頭の上では一続きで、首から下で、背中へ下りる髪と、肩へ流れて縦ロールになる髪に別れる（頭頂から境目を引くと、束ねた髪に見える）。後ろの毛先は、幅、長さ、曲がりを揃えない。背中の中ほどで終わる短い段を長い段に重ね、毛先は重さで下へ落として、外へ跳ねさせない（重力に逆らうのは縦ロールだけ）。ただし真下に揃えると不自然なので、うねりの強さを束ごとに少しずつ変える。短い段の毛先を横一列に揃えると、短い鬘をかぶせたように見えるので、高さを散らす。靴は低い踵付きで、爪先は接地するので正面の絵は変わらない。アンソニーの頭のひれは、角ではなく、筋の無いふっくらした背びれで、原典のうにゅうと同じく 3 本が前後に並び、正面からは 1 本に見える。立ち絵の部品を直したら描き直し、紹介ページの図（`work/site/make-sheets.py`）も作り直す。
- 一枚絵を描く道具は `work/picture/`（自由帳 `draw-free.py`、早描き `draw-picture.py`。使い方は `work/picture/README.md`）。立ち絵の部品をそのまま使うので、**着せ替えや表情を足したとき、`work/surfaces_svg/` の関数を変えたときは、同じコミットで画材も直し、`python work/picture/check.py` を通す**（手順は README の「着せ替えを足したとき」）。
- `Classic` の画像は体の内側のアルファが 252〜253 で生成される。元素材（`work/surfaces/`）や画像を直したら、`powershell -NoProfile -ExecutionPolicy Bypass -File work/surfaces/fix-alpha.ps1` で、アルファ 240〜254 を 255 にそろえる（既定で `work/surfaces/` と `shell/master_old/` の全部。`-DryRun` で数えるだけ、`-Path` で対象を絞る）。`surfaces.txt` は手で書いた矩形などの当たり判定で、9 番の頬紅（1910）は `animation9999` で重ね、1900・1901 は無い。

## ちびシェル（`shell/small/`）

- 名前は `Small`。2.5 頭身のちびキャラのシェルで、Codex Pets の 1 セル（192x208）に合わせて作った。サーフェス番号（0〜9、25〜29、10・11・12・19）と、当たり判定の名前（`Head` `Face` `Bust` `Hair` `Fan` `Skirt` `Foot`、`Tray` `Body`）と `Rose` は master と同じなので、辞書はそのまま使える。
- 大きさ: クローディアは 192x208 のキャンバスに高さ約 200px（足元 y=204、中心 x=96。元画像 1024x1536 の倍率 148/1024）、アンソニーは 112x128 に高さ約 120px（足元 y=124、中心 x=56。倍率 104/1024）。高さの比は master_old と同じ 5:3。
- 作り方（Python に numpy、opencv-python、Pillow、playwright と、Chrome が要る）:
  - `python work/surfaces_small_svg/build.py` が、座標から描いた SVG と大きい PNG（`surfaces/`）、シェルと同じ画像（`preview/`）、見本（`review.png`、`review_dark.png`）、当たり判定の塗り分け図（`hits.png`）を作る。`--install` を付けると、`shell/small/` の画像と `surfaces.txt` も書く。どちらも手で直さない（`descript.txt` と `surfacetable.txt` は手で書く）。
  - `chibi.py` がクローディア、`chibi_anthony.py` がアンソニー。体、髪、服、姿勢は、画像生成だった以前のちびの原画（`work/surfaces_small/src/`）を測って座標に起こし、なるべく似せてある。着せ替えは無い。
  - 頭頂は `Premiere` と同じく、分け目の両脇が盛り上がり、横髪の付け根の線が分け目へ細く消える（`cap`、`ROOTS`）。うつむく 4 番とお辞儀では、ティアラの上に見える。
  - 髪飾りとリボンは `Premiere` に合わせてある（編み込みと耳飾りは無し、白薔薇の葉は深緑の 2 枚、リボンは暗い紫）。
  - 目、眉、口、頬は `work/surfaces_svg/` の表情の指定（`surfaces.py` の `FACES` と `POSES`）をそのまま使う。**`Premiere` の表情を変えると、ちびも作り直したときに変わる。**ただし、不機嫌（`cross`）と平ら（`flat`）の眉は、ちび専用の形（`STRAIGHT`）を使う。 形はちび用に直してある。目は縦に高くし（`EYE`、`ARC`、`EYE_ARC`、`IRIS`）、上まぶたの弧を少し平らに下ろし（`HOOD`。開いた目だけに効く）、瞳の底は `Premiere` と同じく平らに切って細い線で締め（`FLOOR`。線は目尻の側へ、縮めて半ドットほどはみ出させる。`FLOOR_END`。瞳が上を向く 27 番では、`Premiere` と同じく線を瞳から離し、縮めても白が 1 段残る高さに置く。`LOW`）、目尻を少し上げ（`SLANT`。細めた目は `SLANT_NARROW`）、眉の動きは縮めても読めるように強め（`BROW_GAIN`、`STRAIGHT`）、閉じた口は弧を深くした（`LIPS`）。
  - 縮めると潰れる細い線（下まつげ、毛の流れ、扇の金模様など）は描かない。
  - アンソニーの 11 番の見開いた目は、19 番と同じ大きさ（`stare`）。
  - 表情のパーツは、どれも同じ矩形で切り出し、同じ位置に重ねる。
  - 当たり判定は `Premiere` と同じ作り（部品ごとに 1 色で塗った絵から、見えている形の多角形を起こす）。部品を足したら `area` で囲む。輪郭を起こす処理は `work/surfaces_svg/build_shell.py` の `trace` を共用する。
  - 以前の画像生成の版（`work/surfaces_small/`）は、測った元の絵の控えとして残してある。その `build.py` は、今のシェルを上書きしないように `work/surfaces_small/old/`（コミットしない）へ出す。
- 確かめ方: **`scripts/check-shell.ps1` は master しか見ない**（master_old も同じ。small の `surfaces.txt` を壊しても通る。実験で確かめた）。small は `scripts/dump-surface.ps1 -Shell small -Surface 0-9,25-29,1000,1001,1010,1011,1700,1701`（アンソニーは `-Scope 1 -Surface 10-12,19`。`-Collision` で当たり判定、`-Animation 100 -Sheet` でお辞儀のコマ）で、SSP に合成させて見る。試験用 SSP が動いていると、数回に 1 回 `no frame ... was written` で失敗することがある（繰り返せば通る）。
- master_old との違い:
  - 7 番は 0 番に表情のパーツを重ねず、立ち絵の画像（`surface7.png`）を持つ（顔のほかは 0 番と同じ絵）。
  - 9 番は頬紅のアニメ（1910）を使わず、頬紅つきの顔のパーツ（`claudia_eyes_9.png`）を重ねる。まばたきは付けていない。
  - 28 番（お辞儀）の 1010 は頭が 9px、1011 は 28px ほど沈む。足元はそろえてある。1010・1011 と、ドラッグ中の 19・29 には当たり判定を置いていない。
  - `Skirt` の当たり判定は、裾だけ（`build.py` の `SKIRT_TOP` より下）。メニューは「当たり判定のない所のダブルクリック」で開くので、スカートの上のほうと腕には判定を置かない（以前、広く取って誤爆すると指摘を受けた）。広げるときは、メニューを開ける余白が体に残るかを考える。
  - 29 番（ドラッグ中）は足が 14px 浮く。
- バルーン: `descript.txt` に、頭の上に出る縦長バルーン `claudia_vertical`（名前は `クローディア（頭上）`）の `balloon`、`default.balloon.path`、`recommended.balloon`、`recommended.balloon.path` を書いた（シェル側の指定が、ゴーストの `descript.txt` より優先される）。SSP の試験用インスタンスでは、シェルを切り替えただけではバルーンは変わらなかった（原因は調査中）。切り替えるには `\![change,balloon,クローディア（頭上）]`。このバルーンでは、吹き出しの下端がキャラクターの窓の上端に、中央をそろえて付く（クローディアもアンソニーも確かめた）。吹き出しの位置は、`descript.txt` のオフセットを 0 にして、バルーン側の `windowposition` に任せている。

## 見た目の決まり（デザインシステム）

バルーン、メニュー、アイコン、サムネイルやバナー、HTML のページ、バルーンの中の文字の装飾（`\f[...]`）など、目に見えるものを作ったり直したりする前に、`docs/design-system.md` を読む。色、書体、飾りの部品、媒体ごとの作り方と、仕上げの確かめがある。既存の素材は、頼まれない限りこれに合わせて作り直さない。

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
