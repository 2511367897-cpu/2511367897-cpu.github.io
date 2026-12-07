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

## 发布说明

- 页面里 EvalPilot 的 `python -m app.offline_demo` 已随 PR #2 合并进 main（合并提交 `2ccb943`），clone 后直接在 main 上运行即可。
- 网站发布在 https://2511367897-cpu.github.io （仓库 2511367897-cpu/2511367897-cpu.github.io，`main` 根目录，附 `.nojekyll`）。
