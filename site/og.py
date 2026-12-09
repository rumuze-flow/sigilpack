"""Open Graph and social cards, drawn with Pillow at build time.

Each page gets a 1200x630 PNG built from its own title, so a shared link shows
the page it points at. The card is generated, never hand-exported, and the
build fails loudly when Pillow is missing instead of shipping a page with no
image.
"""

from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # pragma: no cover - the message is the point
    raise SystemExit(
        "site/og.py needs Pillow: pip install -r site/requirements.txt"
    )

W, H = 1200, 630
BG = (4, 16, 11)
INK = (233, 243, 237)
MUTED = (167, 187, 176)
BRAND = (95, 217, 174)
RULE = (30, 49, 40)

FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
]
FONT_REGULAR = [
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
]


def _font(candidates, size):
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    raise SystemExit("no usable font found; looked for %s" % ", ".join(candidates))


def _wrap(draw, text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=font) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def card(title, kicker, out_path, footer="sigilpack · rumuze-flow/sigilpack"):
    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)

    # A quiet frame: a brand rule at the top and a mark at the right.
    draw.rectangle([0, 0, W, 8], fill=BRAND)
    draw.rectangle([64, 56, 64 + 44, 56 + 3], fill=BRAND)

    kicker_font = _font(FONT_CANDIDATES, 26)
    draw.text((122, 46), kicker.upper(), font=kicker_font, fill=BRAND)

    size = 76
    body = None
    while size >= 44:
        font = _font(FONT_CANDIDATES, size)
        lines = _wrap(draw, title, font, W - 160)
        if len(lines) <= 3:
            body = (font, lines)
            break
        size -= 6
    if body is None:
        font = _font(FONT_CANDIDATES, 44)
        body = (font, _wrap(draw, title, font, W - 160)[:3])
    font, lines = body
    y = 150
    for line in lines:
        draw.text((64, y), line, font=font, fill=INK)
        y += int(size * 1.18)

    draw.line([(64, H - 108), (W - 64, H - 108)], fill=RULE, width=2)
    small = _font(FONT_REGULAR, 24)
    draw.text((64, H - 82), footer, font=small, fill=MUTED)
    mark_font = _font(FONT_CANDIDATES, 24)
    label = "rumuze-flow.github.io"
    draw.text((W - 64 - draw.textlength(label, font=mark_font), H - 82), label, font=mark_font, fill=MUTED)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, "PNG", optimize=True)
    return out_path
