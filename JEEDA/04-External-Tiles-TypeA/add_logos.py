import sys, ezdxf
src, ref, out = sys.argv[1:4]
d = ezdxf.readfile(src); r = ezdxf.readfile(ref)
defs = {}
for lay in r.layouts:
    if lay.name not in [l.name for l in d.layouts] or lay.name == 'Model': continue
    tgt = d.layouts.get(lay.name)
    for im in lay.query('IMAGE'):
        fn = im.image_def.dxf.filename
        if fn not in defs:
            defs[fn] = d.add_image_def(filename=fn, size_in_pixel=(int(im.dxf.image_size.x), int(im.dxf.image_size.y)))
        w = im.dxf.u_pixel.x * im.dxf.image_size.x; h = im.dxf.v_pixel.y * im.dxf.image_size.y
        tgt.add_image(defs[fn], insert=im.dxf.insert, size_in_units=(w, h), dxfattribs={'layer': 'TTLB'})
d.saveas(out); print('logos', len(defs))
# no IMAGEDEF_REACTOR objects (same as earlier accepted file)
d = ezdxf.readfile(out)
for o in list(d.objects.query('IMAGEDEF_REACTOR')): d.objects.delete_entity(o)
for lay in d.layouts:
    for im in lay.query('IMAGE'): im.dxf.discard('image_def_reactor_handle')
for idf in d.objects.query('IMAGEDEF'): idf.reactors = None if False else idf.reactors; idf.set_reactors([])
d.saveas(out)
