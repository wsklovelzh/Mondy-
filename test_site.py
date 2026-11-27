"""Check rendered public pages, Markdown output, and portable internal links."""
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

    def test_markdown_renders_code_and_tables(self):
        page = (OUT / "notes/2026-11-27-start-here.html").read_text(encoding="utf-8")
        self.assertIn('<code class="language-python">', page)
        self.assertIn('<table>', page)
        self.assertIn('不代表 Mondy 的实际学习经历', page)

    def test_each_markdown_record_gets_a_readable_page(self):
        for source in (ROOT / "content").glob("*.md"):
            with self.subTest(source=source.name):
                page = (OUT / "notes" / f"{source.stem}.html").read_text(encoding="utf-8")
                self.assertIn('<article class="prose">', page)
                self.assertIn('返回学习记录', page)

    def test_personal_area_pages_are_generated(self):
        index = (OUT / "personal.html").read_text(encoding="utf-8")
        self.assertIn('个人区域', index)
        self.assertIn('areas/qingdao.html', index)
        area = (OUT / "areas/qingdao.html").read_text(encoding="utf-8")
        self.assertIn('崂山', area)
        for source in (ROOT / "content" / "personal").glob("*.md"):
            with self.subTest(source=source.name):
                page = (OUT / "personal" / f"{source.stem}.html").read_text(encoding="utf-8")
                self.assertIn('<article class="prose">', page)
                self.assertIn('返回青岛', page)
                self.assertIn('<figure>', page)


    def test_math_article_keeps_latex_and_loads_katex(self):
        page = (OUT / "notes/2026-11-27-mecanum-kinematics.html").read_text(encoding="utf-8")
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
