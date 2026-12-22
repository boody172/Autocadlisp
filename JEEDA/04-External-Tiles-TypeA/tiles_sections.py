import sys, ezdxf
src, out = sys.argv[1:3]
d = ezdxf.readfile(src); msp = d.modelspace(); db = d.entitydb
# section marks that point to no drawn section -> removed (C-C duplicates B-B 0.46 m away; D-D has no section)
for h in ('4080', '4082', '4165', '4166', '4167', '4168',      # C-C
          '4083', '4084', '4169', '416A', '416B', '416C'):     # D-D
    msp.delete_entity(db[h])
# re-name the kept cuts to the detail numbers drawn on sheet EX-02
for h in ('4079', '407A'): db[h].dxf.text = '2'    # A-A through the parking  -> detail 2 PARKING PAVING
for h in ('407F', '4081'): db[h].dxf.text = '1'    # B-B along the side passage -> detail 1 YARD / PASSAGE PAVING
# new cut 3-3 through step ST-1 (front entrance), same style as the kept marks (HIDDEN line, tails, arrow, number)
ref = db['415C']; lay = ref.dxf.layer; lt = ref.dxf.linetype; col = ref.dxf.color
X, Y1, Y2, T = -21.55, 22.45, 19.95, 0.47
attr = {'layer': lay, 'linetype': lt, 'color': col}
for k in ('ltscale',):
    if ref.dxf.hasattr(k): attr[k] = ref.dxf.get(k)
msp.add_lwpolyline([(X - T, Y1), (X, Y1), (X, Y2), (X - T, Y2)], dxfattribs=attr)
msp.add_lwpolyline([(X - T, Y1), (X, Y1 - 0.24)], dxfattribs=attr)
msp.add_lwpolyline([(X - T, Y2), (X, Y2 + 0.24)], dxfattribs=attr)
tr = db['4079']
for y in (Y1 - 0.21, Y2 - 0.21):
    t = msp.add_text('3', dxfattribs={'layer': tr.dxf.layer, 'height': tr.dxf.height, 'style': tr.dxf.style, 'color': tr.dxf.color})
    t.dxf.insert = (X - T - 0.27, y)
d.saveas(out); print('ok')
