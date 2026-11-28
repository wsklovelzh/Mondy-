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
PERSONAL_DIR = ROOT / "content" / "personal"
AREAS = json.loads((PERSONAL_DIR / "areas.json").read_text(encoding="utf-8"))
NAME_PATTERN = r"\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md"
MARKDOWN = {"extensions": ["fenced_code", "tables"]}
MATH = re.compile(r"\$\$.+?\$\$|\$[^$\n]+?\$", re.S)

# 三类记录各自一页；复盘当学习笔记的一部分，不单开页面。
SECTIONS = {
    "notes": {
        "title": "学习笔记",
        "eyebrow": "NOTES",
        "kinds": ("笔记", "复盘"),
        "intro": "读书、看课、啃概念时留下的东西。看懂和讲清楚之间还差一次动手，这里存的就是那次动手。",
        "back": "返回学习笔记",
    },
    "projects": {
        "title": "项目记录",
        "eyebrow": "PROJECTS",
        "kinds": ("项目",),
        "intro": "从想法到能跑起来：做了什么、卡在哪里、怎么验证的。重点不是结果好看，是过程能复现。",
        "back": "返回项目记录",
    },
}
KINDS = ("笔记", "项目", "复盘")

# 个人区域下面再分两类：日常（出门、随拍）与荣誉（证书、录取）。
GROUPS = {
    "daily": ("日常", "出门拍的照片、顺手记下的日子，按地方或由头各占一个分区。"),
    "honors": ("荣誉", "证书、录取这类需要单独摆出来看的东西。"),
}

INTRO = SITE.get("intro") or [SITE["description"]]
SITE_TAGS = SITE.get("tags") or "个人站"


def tags_html(tags):
    return '<div class="entry-tags">' + ''.join(f'<span># {escape(tag)}</span>' for tag in tags) + '</div>'


def thumb(cover):
    """Personal covers keep a second, smaller copy next to the full image."""
    return cover[:-4] + "-thumb.jpg" if cover.lower().endswith(".jpg") else cover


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


NAV = (("notes", "notes.html", "学习笔记"),
       ("projects", "projects.html", "项目记录"),
       ("personal", "personal.html", "个人区域"),
       ("about", "about.html", "关于博客"))


def layout(title, body, prefix="./", active="", description=None, math=False):
    site_title = escape(SITE["title"])
    github = escape(SITE["github"], quote=True)
    author = escape(SITE["author"])
    parts = []
    for key, url, label in NAV:
        current = ' aria-current="page"' if active == key else ''
        parts.append(f'<a{current} href="{prefix}{url}">{label}</a>')
    links = ''.join(parts)
    head = math_head(prefix) if math else ''
    return f'''<!doctype html>
<html lang="zh-CN">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="{escape(description or SITE['description'], quote=True)}"><meta name="theme-color" content="#f6f7f9"><title>{escape(title)} · {site_title}</title><link rel="icon" href="{prefix}assets/favicon.svg" type="image/svg+xml">{head}<link rel="stylesheet" href="{prefix}assets/css/style.css"><script src="{prefix}assets/js/app.js" defer></script></head>
<body><a class="skip-link" href="#main">跳到正文</a><div class="shell">
<aside class="sidebar"><a class="brand" href="{prefix}index.html" aria-label="{site_title} 首页"><img class="avatar" src="{prefix}assets/welt.jpeg" alt="" width="104" height="104"><span>{site_title}</span></a><p class="sidebar-caption">学一点，做一点，记下来。</p><nav aria-label="主导航">{links}<a href="{github}" target="_blank" rel="noopener noreferrer">GitHub</a></nav><div class="sidebar-bottom"><p>保持好奇，慢慢生长。</p><span>© {date.today().year} {author}</span><a href="https://github.com/theme-nexmoe/hexo-theme-nexmoe" target="_blank" rel="noopener noreferrer">外观参考 Nexmoe</a></div></aside>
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
        section = "projects" if meta["kind"] == "项目" else "notes"
        posts.append(dict(meta, date=path.name[:10], slug=path.stem, section=section, text=text,
                          body=body, math=math, url=f"{section}/{path.stem}.html"))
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
            routes.append(dict(meta, slug=slug, entries=entries, count=len(entries), latest=entries[0]))
    return routes


def row(post):
    kind, title = escape(post["kind"]), escape(post["title"])
    search = escape(' '.join([post["title"], post["summary"], *post["tags"], post["text"]]).lower(), quote=True)
    example = '<span class="example-label">示例文章</span>' if post.get("example") else ''
    return f'''<article class="entry" data-kind="{kind}" data-tags="{escape(json.dumps(post['tags'], ensure_ascii=False), quote=True)}" data-search="{search}"><div class="entry-meta"><span class="kind-label">{kind}</span><time datetime="{post['date']}">{post['date'].replace('-', '.')}</time>{example}</div><h3><a href="./{post['url']}">{title}</a></h3><p>{escape(post['summary'])}</p><div class="entry-bottom">{tags_html(post["tags"])}<a class="read-link" href="./{post['url']}" aria-label="阅读：{title}">阅读全文</a></div></article>'''


def project_row(post):
    title = escape(post["title"])
    return f'''<article class="project-row"><div class="entry-meta"><time datetime="{post['date']}">{post['date'].replace('-', '.')}</time>{tags_html(post["tags"])}</div><h2><a href="./{post['url']}">{title}</a></h2><p>{escape(post['summary'])}</p><a class="read-link" href="./{post['url']}" aria-label="阅读：{title}">阅读全文</a></article>'''


def area_card(area, prefix="./", show_title=True):
    cover = area["latest"].get("cover") or area.get("cover")
    image = f'<img src="{prefix}assets/{escape(thumb(cover))}" alt="{escape(area["name"])}" width="760" height="570" loading="lazy">' if cover else ''
    title = f'<h2>{escape(area["name"])}</h2>' if show_title else ''
    return f'''<a class="area-card" href="{prefix}areas/{area['slug']}.html">{image}<div class="area-body">{title}<p>{escape(area['caption'])}</p><span class="area-foot"><span class="area-count">{area['count']} 篇记录 · 最近 {area['latest']['date'].replace('-', '.')}</span><span class="read-link">进入 →</span></span></div></a>'''


def area_entry(post):
    return f'''<article class="area-entry"><a class="entry-thumb" href="../{post['url']}"><img src="../assets/{escape(thumb(post['cover']))}" alt="{escape(post['title'])}" width="760" height="570" loading="lazy"></a><div class="entry-body"><div class="entry-meta"><time datetime="{post['date']}">{post['date'].replace('-', '.')}</time>{tags_html(post["tags"])}</div><h2><a href="../{post['url']}">{escape(post['title'])}</a></h2><p>{escape(post['summary'])}</p><a class="read-link" href="../{post['url']}">阅读全文</a></div></article>'''


def section_card(title, intro, count, latest, href, unit="篇"):
    return f'''<a class="section-card" href="{href}"><span class="section-count">{count}<small>{unit}</small></span><h2>{title}</h2><p>{escape(intro)}</p><span class="section-latest">最近：{escape(latest)}</span></a>'''


def build():
    posts = load_posts()
    personal = load_personal()
    areas = area_routes(personal)
    by_section = {key: [post for post in posts if post["section"] == key] for key in SECTIONS}

    OUT.mkdir(exist_ok=True)
    for folder in ("notes", "projects", "personal", "areas"):
        if (OUT / folder).exists():
            shutil.rmtree(OUT / folder)
        (OUT / folder).mkdir()
    shutil.copytree(ROOT / "assets", OUT / "assets", dirs_exist_ok=True)

    newest = {key: (by_section[key][0]["title"] if by_section[key] else "还没有记录") for key in SECTIONS}
    cards = (section_card("学习笔记", SECTIONS["notes"]["intro"], len(by_section["notes"]), newest["notes"], "./notes.html")
             + section_card("项目记录", SECTIONS["projects"]["intro"], len(by_section["projects"]), newest["projects"], "./projects.html")
             + section_card("个人区域", "出过的门、拿到的认可、想留住的光景。一个地方或一件事一个分区。", len(areas),
                            areas[0]["name"] if areas else "还没有记录", "./personal.html", unit="个分区"))
    home = f'''<section class="intro" aria-labelledby="site-heading"><div class="home-cover"><img src="./assets/welt.jpeg" alt="浅色长发少女撑着伞，身旁是随风飘散的粉色花瓣" width="1920" height="982" fetchpriority="high"><div class="cover-caption"><h1 id="site-heading">{escape(SITE['title'])}</h1><p>把走过的路，写成自己的故事。</p></div></div></section>
<section class="bio" aria-labelledby="bio-heading"><div class="section-heading"><h2 id="bio-heading">关于我</h2><p>{escape(SITE_TAGS)}</p></div><div class="bio-text">{''.join(f'<p>{escape(par)}</p>' for par in INTRO)}<p class="bio-links"><a href="{escape(SITE['github'], quote=True)}" target="_blank" rel="noopener noreferrer">GitHub</a></p></div></section>
<section class="sections" aria-labelledby="sections-heading"><div class="section-heading"><h2 id="sections-heading">站里的三个部分</h2><p>按内容分开，不混在一起</p></div><div class="section-grid">{cards}</div></section>'''
    (OUT / "index.html").write_text(layout("首页", home, description=INTRO[0]), encoding="utf-8")

    # 学习笔记：保留类型、主题、关键词筛选
    note_posts = by_section["notes"]
    kinds = [kind for kind in SECTIONS["notes"]["kinds"] if any(post["kind"] == kind for post in note_posts)]
    tags = sorted({tag for post in note_posts for tag in post["tags"]})
    tabs = ''.join(f'<button type="button" data-kind-filter="{kind}" aria-pressed="false">{kind}</button>' for kind in kinds)
    options = ''.join(f'<option>{escape(tag)}</option>' for tag in tags)
    notes_page = f'''<section class="page-hero" aria-labelledby="notes-heading"><p class="eyebrow">{SECTIONS['notes']['eyebrow']}</p><h1 id="notes-heading">学习笔记</h1><p class="lede">{SECTIONS['notes']['intro']}</p></section>
<section class="records" aria-labelledby="records-heading"><div class="section-heading"><h2 id="records-heading">全部笔记</h2><p id="result-count" role="status" aria-live="polite">共 {len(note_posts)} 篇记录</p></div><div class="filters"><div class="kind-tabs" role="group" aria-label="按记录类型筛选"><button type="button" data-kind-filter="全部" aria-pressed="true">全部</button>{tabs}</div><label class="search"><span>搜索</span><input id="search" type="search" placeholder="标题、标签或正文" aria-label="搜索学习笔记"></label></div><div class="tag-filter"><label for="tag-select">学习主题</label><select id="tag-select"><option value="">所有主题</option>{options}</select><button type="button" id="reset-filters" hidden>清除筛选</button></div><div id="entries">{''.join(row(post) for post in note_posts)}</div><div id="empty-state" class="empty-state" hidden><h3>还没有找到这条记录</h3><p>换个关键词，或清除筛选再看看。</p><button type="button" id="empty-reset">查看全部记录</button></div><noscript><p class="notice">搜索和筛选需要 JavaScript；你仍然可以阅读全部文章。</p></noscript></section>'''
    (OUT / "notes.html").write_text(layout("学习笔记", notes_page, active="notes", description=SECTIONS["notes"]["intro"]), encoding="utf-8")

    project_posts = by_section["projects"]
    rows = ''.join(project_row(post) for post in project_posts) or '<p class="empty-state">还没有项目记录。</p>'
    projects_page = f'''<section class="page-hero" aria-labelledby="projects-heading"><p class="eyebrow">{SECTIONS['projects']['eyebrow']}</p><h1 id="projects-heading">项目记录</h1><p class="lede">{SECTIONS['projects']['intro']}</p></section>
<section class="projects" aria-labelledby="project-list-heading"><div class="section-heading"><h2 id="project-list-heading">全部项目</h2><p>共 {len(project_posts)} 篇</p></div><div class="project-list">{rows}</div></section>'''
    (OUT / "projects.html").write_text(layout("项目记录", projects_page, active="projects", description=SECTIONS["projects"]["intro"]), encoding="utf-8")

    # 文章页：同分区内前后翻页
    for key, meta in SECTIONS.items():
        group = by_section[key]
        for index, post in enumerate(group):
            older = group[index + 1] if index + 1 < len(group) else None
            newer = group[index - 1] if index else None
            previous = f'<a href="./{older["slug"]}.html"><span>较早</span>{escape(older["title"])}</a>' if older else '<span></span>'
            following = f'<a href="./{newer["slug"]}.html"><span>较新</span>{escape(newer["title"])}</a>' if newer else ''
            notice = '<p class="notice">这是一篇示例文章，用于展示格式，不代表 Mondy 的实际经历。你可以直接修改或删除它。</p>' if post.get("example") else ''
            body = f'''<div class="article-page"><a class="back-link" href="../{key}.html">{meta['back']}</a><header class="article-header"><p class="eyebrow">{escape(post['kind'])} / <time datetime="{post['date']}">{post['date'].replace('-', '.')}</time></p><h1>{escape(post['title'])}</h1><p class="article-summary">{escape(post['summary'])}</p>{tags_html(post["tags"])}</header>{notice}<article class="prose">{post['body']}</article><nav class="article-nav" aria-label="相邻文章">{previous}{following}</nav></div>'''
            (OUT / post["url"]).write_text(layout(post["title"], body, prefix="../", active=key, description=post["summary"], math=post["math"]), encoding="utf-8")

    # 个人区域
    for item in areas:
        entries = ''.join(area_entry(post) for post in item["entries"] if post["area_slug"] == item["slug"])
        if item.get("cover"):
            banner = f'<div class="area-banner"><img src="../assets/{escape(item["cover"])}" alt="{escape(item["name"])}" width="1500" height="1125" fetchpriority="high"><div class="cover-caption"><h1>{escape(item["name"])}</h1><p>{escape(item["caption"])}</p></div></div>'
        else:
            banner = f'<div class="area-banner plain"><div class="cover-caption"><h1>{escape(item["name"])}</h1><p>{escape(item["caption"])}</p></div></div>'
        body = f'''<div class="article-page"><a class="back-link" href="../personal.html">返回个人区域</a>{banner}<p class="lede">{escape(item['intro'])}</p><div class="area-entries">{entries}</div></div>'''
        (OUT / "areas" / f"{item['slug']}.html").write_text(layout(item["name"], body, prefix="../", active="personal", description=item["intro"]), encoding="utf-8")

    for post in personal:
        body = f'''<div class="article-page"><a class="back-link" href="../areas/{post['area_slug']}.html">返回{escape(post['area']['name'])}</a><header class="article-header"><p class="eyebrow">{escape(post['area']['name'])} / <time datetime="{post['date']}">{post['date'].replace('-', '.')}</time></p><h1>{escape(post['title'])}</h1><p class="article-summary">{escape(post['summary'])}</p>{tags_html(post["tags"])}</header><article class="prose">{post['body']}</article><nav class="article-nav" aria-label="返回分区"><a href="../areas/{post['area_slug']}.html"><span>分区</span>{escape(post['area']['name'])}</a><a href="../personal.html"><span>索引</span>个人区域</a></nav></div>'''
        (OUT / post["url"]).write_text(layout(post["title"], body, prefix="../", active="personal", description=post["summary"], math=post["math"]), encoding="utf-8")

    blocks = []
    for key, (title, note) in GROUPS.items():
        items = [area for area in areas if area.get("group", "daily") == key]
        if not items:
            continue
        show_title = not (len(items) == 1 and items[0]["name"] == title)
        cards = ''.join(area_card(area, show_title=show_title) for area in items)
        # 日常默认折叠，点开才展开；荣誉直接摊在页面上。
        if key == "daily":
            blocks.append(f'''<details class="area-group folded" id="group-{key}"><summary><h2>{title}</h2><span class="group-meta">{len(items)} 个分区 · 展开</span></summary><p class="group-note">{escape(note)}</p><div class="area-grid">{cards}</div></details>''')
        else:
            blocks.append(f'''<section class="area-group" aria-labelledby="group-{key}"><div class="section-heading"><h2 id="group-{key}">{title}</h2><p>{len(items)} 个分区</p></div><p class="group-note">{escape(note)}</p><div class="area-grid">{cards}</div></section>''')
    personal_page = f'''<section class="page-hero" aria-labelledby="personal-heading"><p class="eyebrow">PERSONAL</p><h1 id="personal-heading">个人区域</h1><p class="lede">学习之外的日子也留在这里。日常的出门与随拍收在下面，需要单独摆出来的证书、录取直接摊开。</p></section>{''.join(blocks) or '<p class="empty-state">还没有记录。</p>'}'''
    (OUT / "personal.html").write_text(layout("个人区域", personal_page, active="personal"), encoding="utf-8")

    about = f'''<section class="page-hero" aria-labelledby="about-heading"><p class="eyebrow">ABOUT THE BLOG</p><h1 id="about-heading">关于博客</h1><p class="lede">这里是 {escape(SITE['author'])} 的个人站，也是我给自己留的账本。</p></section>
<div class="prose about-body"><h2>为什么写</h2><p>看懂了和写清楚不是一回事。写的过程会逼我把含糊的地方补上：一个公式的符号从哪来，一段代码为什么这样写，一次失败到底错在哪。写不出来的地方，通常就是还没真懂的地方。</p><h2>写什么</h2><p><strong>学习笔记</strong>：理论、课程、书里看来的东西，用自己的话重写一遍，配上我能复现的推导和例子。</p><p><strong>项目记录</strong>：从想法到能跑起来的过程，包括卡住的地方和验证方法。做成了什么只是结果，怎么做到的才是可以带走的东西。</p><p><strong>个人区域</strong>：出过的门、拿到的认可、想留住的光景。按地方或主题分区，和学习内容分开，互不干扰。</p><h2>怎么做</h2><p>整站是纯静态页面：文章写在 <code>content/</code> 的 Markdown 里，用 Python 生成 HTML，托管在 GitHub Pages。公式用内置的 KaTeX 排版，不连外部 CDN；没有后端、没有留言板、没有访问统计。</p><h2>内容边界</h2><p>只写自己验证过的东西。示例文章会带「示例文章」标记，删除即可；写错的地方会直接改在原文里，不留错误的旧版本。</p><h2>联系</h2><p><a href="{escape(SITE['github'], quote=True)}" target="_blank" rel="noopener noreferrer">GitHub</a></p></div>'''
    (OUT / "about.html").write_text(layout("关于博客", about, active="about"), encoding="utf-8")

    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"已生成 {len(note_posts)} 篇学习笔记、{len(project_posts)} 篇项目记录、{len(personal)} 篇个人记录、{len(areas)} 个分区，输出到 dist/。")


if __name__ == "__main__":
    build()
