# Permissions: pdf-documents

| What | Value |
| --- | --- |
| filesystem | read-write |
| network | false |
| exec | `python3 scripts/pdf_tool.py` |
| credentials | none |

## Runtime

- interpreter: python3
- packages: pypdf>=4.0, pdfplumber>=0.11, reportlab>=4.0
- system: none
- network: no
- notes: text, merge, split, rotate and info need pypdf alone; tables need pdfplumber; creating a PDF needs reportlab; OCR needs pdf2image plus poppler and tesseract, which are optional: without them the entry installs and everything except OCR works

## Justification

reads the input PDF and writes output files beside it; no network, no credentials

## Measurement

Unmeasured. This entry claims no saving until a with and without run exists.

- planned method: run five PDF tasks twice, once with the skill available and once without, and compare tool calls, wall time and answer quality
