# 验证记录

日期：2026-11-27

## 自动检查

`python -m unittest -v`：3 项通过，0 项失败。

- 所有生成页面的本地链接和资源存在，且使用相对路径以支持 GitHub 项目站点。
- 每篇 Markdown 生成可阅读的独立文章页。
- Markdown 代码块和表格正常生成，示例声明存在。

`node --check assets/js/app.js`：通过。

本地 HTTP 服务：首页响应 200。

## 浏览器操作

使用实际浏览器逐步操作，全部通过：

1. 点击「项目」，仅显示项目记录。
2. 输入仅出现在正文中的「最终确认」，能搜索到对应文章。
3. 输入无匹配关键词，显示空结果提示。
4. 点击「查看全部记录」，恢复三篇记录并清除条件。
5. 选择 Markdown 主题，仅显示对应文章。
6. 打开文章，代码块、表格与示例说明正常显示。
7. 手机宽度检查：没有页面横向溢出，导航和关于页面可用。
8. 读取控制台：警告和错误 0 条。

截图在本地 `screenshots/`，不会提交到 GitHub。

## 上线验证

- 仓库：https://github.com/wsklovelzh/Mondy-
- 网站：https://wsklovelzh.github.io/Mondy-/
- Actions：https://github.com/wsklovelzh/Mondy-/actions/runs/45996232388 ，第 2 次运行构建与部署全部成功。
- 第一次运行时 Pages 尚未启用；在 Settings → Pages 将 Source 设为 GitHub Actions 后，重跑成功。
- 线上实际验证：首页和样式正常，正文搜索、清除筛选、文章阅读及返回首页通过，控制台警告和错误 0 条。
- 上线截图：本地 screenshots/live.jpg。

## Nexmoe 外观改版检查

- `python -X utf8 -m unittest -v`：3 项通过，0 项失败；JavaScript 语法检查通过。
- 首页 welt.jpeg 与用户原图 SHA256 一致，原始尺寸 1920×982；桌面与手机均按原始比例展示。
- 桌面检查：1366px 视口，正文与侧栏正常；手机检查：339px 内容宽度，无横向溢出。
- 类型筛选、全文搜索、空结果、清除条件、主题筛选通过；键盘打开文章、关于页和返回首页通过。
- 文章的代码、表格、示例标记正常；控制台警告与错误 0。
- 去除原先装饰图和重复英文眉标；四档字号、单层内容卡片、粉色导航，主题来自用户选择。
- 本地截图：screenshots/nexmoe-desktop.jpg、nexmoe-mobile.jpg、nexmoe-article.jpg。

## 个人区域（青岛）验证

日期：2026-11-27

- `python -X utf8 -m unittest -v`：4 项通过，0 项失败，新增的分区页检查覆盖 `personal.html`、`areas/qingdao.html` 和文章页。
- 链接检查扫描全部生成页面：个人区域三个层级（索引 → 分区 → 文章）的相对路径都在 `dist/` 内可解析，没有根路径链接。
- 桌面 1440px：个人区域索引、青岛分区页、文章页排版正常，三张照片按 4:3 原始比例显示，图注在图片下方。
- 手机 390px（iframe 真实视口）：导航变成 2×2，卡片和文章列表竖排，无横向溢出。（Chrome headless 的 `--window-size` 有最小宽度限制，直接截 390px 会被裁切，所以用 390px iframe 复核。）
- 照片资源：原图 1706×1280 另有 887KB、991KB 两张大图，压缩后 1500px 长边为 117–415KB，列表使用 `-thumb` 小图。

## 项目记录（麦克纳姆轮运动学）验证

日期：2026-11-27

- 原文来自 `C:\Users\wangs\Desktop\麦克纳姆轮底盘运动学推导.docx`：98 个 Word 公式、4 张表、1 张安装图。用 pandoc 转 Markdown 取公式，再按站点要求重排表格、代码块和小标题。
- 修正了转换时坏掉的三处：`\sqrt{}2` → `\sqrt{2}`；RPM 换算被吞成 `n_i = 60 s_i/(2πR)`，改回 `n = 60 s_i/(2πR)`；散落的 `/\* \*/` 转义还原成 C 代码块。
- KaTeX 内置在 `assets/katex/`（约 570KB：css 21KB、katex 275KB、auto-render 3.5KB、20 个 woff2 字体 260KB），去掉了 woff/ttf 回退。断网渲染截图确认公式、表格、代码块都正常。
- `python -X utf8 -m unittest -v`：6 项通过，0 项失败；新增两项检查：公式页保留原始 LaTeX 且引入本地 KaTeX，无公式页面不出现 katex 字样。
- 桌面 1440px 截图逐段核对：行内公式与正文基线齐平，独立公式居中且可横向滚动，安装图与图注正常。


