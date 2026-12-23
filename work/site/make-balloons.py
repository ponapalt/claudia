"""紹介ページの吹き出しの画像（site/img/）を、このゴーストの辞書と SSP で撮る。

python work/site/make-balloons.py [名前...]      名前を省くと全部
python work/site/make-balloons.py --list

ukagaka-developer スキルの scripts/ が要る（環境変数 UKAGAKA_DEVELOPER で場所を指定できる）。
SSP の balloon フォルダに、リポジトリの claudia/ へのショートカットを置いておく（専用バルーンを見つけさせるため）。

作者の手元の情報（呼び名、作業フォルダ、履歴、称号）を写さないように、次のものを一時フォルダに作って使う。
- ゴーストの複製。変数のファイルを持たないので、呼び名は初期値の「あなた」になる
- 架空の %USERPROFILE%。履歴、セッション、会話の記録、プラグインを、もっともらしく作る
- 架空の作業フォルダ。subst で空きのドライブに割り当てて、「W:/my-app」のように短く見せる

台詞は、辞書の関数を shiori.ps1 で評価して作る。候補がいくつもあるときは、欲しい言葉を含むものが出るまで繰り返すので、
辞書から消えた台詞は撮れずに止まる。SSP には、その台詞を再生して吹き出しを描かせるだけ。
名前が吹き出しの画像の名前になる（<名前>-0.png がクローディア、-1.png がアンソニー）。
終わったら SSP を閉じ、ドライブの割り当ても一時フォルダも片付ける。
"""
import datetime
import glob
import json
import os
import random
import re
import shutil
import string
import subprocess
import sys
import tempfile
import uuid

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = os.path.join(ROOT, 'site', 'img')
NOW = datetime.datetime.now()
rnd = random.Random(1224)


def skill():
    if os.environ.get('UKAGAKA_DEVELOPER'):
        return os.path.join(os.environ['UKAGAKA_DEVELOPER'], 'scripts')
    found = glob.glob(os.path.expanduser('~/.claude/plugins/cache/ukagaka-developer/ukagaka-developer/*/skills/ukagaka-developer/scripts'))
    if not found:
        sys.exit('ukagaka-developer の scripts が見つからない。環境変数 UKAGAKA_DEVELOPER にスキルのフォルダを書く')
    return max(found, key=os.path.getmtime)


# ---------------------------------------------------------------- 撮るもの
def pick(call, *want):
    """call を、want を全部含む台詞が出るまで繰り返す"""
    found = ' && '.join(f"STRSTR(_r, '{w}', 0) >= 0" for w in want)
    return f"_r = '' ; for _i = 0 ; _i < 300 ; _i++ {{ _r = {call} ; if {found} {{ break }} }} ; _r"


# 功績録の数。見届けた数は辞書の変数に入れ、依頼の数は架空の履歴を読ませる
STATS = ("CCS.RollDay ; ccshpos = 0 ; void CCS.HistRead(100000) ; ccssince = GETSECCOUNT - 90 * 86400 ; ccsdlogsince = 20260925 ; ccsanswer = 412 ; ccsdone = 268 ; ccslong = 31 ; "
         "ccsworkmax = 15120 ; ccsbreak = 9 ; ccsd_busy = 6840 ; ccsd_work = 9360 ; ccsd_new = 5 ; ccsd_done = 3 ; ccsd_answer = 8 ; ")
WEAR = "outfitnow = '{}' ; butlernow = '{}' ; traynow = '紅茶とクッキー' ; fannow = '洋扇' ; hatnow = '' ; "

SHOTS = {
    'cc-wait': pick("CC.TalkWaiting('permission prompt', 'Bash', 'npm test を実行')", '許可をお待ちですわよ'),
    'cc-run': 'CC.Quick(CC.PageRun)',
    'cc-hist': 'CC.Quick(CC.PageHist(1))',
    'cc-new': 'CC.Quick(CC.PageNew(1))',
    'cc-inv': "CC.Quick(CCI.Page('plugin', 1))",
    'cc-done': pick("CC.WithLabel(CC.TalkDoneStats(840, IHASH('files', 3, 'command', 12, 'look', 8, 'tool', 23)), 'ログイン画面の入力チェックを追加')", '14分の大仕事', '一度もつまずかずに'),
    'cc-fail': pick("CC.WithLabel(CCH.TalkFailure('rate_limit', ''), 'README の英語版を作成')", '使える量の上限'),
    'cc-break': pick('CC.TalkBreak(1, 2)', '一息お入れなさい。\\w8\\1ダージリン'),
    'report': STATS + "ccsperiod = 'today' ; CC.Quick(CCS.PageReport)",
    'titles': STATS + 'CC.Quick(CCS.PageTitles)',
    'tea-start': "reference = ('OnChoiceSelectEx', 'TM.StartTea', '0') ; " + pick('TM.StartTea', 'かしこまりました').replace('_r = TM', 'tmtimers = IARRAY ; _r = TM'),
    'pomo': pick('TM.TalkLongBreak(4, 15)', 'よく頑張りましたわ'),
    'menu': STATS + "AYATEMPLATE.LastTalk = 'x' ; " + pick('OpenMenu', 'よろしくてよ'),
    'talk-date': '=婚約破棄を言い渡されたら',
    'time15': None,
    'poke-tray': '=クッキーをご所望でございますか。\\w8\\0\\s[7]それは',
    'poke-rose': pick('MouseMove0Rose', '今朝お庭で'),
    'wear-saint': WEAR.format('聖女', '修道士服') + pick('DressupTalk.Combo', '礼拝の鐘'),
    'wear-military': WEAR.format('軍服', 'バトルジャケット') + pick('DressupTalk.Combo', '全軍、前へ'),
}


def literal(want):
    """引数の要らない台詞は、辞書の行からそのまま取る"""
    for p in glob.glob(os.path.join(ROOT, 'ghost', 'master', 'dic', 'normal', '*.dic')):
        for line in open(p, encoding='utf-8'):
            line = line.strip()
            if want in line and line[0] in '\'"' and line[-1] == line[0]:
                return line[1:-1]
    sys.exit(f'辞書に無い台詞: {want}')


# \0 の吹き出しだけを使うもの（頁とメニュー）
SOLO = {'cc-run', 'cc-hist', 'cc-new', 'cc-inv', 'report', 'titles', 'menu'}


# ---------------------------------------------------------------- 架空の家
FOLDERS = {'my-app': 9, 'blog': 5, 'api-server': 5, 'docs-site': 3, 'game-proto': 3, 'recipe-box': 3, 'dotfiles': 1, 'photo-sorter': 2, 'weather-bot': 2, 'chat-ui': 3, 'budget-tool': 2, 'study-notes': 2}
TITLES = [('my-app', 'テストが落ちる原因の調査'), ('blog', 'ダークモード対応'), ('my-app', 'ログイン画面の入力チェックを追加'), ('docs-site', '検索の索引を作り直す'), ('api-server', '依存パッケージの更新'),
          ('game-proto', '当たり判定の見直し'), ('recipe-box', '材料の分量計算を直す'), ('chat-ui', '長い発言の折り返しを直す'), ('photo-sorter', '撮影日で並べ替え'), ('weather-bot', '通知の時刻を変更')]


def dump(path, *rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as fp:
        fp.write('\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in rows) + ('\n' if len(rows) > 1 else ''))


def build_home(home, work, drive, ghost):
    claude = os.path.join(home, '.claude')
    now = NOW.timestamp()
    for f in FOLDERS:
        os.makedirs(os.path.join(work, 'work', f))

    def talk(folder, sid, title, at, tool=None):
        content = [{'type': 'tool_use', 'id': 't1', 'name': 'Bash', 'input': tool}] if tool else [{'type': 'text', 'text': '終わりました。'}]
        stamp = datetime.datetime.fromtimestamp(at, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        dump(os.path.join(claude, 'projects', re.sub('[^A-Za-z0-9]', '-', f'{drive}\\work\\{folder}'), sid + '.jsonl'),
             {'type': 'ai-title', 'aiTitle': title, 'sessionId': sid}, {'type': 'assistant', 'message': {'role': 'assistant', 'content': content}, 'timestamp': stamp})

    history = []  # (時刻, フォルダ, sessionId)
    # 今動いているもの
    for n, (folder, title, status, ago, tool) in enumerate((('my-app', '認証まわりのリファクタリング', 'waiting', 130, {'command': 'npm test', 'description': 'npm test を実行'}),
                                                          ('blog', 'README の英語版を作成', 'busy', 860, None), ('api-server', 'API のエラー処理を統一', 'idle', 1880, None))):
        sid = str(uuid.UUID(int=rnd.getrandbits(128)))
        talk(folder, sid, title, now - ago, tool)
        dump(os.path.join(claude, 'sessions', f'{4100 + n}.json'), dict(pid=4100 + n, sessionId=sid, cwd=f'{drive}\\work\\{folder}', kind='interactive', name=f'{folder}-0{n}', status=status,
                                                                    statusUpdatedAt=int((now - ago) * 1000), **({'waitingFor': 'permission prompt'} if tool else {})))
        history.append((now - ago - 60, folder, sid))
    # 続きを開けるもの。1 件目だけ、1 時間以内
    at = now - 2700
    for n in range(45):
        folder, title = TITLES[n % len(TITLES)]
        sid = str(uuid.UUID(int=rnd.getrandbits(128)))
        talk(folder, sid, title, at)
        history.append((at - 120, folder, sid))
        at -= rnd.uniform(3, 15) * 3600
        if datetime.datetime.fromtimestamp(at).hour < 8:
            at -= 9 * 3600  # 夜は眠るもの
    # それより前からの依頼。9 月までは端末の仕事が少なく、だんだん増える
    day = datetime.datetime(NOW.year, NOW.month, NOW.day) - datetime.timedelta(days=128)
    while day.date() <= NOW.date():
        today = day.date() == NOW.date()
        if today or day.weekday() != 6 or rnd.random() < .5:
            n = 34 if today else 126 if day.date() == datetime.date(2026, 11, 14) else rnd.randint(28, 74)
            # 表の下のほうのフォルダほど、しばらく触っていない
            ago = (NOW - day).days
            names = [f for i, (f, k) in enumerate(FOLDERS.items()) if i < 4 or ago >= i for _ in range(k * k)]
            for _ in range(n):
                hour = rnd.choices(range(24), (3, 2, 0, 0, 0, 1, 3, 6, 9, 14, 16, 12, 6, 13, 16, 15, 12, 9, 6, 5, 8, 9, 7, 5))[0]
                if today:
                    t = rnd.uniform(min(day.timestamp() + 7 * 3600, now - 5400), now - 300)
                else:
                    t = day.timestamp() + hour * 3600 + rnd.uniform(0, 3600)
                history.append((t, rnd.choice(names), str(uuid.UUID(int=rnd.getrandbits(128)))))
        day += datetime.timedelta(days=1)
    history.sort()
    dump(os.path.join(claude, 'history.jsonl'), *({'display': '', 'timestamp': int(t * 1000), 'project': f'{drive}\\work\\{f}', 'sessionId': s} for t, f, s in history))
    # プラグイン
    plugins = [('code-tidy', 'garden-tools', True, ('tidy', 'explain-diff'), ()), ('release-notes', 'garden-tools', True, ('release-notes',), ()), ('test-runner', 'workbench', False, ('run-tests',), ('test-db',)),
               ('ukagaka-notify', 'claudia', True, (), ())]
    installed = {}
    for name, market, on, skills, servers in plugins:
        path = os.path.join(claude, 'plugins', 'cache', name)
        os.makedirs(path)
        for sk in skills:
            os.makedirs(os.path.join(path, 'skills', sk))
            with open(os.path.join(path, 'skills', sk, 'SKILL.md'), 'w') as fp:
                fp.write('x\n')
        if servers:
            dump(os.path.join(path, '.mcp.json'), {'mcpServers': {k: {'command': 'node'} for k in servers}})
        installed[f'{name}@{market}'] = [{'scope': 'user', 'version': '1.0.0', 'installPath': path}]
    dump(os.path.join(claude, 'plugins', 'installed_plugins.json'), {'version': 2, 'plugins': installed})
    dump(os.path.join(claude, 'settings.json'), {'enabledPlugins': {f'{n}@{m}': on for n, m, on, _, _ in plugins}})
    dump(os.path.join(claude, 'plugins', 'known_marketplaces.json'), {'claudia': {'source': {'source': 'directory', 'path': 'x'}, 'installLocation': os.path.join(ghost, 'ghost', 'master', 'ccplugin')}})


# ---------------------------------------------------------------- 実行
def main():
    names = sys.argv[1:]
    if names == ['--list']:
        return print('\n'.join(SHOTS))
    if set(names) - set(SHOTS):
        sys.exit(f'無い名前: {set(names) - set(SHOTS)}')
    scripts = skill()
    tmp = tempfile.mkdtemp(prefix='claudia-balloons-')
    drive = next(f'{d}:' for d in 'WVUTSRQP' if d in string.ascii_uppercase and not os.path.exists(f'{d}:\\'))
    ghost, home, work, empty = (os.path.join(tmp, d) for d in ('ghost', 'home', 'work', 'empty'))

    def run(script, *args, home=os.environ['USERPROFILE']):
        r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(scripts, script), *args, '-GhostRoot', ghost],
                           cwd=ghost, env={**os.environ, 'USERPROFILE': home}, capture_output=True, encoding='utf-8', timeout=150)
        return r.returncode, r.stdout.strip() + r.stderr.strip()

    ssp = False
    try:
        for d in ('ghost', 'claudia', 'claudia_vertical', os.path.join('shell', 'master')):
            shutil.copytree(os.path.join(ROOT, d), os.path.join(ghost, d), ignore=shutil.ignore_patterns('profile', 'yaya_variable.cfg', '.git*'))
        shutil.copy(os.path.join(ROOT, 'install.txt'), ghost)
        # 同梱のバルーンと、既定のシェルで開かせる。SSP が知っている元のフォルダを指す（複製のほうのパスでは、既定のバルーンになる）
        os.makedirs(os.path.join(ghost, 'ghost', 'master', 'profile'))
        with open(os.path.join(ghost, 'ghost', 'master', 'profile', 'ghost.dat'), 'w', encoding='utf-8', newline='\r\n') as fp:
            fp.write(f'Charset,UTF-8\n__system_settings_version__,2\nballoon,{ROOT}\\claudia\\\nshell,shell\\master\\\nFirstBoot,booted\n')
        os.makedirs(empty)
        os.makedirs(work)
        build_home(home, work, drive, ghost)
        subprocess.run(['subst', drive, work], check=True)

        def script_of(name):
            code = SHOTS[name]
            if name == 'time15':
                return "\\u\\s[10]\\0\\s[0]15時ですわ。" + literal('お茶の時間ですわ').replace('%(sweets)', 'スコーン') + '\\e'
            if code[0] == '=':
                return literal(code[1:])
            rc, text = run('shiori.ps1', '-Eval', code, home=home)
            wants = re.findall(r"STRSTR\(_r, '(.*?)', 0\)", code)
            if rc or not text or '\n' in text or any(w not in text for w in wants):
                sys.exit(f'{name} の台詞を作れない（{rc}）: {text[:1500]}')
            return text

        todo = names or list(SHOTS)
        talks = {name: script_of(name) for name in todo}  # 変数のファイルを取り合うので、並行には動かせない

        # 描かせる間に、時報やランダムトークや、作者の Claude Code の見張りが割り込まないようにする。
        # SSP の %USERPROFILE% を空の家に替えると、balloon フォルダのショートカットをたどれなくなるので、辞書のほうを書き換える
        for dic in glob.glob(os.path.join(ghost, 'ghost', 'master', 'dic', 'normal', '*.dic')):
            with open(dic, encoding='utf-8') as fp:
                text = fp.read()
            text = re.sub(r'(?m)^(OnSecondChange|OnMinuteChange)$', r'\1_off', text)
            text = re.sub(r'''GETENV\((["'])USERPROFILE\1\)''', lambda _: "'" + empty.replace('\\', '/') + "'", text)
            with open(dic, 'w', encoding='utf-8', newline='\n') as fp:
                fp.write(text)
        rc, log = run('run-ssp.ps1')
        ssp = True
        if rc not in (0, 2):
            sys.exit(log)
        run('sstp.ps1', '-Script', r'\0\![change,balloon,クローディア]\_w[500]\e')
        for name in todo:
            # 撮るのは話し終わった吹き出しなので、間（\w）は飛ばす
            rc, log = run('sstp.ps1', '-Script', re.sub(r'\\w\d', '', talks[name]), '-Balloon')
            found = re.findall(r'(?m)^balloon: (.*balloon(\d)\.png)', log)
            if rc or not found:
                sys.exit(f'{name} を撮れない（{rc}）: {log}')
            if name in SOLO:
                found = [f for f in found if f[1] == '0']
            for path, scope in found:
                shutil.copy(path, os.path.join(OUT, f'{name}-{scope}.png'))
            print(name, [s for _, s in found], flush=True)
    finally:
        if ssp:
            run('run-ssp.ps1', '-Stop')
        subprocess.run(['subst', drive, '/d'], capture_output=True)
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == '__main__':
    main()
