"""02 Bambang: grass-green dino, red fins in one line over the centre, curious oval eyes. Traced from sheet_1_refs_1_2.jpg."""
from kit import *
SLUG = "02_bambang"
WOOL = (0.200, 0.510, 0.090)
FIN = (0.58, 0.022, 0.020)
FUZZ = 0.040
EYES = dict(kind="oval", dx=0.261, z=0.020, w=0.198, h=0.347)

PARTS = [
    Part((0, -0.464, 0.939), (0, -0.55, 1.3), (0, 0, 0), (0.27, 0.215, 0.11)),
    Part((0, 0.202, 1.038), (0, 0.26, 1.43), (0, 0, 0), (0.27, 0.215, 0.11)),
    Part((0, 0.737, 0.717), (0, 1.06, 1.16), (0, 0, 0), (0.29, 0.235, 0.12)),
    Part((0, 0.983, 0.197), (0, 1.61, 0.30), (0, 0, 0), (0.33, 0.275, 0.14)),
    Part((0, 0.933, -0.381), (0, 1.51, -0.53), (0, 0, 0), (0.33, 0.275, 0.14)),
]

VIEWS = {
    "front": dict(sheet="sheet_1_refs_1_2.jpg", crop=(730, 185, 1030, 545), centre=(148.9, 201.3), scale=133.1, yaw=0.0, pitch=0.0, roll=0.0),
    "side": dict(sheet="sheet_1_refs_1_2.jpg", crop=(1030, 185, 1355, 545), centre=(149.4, 202.1), scale=130.7, yaw=-54.1, pitch=0.0, roll=0.0),
}


def colour(V, tag):
    c = paint(len(V), WOOL); c[tag >= 10] = FIN; return under(V, c)


def parts():
    return [(p, dict(kw, squash=((1, 0, 0), 0.68), point=1.4)) for p, kw in knit_list(PARTS)]


CLOSEUPS = [[(90, 10, 210, 90), (80, 230, 220, 340)], [(60, 10, 230, 110), (190, 120, 320, 260)]]
