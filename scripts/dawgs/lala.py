"""05 Lala: baby pink with pure white star cones and pill eyes. Traced from sheet_3_refs_5_6.jpg."""
from kit import *
SLUG = "05_lala"
WOOL = (0.93, 0.610, 0.635)
FUZZ = 0.02
WHITE = (0.87, 0.87, 0.86)
EYES = dict(kind="pill", dx=0.251, z=0.030, w=0.126, h=0.322)

PARTS = [
    *both(Part((0.526, -0.122, 0.892), (0.831, -0.123, 1.745), (0.046, -0.024, -0.006), (0.265, 0.184, 0.075))),
    Part((0, 0.813, 0.617), (0, 1.377, 1.255), (0, -0.002, 0.088), (0.243, 0.198, 0.097)),
    *both(Part((0.994, -0.058, 0.1), (1.494, 0.01, 0.138), (0.024, -0.062, -0.001), (0.225, 0.168, 0.039))),
    Part((0, 0.901, -0.46), (0, 1.803, -0.518), (0, 0.078, 0.091), (0.221, 0.216, 0.089)),
]

VIEWS = {
    "front": dict(sheet="sheet_3_refs_5_6.jpg", crop=(25, 175, 408, 535), centre=(192.1, 222.2), scale=120.0, yaw=0.0, pitch=0.0, roll=0.0),
    "side": dict(sheet="sheet_3_refs_5_6.jpg", crop=(405, 175, 698, 535), centre=(139.6, 221.3), scale=118.0, yaw=-40.9, pitch=0.0, roll=0.0),
}


def colour(V, tag):
    c = paint(len(V), WOOL); c[tag >= 10] = WHITE; return under(V, c)


def parts():
    return knit_list(PARTS)


CLOSEUPS = [[(60, 10, 220, 130), (0, 150, 130, 250)], [(120, 5, 270, 130), (160, 130, 290, 300)]]
