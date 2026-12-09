"""Tests for the website generator's pure parts: the Markdown subset and the
release facts read from the changelog. The full build is checked in CI by
`site/build.py --check`, which needs Pillow and so is not run here."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "site"))

import build  # noqa: E402
import mdlite  # noqa: E402
import model  # noqa: E402


class MarkdownSubset(unittest.TestCase):
    def test_heading_gets_a_stable_id(self):
        self.assertEqual(mdlite.render("## By the numbers"), '<h2 id="by-the-numbers">By the numbers</h2>')

    def test_paragraph_escapes_html(self):
        out = mdlite.render("a < b and c > d")
        self.assertIn("&lt;", out)
        self.assertNotIn("<b", out)

    def test_inline_code_bold_and_link(self):
        out = mdlite.render("Use `pip install sigilpack` then **read** [the docs](https://example.com).")
        self.assertIn("<code>pip install sigilpack</code>", out)
        self.assertIn("<strong>read</strong>", out)
        self.assertIn('<a href="https://example.com">the docs</a>', out)

    def test_unordered_list(self):
        out = mdlite.render("- one\n- two\n")
        self.assertEqual(out, "<ul><li>one</li><li>two</li></ul>")

    def test_ordered_list(self):
        out = mdlite.render("1. first\n2. second\n")
        self.assertEqual(out, "<ol><li>first</li><li>second</li></ol>")

    def test_table(self):
        out = mdlite.render("| A | B |\n| --- | --- |\n| 1 | 2 |\n")
        self.assertIn("<th scope=\"col\">A</th>", out)
        self.assertIn("<td>1</td>", out)

    def test_fenced_code_is_escaped_not_rendered(self):
        out = mdlite.render("```bash\nsigilpack validate\n```\n")
        self.assertIn('<pre><code class="language-bash">sigilpack validate</code></pre>', out)

    def test_html_block_passes_through(self):
        out = mdlite.render('<ul class="grid">\n<li>a</li>\n</ul>\n')
        self.assertIn('<ul class="grid">', out)
        self.assertNotIn("&lt;ul", out)

    def test_escaped_markdown_is_literal(self):
        self.assertIn("a*b", mdlite.render("a\\*b"))

    def test_to_text_strips_markup(self):
        self.assertEqual(mdlite.to_text("## Title\n\nSome `code` and [a link](https://x.y)."), "Title Some code and a link.")


class Changelog(unittest.TestCase):
    SAMPLE = """# Changelog

## [Unreleased]

Nothing yet.

## [0.2.0] - 2026-12-10

### Added

- A thing that shipped, with a continuation
  line that belongs to it.
- Another thing.

### Fixed

- A bug.

## [0.1.0] - 2026-12-09

### Added

- The first thing.
"""

    def test_reads_the_first_version_section_only(self):
        sections = model.parse_changelog(self.SAMPLE)
        self.assertEqual([name for name, _ in sections], ["Added", "Fixed"])
        self.assertEqual(len(sections[0][1]), 2)
        self.assertTrue(sections[0][1][0].endswith("line that belongs to it."))
        self.assertNotIn("The first thing.", " ".join(sections[0][1]))

    def test_missing_changelog_is_empty(self):
        self.assertEqual(model.parse_changelog(""), [])


class ReleaseArticle(unittest.TestCase):
    """A release with no changelog section still has to make a real article,
    and a release with nothing at all has to fail the build."""

    class Site:
        base = ""

        def href(self, path):
            return path

    NUMBERS = {
        "entries": 14,
        "targets": 5,
        "catalog_min": 3901,
        "catalog_max": 4013,
        "measured": 0,
        "body_min": 2584,
        "body_max": 4714,
    }

    def release(self, changelog=None, commits=None):
        return {
            "tag": "v0.9.0",
            "version": "0.9.0",
            "date": "2026-12-20T10:00:00+00:00",
            "prev": "v0.1.0",
            "commits": commits or [],
            "changelog": changelog or [],
            "diff": {"files": 3, "insertions": 40, "deletions": 2},
            "numbers": self.NUMBERS,
            "requires_python": ">=3.10",
        }

    def test_release_without_changelog_still_writes_an_article(self):
        commits = [
            {"sha": "a" * 40, "short": "aaaaaaa", "date": "2026-12-20T09:00:00+00:00", "subject": "feat: something shipped"}
        ]
        markdown = build.release_markdown(self.release(commits=commits), self.Site())
        self.assertIn("has no section in `CHANGELOG.md`", markdown)
        self.assertIn("feat: something shipped", markdown)
        self.assertIn("14 entries", markdown)
        self.assertGreater(len(mdlite.to_text(markdown).split()), 80)

    def test_release_with_nothing_at_all_fails_the_build(self):
        with self.assertRaises(SystemExit):
            build.release_markdown(self.release(), self.Site())


if __name__ == "__main__":
    unittest.main()
