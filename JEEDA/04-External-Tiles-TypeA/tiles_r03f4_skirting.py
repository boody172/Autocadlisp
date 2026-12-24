import sys, math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
src, out = sys.argv[1:3]
d = ezdxf.readfile(src); m = d.modelspace()
if 'SKIRT' not in d.layers:
    d.layers.add('SKIRT', color=7, lineweight=18)
# geometry (model units = m)
XR1, XR2, XL = 120.771, 121.071, 121.411   # riser 1, riser 2 (nosings), landing step end
Y0, Y1, Y2 = 0.15, 0.30, 0.45             # yard, tread 1, landing
H = 0.10                                   # skirting height above nosing line
slope = (Y2 - Y1) / (XR2 - XR1)           # nosing line pitch
def top(x): return Y1 + H + slope * (x - XR1)
XJ = XR1 - (Y1 + H - (Y0 + H)) / slope    # raked top meets yard skirting top (Y0+H)
XS0, XS1 = 120.47, 121.50                  # drawn extent of flat pieces
# mitre direction (bisector, same for both kinks)
a = math.radians((180 + math.degrees(math.atan(slope))) / 2 + 180)
ux, uy = math.cos(a), math.sin(a)
def mitre(px, py, ybot):
    t = (py - ybot) / -uy
    return (px + ux * t, ybot)
attrs = {'layer': 'SKIRT'}
# outline: bottom follows finished steps, top = flat/raked/flat
mL = mitre(XJ, Y0 + H, Y0)
mR = mitre(XR2, Y2 + H, Y2)
outline = [(XS0, Y0), (XR1, Y0), (XR1, Y1), (XR2, Y1), (XR2, Y2), (XS1, Y2), (XS1, Y2 + H),
           (XR2, Y2 + H), (XJ, Y0 + H), (XS0, Y0 + H)]
m.add_lwpolyline(outline, close=True, dxfattribs=attrs)
m.add_line((XJ, Y0 + H), mL, dxfattribs=attrs)        # mitred joint yard/raked
m.add_line((XR2, Y2 + H), mR, dxfattribs=attrs)       # mitred joint raked/landing
# riser dims: the two 0.15 dims become one "2@0.15" dim, moved left out of the skirting band
m.delete_entity(d.entitydb.get('7ACF'))
dm = d.entitydb.get('7AC0')
dm.dxf.defpoint = (120.45, 0.15, 0); dm.dxf.defpoint3 = (XR2, Y2, 0)
dm.dxf.text = '2@0.15'; dm.dxf.text_midpoint = (0, 0, 0)
dm.render()
# skirting height dim 0.10 at the end of the landing piece
dim = m.add_linear_dim(base=(121.56, Y2), p1=(XS1, Y2), p2=(XS1, Y2 + H), angle=90,
                       dimstyle='S-20', text='0.10', dxfattribs={'layer': 'DIM'})
dim.set_location((121.625, Y2 + 0.07), leader=False, relative=False)
dim.render()
# level +0.15: text shifted left on its own level line so it clears the riser dims
t = d.entitydb.get('7ABC'); t.set_placement((120.18, t.dxf.insert.y))
ln = d.entitydb.get('7ABB'); ln.set_points([(120.18, 0.188), (120.37, 0.188)])
# label with leader
ty = 0.86
m.add_lwpolyline([(121.48, Y2 + H + 0.005), (121.48, ty + 0.024), (121.51, ty + 0.024)], dxfattribs={'layer': 'TEXT'})
for i, s in enumerate(['MARBLE SKIRTING 20 mm', 'RAKED, SEEN BEYOND',
                       'TOP 0.10 ABOVE NOSING LINE', 'MITRED JOINTS']):
    m.add_text(s, height=0.048, dxfattribs={'layer': 'TEXT', 'style': 'AR'}).set_placement((121.53, ty - i * 0.07))
d.saveas(out)
print('XJ', round(XJ, 3), 'mL', [round(v, 3) for v in mL], 'mR', [round(v, 3) for v in mR])
