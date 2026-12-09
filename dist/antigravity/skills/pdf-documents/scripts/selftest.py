#!/usr/bin/env python3
"""Report what this entry can do here. Exit 0 when the core works, 77 when it cannot run."""
import importlib
import sys
import tempfile
from pathlib import Path

REQUIRED = {"pypdf": "text, info, merge, split, rotate"}
OPTIONAL = {
    "pdfplumber": "tables",
    "reportlab": "create",
    "pdf2image": "ocr",
    "pytesseract": "ocr text",
}


def probe(name):
    try:
        importlib.import_module(name)
        return True
    except Exception:
        return False


def main():
    missing = []
    for mod, use in REQUIRED.items():
        ok = probe(mod)
        print(f"{'ok  ' if ok else 'MISS'} {mod:12} {use}")
        if not ok:
            missing.append(mod)
    for mod, use in OPTIONAL.items():
        ok = probe(mod)
        print(f"{'ok  ' if ok else 'none'} {mod:12} {use}")

    if missing:
        print("\nSKIP: core package missing: " + ", ".join(missing))
        print("install with: pip install pypdf")
        return 77

    from pypdf import PdfReader, PdfWriter

    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "smoke.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        with out.open("wb") as fh:
            writer.write(fh)
        pages = len(PdfReader(str(out)).pages)
        if pages != 1:
            print(f"\nFAIL: wrote 1 page, read back {pages}")
            return 1
    print("\nPASS: wrote and read back a one page PDF")
    return 0


if __name__ == "__main__":
    sys.exit(main())
