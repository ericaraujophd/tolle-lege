"""Make contact sheets of every FLAGGED word, for checking by eye.

Each flag gets a strip: the printed line it sits on (cropped from the 1899
scan), with a label above it: flag id, ABBYY reading, tesseract reading,
1931 reading. Flags on the same line share one strip. Sheets are PNGs in
sheets/ (not committed), about 12 strips each.
"""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import pickle, json, os
from PIL import Image, ImageDraw, ImageFont
R = pickle.load(open(os.path.join(W, 'recon.pkl'), 'rb'))
IMG = os.path.join(D, 'img/calvinismsixston00kuyp_jp2/calvinismsixston00kuyp_%04d.jp2')
os.makedirs(os.path.join(W, 'sheets'), exist_ok=True)
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22) \
    if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf') else ImageFont.load_default()

import sys
ONLY = set(range(int(sys.argv[1]), int(sys.argv[2]) + 1)) if len(sys.argv) > 2 and sys.argv[1].isdigit() else None
flags = []
for (n, notes), toks in R.items():
    for i, t in enumerate(toks):
        if t['status'].startswith('FLAG'):
            flags.append(dict(id=len(flags), lec=n, notes=notes, idx=i, leaf=t['leaf'], y=t['y'], b=t['b'],
                              a=t['a'], t=t['t'], n=t['n'], st=t['status'],
                              ctx=' '.join(x['a'] for x in toks[max(0, i - 4):i + 5])))
if ONLY is None: json.dump(flags, open(os.path.join(W, 'flags.json'), 'w'), indent=0)
if '--flags-only' in sys.argv:          # just write flags.json, no pictures
    sys.exit(0)
else: flags = [f for f in flags if f['id'] in ONLY]

# group by (leaf, line)
groups = {}
for f in flags:
    groups.setdefault((f['leaf'], f['y']), []).append(f)
cache = {}
def page(leaf):
    if leaf not in cache:
        cache.clear(); cache[leaf] = Image.open(IMG % leaf).convert('L')
    return cache[leaf]
W = 1500
strips = []
for (leaf, y), fs in sorted(groups.items()):
    im = page(leaf)
    b = max(f['b'] for f in fs)
    crop = im.crop((0, max(0, y - 25), im.width, min(im.height, b + 25)))
    crop = crop.resize((W, int(crop.height * W / im.width)))
    label = '   '.join(f"#{f['id']} A={f['a']!r} T={f['t']!r} N={f['n']!r}" for f in fs)
    lab = Image.new('L', (W, 34), 255); ImageDraw.Draw(lab).text((6, 4), label[:150], font=font, fill=0)
    s = Image.new('L', (W, lab.height + crop.height + 6), 200)
    s.paste(lab, (0, 0)); s.paste(crop, (0, lab.height))
    strips.append(s)
k = 0
for i in range(0, len(strips), 12):
    group = strips[i:i + 12]
    h = sum(s.height for s in group)
    sheet = Image.new('L', (W, h), 255); yy = 0
    for s in group: sheet.paste(s, (0, yy)); yy += s.height
    sheet.save(os.path.join(W, f'sheets/{"b" if ONLY else "s"}{k:03d}.png')); k += 1
print(len(flags), 'flags,', len(strips), 'strips,', k, 'sheets')
