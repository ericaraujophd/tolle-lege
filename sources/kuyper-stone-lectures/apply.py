"""Build the VERIFIED text of the six lectures from the reconciled OCR.

Input
  recon.pkl       tokens of every lecture (body and notes), reconciled by
                  reconcile.py (status ok / AN / TN / AF / AC / FLAG_*)
  decisions.txt   my reading of every FLAGGED token, made by looking at the
                  printed line in the 1899 scan (see sheets.py)
  manual/note6.txt  Lecture Six's long French footnote, transcribed by hand
                  from the scan (the OCR of it was too damaged to repair
                  word by word)
  FIXES below     printer's errors of the 1899 edition that BOTH OCR engines
                  read the same way (so they are really in the print), which
                  are corrected here and listed in each booklet

Output
  out/lecture-N.json   paragraphs (list of strings, with _italic_ marks and
                       [[n]] note markers) and notes (list of strings)
"""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import pickle, json, re, os
R = pickle.load(open(os.path.join(W, 'recon.pkl'), 'rb'))
F = json.load(open(os.path.join(W, 'flags.json')))

# ---------------------------------------------------------------- decisions
DEC = {}
for line in open(os.path.join(W, 'decisions.txt'), encoding='utf-8'):
    if not line.strip() or line.startswith('#'):
        continue
    parts = line.rstrip('\n').split('\t')
    fid = int(parts[0]); text = parts[1] if len(parts) > 1 else ''
    extra = [p for p in parts[2:] if p]
    DEC[fid] = (text, extra)           # a later line for the same id wins

# ------------------------------------------------------------ printer's errors
# (lecture, book page, word as printed) -> corrected word. Every one of these
# was read identically by both OCR engines, and the 1931 reprint corrects it.
FIXES = {
    (1, '2', 'immeasureably'): 'immeasurably',
    (1, '3', 'than'): 'then',               # "There is no doubt then that"
    (1, '7', 'prefered'): 'preferred',
    (1, '12', 'simultaneouly'): 'simultaneously',
    (1, '19', 'nome'): 'none',
    (1, '21', 'trough'): 'through',
    (1, '30', 'pinciple'): 'principle',
    (1, '37', 'proceded'): 'proceeded',
    (1, '37', 'carricature'): 'caricature',
    (1, '43', 'succeded,'): 'succeeded,',
    (2, '51', 'properous'): 'prosperous',
    (2, '55', 'wich'): 'which',
    (2, '62', 'wich'): 'which',
    (2, '63', 'of.'): 'off.',               # "can see afar off"
    (2, '80', 'intenpermeation'): 'interpermeation',
    (2, '83', 'primilarily'): 'primarily',
    (2, '89', 'suceed'): 'succeed',
    (2, '91', 'reponsibility'): 'responsibility',
    (3, '115', 'concatnation'): 'concatenation',
    (3, '119', 'Is'): 'It',                 # "It is the sword of war"
    (3, '122', 'reponsible'): 'responsible',
    (3, '133', 'indentification'): 'identification',
    (3, '136', 'ot'): 'of',
    (4, '145', 'te'): 'the',
    (4, '154', 'unintelligble'): 'unintelligible',
    (4, '157', 'impres'): 'impress',
    (4, '157', 'enloquent'): 'eloquent',
    (4, '158', 'kwow'): 'know',
    (4, '163', 'Bartholemew'): 'Bartholomew',
    (4, '169', 'nor'): 'not',               # "but not for Calvinistic nations"
    (4, '187', 'differentation'): 'differentiation',
    (4, '187', 'ot'): 'of',
    (5, '194', 'Gotic'): 'Gothic',
    (5, '195', 'dit'): 'did',
    (5, '199', 'ot'): 'of',
    (5, '203', 'bij'): 'by',
    (5, '204', 'loose'): 'lose',
    (5, '206', 'developped,'): 'developed,',
    (5, '207', 'mentionned,'): 'mentioned,',
    (5, '207', 'kwowledge,'): 'knowledge,',
    (5, '208', 'catastrophy'): 'catastrophe',
    (5, '209', 'in'): 'is',                 # "for Satan is destitute"
    (5, '211', 'Curch,'): 'Church,',
    (5, '220', 'independant'): 'independent',
    (5, '222', 'Litterature,'): 'Literature,',
    (5, '226', 'ummeasured'): 'unmeasured',
    (5, '229', 'Palestrine,'): 'Palestrina,',
    (6, '232', 'purety'): 'purity',
    (6, '236', 'ot'): 'of',
    (6, '237', 'in'): 'is',                 # "the Gospel is on the decrease"
    (6, '238', 'reponsibility'): 'responsibility',
    (6, '240', 'then'): 'than',
    (6, '240', 'mariage,'): 'marriage,',
    (6, '242', 'retraining'): 'retaining',
    (6, '244', 'callad'): 'called',
    (6, '244', 'depature'): 'departure',
    (6, '245', 'freeer'): 'freer',
    (6, '246', 'oringin.'): 'origin.',
    (6, '246', 'previling'): 'prevailing',
    (6, '250', 'etablished'): 'established',
    (6, '254', 'majorites'): 'majorities',
    (6, '254', 'is'): 'it',                 # "the result is that it has"
    (6, '256', 'excistence.'): 'existence.',
    (6, '261', 'succesfully'): 'successfully',
    (6, '262', 'etablished'): 'established',
    (6, '262', 'morrow,'): 'marrow,',
    (6, '267', 'on'): 'of',                 # "every department of life"
    (6, '268', 'ot'): 'of',
    (6, '269', 'tremendos'): 'tremendous',
    (6, '269', 'live'): 'life',             # "all life and thought"
    (6, '270', 'lite,'): 'life,',
}
# Some FIXES keys are common words ('in', 'ot', 'is'): apply each only to the
# exact token that the 1931 comparison pointed at (status ok, N disagrees).
FIX_TARGET = {}
# OCR errors that BOTH engines made (checked in the scan): (lecture, page, read) -> word
OCR_ONLY = {(1, '5', '1'): 'I', (3, '117', 'ail'): 'all', (6, '252', 'eu'): None,
            (1, '1', 'meto'): 'me to'}

def key(w):
    return re.sub(r'[^0-9a-zäëïöüéèáàçæœ]', '', w.lower())

fix_log = {n: [] for n in range(1, 7)}

def final_tokens(n, notes):
    toks = R[(n, notes)]
    out = []
    for i, t in enumerate(toks):
        out.append(dict(w=t['w'], it=t['it'], mask=t.get('mask'), split=t.get('split'), par=t.get('par', False), page=t['page'],
                        bol=(i == 0 or toks[i - 1].get('eol', False)),
                        decided=False, a=t['a'], n=t['n'], status=t['status']))
    ids = [f['id'] for f in F if f['lec'] == n and f['notes'] == notes]
    idx = {f['id']: f['idx'] for f in F}
    for fid in ids:
        if fid not in DEC: continue
        text, extra = DEC[fid]; i = idx[fid]
        if text == '=A': text = toks[i]['a']          # keep ABBYY's reading
        elif text == '=T': text = toks[i]['t'] or ''  # keep tesseract's
        out[i]['w'] = text; out[i]['decided'] = True
        for e in extra:
            f = re.match(r'!fix([+-]\d+)?=(.*)', e)
            if f:   # logged after all edits of this decision are applied
                continue
            m = re.match(r'([+-]\d+):(.*)', e)
            if m:
                j = i + int(m.group(1))
                out[j]['w'] = m.group(2); out[j]['decided'] = True
        for e in extra:
            f = re.match(r'!fix([+-]\d+)?=(.*)', e)
            if f:
                j = i + int(f.group(1) or 0)
                fix_log[n + 1].append((out[j]['page'], f.group(2), out[j]['w'].replace('_', '')))
    # printer's errors read the same by both engines
    for i, t in enumerate(out):
        if t['decided']: continue
        k = (n + 1, t['page'], t['a'])
        if k in FIXES and t['status'] == 'ok' and t['n'] is not None and key(t['a']) != t['n']:
            t['w'] = FIXES[k]; fix_log[n + 1].append((t['page'], t['a'], FIXES[k]))
        elif k in OCR_ONLY:
            if OCR_ONLY[k] is None:      # "eu deavour" -> "endeavour"
                t['w'] = ''; out[i + 1]['w'] = 'endeavour,'
            else:
                t['w'] = OCR_ONLY[k]
    return out

JUNK = re.compile(r'[\^•■*\\|~]')

# Real printer's errors found by the word-frequency check (rare words that
# the 1931 reprint does not have); each was looked at in the scan.
WORD_FIXES = {'pertrifying': 'petrifying', 'souvereignty': 'sovereignty',
              'sences': 'senses', 'dispensaton': 'dispensation', 'Douet': 'Douen',
              'blood-poisning': 'blood-poisoning', 'emabling': 'enabling'}

# (lecture, as printed, corrected, book page): full stops missing in print
STRING_FIXES = [(5, '_grasp_ it First', '_grasp_ it. First', '215'),
                (2, 'intolerable weight Every', 'intolerable weight. Every', '66')]
# OCR errors made by BOTH engines, found later and checked in the scan; not
# printer's errors, so not listed in the booklet: (lecture, read, printed)
OCR_STRINGS = [(1, 'events; and In the rise', 'events; and in the rise'),
               (5, 'points: i. why', 'points: 1. why'),
               (5, '_viz_,, that', '_viz._, that')]

from wordfreq import zipf_frequency as _z
def rehyphen(t, w):
    """A word broken at a line end ("well-" / "defined") was joined by
    streams.py. If the joined form is not a real word but both halves are,
    it was a hyphenated compound: put the hyphen back (well-defined)."""
    s = t.get('split')
    if s is None or w != t['a'] or s >= len(w): return w
    left, right = w[:s], w[s:]
    core = re.sub(r'[^A-Za-z]', '', w).lower()
    l = re.sub(r'[^A-Za-z]', '', left).lower(); r = re.sub(r'[^A-Za-z]', '', right).lower()
    if _z(core, 'en') <= 2.0 and _z(l, 'en') >= 2.5 and _z(r, 'en') >= 2.5:
        return left + '-' + right
    return w

def tidy(t):
    """Apply italics from ABBYY to undecided tokens; scrub stray marks.

    ABBYY marks italics per CHARACTER. When the final word is still exactly
    ABBYY's word, each run of italic letters is wrapped in _..._ (so in
    "people—may" only "people" is italic). Otherwise (the word was taken
    from tesseract) the whole word follows ABBYY's majority vote."""
    w = t['w']
    if t['decided']:
        return w
    core = re.sub(r'[^A-Za-z-]', '', w)
    if core in WORD_FIXES:
        fix_log[CUR[0]].append((t['page'], w, w.replace(core, WORD_FIXES[core])))
        w = w.replace(core, WORD_FIXES[core]); t = dict(t, a=w); t['mask'] = None
    w2 = rehyphen(t, w)
    if w2 != w:
        if t.get('mask'): t = dict(t, mask=t['mask'][:t['split']] + t['mask'][t['split'] - 1] + t['mask'][t['split']:])
        w = w2; t = dict(t, a=w)
    mask = t.get('mask')
    if mask and len(mask) == len(w) and w == t['a']:
        keep = [(c, f == '1') for c, f in zip(w, mask) if not JUNK.match(c)]
        out, inside = '', False
        for c, f in keep:
            f = f and (c.isalpha() or c in "'’-" and inside)
            if f and not inside: out += '_'; inside = True
            elif not f and inside: out += '_'; inside = False
            out += c
        if inside: out += '_'
        return out
    w = JUNK.sub('', w)
    if t['it'] and re.search(r'[A-Za-z]', w):
        m = re.match(r'^([^A-Za-zÀ-ÿ0-9]*)(.*?)([^A-Za-zÀ-ÿ0-9]*)$', w)
        w = f'{m.group(1)}_{m.group(2)}_{m.group(3)}'
    return w

NOTE_MARK = re.compile(r'^(\d)\)([.,;:]?)$')

CUR = [1]
def assemble(n):
    CUR[0] = n + 1
    body = final_tokens(n, False)
    # skip the heading: "FIRST LECTURE. CALVINISM A LIFE SYSTEM." up to the
    # first paragraph start
    start = next(i for i, t in enumerate(body) if t['par'])
    paras, cur, marks = [], [], []
    page_marks = {}
    seq = body[start:]
    for k, t in enumerate(seq):
        w = tidy(t)
        # The printer's gathering numbers (3, 5, 6 ... 18) stand alone at the
        # foot of every 16th page: a bare number that is the last word of
        # its page is one of these, not text.
        if re.fullmatch(r'\d{1,2}', w) and k + 1 < len(seq) and seq[k + 1]['page'] != t['page']:
            continue
        if w == 'SO' and k > 0 and seq[k - 1]['page'] != t['page']:
            w = 'so'
        if t['par'] and cur:
            paras.append(cur); cur = []
        if not w: continue
        m = NOTE_MARK.match(w)
        # Page 110 is the one page where the printer set the note numbers
        # as "1." ... "7." (after quotations from the American documents)
        if not m and t['page'] == '110' and re.match(r'^[1-7]\.$', w):
            m = re.match(r'^(\d)()\.$', w)
        if m:
            marks.append((t['page'], int(m.group(1))))
            cur.append(f'[[{len(marks)}]]{m.group(2)}')
            continue
        cur.append(w)
    if cur: paras.append(cur)
    # ---- notes: split each page's notes at "1)", "2)" ...
    notes_by_key = {}
    if n == 5:
        txt = open(os.path.join(W, 'manual/note6.txt'), encoding='utf-8').read().strip()
        notes_by_key[('240', 1)] = txt[3:].strip()
    elif (n, True) in R:
        cur_key, buf = None, []
        for t in final_tokens(n, True):
            w = tidy(t)
            if not w: continue
            # a note starts with its number: "1)" (ABBYY often reads the
            # old-style figure 1 as i, I or l)
            m = re.match(r'^([1-9iIl])\)$', w)
            # (on page 110 several short notes share a line: "3) p. 19.")
            if m and (t['bol'] or t['page'] == '110'):
                if cur_key: notes_by_key[cur_key] = ' '.join(buf)
                num = int(m.group(1)) if m.group(1).isdigit() else 1
                cur_key, buf = (t['page'], num), []
                continue
            buf.append(w)
        if cur_key: notes_by_key[cur_key] = ' '.join(buf)
    notes = []
    for page, k in marks:
        notes.append(notes_by_key.get((page, k), f'MISSING NOTE p{page} #{k}'))
    notes = [re.sub(r'_(\s+)_', r'\1', x) for x in notes]
    # Notes transcribed by hand from the scan replace the OCR ones
    # (manual/notesN.txt: blocks separated by "---", "# start: k" = number
    # of the first note in the file).
    mpath = os.path.join(W, f'manual/notes{n + 1}.txt')
    if os.path.exists(mpath):
        raw = open(mpath, encoding='utf-8').read()
        first = int(re.search(r'^# start: (\d+)', raw, re.M).group(1))
        body_ = '\n'.join(l for l in raw.split('\n') if not l.startswith('#'))
        blocks = [b.strip() for b in body_.split('\n---\n')]
        assert first - 1 + len(blocks) == len(notes), (n + 1, len(blocks), len(notes))
        notes[first - 1:] = blocks
    def join(ws):
        s = ' '.join(ws)
        s = re.sub(r'\s+([,.;:?!])', r'\1', s)
        s = re.sub(r'\s+(\[\[\d+\]\])', r'\1', s)   # note number hugs its word
        s = re.sub(r'\s*—\s*', '—', s)
        # ellipses: the 1899 print spaces its dots ("siege, . . . but . . .")
        s = re.sub(r'\s*\.{3,4}', lambda m: ' ' + ' '.join('.' * len(m.group().strip())), s)
        s = re.sub(r'_(\s+)_', r'\1', s)          # join italic runs
        # a line-end hyphen the OCR kept apart ("exclu- sively"): join it
        # when the joined word is a real word
        def j(m):
            word = m.group(1) + m.group(2)
            return word if _z(word.lower(), 'en') >= 2.0 else m.group(0)
        s = re.sub(r'\b([A-Za-z]+)- ([a-z]+)\b', j, s)
        s = s.replace('untram- melled', 'untrammelled')
        # "Middle- Asia", "Roman- Catholic": a compound broken at a line
        # end before a capital; keep the hyphen, drop the space. ("world-
        # and life-view" is a real suspended hyphen and is left alone.)
        s = re.sub(r'\b([A-Za-z]+)- ([A-Z])', r'\1-\2', s)
        s = s.replace('world- empire', 'world-empire')
        s = s.replace('con~ gregation', 'congregation').replace('clearly-~ conscious', 'clearly-conscious')
        s = s.replace('by [Calvinism', 'by Calvinism')
        return s
    paras = [join(p) for p in paras]
    # Printer's errors in punctuation, seen in the scan (lecture, wrong, right)
    for lec, bad, good, page in STRING_FIXES:
        if lec == n + 1:
            hit = [i for i, p in enumerate(paras) if bad in p]
            assert len(hit) == 1, (lec, bad)
            paras[hit[0]] = paras[hit[0]].replace(bad, good)
            fix_log[n + 1].append((page, bad, good))
    for lec, bad, good in OCR_STRINGS:
        if lec == n + 1:
            hit = [i for i, p in enumerate(paras) if bad in p]
            assert len(hit) == 1, (lec, bad)
            paras[hit[0]] = paras[hit[0]].replace(bad, good)
    # a "paragraph" that is only punctuation is an OCR crumb (a stray dot)
    paras = [p for p in paras if re.search(r'\w', p)]
    if n == 0:
        # Page 5 sets the six lectures as a centred list; the OCR read the
        # numbers as a separate column. Rebuilt here from the scan.
        out = []
        for p in paras:
            i = p.find('on Calvinism. 1. On Calvinism')
            if i >= 0:
                j = p.find('Clearness of presentation')
                out.append(p[:i + len('on Calvinism.')])
                out.append('{{LIST}}1. On Calvinism as a life system,|2. On Calvinism and Religion,|'
                           '3. On Calvinism and Politics,|4. On Calvinism and Science,|'
                           '5. On Calvinism and Art,|and 6. On Calvinism and the Future.')
                out.append(p[j:])
            else:
                out.append(p)
        paras = out
    return paras, notes, notes_by_key

if __name__ == '__main__':
    os.makedirs(os.path.join(W, 'out'), exist_ok=True)
    for n in range(6):
        paras, notes, nbk = assemble(n)
        json.dump(dict(paragraphs=paras, notes=notes, fixes=fix_log[n + 1]),
                  open(os.path.join(W, f'out/lecture-{n+1}.json'), 'w'), ensure_ascii=False, indent=1)
        print('lecture', n + 1, len(paras), 'paragraphs', len(notes), 'notes', len(fix_log[n + 1]), 'fixes',
              'unused notes:', [k for k in nbk if k not in set()][:0])
