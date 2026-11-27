"""Build the Markdown journal: python build.py."""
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
PERSONAL_DIR = ROOT / "content" / "personal"
AREAS = json.loads((PERSONAL_DIR / "areas.json").read_text(encoding="utf-8"))
NAME_PATTERN = r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md"
MARKDOWN = {"extensions": ["fenced_code", "tables"]}
MATH = re.compile(r"\$\$.+?\$\$|\$[^$\n]+?\$", re.S)


def tags_html(tags):
    return '<div class="entry-tags">' + ''.join(f'<span># {escape(tag)}</span>' for tag in tags) + '</div>'


def render_body(text):
    """Keep $...$ spans away from Markdown emphasis, then put them back untouched."""
    store = []

    def keep(match):
        store.append(match.group(0))
        return f"@@MATH{len(store) - 1}@@"

    html = markdown.markdown(MATH.sub(keep, text), **MARKDOWN)
    for index, raw in enumerate(store):
        html = html.replace(f"@@MATH{index}@@", escape(raw, quote=False))
    return html, bool(store)


def math_head(prefix):
    return (f'<link rel="stylesheet" href="{prefix}assets/katex/katex.min.css">'
            f'<script defer src="{prefix}assets/katex/katex.min.js"></script>'
            f'<script defer src="{prefix}assets/katex/auto-render.min.js"></script>'
            f'<script defer src="{prefix}assets/js/math.js"></script>')


def thumb(cover):
    """Personal covers keep a second, smaller copy next to the full image."""
    return cover[:-4] + "-thumb.jpg" if cover.lower().endswith(".jpg") else cover


def layout(title, body, prefix="./", active="records", description=None, math=False):
    site_title = escape(SITE["title"])
    github = escape(SITE["github"], quote=True)
    author = escape(SITE["author"])
    current = {name: 'aria-current="page"' if active == name else "" for name in ("records", "personal", "about")}
    head = math_head(prefix) if math else ''
    return f'''<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{escape(description or SITE['description'], quote=True)}"><meta name="theme-color" content="#f6f7f9"><title>{escape(title)} · {site_title}</title><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">{head}<link rel="stylesheet" href="{prefix}assets/css/style.css"><script src="{prefix}assets/js/app.js" defer></script></head>
<body><a class="skip-link" href="#main">跳到正文</a><div class="shell">
<aside class="sidebar"><a class="brand" href="{prefix}index.html" aria-label="{site_title} 首页"><img class="avatar" src="{prefix}assets/welt.jpeg" alt="" width="104" height="104"><span>{site_title}</span></a><p class="sidebar-caption">学一点，做一点，记下来。</p><nav aria-label="主导航"><a {current["records"]} href="{prefix}index.html#records">学习记录</a><a {current["personal"]} href="{prefix}personal.html">个人区域</a><a {current["about"]} href="{prefix}about.html">关于这里</a><a href="{github}" target="_blank" rel="noopener noreferrer">GitHub</a></nav><div class="sidebar-bottom"><p>保持好奇，慢慢生长。</p><span>© {date.today().year} {author}</span><a href="https://github.com/theme-nexmoe/hexo-theme-nexmoe" target="_blank" rel="noopener noreferrer">外观参考 Nexmoe</a></div></aside>
<div class="page"><main id="main">{body}</main><footer><span>{site_title}</span><span>学习 · 实践 · 记录</span></footer></div></div></body></html>'''


def read_source(path):
    source = path.read_text(encoding="utf-8-sig")
    match = re.fullmatch(r"---\n(.*?)\n---\n(.*)", source, re.S)
    if not match:
        raise ValueError(f"{path.name} 缺少 JSON 格式的文章信息，请参照示例。")
    return json.loads(match[1]), match[2]


def load_posts():
    posts = []
    for path in sorted((ROOT / "content").glob("*.md")):
        meta, text = read_source(path)
        if not re.fullmatch(NAME_PATTERN, path.name):
            raise ValueError(f"{path.name} 文件名应为 YYYY-MM-DD-english-slug.md。")
        if not meta.get("title") or not meta.get("summary") or meta.get("kind") not in KINDS or not isinstance(meta.get("tags"), list):
            raise ValueError(f"{path.name} 请填写 title、summary、kind（笔记/项目/复盘）和 tags 数组。")
        body, math = render_body(text)
        posts.append(dict(meta, date=path.name[:10], slug=path.stem, text=text,
                          body=body, math=math, url=f"notes/{path.stem}.html"))
    return sorted(posts, key=lambda post: (post["date"], post["slug"]), reverse=True)


def load_personal():
    posts = []
    for path in sorted(PERSONAL_DIR.glob("*.md")):
        meta, text = read_source(path)
        if not re.fullmatch(NAME_PATTERN, path.name):
            raise ValueError(f"{path.name} 文件名应为 YYYY-MM-DD-english-slug.md。")
        if (not meta.get("title") or not meta.get("summary") or meta.get("area") not in AREAS
                or not meta.get("cover") or not isinstance(meta.get("tags"), list)):
            raise ValueError(f"{path.name} 请填写 title、summary、area（见 areas.json）、cover 和 tags 数组。")
        body, math = render_body(text)
        posts.append(dict(meta, date=path.name[:10], slug=path.stem, area=AREAS[meta["area"]],
                          area_slug=meta["area"], body=body, math=math,
                          url=f"personal/{path.stem}.html"))
    return sorted(posts, key=lambda post: (post["date"], post["slug"]), reverse=True)


def area_routes(posts):
    routes = []
    for slug, meta in AREAS.items():
        entries = [post for post in posts if post["area_slug"] == slug]
        if entries:
            routes.append(dict(meta, slug=slug, entries=entries, count=len(entries)))
    return routes


def row(post):
    kind, title = escape(post["kind"]), escape(post["title"])
    search = escape(' '.join([post["title"], post["summary"], *post["tags"], post["text"]]).lower(), quote=True)
    example = '<span class="example-label">示例文章</span>' if post.get("example") else ''
    return f'''<article class="entry" data-kind="{kind}" data-tags="{escape(json.dumps(post['tags'], ensure_ascii=False), quote=True)}" data-search="{search}"><div class="entry-meta"><span class="kind-label">{kind}</span><time datetime="{post['date']}">{post['date'].replace('-', '.')}</time>{example}</div><h3><a href="./{post['url']}">{title}</a></h3><p>{escape(post['summary'])}</p><div class="entry-bottom">{tags_html(post["tags"])}<a class="read-link" href="./{post['url']}" aria-label="阅读：{title}">阅读全文</a></div></article>'''


def area_card(area, prefix="./"):
    return f'''<a class="area-card" href="{prefix}areas/{area['slug']}.html"><img src="{prefix}assets/{escape(thumb(area['cover']))}" alt="{escape(area['name'])}" width="760" height="570" loading="lazy"><div class="area-body"><h2>{escape(area['name'])}</h2><p>{escape(area['intro'])}</p><span class="area-count">{area['count']} 篇记录 · {escape(area['caption'])}</span></div></a>'''


def area_entry(post):
    return f'''<article class="area-entry"><a class="entry-thumb" href="../{post['url']}"><img src="../assets/{escape(thumb(post['cover']))}" alt="{escape(post['title'])}" width="760" height="570" loading="lazy"></a><div class="entry-body"><div class="entry-meta"><time datetime="{post['date']}">{post['date'].replace('-', '.')}</time>{tags_html(post["tags"])}</div><h2><a href="../{post['url']}">{escape(post['title'])}</a></h2><p>{escape(post['summary'])}</p><a class="read-link" href="../{post['url']}">阅读全文</a></div></article>'''


def build():
    posts = load_posts()
    personal = load_personal()
    areas = area_routes(personal)
    tags = sorted({tag for post in posts for tag in post["tags"]})
    OUT.mkdir(exist_ok=True)
    for folder in ("notes", "personal", "areas"):
        if (OUT / folder).exists():
            shutil.rmtree(OUT / folder)
        (OUT / folder).mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)

    tabs = ''.join(f'<button type="button" data-kind-filter="{kind}" aria-pressed="false">{kind}</button>' for kind in KINDS)
    options = ''.join(f'<option>{escape(tag)}</option>' for tag in tags)
    teaser = ''
    if areas:
        first = areas[0]
        teaser = f'''<section id="personal" class="personal-teaser" aria-labelledby="personal-heading"><a class="teaser-card" href="./personal.html"><img src="./assets/{escape(thumb(first['cover']))}" alt="{escape(first['name'])}" width="760" height="570" loading="lazy"><div class="teaser-body"><p class="eyebrow">个人区域 · {len(areas)} 个地方</p><h2 id="personal-heading">{escape(first['name'])}</h2><p>{escape(first['intro'])}</p><span class="read-link">进入个人区域</span></div></a></section>'''
    home = f'''<section class="intro" aria-labelledby="site-heading"><div class="home-cover"><img src="./assets/welt.jpeg" alt="浅色长发少女撑着伞，身旁是随风飘散的粉色花瓣" width="1920" height="982" fetchpriority="high"><div class="cover-caption"><h1 id="site-heading">{escape(SITE['title'])}</h1><p>把走过的路，写成自己的故事。</p></div></div><p class="intro-description">{escape(SITE['description'])}</p></section>
<section id="records" class="records" aria-labelledby="records-heading"><div class="section-heading"><h2 id="records-heading">学习记录</h2><p id="result-count" role="status" aria-live="polite">共 {len(posts)} 篇记录</p></div><div class="filters"><div class="kind-tabs" role="group" aria-label="按记录类型筛选"><button type="button" data-kind-filter="全部" aria-pressed="true">全部记录</button>{tabs}</div><label class="search"><span>搜索</span><input id="search" type="search" placeholder="标题、标签或正文" aria-label="搜索学习记录"></label></div><div class="tag-filter"><label for="tag-select">学习主题</label><select id="tag-select"><option value="">所有主题</option>{options}</select><button type="button" id="reset-filters" hidden>清除筛选</button></div><div id="entries">{''.join(row(post) for post in posts)}</div><div id="empty-state" class="empty-state" hidden><h3>还没有找到这条记录</h3><p>换个关键词，或清除筛选再看看。</p><button type="button" id="empty-reset">查看全部记录</button></div><noscript><p class="notice">搜索和筛选需要 JavaScript；你仍然可以阅读全部文章。</p></noscript></section>
{teaser}'''
    (OUT / "index.html").write_text(layout("学习记录", home), encoding="utf-8")

    for index, post in enumerate(posts):
        older = posts[index + 1] if index + 1 < len(posts) else None
        newer = posts[index - 1] if index else None
        previous = f'<a href="./{older["slug"]}.html"><span>较早的记录</span>{escape(older["title"])}</a>' if older else '<span></span>'
        following = f'<a href="./{newer["slug"]}.html"><span>较新的记录</span>{escape(newer["title"])}</a>' if newer else ''
        notice = '<p class="notice">这是一篇示例文章，用于展示笔记格式，不代表 Mondy 的实际学习经历。你可以直接修改或删除它。</p>' if post.get("example") else ''
        body = f'''<div class="article-page"><a class="back-link" href="../index.html#records">返回学习记录</a><header class="article-header"><p class="eyebrow">{escape(post['kind'])} / <time datetime="{post['date']}">{post['date'].replace('-', '.')}</time></p><h1>{escape(post['title'])}</h1><p class="article-summary">{escape(post['summary'])}</p>{tags_html(post["tags"])}</header>{notice}<article class="prose">{post['body']}</article><nav class="article-nav" aria-label="相邻文章">{previous}{following}</nav></div>'''
        (OUT / post["url"]).write_text(layout(post["title"], body, prefix="../", description=post["summary"], math=post["math"]), encoding="utf-8")

    for item in areas:
        entries = ''.join(area_entry(post) for post in item["entries"] if post["area_slug"] == item["slug"])
        body = f'''<div class="article-page"><a class="back-link" href="../personal.html">返回个人区域</a><div class="area-banner"><img src="../assets/{escape(item['cover'])}" alt="{escape(item['name'])}" width="1500" height="1125" fetchpriority="high"><div class="cover-caption"><h1>{escape(item['name'])}</h1><p>{escape(item['caption'])}</p></div></div><p class="lede">{escape(item['intro'])}</p><div class="area-entries">{entries}</div></div>'''
        (OUT / "areas" / f"{item['slug']}.html").write_text(layout(item["name"], body, prefix="../", active="personal", description=item["intro"]), encoding="utf-8")

    for post in personal:
        body = f'''<div class="article-page"><a class="back-link" href="../areas/{post['area_slug']}.html">返回{escape(post['area']['name'])}</a><header class="article-header"><p class="eyebrow">{escape(post['area']['name'])} / <time datetime="{post['date']}">{post['date'].replace('-', '.')}</time></p><h1>{escape(post['title'])}</h1><p class="article-summary">{escape(post['summary'])}</p>{tags_html(post["tags"])}</header><article class="prose">{post['body']}</article><nav class="article-nav" aria-label="返回分区"><a href="../areas/{post['area_slug']}.html"><span>分区</span>{escape(post['area']['name'])}</a><a href="../personal.html"><span>索引</span>个人区域</a></nav></div>'''
        (OUT / post["url"]).write_text(layout(post["title"], body, prefix="../", active="personal", description=post["summary"], math=post["math"]), encoding="utf-8")

    cards = ''.join(area_card(area, prefix="./") for area in areas) or '<p class="empty-state">还没有记录，先从一座城市开始。</p>'
    personal_page = f'''<section class="page-hero" aria-labelledby="personal-heading"><p class="eyebrow">PERSONAL ARCHIVE</p><h1 id="personal-heading">个人区域</h1><p class="lede">学习之外的日子也留在这里。一个地方一个分区，放照片、放当时写下的字，不急着讲出什么道理。</p></section><div class="area-grid">{cards}</div>'''
    (OUT / "personal.html").write_text(layout("个人区域", personal_page, active="personal"), encoding="utf-8")

    about = f'''<div class="article-page"><p class="eyebrow">ABOUT THIS JOURNAL</p><h1>关于这里</h1><div class="prose"><p class="about-lead">我是 {escape(SITE['author'])}，这里是我的学习记录本。</p><p>{escape(SITE['description'])}</p><h2>留下什么</h2><p>笔记，记录一个概念是如何被理解的；项目，记录想法如何变成能运行的东西；复盘，记录问题是怎样被发现和解决的。</p><p>学习记录之外还有个人区域：按地方分区，放旅行和日常里拍到的照片，以及当时写下的几行字。</p><h2>如何阅读</h2><p>在学习记录中，按时间浏览文章，也可以用类型、主题或关键词查找感兴趣的内容。每一篇文章都有独立链接，方便收藏和分享。</p><h2>关于内容</h2><p>网站目前的示例文章都带有「示例文章」标记。正式记录会随着学习逐步补充。</p><p><a href="{escape(SITE['github'], quote=True)}" target="_blank" rel="noopener noreferrer">在 GitHub 查看这个学习档案</a></p></div></div>'''
    (OUT / "about.html").write_text(layout("关于这里", about, active="about"), encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"已生成 {len(posts)} 篇学习记录、{len(personal)} 篇个人记录、{len(areas)} 个分区，输出到 dist/。")


if __name__ == "__main__":
    build()
