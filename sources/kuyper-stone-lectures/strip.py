"""Crop the printed line(s) holding given words, to check them by eye.
usage: strip.py out.png "lec:page:word" ...   (lec 1-6, body text)"""
import os
W = os.path.dirname(os.path.abspath(__file__))      # this folder
D = os.path.join(W, 'download')                     # scans and OCR (fetch.sh; not committed)
import sys, pickle
from PIL import Image, ImageDraw, ImageFont
R = pickle.load(open(os.path.join(W, 'recon.pkl'), 'rb'))
IMG = os.path.join(D, 'img/calvinismsixston00kuyp_jp2/calvinismsixston00kuyp_%04d.jp2')
font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
strips = []
for spec in sys.argv[2:]:
    lec, page, word = spec.split(':', 2)
    for (n, notes), toks in R.items():
        if n != int(lec) - 1: continue
        for t in toks:
            if t['page'] == page and t['a'] == word:
                im = Image.open(IMG % t['leaf']).convert('L')
                c = im.crop((0, t['y'] - 25, im.width, t['b'] + 25)).resize((1500, int((t['b'] - t['y'] + 50) * 1500 / im.width)))
                lab = Image.new('L', (1500, 30), 255); ImageDraw.Draw(lab).text((5, 3), spec, font=font, fill=0)
                s = Image.new('L', (1500, 30 + c.height), 255); s.paste(lab, (0, 0)); s.paste(c, (0, 30)); strips.append(s)
                break
H = sum(s.height for s in strips); out = Image.new('L', (1500, H), 255); y = 0
for s in strips: out.paste(s, (0, y)); y += s.height
out.save(sys.argv[1]); print(len(strips), 'strips')
