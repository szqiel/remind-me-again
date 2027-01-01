"""Build + render one Dawg.
  blender -b --factory-startup --python scripts/dawgs/build.py -- ucup --out DIR [--k 2] [--samples 64] [--views front,side] [--save]
"""
import sys, os, time, importlib, argparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import bpy, numpy as np
import knit, scene
from studio import LIGHTS

ap = argparse.ArgumentParser(); ap.add_argument('who'); ap.add_argument('--out'); ap.add_argument('--k', type=float, default=2)
ap.add_argument('--samples', type=int, default=64); ap.add_argument('--views', default='front,side'); ap.add_argument('--save', action='store_true')
ap.add_argument('--fuzz', type=int, default=1700000); ap.add_argument('--denoise', type=int, default=0)
A = ap.parse_args(sys.argv[sys.argv.index('--') + 1:]); D = importlib.import_module(A.who); T = time.time()

scene.reset(); root = bpy.data.objects.new('dawg_root', None); bpy.context.scene.collection.objects.link(root)
H = knit.Hood(**getattr(D, 'HOOD', {})); wool = scene.wool_material(); fz = scene.fuzz_material()
lin = scene.flat_material('Lining', tuple(c * 0.42 for c in getattr(D, 'LINING', D.WOOL))); colour = getattr(D, 'colour', lambda V, tag: np.array(D.WOOL)[None])
ym = knit.YarnMesh(); knit.knit_hood(ym, H, **getattr(D, 'KNIT', {})); knit.knit_cuff(ym, H, **getattr(D, 'CUFF', {})); scene.underlay(H, root, lin)
for i, (ctrl, kw) in enumerate(D.parts()):
    c, r, fr = knit.knit_tube(ym, ctrl, rng=np.random.default_rng(20 + i), **kw); scene.tube_lining(f'part_lining_{i}', c, r, fr, root, scene.flat_material(f'Lining{i}', tuple(float(q) * 0.42 for q in colour(c[len(c) // 2][None].astype(np.float32), np.array([kw.get('tag', 4)]))[0])))
yo, col = scene.yarn_object('hood_mesh', ym, colour, root, wool, getattr(D, 'FUZZ', 0.0)); print('BUILD verts', len(col), round(time.time() - T, 1))
if A.fuzz:
    scene.fuzz_object('fuzz_short', yo, col, root, fz, A.fuzz, 0.0120, 0.00048, lift=0.9, pts=4)
    scene.fuzz_object('fuzz_long', yo, col, root, fz, A.fuzz // 60, 0.0175, 0.00045, seed=9, lift=0.9, pts=6)
scene.visor(root, D.EYES, H=H, halo=getattr(D, 'HALO', (0.55, 0.72, 1.0))); scene.studio(LIGHTS); scene.cycles(A.samples, A.denoise)
print('BUILD scene', round(time.time() - T, 1))
for v in A.views.split(','):
    scene.pose(root, D.VIEWS[v]); scene.camera(D.VIEWS[v], A.k)
    bpy.context.scene.render.filepath = os.path.join(A.out, f'{D.SLUG}_{v}.png'); bpy.ops.render.render(write_still=True); print('BUILD', v, round(time.time() - T, 1))
if A.save:
    scene.pose(root, D.VIEWS['front']); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(os.path.join(HERE, '../../assets/mascot/blender/dawgs.blend')), compress=True)
