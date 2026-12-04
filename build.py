# src/app.html を src/worker.template.js に埋め込んで worker.js を作る
import json
s = open('src/app.html', encoding='utf-8').read()
t = open('src/worker.template.js', encoding='utf-8').read()
open('worker.js', 'w', encoding='utf-8').write(t.replace('__APP_HTML__', json.dumps(s, ensure_ascii=False)))
