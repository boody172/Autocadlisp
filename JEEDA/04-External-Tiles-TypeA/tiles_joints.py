import sys, ezdxf
src, out = sys.argv[1:3]
d = ezdxf.readfile(src); msp = d.modelspace(); db = d.entitydb
if 'A-TILE-JOINT' not in d.layers:
    d.layers.add('A-TILE-JOINT', color=7)
J = {'layer': 'A-TILE-JOINT', 'color': 7, 'const_width': 0.07}
# movement joints on tile joint lines, bays <= 3.6 x 3.6 m
joints = [
    # front yard 6.55 x 5.73 : one each way
    [(-21.391, 14.901), (-21.391, 20.631)],
    [(-24.816, 17.678), (-18.266, 17.678)],
    # side passage 1.78 x 16.0 : at front yard / back yard edges + 4 across
    [(-20.041, 20.631), (-18.266, 20.631)],
    [(-20.041, 23.731), (-18.266, 23.731)],
    [(-20.041, 26.881), (-18.266, 26.881)],
    [(-20.041, 30.031), (-18.266, 30.031)],
    [(-20.041, 33.181), (-18.266, 33.181)],
    [(-20.041, 36.626), (-18.266, 36.626)],
    # back yard 5.19 x 2.83 : one across
    [(-20.941, 36.626), (-20.941, 39.451)],
]
for p in joints:
    msp.add_lwpolyline(p, dxfattribs=J)
tr = db['4079']
T = {'layer': tr.dxf.layer, 'style': tr.dxf.style, 'color': tr.dxf.color}
L = {'layer': tr.dxf.layer, 'color': 7}
def callout(n, c, tip):
    r = 0.30
    msp.add_circle(c, r, dxfattribs=L)
    t = msp.add_text(n, dxfattribs=dict(T, height=0.26))
    t.set_placement(c, align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    t2 = msp.add_text('TYP.', dxfattribs=dict(T, height=0.14))
    t2.set_placement((c[0], c[1] - r - 0.06), align=ezdxf.enums.TextEntityAlignment.TOP_CENTER)
    import math
    dx, dy = tip[0] - c[0], tip[1] - c[1]; k = r / math.hypot(dx, dy)
    msp.add_line((c[0] + dx * k, c[1] + dy * k), tip, dxfattribs=L)
callout('4', (-22.71, 18.97), (-21.391, 19.15))     # movement joint
callout('5', (-19.27, 31.54), (-20.041, 31.70))     # joint at wall + skirting
# elevation markers (not used on this tiles sheet) removed on request
for h in ('407B', '404E', '4160', '41B6', '404D', '415F'):
    msp.delete_entity(db[h])
d.saveas(out); print('ok')
