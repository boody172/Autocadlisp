"""Put the 3 logos back as IMAGE entities (AutoCAD 2000 has no problem with them; OLE frames were removed).
usage: add_images.py in.dxf logos.json out.dxf"""
import sys, json, ezdxf
from PIL import Image
src, lj, out = sys.argv[1:4]
d = ezdxf.readfile(src); L = json.load(open(lj)); defs = {}
TB = '/home/user/Autocadlisp/JEEDA/00-Title-Block/'
if 'TTLB' not in d.layers: d.layers.add('TTLB', color=7)
for g in L:
    fn = g['logo']
    if fn is None: print('no logo for', g); continue
    w_px, h_px = Image.open(TB + fn).size
    if fn not in defs: defs[fn] = d.add_image_def(filename=fn, size_in_pixel=(w_px, h_px))
    x0, y0, x1, y1 = g['rect']; W, H = x1 - x0, y1 - y0
    k = min(W / w_px, H / h_px); w, h = w_px * k, h_px * k
    sp = d.modelspace() if g['layout'] == 'Model' else d.layouts.get(g['layout'])
    sp.add_image(defs[fn], insert=(x0 + (W - w) / 2, y0 + (H - h) / 2), size_in_units=(w, h), dxfattribs={'layer': 'TTLB'})
d.saveas(out)
d = ezdxf.readfile(out)
for o in list(d.objects.query('IMAGEDEF_REACTOR')): d.objects.delete_entity(o)
for lay in d.layouts:
    for im in lay.query('IMAGE'): im.dxf.discard('image_def_reactor_handle')
for idf in d.objects.query('IMAGEDEF'): idf.set_reactors([])
d.saveas(out); print('images', len(L), 'defs', len(defs))
