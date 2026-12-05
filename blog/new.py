#!/usr/bin/env python3
"""Create a new Markdown post: python3 blog/new.py TAG 'Title'."""
import datetime
import json
import pathlib
import sys

if len(sys.argv) != 3:
    sys.exit(__doc__)
tag, title = sys.argv[1:]
root = pathlib.Path(__file__).resolve().parent
index = root / 'posts.json'
posts = json.loads(index.read_text(encoding='utf-8'))
today = datetime.date.today().isoformat()
n = 1
while any(p['slug'] == f'{today}-{n}' for p in posts) or (root / 'posts' / f'{today}-{n}.md').exists():
    n += 1
slug = f'{today}-{n}'
(root / 'posts' / f'{slug}.md').write_text('## 내용\n\n', encoding='utf-8')
(root / 'posts' / slug).mkdir(parents=True, exist_ok=True)
posts.append({'slug': slug, 'date': today, 'tag': tag, 'title': title})
index.write_text(json.dumps(posts, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(root / 'posts' / f'{slug}.md')
