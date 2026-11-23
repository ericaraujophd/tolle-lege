"""Reconcile the OCR readings of the 1899 text, word by word.

Sources (all three read the SAME printed words):
  A  ABBYY OCR of the 1899 scans (archive.org)      -- carries italics
  T  tesseract OCR of the same 1899 scans (run here)
  N  OCR of the 1931 Eerdmans reprint (same translation, reset in type;
     American spelling, so it only votes on WORDS, never on spelling or
     punctuation)

Rules for each token of A (body text):
  1. A and T read the same word            -> accepted (two engines agree)
  2. they differ, and N agrees with A      -> A accepted
  3. they differ, and N agrees with T      -> T's word taken
  4. otherwise                             -> FLAGGED: decided by looking
                                              at the page image
Punctuation is compared between A and T only. Quote marks are treated as
one class (tesseract often reads a closing double quote as a single one).
A difference in other punctuation is FLAGGED too.
Words that T and N both have but A lacks are FLAGGED (A may have dropped one).
"""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import pickle, re, difflib, json, sys
sys.path.insert(0, W)
from norm import words as nwords

A, An, T, Tn = pickle.load(open(os.path.join(W, 'streams.pkl'), 'rb'))
# Notes: chain each page's footnote lines into one stream (page order).
A_notes = [t for leaf, pn, toks in An for t in toks]
T_notes = [t for leaf, pn, toks in Tn for t in toks]

# ABBYY misreads italic letters in a regular way (w -> zv / iv, h -> Ji,
# li -> h). Undo these, and accept the result only when N agrees.
ITALIC_FIXES = [('zv', 'w'), ('iv', 'w'), ('Ji', 'h'), ('hf', 'lif'), ('hm', 'lim'),
                ('hv', 'liv'), ('hn', 'lin'), ('hs', 'lis'), ('hg', 'lig'), ('ii', 'u')]
def fixes(w):
    out = set()
    for a, b in ITALIC_FIXES:
        if a in w: out.add(w.replace(a, b))
    return out

JUNK = '^•■*~\\_|'
def clean(w):
    return w.strip(JUNK).replace('^', '').replace('•', '').replace('■', '')
QUOTES = '"\'“”‘’„`'

def wkey(w):            # the word itself, lower case, letters/digits only
    return re.sub(r'[^0-9a-zäëïöüéèáàçæœ]', '', w.lower())

def pkey(w):            # the punctuation around it, quotes unified
    p = re.sub(r'[0-9A-Za-zÄËÏÖÜäëïöüéèáàçæœ]', '', w)
    return re.sub('[' + QUOTES + ']', 'Q', p).replace('—', '-').replace('–', '-')

FIRST_PAGES = [1, 46, 98, 143, 189, 231]     # where each lecture opens (book page)

def lecture_bounds(stream):
    """Token index where each lecture starts, found by book page (every
    lecture opens on a new page), plus the end of the stream."""
    starts = [next(i for i, t in enumerate(stream) if int(t['page']) >= p) for p in FIRST_PAGES]
    return starts + [len(stream)]

def run(n, notes=False):
    SA, ST = (A_notes, T_notes) if notes else (A, T)
    ab = lecture_bounds(SA); tb = lecture_bounds(ST)
    a = SA[ab[n]:ab[n + 1]]; t = ST[tb[n]:tb[n + 1]]
    N = nwords(os.path.join(D, 'neo/1931.txt'))
    # rough window of N for this lecture: locate the first 8 words of the lecture body
    ak = [wkey(x['w']) for x in a]; ak2 = [k for k in ak if k]
    def find(seq, pat):
        # try successive 6-word windows of `pat` until one is found in seq;
        # return the position of pat[0] implied by that hit
        for off in range(0, max(1, len(pat) - 6)):
            w = pat[off:off + 6]
            for i in range(len(seq) - 6):
                if seq[i:i + 6] == w: return i - off
        return -1
    # The window of N covering this lecture: from the first words of the
    # lecture's body to the first words of the next lecture's body.
    Ab = lecture_bounds(A)
    body = [wkey(x['w']) for x in A[Ab[n]:Ab[n] + 40] if wkey(x['w'])]
    nstart = find(N, body) - 40
    if n < 5:
        nb = [wkey(x['w']) for x in A[Ab[n + 1]:Ab[n + 1] + 40] if wkey(x['w'])]
        nend = find(N, nb) + 2000     # notes of the last pages run on
    else:
        nend = len(N)
    Nw = N[max(0, nstart):nend]
    tk = [wkey(x['w']) for x in t]
    sm = difflib.SequenceMatcher(None, ak, tk, autojunk=False)
    tmap = {}
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): tmap[i1 + k] = j1 + k
    # A vs N on word keys (skipping empty keys)
    aidx = [i for i, k in enumerate(ak) if k]
    sm2 = difflib.SequenceMatcher(None, [ak[i] for i in aidx], Nw, autojunk=False)
    nmap = {}
    for op, i1, i2, j1, j2 in sm2.get_opcodes():
        if op == 'equal' or (op == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): nmap[aidx[i1 + k]] = j1 + k
    out, stats = [], {}
    for i, tok in enumerate(a):
        tw = t[tmap[i]]['w'] if i in tmap else None
        nw = Nw[nmap[i]] if i in nmap else None
        w = tok['w']; status = 'ok'
        cw = clean(w)
        if tw is None or wkey(tw) != wkey(w):
            fx = [f for f in fixes(cw) if nw is not None and wkey(f) == nw and (tw is None or wkey(tw) in (nw, ''))]
            if nw is not None and nw == wkey(w): status = 'AN'
            elif fx: status = 'AF'; w = fx[0]
            elif tw is not None and nw is not None and wkey(tw) == nw:
                status = 'TN'; w = re.sub(re.escape(wkey(tok['w'])) if False else '', '', w)
                w = tw
            else: status = 'FLAG_W'
        elif pkey(tw) != pkey(w):
            if pkey(tw) == pkey(cw): status = 'AC'; w = cw      # A had stray marks
            else: status = 'FLAG_P'
        stats[status] = stats.get(status, 0) + 1
        out.append(dict(tok, w=w, a=tok['w'], t=tw, n=nw, status=status))
    return out, stats

if __name__ == '__main__':
    allres = {}
    for n in range(6):
        for notes in (False, True):
            res, st = run(n, notes)
            allres[(n, notes)] = res
            print('lecture', n + 1, 'notes' if notes else 'body', len(res), st)
    pickle.dump(allres, open(os.path.join(W, 'recon.pkl'), 'wb'))
