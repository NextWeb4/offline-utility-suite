


from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).parents[1]
AUTHOR = "HaoXiang Huang"
EMAIL = "Rays688888@Gmail.com"
HOMEPAGE = "https://nextweb4.github.io/"


class ReleaseMetadataTests(unittest.TestCase):
    def test_public_documents_have_required_attribution(self) -> None:
        for relative in (
            "README.md",
            "LICENSE",
            "RELEASE_NOTES.md",
            "web/srt-editor.html",
            "resources/folder-locker-version.txt",
            "resources/srt-dedupe-version.txt",
        ):
            with self.subTest(relative=relative):
                text = (ROOT / relative).read_text(encoding="utf-8")
                self.assertIn(AUTHOR, text)
                if relative != "LICENSE":
                    self.assertIn(EMAIL, text)
                    self.assertIn(HOMEPAGE, text)

    def test_readme_and_release_notes_are_bilingual(self) -> None:
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        notes = (ROOT / "RELEASE_NOTES.md").read_text(encoding="utf-8")
        for text in (readme, notes):
            self.assertIn("## 中文", text)
            self.assertIn("## English", text)

    def test_gitignore_covers_sensitive_and_generated_files(self) -> None:
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        for pattern in (
            ".env",
            "*token*",
            "*secret*",
            "*credentials*",
            "*.key",
            "*.pem",
            "node_modules/",
            "dist/",
            "build/",
            "release-assets/",
            "target/",
            "bin/",
            "obj/",
            "__pycache__/",
            "logs/",
            "*.log",
            ".cache/",
            ".turbo/",
            ".next/cache/",
            ".DS_Store",
            "Thumbs.db",
            ".vscode/",
            ".idea/",
            "tmp/",
            "temp/",
            "*.bak",
            "*.backup",
        ):
            with self.subTest(pattern=pattern):
                self.assertIn(pattern, ignore)

    def test_release_workflow_uses_tag_and_notes(self) -> None:
        workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
        self.assertIn('tags:\n      - "v*"', workflow)
        self.assertIn("Initial Clean Release v1.0.0", workflow)
        self.assertIn("RELEASE_NOTES.md", workflow)
        self.assertIn("release-assets/*", workflow)


if __name__ == "__main__":
    unittest.main()
