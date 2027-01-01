"""Blender side: meshes, wool/glass/LED materials, fuzz, studio and reference-matched cameras."""
import bpy, math, numpy as np
from mathutils import Matrix, Vector
import knit

CAM_D = 14.0


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def new_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree


def N(nt, kind, **inp):
    n = nt.nodes.new(kind)
    for k, v in inp.items():
        n.inputs[k.replace('_', ' ')].default_value = v
    return n


def mesh_obj(name, V, F, parent=None, mat=None, smooth=True):
    me = bpy.data.meshes.new(name); F = np.asarray(F, np.int32); k = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32))
    me.update(calc_edges=True); me.validate(verbose=False)
    if smooth:
        me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons), bool))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    if mat: me.materials.append(mat)
    return o


def attr(me, name, typ, data):
    a = me.attributes.new(name, typ, 'POINT')
    a.data.foreach_set('vector' if typ == 'FLOAT_VECTOR' else 'color' if typ == 'FLOAT_COLOR' else 'value', np.asarray(data, np.float32).ravel())


def wool_material(name='Wool'):
    """Colour comes from the per-vertex 'yarn' attribute so one material serves every Dawg."""
    m, nt = new_mat(name); L = nt.links.new
    out = N(nt, 'ShaderNodeOutputMaterial'); b = N(nt, 'ShaderNodeBsdfPrincipled', Roughness=0.92, Sheen_Weight=0.35, Sheen_Roughness=0.45)
    b.inputs['Specular IOR Level'].default_value = 0.12
    col = N(nt, 'ShaderNodeAttribute'); col.attribute_name = 'yarn'
    fib = N(nt, 'ShaderNodeAttribute'); fib.attribute_name = 'fib'
    rnd = N(nt, 'ShaderNodeAttribute'); rnd.attribute_name = 'rnd'
    mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (0.9, 6.0, 6.0)
    nz = N(nt, 'ShaderNodeTexNoise', Scale=2.2, Detail=4.0, Roughness=0.65)
    L(fib.outputs['Vector'], mp.inputs['Vector']); L(mp.outputs['Vector'], nz.inputs['Vector'])
    # strand-to-strand and fibre-level shade variation
    r1 = N(nt, 'ShaderNodeMapRange'); r1.inputs['To Min'].default_value = 0.90; r1.inputs['To Max'].default_value = 1.06
    r2 = N(nt, 'ShaderNodeMapRange'); r2.inputs['From Min'].default_value = 0.3; r2.inputs['From Max'].default_value = 0.7
    r2.inputs['To Min'].default_value = 0.68; r2.inputs['To Max'].default_value = 1.10
    L(rnd.outputs['Fac'], r1.inputs['Value']); L(nz.outputs['Fac'], r2.inputs['Value'])
    mu = N(nt, 'ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(r1.outputs[0], mu.inputs[0]); L(r2.outputs[0], mu.inputs[1])
    vm = N(nt, 'ShaderNodeVectorMath'); vm.operation = 'SCALE'; L(col.outputs['Color'], vm.inputs[0]); L(mu.outputs[0], vm.inputs['Scale'])
    L(vm.outputs[0], b.inputs['Base Color']); L(col.outputs['Color'], b.inputs['Sheen Tint'])
    bp = N(nt, 'ShaderNodeBump', Strength=0.7, Distance=0.006); L(nz.outputs['Fac'], bp.inputs['Height']); L(bp.outputs['Normal'], b.inputs['Normal'])
    L(b.outputs[0], out.inputs['Surface']); return m


def fuzz_material(name='WoolFuzz'):
    m, nt = new_mat(name); L = nt.links.new
    out = N(nt, 'ShaderNodeOutputMaterial'); mx = N(nt, 'ShaderNodeMixShader', Fac=0.45)
    d = N(nt, 'ShaderNodeBsdfDiffuse'); t = N(nt, 'ShaderNodeBsdfTranslucent')
    c = N(nt, 'ShaderNodeAttribute'); c.attribute_name = 'yarn'
    L(c.outputs['Color'], d.inputs['Color']); L(c.outputs['Color'], t.inputs['Color'])
    L(d.outputs[0], mx.inputs[1]); L(t.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface']); return m


def flat_material(name, rgb, rough=1.0):
    m, nt = new_mat(name); out = N(nt, 'ShaderNodeOutputMaterial'); d = N(nt, 'ShaderNodeBsdfDiffuse', Roughness=rough)
    d.inputs['Color'].default_value = (*rgb, 1); nt.links.new(d.outputs[0], out.inputs['Surface']); return m


def yarn_object(name, ym, colour_fn, root, mat, glow=0.0):
    V, F, fib, rnd, tag, cav = ym.arrays()
    o = mesh_obj(name, V, F, root, mat); me = o.data
    col = np.ones((len(V), 4), np.float32); col[:, :3] = colour_fn(V, tag); full = col.copy()
    lum = np.clip((col[:, :3].mean(1) - 0.76) / 0.08, 0, 1)  # pure white yarn scatters light into its own creases
    col[:, :3] *= 1 - ((1 - cav) * (1 - 0.8 * lum))[:, None] * np.array([0.55, 0.64, 0.73], np.float32)  # deep wool absorbs blue first
    attr(me, 'yarn', 'FLOAT_COLOR', col); attr(me, 'fib', 'FLOAT_VECTOR', fib); attr(me, 'rnd', 'FLOAT', rnd)
    return o, 0.7 * col + 0.3 * full + np.array([glow, glow, glow, 0], np.float32)  # fibres rooted deep in a stitch stay darker; loose ends of dark wool catch light


def fuzz_object(name, yarn_obj, col, root, mat, count, length=0.034, rad=0.0010, seed=5, lift=0.55, pts=5):
    me = yarn_obj.data; rng = np.random.default_rng(seed); n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    nr = np.empty(n * 3, np.float32); me.vertex_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)
    i = rng.integers(0, n, count); p, nn = co[i].astype(float), nr[i].astype(float)
    t = knit.unit(np.cross(nn, rng.normal(size=(count, 3)))); bt = np.cross(nn, t)
    ln = length * np.exp(rng.normal(0, 0.45, count)); d = knit.unit(nn * (lift * rng.uniform(0.3, 1.5, count))[:, None] + t)
    curl = rng.normal(0, 1.1, count)[:, None]; droop = rng.uniform(-0.2, 0.9, count)[:, None]
    P = np.empty((count, pts, 3)); P[:, 0] = p; st = (ln / (pts - 1))[:, None]
    for k in range(1, pts):
        P[:, k] = P[:, k - 1] + d * st
        d = knit.unit(d + (bt * curl - nn * droop) * (1.1 / pts) + rng.normal(0, 0.12, (count, 3)))
    cu = bpy.data.hair_curves.new(name); cu.add_curves([pts] * count)
    cu.attributes['position'].data.foreach_set('vector', P.astype(np.float32).ravel())
    ra = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT')
    ra.data.foreach_set('value', (rad * np.tile(np.linspace(1, 0.25, pts), count)).astype(np.float32))
    ca = cu.attributes.new('yarn', 'FLOAT_COLOR', 'CURVE')
    cc = col[i].copy(); cc[:, :3] = np.clip(cc[:, :3] * rng.uniform(0.85, 1.25, count)[:, None], 0, 0.95)
    ca.data.foreach_set('color', cc.astype(np.float32).ravel())
    cu.materials.append(mat); o = bpy.data.objects.new(name, cu); o.parent = root
    bpy.context.scene.collection.objects.link(o); return o


def underlay(H, root, mat, off=-0.03):
    """Dark-toned closed shell so no light leaks between stitches."""
    th = np.linspace(0, 2 * np.pi, 97)[:-1]; rows = []
    for q in np.linspace(0, 1, 49):
        al = H.a_open(th) + (np.pi - 0.002 - H.a_open(th)) * q; rows.append(H.point(al, th, np.full_like(th, off))[0])
    return grid_obj('hood_lining', np.array(rows), root, mat)


def grid_obj(name, G, root, mat, close=True):
    a, b = G.shape[:2]; i, j = np.meshgrid(np.arange(a - 1), np.arange(b if close else b - 1), indexing='ij'); j1 = (j + 1) % b
    F = np.stack([i * b + j, i * b + j1, (i + 1) * b + j1, (i + 1) * b + j], -1).reshape(-1, 4)
    return mesh_obj(name, G.reshape(-1, 3), F, root, mat)


def tube_lining(name, c, r, fr, root, mat, k=0.86):
    t, e1, e2 = fr; ph = np.linspace(0, 2 * np.pi, 33)[:-1]; s = slice(None, None, 6)
    G = c[s, None] + (e1[s, None] * np.cos(ph)[None, :, None] + e2[s, None] * np.sin(ph)[None, :, None]) * (r[s] * k)[:, None, None]
    return grid_obj(name, G, root, mat)


# ------------------------------------------------------------------ visor
DOME = dict(rx=0.622, rz=0.580, R=1.08, cy=0.15)  # sphere cap centred behind the hood centre


def dome_y(x, z, R=None, inset=0.0):
    R = (R or DOME['R']) - inset; return DOME['cy'] - np.sqrt(np.maximum(R * R - x * x - z * z, 0.01))


def visor(root, eyes, led=(1.0, 1.0, 1.0), halo=(0.55, 0.72, 1.0), H=None):
    objs = {}
    rx, rz = DOME['rx'], DOME['rz']; ph = np.linspace(0, 2 * np.pi, 161)[:-1]; q = np.sqrt(np.linspace(1e-9, 1, 40))
    def cap(k, inset):
        x = np.outer(q, np.cos(ph)) * rx * k; z = np.outer(q, np.sin(ph)) * rz * k
        return np.stack([x, dome_y(x, z, inset=inset), z], -1)[:, ::-1]
    sock = flat_material('VisorBlack', (0.0012, 0.0012, 0.0014)); objs['cavity'] = grid_obj('visor_cavity', cap(1.04, 0.075), root, sock)
    # dark padded gasket between glass and cuff
    g = flat_material('VisorGasket', (0.0085, 0.0085, 0.0062)); ths = np.linspace(0, 2 * np.pi, 97)[:-1]; G = []
    for f in np.linspace(0, np.pi, 12):
        k = 0.985 + 0.13 * f / np.pi; x, z = rx * k * np.cos(ph), rz * k * np.sin(ph)
        G.append(np.stack([x, np.full_like(x, -0.735) - 0.035 * np.sin(f), z], -1))
    objs['gasket'] = grid_obj('visor_gasket', np.array(G), root, g)
    m, nt = new_mat('VisorGlass'); L = nt.links.new
    out = N(nt, 'ShaderNodeOutputMaterial'); mx = N(nt, 'ShaderNodeMixShader'); mx.name = 'Mix'; fr = N(nt, 'ShaderNodeFresnel', IOR=1.50)
    tr = N(nt, 'ShaderNodeBsdfTransparent'); gl = N(nt, 'ShaderNodeBsdfGlossy', Roughness=0.035)
    L(fr.outputs[0], mx.inputs['Fac']); L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs['Surface'])
    o = grid_obj('visor_glass', cap(1.0, 0.0), root, m); o.visible_shadow = False; objs['glass'] = o
    objs.update(led_eyes(root, eyes, led, halo)); return objs


def pill_sdf(x, z, e):
    r = e['w'] / 2; hs = e['h'] / 2 - r
    return np.hypot(x, z - np.clip(z, -hs, hs)) - r


def _disc(x, z, cx, cz, r):
    return np.hypot(x - cx, z - cz) - r


def oval_sdf(x, z, e):
    a, b = e['w'] / 2, e['h'] / 2; k = np.hypot(x / a, z / b); g = np.hypot(x / a ** 2, z / b ** 2)
    return np.where(k < 1e-6, -min(a, b), k * (k - 1) / np.maximum(g, 1e-9))


def squint_sdf(x, z, e):
    """Flat lid on top, bowl underneath, a small pupil bite near the nose. +x points away from the nose."""
    a, b = e['w'] / 2, e['h'] / 2; r = e.get('round', 1.0) * 2 * b; zz = np.minimum(z - (r - b), 0)  # lower corners only
    low = np.hypot(np.maximum(np.abs(x) - (a - r), 0), zz) - r
    d = np.maximum(np.maximum(low, np.abs(x) - a), np.maximum(z - b, -b - z))
    return np.maximum(d, -_disc(x, z, e['bite'][0], e['bite'][1], e['bite'][2]))


def arc_sdf(x, z, e):
    """Happy closed eye: a thick round-ended arch, its inner foot a touch lower."""
    t = e['thick'] / 2; R = e['w'] / 2 - t; cz = e['h'] / 2 - t - R; a0, a1 = np.radians(e.get('ends', (20, 184)))
    an = np.arctan2(z - cz, x); an = np.clip(np.where(an < -np.pi / 3, an + 2 * np.pi, an), a0, a1)
    return np.hypot(x - R * np.cos(an), z - cz - R * np.sin(an)) - t


def glare_sdf(x, z, e):
    """A disc cut by a slanted brow line, low at the nose and high outside."""
    (x0, z0), (x1, z1) = e['brow']; n = np.array([-(z1 - z0), x1 - x0]); n = n / np.hypot(*n)
    return np.maximum(oval_sdf(x, z - e['cz'], dict(w=e['disc'][0], h=e['disc'][1])), (x - x0) * n[0] + (z - z0) * n[1])


SDF = dict(pill=pill_sdf, oval=oval_sdf, squint=squint_sdf, arc=arc_sdf, glare=glare_sdf)


def led_eyes(root, e, led, halo):
    sdf = SDF[e['kind']]; objs = {}
    m, nt = new_mat('LED'); em = N(nt, 'ShaderNodeEmission', Strength=e.get('power', 1.6)); em.inputs['Color'].default_value = (*led, 1)
    nt.links.new(em.outputs[0], N(nt, 'ShaderNodeOutputMaterial').inputs['Surface'])
    mh, nt = new_mat('LEDHalo'); L = nt.links.new; a = N(nt, 'ShaderNodeAttribute'); a.attribute_name = 'glow'
    em = N(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (*halo, 1); ad = N(nt, 'ShaderNodeAddShader')
    L(a.outputs['Fac'], em.inputs['Strength']); L(em.outputs[0], ad.inputs[0]); L(N(nt, 'ShaderNodeBsdfTransparent').outputs[0], ad.inputs[1])
    L(ad.outputs[0], N(nt, 'ShaderNodeOutputMaterial').inputs['Surface'])
    for sg, nm in ((-1, 'eye_left'), (1, 'eye_right')):
        r = max(e['w'], e['h']) / 2; n = 260; g = np.linspace(-r * 1.02, r * 1.02, n)
        X, Z = np.meshgrid(g, g, indexing='ij'); keep = sdf(X * sg, Z, e) <= 0
        cell = keep[:-1, :-1] & keep[1:, :-1] & keep[1:, 1:] & keep[:-1, 1:]
        idx = np.arange(n * n).reshape(n, n); F = np.stack([idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]], -1)[cell]
        u, inv = np.unique(F, return_inverse=True); x, z = X.ravel()[u] + sg * e['dx'], Z.ravel()[u] + e['z']
        c = Vector((sg * e['dx'], float(dome_y(sg * e['dx'], e['z'], inset=0.03)), e['z']))
        o = mesh_obj(nm, np.stack([x, dome_y(x, z, inset=0.03), z], -1) - np.array(c), inv.reshape(-1, 4), root, m); o.location = c; objs[nm] = o
        n = 90; R = e.get('halo_r', 0.20); gx = np.linspace(-e['w'] / 2 - R, e['w'] / 2 + R, n); gz = np.linspace(-e['h'] / 2 - R, e['h'] / 2 + R, n)
        X, Z = np.meshgrid(gx, gz, indexing='ij'); d = np.maximum(sdf(X * sg, Z, e), 0)
        glow = (e.get('g1', 0.55) * np.exp(-d / 0.014) + e.get('g2', 0.085) * np.exp(-d / 0.055)) * np.clip(1 - d / R, 0, 1) ** 2
        x, z = X + sg * e['dx'], Z + e['z']; ins = np.hypot(x / DOME['rx'], z / DOME['rz']) < 0.99
        P = np.stack([x, dome_y(x, z, inset=0.036), z], -1) - np.array(c)
        h = grid_obj(nm.replace('eye', 'eye_halo'), P, root, mh, close=False); h.location = c
        attr(h.data, 'glow', 'FLOAT', (glow * ins).ravel()); h.visible_shadow = False; objs[h.name] = h
    return objs


# ------------------------------------------------------------------ studio
def area(name, loc, size, power, color=(1, 1, 1), target=(0, 0, 0), glossy=False, diffuse=True):
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y = size; ld.energy = power; ld.color = color
    o = bpy.data.objects.new(name, ld); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_glossy = glossy; o.visible_diffuse = diffuse; o.visible_transmission = False
    bpy.context.scene.collection.objects.link(o); return o


def env_image(panes, w=2048):
    """Paint the studio windows into a small equirect map. The glass (and the phone build) reflect this."""
    h = w // 2; u, v = np.meshgrid((np.arange(w) + 0.5) / w, (np.arange(h) + 0.5) / h)
    ph, th = (u - 0.5) * 2 * np.pi, (v - 0.5) * np.pi  # Blender equirect: centre = +X... handled below
    D = np.stack([np.cos(th) * np.cos(ph), -np.cos(th) * np.sin(ph), np.sin(th)], -1); img = np.zeros((h, w), np.float32)
    for corners, st in panes.values():
        C = [knit.unit(np.asarray(az_dir(*c[1:]) if c[0] == 'az' else refl_dir(*c))) for c in corners]; m = np.sum(C, 0)
        d = np.full((h, w), 9.0)
        for p, q in zip(C, C[1:] + C[:1]):
            n = knit.unit(np.cross(p, q)); n = n * np.sign(n.dot(m)); d = np.minimum(d, D @ n)
        img = np.maximum(img, st * np.clip(d / 0.010 + 0.5, 0, 1))
    im = bpy.data.images.new('studio_env', w, h, float_buffer=True); a = np.ones((h, w, 4), np.float32); a[..., :3] = img[..., None]
    im.pixels.foreach_set(a.ravel()); im.pack(); return im


def az_dir(az, el):
    """Direction by azimuth from the viewer (deg, + = viewer's right) and elevation."""
    a, e = math.radians(az), math.radians(el); return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])


def refl_dir(px, pz):
    """World direction mirrored by the (front-facing) dome at screen position px,pz in units."""
    R = DOME['R']; k = CAM_D / (CAM_D - 0.85); x, z = px / k, pz / k; n = np.array([x, dome_y(x, z) - DOME['cy'], z]) / R
    v = np.array([x, dome_y(x, z) + CAM_D, z]); v /= np.linalg.norm(v); return v - 2 * v.dot(n) * n


def studio(L):
    sc = bpy.context.scene; w = bpy.data.worlds.new('W'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (1.0, 0.93, 0.84, 1); bg.inputs['Strength'].default_value = L['ambient']
    if not w.node_tree.nodes.get('World Output'):
        o = w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(bg.outputs[0], o.inputs[0])
    w.cycles_visibility.glossy = False
    for n, a in L['areas'].items():
        area(n, **a)
    env = env_image(L['panes']); nt = bpy.data.materials['VisorGlass'].node_tree; K = nt.links.new
    tc = N(nt, 'ShaderNodeTexCoord'); te = N(nt, 'ShaderNodeTexEnvironment'); te.image = env; K(tc.outputs['Reflection'], te.inputs['Vector'])
    em = N(nt, 'ShaderNodeEmission'); K(te.outputs['Color'], em.inputs['Color']); mx = nt.nodes['Mix']; K(em.outputs[0], mx.inputs[2])


def camera(view, k):
    x0, y0, x1, y1 = view['crop']; w, h = (x1 - x0), (y1 - y0); sc = bpy.context.scene
    cam = sc.camera
    if not cam:
        cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam')); sc.collection.objects.link(cam); sc.camera = cam
    cam.location = (0, -CAM_D, 0); cam.rotation_euler = (math.pi / 2, 0, 0); c = cam.data; m = max(w, h)
    c.sensor_fit = 'AUTO'; c.sensor_width = 36; c.lens = 36 * CAM_D * view['scale'] / m
    c.shift_x = (w / 2 - view['centre'][0]) / m; c.shift_y = (view['centre'][1] - h / 2) / m
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = int(w * k), int(h * k), 100


def pose(root, view):
    root.rotation_mode = 'XYZ'
    root.matrix_world = (Matrix.Rotation(math.radians(view['roll']), 4, 'Y') @ Matrix.Rotation(math.radians(view['pitch']), 4, 'X')
                         @ Matrix.Rotation(math.radians(view['yaw']), 4, 'Z'))


def cycles(samples, denoise=0):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'; p.refresh_devices()
    for d in p.devices: d.use = d.type == 'OPTIX'
    c = sc.cycles; c.device = 'GPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02
    c.use_denoising = bool(denoise); c.denoiser = 'OPTIX'; c.max_bounces = 6; c.diffuse_bounces = 4; c.transparent_max_bounces = 12; c.caustics_reflective = False
    sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.use_persistent_data = True
