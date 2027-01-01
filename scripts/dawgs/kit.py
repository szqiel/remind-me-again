"""Shared helpers for the Dawg definitions: colour patches and parts solved from the two reference views."""
import numpy as np


KNIT = dict(W=0.066, C=0.049, Wr=0.0667, Cr=0.050)  # the chunkier gauge measured on sheets 1-4


def paint(n, rgb):
    return np.tile(np.asarray(rgb, np.float32), (n, 1))


def under(V, c, k=0.5):
    """Wool on the underside is a shade deeper, as on the sheets, so the body reads round on any light."""
    q = np.clip((0.25 - V[:, 2]) / 1.25, 0, 1); return c * (1 - k * q * q * (3 - 2 * q))[:, None].astype(np.float32)


def zig(a):
    """Triangle wave, -1..1."""
    return 2 * np.abs(2 * (a - np.floor(a + 0.5))) - 1


class Part:
    """One horn, fin, cone or spike. base sits on the hood, tip is the far end, bend bows the middle, r = base/middle/tip radius."""

    def __init__(self, base, tip, bend=(0, 0, 0), r=(0.2, 0.14, 0.05), sink=0.0, **kw):
        self.b, self.t, self.bend, self.r, self.sink, self.kw = np.array(base, float), np.array(tip, float), np.array(bend, float), r, sink, kw
        self.L = float(np.linalg.norm(self.t - self.b)); self.ax = (self.t - self.b) / self.L

    def mirror(self):
        m = np.array([-1, 1, 1]); return Part(self.b * m, self.t * m, self.bend * m, self.r, self.sink, **self.kw)

    def ctrl(self):
        out = []  # radii were traced on the outside of the wool, so take off the yarn's own thickness
        root = -(0.10 + 0.80 * self.r[0] + self.sink) / self.L  # wide parts sink deeper so no edge shows where they meet the hood; sink adds more for parts that lean over
        for u in (root, 0, 0.25, 0.5, 0.75, 1):
            r = max(np.interp(u, (0, 0.5, 1), self.r) - 0.030, 0.022); p = self.b + (self.t - self.ax * 0.02 - self.b) * u + self.bend * 4 * u * (1 - u) * (u > 0); out.append((*p, r))
        return out

    def along(self, V):
        """0 at the hood, 1 at the tip, plus the angle around the part."""
        d = V - self.b; u = d @ self.ax / self.L; e = np.cross(self.ax, [0.31, 0.27, 0.91]); e /= np.linalg.norm(e); f = np.cross(self.ax, e)
        return u, np.arctan2(d @ f, d @ e)


def knit_list(parts):
    return [(p.ctrl(), dict(dict(tag=10 + i, W=0.056, C=0.046, taper=0.60), **p.kw)) for i, p in enumerate(parts)]


def both(p):
    return [p, p.mirror()]
