#!/usr/bin/env python3
"""PDF operations behind one command. Each subcommand imports only what it needs."""
import argparse
import csv
import json
import sys
from pathlib import Path


ENTRY_DIR = Path(__file__).resolve().parent.parent


def declared_runtime():
    """The entry's own runtime declaration, read at startup so the tool and the selftest agree."""
    try:
        return json.loads((ENTRY_DIR / "skill.json").read_text(encoding="utf-8")).get("runtime", {})
    except (OSError, ValueError):
        return {}


RUNTIME = declared_runtime()
DEPENDENCY = 77
BAD_INPUT = 2


def fail(message, code):
    """One line on stderr, a documented exit code, never a traceback."""
    print(message, file=sys.stderr)
    raise SystemExit(code)


def install_hint(module):
    for spec in RUNTIME.get("packages") or []:
        dist = spec.split(">=")[0].split("<")[0].split("==")[0].split("!=")[0].split("[")[0].strip()
        if dist.lower() == module.lower():
            return f"install with: pip install {dist}"
    return f"install with: pip install {module}"


def need(mod, why, extra=""):
    try:
        return __import__(mod)
    except ImportError:
        fail(f"error: '{mod}' is not installed and is needed for {why}. {install_hint(mod)}{extra}",
             DEPENDENCY)


def pypdf():
    mod = need("pypdf", "text, info, merge, split and rotate")
    return mod.PdfReader, mod.PdfWriter


def readable(path, what="file"):
    target = Path(path)
    if not target.exists():
        fail(f"error: no {what} at {path}", BAD_INPUT)
    if not target.is_file():
        fail(f"error: {path} is not a file", BAD_INPUT)
    try:
        with target.open("rb") as handle:
            handle.read(1)
    except OSError as exc:
        fail(f"error: cannot read {path}: {exc.strerror or exc}", BAD_INPUT)
    return target


def reader_for(path):
    import logging

    readable(path, "PDF")
    PdfReader, _ = pypdf()
    logging.getLogger("pypdf").setLevel(logging.CRITICAL)
    try:
        return PdfReader(str(path))
    except Exception as exc:
        fail(f"error: {path} is not a readable PDF: {exc}", BAD_INPUT)


def page_indices(spec, total):
    if not spec:
        return list(range(total))
    picked = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = part.split("-", 1)
            picked.extend(range(int(start) - 1, int(end)))
        else:
            picked.append(int(part) - 1)
    bad = [i for i in picked if i < 0 or i >= total]
    if bad:
        sys.exit(f"error: page out of range, document has {total} pages")
    return picked


def cmd_info(args):
    reader = reader_for(args.file)
    print(f"pages: {len(reader.pages)}")
    print(f"encrypted: {reader.is_encrypted}")
    meta = reader.metadata or {}
    for key in ("/Title", "/Author", "/Creator", "/Producer"):
        if meta.get(key):
            print(f"{key[1:].lower()}: {meta[key]}")
    if args.fields:
        fields = reader.get_fields() or {}
        for name, spec in sorted(fields.items()):
            print(f"field: {name} type={spec.get('/FT')} value={spec.get('/V')}")
        if not fields:
            print("fields: none, this is a flat PDF")
    return 0


def cmd_text(args):
    reader = reader_for(args.file)
    pages = page_indices(args.pages, len(reader.pages))
    chunks = []
    for index in pages:
        chunks.append(f"--- page {index + 1} ---\n" + (reader.pages[index].extract_text() or ""))
    text = "\n".join(chunks)
    if args.out:
        try:
            Path(args.out).write_text(text, encoding="utf-8")
        except OSError as exc:
            fail(f"error: cannot write {args.out}: {exc.strerror or exc}", BAD_INPUT)
        print(f"wrote {args.out} ({len(text)} chars, {len(pages)} pages)")
    else:
        print(text)
    return 0


def cmd_tables(args):
    pdfplumber = need("pdfplumber", "table extraction")
    readable(args.file, "PDF")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    written = 0
    with pdfplumber.open(args.file) as pdf:
        for number, page in enumerate(pdf.pages, start=1):
            for index, table in enumerate(page.extract_tables(), start=1):
                path = out_dir / f"page{number:03d}-table{index}.csv"
                with path.open("w", newline="", encoding="utf-8") as fh:
                    writer = csv.writer(fh)
                    for row in table:
                        writer.writerow(["" if cell is None else cell for cell in row])
                print(f"wrote {path} ({len(table)} rows)")
                written += 1
    if not written:
        print("no tables found; try the text subcommand and read the page as text")
        return 2
    return 0


def cmd_merge(args):
    _, PdfWriter = pypdf()
    writer = PdfWriter()
    for path in args.inputs:
        reader = reader_for(path)
        for page in reader.pages:
            writer.add_page(page)
    try:
        with open(args.output, "wb") as fh:
            writer.write(fh)
    except OSError as exc:
        fail(f"error: cannot write {args.output}: {exc.strerror or exc}", BAD_INPUT)
    print(f"wrote {args.output} ({len(writer.pages)} pages from {len(args.inputs)} files)")
    return 0


def cmd_split(args):
    _, PdfWriter = pypdf()
    reader = reader_for(args.file)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    for index in page_indices(args.pages, len(reader.pages)):
        writer = PdfWriter()
        writer.add_page(reader.pages[index])
        path = out_dir / f"page{index + 1:03d}.pdf"
        with path.open("wb") as fh:
            writer.write(fh)
    print(f"wrote {len(list(out_dir.glob('page*.pdf')))} files to {out_dir}")
    return 0


def cmd_rotate(args):
    _, PdfWriter = pypdf()
    if args.degrees % 90:
        fail("error: degrees must be a multiple of 90", BAD_INPUT)
    reader = reader_for(args.file)
    targets = set(page_indices(args.pages, len(reader.pages)))
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        if index in targets:
            page.rotate(args.degrees)
        writer.add_page(page)
    try:
        with open(args.out, "wb") as fh:
            writer.write(fh)
    except OSError as exc:
        fail(f"error: cannot write {args.out}: {exc.strerror or exc}", BAD_INPUT)
    print(f"wrote {args.out} ({len(writer.pages)} pages, {len(targets)} rotated)")
    return 0


def cmd_create(args):
    need("reportlab", "creating a PDF")
    from reportlab.pdfgen import canvas

    readable(args.text_file, "text file")
    try:
        lines = Path(args.text_file).read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        fail(f"error: cannot read {args.text_file}: {exc.strerror or exc}", BAD_INPUT)
    try:
        doc = canvas.Canvas(args.output)
    except OSError as exc:
        fail(f"error: cannot write {args.output}: {exc.strerror or exc}", BAD_INPUT)
    width, height = doc._pagesize
    y = height - 72
    for line in lines:
        if y < 72:
            doc.showPage()
            y = height - 72
        doc.drawString(72, y, line[:110])
        y -= 14
    doc.save()
    print(f"wrote {args.output} ({len(lines)} lines)")
    return 0


def cmd_ocr(args):
    pdf2image = need("pdf2image", "OCR", ", and install poppler")
    pytesseract = need("pytesseract", "OCR text", ", and install tesseract")
    readable(args.file, "PDF")
    pages = None
    if args.pages:
        pages = [i + 1 for i in page_indices(args.pages, 10 ** 6)]
    images = pdf2image.convert_from_path(args.file, first_page=(pages[0] if pages else None),
                                         last_page=(pages[-1] if pages else None))
    text = "\n".join(pytesseract.image_to_string(image) for image in images)
    Path(args.out).write_text(text, encoding="utf-8")
    print(f"wrote {args.out} ({len(images)} pages, {len(text)} chars)")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="PDF operations, one command per job.")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("info", help="page count, metadata, form fields")
    p.add_argument("file")
    p.add_argument("--fields", action="store_true", help="list form field names and values")
    p.set_defaults(func=cmd_info)

    p = sub.add_parser("text", help="extract text")
    p.add_argument("file")
    p.add_argument("--pages", help="1-5 or 2,7,9")
    p.add_argument("--out")
    p.set_defaults(func=cmd_text)

    p = sub.add_parser("tables", help="extract tables to CSV")
    p.add_argument("file")
    p.add_argument("--out", default="tables")
    p.set_defaults(func=cmd_tables)

    p = sub.add_parser("merge", help="merge files in the order given")
    p.add_argument("output")
    p.add_argument("inputs", nargs="+")
    p.set_defaults(func=cmd_merge)

    p = sub.add_parser("split", help="one file per page")
    p.add_argument("file")
    p.add_argument("--pages")
    p.add_argument("--out", default="pages")
    p.set_defaults(func=cmd_split)

    p = sub.add_parser("rotate", help="rotate pages")
    p.add_argument("file")
    p.add_argument("--degrees", type=int, default=90)
    p.add_argument("--pages")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_rotate)

    p = sub.add_parser("create", help="make a PDF from a text file")
    p.add_argument("output")
    p.add_argument("text_file")
    p.set_defaults(func=cmd_create)

    p = sub.add_parser("ocr", help="OCR a scanned PDF")
    p.add_argument("file")
    p.add_argument("--pages")
    p.add_argument("--out", required=True)
    p.set_defaults(func=cmd_ocr)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
