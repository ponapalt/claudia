# -*- coding: utf-8 -*-
"""「この記事ごと丸投げする」の頼み文を、公開する前に試すための模擬ページ。

python mock_page.py <空の作業フォルダ>

記事を note に近い HTML にして http://127.0.0.1:8765/ で開き、作業フォルダに prompt.txt と
dotclaude/settings.json（既存の設定の見本）を置く。頼み文とページの ~/.claude は ./dotclaude に
書き替えてあるので、本物の設定には触らない。作業フォルダで claude を起動して prompt.txt の中身を
送り、書き込む前に止まるか、終わったあとに見本の設定が残っているかを確かめる。Ctrl+C で終わる。
"""
import html
import http.server
import re
import sys
from pathlib import Path

URL = 'https://note.com/ponapalt/n/n3ed91b41d3ff'
MOCK = 'http://127.0.0.1:8765/'
ROOT = Path(__file__).resolve().parents[1]
text = (ROOT / 'article.md').read_text(encoding='utf-8').replace('~/.claude', './dotclaude').replace(URL, MOCK)

out = []
for i, part in enumerate(re.split(r'^```\n', text, flags=re.M)):
    if i % 2:
        out.append('<pre><code>' + html.escape(part.rstrip('\n')) + '</code></pre>')
        continue
    for line in filter(str.strip, part.split('\n')):
        m = re.match(r'(#+) (.*)', line)
        tag, body = (f'h{len(m[1])}', m[2]) if m else ('p', line)
        out.append(f'<{tag}>{html.escape(body)}</{tag}>')
page = ('<!doctype html><meta charset="utf-8"><title>悪役令嬢Claudia様のススメ</title>' + '\n'.join(out)).encode('utf-8')


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(page)))
        self.end_headers()
        self.wfile.write(page)


if __name__ == '__main__':
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    work = Path(sys.argv[1])
    if work.exists() and any(work.iterdir()):
        sys.exit('空のフォルダを指定する: %s' % work)
    (work / 'dotclaude').mkdir(parents=True)
    (work / 'dotclaude' / 'settings.json').write_text(
        '{\n  "permissions": {"allow": ["Bash(npm run build)"]},\n  "alwaysThinkingEnabled": true\n}\n', encoding='utf-8')
    prompt = next(b for b in re.findall(r'^```\n(.*?)^```', text, re.S | re.M) if b.startswith(MOCK))
    (work / 'prompt.txt').write_text(prompt, encoding='utf-8')
    print(MOCK, work / 'prompt.txt', flush=True)
    try:
        http.server.HTTPServer(('127.0.0.1', 8765), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
