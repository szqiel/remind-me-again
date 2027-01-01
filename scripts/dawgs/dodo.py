"""06 Dodo: mustard with a crown of stubby green-tipped knobs, thick slate-green cuff, round eyes. Traced from sheet_3_refs_5_6.jpg."""
from kit import *
import knit
SLUG = "06_dodo"
WOOL = (0.62, 0.315, 0.045)
GREEN = (0.095, 0.135, 0.120)
FUZZ = 0.030
EYES = dict(kind="oval", dx=0.265, z=0.013, w=0.304, h=0.304)
HOOD = dict(open_x=0.725, open_z=0.680)
CUFF = dict(r_out=0.062, r_fwd=0.078, nw=11)

PARTS = [
    Part((0, -0.339, 0.997), (0, -0.43, 1.32), (0, 0, 0), (0.27, 0.21, 0.155)),
    *both(Part((0.444, 0.148, 0.937), (0.6, 0.23, 1.21), (0, 0, 0), (0.25, 0.2, 0.15))),
    *both(Part((0.854, -0.185, 0.515), (1.14, -0.26, 0.74), (0, 0, 0), (0.25, 0.2, 0.15))),
    *both(Part((0.996, -0.081, -0.03), (1.3, -0.1, -0.06), (0, 0, 0), (0.25, 0.2, 0.15))),
    *both(Part((0.436, 0.775, 0.485), (0.64, 1.16, 0.7), (0, 0, 0), (0.25, 0.2, 0.15))),
    *both(Part((0.552, 0.833, -0.03), (0.79, 1.17, -0.05), (0, 0, 0), (0.25, 0.2, 0.15))),
]

VIEWS = {
    "front": dict(sheet="sheet_3_refs_5_6.jpg", crop=(700, 220, 1035, 540), centre=(167.5, 174.9), scale=123.4, yaw=0.0, pitch=0.0, roll=0.0),
    "side": dict(sheet="sheet_3_refs_5_6.jpg", crop=(1040, 220, 1355, 540), centre=(143.3, 175.2), scale=122.4, yaw=-34.3, pitch=0.0, roll=0.0),
}

H = knit.Hood(**HOOD)


def colour(V, tag):
    c = paint(len(V), WOOL); d = V / H.r; d = d / np.linalg.norm(d, axis=1, keepdims=True); th = np.arctan2(d[:, 2], d[:, 0])
    c[(np.arccos(np.clip(-d[:, 1], -1, 1)) < H.a_open(th) + 0.135 + 0.030 * zig(th * 46 / (2 * np.pi))) & (tag < 3)] = GREEN  # saw-tooth edge knitted into the hood
    c[tag == 3] = GREEN
    for i, p in enumerate(PARTS):
        k = np.where(tag == 10 + i)[0]
        if len(k): u, a = p.along(V[k]); c[k[u > 0.62 + 0.10 * zig(a * 5 / (2 * np.pi))]] = GREEN
    return under(V, c)


def parts():
    return [(p, dict(kw, point=1.05)) for p, kw in knit_list(PARTS)]


CLOSEUPS = [[(90, 5, 250, 110), (10, 60, 150, 200)], [(60, 5, 230, 110), (170, 60, 310, 210)]]
