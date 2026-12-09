#!/usr/bin/env python3
"""Build the sigilpack website from the repository.

Nothing about a release is written by hand. The release index comes from the
git tags, each article from the changelog section at that tag, the commits in
the range, and the numbers in measurements/cost.json at the same tag. Publishing
a tag therefore publishes an article, with no second step to forget.

    python3 site/build.py --out _site
    python3 site/build.py --out _site --check     # build, then verify the output
    python3 site/build.py --out _site --base-url http://127.0.0.1:8000   # local preview
"""

import argparse
import html
import json
import re
import shutil
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import mdlite  # noqa: E402
import model  # noqa: E402

DEFAULT_BASE_URL = "https://rumuze-flow.github.io/sigilpack"
LANG = "en"
MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def fmt(n):
    return "{:,}".format(n)


def human_date(iso):
    dt = datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return "%d %s %d" % (dt.day, MONTHS[dt.month - 1], dt.year)


def iso_date(iso):
    return iso[:10]


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def esc(text):
    return html.escape(text, quote=True)


def md_escape(text):
    return re.sub(r"([\\`*_\[\]])", r"\\\1", text)


def render_template(name, ctx):
    text = (HERE / "templates" / name).read_text(encoding="utf-8")

    def sub(match):
        key = match.group(1)
        if key not in ctx:
            raise SystemExit("template %s asks for {{%s}}, which the build did not supply" % (name, key))
        return str(ctx[key])

    return re.sub(r"\{\{([a-z0-9_]+)\}\}", sub, text)


def fill(text, ctx):
    def sub(match):
        key = match.group(1)
        if key not in ctx:
            raise SystemExit("content asks for {{%s}}, which the build did not supply" % key)
        return str(ctx[key])

    return re.sub(r"\{\{([a-z0-9_]+)\}\}", sub, text)


def read_page(path):
    raw = path.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, re.S)
    if not match:
        raise SystemExit("%s has no front matter" % path)
    meta = {}
    for line in match.group(1).split("\n"):
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip().strip('"')
    return meta, match.group(2).lstrip("\n")


class Site:
    def __init__(self, base_url, out):
        self.base_url = base_url.rstrip("/")
        self.base = urlparse(self.base_url).path.rstrip("/")
        self.out = Path(out)
        self.project = model.load_project(ROOT)
        self.releases = model.load_releases(ROOT)
        if not self.releases:
            raise SystemExit(
                "no v* tags in this repository: the site is built from tags, and there is nothing to publish"
            )
        self.pages = []
        self.facts = self._facts()

    # -- facts the prose is allowed to quote -------------------------------
    def _facts(self):
        cost = self.project["cost"]
        latest = self.releases[0] if self.releases else None
        facts = {
            "base": self.base,
            "entries": fmt(cost["entries"]),
            "targets": fmt(cost["targets"]),
            "catalog_min": fmt(cost["catalog_min"]),
            "catalog_max": fmt(cost["catalog_max"]),
            "tokens_min": fmt(-(-cost["catalog_min"] // 4)),
            "tokens_max": fmt(-(-cost["catalog_max"] // 4)),
            "body_min": fmt(cost["body_min"]),
            "body_max": fmt(cost["body_max"]),
            "measured": fmt(cost["measured"]),
            "python_floor": (self.project["pyproject"]["requires_python"] or ">=3.10").lstrip(">="),
            "license": "Apache-2.0",
            "release_count": fmt(len(self.releases)),
            "release_count_word": "One release" if len(self.releases) == 1 else "%s releases" % fmt(len(self.releases)),
            "latest_version": latest["version"],
            "latest_tag": latest["tag"],
            "latest_date": human_date(latest["date"]),
            "commit_count": fmt(len(latest["commits"])) if latest else "0",
            "unreleased": fmt(
                int(model.git("rev-list", "--count", "HEAD", cwd=ROOT))
                - int(model.git("rev-list", "--count", latest["tag"], cwd=ROOT))
            ) if latest else "0",
        }
        return facts

    def url(self, path):
        if path == "/":
            return self.base_url + "/"
        return "%s%s" % (self.base_url, path)

    def href(self, path):
        if path == "/":
            return self.base + "/"
        return self.base + path

    # -- writing ------------------------------------------------------------
    def write(self, rel, text):
        path = self.out / rel.lstrip("/")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def copy_tree(self, src, dest):
        for item in Path(src).rglob("*"):
            if item.is_file():
                target = Path(dest) / item.relative_to(src)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(item, target)

    def nav(self, current):
        items = []
        for page in sorted(self.pages, key=lambda p: p["order"]):
            if page["path"].startswith("/releases/") or page.get("nav") == "Releases":
                continue
            active = ' aria-current="page"' if page["path"] == current else ""
            items.append(
                '        <li><a href="%s"%s>%s</a></li>'
                % (self.href(page["path"]), active, esc(page["nav"]))
            )
        active = ' aria-current="page"' if current.startswith("/releases/") else ""
        items.append('        <li><a href="%s"%s>Releases</a></li>' % (self.href("/releases/"), active))
        return "\n".join(items)

    def breadcrumbs(self, trail):
        if not trail:
            return ""
        parts = []
        for label, path in trail:
            if path:
                parts.append('<li><a href="%s">%s</a></li>' % (self.href(path), esc(label)))
            else:
                parts.append('<li aria-current="page">%s</li>' % esc(label))
        return (
            '<div class="wrap"><nav class="crumbs" aria-label="Breadcrumb"><ol>%s</ol></nav></div>'
            % "".join(parts)
        )

    # -- page shell ---------------------------------------------------------
    def shell(self, *, path, title, description, body, og_type="website",
              og_slug=None, jsonld=None, trail=None, alternates=""):
        slug = og_slug or ("home" if path == "/" else slugify(path))
        og_image = "%s/assets/og/%s.png" % (self.base_url, slug)
        blocks = jsonld or []
        ld_html = ""
        if blocks:
            ld_html = '<script type="application/ld+json">%s</script>' % json.dumps(
                graph(*blocks), ensure_ascii=False, separators=(",", ":")
            )
        ctx = {
            "lang": LANG,
            "dir": "ltr",
            "title": esc(title),
            "description": esc(description),
            "canonical": self.url(path),
            "alternates": alternates,
            "og_type": og_type,
            "og_image": og_image,
            "og_image_alt": esc(title),
            "base": self.base,
            "nav": self.nav(path),
            "breadcrumbs": self.breadcrumbs(trail),
            "content": body,
            "tagline": esc(self.project["project"]["tagline"]),
            "repo": "https://github.com/rumuze-flow/sigilpack",
            "pypi": "https://pypi.org/project/sigilpack/",
            "license": self.facts["license"],
            "commit": self.project["head"],
            "commit_short": self.project["head"][:7],
            "built": human_date(self.project["head_date"]),
            "jsonld": ld_html,
        }
        return render_template("base.html", ctx)


def structured_data(site):
    org = {
        "@type": "Organization",
        "@id": "https://rumuze.com/#org",
        "name": "Rumuz",
        "url": "https://rumuze.com",
        "sameAs": ["https://github.com/rumuze-flow"],
    }
    latest = site.releases[0] if site.releases else None
    software = {
        "@type": "SoftwareApplication",
        "@id": site.url("/") + "#software",
        "name": "sigilpack",
        "description": site.project["pyproject"]["description"],
        "applicationCategory": "DeveloperApplication",
        "operatingSystem": "Linux, macOS, Windows",
        "softwareVersion": latest["version"] if latest else "",
        "programmingLanguage": "Python",
        "license": "https://www.apache.org/licenses/LICENSE-2.0",
        "codeRepository": "https://github.com/rumuze-flow/sigilpack",
        "downloadUrl": "https://pypi.org/project/sigilpack/",
        "installUrl": "https://pypi.org/project/sigilpack/",
        "softwareRequirements": "Python " + site.facts["python_floor"] + " or newer",
        "url": site.url("/"),
        "author": {"@id": "https://rumuze.com/#org"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
    }
    if latest:
        software["releaseNotes"] = site.url("/releases/%s/" % latest["tag"])
    website = {
        "@type": "WebSite",
        "@id": site.url("/") + "#website",
        "name": "sigilpack",
        "url": site.url("/"),
        "inLanguage": "en",
        "publisher": {"@id": "https://rumuze.com/#org"},
    }
    return org, software, website


def graph(*blocks):
    return {"@context": "https://schema.org", "@graph": [b for b in blocks if b]}


# -- structured data per page ------------------------------------------------

def breadcrumb_list(site, trail):
    items = []
    for index, (label, path) in enumerate(trail, start=1):
        entry = {"@type": "ListItem", "position": index, "name": label}
        if path:
            entry["item"] = site.url(path)
        items.append(entry)
    return {"@type": "BreadcrumbList", "itemListElement": items}


def faq_items(markdown_text):
    """Question and answer pairs, read from the FAQ page itself."""
    items = []
    question = None
    answer = []
    for line in markdown_text.split("\n"):
        if line.startswith("## "):
            if question and answer:
                items.append((question, mdlite.to_text(" ".join(answer))))
            question = line[3:].strip()
            answer = []
        elif question is not None and line.strip():
            answer.append(line.strip())
    if question and answer:
        items.append((question, mdlite.to_text(" ".join(answer))))
    return items


def page_blocks(site, meta, path, body_text):
    org, software, website = structured_data(site)
    blocks = [org]
    if path == "/":
        blocks += [website, software]
    elif meta.get("faq"):
        blocks.append(
            {
                "@type": "FAQPage",
                "@id": site.url(path) + "#faq",
                "url": site.url(path),
                "inLanguage": "en",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": question,
                        "acceptedAnswer": {"@type": "Answer", "text": answer},
                    }
                    for question, answer in faq_items(body_text)
                ],
            }
        )
    else:
        blocks.append(
            {
                "@type": "TechArticle",
                "@id": site.url(path) + "#article",
                "headline": meta["title"],
                "description": meta["description"],
                "url": site.url(path),
                "inLanguage": "en",
                "dateModified": iso_date(site.project["head_date"]),
                "author": {"@id": "https://rumuze.com/#org"},
                "publisher": {"@id": "https://rumuze.com/#org"},
                "isPartOf": {"@id": site.url("/") + "#website"},
            }
        )
    return blocks


# -- content pages -----------------------------------------------------------

def build_content_pages(site):
    loaded = [read_page(source) for source in sorted((HERE / "content" / LANG).glob("*.md"))]
    # Register every page before rendering any of them, so the nav is the same
    # on the first page built as on the last.
    for meta, _ in loaded:
        site.pages.append(
            {
                "path": meta["path"],
                "title": meta["title"],
                "description": meta["description"],
                "nav": meta.get("nav", meta["title"]),
                "order": int(meta.get("order", 99)),
                "lastmod": iso_date(site.project["head_date"]),
            }
        )
    for meta, raw in loaded:
        body = fill(raw, site.facts)
        path = meta["path"]
        trail = [] if path == "/" else [("Home", "/"), (meta.get("nav", meta["title"]), None)]
        if meta.get("template") == "home":
            content = render_template(
                "home.html",
                dict(site.facts, **{
                    "hero_kicker": esc(meta.get("hero_kicker", "")),
                    "hero_title": esc(meta.get("hero_title", "")),
                    "hero_lede": esc(meta.get("hero_lede", "")),
                    "sections": mdlite.render(body),
                    "repo": "https://github.com/rumuze-flow/sigilpack",
                    "pypi": "https://pypi.org/project/sigilpack/",
                }),
            )
        else:
            content = '<div class="wrap"><article class="prose">%s</article></div>' % mdlite.render(body)
        page_html = site.shell(
            path=path,
            title=meta["title"],
            description=meta["description"],
            body=content,
            jsonld=page_blocks(site, meta, path, body),
            trail=trail,
        )
        rel = "index.html" if path == "/" else path.strip("/") + "/index.html"
        site.write(rel, page_html)


# -- releases ----------------------------------------------------------------

REPO = "https://github.com/rumuze-flow/sigilpack"


def release_title(rel):
    nums = rel["numbers"] or {}
    return "sigilpack %s: %s commits, %s entries, %s host targets" % (
        rel["version"],
        fmt(len(rel["commits"])),
        fmt(nums.get("entries", 0)),
        fmt(nums.get("targets", 0)),
    )


def release_summary(rel):
    nums = rel["numbers"] or {}
    parts = [
        "%s entries for %s host targets" % (nums.get("entries", 0), nums.get("targets", 0)),
        "%s commits" % fmt(len(rel["commits"])),
    ]
    if rel["prev"]:
        parts.append("since %s" % rel["prev"])
    return ", ".join(parts) + "."


def release_teaser(rel):
    """The first thing the changelog says about this release, trimmed."""
    for heading, items in rel["changelog"]:
        if items:
            text = mdlite.to_text(items[0])
            if len(text) > 150:
                text = text[:147].rsplit(" ", 1)[0].rstrip(",;:") + "..."
            return text
    return "No changelog section in this release; the commits are the record."


def release_lede(rel, site):
    nums = rel["numbers"] or {}
    tokens = (-(-nums.get("catalog_min", 0) // 4), -(-nums.get("catalog_max", 0) // 4))
    if rel["prev"] is None:
        return (
            "This is the first public release of sigilpack. The tag was cut on %s, at the end of "
            "%s commits, and it ships %s entries for %s host targets: a skill catalog of %s to %s "
            "characters, which is %s to %s tokens at four characters per token."
            % (
                human_date(rel["date"]),
                fmt(len(rel["commits"])),
                nums.get("entries", 0),
                nums.get("targets", 0),
                fmt(nums.get("catalog_min", 0)),
                fmt(nums.get("catalog_max", 0)),
                fmt(tokens[0]),
                fmt(tokens[1]),
            )
        )
    return (
        "%s was tagged on %s, %s commits after %s. It ships %s entries for %s host targets, and a "
        "skill catalog of %s to %s characters: %s to %s tokens at four characters per token."
        % (
            rel["version"],
            human_date(rel["date"]),
            fmt(len(rel["commits"])),
            rel["prev"],
            nums.get("entries", 0),
            nums.get("targets", 0),
            fmt(nums.get("catalog_min", 0)),
            fmt(nums.get("catalog_max", 0)),
            fmt(tokens[0]),
            fmt(tokens[1]),
        )
    )


def commits_html(rel, shown=10):
    def item(commit):
        return (
            '<li><code><a href="%s/commit/%s">%s</a></code>'
            "<span>%s</span></li>"
            % (REPO, commit["sha"], commit["short"], esc(commit["subject"]))
        )

    head = rel["commits"][:shown]
    rest = rel["commits"][shown:]
    out = ['<ul class="commits">%s</ul>' % "".join(item(c) for c in head)]
    if rest:
        out.append(
            "<details><summary>All %s commits in this release</summary>"
            '<ul class="commits">%s</ul></details>'
            % (fmt(len(rel["commits"])), "".join(item(c) for c in rest))
        )
    return "".join(out)


def release_markdown(rel, site):
    nums = rel["numbers"] or {}
    if not rel["changelog"] and not rel["commits"]:
        raise SystemExit(
            "release %s has no changelog section and no commits: there is nothing to write an article about"
            % rel["tag"]
        )
    lines = ["# sigilpack %s" % rel["version"], "", release_lede(rel, site), ""]
    lines.append(
        "**Released** %s · **Tag** [`%s`](%s/tree/%s) · **PyPI** [`%s`](https://pypi.org/project/sigilpack/%s/)"
        % (human_date(rel["date"]), rel["tag"], REPO, rel["tag"], rel["version"], rel["version"])
    )
    lines += ["", "## What shipped", ""]
    if rel["changelog"]:
        for heading, items in rel["changelog"]:
            lines += ["### %s" % heading, ""]
            lines += ["- %s" % item for item in items]
            lines.append("")
    else:
        lines += [
            "This release has no section in `CHANGELOG.md`. The commits in the range below are what "
            "shipped, and they are the record the article is built from.",
            "",
        ]

    lines += ["## By the numbers", "", "| Measure | Value |", "| --- | --- |"]
    lines.append("| Entries | %s |" % nums.get("entries", 0))
    lines.append("| Host targets | %s |" % nums.get("targets", 0))
    lines.append(
        "| Skill catalog, per target | %s to %s characters |"
        % (fmt(nums.get("catalog_min", 0)), fmt(nums.get("catalog_max", 0)))
    )
    lines.append(
        "| Tokens at four characters per token | %s to %s |"
        % (fmt(-(-nums.get("catalog_min", 0) // 4)), fmt(-(-nums.get("catalog_max", 0) // 4)))
    )
    lines.append(
        "| Largest entry body, before references | %s characters |" % fmt(nums.get("body_max", 0))
    )
    lines.append(
        "| Measured pass rates | %s of %s entries |" % (nums.get("measured", 0), nums.get("entries", 0))
    )
    lines.append("")
    lines.append(
        "Every figure above is computed from the tree at this tag by `sigilpack measure`, not typed here."
    )
    lines.append("")

    lines += ["## Commits in this release", ""]
    if rel["prev"]:
        lines.append("Range: [%s...%s](%s/compare/%s...%s)" % (rel["prev"], rel["tag"], REPO, rel["prev"], rel["tag"]))
    else:
        lines.append("This is the first tag, so the range is the whole history before it.")
    lines.append("")
    lines.append(commits_html(rel))
    lines.append("")

    lines += ["## Install this version", "", "```bash", "pip install sigilpack==%s" % rel["version"], "```", ""]
    lines.append(
        "From a checkout of the tag instead: `git clone %s && cd sigilpack && git checkout %s`."
        % (REPO, rel["tag"])
    )
    lines.append("")

    if rel["prev"]:
        lines += ["## Upgrading", ""]
        lines.append(
            "The range covers %s commits, %s files changed, %s insertions and %s deletions."
            % (
                fmt(len(rel["commits"])),
                rel["diff"]["files"],
                fmt(rel["diff"]["insertions"]),
                fmt(rel["diff"]["deletions"]),
            )
        )
        lines.append("")

    lines += ["## What this release does not claim", ""]
    lines.append(
        "Of %s entries, %s have a measured pass rate. Every entry in this release says `unmeasured` in "
        "its contract, in its `PERMISSIONS.md` and in the metadata of every emitted artefact, and the "
        "bench harness exits 77 rather than produce a number without a model key."
        % (nums.get("entries", 0), nums.get("measured", 0))
    )
    lines.append("")
    lines += ["## Links", ""]
    lines.append("- [Release on GitHub](%s/releases/tag/%s)" % (REPO, rel["tag"]))
    lines.append("- [Package on PyPI](https://pypi.org/project/sigilpack/%s/)" % rel["version"])
    lines.append("- [Changelog](%s/blob/%s/CHANGELOG.md)" % (REPO, rel["tag"]))
    lines.append("- [All releases](%s)" % site.href("/releases/"))
    lines.append("")
    return "\n".join(lines)


def build_release_pages(site):
    org, software, website = structured_data(site)
    cards = []
    for rel in site.releases:
        path = "/releases/%s/" % rel["tag"]
        title = release_title(rel)
        description = "%s release notes, tagged %s. %s" % (
            rel["version"],
            human_date(rel["date"]),
            release_summary(rel),
        )
        markdown = release_markdown(rel, site)
        words = len(mdlite.to_text(markdown).split())
        if words < 80:
            raise SystemExit(
                "release %s produced a %d-word article: too little to publish, fix the tag or the changelog"
                % (rel["tag"], words)
            )
        body = '<div class="wrap"><article class="prose">%s</article></div>' % mdlite.render(markdown)
        trail = [("Home", "/"), ("Releases", "/releases/"), (rel["tag"], None)]
        article = {
            "@type": "BlogPosting",
            "@id": site.url(path) + "#article",
            "headline": title,
            "description": description,
            "url": site.url(path),
            "mainEntityOfPage": {"@type": "WebPage", "@id": site.url(path)},
            "datePublished": rel["date"],
            "dateModified": rel["date"],
            "inLanguage": "en",
            "image": "%s/assets/og/%s.png" % (site.base_url, slugify(rel["tag"])),
            "author": {"@id": "https://rumuze.com/#org"},
            "publisher": {"@id": "https://rumuze.com/#org"},
            "about": {"@id": site.url("/") + "#software"},
            "isPartOf": {"@id": site.url("/") + "#website"},
            "keywords": "sigilpack %s, agent skills, release notes" % rel["version"],
            "wordCount": len(mdlite.to_text(markdown).split()),
        }
        page_html = site.shell(
            path=path,
            title=title,
            description=description,
            body=body,
            og_type="article",
            og_slug=slugify(rel["tag"]),
            jsonld=[org, article, breadcrumb_list(site, trail)],
            trail=trail,
        )
        site.write("releases/%s/index.html" % rel["tag"], page_html)
        site.pages.append(
            {
                "path": path,
                "title": title,
                "description": description,
                "nav": "Releases",
                "order": 90,
                "lastmod": iso_date(rel["date"]),
            }
        )
        cards.append(
            '<li class="release-item">'
            '<p class="release-meta"><span class="tag">%s</span>'
            '<time datetime="%s">%s</time><span>%s commits</span></p>'
            '<h2><a href="%s">%s</a></h2><p>%s</p></li>'
            % (
                esc(rel["tag"]),
                rel["date"],
                human_date(rel["date"]),
                fmt(len(rel["commits"])),
                site.href(path),
                esc(title),
                esc(release_teaser(rel)),
            )
        )

    items = "\n".join(cards) if cards else "<li>No releases yet.</li>"
    index_html = render_template(
        "releases.html",
        dict(site.facts, items=items, repo=REPO),
    )
    blocks = [org, website]
    if site.releases:
        blocks.append(
            {
                "@type": "CollectionPage",
                "@id": site.url("/releases/") + "#collection",
                "name": "sigilpack releases",
                "url": site.url("/releases/"),
                "inLanguage": "en",
                "hasPart": [
                    {
                        "@type": "BlogPosting",
                        "headline": release_title(rel),
                        "url": site.url("/releases/%s/" % rel["tag"]),
                        "datePublished": rel["date"],
                    }
                    for rel in site.releases
                ],
            }
        )
    page_html = site.shell(
        path="/releases/",
        title="sigilpack releases: every tag, with notes built from the tag",
        description="Every sigilpack release with an article generated from its git tag: what changed, the commits in the range, the cost numbers at that tag, and how to install that exact version.",
        body=index_html,
        jsonld=blocks + [breadcrumb_list(site, [("Home", "/"), ("Releases", None)])],
        trail=[("Home", "/"), ("Releases", None)],
    )
    site.write("releases/index.html", page_html)
    site.pages.append(
        {
            "path": "/releases/",
            "title": "sigilpack releases: every tag, with notes built from the tag",
            "description": "Every sigilpack release with an article generated from its git tag.",
            "nav": "Releases",
            "order": 6,
            "lastmod": iso_date(site.project["head_date"]),
        }
    )


def build_404(site):
    body = render_template("404.html", {"base": site.base})
    page_html = site.shell(
        path="/404.html",
        title="Page not found · sigilpack",
        description="That address does not match anything on this site.",
        body=body,
        og_slug="404",
        jsonld=[{"@type": "WebPage", "name": "Page not found", "inLanguage": "en"}],
    )
    site.write("404.html", page_html)


# -- assets ------------------------------------------------------------------

def build_assets(site):
    import og

    site.copy_tree(HERE / "static", site.out / "assets")
    shutil.copyfile(HERE / "static" / "favicon.svg", site.out / "favicon.svg")
    cards = [("home", "Portable agent skills", "One source tree per skill. Every host. Checked before it ships.")]
    for page in site.pages:
        if page["path"] in ("/", "/releases/") or page["path"].startswith("/releases/"):
            continue
        cards.append((slugify(page["path"]), "sigilpack", page["title"]))
    cards.append(("releases", "sigilpack releases", "Every release, with notes built from its tag"))
    cards.append(("404", "sigilpack", "Page not found"))
    for rel in site.releases:
        cards.append(
            (slugify(rel["tag"]), "Release %s" % rel["version"], release_title(rel))
        )
    for slug, kicker, title in cards:
        og.card(title, kicker, site.out / "assets" / "og" / ("%s.png" % slug))


# -- machine-readable files --------------------------------------------------

def build_seo(site):
    pages = [p for p in site.pages if p["path"] != "/404.html"]
    urls = []
    for page in pages:
        urls.append(
            "  <url><loc>%s</loc><lastmod>%s</lastmod><changefreq>weekly</changefreq>"
            "<priority>%s</priority></url>"
            % (
                esc(site.url(page["path"])),
                page["lastmod"],
                "1.0" if page["path"] == "/" else ("0.9" if page["path"].startswith("/releases/") else "0.7"),
            )
        )
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s\n</urlset>\n' % "\n".join(urls)
    )
    site.write("sitemap.xml", sitemap)
    site.write(
        "robots.txt",
        "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n" % site.base_url,
    )

    latest = site.releases[0] if site.releases else None
    entries = []
    for rel in site.releases:
        path = "/releases/%s/" % rel["tag"]
        summary = release_summary(rel)
        entries.append(
            " <entry>\n"
            "  <title>%s</title>\n"
            "  <link rel=\"alternate\" type=\"text/html\" href=\"%s\"/>\n"
            "  <id>%s</id>\n"
            "  <updated>%s</updated>\n"
            "  <published>%s</published>\n"
            "  <author><name>Rumuz</name><uri>https://rumuze.com</uri></author>\n"
            "  <summary>%s</summary>\n"
            "  <content type=\"html\">%s</content>\n"
            " </entry>"
            % (
                esc(release_title(rel)),
                esc(site.url(path)),
                esc(site.url(path)),
                rel["date"],
                rel["date"],
                esc(summary),
                esc(mdlite.render(release_markdown(rel, site))),
            )
        )
    feed = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<feed xmlns="http://www.w3.org/2005/Atom" xml:lang="en">\n'
        " <title>sigilpack releases</title>\n"
        " <subtitle>Portable agent skills: one source tree, emitted into every host's shape.</subtitle>\n"
        ' <link rel="self" type="application/atom+xml" href="%s/feed.xml"/>\n'
        ' <link rel="alternate" type="text/html" href="%s/releases/"/>\n'
        " <id>%s/releases/</id>\n"
        " <updated>%s</updated>\n"
        " <author><name>Rumuz</name><uri>https://rumuze.com</uri></author>\n"
        "%s\n</feed>\n"
        % (
            site.base_url,
            site.base_url,
            site.base_url,
            latest["date"] if latest else site.project["head_date"],
            "\n".join(entries),
        )
    )
    site.write("feed.xml", feed)

    lines = [
        "# sigilpack",
        "",
        "> %s" % site.project["project"]["tagline"],
        "",
        "sigilpack is a Python command-line tool that keeps a library of agent skills in one source "
        "format and emits it into the shape each host loads. It validates the source, the plugin layer "
        "and every emitted artefact before anything ships, installs entries into a host's skill "
        "directory with a reversible manifest, and reports what a machine is missing.",
        "",
        "- Repository: %s" % REPO,
        "- Package: https://pypi.org/project/sigilpack/ (`pip install sigilpack`)",
        "- Licence: Apache-2.0",
        "- Python: %s or newer, no dependencies" % site.facts["python_floor"],
        "- Entries: %s (two core skills, twelve in the rumuze-sec-team pack)" % site.facts["entries"],
        "- Host targets: %s (claude-code, codex, antigravity, gemini-cli, agents)" % site.facts["targets"],
        "- Skill catalog: %s to %s characters, %s to %s tokens at four characters per token"
        % (site.facts["catalog_min"], site.facts["catalog_max"], site.facts["tokens_min"], site.facts["tokens_max"]),
        "- Measured pass rates: %s of %s entries" % (site.facts["measured"], site.facts["entries"]),
        "",
        "## Docs",
        "",
    ]
    for page in pages:
        if page["path"].startswith("/releases/") and page["path"] != "/releases/":
            continue
        lines.append("- [%s](%s): %s" % (page["title"], site.url(page["path"]), page["description"]))
    lines += ["", "## Releases", ""]
    for rel in site.releases:
        lines.append(
            "- [%s](%s) (%s): %s"
            % (release_title(rel), site.url("/releases/%s/" % rel["tag"]), iso_date(rel["date"]), release_summary(rel))
        )
    lines += [
        "",
        "## Optional",
        "",
        "- [llms-full.txt](%s/llms-full.txt): every page on this site as plain Markdown" % site.base_url,
        "- [releases.json](%s/releases.json): the release list as JSON" % site.base_url,
        "- [ai/index.json](%s/ai/index.json): project facts, entries, targets and releases as one object" % site.base_url,
        "- [SPEC.md](%s/blob/main/SPEC.md): the source format the validator enforces" % REPO,
        "- [SECURITY.md](%s/blob/main/SECURITY.md): what the permission model does and does not guarantee" % REPO,
        "",
    ]
    site.write("llms.txt", "\n".join(lines))

    full = ["# sigilpack, in full", "", "Generated from the repository. Every page below is also a web page; this file is the same text without the markup.", ""]
    for source in sorted((HERE / "content" / LANG).glob("*.md")):
        meta, body = read_page(source)
        full.append("---")
        full.append("")
        full.append("Source: %s" % site.url(meta["path"]))
        full.append("")
        full.append(fill(body, site.facts).strip())
        full.append("")
    for rel in site.releases:
        full.append("---")
        full.append("")
        full.append("Source: %s" % site.url("/releases/%s/" % rel["tag"]))
        full.append("")
        full.append(release_markdown(rel, site).strip())
        full.append("")
    site.write("llms-full.txt", "\n".join(full))

    index = {
        "name": "sigilpack",
        "version": latest["version"] if latest else "",
        "description": site.project["pyproject"]["description"],
        "tagline": site.project["project"]["tagline"],
        "license": "Apache-2.0",
        "repository": REPO,
        "package": "https://pypi.org/project/sigilpack/",
        "install": "pip install sigilpack",
        "python": site.project["pyproject"]["requires_python"],
        "commands": ["doctor", "install", "uninstall", "list", "show", "validate", "emit", "measure", "bench", "test"],
        "entries": [
            {"name": e["name"], "description": e["description"], "pack": e["pack"]}
            for e in site.project["entries"]
        ],
        "targets": site.project["targets"],
        "numbers": {
            "entries": site.project["cost"]["entries"],
            "targets": site.project["cost"]["targets"],
            "catalog_chars_min": site.project["cost"]["catalog_min"],
            "catalog_chars_max": site.project["cost"]["catalog_max"],
            "measured_pass_rates": site.project["cost"]["measured"],
        },
        "releases": [
            {
                "version": rel["version"],
                "tag": rel["tag"],
                "date": rel["date"],
                "url": site.url("/releases/%s/" % rel["tag"]),
                "commits": len(rel["commits"]),
                "pypi": "https://pypi.org/project/sigilpack/%s/" % rel["version"],
            }
            for rel in site.releases
        ],
        "pages": [
            {"url": site.url(p["path"]), "title": p["title"], "description": p["description"]}
            for p in pages
        ],
    }
    site.write("ai/index.json", json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    site.write(
        "releases.json",
        json.dumps(
            [
                {
                    "version": rel["version"],
                    "tag": rel["tag"],
                    "date": rel["date"],
                    "title": release_title(rel),
                    "summary": release_summary(rel),
                    "url": site.url("/releases/%s/" % rel["tag"]),
                    "commits": len(rel["commits"]),
                    "entries": (rel["numbers"] or {}).get("entries", 0),
                    "targets": (rel["numbers"] or {}).get("targets", 0),
                }
                for rel in site.releases
            ],
            indent=2,
        )
        + "\n",
    )


def build(base_url, out):
    if Path(out).exists():
        shutil.rmtree(out)
    site = Site(base_url, out)
    site.out.mkdir(parents=True, exist_ok=True)
    build_content_pages(site)
    build_release_pages(site)
    build_404(site)
    build_seo(site)
    build_assets(site)
    return site


def main(argv=None):
    parser = argparse.ArgumentParser(description="Build the sigilpack website.")
    parser.add_argument("--out", default=str(ROOT / "_site"), help="output directory")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL, help="public origin, including any sub-path")
    parser.add_argument("--check", action="store_true", help="verify the output after building")
    args = parser.parse_args(argv)

    site = build(args.base_url, args.out)
    print(
        "built %s pages and %s release articles into %s"
        % (len(site.pages) - len(site.releases), len(site.releases), args.out)
    )
    if args.check:
        import checks

        problems = checks.run(Path(args.out), site.base_url)
        if problems:
            for problem in problems:
                print("FAIL %s" % problem)
            return 1
        print("checks passed: links, titles, descriptions, headings, structured data, sitemap, feed, contrast")
    return 0


if __name__ == "__main__":
    sys.exit(main())
