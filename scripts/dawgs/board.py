"""Approval board: reference | full-quality render | phone version, both views plus close-ups.
  py -3.12 scripts/dawgs/board.py ucup FULL_DIR PHONE_DIR OUT.png
"""
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from PIL import Image, ImageDraw, ImageFont
who, full, phone, out = sys.argv[1:5]; D = importlib.import_module(who); ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
BG = (14, 19, 20); K = 3; GAP = 24; TOP = 84
font = ImageFont.truetype(os.path.join(ROOT, 'assets/fonts', next(f for f in sorted(os.listdir(os.path.join(ROOT, 'assets/fonts'))) if f.lower().endswith(('.ttf', '.woff2')) and 'italic' not in f.lower())), 34)
try: font.set_variation_by_axes([600])
except OSError: pass
def flat(p, size):
    im = Image.open(p).convert('RGBA'); b = Image.new('RGBA', im.size, BG + (255,)); b.alpha_composite(im); return b.convert('RGB').resize(size, Image.LANCZOS)
rows = []
for v in ('front', 'side'):
    V = D.VIEWS[v]; c = V['crop']; sz = ((c[2] - c[0]) * K, (c[3] - c[1]) * K); f = f'{D.SLUG}_{v}.png'
    rows.append([Image.open(os.path.join(ROOT, 'assets/mascot/concepts', V['sheet'])).convert('RGB').crop(c).resize(sz, Image.LANCZOS), flat(os.path.join(full, f), sz), flat(os.path.join(phone, f), sz)])
W = rows[0][0].width; close = []
for r, boxes in zip(rows, D.CLOSEUPS):
    for b in boxes: close.append([im.crop([q * K for q in b]).resize((W, int(W * (b[3] - b[1]) / (b[2] - b[0]))), Image.LANCZOS) for im in r])
rows = [[Image.new('RGB', (W, r[0].height), BG) if im.width != W else im for im in r] if r[0].width == W else [(lambda c, im: (c.paste(im, ((W - im.width) // 2, 0)), c)[1])(Image.new('RGB', (W, im.height), BG), im) for im in r] for r in rows] + close
B = Image.new('RGB', (W * 3 + GAP * 4, TOP + sum(r[0].height + GAP for r in rows)), BG); d = ImageDraw.Draw(B)
for i, t in enumerate(('Reference', 'Full-quality render', 'Phone version')): d.text((GAP + i * (W + GAP), 24), t, font=font, fill=(222, 226, 224))
y = TOP
for r in rows:
    for i, im in enumerate(r): B.paste(im, (GAP + i * (W + GAP), y))
    y += r[0].height + GAP
B.save(out); print(out, B.size)
