"""Check rendered public pages, Markdown output, and portable internal links."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from build import OUT, ROOT, build


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []

    def handle_starttag(self, tag, attrs):
        self.targets.extend(value for key, value in attrs if key in ("href", "src") and value)


def section_of_source(path):
    source = path.read_text(encoding="utf-8-sig")
    meta = json.loads(re.fullmatch(r"---\n(.*?)\n---\n(.*)", source, re.S).group(1))
    return "projects" if meta.get("kind") == "项目" else "notes"


class WebsiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        build()

    def test_all_local_links_resolve_under_project_subpath(self):
        for page in OUT.rglob("*.html"):
            links = Links()
            links.feed(page.read_text(encoding="utf-8"))
            for target in links.targets:
                parts = urlsplit(target)
                if parts.scheme or parts.netloc or not parts.path:
                    continue
                with self.subTest(page=page.name, target=target):
                    self.assertFalse(parts.path.startswith('/'), "项目站点不能使用根路径链接")
                    resolved = (page.parent / unquote(parts.path)).resolve()
                    self.assertTrue(resolved.is_relative_to(OUT.resolve()))
                    self.assertTrue(resolved.exists(), f"链接目标不存在：{target}")

    def test_home_is_a_personal_intro_with_three_sections(self):
        page = (OUT / "index.html").read_text(encoding="utf-8")
        self.assertIn('关于我', page)
        self.assertIn('研 0', page)
        for name in ("notes.html", "projects.html", "personal.html"):
            self.assertIn(name, page)
        self.assertNotIn('class="entry"', page, "首页应该只放个人介绍和入口，不再堆文章列表")

    def test_each_section_has_its_own_page(self):
        notes = (OUT / "notes.html").read_text(encoding="utf-8")
        projects = (OUT / "projects.html").read_text(encoding="utf-8")
        self.assertIn('学习笔记', notes)
        self.assertIn('2026-11-27-start-here.html', notes)
        self.assertIn('项目记录', projects)
        self.assertIn('2026-11-27-mecanum-kinematics.html', projects)
        self.assertNotIn('mecanum-kinematics', notes, "项目不应该出现在学习笔记页")
        self.assertNotIn('start-here', projects, "笔记不应该出现在项目记录页")

    def test_navigation_and_about_page(self):
        page = (OUT / "about.html").read_text(encoding="utf-8")
        self.assertIn('关于博客', page)
        for name in ("notes.html", "projects.html", "personal.html", "about.html"):
            self.assertIn(f'href="./{name}"', page)

    def test_markdown_renders_code_and_tables(self):
        page = (OUT / "notes/2026-11-27-start-here.html").read_text(encoding="utf-8")
        self.assertIn('<code class="language-python">', page)
        self.assertIn('<table>', page)
        self.assertIn('不代表 Mondy 的实际经历', page)

    def test_each_markdown_record_gets_a_readable_page(self):
        for source in (ROOT / "content").glob("*.md"):
            with self.subTest(source=source.name):
                page = (OUT / section_of_source(source) / f"{source.stem}.html").read_text(encoding="utf-8")
                self.assertIn('<article class="prose">', page)
                self.assertIn('返回', page)

    def test_personal_area_shows_one_card_per_group(self):
        index = (OUT / "personal.html").read_text(encoding="utf-8")
        self.assertEqual(index.count('class="group-card"'), 2, '个人区域只有日常、荣誉两张卡')
        self.assertIn('groups/daily.html', index)
        self.assertIn('groups/honors.html', index)
        self.assertLess(index.index('groups/daily.html'), index.index('groups/honors.html'), '日常分组应排在荣誉之前')

    def test_group_pages_list_their_records(self):
        daily = (OUT / "groups/daily.html").read_text(encoding="utf-8")
        honors = (OUT / "groups/honors.html").read_text(encoding="utf-8")
        self.assertIn('personal/2026-11-28-beijing-photos.html', daily)
        self.assertIn('personal/2026-11-27-qingdao-laoshan.html', daily)
        self.assertIn('personal/2026-11-28-competition-awards.html', honors)
        self.assertIn('personal/2026-09-24-graduate-admission.html', honors)
        self.assertNotIn('qingdao-laoshan', honors, '荣誉页只放荣誉记录')

    def test_each_personal_record_links_back_to_its_group(self):
        for source in (ROOT / "content" / "personal").glob("*.md"):
            with self.subTest(source=source.name):
                page = (OUT / "personal" / f"{source.stem}.html").read_text(encoding="utf-8")
                self.assertIn('<article class="prose">', page)
                self.assertIn('class="back-link"', page)
                meta = json.loads(re.fullmatch(r"---\n(.*?)\n---\n(.*)", source.read_text(encoding="utf-8-sig"), re.S).group(1))
                group = json.loads((ROOT / "content/personal/areas.json").read_text(encoding="utf-8"))[meta["area"]].get("group", "daily")
                self.assertIn(f'../groups/{group}.html', page)

    def test_old_area_urls_redirect_to_their_group(self):
        targets = {"beijing": "daily", "qingdao": "daily", "honors": "honors"}
        for slug, group in targets.items():
            with self.subTest(slug=slug):
                stub = (OUT / "areas" / f"{slug}.html").read_text(encoding="utf-8")
                self.assertIn(f'url=../groups/{group}.html', stub)

    def test_beijing_gallery_contains_all_supplied_photos(self):
        page = (OUT / "personal/2026-11-28-beijing-photos.html").read_text(encoding="utf-8")
        self.assertEqual(page.count('<figure>'), 17)
        self.assertIn('personal/2026-11-28-beijing-photos.html', (OUT / "groups/daily.html").read_text(encoding="utf-8"))

    def test_math_article_keeps_latex_and_loads_katex(self):
        page = (OUT / "projects/2026-11-27-mecanum-kinematics.html").read_text(encoding="utf-8")
        self.assertIn('assets/katex/katex.min.css', page)
        self.assertIn('assets/katex/auto-render.min.js', page)
        self.assertIn('assets/js/math.js', page)
        self.assertNotIn('@@MATH', page)
        self.assertIn('$$s_1 = v_x + v_y + (a+b)\\omega$$', page)
        self.assertIn('<code class="language-c">', page)
        self.assertIn('<table>', page)

    def test_pages_without_math_skip_katex(self):
        page = (OUT / "about.html").read_text(encoding="utf-8")
        self.assertNotIn('katex', page)


if __name__ == "__main__":
    unittest.main()
