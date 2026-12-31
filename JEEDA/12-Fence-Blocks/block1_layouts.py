"""Block 1: keep the model drawing of the user's CAD file as it is (tanks included) and give it the
21 sheets of SHOP_DRAWING - BLOCK_01.pdf, in the same order, zoom and position.
Most sheets already exist as layouts in the CAD file; sheet 15 (master plan, STR title block) is a
model-space frame, so it gets a new layout with one viewport onto that frame.
usage: block1_layouts.py total1.dxf out.dxf logos.json"""
import sys, json, math, logging
import ezdxf
from ezdxf import recover, bbox
logging.disable(logging.WARNING)
src, out, logos_out = sys.argv[1:4]
d, _ = recover.readfile(src)

ORDER = ['Arch BLOCK (1)', '1', '2', '3', '4', '5', '6', '7', '8', 'ELEV-1', 'ELEV-2', 'ELEV - A & C',
         'm-layout surv block (1)', 'ELEV - A & C (2)', None,
         'surv 01', 'surv 02', 'surv- 03', 'surv- 04', 'surv- 05', 'surv- 06']
P15 = dict(s=0.026279374010245188, A=358626.1248107417, B=2796489.3650335744)   # pt -> model (from text fit)
P15_CLIP = (14.0, 49.0, 1176.0, 794.0)                                          # PDF viewport clip, pt

# 1) sheet 15: new A3 landscape layout, one viewport onto the model frame, as the PDF page shows it
pt = 25.4 / 72.0
lay15 = d.layouts.new('B1-15')
lay15.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units='mm', offset=(0, 0), rotation=0, scale=1,
                 name='ISO_full_bleed_A3_(420.00_x_297.00_MM)', device='DWG To PDF.pc3')
x0, y0, x1, y1 = P15_CLIP
cx_pt, cy_pt = (x0 + x1) / 2, (y0 + y1) / 2
s, A, B = P15['s'], P15['A'], P15['B']
lay15.add_viewport(center=(cx_pt * pt, 297 - cy_pt * pt), size=((x1 - x0) * pt, (y1 - y0) * pt),
                   view_center_point=(A + s * cx_pt, B - s * cy_pt), view_height=(y1 - y0) * s)

# 2) names in PDF order, other layouts out
rename = {}
for i, n in enumerate(ORDER, 1):
    rename[n if n else 'B1-15'] = 'B1-%02d' % i
for l in list(d.layouts):
    if l.name != 'Model' and l.name not in rename:
        d.layouts.delete(l.name)
for old, new in rename.items():
    if old != new: d.layouts.rename(old, new)
for i in range(1, 22):
    d.layouts.get('B1-%02d' % i).dxf_layout.dxf.taborder = i

# 2b) sheet 2 (layout '1') has no title block in the file (its bottom viewport looks at an empty model area);
#     the PDF title block is the same on sheets 1-14 -> copy it from sheet 3 (layout '2')
t2, t3 = d.layouts.get('B1-02'), d.layouts.get('B1-03')
for e in list(t2):
    if e.dxftype() != 'VIEWPORT' or (e.dxf.id != 1 and abs(e.dxf.view_center_point.x - 357755.8) < 1): t2.delete_entity(e)
for e in t3:
    if e.dxftype() not in ('VIEWPORT', 'OLE2FRAME'): t2.add_entity(e.copy())

# 3) viewport twist written as 360/720/... by the converter -> same angle in 0..360
wins = []
for i in range(1, 22):
    lay = d.layouts.get('B1-%02d' % i)
    for v in lay.query('VIEWPORT'):
        if v.dxf.id == 1: continue
        tw = v.dxf.get('view_twist_angle', 0.0) % 360.0
        v.dxf.view_twist_angle = 0.0 if abs(tw) < 1e-6 or abs(tw - 360) < 1e-6 else tw
        # is the viewport on the sheet at all? (some layouts keep spare viewports outside the paper)
        cx, cy = v.dxf.center.x, v.dxf.center.y
        L = lay.dxf_layout.dxf
        if lay.name != 'B1-15' and not (L.plot_window_x1 - 1 < cx < L.plot_window_x2 + 1 and L.plot_window_y1 - 1 < cy < L.plot_window_y2 + 1):
            continue
        a = math.radians(-v.dxf.view_twist_angle)
        vx, vy = v.dxf.view_center_point.x, v.dxf.view_center_point.y
        wx, wy = vx * math.cos(a) - vy * math.sin(a), vx * math.sin(a) + vy * math.cos(a)
        h = v.dxf.view_height; w = h * v.dxf.width / max(v.dxf.height, 1e-9)
        r = math.hypot(w, h) / 2 + 2.0
        wins.append((wx - r, wy - r, wx + r, wy + r))

# 4) logos: OLE frames -> IMAGE (same rectangle), paper space of each sheet and the model frame of sheet 15
LOGO = {'DEVELOPER': 'LOGO_DEVELOPER.png', 'CONSULTANT': 'LOGO_CONSULTANT.png', 'CONTRACTOR': 'LOGO_CONTRACTOR.png'}
logos = []
def ole_rect(o):
    b = o.bbox()
    return b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y
for i in range(1, 22):
    lay = d.layouts.get('B1-%02d' % i)
    oles = sorted(lay.query('OLE2FRAME'), key=lambda o: ole_rect(o)[0])
    if len(oles) != 3: assert not oles, (lay.name, len(oles)); continue
    for o, key in zip(oles, ['CONTRACTOR', 'CONSULTANT', 'DEVELOPER']):     # title block, left -> right
        logos.append(dict(layout=lay.name, rect=ole_rect(o), logo=LOGO[key], by='order left-right'))
        lay.delete_entity(o)
logos += [dict(g, layout='B1-02') for g in logos if g['layout'] == 'B1-03']   # copied title block
msp = d.modelspace()
fx0, fy0, fx1, fy1 = A, B - s * 842, A + s * 1191, B
frame_oles = [o for o in msp.query('OLE2FRAME') if fx0 <= ole_rect(o)[0] and ole_rect(o)[2] <= fx1 and fy0 <= ole_rect(o)[1] and ole_rect(o)[3] <= fy1]
frame_oles.sort(key=lambda o: -ole_rect(o)[1])          # top -> bottom: developer, consultant, contractor
for o, key in zip(frame_oles, ['DEVELOPER', 'CONSULTANT', 'CONTRACTOR']):
    logos.append(dict(layout='Model', rect=ole_rect(o), logo=LOGO[key], by='order top-down'))
json.dump(logos, open(logos_out, 'w'), indent=1)
print('logos', len(logos), 'model frame logos', len(frame_oles))

# 5) model: keep what the 21 sheets show (whole entities), drop the rest of the big project model
def inside(e):
    try:
        if e.dxftype() == 'LEADER':          # arrow size can be huge in the source style: use the leader line itself
            b = bbox.BoundingBox(e.vertices)
        else:
            b = bbox.extents([e], fast=True)
            if e.dxftype() == 'INSERT' and b.has_data and b.extmin.x < 1000:   # broken block extents (0,0): use its point
                b = bbox.BoundingBox([e.dxf.insert])
    except Exception: return False
    return b.has_data and any(not (b.extmax.x < x0 or b.extmin.x > x1 or b.extmax.y < y0 or b.extmin.y > y1) for x0, y0, x1, y1 in wins)
n0 = len(msp); dropped = 0
for e in list(msp):
    if not inside(e): msp.delete_entity(e); dropped += 1
print('model', n0, '->', len(msp), 'windows', len(wins))
d.saveas(out)
