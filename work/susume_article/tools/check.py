# -*- coding: utf-8 -*-
"""article.md の点検。直したら、note に貼る前に実行する。問題があれば終了コード 1。

- 定義書のコードブロックが Ojousama.md と一字一句同じか
- 設定の例が JSON として読めるか、小言（tips）が Claude Code の上限に収まるか
- 地の文に、バッククォートで囲んでいない「～.md」がないか（note が外部サイトへのリンクにする）
- 地の文に、バックスラッシュがないか（note に貼ると、バッククォートで囲んでいても消える）
- 図のファイルが揃っているか
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
text = (ROOT / 'article.md').read_text(encoding='utf-8')
style = (ROOT / 'Ojousama.md').read_text(encoding='utf-8').strip()
blocks = re.findall(r'^```\n(.*?)^```', text, re.S | re.M)
prose = re.sub(r'^```\n.*?^```', '', text, flags=re.S | re.M)
bad = []

if text.count('```') % 2:
    bad.append('コードブロックの閉じ忘れ')
if [b.strip() for b in blocks if b.startswith('---')] != [style]:
    bad.append('定義書が Ojousama.md と違う')
keys = set()
for b in blocks:
    if not b.startswith('{'):
        continue
    try:
        d = json.loads(b)
    except ValueError as e:
        bad.append(f'JSON が読めない: {e}: {b[:40]!r}')
        continue
    keys |= set(d)
    tips = d.get('spinnerTipsOverride', {}).get('tips', [])
    if len(tips) > 200 or any(len(t) > 500 for t in tips):
        bad.append('小言が上限（200 本、1 本 500 字）を超えている')
for k in ('language', 'outputStyle', 'spinnerVerbs', 'spinnerTipsOverride', 'attribution'):
    if k not in keys:
        bad.append(f'設定の例に {k} がない')
for m in re.findall(r'\S*\.md\b', re.sub(r'`[^`\n]*`', '', prose)):
    bad.append(f'バッククォートで囲んでいない .md: {m}')
for m in re.findall(r'.{0,12}\\.{0,12}', prose):
    bad.append(f'地の文のバックスラッシュ: {m}')
for f in re.findall(r'!\[[^\]]*\]\(([^)]+)\)', prose):
    if not (ROOT / f).is_file():
        bad.append(f'図がない: {f}')

sys.stdout.reconfigure(encoding='utf-8')
print('\n'.join(bad) if bad else f'問題なし（{len(text)} 字、コードブロック {len(blocks)} 個）')
sys.exit(bool(bad))
