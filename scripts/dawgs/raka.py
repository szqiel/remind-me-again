"""07 Raka: midnight navy, lime mohawk spikes in one line over the centre, angled glare. Traced from sheet_4_ref_7_hero.jpg."""
from kit import *
SLUG = "07_raka"
WOOL = (0.050, 0.066, 0.132)
LIME = (0.33, 0.56, 0.075)
FUZZ = 0.018
MASK = 48
EYES = dict(kind="glare", dx=0.277, z=0.004, w=0.300, h=0.262, disc=(0.300, 0.300), cz=0.019, brow=((-0.156, -0.006), (0.128, 0.142)))

PARTS = [
    Part((0, -0.492, 0.923), (0, -0.851, 1.78), (0, 0, -0), (0.212, 0.135, 0.025)),
    Part((0, 0.158, 1.047), (0, 0.344, 1.952), (0, 0, -0), (0.211, 0.134, 0.046)),
    Part((0, 0.758, 0.691), (0, 1.529, 1.455), (0, 0, 0), (0.194, 0.132, 0.049)),
    Part((0, 0.996, 0.1), (0, 2.539, 0.034), (0, 0, -0), (0.17, 0.145, 0.03)),
]

VIEWS = {
    "front": dict(sheet="sheet_4_ref_7_hero.jpg", crop=(70, 115, 370, 540), centre=(149.3, 268.7), scale=135.4, yaw=0.0, pitch=0.0, roll=0.0),
    "side": dict(sheet="sheet_4_ref_7_hero.jpg", crop=(370, 115, 718, 540), centre=(194.0, 268.6), scale=133.6, yaw=39.1, pitch=0.0, roll=0.0),
}


def colour(V, tag):
    c = paint(len(V), WOOL); c[tag >= 10] = LIME; return under(V, c)


def parts():
    return knit_list(PARTS)


CLOSEUPS = [[(90, 5, 210, 165), (70, 290, 230, 410)], [(70, 5, 240, 165), (20, 200, 170, 350)]]
