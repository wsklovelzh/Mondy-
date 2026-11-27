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
