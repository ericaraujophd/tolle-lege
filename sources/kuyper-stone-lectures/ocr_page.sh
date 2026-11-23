#!/bin/bash
# OCR one page image with tesseract: jp2 -> greyscale png -> tsv (word boxes + confidences)
f="$1"; b=$(basename "$f" .jp2); out="$(dirname "$0")"/download/tess/$b
[ -s "$out.tsv" ] && exit 0
python3 -I -c "from PIL import Image;import sys;Image.open(sys.argv[1]).convert('L').save(sys.argv[2])" "$f" /tmp/$b.png
tesseract /tmp/$b.png "$out" -l eng --psm 3 tsv >/dev/null 2>&1
rm -f /tmp/$b.png
