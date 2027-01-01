"""Overlay a render on the reference sheet and measure it. python compare.py ucup RENDER_DIR OUT.png"""
import sys, os, importlib, numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
D = importlib.import_module(sys.argv[1]); src, out = sys.argv[2], sys.argv[3]; BG = np.array([14, 19, 20.])
S = os.path.join(HERE, '../../assets/mascot/concepts'); rows = []
for v, V in D.VIEWS.items():
    p = os.path.join(src, f'{D.SLUG}_{v}.png')
    if not os.path.exists(p): continue
    im = Image.open(p).convert('RGBA'); a = np.asarray(im).astype(float); w, h = im.size
    ren = a[..., :3] * (a[..., 3:] / 255) + BG * (1 - a[..., 3:] / 255)
    ref = np.asarray(Image.open(os.path.join(S, V['sheet'])).convert('RGB').crop(V['crop']).resize((w, h), Image.LANCZOS)).astype(float)
    k = w / (V['crop'][2] - V['crop'][0])
    def big(m):
        m = nd.binary_opening(nd.binary_closing(m, iterations=int(2 * k)), iterations=int(k)); m = nd.binary_fill_holes(m)
        l, n = nd.label(m); return l == 1 + np.argmax(nd.sum(m, l, range(1, n + 1)))
    mr, mm = big(ref.max(2) > getattr(D, 'MASK', 55)), big(a[..., 3] > 110)
    iou = (mr & mm).sum() / (mr | mm).sum()
    wool = lambda im_, m: im_[m & (im_.min(2) < 215) & (im_.max(2) > 60)]
    def eyes(im_, m):
        l, n = nd.label((im_.min(2) > 225) & nd.binary_erosion(m, iterations=int(14 * k))); o = []
        for i in np.where(np.bincount(l.ravel())[1:] > 150 * k * k)[0] + 1:  # skip bright fibre specks
            y, x = np.where(l == i)
            o.append((x.mean() / k, y.mean() / k, np.ptp(x) / k, np.ptp(y) / k))
        return [tuple(round(float(q), 1) for q in e) for e in sorted(o)]
    A_, B_ = wool(ref, mr), wool(ren, mm); hp = lambda im_, m: (lambda g: (g - nd.gaussian_filter(g, 4 * k))[nd.binary_erosion(m, iterations=int(6 * k)) & (g > 60) & (g < 230)].std())(im_.mean(2))
    print(f'{v}: overlap {iou:.3f} | wool ref {A_.mean(0).round()} p10 {np.percentile(A_,10,0).round()} p90 {np.percentile(A_,90,0).round()}\n        wool now {B_.mean(0).round()} p10 {np.percentile(B_,10,0).round()} p90 {np.percentile(B_,90,0).round()} | detail ref {hp(ref,mr):.1f} now {hp(ren,mm):.1f}\n        eyes ref {eyes(ref,mr)} now {eyes(ren,mm)}')
    ov = np.stack([ref.mean(2), ren.mean(2), ren.mean(2)], -1); e = lambda m: m ^ nd.binary_erosion(m, iterations=2)
    ov[e(mr)] = (255, 60, 60); ov[e(mm)] = (0, 255, 255)
    rows.append(np.concatenate([ref, ren, ov], 1))
W = max(r.shape[1] for r in rows); rows = [np.pad(r, ((0, 0), (0, W - r.shape[1]), (0, 0))) for r in rows]
Image.fromarray(np.concatenate(rows).clip(0, 255).astype(np.uint8)).save(out)
