"""AutoCAD 2000 leftovers: MULTILEADER (in blocks) -> its own lines/text/arrow; paper-space XLINE -> LINE across the
plot window (prints the same). usage: fix_r2000.py file.dxf"""
import sys, ezdxf
f = sys.argv[1]; d = ezdxf.readfile(f); nm = nx = 0
lay_of = {l.block_record_handle: l for l in d.layouts}
for b in d.blocks:
    for ml in list(b.query('MULTILEADER')):
        for v in ml.virtual_entities(): b.add_entity(v)
        b.delete_entity(ml); nm += 1
    lay = lay_of.get(b.block_record_handle)
    for x in list(b.query('XLINE')):
        if lay is None or lay.name == 'Model': continue
        L = lay.dxf_layout.dxf; x0, y0, x1, y1 = L.plot_window_x1, L.plot_window_y1, L.plot_window_x2, L.plot_window_y2
        p, u = x.dxf.start, x.dxf.unit_vector
        if abs(u.x) < 1e-9: a, c = (p.x, y0), (p.x, y1)
        elif abs(u.y) < 1e-9: a, c = (x0, p.y), (x1, p.y)
        else: raise SystemExit('slanted xline')
        b.add_line(a, c, dxfattribs={k: x.dxf.get(k) for k in ('layer', 'color', 'linetype', 'lineweight') if x.dxf.hasattr(k)})
        b.delete_entity(x); nx += 1
d.saveas(f); print('multileaders exploded', nm, 'xlines -> lines', nx)
