"""Bake the yarn model onto a light mesh and write a compact .glb for Filament.
  blender -b --factory-startup --python scripts/dawgs/phone.py -- ucup --out DIR [--tex 2048]
"""
import sys, os, time, json, struct, argparse, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np
from mathutils import Vector
import knit, scene
from studio import LIGHTS

ap = argparse.ArgumentParser(); ap.add_argument('who'); ap.add_argument('--out'); ap.add_argument('--tex', type=int, default=2048)
ap.add_argument('--step', type=float, default=0.032); ap.add_argument('--cards', type=int, default=12000); ap.add_argument('--ao', type=int, default=48); ap.add_argument('--fibre', type=float, default=0.55, help='baked fibres per yarn vertex'); ap.add_argument('--nscale', type=float, default=0.5); ap.add_argument('--shadow', type=float, default=0.8); ap.add_argument('--aob', type=float, default=0.8); ap.add_argument('--aos', type=float, default=0.3); ap.add_argument('--bright', type=float, default=1.0); ap.add_argument('--grain', type=float, default=0.6); ap.add_argument('--reuse', action='store_true', help='reuse the last bake; only valid while geometry is unchanged'); ap.add_argument('--keep-shadow', action='store_true', help='bake again but reuse the soft shadow; same condition')
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); D = importlib.import_module(A.who); T = time.time()
say = lambda *a: print('PHONE', *a, round(time.time() - T, 1), flush=True)
scene.reset(); root = bpy.data.objects.new('dawg_root', None); bpy.context.scene.collection.objects.link(root)
H = knit.Hood(**getattr(D, 'HOOD', {})); wool = scene.wool_material(); colour = getattr(D, 'colour', lambda V, tag: np.array(D.WOOL)[None])
lin = scene.flat_material('Lining', tuple(c * 0.42 for c in getattr(D, 'LINING', D.WOOL))); scene.underlay(H, root, lin)

# ---- high-poly parts + matching light grids (P, N, uv size)
parts = []
fm, fnt = scene.new_mat('Fibre'); fa = scene.N(fnt, 'ShaderNodeAttribute'); fa.attribute_name = 'yarn'; fe = scene.N(fnt, 'ShaderNodeEmission'); fnt.links.new(fa.outputs['Color'], fe.inputs['Color'])
fnt.links.new(fe.outputs[0], scene.N(fnt, 'ShaderNodeOutputMaterial').inputs['Surface']); fibres = {}
def fibre_mesh(name, yo, col, count, length=0.013, rad=0.00085, lift=0.55, pts=4):
    """Real wool fibres as thin ribbons lying over the yarn, baked into the colour and normal maps."""
    me = yo.data; rng = np.random.default_rng(5); n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); nr = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get('vector', nr)
    i = rng.integers(0, n, count); q, nn = co.reshape(-1, 3)[i].astype(float), nr.reshape(-1, 3)[i].astype(float); t = knit.unit(np.cross(nn, rng.normal(size=(count, 3)))); bt = np.cross(nn, t)
    ln = length * np.exp(rng.normal(0, 0.4, count)); d = knit.unit(nn * (lift * rng.uniform(0.3, 1.5, count))[:, None] + t); curl = rng.normal(0, 1.1, count)[:, None]; droop = rng.uniform(0.2, 1.1, count)[:, None]; L, R_ = [], []
    for k in range(pts):
        w = knit.unit(np.cross(d, nn)) * rad * (1 - 0.7 * k / (pts - 1)); L.append(q - w); R_.append(q + w); q = q + d * (ln / (pts - 1))[:, None]; d = knit.unit(d + (bt * curl - nn * droop) * (1.1 / pts) + rng.normal(0, 0.12, (count, 3)))
    V_ = np.stack(L + R_, 1).reshape(-1, 3); b = np.arange(count)[:, None] * 2 * pts; F_ = np.concatenate([b + [k, pts + k, pts + k + 1, k + 1] for k in range(pts - 1)])
    o = scene.mesh_obj(name, V_, F_, root, fm); c = col[i].copy(); c[:, :3] = np.clip(c[:, :3] * rng.uniform(0.80, 1.28, count)[:, None], 0, 0.95); scene.attr(o.data, 'yarn', 'FLOAT_COLOR', np.repeat(c, 2 * pts, 0)); o.hide_render = True; return o
def high(name, fn):
    ym = knit.YarnMesh(); r = fn(ym); o, c = scene.yarn_object(name, ym, colour, root, wool)  # baked fibres keep the yarn's own colour: lightened ones read as scratches on dark wool
    if not A.reuse: fibres[name] = fibre_mesh(name + '_fibre', o, c, int(len(c) * A.fibre))
    return o, r

st = A.step; BACK = 0.42
def grid_hood():
    al0 = lambda th: H.a_open(th) - 0.010
    na, nb = int((2.35 - BACK) / st), int(2 * np.pi / st * 0.92); th = np.linspace(0, 2 * np.pi, nb + 1) + 0.6; q = np.linspace(0, 1, na)[:, None]
    al = al0(th)[None] + (np.pi - BACK + 0.02 - al0(th)[None]) * q; P, N = H.point(al, np.broadcast_to(th, al.shape)); return P, N, (6.28, 2.35 - BACK)

def grid_back():  # the back of the head gets its own square-to-disc patch, so the texture never pinches to a point
    g = np.linspace(-1, 1, int(2 * BACK / st) + 1); a, b = np.meshgrid(g, g, indexing='ij'); big = np.abs(a) > np.abs(b); r = np.where(big, a, b)
    with np.errstate(divide='ignore', invalid='ignore'): ph = np.where(big, np.pi / 4 * b / a, np.pi / 2 - np.pi / 4 * a / b)
    ph = np.nan_to_num(ph); th = ph + np.where(r < 0, np.pi, 0); P, N = H.point(np.pi - np.maximum(np.abs(r) * BACK, 1e-3), th); return P, N, (2 * BACK, 2 * BACK)

def grid_cuff(r_out=0.058, r_fwd=0.070, lift=0.045):
    nb = int(4.5 / st); th = np.linspace(0, 2 * np.pi, nb + 1); c, o, f = knit.cuff_frame(H, np.linspace(0, 2 * np.pi, 721), lift)
    pick = lambda a: np.stack([np.interp(th, np.linspace(0, 2 * np.pi, 721), a[:, k]) for k in range(3)], -1); c, o, f = pick(c), pick(o), pick(np.array(f))
    ph = np.linspace(-1.25, np.pi + 0.75, 20)[::-1, None, None]; P = c[None] + o[None] * (r_out * np.cos(ph)) + f[None] * (r_fwd * np.sin(ph))
    return P, knit.unit(o[None] * (np.cos(ph) / r_out) + f[None] * (np.sin(ph) / r_fwd)), (4.5, 0.335)

def grid_tube(c, r, fr):
    st = A.step * (1.4 if len(D.parts()) > 6 else 1.0)  # many small spikes: coarser each, same budget
    t, e1, e2 = fr; s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); na = int(s[-1] / st); nb = int(2 * np.pi * r.max() / st)
    ii = np.searchsorted(s, np.linspace(0, s[-1], na)).clip(0, len(c) - 1); ph = -np.linspace(0, 2 * np.pi, nb + 1)[None, :, None]
    e = e1[ii, None] * np.cos(ph) + e2[ii, None] * np.sin(ph); dr = np.gradient(r, s)[ii, None, None]
    return c[ii, None] + e * r[ii, None, None], knit.unit(e - t[ii, None] * dr), (s[-1], 2 * np.pi * r.max())

ho, _ = high('hi_hood', lambda ym: knit.knit_hood(ym, H, **getattr(D, 'KNIT', {}))); parts.append(('hood', ho, *grid_hood())); parts.append(('back', ho, *grid_back()))
cu, _ = high('hi_cuff', lambda ym: knit.knit_cuff(ym, H, **getattr(D, 'CUFF', {}))); parts.append(('cuff', cu, *grid_cuff(**{k: v for k, v in getattr(D, 'CUFF', {}).items() if k in ('r_out', 'r_fwd')})))
for i, (ctrl, kw) in enumerate(D.parts()):
    o, (c, r, fr) = high(f'hi_{i}', lambda ym: knit.knit_tube(ym, ctrl, rng=np.random.default_rng(20 + i), **kw)); scene.tube_lining(f'lin_{i}', c, r, fr, root, lin)
    P, N, sz = grid_tube(c, r, fr); parts.append((f'part{i}', o, P.transpose(1, 0, 2)[:, :], N.transpose(1, 0, 2), (sz[0], sz[1])))
say('high-poly')

# ---- shelf-pack one atlas (u = grid axis 1, v = grid axis 0)
order = sorted(range(len(parts)), key=lambda i: -parts[i][4][1]); W0 = max(6.4, 1.06 * sum((p[4][0] + 0.05) * (p[4][1] + 0.05) for p in parts) ** 0.5, max(p[4][0] for p in parts) + 0.1); pad = 0.05; x = y = pad; sh = 0; slot = {}
for i in order:
    w, h = parts[i][4]
    if x + w + pad > W0: x = pad; y += sh + pad; sh = 0
    slot[i] = (x, y, w, h); x += w + pad; sh = max(sh, h)
H0 = y + sh + pad; say(f'atlas {W0:.2f} x {H0:.2f}')

def blur(h, wrap):
    for _ in range(1):
        p = np.pad(h, ((1, 1), (0, 0)), 'edge'); h = (p[:-2] + 2 * h + p[2:]) / 4
        p = np.pad(h, ((0, 0), (1, 1)), 'wrap' if wrap else 'edge'); h = (p[:, :-2] + 2 * h + p[:, 2:]) / 4
    return h

lows = []
for i, (name, hi, P, N, sz) in enumerate(parts):
    a, b = P.shape[:2]; tube = name.startswith('part'); hts = np.zeros((a, b)); up = 0.07
    for ia in range(a):
        for ib in range(b):
            ok, loc, *_ = hi.ray_cast(Vector(P[ia, ib] + N[ia, ib] * up), Vector(-N[ia, ib]), distance=0.12)
            hts[ia, ib] = (loc - Vector(P[ia, ib])).dot(Vector(N[ia, ib])) if ok else 0.004
    hts = blur(hts, False)
    if tube: hts[-1] = hts[0] = (hts[0] + hts[-1]) / 2
    elif name != 'back': hts[:, -1] = hts[:, 0] = (hts[:, 0] + hts[:, -1]) / 2
    Q = P + N * (hts + 0.002)[..., None]; x, y, w, h = slot[i]
    u = (x + np.linspace(0, 1, b) * w) / W0; v = (y + np.linspace(0, 1, a) * h) / H0; U, V = np.meshgrid(u, v)
    ga, gb = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); full = np.stack([ga * b + gb, ga * b + gb + 1, (ga + 1) * b + gb + 1, (ga + 1) * b + gb], -1).reshape(-1, 4)
    n0 = np.cross(Q.reshape(-1, 3)[full[:, 1]] - Q.reshape(-1, 3)[full[:, 0]], Q.reshape(-1, 3)[full[:, 3]] - Q.reshape(-1, 3)[full[:, 0]])
    if (n0 * N.reshape(-1, 3)[full[:, 0]]).sum() < 0: full = full[:, ::-1]
    weld = np.arange(a * b).reshape(a, b)
    if tube: weld[-1] = weld[0]
    elif name != 'back': weld[:, -1] = weld[:, 0]
    weld = weld.ravel(); o = scene.mesh_obj('lo_' + name, Q.reshape(-1, 3), weld[full], root); me = o.data
    assert len(me.polygons) == len(full), (name, len(me.polygons), len(full))
    uvl = me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv', np.stack([U, V], -1).reshape(-1, 2)[full.ravel()].astype(np.float32).ravel())
    lows.append(dict(name=name, hi=hi, obj=o, full=full, weld=weld, Q=Q.reshape(-1, 3), uv=np.stack([U, V], -1).reshape(-1, 2)))
say('light mesh', sum(len(l['Q']) for l in lows), 'verts', sum(2 * len(l['full']) for l in lows), 'tris')

# ---- bake
scene.cycles(8); sc = bpy.context.scene; sc.world = bpy.data.worlds.new('W'); sc.world.light_settings.distance = 0.45
bm = bpy.data.materials.new('BakeTarget'); bm.use_nodes = True; tn = bm.node_tree.nodes.new('ShaderNodeTexImage'); bm.node_tree.nodes.active = tn
for l in lows: l['obj'].data.materials.append(bm); l['obj'].hide_render = True
nt = wool.node_tree; pb = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = pb.inputs['Base Color'].links[0].from_socket
def bake(kind, size, samples):
    im = bpy.data.images.new(kind, size, size, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; tn.image = im; sc.cycles.samples = samples
    if kind == 'EMIT':
        em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(src, em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
    for l in lows:
        bpy.ops.object.select_all(action='DESELECT'); l['hi'].select_set(True); f = fibres.get(l['hi'].name)
        for o in fibres.values(): o.hide_render = o is not f or kind == 'AO'
        if f and kind != 'AO': f.select_set(True)
        l['obj'].hide_render = False; l['obj'].select_set(True); bpy.context.view_layer.objects.active = l['obj']
        bpy.ops.object.bake(type=kind, use_selected_to_active=True, cage_extrusion=0.035, max_ray_distance=0.09, margin=10, use_clear=False, normal_space='TANGENT'); l['obj'].hide_render = True
    if kind == 'EMIT': nt.links.new(pb.outputs[0], out.inputs['Surface'])
    p = np.empty(size * size * 4, np.float32); im.pixels.foreach_get(p); say('baked', kind); return p.reshape(size, size, 4)[..., :3]
tmp = os.path.join(A.out, '_tex'); os.makedirs(tmp, exist_ok=True); cache = os.path.join(tmp, D.SLUG + '_bake.npz')
if A.reuse: z = np.load(cache); nrm, alb, ao = z['nrm'].astype(np.float32), z['alb'].astype(np.float32), z['ao'].astype(np.float32)
else:
    nrm = bake('NORMAL', A.tex, 10); alb = bake('EMIT', A.tex, 10); ao = bake('AO', A.tex // 2, A.ao)[..., 0]
    np.savez(cache, nrm=nrm.astype(np.float16), alb=alb.astype(np.float16), ao=ao.astype(np.float16))
nrm[np.abs(nrm).sum(-1) < 1e-4] = (0.5, 0.5, 1)
# texels whose ray slipped between strands take the average of their neighbours instead of black
def gauss(a, s): f = [np.exp(-2 * (np.pi * s * np.fft.fftfreq(n)) ** 2) for n in a.shape]; return np.fft.ifft2(np.fft.fft2(a) * f[0][:, None] * f[1][None]).real
hit = (alb.sum(-1) > 1e-3).astype(float); den = np.maximum(gauss(hit, 8), 1e-4); alb = np.where(hit[..., None] > 0, alb, np.stack([np.clip(gauss(alb[..., i] * hit, 8), 0, None) / den for i in range(3)], -1)).astype(np.float32)
# split AO: keep the broad shading (under horns, chin), soften the per-stitch part so the wool reads fluffy
mk = (ao > 1e-4).astype(float); lo = gauss(ao * mk, 10) / np.maximum(gauss(mk, 10), 1e-3); lo = np.where(mk > 0, lo, 1.0); hi_ = np.clip(ao / np.maximum(lo, 1e-3), 0.05, 1.25)
lo = np.clip(lo / np.percentile(lo[mk > 0], 88), 0, 1); say('AO broad p5/p50', np.percentile(lo[mk > 0], (5, 50)).round(2))
# pale wool bounces light into its own creases, dark wool swallows it: the darker the yarn, the deeper the stitch shading
sl = gauss(alb.mean(-1), 10)[::2, ::2]; dark = np.clip(1 - sl / 0.5, 0, 1); DK = float(dark[mk > 0].mean()); say('darkness', round(DK, 2)); ao = np.clip(lo ** A.aob * hi_ ** (A.aos + 0.45 * dark) * np.clip(1.15 * gauss(hi_, 2.0), 0.05, 1) ** (1.1 * dark), 0, 1).astype(np.float32); hiF = np.repeat(np.repeat(np.clip(lo * hi_, 0, 1), 2, 0), 2, 1).astype(np.float32)
ao = np.where(mk > 0, ao, np.clip(gauss(ao * mk, 4) / np.maximum(gauss(mk, 4), 1e-3), 0.3, 1)).astype(np.float32); aoF = np.repeat(np.repeat(ao, 2, 0), 2, 1)
# light bouncing between strands warms and softens the creases, so darken by AO per channel
wa = np.array([0.06, 0.17, 0.30], np.float32); alb = alb * (1 - (1 - hiF[..., None]) * wa) * (1 - (1 - np.repeat(np.repeat(lo, 2, 0), 2, 1)[..., None]) * np.array([0.0, 0.10, 0.22])).astype(np.float32)
alb = alb * A.bright
lum = alb.mean(-1); grain = lum / np.maximum(gauss(lum, 1.6), 1e-3); alb = np.clip(alb * (np.clip(grain, 0.5, 1.8) ** A.grain)[..., None], 0, 0.95).astype(np.float32)  # keep single fibres readable after the texture averages them
to_s = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - 0.055)
def save(name, px, fmt, q=88):
    h, w = px.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=px.shape[2] == 4); im.colorspace_settings.name = 'Non-Color'
    f = np.ones((h, w, 4), np.float32); f[..., :px.shape[2]] = np.clip(px, 0, 1); im.pixels.foreach_set(f.ravel()); p = os.path.join(tmp, name + ('.jpg' if fmt == 'JPEG' else '.png'))
    s = sc.render.image_settings; im.filepath_raw = p; im.file_format = fmt; im.save(quality=q) if fmt == 'JPEG' else im.save(); return open(p, 'rb').read()
def half(n): q = n * 2 - 1; q = knit.unit(q[::2, ::2] + q[1::2, ::2] + q[::2, 1::2] + q[1::2, 1::2]); return q / 2 + 0.5  # wool is soft, so half size reads better and takes a quarter of the memory
img = {}
img['base'] = (save('base', to_s(alb * aoF[..., None]), 'JPEG', 86), 'image/jpeg'); img['normal'] = (save('normal', half(nrm), 'JPEG', 84), 'image/jpeg')

# ---- fuzz tuft sheet: 4 tiles of soft curved fibres
TW, TH = 256, 128; F = np.zeros((TH, TW * 4)); rng = np.random.default_rng(4); yy, xx = np.mgrid[0:TH, 0:TW]
for t in range(4):
    tile = np.zeros((TH, TW))
    for j in range(64):
        x0 = rng.uniform(20, TW - 20); L = TH * (rng.uniform(0.25, 0.62) if j % 5 else rng.uniform(0.6, 0.98)); lean = rng.normal(0, 26); bend = rng.normal(0, 26); q = np.clip(yy / L, 0, 1)
        slope = np.hypot(1, (lean + 2 * bend * q) / L); d = np.abs(xx - (x0 + lean * q + bend * q * q)) / slope; wd = 0.95 * (1 - 0.5 * q); a = np.clip(wd + 0.5 - d, 0, 1) * (yy < L) * np.clip((L - yy) / (0.3 * L), 0, 1) ** 0.5 * rng.uniform(0.6, 1); tile = np.maximum(tile, a)
    F[:, t * TW:(t + 1) * TW] = tile * 0.8
img['tuft'] = (save('tuft', np.concatenate([np.ones((TH, TW * 4, 3)), F[..., None]], -1), 'PNG'), 'image/png')
# ---- LED sheet: left tile = eye, right tile = glow
E = D.EYES; S = 256; sdf = scene.SDF[E['kind']]; er = max(E['w'], E['h']) / 2 * 1.08; hr = max(E['w'], E['h']) / 2 + E.get('halo_r', 0.20)
def tile(r): g = (np.arange(S) + 0.5) / S * 2 - 1; X, Z = np.meshgrid(g * r, g * r); return sdf(X, Z, E)
eyeA = np.clip(0.5 - tile(er) / (2 * er / S), 0, 1); dd = np.maximum(tile(hr), 0)
gl = (E.get('g1', 0.55) * np.exp(-dd / 0.014) + E.get('g2', 0.085) * np.exp(-dd / 0.055)) * np.clip(1 - dd / (hr - max(E['w'], E['h']) / 2), 0, 1) ** 2
hc = np.array(getattr(D, 'HALO', (0.55, 0.72, 1.0))); led = np.ones((S, 2 * S, 4), np.float32); led[:, :S, 3] = eyeA; ga_ = np.sqrt(gl); led[:, S:, :3] = to_s(hc * ga_[..., None]); led[:, S:, 3] = ga_  # Filament blends in linear light
img['led'] = (save('led', led, 'PNG'), 'image/png'); say('textures')

# ---- glTF writer (Y up, facing +Z)
G = dict(asset=dict(version='2.0', generator='again-dawgs'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='dawg_root', children=[])], meshes=[], accessors=[], bufferViews=[], materials=[],
         textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], extensionsUsed=['KHR_materials_unlit', 'KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'])
buf = bytearray(); y_up = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
def view(b, target=None):
    while len(buf) % 4: buf.append(0)
    G['bufferViews'].append({k: v for k, v in dict(buffer=0, byteOffset=len(buf), byteLength=len(b), target=target).items() if v is not None}); buf.extend(b); return len(G['bufferViews']) - 1
def acc(a, typ, comp, norm=False, mm=False, target=34962):
    d = dict(bufferView=view(a.tobytes(), target), componentType=comp, count=len(a), type=typ)
    if norm: d['normalized'] = True
    if mm: d['min'] = [float(q) for q in a.min(0)]; d['max'] = [float(q) for q in a.max(0)]
    G['accessors'].append(d); return len(G['accessors']) - 1
i16 = lambda a: np.concatenate([np.round(np.clip(a, -1, 1) * 32767), np.zeros((len(a), 4 - a.shape[1]))], 1).astype('<i2')
def prim(V, N, uv, idx, mat, tan=None, col=None):
    at = dict(POSITION=acc(V.astype('<f4'), 'VEC3', 5126, mm=True)); n = i16(N); at['NORMAL'] = acc_n(n)
    if uv is not None: at['TEXCOORD_0'] = acc(np.round(np.clip(uv, 0, 1) * 65535).astype('<u2'), 'VEC2', 5123, True)
    if tan is not None: at['TANGENT'] = acc(i16(tan), 'VEC4', 5122, True)
    if col is not None: at['COLOR_0'] = acc(np.round(np.clip(col if col.shape[1] == 4 else np.c_[col, np.ones(len(col))], 0, 1) * 255).astype('u1'), 'VEC4', 5121, True)
    I = idx.astype('<u2' if len(V) < 65535 else '<u4'); return dict(attributes=at, indices=acc(I.ravel(), 'SCALAR', 5123 if len(V) < 65535 else 5125, target=34963), material=mat)
def acc_n(n):  # VEC3 short with 8-byte stride
    v = view(n.tobytes(), 34962); G['bufferViews'][v]['byteStride'] = 8; G['accessors'].append(dict(bufferView=v, componentType=5122, normalized=True, count=len(n), type='VEC3')); return len(G['accessors']) - 1
tex = {}
def texture(k):
    if k not in tex:
        b, m = img[k]; G['images'].append(dict(name=k, bufferView=view(b), mimeType=m)); G['textures'].append(dict(source=len(G['images']) - 1, sampler=0)); tex[k] = len(G['textures']) - 1
    return dict(index=tex[k])
def material(**m): G['materials'].append(m); return len(G['materials']) - 1
def node(name, prims, t=None, parent=0):
    G['meshes'].append(dict(name=name, primitives=prims)); n = dict(name=name, mesh=len(G['meshes']) - 1)
    if t is not None: n['translation'] = [float(q) for q in t]
    G['nodes'].append(n); G['nodes'][parent].setdefault('children', []).append(len(G['nodes']) - 1)
mw = material(name='Wool', pbrMetallicRoughness=dict(baseColorTexture=texture('base'), metallicFactor=0, roughnessFactor=1), normalTexture=dict(texture('normal'), scale=round(A.nscale + 0.35 * DK, 3)))  # plain material on purpose: specular/sheen extensions double the GPU cost and grey the wool
# soft shadow from overhead light: for every vertex, how much of a broad light above and in front can it see? Averaged over a wide
# spread of headings so it stays believable however the app turns the Dawg, and it costs the phone nothing.
def soft_shadow():
    from mathutils.bvhtree import BVHTree
    pv = np.concatenate([l['Q'] for l in lows]); pf = []; k = 0
    for l in lows: pf.append(l['full'] + k); k += len(l['Q'])
    tree = BVHTree.FromPolygons([tuple(q) for q in pv], [tuple(int(i) for i in f) for f in np.concatenate(pf)]); rng = np.random.default_rng(3); m = 96
    az = np.radians(np.concatenate([rng.normal(-31, 32, m * 3 // 4), rng.uniform(-180, 180, m // 4)])); el = np.radians(rng.normal(48, 13, m).clip(15, 85)); D_ = np.stack([np.sin(az) * np.cos(el), -np.cos(az) * np.cos(el), np.sin(el)], -1)
    res = []
    for l in lows:
        n = l['n']; c = np.clip(n @ D_.T, 0, None); v = np.zeros(len(n)); w = c.sum(1) + 1.5
        for i in range(len(n)):
            o = Vector(l['Q'][i] + n[i] * 0.02); v[i] = 1.5 + sum(c[i, j] for j in range(m) if c[i, j] > 0.02 and tree.ray_cast(o, Vector(D_[j]), 2.5)[0] is None)
        res.append(v / w)
    return np.clip(np.concatenate(res), 0, 1)
flip = lambda uv: np.stack([uv[:, 0], 1 - uv[:, 1]], -1)
VV, NN, TT, UU, II, off = [], [], [], [], [], 0
for l in lows:
    me = l['obj'].data; me.calc_tangents(uvmap='UVMap'); nl = len(me.loops); tg = np.empty(nl * 3, np.float32); me.loops.foreach_get('tangent', tg); sg = np.empty(nl, np.float32); me.loops.foreach_get('bitangent_sign', sg)
    vn = np.empty(len(me.vertices) * 3, np.float32); me.vertex_normals.foreach_get('vector', vn); vn = vn.reshape(-1, 3)[l['weld']]; f = l['full']; n = len(l['Q'])
    t = np.zeros((n, 3)); np.add.at(t, f.ravel(), tg.reshape(-1, 3)); s = np.ones(n); s[f.ravel()] = sg; l['n'] = vn
    VV.append(y_up(l['Q'][l['weld']])); NN.append(y_up(vn)); TT.append(np.c_[y_up(knit.unit(t)), s]); UU.append(flip(l['uv'])); II.append(np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) + off); off += n
V, Nn, U, I = map(np.concatenate, (VV, NN, UU, II)); sf = os.path.join(tmp, D.SLUG + '_shadow.npy')
if (A.reuse or A.keep_shadow) and os.path.exists(sf): shade = np.load(sf)
else: shade = soft_shadow(); np.save(sf, shade)
say('soft shadow p2/p20/p50', np.percentile(shade, (2, 20, 50)).round(2)); sv = 0.30 + 0.70 * np.clip(shade, 0.02, 1)[:, None] ** (A.shadow * np.array([0.90, 1.0, 1.10])); node('hood_mesh', [prim(V, Nn, U, I, mw, tan=np.concatenate(TT), col=sv)]); tris = len(I)
# fuzz cards, shaded with the surface normal so they melt into the wool
rng = np.random.default_rng(8); e1, e2 = V[I[:, 1]] - V[I[:, 0]], V[I[:, 2]] - V[I[:, 0]]; ar = np.linalg.norm(np.cross(e1, e2), axis=1); k = rng.choice(len(I), A.cards, p=ar / ar.sum())
r1, r2 = rng.random((2, A.cards, 1)); m = r1 + r2 > 1; r1, r2 = np.where(m, 1 - r1, r1), np.where(m, 1 - r2, r2); bl = lambda a: a[I[k, 0]] * (1 - r1 - r2) + a[I[k, 1]] * r1 + a[I[k, 2]] * r2
p, n, uv = bl(V), knit.unit(bl(Nn)), bl(U); tz = A.tex; px = ((uv * [1, -1] + [0, 1]) * tz).astype(int).clip(0, tz - 1); soft = np.stack([gauss(alb[..., i], 5) for i in range(3)], -1).astype(np.float32); c = alb[px[:, 1], px[:, 0]] * 0.6 + 0.45 * soft[px[:, 1], px[:, 0]] + np.minimum(getattr(D, 'FUZZ', 0.0), 0.15 * soft[px[:, 1], px[:, 0]])
wd = knit.unit(np.cross(n, rng.normal(size=n.shape))); updir = knit.unit(n + np.cross(wd, n) * rng.normal(0, 0.28, (len(n), 1))); w = rng.uniform(0.036, 0.050, (len(n), 1)); h = rng.uniform(0.023, 0.034, (len(n), 1)); b0 = p - n * 0.007
CV = np.stack([b0 - wd * w, b0 + wd * w, b0 + wd * w + updir * h, b0 - wd * w + updir * h], 1).reshape(-1, 3); ti = rng.integers(0, 4, len(n)); cu = np.stack([np.stack([(ti + a) / 4, np.full(len(n), b)], -1) for a, b in ((0.02, 0.995), (0.98, 0.995), (0.98, 0.0), (0.02, 0.0))], 1).reshape(-1, 2)
CI = (np.array([[0, 1, 2], [0, 2, 3]])[None] + np.arange(len(n))[:, None, None] * 4).reshape(-1, 3)
mf = material(name='WoolFuzz', alphaMode='BLEND', doubleSided=True, pbrMetallicRoughness=dict(baseColorTexture=texture('tuft'), metallicFactor=0, roughnessFactor=1))
fc = np.clip(0.78 * (1 - 0.3 * DK) * c * bl(sv) ** 1.3 * aoF[px[:, 1], px[:, 0]][:, None], 0, 1); fl = fc.mean(1, keepdims=True)
fc = np.c_[fc, np.clip(1.25 * fl / (fl + 0.012), 0, 1)]  # every surface reflects ~4% white, which outshines near-black wool: let those hairs fade
node('fuzz_mesh', [prim(CV, np.repeat(n, 4, 0), cu, CI, mf, col=np.repeat(fc, 4, 0))]); tris += len(CI)
# visor
def cap(k, inset, nr, na):
    q = np.sqrt(np.linspace(0, 1, nr))[:, None]; ph = np.linspace(0, 2 * np.pi, na + 1)[None]; x = q * np.cos(ph) * scene.DOME['rx'] * k; z = q * np.sin(ph) * scene.DOME['rz'] * k; P = np.stack([x, scene.dome_y(x, z, inset=inset), z], -1); return P, knit.unit(P - [0, scene.DOME['cy'], 0])
def gridprim(P, N, mat, uv=None):
    a, b = P.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); f = np.stack([i * b + j, i * b + j + 1, (i + 1) * b + j + 1, (i + 1) * b + j], -1).reshape(-1, 4); P, N = P.reshape(-1, 3), N.reshape(-1, 3)
    fn = np.cross(P[f[:, 1]] - P[f[:, 0]], P[f[:, 2]] - P[f[:, 0]]); f = f if (fn * N[f[:, 0]]).sum() > 0 else f[:, ::-1]; I = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); return prim(y_up(P), y_up(N), uv, I, mat)
node('visor_cavity', [gridprim(*cap(1.05, 0.07, 10, 48), material(name='VisorBlack', pbrMetallicRoughness=dict(baseColorFactor=[0.0012, 0.0012, 0.0014, 1], metallicFactor=0, roughnessFactor=1)))])
f = np.linspace(0, np.pi, 8)[:, None]; ph = np.linspace(0, 2 * np.pi, 65)[None]; kk = 0.985 + 0.13 * f / np.pi; x, z = scene.DOME['rx'] * kk * np.cos(ph), scene.DOME['rz'] * kk * np.sin(ph); GP = np.stack([x, -0.735 - 0.035 * np.sin(f) + 0 * ph, z], -1); back = lambda r: r + [0, 0.075, 0]; GP = np.concatenate([back(GP[:1]), GP, back(GP[-1:])])  # side walls reach back to the glass and cuff
GN = knit.unit(np.stack([np.cos(ph) * -np.cos(f), -np.sin(f) + 0 * ph, np.sin(ph) * -np.cos(f)], -1)); GN = np.concatenate([GN[:1], GN, GN[-1:]])
node('visor_gasket', [gridprim(GP, GN, material(name='VisorGasket', pbrMetallicRoughness=dict(baseColorFactor=[0.0045, 0.0045, 0.0036, 1], metallicFactor=0, roughnessFactor=1), extensions=dict(KHR_materials_unlit={})))])
unl = dict(KHR_materials_unlit={}); ml = material(name='LED', alphaMode='BLEND', pbrMetallicRoughness=dict(baseColorTexture=texture('led')), extensions=unl); mh = material(name='LEDGlow', alphaMode='BLEND', pbrMetallicRoughness=dict(baseColorTexture=texture('led')), extensions=unl)
# eye_gaze sits at the centre of the glass sphere: ROTATE it to look around (the eyes then slide along the curve and never cut
# into the glass); scale eye_* / eye_halo_* in Y to blink. GLASS leaves enough depth for a squashed eye to stay in front.
GLASS = 0.012; hub = np.array([0, scene.DOME['cy'], 0.0]); G['nodes'].append(dict(name='eye_gaze', translation=[float(q) for q in y_up(hub)])); GAZE = len(G['nodes']) - 1; G['nodes'][0]['children'].append(GAZE)
for sg, side in ((-1, 'left'), (1, 'right')):
    c = np.array([sg * E['dx'], float(scene.dome_y(sg * E['dx'], E['z'], inset=-0.008)), E['z']])
    for nm, r, ins, u0, mt in (('eye_halo_' + side, hr, -0.0055, 0.5, mh), ('eye_' + side, er, -0.008, 0.0, ml)):
        g = np.linspace(-1, 1, 15); X, Z = np.meshgrid(g, g, indexing='ij'); x, z = X * r + c[0], Z * r + c[2]; P = np.stack([x, scene.dome_y(x, z, inset=ins), z], -1); N_ = knit.unit(P - [0, scene.DOME['cy'], 0])
        uv = np.stack([u0 + (X * sg + 1) / 4 * 0.996 + 0.001, 1 - (Z + 1) / 2], -1).reshape(-1, 2); node(nm, [gridprim(P - c, N_, mt, uv)], y_up(c - hub), GAZE)
node('visor_glass', [gridprim(*cap(1.10, GLASS, 16, 64), material(name='VisorGlass', pbrMetallicRoughness=dict(baseColorFactor=[0, 0, 0, 1], metallicFactor=0, roughnessFactor=0.045)))])
while len(buf) % 4: buf.append(0)
G['buffers'] = [dict(byteLength=len(buf))]; js = json.dumps(G, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); path = os.path.join(A.out, D.SLUG + '.glb')
with open(path, 'wb') as fh: fh.write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(buf)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(buf), b'BIN\0') + buf)
say('glb', round(os.path.getsize(path) / 1048576, 2), 'MB', tris, 'tris', {k: round(len(v[0]) / 1024) for k, v in img.items()})
