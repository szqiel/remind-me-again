"""Write studio_ibl.ktx: the visor's window reflections + soft wool light, in Filament's KTX1 layout.
  blender -b --factory-startup --python scripts/dawgs/ibl.py -- OUT_DIR
"""
import sys, os, struct, json, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np, knit, scene
from studio import LIGHTS
KEY = 0.75  # the spread-out fuzz soaks up a little of the key
RIM = 0.55  # stitches shade each other from these grazing lights
OUT = sys.argv[sys.argv.index('--') + 1]
P = []
for corners, st in LIGHTS['panes'].values():
    C = [knit.unit(np.asarray(scene.az_dir(*c[1:]) if c[0] == 'az' else scene.refl_dir(*c))) for c in corners]; m = np.sum(C, 0); pl = []
    for p, q in zip(C, C[1:] + C[:1]):
        n = knit.unit(np.cross(p, q)); pl.append(n * np.sign(n.dot(m)))
    P.append((np.array(pl), st))
def env(d, soft):  # d: glTF directions (y up) -> radiance
    b = np.stack([d[..., 0], -d[..., 2], d[..., 1]], -1); v = np.zeros(d.shape[:-1])
    for pl, st in P: v = np.maximum(v, st * np.clip((b @ pl.T).min(-1) / soft + 0.5, 0, 1))
    return v
FACE = [lambda s, t: (1 + 0 * s, -t, -s), lambda s, t: (-1 + 0 * s, -t, s), lambda s, t: (s, 1 + 0 * s, t), lambda s, t: (s, -1 + 0 * s, -t), lambda s, t: (s, -t, 1 + 0 * s), lambda s, t: (-s, -t, -1 + 0 * s)]
def f11(v, mb):  # small unsigned float, 5-bit exponent
    v = np.maximum(v, 0); e = np.floor(np.log2(np.maximum(v, 2 ** -14))).clip(-14, 15); m = np.round((v / 2.0 ** e - 1) * (1 << mb)); up = m >= (1 << mb); e = e + up; m = np.where(up, 0, m)
    return np.where(v < 2 ** -14, 0, ((e + 15).astype(np.uint32) << mb) | np.maximum(m, 0).astype(np.uint32)).astype(np.uint32)
N0 = 256; L = int(math.log2(N0)) - 3; rng = np.random.default_rng(0); mips = []
for l in range(L):
    n = N0 >> l; c = (np.arange(n) + 0.5) / n * 2 - 1; S, T = np.meshgrid(c, c); faces = []
    lod = max(l - 0.9, 0) / (L - 1); pr = 1 - math.sqrt(1 - lod);  # (only glass reflects, so the first step stays crisp) inverse of Filament's roughness-to-mip mapping
    a = max(pr * pr, 1e-3)
    for F in FACE:
        d = knit.unit(np.stack(F(S, T), -1))
        if l == 0: v = env(d, 0.012)
        else:
            k = 192; u1, u2 = (np.arange(k) + rng.random()) / k, (np.arange(k) * 0.61803398875) % 1; ct = np.sqrt((1 - u1) / (1 + (a * a - 1) * u1)); st = np.sqrt(1 - ct * ct)
            up = np.where(np.abs(d[..., 1:2]) < 0.9, [[[0, 1, 0]]], [[[1, 0, 0]]]); tx = knit.unit(np.cross(up, d)); ty = np.cross(d, tx); acc = 0; wt = 0
            for i in range(k):
                h = tx * st[i] * np.cos(2 * np.pi * u2[i]) + ty * st[i] * np.sin(2 * np.pi * u2[i]) + d * ct[i]; r = 2 * ct[i] * h - d; w = max(2 * ct[i] ** 2 - 1, 0)
                if w > 0: acc = acc + env(r, 0.03) * w; wt += w
            v = acc / wt
        faces.append((f11(v, 6) | (f11(v, 6) << 11) | (f11(v, 5) << 22)).astype('<u4').tobytes())
    mips.append(faces)
# diffuse: fit Filament's 3-band polynomial to irradiance/pi from every studio light, so the app needs no real light or shadow map
g = rng.normal(size=(6000, 3)); g /= np.linalg.norm(g, axis=1, keepdims=True); E = np.tile(np.array([1.0, 0.93, 0.84]) * LIGHTS['ambient'] * 1.3, (len(g), 1))
for nme, A in LIGHTS['areas'].items():
    p = np.array(A['loc'], float); p = np.array([p[0], p[2], -p[1]]); w = KEY if nme == 'Key' else RIM if nme.startswith('Rim') else 0.8
    v = p - 1.15 * g; d = np.linalg.norm(v, axis=1); E += (np.clip((v * g).sum(1) / d, 0, None) * A['power'] * w / (np.pi * d * d) / np.pi)[:, None] * np.array(A['color'])  # the side nearest a light gets more of it
x, y, z = g.T; B = np.stack([1 + 0 * x, y, z, x, y * x, y * z, 3 * z * z - 1, z * x, x * x - y * y], -1); sh = np.linalg.lstsq(B, E, rcond=None)[0]
txt = '\n'.join(' '.join(f'{q:.6f}' for q in r) for r in sh).encode() + b'\0'; kv = b'sh\0' + txt; kv = struct.pack('<I', len(kv)) + kv + b'\0' * (-len(kv) % 4)
hd = b'\xabKTX 11\xbb\r\n\x1a\n' + struct.pack('<13I', 0x04030201, 0x8C3A, 1, 0x1907, 0x8C3A, 0x1907, N0, N0, 0, 0, 6, L, len(kv))
with open(os.path.join(OUT, 'studio_ibl.ktx'), 'wb') as fh:
    fh.write(hd + kv)
    for f in mips: fh.write(struct.pack('<I', len(f[0])) + b''.join(f))
json.dump(dict(sh=sh.tolist()), open(os.path.join(OUT, 'studio_light.json'), 'w'), indent=1)
print('IBL ok', os.path.getsize(os.path.join(OUT, 'studio_ibl.ktx')) // 1024, 'KB')
