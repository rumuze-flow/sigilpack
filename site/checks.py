"""Checks that run over the built site.

These are the checks that can be decided by a machine: every internal link
resolves, every page has one title and one description and one h1, the
structured data parses and carries a type, the sitemap matches the pages that
exist, the feed parses, and the palette passes WCAG AA contrast. They run in CI,
so a page that breaks one of them fails the build instead of shipping.
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

TITLE = re.compile(r"<title>(.*?)</title>", re.S)
DESC = re.compile(r'<meta name="description" content="(.*?)">', re.S)
CANON = re.compile(r'<link rel="canonical" href="(.*?)">')
LANG = re.compile(r'<html lang="([^"]+)"')
VIEWPORT = re.compile(r'<meta name="viewport"')
OGIMG = re.compile(r'<meta property="og:image" content="(.*?)">')
H1 = re.compile(r"<h1[\s>]", re.I)
HEAD = re.compile(r"<h([1-6])[\s>]", re.I)
ID = re.compile(r'\sid="([^"]+)"')
LD = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
HREF = re.compile(r'(?:href|src)="([^"]+)"')
LOC = re.compile(r"<loc>(.*?)</loc>")


def _pages(out):
    return sorted(p for p in out.rglob("*.html"))


def _relative(url, base_url):
    if url.startswith(base_url):
        rest = url[len(base_url):]
        return rest or "/"
    return None


def _target_exists(out, path):
    if path in ("", "/"):
        return (out / "index.html").exists()
    rel = path.lstrip("/")
    if rel.endswith("/"):
        return (out / rel / "index.html").exists()
    candidate = out / rel
    if candidate.exists():
        return True
    return (out / rel / "index.html").exists()


def _resolve(page, out, link, base_url, base):
    if link.startswith(("http://", "https://", "mailto:", "tel:", "data:")):
        return None
    if link.startswith("#"):
        text = page.read_text(encoding="utf-8")
        return None if ('id="%s"' % link[1:]) in text else "anchor %s is missing" % link
    if link.startswith(base + "/") or (base == "" and link.startswith("/")):
        path = link[len(base):].split("#")[0].split("?")[0]
        if not _target_exists(out, path):
            return "link %s does not resolve" % link
        return None
    if link.startswith("/"):
        return "link %s is outside the site's base path %r" % (link, base)
    # relative link: resolve against the page's own directory
    target = (page.parent / link.split("#")[0].split("?")[0]).resolve()
    if target.is_dir():
        target = target / "index.html"
    return None if target.exists() else "relative link %s does not resolve" % link


def _contrast(hex_a, hex_b):
    def luminance(value):
        value = value.lstrip("#")
        channels = [int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        linear = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

    a, b = luminance(hex_a), luminance(hex_b)
    lighter, darker = max(a, b), min(a, b)
    return (lighter + 0.05) / (darker + 0.05)


def _palette(css_text):
    """The two :root blocks: light, then the dark override."""
    blocks = re.findall(r":root\s*\{(.*?)\}", css_text, re.S)
    out = []
    for block in blocks:
        pairs = dict(re.findall(r"--([a-z0-9-]+):\s*(#[0-9a-fA-F]{6})", block))
        if pairs:
            out.append(pairs)
    return out


def run(out, base_url):
    out = Path(out)
    base = re.sub(r"^https?://[^/]+", "", base_url).rstrip("/")
    problems = []
    titles = {}
    descriptions = {}
    canonicals = {}
    listed = set()

    for page in _pages(out):
        text = page.read_text(encoding="utf-8")
        name = str(page.relative_to(out))
        is_404 = name == "404.html"

        title = TITLE.search(text)
        if not title:
            problems.append("%s has no <title>" % name)
        else:
            value = title.group(1).strip()
            if len(value) > 65:
                problems.append("%s title is %d characters" % (name, len(value)))
            titles.setdefault(value, []).append(name)

        desc = DESC.search(text)
        if not desc:
            problems.append("%s has no meta description" % name)
        else:
            value = desc.group(1).strip()
            if not 50 <= len(value) <= 200:
                problems.append("%s description is %d characters" % (name, len(value)))
            descriptions.setdefault(value, []).append(name)

        canon = CANON.search(text)
        if not canon:
            problems.append("%s has no canonical" % name)
        else:
            value = canon.group(1)
            if not value.startswith(base_url):
                problems.append("%s canonical is not absolute: %s" % (name, value))
            canonicals.setdefault(value, []).append(name)
            if not is_404:
                listed.add(value)

        if not LANG.search(text):
            problems.append("%s has no lang attribute" % name)
        if not VIEWPORT.search(text):
            problems.append("%s has no viewport meta" % name)

        h1 = H1.findall(text)
        if len(h1) != 1:
            problems.append("%s has %d h1 elements" % (name, len(h1)))
        levels = [int(m) for m in HEAD.findall(text)]
        previous = 0
        for level in levels:
            if previous and level > previous + 1:
                problems.append("%s skips from h%d to h%d" % (name, previous, level))
                break
            previous = level

        og = OGIMG.search(text)
        if not og:
            problems.append("%s has no og:image" % name)
        else:
            path = og.group(1).replace(base_url, "")
            if not (out / path.lstrip("/")).exists():
                problems.append("%s og:image %s is missing" % (name, og.group(1)))

        blocks = LD.findall(text)
        if not blocks:
            problems.append("%s has no structured data" % name)
        for block in blocks:
            try:
                data = json.loads(block)
            except ValueError as error:
                problems.append("%s has invalid JSON-LD: %s" % (name, error))
                continue
            if data.get("@context") != "https://schema.org":
                problems.append("%s JSON-LD has no schema.org context" % name)
            nodes = data.get("@graph") or [data]
            for node in nodes:
                if not node.get("@type"):
                    problems.append("%s JSON-LD node without @type" % name)

        for link in HREF.findall(text):
            result = _resolve(page, out, link, base_url, base)
            if result:
                problems.append("%s: %s" % (name, result))

    for value, pages in titles.items():
        if len(pages) > 1:
            problems.append("duplicate title %r on %s" % (value, ", ".join(pages)))
    for value, pages in descriptions.items():
        if len(pages) > 1:
            problems.append("duplicate description on %s" % ", ".join(pages))
    for value, pages in canonicals.items():
        if len(pages) > 1:
            problems.append("duplicate canonical %s on %s" % (value, ", ".join(pages)))

    sitemap = out / "sitemap.xml"
    if not sitemap.exists():
        problems.append("sitemap.xml is missing")
    else:
        locs = set(LOC.findall(sitemap.read_text(encoding="utf-8")))
        missing = listed - locs
        extra = locs - listed
        if missing:
            problems.append("sitemap is missing %s" % ", ".join(sorted(missing)))
        if extra:
            problems.append("sitemap lists pages that do not exist: %s" % ", ".join(sorted(extra)))

    feed = out / "feed.xml"
    if not feed.exists():
        problems.append("feed.xml is missing")
    else:
        try:
            tree = ET.parse(feed)
            entries = tree.getroot().findall("{http://www.w3.org/2005/Atom}entry")
            if not entries:
                problems.append("feed.xml has no entries")
        except ET.ParseError as error:
            problems.append("feed.xml does not parse: %s" % error)

    llms = out / "llms.txt"
    if not llms.exists():
        problems.append("llms.txt is missing")
    else:
        text = llms.read_text(encoding="utf-8")
        for url in re.findall(r"\((https://[^)]+)\)", text):
            if url.startswith(base_url):
                path = url.replace(base_url, "")
                if not _target_exists(out, path):
                    problems.append("llms.txt points at %s, which does not exist" % url)
    if not (out / "llms-full.txt").exists():
        problems.append("llms-full.txt is missing")
    if not (out / "robots.txt").exists():
        problems.append("robots.txt is missing")

    css = (out / "assets" / "style.css").read_text(encoding="utf-8")
    palettes = _palette(css)
    pairs = [
        ("ink", "bg", 4.5), ("muted", "bg", 4.5), ("brand", "bg", 4.5),
        ("ink", "surface", 4.5), ("brand", "surface", 4.5),
        ("code-ink", "code-bg", 4.5), ("muted", "surface-2", 4.5),
    ]
    for index, palette in enumerate(palettes):
        label = "light" if index == 0 else "dark"
        for fg, bg, minimum in pairs:
            if fg in palette and bg in palette:
                ratio = _contrast(palette[fg], palette[bg])
                if ratio < minimum:
                    problems.append(
                        "%s theme: --%s on --%s is %.2f:1, below %.1f" % (label, fg, bg, ratio, minimum)
                    )
    return problems
