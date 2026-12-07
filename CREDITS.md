# 开源资源致谢 / Credits

本站所有第三方资源都已下载并打包在本目录内，页面运行时不访问任何 CDN。
（唯一的可选网络请求：点击“从 GitHub 实时刷新”按钮时才会请求 `api.github.com`。）

| 资源 | 用途 | 来源仓库 | 许可证 | 本地文件 |
|---|---|---|---|---|
| Lucide（lucide-static 1.88.0） | 界面图标（22 个） | https://github.com/lucide-icons/lucide | ISC；其中源自 Feather 的图标（arrow-up-right、calendar、check、clock、code、terminal）另适用 MIT（© Cole Bemis） | `assets/icons/lucide/`，许可证全文 `licenses/lucide-LICENSE.txt` |
| Simple Icons 16.40.0 | 技术品牌图标（Python、FastAPI、Pydantic、pytest、GitHub、GitHub Actions、Docker、HTML5、DeepSeek） | https://github.com/simple-icons/simple-icons | CC0-1.0 | `assets/icons/simple-icons/`，`licenses/simple-icons-CC0.md` |
| Inter（可变字体，Latin 子集） | 英文与数字正文字体 | https://github.com/rsms/inter | SIL OFL 1.1 | `assets/fonts/inter-latin-wght-normal.woff2`，`licenses/inter-OFL.txt` |
| JetBrains Mono（可变字体，Latin 子集） | 代码与等宽数字 | https://github.com/JetBrains/JetBrainsMono | SIL OFL 1.1 | `assets/fonts/jetbrains-mono-latin-wght-normal.woff2`，`licenses/jetbrains-mono-OFL.txt` |
| Fontsource 字体打包 | 上述两款字体的 woff2 子集文件取自 `@fontsource-variable/inter`、`@fontsource-variable/jetbrains-mono` 5.3.1 | https://github.com/fontsource/font-files | 打包工具 MIT；字体本身仍为 OFL 1.1 | — |

说明：

- 品牌图标仅用来标注“项目中用到了这项技术”，商标归各自所有者。Simple Icons 的说明见 https://github.com/simple-icons/simple-icons/blob/develop/DISCLAIMER.md 。
- 中文使用系统自带字体（苹方 / 微软雅黑 / Noto Sans CJK），没有打包中文字体。
- 页面布局、配色、流程示意图与 CSV 示意表格为本站自行编写，没有复制任何现成的作品集模板。

## 个人数据来源

“个人数据”区的数字由 `tools/fetch_github_data.py` 在构建时从以下公开接口生成，保存为 `data/github-stats.json`（另有一份 `data/github-stats.js`，便于直接用浏览器打开本地文件）：

- `https://api.github.com/users/2511367897-cpu`：公开仓库数、加入时间
- `https://api.github.com/users/2511367897-cpu/repos`：Star 合计、最近推送时间、原创与 fork 仓库数
- `https://api.github.com/repos/2511367897-cpu/<repo>/languages`：语言占比（按字节，仅统计非 fork 仓库，且不含本站仓库 2511367897-cpu.github.io）
- `https://github.com/users/2511367897-cpu/contributions`：公开贡献日历
