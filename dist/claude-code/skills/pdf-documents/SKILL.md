---
name: "pdf-documents"
description: "Read, extract, merge, split, rotate, fill or OCR PDF files. Use when a task involves a .pdf file, form filling, scanned pages, or producing a PDF. Not for editing a PDF's visual layout or for converting Office files."
license: "Apache-2.0"
compatibility: "python3; packages: pypdf>=4.0, pdfplumber>=0.11, reportlab>=4.0; system: poppler-utils (pdftoppm), OCR path only, tesseract, OCR path only; network: no"
metadata:
  sigilpack.version: "0.1.0"
  sigilpack.owner: "sigilpack"
  sigilpack.status: "draft"
  sigilpack.runtime: "python3 + 3 packages"
  sigilpack.permissions: "filesystem=read-write network=false exec=1 credentials=0"
  sigilpack.source: "sigilpack/skills/pdf-documents"
  sigilpack.measurement: "unmeasured, no benefit claimed"
  sigilpack.target: "claude-code"
---

# PDF documents

Work on PDF files with a script, not by pasting pages into the conversation. A 40 page PDF pasted into context costs more than every other step of the task combined, and the model still cannot merge two files by reading them.

## When to use it

The task names a `.pdf` file, asks for pages, tables or text out of one, asks to merge, split, rotate, fill a form, encrypt, or produce a PDF. A scanned page that needs searching.

## When not to use it

Editing the visual layout of a page, converting Office documents, or extracting content the user already gave you as text. Say so and stop rather than producing a worse PDF.

## The one entry point

Every operation goes through `scripts/pdf_tool.py`. Run it with `--help` when unsure. It imports only what the chosen subcommand needs, so a missing package fails on that one operation with a clear message instead of at load.

| Task | Command |
| --- | --- |
| page count, metadata, encryption, form fields | `python3 scripts/pdf_tool.py info in.pdf` |
| text out, optionally a page range | `python3 scripts/pdf_tool.py text in.pdf --pages 1-5` |
| tables out as CSV | `python3 scripts/pdf_tool.py tables in.pdf --out tables/` |
| merge, order as given | `python3 scripts/pdf_tool.py merge out.pdf a.pdf b.pdf` |
| split into one file per page | `python3 scripts/pdf_tool.py split in.pdf --out pages/` |
| rotate | `python3 scripts/pdf_tool.py rotate in.pdf --degrees 90 --out fixed.pdf` |
| make a PDF from text | `python3 scripts/pdf_tool.py create out.pdf notes.txt` |
| OCR a scan | `python3 scripts/pdf_tool.py ocr scan.pdf --out scan.txt` |

Print only what the next step needs. `text --pages 3` costs a page, `text` on a 300 page report costs the task.

## The operations that need more than a command

`references/operations.md` for encryption, image extraction, page ranges by content, and table cleanup that needs a second pass.

`references/forms.md` for filling a form: list the fields, fill by field name, then render the result to an image and look at it before saying it is done.

## When a package is missing

Run the check first: `python3 scripts/selftest.py`. It reports what is installed and exits 77 when the core package is absent. If a package is missing, say which operation needs it and what to install. Do not rewrite the operation by hand, and do not report the task as done.

## Done means

The output file exists, its page count and size are what you expected, and for a form the rendered image shows the values in the right fields. State the output path and the page count in the answer.
