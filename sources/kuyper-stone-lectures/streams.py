"""Turn page OCR into token STREAMS for the 1899 edition.

Two independent OCRs of the same scans are used:
  A = ABBYY (archive.org's OCR): has italics, weaker on roman letters
  T = tesseract 5 (run here):    strong on roman letters, weak on italics
Each page's lines are split into BODY and NOTES by type size (footnotes are
set smaller), the running head at the top is dropped, and the body lines of
all pages are chained into one stream of tokens. A token remembers where it
came from (leaf = scan number, book page) and whether it was italic (A only).

End-of-line hyphens: "Revo-" + "lution" are joined into "Revolution". The
token remembers that it was joined (`joined`), so genuine compounds broken
at a line end (life-system) can be reviewed later.
"""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import json, re, pickle, sys
sys.path.insert(0, W)
from tess_parse import lines as tess_lines

PN = {p['leafNum']: p['pageNumber'] for p in
      json.load(open(os.path.join(D, 'page_numbers.json')))['pages']}
ABBYY = pickle.load(open(os.path.join(W, 'abbyy.pkl'), 'rb'))
TESS = os.path.join(D, 'tess', 'calvinismsixston00kuyp_%04d.tsv')

def leaves():
    """Scan numbers (file index) of the text pages and their book page.
    Book page 1 is scan 11 and the offset is constant through page 275
    (checked against the printed page numbers); page_numbers.json misses
    the unnumbered lecture openers, so it is not used for this."""
    return [(i, str(i - 10)) for i in range(11, 286)]

def is_head(line, idx):
    """The running head: first line, near the top, saying CALVINISM ...
    A lecture's opening page has no running head; its first line is
    "FIRST LECTURE." etc., which does not contain CALVINISM."""
    t = line['text']
    letters = [c for c in t if c.isalpha()]
    caps = sum(c.isupper() for c in letters) / max(1, len(letters))
    return idx <= 1 and line['y'] < 260 and caps > 0.7 and 'LECTURE' not in t.upper()

def split(lines, body_min):
    body, notes = [], []
    for k, l in enumerate(lines):
        if is_head(l, k):
            continue
        (body if (l['h'] == 0 or l['h'] >= body_min) else notes).append(l)
    return body, notes

def par_starts(lines):
    """Which lines start a paragraph? Paragraphs are marked by an INDENT:
    the first line starts about 1 em (~45 px in the scan) right of the
    page's text margin. The margin is the most common left edge on the page
    (odd and even pages differ, so it is computed per page)."""
    ls = [l.get('l') for l in lines if l.get('l') is not None]
    if not ls: return set()
    import collections
    margin = collections.Counter(round(x / 10) for x in ls).most_common(1)[0][0] * 10
    return {id(l) for l in lines if l.get('l') is not None and 30 < l['l'] - margin < 140}

def tokens_from_lines(lines, leaf, page, with_ital):
    """Split lines into tokens; join end-of-line hyphenation."""
    toks = []
    starts = par_starts(lines)
    for l in lines:
        first = True
        text = l['text']
        ital = l.get('ital')
        pos = 0
        for m in re.finditer(r'\S+', text):
            w = m.group()
            it = False; mask = None
            if with_ital and ital:
                flags = ital[m.start():m.end()]
                mask = ''.join('1' if f else '0' for f in flags)
                letters = [f for c, f in zip(w, flags) if c.isalpha()]
                it = bool(letters) and sum(letters) * 2 > len(letters)
            toks.append(dict(w=w, it=it, mask=mask, leaf=leaf, page=page, joined=False, eol=False,
                             y=l['y'], b=l.get('b', l['y'] + 60),
                             par=first and id(l) in starts))
            first = False
        if toks:
            toks[-1]['eol'] = True
    # join hyphenated line ends
    out = []
    for t in toks:
        if out and out[-1]['eol'] and re.search(r'[A-Za-z]-$', out[-1]['w']) and t['w'][:1].islower():
            p = out[-1]
            if p.get('mask') is not None and t.get('mask') is not None:
                p['mask'] = p['mask'][:-1] + t['mask']
            p['split'] = len(p['w']) - 1          # where the line-end hyphen was
            p['w'] = p['w'][:-1] + t['w']; p['joined'] = True; p['eol'] = t['eol']
            p['it'] = p['it'] or t['it']
            continue
        out.append(t)
    return out

def build():
    A_body, A_notes, T_body, T_notes = [], [], [], []
    for leaf, pn in leaves():
        if not pn or not pn.isdigit():
            continue
        ab, an = split(ABBYY[leaf], 29)
        tl = tess_lines(TESS % leaf)
        tb, tn = split(tl, 45)
        A_body += tokens_from_lines(ab, leaf, pn, True)
        A_notes.append((leaf, pn, tokens_from_lines(an, leaf, pn, True)))
        T_body += tokens_from_lines(tb, leaf, pn, False)
        T_notes.append((leaf, pn, tokens_from_lines(tn, leaf, pn, False)))
    return A_body, A_notes, T_body, T_notes

if __name__ == '__main__':
    s = build()
    pickle.dump(s, open(os.path.join(W, 'streams.pkl'), 'wb'))
    print([len(x) for x in s])
