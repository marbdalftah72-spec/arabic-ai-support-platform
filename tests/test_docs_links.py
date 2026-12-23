"""Offline broken-link / image audit for the Markdown documentation.

Added after a manual audit (2026-12-23) verified every external link and
image in README.md and docs/*.md returned HTTP 200 (image/svg+xml for
badges, image/png for images/01_cover.png), except the Discussions /
Wiki / Projects tab links in docs/github-features.md, which stay
inactive until those tabs are enabled in repository Settings.

These tests need no network: they pin the parts that can break inside
the repository itself -- relative links pointing at renamed/deleted
files, and images shipped without alt text or over plain http.
"""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
MARKDOWN = sorted(ROOT.glob("*.md")) + sorted((ROOT / "docs").glob("*.md"))

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
MD_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)")
HTML_IMAGE_RE = re.compile(r'<img[^>]+src="([^"]+)"[^>]*>')
ALT_RE = re.compile(r'alt="([^"]*)"')


def _targets(text):
    return [m.group(1).strip("<>") for m in LINK_RE.finditer(text)]


class RelativeLinksTest(unittest.TestCase):
    def test_relative_links_resolve_to_existing_paths(self):
        broken = []
        for md in MARKDOWN:
            for target in _targets(md.read_text(encoding="utf-8")):
                parsed = urlparse(target)
                if parsed.scheme or target.startswith(("#", "mailto:")):
                    continue  # external / anchor: checked by manual audit
                path_part = unquote(parsed.path)
                if not path_part:
                    continue
                resolved = (md.parent / path_part).resolve()
                if not resolved.exists():
                    broken.append(f"{md.relative_to(ROOT)} -> {target}")
        self.assertEqual(broken, [], "broken relative links:\n" + "\n".join(broken))

    def test_markdown_files_were_found(self):
        names = {md.name for md in MARKDOWN}
        self.assertIn("README.md", names)
        self.assertIn("ARCHITECTURE.md", names)


class ImagesTest(unittest.TestCase):
    def test_images_have_alt_text_and_https_or_relative_src(self):
        problems = []
        for md in MARKDOWN:
            text = md.read_text(encoding="utf-8")
            for alt, src in MD_IMAGE_RE.findall(text):
                if not alt.strip():
                    problems.append(f"{md.relative_to(ROOT)}: image without alt: {src}")
                if src.startswith("http://"):
                    problems.append(f"{md.relative_to(ROOT)}: insecure image src: {src}")
            for tag in re.findall(r"<img[^>]*>", text):
                src = HTML_IMAGE_RE.search(tag).group(1)
                alt = ALT_RE.search(tag)
                if not alt or not alt.group(1).strip():
                    problems.append(f"{md.relative_to(ROOT)}: <img> without alt: {src}")
                if src.startswith("http://"):
                    problems.append(f"{md.relative_to(ROOT)}: insecure image src: {src}")
        self.assertEqual(problems, [], "\n".join(problems))


if __name__ == "__main__":
    unittest.main()
