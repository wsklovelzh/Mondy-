# Mondy的归言论

这是我研0依赖的成长记录

用 Markdown 记录学习历程，自动生成静态网站并发布到 GitHub Pages。

网站地址：[Mondy的归言论](https://wsklovelzh.github.io/Mondy-/)

外观参考 [Nexmoe](https://github.com/theme-nexmoe/hexo-theme-nexmoe)，保留本项目的 Markdown 静态生成方式。首页原图为 `assets/welt.jpeg`，替换同名文件即可更新；图片同时用于侧栏头像。

## 站点结构

| 页面 | 文件 | 放什么 |
| --- | --- | --- |
| 首页 | `index.html` | 个人介绍，以及三个分区的入口 |
| 学习笔记 | `notes.html` | `kind` 为「笔记」「复盘」的文章，可按类型、主题、关键词筛 |
| 项目记录 | `projects.html` | `kind` 为「项目」的文章，按时间倒序 |
| 个人区域 | `personal.html` | 按地方或主题分区，下面挂照片记录 |
| 关于博客 | `about.html` | 这个站为什么写、写什么、怎么搭的 |

文章页按类型落在 `notes/` 或 `projects/` 下，个人区域的记录在 `personal/` 下，分区页在 `areas/` 下；全部使用相对路径。

首页的个人介绍写在 `site.json` 的 `intro` 数组里，一行一段；右上角那行标签用 `tags`。改完重新构建即可，不用动 Python。

## 直接在 GitHub 更新

1. 打开仓库的 `content/`，点击已有文章，再点击铅笔按钮修改；或使用 **Add file → Create new file** 新建 Markdown。
2. 按下方格式填写文章，点击 **Commit changes**，提交到 `main` 分支。
3. 等待「发布学习网站」运行成功，刷新上面的网站地址即可。

## 本地预览

安装 Python 3.10 或更高版本，然后在项目目录运行。当前电脑已经有需要的 Markdown 库，可以跳过安装命令：

```sh
python -m pip install -r requirements.txt
python build.py
python -m unittest -v
python -m http.server 4173 --bind 127.0.0.1 --directory dist
```

打开 http://127.0.0.1:4173 。修改文章后重新运行 `python build.py`，刷新页面即可。Python 只用于生成静态 HTML，上线后浏览器无需 Python 环境。

## 写一篇记录

在 `content/` 新建 `YYYY-MM-DD-english-slug.md`，例如 `2026-11-28-first-note.md`。文件名决定发布日期和文章链接；不要随意更改已发布文章的文件名。

复制下面的内容，再替换文章信息和正文。顶部 `---` 之间使用 JSON 格式：字符串使用双引号，最后一项后不加逗号。

```markdown
---
{
  "title": "我的第一篇学习笔记",
  "summary": "一句话介绍这次学了什么。",
  "kind": "笔记",
  "tags": ["ROS 2", "学习记录"],
  "example": false
}
---

## 今天学了什么

用自己的话写下理解。

## 实践与问题

记录代码、遇到的问题、解决办法和验证结果。

## 下一步

留下一个可以继续的具体动作。
```

`kind` 可选「笔记」「项目」「复盘」。「项目」进项目记录页，其余进学习笔记页；标签自动出现在主题筛选中。`example: true` 会显示示例标记，正式文章请设为 `false`。删除初始的三篇示例文件即可清除示例内容。

图片放在 `assets/` 中，文章里使用 `![说明](../assets/图片名.png)`。站内图片随仓库保存。

### 写公式

`$...$` 是行内公式，`$$...$$` 是独立成行的公式，例如 `$s_1 = v_x + v_y + (a+b)\omega$`。构建时会先把公式整段保护起来再走 Markdown，所以下标里的下划线不会被当成斜体，浏览时由 KaTeX 排版。

KaTeX 0.16.11 已内置在 `assets/katex/`（含 MIT 许可证），不依赖外部 CDN，离线预览也能显示。只有正文里出现 `$` 的文章页才加载它，其他页面不加脚本。

只添加你信任的 Markdown 内容；文章中的 HTML 会在构建时保留。网站没有在线投稿或登录功能。

## 写一条个人区域记录

「个人区域」分两层：先是「日常」和「荣誉」两组，组里再按地方或由头分区。它和学习笔记、项目记录分开——那边按时间排队，这边先进分区。

1. 在 `content/personal/areas.json` 里加一个分区，键名会成为链接，例如 `qingdao`：

   ```json
   "qingdao": {
     "name": "青岛",
     "group": "daily",
     "caption": "崂山 · 玉兰 · 山门外的风",
     "intro": "分区页顶部的一句话。",
     "cover": "qingdao/laoshan-wish.jpg"
   }
   ```

   `group` 取 `daily`（日常）或 `honors`（荣誉），决定它出现在哪一组；不写默认归到日常。日常这一组在页面上默认折叠，点标题才展开。

2. 把照片放进 `assets/图片目录/`，同时准备一张小图：`名字.jpg` 和 `名字-thumb.jpg`（卡片和列表用小图）。`cover` 写相对 `assets/` 的路径。

   `cover` 可以省略：像「荣誉」这种以证书为主的分区，不设封面就用纯色横幅，免得渐变标题压住证书上的字。
3. 在 `content/personal/` 新建 `YYYY-MM-DD-english-slug.md`：

   ```markdown
   ---
   {
     "title": "把心愿挂在崂山上",
     "summary": "一句话概括这次记录。",
     "area": "qingdao",
     "cover": "qingdao/laoshan-wish.jpg",
     "tags": ["崂山", "玉兰"]
   }
   ---
   ```

   `area` 必须是 `areas.json` 里已有的键。正文里用 `<figure>` 包图片，可以带图注：

   ```html
   <figure>
     <img src="../assets/qingdao/laoshan-wish.jpg" alt="说明" width="1500" height="1125">
     <figcaption>图注。</figcaption>
   </figure>
   ```

构建后会自动生成 `personal.html`（所有分区）、`areas/分区.html`（分区内记录）和 `personal/文章.html`。

## 修改站点信息

编辑 `site.json` 中的站名、作者、简介、GitHub 地址，以及首页 `intro`（一行一段）和 `tags`。界面样式在 `assets/css/style.css`，搜索与筛选在 `assets/js/app.js`。

## 发布到 GitHub

1. 将此项目上传到 GitHub 仓库的 `main` 分支。免费方案使用公开仓库；仓库中的学习内容也会公开。
2. 打开仓库的 **Settings → Pages → Build and deployment → Source**，选择 **GitHub Actions**。
3. 在 **Actions** 页面运行「发布学习网站」，或向 `main` 提交一次修改。
4. 部署成功后，在 **Settings → Pages** 查看网站地址。

此后每次提交 Markdown，网站都会自动重新发布。部署过程由 `.github/workflows/pages.yml` 管理。

所有资源使用相对路径，支持 `用户名.github.io/仓库名/` 形式的网址，也可以迁移到自己的域名。
