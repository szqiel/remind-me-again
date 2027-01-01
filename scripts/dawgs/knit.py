"""Yarn-level knitting: turns surface curves ("wales") into real twisted-yarn V stitches.

Units: hood radius = 1. Axes: +X = viewer's right, -Y = toward viewer (visor axis), +Z = up.
"""
import numpy as np


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class YarnMesh:
    """Accumulates yarn tubes as flat numpy arrays."""

    def __init__(self):
        self.v, self.f, self.fib, self.rnd, self.tag, self.cav = [], [], [], [], [], []
        self.n = 0

    def add(self, verts, faces, fib, rnd, tag, cav):
        self.v.append(verts.astype(np.float32)); self.f.append(faces.astype(np.int32) + self.n)
        self.fib.append(fib.astype(np.float32)); self.rnd.append(rnd.astype(np.float32))
        self.tag.append(np.full(len(verts), tag, np.int32)); self.cav.append(cav.astype(np.float32)); self.n += len(verts)

    def arrays(self):
        return tuple(np.concatenate(a) for a in (self.v, self.f, self.fib, self.rnd, self.tag, self.cav))


def _lerp_curve(P, s, q):
    out = np.empty(q.shape + (P.shape[1],))
    for k in range(P.shape[1]):
        out[..., k] = np.interp(q, s, P[:, k])
    return out


STOCK = dict(l0=-0.50, l1=1.30, a0=0.05, a1=0.43, rad=0.268, lift=0.33, dip=0.40, ply=0.08, flat=0.95)
# horns, cones, spikes: legs of a V hug each other and the groove sits between wales, so rows read as bold braids
TUBE = dict(l0=-0.55, l1=1.38, a0=0.03, a1=0.365, rad=0.272, lift=0.36, dip=0.38, ply=0.08, flat=1.0)
RIB = dict(l0=-0.42, l1=1.22, a0=0.08, a1=0.33, rad=0.285, lift=0.36, dip=0.32, ply=0.07, flat=1.0)


def knit_wale(mesh, P, N, width, course, style=STOCK, rng=None, tag=0, nu=11, nk=10, jitter=0.09,
              thick=None, phase=0.0, flip=False):
    """Knit one column of V stitches along polyline P (normals N). width: scalar or per-point array."""
    rng = rng or np.random.default_rng(0)
    P = np.asarray(P, float); N = unit(np.asarray(N, float))
    if flip:
        P, N = P[::-1], N[::-1]
    W = np.broadcast_to(np.asarray(width, float), (len(P),)).copy()
    if flip:
        W = W[::-1]
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1); s = np.concatenate([[0], np.cumsum(seg)]); L = s[-1]
    K = int(round(L / course))
    if K < 1:
        return
    c = L / K
    T = unit(np.gradient(P, s, axis=0)); B = unit(np.cross(T, N))
    u = np.linspace(0, 1, nu); ease = u * u * (3 - 2 * u)
    i = np.arange(K)[:, None, None]; sg = np.array([-1.0, 1.0])[None, :, None]
    jit = lambda a: 1 + a * rng.normal(size=(K, 2, 1))
    st = style
    q = (i + phase + st['l0'] + (st['l1'] - st['l0']) * u[None, None, :] + 0.05 * rng.normal(size=(K, 2, 1))) * c
    q = np.clip(np.broadcast_to(q, (K, 2, nu)), 0, L)
    w = np.interp(q, s, W); wt = w if thick is None else np.minimum(w, thick)
    Pc, Nc, Bc = _lerp_curve(P, s, q), unit(_lerp_curve(N, s, q)), unit(_lerp_curve(B, s, q))
    a = sg * w * (st['a0'] + (st['a1'] - st['a0']) * ease[None, None, :]) * jit(jitter)
    # yarn dives under its neighbour at both ends, crowns in the middle
    h = wt * (st['lift'] * np.sin(np.pi * np.clip(u * 0.92 + 0.10, 0, 1)) ** 0.8 - st['dip'] * (1 - u) ** 3 - 0.10 * u ** 4)
    h = h * jit(jitter) + 0.02 * wt * rng.normal(size=(K, 2, 1))
    C = Pc + Bc * a[..., None] + Nc * h[..., None]
    Tg = unit(np.gradient(C, axis=2)); e1 = unit(np.cross(Tg, Nc)); e2 = np.cross(e1, Tg)
    prof = 0.52 + 0.48 * np.sin(np.pi * np.clip(0.10 + 0.84 * u, 0, 1)) ** 0.7
    R = wt * st['rad'] * prof * jit(jitter)
    ph = np.linspace(0, 2 * np.pi, nk, endpoint=False)
    tw0 = rng.uniform(0, 2 * np.pi, (K, 2, 1, 1)); along = u[None, None, :, None] * 1.0
    twist = ph[None, None, None, :] - sg[..., None] * (2.6 * along) + tw0
    rr = R[..., None] * (1 - st['ply'] + 2 * st['ply'] * np.abs(np.cos(twist)) ** 0.8)
    V = (C[..., None, :] + e1[..., None, :] * (rr * np.cos(ph))[..., None]
         + e2[..., None, :] * (rr * np.sin(ph) * st['flat'])[..., None])
    hh = ((V - Pc[..., None, :]) * Nc[..., None, :]).sum(-1) / np.maximum(wt, 1e-4)[..., None]
    cav = np.clip((hh + 0.10) / 0.50, 0, 1).reshape(-1)
    nl = K * 2; V = V.reshape(nl, nu * nk, 3)
    j, k = np.meshgrid(np.arange(nu - 1), np.arange(nk), indexing='ij'); k1 = (k + 1) % nk
    quad = np.stack([j * nk + k, (j + 1) * nk + k, (j + 1) * nk + k1, j * nk + k1], -1).reshape(-1, 4)
    F = (quad[None] + (np.arange(nl) * nu * nk)[:, None, None]).reshape(-1, 4)
    off = rng.uniform(0, 50, (K, 2, 1, 1))
    tt = np.broadcast_to(twist, V.reshape(K, 2, nu, nk, 3).shape[:4])
    fib = np.stack([np.broadcast_to(along * 1.6 + off, tt.shape), np.cos(tt), np.sin(tt)], -1).reshape(-1, 3)
    rnd = np.repeat(rng.random(nl), nu * nk)
    mesh.add(V.reshape(-1, 3), F, fib, rnd, tag, cav)


# ------------------------------------------------------------------ hood
class Hood:
    """Ellipsoid balaclava with an oval opening; every Dawg shares it."""

    def __init__(self, rx=1.0, ry=1.0, rz=1.06, open_x=0.755, open_z=0.710, band=0.50):
        self.r = np.array([rx, ry, rz]); self.ox, self.oz, self.band = open_x, open_z, band
        self.ax, self.az = np.arcsin(open_x / rx), np.arcsin(open_z / rz)

    def a_open(self, th):
        return 1 / np.sqrt((np.cos(th) / self.ax) ** 2 + (np.sin(th) / self.az) ** 2)

    def point(self, al, th, off=0.0):
        d = np.stack([np.sin(al) * np.cos(th), -np.cos(al), np.sin(al) * np.sin(th)], -1)
        n = unit(d / self.r)
        return d * self.r + n * np.asarray(off)[..., None], n

    def project(self, x):
        """Nearest-ish surface point + normal for arbitrary points (radial)."""
        d = unit(x / self.r)
        return d * self.r, unit(d / self.r)


def knit_hood(mesh, H, W=0.055, C=0.041, Wr=0.0590, Cr=0.043, rng=None, tags=None, seam=True):
    rng = rng or np.random.default_rng(1)
    b = H.band
    # 1) side panels: rings around the visor (constant alpha), one arc per side
    a = H.ax + 0.075
    da = W
    while a < np.pi - np.arcsin(b / H.r[0]) - 0.02:
        th = np.linspace(-np.pi / 2, np.pi / 2, 241)
        al = a + (H.a_open(th) - H.ax) * np.exp(-(a - H.ax) / 0.45)
        p, n = H.point(al, th)
        keep = p[:, 0] > b - 0.012
        if keep.sum() > 6:
            for side in (1, -1):
                m = np.array([side, 1, 1])
                knit_wale(mesh, p[keep] * m, n[keep] * m, W, C, STOCK, rng, tag=0, flip=(side < 0) ^ True)
        a += da
    # 2) centre band: forehead rib -> crown -> back -> chin rib
    nw = int(round(2 * b / Wr)); wr = 2 * b / nw
    for i in range(nw):
        x = -b + (i + 0.5) * wr
        k = np.sqrt(1 - (x / H.r[0]) ** 2)
        t = np.linspace(0, 2 * np.pi, 1441)  # 0 = front, pi/2 = top, pi = back
        p = np.stack([np.full_like(t, x), -np.cos(t) * k * H.r[1], np.sin(t) * k * H.r[2]], -1)
        n = unit(p / H.r ** 2)
        d = p / H.r; al = np.arccos(np.clip(-d[:, 1], -1, 1)); thp = np.arctan2(d[:, 2], d[:, 0])
        keep = al > H.a_open(thp) - 0.012  # runs in under the cuff, so no gap shows from the side
        knit_wale(mesh, p[keep], n[keep], wr, Cr, RIB, rng, tag=1)
    # 3) chin seams: a slim raised chain where the panels are sewn together
    if seam:
        for side in (1, -1):
            x = side * (b + 0.004); k = np.sqrt(1 - (x / H.r[0]) ** 2)
            t = np.linspace(-0.30, -1.62, 160)
            p = np.stack([np.full_like(t, x), -np.cos(t) * k, np.sin(t) * k * H.r[2]], -1); n = unit(p / H.r ** 2)
            d = p / H.r; al = np.arccos(np.clip(-d[:, 1], -1, 1)); thp = np.arctan2(d[:, 2], d[:, 0])
            keep = al > H.a_open(thp) + 0.01
            knit_wale(mesh, p[keep] + n[keep] * 0.012, n[keep], 0.040, 0.050, RIB, rng, tag=2)


def cuff_frame(H, th, lift):
    al = H.a_open(th)
    p, n = H.point(al, th)
    c = p.copy(); c[:, 1] -= lift
    t = unit(np.gradient(c, axis=0)); f = np.broadcast_to(np.array([0, -1.0, 0]), c.shape)
    out = unit(np.cross(t, f)); out *= np.sign((out * c).sum(-1, keepdims=True))
    return c, out, f


def knit_cuff(mesh, H, r_out=0.058, r_fwd=0.070, lift=0.045, nw=10, C=0.036, rng=None):
    """Rolled rim: a closed tube whose wales run around the visor."""
    rng = rng or np.random.default_rng(2)
    th = np.linspace(0, 2 * np.pi, 721); c, o, f = cuff_frame(H, th, lift)
    per = 2 * np.pi * np.sqrt((r_out ** 2 + r_fwd ** 2) / 2)
    for i in range(nw):
        ph = 2 * np.pi * (i + 0.5) / nw
        if np.sin(ph) < -0.55 and np.cos(ph) < 0.3:
            continue  # buried inside the hood; the outer one stays, it joins the cuff to the head
        p = c + o * (r_out * np.cos(ph)) + f * (r_fwd * np.sin(ph))
        n = unit(o * (np.cos(ph) / r_out) + f * (np.sin(ph) / r_fwd))
        knit_wale(mesh, p, n, per / nw, C, STOCK, rng, tag=3)


# ------------------------------------------------------------------ limbsless add-ons (horns, cones, crests)
def catmull(ctrl, n=400):
    P = np.asarray(ctrl, float); E = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, :3], axis=0), axis=1) ** 0.5)])
    out = []
    for q in np.linspace(0, len(P) - 1, n * 3):
        i = min(int(q), len(P) - 2); t = q - i; p0, p1, p2, p3 = E[i:i + 4]
        out.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out = np.array(out); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(out[:, :3], axis=0), axis=1))])
    q = np.linspace(0, s[-1], n)
    return np.stack([np.interp(q, s, out[:, k]) for k in range(P.shape[1])], -1), s[-1]


def tube_frames(c, ref):
    t = unit(np.gradient(c, axis=0)); e = np.empty_like(c)
    v = np.asarray(ref, float); v = v - t[0] * v.dot(t[0]); e[0] = v / np.linalg.norm(v)
    for i in range(1, len(c)):
        v = e[i - 1] - t[i] * e[i - 1].dot(t[i]); e[i] = v / np.linalg.norm(v)
    return t, e, np.cross(t, e)


def knit_tube(mesh, ctrl, W=0.0480, C=0.040, ref=None, rng=None, tag=4, cap=0.9, nmin=5, squash=None, taper=None, point=1.7):
    """Knit a tapering tube (x,y,z,r control points). Wales are decreased, never squashed. squash=(axis, k) flattens it into a fin.
    taper: let columns slim down to this share of W before any are dropped, so cones keep clean straight columns."""
    rng = rng or np.random.default_rng(3)
    S, L = catmull(ctrl); c, r = S[:, :3], S[:, 3].copy(); s = np.linspace(0, L, len(c))
    # rounded tip
    d = L - s; rt = r[np.searchsorted(s, L - r[-1])] if r[-1] > 0 else r[-1]
    if taper: q = np.clip(d / (r[-1] * point), 0, 1); r = r * np.sqrt(1 - (1 - q) ** 2)  # soft pointed end, no shoulder
    m = d < (0 if taper else rt * cap); r[m] = rt * np.sqrt(np.clip(1 - (1 - d[m] / (rt * cap)) ** 2, 0.0, 1)); r = np.maximum(r, 0.006)
    if ref is None: a = np.abs(c[-1] - c[0]); ref = np.eye(3)[int(np.argmin(a))]
    t, e1, e2 = tube_frames(c, ref); q1, q2 = e1, e2
    if squash is not None:
        ax, k_ = unit(np.asarray(squash[0], float)), squash[1]; flat = lambda e, m: e + np.outer(e @ ax, ax) * (m - 1)
        q1, q2, e1, e2 = flat(e1, 1 / k_), flat(e2, 1 / k_), flat(e1, k_), flat(e2, k_)
    n0 = int(round(2 * np.pi * r.max() / W)); M = len(c); ds = s[1]
    A = np.full((n0, M), np.nan); WW = np.full((n0, M), np.nan); act = list(range(n0)); om = np.ones(n0); dying = []
    mid0 = None; peak = False; DEC = 0.14 if taper else 0.085
    for i in range(M):
        peak = peak or r[i] >= r.max() * 0.985
        # a decrease: squeeze one wale away gradually, like knitting two together
        look = min(M - 1, i + int(DEC / ds)); want = max(nmin, int(round(2 * np.pi * r[look] / W)))
        if taper: want = max(nmin, int(round(2 * np.pi * r[look] / (W * (taper + (1 - taper) * r[look] / r.max())))))  # slimmer and fewer, a little at a time
        if peak and len(act) - len(dying) > want and len(dying) < 4:
            ok = [w for j, w in enumerate(act) if w not in dying and act[j - 1] not in dying and act[(j + 1) % len(act)] not in dying]
            if ok: dying.append(int(rng.choice(ok)))
        for w in list(dying):
            om[w] -= 0.8 * ds / DEC
            if om[w] <= 0.2: dying.remove(w); act.remove(w)
        g = np.array(act); wt = om[g] / om[g].sum() * 2 * np.pi; mid = np.cumsum(wt) - wt / 2
        if mid0 is None: mid0 = mid - mid[0]; rot = 0.0; A[g, i] = mid; WW[g, i] = wt * r[i]; last = dict(zip(act, mid)); continue
        rot = np.mean([last[w] for w in act]) - mid.mean(); mid = mid + rot
        last = dict(zip(act, mid)); A[g, i] = mid; WW[g, i] = wt * r[i]
    dr = np.gradient(r, s)
    for w in range(n0):
        k = np.where(~np.isnan(A[w]))[0]
        if len(k) < 8:
            continue
        rad = e1[k] * np.cos(A[w, k])[:, None] + e2[k] * np.sin(A[w, k])[:, None]
        p = c[k] + rad * r[k][:, None]; n = unit(unit(q1[k] * np.cos(A[w, k])[:, None] + q2[k] * np.sin(A[w, k])[:, None]) - t[k] * dr[k][:, None])
        ww = WW[w, k].copy()
        knit_wale(mesh, p, n, ww, C, TUBE, rng, tag=tag, thick=W * 1.10, flip=True, phase=rng.uniform(0, 0.2))
    return c, r, (t, e1, e2)
