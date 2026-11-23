#!/bin/bash
# fetch.sh -- download everything the pipeline reads into ./download/
# (about 120 MB; not committed). Then run the steps in README.md.
#
#   1899 edition, archive.org item "calvinismsixston00kuyp" (Princeton
#   Theological Seminary copy): page images, ABBYY OCR, page numbers.
#   1931 Eerdmans reprint (same translation), neocalvinism.org PDF: its OCR
#   is only used as a third vote on WORDS (see reconcile.py).
set -e
cd "$(dirname "$0")"
mkdir -p download/img download/tess download/neo
cd download
A=https://archive.org/download/calvinismsixston00kuyp/calvinismsixston00kuyp
curl -sSL -o abbyy.gz            "${A}_abbyy.gz"
curl -sSL -o page_numbers.json   "${A}_page_numbers.json"
curl -sSL -o img/jp2.zip         "${A}_jp2.zip" && (cd img && unzip -q jp2.zip && rm jp2.zip)
curl -sSL -o neo/1931.pdf "https://sources.neocalvinism.org/.full_pdfs/kuyper/LecturesOnCalvinism.pdf"
python3 -I -c "
import pdfplumber
p = pdfplumber.open('neo/1931.pdf')
open('neo/1931.txt', 'w').write('\n'.join(f'<<P{i}>>\n' + (pg.extract_text() or '') for i, pg in enumerate(p.pages)))"
# tesseract on every page (2-3 minutes with 8 jobs)
ls img/calvinismsixston00kuyp_jp2/*.jp2 | xargs -P 8 -n 1 ../ocr_page.sh
