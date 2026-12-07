# Ning Li 个人网站 v2（静态单页）

用浏览器直接打开 `index.html` 就能预览。所有资源（字体、图标、数据）都在本目录内，不依赖 CDN。

## 目录

```
index.html               页面（图标雪碧图已内联）
assets/css/style.css     样式
assets/js/main.js        数据渲染、贡献日历、复制按钮、可选的实时刷新、入场过渡
assets/fonts/            Inter、JetBrains Mono（OFL）
assets/icons/            Lucide（ISC）、Simple Icons（CC0）原始 SVG
data/github-stats.json   GitHub 公开数据快照（.js 为同内容，供 file:// 打开时使用）
tools/fetch_github_data.py  重新生成数据快照（仅用 Python 标准库）
tools/build_sprite.py       把 assets/icons 内联进 index.html
CREDITS.md               开源资源来源与许可证
licenses/                各资源许可证全文
```

## 更新数据

```bash
python3 tools/fetch_github_data.py 2511367897-cpu   # 刷新 data/github-stats.{json,js}，“数据截至”日期会自动更新
python3 tools/build_sprite.py                       # 增删图标后再执行
```

页面上的“从 GitHub 实时刷新”按钮只有点击后才会请求 `api.github.com`，并且只更新仓库数、Star 和最近推送三项；请求失败时会保留静态快照，不会出现空白。

## 发布前注意

- 页面里 EvalPilot 的 `python -m app.offline_demo` 来自 PR #2。合并到 main 之前，访客需要先 `git checkout offline-demo`，页面上已经写明；合并后可以删掉那条提示。
- 想公开发布时，把整个目录上传到 GitHub Pages 或其他静态托管即可。
