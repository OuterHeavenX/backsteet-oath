#!/usr/bin/env python3
"""film_sheets.py <outdir of tools/film.sh> [columns=4] [rows=4] [width=1600] [every=1]: contact sheets of a film strip, sheets/<nn>.jpg, with a list sheets/index.txt.
Every picture carries its number, its time and its room."""
import os, sys
from PIL import Image, ImageDraw, ImageFont

src = os.path.abspath(sys.argv[1])
opt = dict(columns=4, rows=4, width=1600, every=1)
for a in sys.argv[2:]:
    k, v = a.split('=')
    opt[k] = int(v)
cols, rows, w = opt['columns'], opt['rows'], opt['width'] // opt['columns']
h = round(w * 9 / 16)
os.makedirs(os.path.join(src, 'sheets'), exist_ok=True)
font = ImageFont.load_default(13)
shots = [q.rstrip('\n').split('\t') for q in open(os.path.join(src, 'film.txt'), encoding='utf8') if q.strip()]
shots = [q for i, q in enumerate(shots) if i % opt['every'] == 0 or q[4] == 'box']
index = open(os.path.join(src, 'sheets', 'index.txt'), 'w', encoding='utf8')
for s in range(0, len(shots), cols * rows):
    part = shots[s:s + cols * rows]
    sheet = Image.new('RGB', (cols * w, -(-len(part) // cols) * h))
    d = ImageDraw.Draw(sheet)
    for i, (n, t, stage, room, why, box) in enumerate(part):
        x, y = i % cols * w, i // cols * h
        sheet.paste(Image.open(os.path.join(src, n + '.jpg')).convert('RGB').resize((w - 2, h - 2), Image.LANCZOS), (x, y))
        label = f"{n}  {int(float(t)) // 60}:{int(float(t)) % 60:02d}  {room}"
        d.rectangle((x, y, x + d.textlength(label, font) + 6, y + 16), fill='#000')
        d.text((x + 3, y + 1), label, '#ffe27a', font)
    k = s // (cols * rows) + 1
    sheet.save(os.path.join(src, 'sheets', f'{k:03d}.jpg'), quality=88)
    index.write(f"{k:03d}  {part[0][0]}-{part[-1][0]}  {part[0][2]} .. {part[-1][2]}  {' '.join(dict.fromkeys(q[3] for q in part))}\n")
print(-(-len(shots) // (cols * rows)), 'sheets of', len(shots), 'pictures in', os.path.join(src, 'sheets'))
