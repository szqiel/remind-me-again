"""03 Jaka: red / black / teal colour blocks, cream cuff, two blunt horns, unimpressed flat eyes. Traced from sheet_2_refs_3_4.jpg."""
from kit import *
SLUG = "03_jaka"
WOOL = (0.55, 0.036, 0.038)
BLACK, TEAL, CREAM = (0.013, 0.015, 0.019), (0.034, 0.112, 0.108), (0.76, 0.70, 0.61)
LINING = (0.05, 0.05, 0.055)
FUZZ = 0.014
EYES = dict(kind="squint", dx=0.297, z=-0.013, w=0.384, h=0.108, round=0.95, bite=(-0.077, 0.066, 0.062))

PARTS = [
    Part((-0.59, -0.135, 0.843), (-0.842, -0.148, 1.493), (-0.036, -0.046, -0.02), (0.269, 0.228, 0.155)),
    Part((0.587, -0.188, 0.834), (0.823, -0.3, 1.467), (0.045, 0.058, -0.002), (0.273, 0.244, 0.114)),
]

VIEWS = {
    "front": dict(sheet="sheet_2_refs_3_4.jpg", crop=(60, 165, 365, 540), centre=(153.0, 217.4), scale=134.7, yaw=0.0, pitch=0.0, roll=0.0),
    "side": dict(sheet="sheet_2_refs_3_4.jpg", crop=(380, 160, 690, 540), centre=(148.2, 223.7), scale=134.7, yaw=39.4, pitch=0.0, roll=0.0),
}


def colour(V, tag):
    x, y, z = V.T; c = paint(len(V), BLACK); c[x > 0] = TEAL
    c[(tag == 1) & (y < 0.2) & (z < 0)] = TEAL  # chin rib
    c[(z > 0.505 + 0.014 * zig(np.arctan2(y, x) * 9)) & (tag < 3)] = WOOL
    c[tag == 3] = CREAM; c[tag == 10] = BLACK; c[tag == 11] = TEAL; return under(V, c)


def parts():
    return [(p, dict(kw, point=1.2)) for p, kw in knit_list(PARTS)]


CLOSEUPS = [[(10, 10, 160, 130), (70, 250, 250, 360)], [(40, 5, 190, 130), (100, 90, 270, 220)]]
