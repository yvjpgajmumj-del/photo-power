# src/app.html と src/og_assets.json を src/worker.template.js に埋め込んで worker.js を作る
# （og_assets.json は tools/gen_og.py で作る）
import json
s = open('src/app.html', encoding='utf-8').read()
t = open('src/worker.template.js', encoding='utf-8').read()
og = open('src/og_assets.json', encoding='utf-8').read()
art = open('src/articles.js', encoding='utf-8').read()
sam = open('src/samples.json', encoding='utf-8').read()
open('worker.js', 'w', encoding='utf-8').write(t.replace('__APP_HTML__', json.dumps(s, ensure_ascii=False)).replace('__OG_ASSETS__', og).replace('/*__ARTICLES__*/', art).replace('__SAMPLES__', sam))
