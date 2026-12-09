"""A small Markdown renderer, enough for this site and nothing more.

The site has no dependencies on purpose: it builds with a bare interpreter, the
same way the CLI runs. This module covers the subset the pages use -- headings,
paragraphs, flat lists, tables, fenced code, blockquotes, rules, and inline
code, bold, italic and links. Anything outside the subset renders as plain
text, which is the safe failure for a page nobody has checked.

The tests in `tests/test_site.py` assert the subset's behaviour, so a change here that
breaks rendering fails the build.
"""

import html
import re

_SENTINEL = "\x00"
_ESCAPABLE = r"\\`*_{}\[\]()#+\-.!|>~"


def slug(text):
    """A stable id for a heading, so pages can link to a section."""
    plain = re.sub(r"<[^>]+>", "", text)
    plain = re.sub(r"[^\w\s-]", "", plain.lower(), flags=re.UNICODE).strip()
    return re.sub(r"[\s_]+", "-", plain) or "section"


def _stash(store, value):
    store.append(value)
    return "%s%d%s" % (_SENTINEL, len(store) - 1, _SENTINEL)


def inline(text):
    """Inline Markdown for one run of text. HTML in the source is escaped."""
    out = html.escape(text, quote=False)
    store = []
    # Backslash escapes are literal: protect them before anything else runs.
    out = re.sub(
        r"\\([%s])" % _ESCAPABLE,
        lambda m: _stash(store, m.group(1)),
        out,
    )
    out = re.sub(r"`([^`]+)`", lambda m: _stash(store, "<code>%s</code>" % m.group(1)), out)
    out = re.sub(
        r"\[([^\]]+)\]\(([^)\s]+)\)",
        lambda m: _stash(store, '<a href="%s">%s</a>' % (m.group(2), m.group(1))),
        out,
    )
    out = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"(?<![*\w])\*([^*]+)\*(?![*\w])", r"<em>\1</em>", out)
    while _SENTINEL in out:
        out = re.sub(
            _SENTINEL + r"(\d+)" + _SENTINEL,
            lambda m: store[int(m.group(1))],
            out,
        )
    return out


_TABLE_SEP = re.compile(r"^\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?$")
_UL = re.compile(r"^\s*[-*]\s+(.*)$")
_OL = re.compile(r"^\s*(\d+)\.\s+(.*)$")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
_FENCE = re.compile(r"^```\s*([A-Za-z0-9_+-]*)\s*$")


def _split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def render(text):
    """Render a Markdown document to an HTML fragment."""
    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    para = []
    i = 0
    n = len(lines)

    def flush_para():
        if para:
            out.append("<p>%s</p>" % inline(" ".join(para).strip()))
            para.clear()

    while i < n:
        line = lines[i]

        if not line.strip():
            flush_para()
            i += 1
            continue

        # An HTML block passes through untouched, the way Markdown does it.
        if line.lstrip().startswith("<") and not para:
            block = []
            while i < n and lines[i].strip():
                block.append(lines[i])
                i += 1
            out.append("\n".join(block))
            continue

        fence = _FENCE.match(line)
        if fence:
            flush_para()
            lang = fence.group(1)
            i += 1
            body = []
            while i < n and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            i += 1  # closing fence
            cls = ' class="language-%s"' % lang if lang else ""
            out.append(
                "<pre><code%s>%s</code></pre>"
                % (cls, html.escape("\n".join(body), quote=False))
            )
            continue

        heading = _HEADING.match(line)
        if heading:
            flush_para()
            level = len(heading.group(1))
            content = inline(heading.group(2))
            out.append(
                '<h%d id="%s">%s</h%d>' % (level, slug(content), content, level)
            )
            i += 1
            continue

        if re.match(r"^\s*(---|\*\*\*|___)\s*$", line):
            flush_para()
            out.append("<hr>")
            i += 1
            continue

        if line.startswith(">"):
            flush_para()
            quote = []
            while i < n and lines[i].startswith(">"):
                quote.append(lines[i].lstrip(">").strip())
                i += 1
            out.append("<blockquote><p>%s</p></blockquote>" % inline(" ".join(quote)))
            continue

        if line.lstrip().startswith("|") and i + 1 < n and _TABLE_SEP.match(lines[i + 1].strip()):
            flush_para()
            header = _split_row(line)
            i += 2
            rows = []
            while i < n and lines[i].lstrip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            head = "".join("<th scope=\"col\">%s</th>" % inline(c) for c in header)
            body = "".join(
                "<tr>%s</tr>" % "".join("<td>%s</td>" % inline(c) for c in row)
                for row in rows
            )
            out.append(
                '<div class="table-wrap"><table><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>'
                % (head, body)
            )
            continue

        if _UL.match(line) or _OL.match(line):
            flush_para()
            ordered = bool(_OL.match(line))
            items = []
            pattern = _OL if ordered else _UL
            while i < n and pattern.match(lines[i]):
                m = pattern.match(lines[i])
                items.append(m.group(2) if ordered else m.group(1))
                i += 1
                # A continuation line is indented and not a new item.
                while (
                    i < n
                    and lines[i].strip()
                    and not pattern.match(lines[i])
                    and lines[i].startswith("  ")
                ):
                    items[-1] += " " + lines[i].strip()
                    i += 1
            tag = "ol" if ordered else "ul"
            out.append(
                "<%s>%s</%s>"
                % (tag, "".join("<li>%s</li>" % inline(it) for it in items), tag)
            )
            continue

        para.append(line.strip())
        i += 1

    flush_para()
    return "\n".join(out)


def to_text(text):
    """Plain text of a Markdown document, for meta descriptions and feeds."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"^#{1,6}\s+", "", text, flags=re.M)
    text = re.sub(r"[*_`>]", "", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()
