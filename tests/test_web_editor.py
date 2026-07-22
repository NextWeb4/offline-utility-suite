


from __future__ import annotations

import unittest
from pathlib import Path


class WebEditorStaticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.html = (Path(__file__).parents[1] / "web" / "srt-editor.html").read_text(encoding="utf-8")

    def test_has_bilingual_persistent_language_switch(self) -> None:
        self.assertIn("const I18N=", self.html)
        self.assertIn("localStorage.getItem('srtEditorLanguage')", self.html)
        self.assertIn("function toggleLanguage()", self.html)
        self.assertIn("HaoXiang Huang", self.html)
        self.assertIn("Rays688888@Gmail.com", self.html)
        self.assertIn("https://nextweb4.github.io/", self.html)

    def test_subtitle_text_is_escaped_before_inner_html_render(self) -> None:
        self.assertIn("function escapeHtml(value)", self.html)
        self.assertIn("s.text?escapeHtml(s.text)", self.html)
        self.assertIn("escapeHtml(s.edited||'')", self.html)

    def test_language_and_about_are_before_content_heavy_toolbar_actions(self) -> None:
        language = self.html.index('id="languageButton"')
        original_loader = self.html.index("loadFile('orig')")
        self.assertLess(language, original_loader)
        self.assertIn("overflow-x:auto", self.html)


if __name__ == "__main__":
    unittest.main()
