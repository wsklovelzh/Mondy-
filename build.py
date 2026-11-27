"""Build the Markdown learning journal: python build.py."""
import json
import re
import shutil
from datetime import date
from html import escape
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"
SITE = json.loads((ROOT / "site.json").read_text(encoding="utf-8"))
KINDS = ("笔记", "项目", "复盘")


def tags_html(post):
    return '<div class="entry-tags">' + ''.join(f'<span># {escape(tag)}</span>' for tag in post["tags"]) + '</div>'


def layout(title, body, prefix="./", active="records", description=None):
    site_title = escape(SITE["title"])
    github = escape(SITE["github"], quote=True)
    author = escape(SITE["author"])
    current_records = 'aria-current="page"' if active == "records" else ""
    current_about = 'aria-current="page"' if active == "about" else ""
    return f'''<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{escape(description or SITE['description'], quote=True)}"><meta name="theme-color" content="#162522"><title>{escape(title)} · {site_title}</title><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="{prefix}assets/css/style.css"><script src="{prefix}assets/js/app.js" defer></script></head>
<body><a class="skip-link" href="#main">跳到正文</a><div class="shell">
<aside class="sidebar"><a class="brand" href="{prefix}index.html" aria-label="{site_title} 首页"><span class="monogram" aria-hidden="true">M<span>.</span></span><span>{site_title}</span></a><p class="sidebar-caption">一个持续生长的学习档案</p><nav aria-label="主导航"><a {current_records} href="{prefix}index.html#records">学习记录<span>Journal</span></a><a {current_about} href="{prefix}about.html">关于这里<span>About</span></a><a href="{github}" target="_blank" rel="noopener noreferrer">GitHub<span>Source</span></a></nav><div class="sidebar-bottom"><p>学一点，做一点，<br>再把它写下来。</p><span>MONDY / LEARNING JOURNAL</span></div></aside>
<div class="page"><header class="topbar"><span>学习 · 实践 · 记录</span><span class="topbar-name">{author} 的个人空间</span></header><main id="main">{body}</main><footer><span>© {date.today().year} {author}</span><span>保持好奇，也留下痕迹。</span></footer></div></div></body></html>'''


def load_posts():
    posts = []
    for path in sorted((ROOT / "content").glob("*.md")):
        source = path.read_text(encoding="utf-8-sig")
        match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", source, re.S)
        if not match:
            raise ValueError(f"{path.name} 缺少 JSON 格式的文章信息，请参照示例。")
        meta = json.loads(match[1])
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md", path.name):
            raise ValueError(f"{path.name} 文件名应为 YYYY-MM-DD-english-slug.md。")
        published = date.fromisoformat(path.name[:10]).isoformat()
        if not meta.get("title") or not meta.get("summary") or meta.get("kind") not in KINDS or not isinstance(meta.get("tags"), list):
            raise ValueError(f"{path.name} 请填写 title、summary、kind（笔记/项目/复盘）和 tags 数组。")
        posts.append(dict(meta, date=published, slug=path.stem, text=match[2], body=markdown.markdown(match[2], extensions=["fenced_code", "tables"]), url=f"notes/{path.stem}.html"))
    return sorted(posts, key=lambda post: (post["date"], post["slug"]), reverse=True)


def row(post):
    kind, title = escape(post["kind"]), escape(post["title"])
    search = escape(' '.join([post["title"], post["summary"], *post["tags"], post["text"]]).lower(), quote=True)
    example = '<span class="example-label">示例文章</span>' if post.get("example") else ''
    return f'''<article class="entry" data-kind="{kind}" data-tags="{escape(json.dumps(post['tags'], ensure_ascii=False), quote=True)}" data-search="{search}"><time datetime="{post['date']}">{post['date'].replace('-', '.')}</time><div class="entry-body"><div class="entry-meta"><span>{kind}</span>{example}</div><h3><a href="./{post['url']}">{title}</a></h3><p>{escape(post['summary'])}</p>{tags_html(post)}</div><a class="read-link" href="./{post['url']}" aria-label="阅读：{title}">阅读</a></article>'''


def build():
    posts = load_posts()
    tags = sorted({tag for post in posts for tag in post["tags"]})
    OUT.mkdir(exist_ok=True)
    if (OUT / "notes").exists():
        shutil.rmtree(OUT / "notes")
    (OUT / "notes").mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)
    tabs = ''.join(f'<button type="button" data-kind-filter="{kind}" aria-pressed="false">{kind}</button>' for kind in KINDS)
    options = ''.join(f'<option>{escape(tag)}</option>' for tag in tags)
    home = f'''<section class="intro"><div><p class="eyebrow">MONDY'S JOURNAL</p><h1>让每一步学习，<br>都有迹可循<span>。</span></h1><p class="intro-description">{escape(SITE['description'])}</p><a class="primary-link" href="#records">翻开学习记录</a></div><div class="journal-art" aria-hidden="true"><div class="art-tab">FIELD NOTES</div><div class="art-title">学而有记</div><div class="art-rule"></div><div class="art-grid"><span>INPUT<br><b>学习</b></span><span>BUILD<br><b>实践</b></span><span>REFLECT<br><b>复盘</b></span></div><div class="art-bottom">THOUGHTS IN PROGRESS<span>M.</span></div></div></section>
<section id="records" class="records" aria-labelledby="records-heading"><div class="section-heading"><div><p class="eyebrow">THE LEARNING LOG</p><h2 id="records-heading">学习记录</h2></div><p id="result-count" role="status" aria-live="polite">共 {len(posts)} 篇记录</p></div><div class="filters"><div class="kind-tabs" role="group" aria-label="按记录类型筛选"><button type="button" data-kind-filter="全部" aria-pressed="true">全部记录</button>{tabs}</div><label class="search"><span>搜索</span><input id="search" type="search" placeholder="标题、标签或正文" aria-label="搜索学习记录"></label></div><div class="tag-filter"><label for="tag-select">学习主题</label><select id="tag-select"><option value="">所有主题</option>{options}</select><button type="button" id="reset-filters" hidden>清除筛选</button></div><div id="entries">{''.join(row(post) for post in posts)}</div><div id="empty-state" class="empty-state" hidden><h3>还没有找到这条记录</h3><p>换个关键词，或清除筛选再看看。</p><button type="button" id="empty-reset">查看全部记录</button></div><noscript><p class="notice">搜索和筛选需要 JavaScript；你仍然可以阅读全部文章。</p></noscript></section>'''
    (OUT / "index.html").write_text(layout("学习记录", home), encoding="utf-8")
    for index, post in enumerate(posts):
        older = posts[index + 1] if index + 1 < len(posts) else None
        newer = posts[index - 1] if index else None
        previous = f'<a href="./{older["slug"]}.html"><span>较早的记录</span>{escape(older["title"])}</a>' if older else '<span></span>'
        following = f'<a href="./{newer["slug"]}.html"><span>较新的记录</span>{escape(newer["title"])}</a>' if newer else ''
        notice = '<p class="notice">这是一篇示例文章，用于展示笔记格式，不代表 Mondy 的实际学习经历。你可以直接修改或删除它。</p>' if post.get("example") else ''
        body = f'''<div class="article-page"><a class="back-link" href="../index.html#records">返回学习记录</a><header class="article-header"><p class="eyebrow">{escape(post['kind'])} / <time datetime="{post['date']}">{post['date'].replace('-', '.')}</time></p><h1>{escape(post['title'])}</h1><p class="article-summary">{escape(post['summary'])}</p>{tags_html(post)}</header>{notice}<article class="prose">{post['body']}</article><nav class="article-nav" aria-label="相邻文章">{previous}{following}</nav></div>'''
        (OUT / post["url"]).write_text(layout(post["title"], body, prefix="../", description=post["summary"]), encoding="utf-8")
    about = f'''<div class="article-page"><p class="eyebrow">ABOUT THIS JOURNAL</p><h1>关于这里</h1><div class="prose"><p class="about-lead">我是 {escape(SITE['author'])}，这里是我的学习记录本。</p><p>{escape(SITE['description'])}</p><h2>留下什么</h2><p>笔记，记录一个概念是如何被理解的；项目，记录想法如何变成能运行的东西；复盘，记录问题是怎样被发现和解决的。</p><h2>如何阅读</h2><p>在学习记录中，按时间浏览文章，也可以用类型、主题或关键词查找感兴趣的内容。每一篇文章都有独立链接，方便收藏和分享。</p><h2>关于内容</h2><p>网站目前的示例文章都带有「示例文章」标记。正式记录会随着学习逐步补充。</p><p><a href="{escape(SITE['github'], quote=True)}" target="_blank" rel="noopener noreferrer">在 GitHub 查看这个学习档案</a></p></div></div>'''
    (OUT / "about.html").write_text(layout("关于这里", about, active="about"), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"已生成 {len(posts)} 篇文章，输出到 dist/。")


if __name__ == "__main__":
    build()
