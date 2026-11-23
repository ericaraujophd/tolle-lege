"""Read tesseract TSV output into lines: y, median word height, text."""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import csv, statistics
def lines(path):
    rows = list(csv.DictReader(open(path, encoding='utf-8'), delimiter='\t', quoting=csv.QUOTE_NONE))
    out = {}
    for r in rows:
        if r['level'] != '5' or not r['text'].strip():
            continue
        k = (int(r['block_num']), int(r['par_num']), int(r['line_num']))
        d = out.setdefault(k, dict(y=int(r['top']), words=[], hs=[]))
        d['words'].append(r['text']); d['hs'].append(int(r['height']))
        d['y'] = min(d['y'], int(r['top']))
    res = [dict(y=d['y'], h=statistics.median(d['hs']), text=' '.join(d['words'])) for d in out.values()]
    return sorted(res, key=lambda d: d['y'])
