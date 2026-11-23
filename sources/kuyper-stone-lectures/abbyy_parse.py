"""Parse the archive.org ABBYY FineReader XML of the 1899 edition.

For every page (leaf) we return a list of LINES, top to bottom. Each line has:
  y      top coordinate of the line (pixels in the scan)
  h      median character height (pixels) -- body type is taller than
         footnote type, which is how footnotes are told apart later
  text   the characters of the line
  ital   one boolean per character: was it set in italics?
ABBYY's own italic detection is the only source of italics we have, so it is
kept per character and carried over onto the verified text later.
"""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import gzip, re, statistics, pickle, sys
import xml.etree.ElementTree as ET
NS = '{http://www.abbyy.com/FineReader_xml/FineReader6-schema-v1.xml}'

def parse(path):
    pages = []
    for ev, el in ET.iterparse(gzip.open(path), events=('end',)):
        if el.tag != NS + 'page':
            continue
        lines = []
        for ln in el.iter(NS + 'line'):
            chars, ital, hs = [], [], []
            for fm in ln.findall(NS + 'formatting'):
                it = fm.get('italic') == 'true'
                for cp in fm.findall(NS + 'charParams'):
                    c = cp.text or ' '
                    chars.append(c); ital.append(it)
                    if c.isalpha() and c.islower() and c not in 'bdfhklt' and c not in 'gjpqy':
                        hs.append(int(cp.get('b')) - int(cp.get('t')))   # x-height
            if not chars:
                continue
            lines.append(dict(y=int(ln.get('t')), b=int(ln.get('b')), l=int(ln.get('l')),
                              h=statistics.median(hs) if hs else 0,
                              text=''.join(chars), ital=ital))
        lines.sort(key=lambda d: d['y'])
        pages.append(lines)
        el.clear()
    return pages

if __name__ == '__main__':
    pages = parse(sys.argv[1])
    pickle.dump(pages, open(sys.argv[2], 'wb'))
    print(len(pages), 'pages')
