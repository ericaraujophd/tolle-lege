# Kuyper, Stone Lectures (1899 text): how the text was made

Nos. 05-10 print Abraham Kuyper's six Stone Lectures (Princeton, October
1898) in the English of the first edition, *Calvinism: Six Stone-lectures*
(Höveker & Wormser / Fleming H. Revell, 1899). Published in 1899, by an
author who died in 1920, with no translator named: public domain.

No clean transcription of the 1899 text existed (CCEL has page images only;
archive.org's text is raw OCR; ebooks online come from the 1931 Eerdmans
reprint, which Americanised the spelling and added editor's notes). So the
text was rebuilt here.

## Method

1. `fetch.sh` downloads the scans of the 1899 edition (archive.org,
   Princeton Theological Seminary copy), archive.org's ABBYY OCR, and the
   1931 reprint (neocalvinism.org), into `download/` (not committed).
   It also runs tesseract on every page: a second, independent OCR.
2. `abbyy_parse.py`, `streams.py`: both OCRs become streams of words, with
   running heads dropped, footnotes (smaller type) separated, line-end
   hyphens joined, paragraph starts found by their indent, and ABBYY's
   italics kept letter by letter.
3. `reconcile.py`: every word is voted on. ABBYY and tesseract agree: kept.
   They disagree: the 1931 reprint breaks the tie (on words only, never on
   spelling). Otherwise the word is FLAGGED.
4. `sheets.py` puts every flagged word on a contact sheet, cropped from the
   1899 page image; each was read by eye and the reading written in
   `decisions.txt` (1,009 flags).
5. `apply.py` builds the verified text (`out/lecture-N.json`): decisions,
   printer's errors corrected (listed in each booklet), hand transcriptions
   of the long footnotes (`manual/`), compound hyphens restored.
6. Checks after that: every word both engines read the same but the 1931
   text reads differently was reviewed (most are 1899 misprints, corrected
   and listed); rare words were checked against a word list and the scan.
7. `to_typst.py` writes each title's `content.typ` and `notes.typ`;
   `make_titles.py`, `intro_common.py` and `reflection_common.py` write the
   other title files.

Rerun from step 2: `python3 -I abbyy_parse.py download/abbyy.gz abbyy.pkl &&
python3 -I streams.py && python3 -I reconcile.py && python3 -I sheets.py
--flags-only && python3 -I apply.py && python3 -I to_typst.py`.
Needs `pip install pillow wordfreq pdfplumber` and tesseract.

The 1899 spelling, punctuation and wording are kept, including Kuyper's
non-native English; only clear misprints are corrected.
