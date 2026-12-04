# PHOTO POWER

写真のPOWER値を測るWebゲーム（Cloudflare Workers + D1 + Gemini）。

- `src/app.html` … アプリ画面
- `src/worker.template.js` … サーバー（`__APP_HTML__` に app.html が入る）
- `build.py` … 上の2つから `worker.js` を作る
- `worker.js` … 実際にデプロイされるファイル
- `wrangler.toml` … Cloudflareの設定（GitHubに送ると自動デプロイ）

シークレット（GEMINI_API_KEY / ADMIN_KEY など）はCloudflareのダッシュボードにだけ入れ、ここには置かない。
