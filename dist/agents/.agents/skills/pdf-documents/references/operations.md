# Operations that need more than one command

## Encryption and permissions

`pypdf` writes encryption with `writer.encrypt(user_password, owner_password=..., algorithm="AES-256")`. Decrypting needs the password, which the skill never asks for or stores: the user supplies it for the run.

## Extracting images

Iterate `page.images` on a `pdfplumber` page and write each `image["stream"]` to a file named after the page and index. Check the byte count before declaring success; a zero byte image is the usual failure.

## Page ranges by content

When the range is not known in advance, run `text --pages` over the first two pages to find the section heading, then compute the range and run again. Two small reads beat one large one.

## Table cleanup

`pdfplumber` returns rows with `None` where the grid has gaps. Drop fully empty rows, then check column count per row and print the rows that disagree before writing the CSV. A table with ragged columns is usually two tables on one page.

## Page count sanity

After any write, reopen the output and compare page count with what was requested. A merge that silently dropped a file still exits 0.

## Large files

Above 200 pages, work page ranges and write intermediate files under a temporary directory, then merge at the end. Keep the per call output under a screen.
