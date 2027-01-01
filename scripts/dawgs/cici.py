"""04 Cici: dusty mauve, white horns, white side fins with a slate panel, happy arc eyes. Traced from sheet_2_refs_3_4.jpg."""
from kit import *
SLUG = "04_cici"
WOOL = (0.50, 0.205, 0.262)
WHITE, SLATE = (0.84, 0.84, 0.86), (0.125, 0.170, 0.255)
FUZZ = 0.040
EYES = dict(kind="arc", dx=0.277, z=0.027, w=0.385, h=0.240, thick=0.094)

PARTS = [
    *both(Part((0.584, -0.191, 0.836), (0.92, -0.249, 1.503), (0.06, -0.02, 0.052), (0.249, 0.15, 0.05))),
    *both(Part((0.228, 0.767, 0.636), (0.432, 1.009, 0.951), (0.032, 0.008, 0.006), (0.221, 0.138, 0.051))),
    *both(Part((0.883, 0.004, -0.497), (1.222, 0.5, -0.777), (-0.014, -0.062, -0.004), (0.254, 0.185, 0.08), sink=0.18)),
]

VIEWS = {
    "front": dict(sheet="sheet_2_refs_3_4.jpg", crop=(685, 165, 1035, 540), centre=(174.4, 220.8), scale=135.2, yaw=0.0, pitch=0.0, roll=0.0),
    "side": dict(sheet="sheet_2_refs_3_4.jpg", crop=(1030, 160, 1360, 540), centre=(151.5, 224.9), scale=132.3, yaw=-48.7, pitch=0.0, roll=0.0),
}


def colour(V, tag):
    c = paint(len(V), WOOL); c[tag >= 10] = WHITE
    for i in (4, 5):  # slate panel on the side of each fin that faces forward and out
        p = PARTS[i]; k = np.where(tag == 10 + i)[0]
        if not len(k): continue
        d = V[k] - p.b; u = d @ p.ax / p.L; f = np.array([0.55 * np.sign(p.t[0]), -0.80, 0.12]); f = f - p.ax * (f @ p.ax); f /= np.linalg.norm(f); s = np.cross(p.ax, f)
        half = np.interp(u, (0, 0.5, 1), p.r) * 0.98 - 0.070; out = np.linalg.norm(V[k] / (1, 1, 1.06), axis=1); c[k[(d @ f > 0.02) & (np.abs(d @ s) < half) & (out > 1.11) & (u < 0.68)]] = SLATE
    return under(V, c)


def parts():
    return knit_list(PARTS)


CLOSEUPS = [[(25, 10, 175, 130), (225, 240, 345, 340)], [(130, 5, 310, 140), (190, 230, 325, 350)]]
