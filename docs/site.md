# The website

The site at <https://rumuze-flow.github.io/sigilpack> is generated from this repository by `site/build.py` and deployed by `.github/workflows/pages.yml`. It has no separate source of truth: every fact on it is read from the tree, from the git tags, or from the files at a tag.

## What is generated and what is written

| Part | Where it comes from |
| --- | --- |
| Release index | `git tag`, newest first |
| One article per release | The changelog section at that tag, the commits in `prev..tag`, `measurements/cost.json` at the tag, and the diffstat of the range |
| Sitemap, `robots.txt`, Atom feed | The pages that were actually written |
| `llms.txt`, `llms-full.txt`, `ai/index.json`, `releases.json` | The same facts, in the shapes a machine reads |
| Open Graph cards | Drawn at build time from each page's title |
| JSON-LD | Generated per page: `SoftwareApplication`, `WebSite`, `Organization`, `BlogPosting` per release, `FAQPage` from the FAQ's own headings, `BreadcrumbList` |
| Prose pages | `site/content/en/*.md`, written by hand |
| Numbers inside that prose | `{{placeholders}}` filled from the tree at build time, and the build fails on a placeholder it cannot fill |

A release therefore needs no editing step. Tag it, and the next build publishes the index entry, the article, the feed item and the sitemap entry for it.

## Build it

```bash
python3 -m pip install -r site/requirements.txt   # Pillow, for the Open Graph cards
python3 site/build.py --out _site --check
python3 -m http.server -d _site 8000              # then open http://127.0.0.1:8000/sigilpack/
```

`--check` runs the checks in `site/checks.py` over the output: every internal link and anchor resolves, each page has one title and one description and one `h1`, no heading level is skipped, titles and descriptions are unique and within length, the canonical URL is absolute, every `og:image` exists, the JSON-LD parses and carries a type, the sitemap matches the pages that exist, the feed parses, and every colour pair in the stylesheet passes WCAG AA. CI runs the same command, so a page that breaks one of them fails the build.

For a preview at the root of a local server, pass the origin:

```bash
python3 site/build.py --out _site --base-url http://127.0.0.1:8000
```

## Adding a language

The build reads `site/content/<lang>/`, and the default is `en`. A second directory, `site/content/ar/`, with the same front matter and the same paths produces `/<lang>/…` pages and `hreflang` alternates. Nothing is half-translated today: the site ships English only, and the structure is there so that adding Arabic is a content job rather than a rewrite.

## What the site does not do

It does not claim a metric the repository cannot produce. There is no download count, no star count, no testimonial and no benchmark figure anywhere on it, because the repository has none of those. Where the repository says a thing is unmeasured, the site says so on the same page that shows the numbers.
