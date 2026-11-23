"""Normalise a raw text dump to a word list for comparison.
Joins end-of-line hyphenation, lowercases, strips punctuation.
`start`/`end` are matched AFTER normalisation (lowercase, single spaces)."""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import re
def words(path, start=None, end=None):
    t = open(path, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<<P\d+>>', ' ', t)
    t = re.sub(r'-\s*\n\s*', '', t)
    t = t.replace('—', ' ').lower()
    t = re.sub(r"[^a-z0-9äëïöüéèáàçæœ ]+", ' ', t)
    t = ' '.join(t.split())
    if start: t = t[t.find(start):]
    if end and end in t: t = t[:t.find(end)]
    return t.split()
