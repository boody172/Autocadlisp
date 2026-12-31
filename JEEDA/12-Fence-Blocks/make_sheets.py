"""A3 sheets (paper space) for one fence block: 4 sheets plan + front elevation (5 villas each, 1:150),
1 sheet of the second elevation strips, title block with the 3 logos.
usage: python3 make_sheets.py block_model.dxf info.json out.dxf"""
import sys, os, json, re
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '00-Title-Block'))
from company_tb import add_company_tb

src, info_fn, out = sys.argv[1:4]
INFO = json.load(open(info_fn))
BLK = INFO.get('block', 2)
LOGO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '00-Title-Block')
d = ezdxf.readfile(src)
SC = 150.0
K = 1000.0 / SC                                     # paper mm per model metre
for nm, col, plot in (('VPORT', 8, False), ('SHEET', 7, True), ('VIEW-TITLE', 7, True)):
    if nm not in d.layers:
        ly = d.layers.add(nm, color=col)
        ly.dxf.plot = 1 if plot else 0
for st, font in (('AR', 'arial.ttf'), ('ARB', 'arialbd.ttf')):
    if st not in d.styles:
        d.styles.add(st, font=font)

_v = sorted((int(k) for k in INFO['villas']), reverse=True)   # columns run left->right in descending villa number
ROW = {'TOP': _v[:10], 'BOT': _v[10:20]}
def villas(g, cols): return [ROW[g][c] for c in cols]

def T(L, s, p, h, al=TA.MIDDLE_CENTER, st='AR', layer='VIEW-TITLE'):
    e = L.add_text(s, height=h, dxfattribs={'style': st, 'layer': layer}); e.set_placement(p, align=al); return e

def view(L, x0, y0, x1, y1, px, py, title):
    """model window (x0,y0)-(x1,y1) shown at 1:150 with its lower-left corner at paper (px,py)"""
    w, h = (x1 - x0) * K, (y1 - y0) * K
    vp = L.add_viewport(center=(px + w / 2, py + h / 2), size=(w, h),
                        view_center_point=((x0 + x1) / 2, (y0 + y1) / 2), view_height=y1 - y0)
    vp.dxf.layer = 'VPORT'
    T(L, title, (px + w / 2, py - 5.0), 3.0, st='ARB')
    L.add_line((px + w / 2 - 45, py - 7.2), (px + w / 2 + 45, py - 7.2), dxfattribs={'layer': 'VIEW-TITLE'})
    T(L, 'SCALE 1 : 150', (px + w / 2, py - 10.0), 2.2)
    return w, h

def sheet(name, dwg_no, title, notes):
    L = d.layouts.new(name)
    L.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units='mm')
    try:
        L.dxf.plot_paper_units = 1
    except Exception:
        pass
    L.add_lwpolyline([(10, 10), (410, 10), (410, 287), (10, 287)], close=True, dxfattribs={'layer': 'SHEET', 'const_width': 0.5})
    add_company_tb(d, L, (362, 12, 408, 285), dict(
        dwg_no=dwg_no, title=title, dwg_type='SHOP DRAWING', date='31- DEC , 2026',
        drawn_by='Eng / ABDELRAHMAN SAMY', notes=notes), LOGO_DIR)
    L.add_line((360, 10), (360, 287), dxfattribs={'layer': 'SHEET'})
    return L

NOTES = ['1. ALL DIMENSIONS AND LEVELS IN METRES.',
         '2. LEVELS ARE RELATIVE TO LOWEST WALKWAY',
         '    OF BLOCK: 0.00 IS %.2f' % INFO['datum'],
         '3. 2 CM FILLER BOARD AT EVERY LEVEL',
         '    CHANGE (SETTLEMENT JOINT).']
groups = [('BOT', range(0, 5), 0.0), ('BOT', range(5, 10), 50.0), ('TOP', range(0, 5), 0.0), ('TOP', range(5, 10), 50.0)]
Y = {'BOT': (19.6, 53.1), 'TOP': (52.4, 88.4)}
ELEV2 = {'BOT': (10.6, 17.8), 'TOP': (91.3, 97.3)}
n = 0
for g, cols, x0 in groups:
    n += 1
    vs = villas(g, cols)
    rng = 'VILLAS %d TO %d' % (vs[0], vs[-1])
    L = sheet('B%d-%02d' % (BLK, n), 'SH - JA - FENCE - B%d - %02d' % (BLK, n),
              'BLOCK %d - FENCE\\P%s\\PPLAN & FRONT ELEVATION' % (BLK, rng), NOTES)
    ya, yb = Y[g]
    x1 = x0 + 50.0 + (0.4 if x0 > 0 else 0.3)
    xa = x0 - (0.4 if x0 == 0 else 0.3)
    w, h = (x1 - xa) * K, (yb - ya) * K
    px, py = 15 + (343 - w) / 2, 30 + (250 - h) / 2
    view(L, xa, ya, x1, yb, px, py, 'BLOCK %d - FENCE PLAN & FRONT ELEVATION - %s' % (BLK, rng))

# second elevation strips (block work / footing face) - all 4 halves on one sheet
n += 1
L = sheet('B%d-%02d' % (BLK, n), 'SH - JA - FENCE - B%d - %02d' % (BLK, n),
          'BLOCK %d - FENCE\\PFENCE ELEVATIONS\\PBLOCK WORK & FOOTING' % BLK, NOTES)
PYS = iter([222, 162, 94, 26])
for g, cols, x0 in [('TOP', range(0, 5), 0.0), ('TOP', range(5, 10), 50.0), ('BOT', range(0, 5), 0.0), ('BOT', range(5, 10), 50.0)]:
    vs = villas(g, cols)
    rng = 'VILLAS %d TO %d' % (vs[0], vs[-1])
    ya, yb = ELEV2[g]
    xa, x1 = x0 - 0.3, x0 + 50.3
    w, h = view(L, xa, ya, x1, yb, 15 + (343 - (x1 - xa) * K) / 2, next(PYS), 'FENCE ELEVATION (BLOCK WORK & FOOTING) - %s' % rng)
# ---- details sheet: settlement joint (elevation + plan) and joint table
n += 1
L = sheet('B%d-%02d' % (BLK, n), 'SH - JA - FENCE - B%d - %02d' % (BLK, n),
          'BLOCK %d - FENCE\\PSETTLEMENT JOINT DETAIL\\P& JOINT SCHEDULE' % BLK, NOTES)
for nm, col in (('DET-WALL', 7), ('DET-FILL', 7), ('DET-DIM', 7), ('DET-HATCH', 7)):
    if nm not in d.layers: d.layers.add(nm, color=col)
def PL(pts, layer='DET-WALL', close=False, w=0.0):
    return L.add_lwpolyline(pts, close=close, dxfattribs={'layer': layer, 'const_width': w})
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def hatch(pts, grey=253, pattern=None, scale=1.0):
    h = L.add_hatch(color=grey, dxfattribs={'layer': 'DET-HATCH'})
    if pattern: h.set_pattern_fill(pattern, scale=scale, color=7)
    h.paths.add_polyline_path(pts, is_closed=True); return h
def leader(p_from, p_to, txt, al=TA.MIDDLE_LEFT):
    L.add_line(p_from, p_to, dxfattribs={'layer': 'DET-DIM'})
    L.add_circle(p_from, 0.5, dxfattribs={'layer': 'DET-DIM'})
    T(L, txt, (p_to[0] + (1.5 if al == TA.MIDDLE_LEFT else -1.5), p_to[1]), 2.2, al, layer='DET-DIM')
    L.add_line(p_to, (p_to[0] + (1.0 if al == TA.MIDDLE_LEFT else -1.0), p_to[1]), dxfattribs={'layer': 'DET-DIM'})
def dimh(x0, x1, y, txt):
    L.add_line((x0, y), (x1, y), dxfattribs={'layer': 'DET-DIM'})
    for x in (x0, x1):
        L.add_line((x, y - 2), (x, y + 2), dxfattribs={'layer': 'DET-DIM'})
        L.add_line((x - 0.8, y - 0.8), (x + 0.8, y + 0.8), dxfattribs={'layer': 'DET-DIM'})
    T(L, txt, ((x0 + x1) / 2, y + 2.2), 2.2, layer='DET-DIM')

# detail 1: elevation at a level change, 1:25 (1 m = 40 mm); wall panels on separate rafts, step at the joint
S = 25.0
gx = 140.0; gy = 135.0                                   # joint centre bottom (footing bottom of the higher side)
step = 0.10 * S; gap = 0.02 * S
HW, HF, WP = 3.0 * S, 0.40 * S, 1.6 * S                  # schematic wall height / footing depth / panel length
# left (higher) side
PL(rect(gx - gap / 2 - WP, gy + step, gx - gap / 2, gy + step + HF), close=True)
hatch(rect(gx - gap / 2 - WP, gy + step, gx - gap / 2, gy + step + HF), pattern='AR-CONC', scale=0.02)
PL(rect(gx - gap / 2 - WP + 6, gy + step + HF, gx - gap / 2, gy + step + HF + HW), close=True)
hatch(rect(gx - gap / 2 - WP + 6, gy + step + HF, gx - gap / 2, gy + step + HF + HW), pattern='AR-B816', scale=0.02)
# right (lower) side
PL(rect(gx + gap / 2, gy, gx + gap / 2 + WP, gy + HF), close=True)
hatch(rect(gx + gap / 2, gy, gx + gap / 2 + WP, gy + HF), pattern='AR-CONC', scale=0.02)
PL(rect(gx + gap / 2, gy + HF, gx + gap / 2 + WP - 6, gy + HF + HW), close=True)
hatch(rect(gx + gap / 2, gy + HF, gx + gap / 2 + WP - 6, gy + HF + HW), pattern='AR-B816', scale=0.02)
# filler board, full height of the joint (footing + wall)
fb = rect(gx - gap / 2, gy, gx + gap / 2, gy + step + HF + HW)
PL(fb, 'DET-FILL', True); hatch(fb, grey=8)
# ground lines
for xa, xb, y in ((gx - gap / 2 - WP - 10, gx - gap / 2, gy + step + HF), (gx + gap / 2, gx + gap / 2 + WP + 10, gy + HF)):
    L.add_line((xa, y), (xb, y), dxfattribs={'layer': 'DET-WALL'})
leader((gx, gy + step + HF + HW * 0.70), (gx + 45, gy + step + HF + HW * 0.85), '2 CM FILLER BOARD - FULL HEIGHT')
leader((gx, gy + HF * 0.5), (gx + 45, gy - 6), '2 CM FILLER BOARD BETWEEN THE TWO RAFTS', TA.MIDDLE_LEFT)
leader((gx - WP * 0.5, gy + step + HF + HW * 0.4), (gx - WP - 12, gy + step + HF + HW * 0.55), 'BLOCK MASONRY 20 CM', TA.MIDDLE_RIGHT)
leader((gx - WP * 0.5, gy + step + HF * 0.5), (gx - WP - 12, gy + step - 6), 'RAFT / FOOTING', TA.MIDDLE_RIGHT)
# step dimension (vertical) at the right
xd = gx + gap / 2 + WP + 14
L.add_line((gx - gap / 2, gy + step + HF + HW), (xd + 2, gy + step + HF + HW), dxfattribs={'layer': 'DET-DIM'})
L.add_line((gx + gap / 2 + WP - 6, gy + HF + HW), (xd + 2, gy + HF + HW), dxfattribs={'layer': 'DET-DIM'})
L.add_line((xd, gy + HF + HW - 6), (xd, gy + step + HF + HW + 6), dxfattribs={'layer': 'DET-DIM'})
T(L, 'STEP = LEVEL DIFFERENCE', (xd + 2.5, gy + HF + HW + step / 2 + 2.2), 2.2, TA.MIDDLE_LEFT, layer='DET-DIM')
T(L, '(SEE JOINT SCHEDULE)', (xd + 2.5, gy + HF + HW + step / 2 - 1.8), 2.2, TA.MIDDLE_LEFT, layer='DET-DIM')
T(L, 'DETAIL 1 - SETTLEMENT JOINT AT LEVEL CHANGE - ELEVATION', (gx, gy - 22), 3.0, st='ARB')
L.add_line((gx - 55, gy - 24.2), (gx + 55, gy - 24.2), dxfattribs={'layer': 'VIEW-TITLE'})
T(L, 'SCALE 1 : 40', (gx, gy - 27.5), 2.2)

# detail 2: plan of the joint, 1:5 (1 m = 200 mm)
S2 = 200.0; px0, py0 = 140.0, 45.0
tw, g2, ln = 0.20 * S2, 0.02 * S2, 0.35 * S2
PL(rect(px0 - g2 / 2 - ln, py0, px0 - g2 / 2, py0 + tw), close=True)
hatch(rect(px0 - g2 / 2 - ln, py0, px0 - g2 / 2, py0 + tw), pattern='ANSI31', scale=0.6)
PL(rect(px0 + g2 / 2, py0, px0 + g2 / 2 + ln, py0 + tw), close=True)
hatch(rect(px0 + g2 / 2, py0, px0 + g2 / 2 + ln, py0 + tw), pattern='ANSI31', scale=0.6)
f2 = rect(px0 - g2 / 2, py0, px0 + g2 / 2, py0 + tw); PL(f2, 'DET-FILL', True); hatch(f2, grey=8)
dimh(px0 - g2 / 2, px0 + g2 / 2, py0 + tw + 8, '0.02')
L.add_line((px0 - g2 / 2 - ln - 6, py0), (px0 - g2 / 2 - ln - 10, py0), dxfattribs={'layer': 'DET-DIM'})
L.add_line((px0 - g2 / 2 - ln - 6, py0 + tw), (px0 - g2 / 2 - ln - 10, py0 + tw), dxfattribs={'layer': 'DET-DIM'})
L.add_line((px0 - g2 / 2 - ln - 8, py0 - 2), (px0 - g2 / 2 - ln - 8, py0 + tw + 2), dxfattribs={'layer': 'DET-DIM'})
T(L, '0.20', (px0 - g2 / 2 - ln - 10.5, py0 + tw / 2), 2.2, TA.MIDDLE_RIGHT, layer='DET-DIM')
leader((px0, py0 + tw * 0.3), (px0 + ln + 12, py0 - 6), '2 CM FILLER BOARD')
T(L, 'DETAIL 2 - SETTLEMENT JOINT - PLAN', (px0, py0 - 22), 3.0, st='ARB')
L.add_line((px0 - 40, py0 - 24.2), (px0 + 40, py0 - 24.2), dxfattribs={'layer': 'VIEW-TITLE'})
T(L, 'SCALE 1 : 5', (px0, py0 - 27.5), 2.2)

# joint schedule
J = INFO['joints']; WW = {int(k): v[2] for k, v in INFO['villas'].items()}
tx0, ty0 = 232.0, 112.0; cw = [22, 32, 32, 34]; rh = 9.0
T(L, 'JOINT SCHEDULE - BLOCK %d' % BLK, (tx0 + sum(cw) / 2, ty0 + 9), 3.0, st='ARB')
heads = ['JOINT', 'BETWEEN VILLAS', 'WALKWAY LEVELS', 'STEP (m)']
rows = [['SJ-%d' % (i + 1), '%d / %d' % (a, b), '%.2f / %.2f' % (WW[a], WW[b]), '%.2f' % abs(st_)]
        for i, (g, k, a, b, st_) in enumerate(sorted(J, key=lambda j: (j[0] != 'TOP', j[2]), reverse=False))]
allr = [heads] + rows
for r, row in enumerate(allr):
    y = ty0 - r * rh; x = tx0
    for c, val in enumerate(row):
        L.add_lwpolyline(rect(x, y - rh, x + cw[c], y), close=True, dxfattribs={'layer': 'DET-DIM'})
        T(L, val, (x + cw[c] / 2, y - rh / 2), 2.2 if r else 2.0, st='ARB' if r == 0 else 'AR', layer='DET-DIM')
        x += cw[c]
if 'Layout1' in d.layouts and len(d.layouts) > 2:
    d.layouts.delete('Layout1')
d.saveas(out)
print('sheets', [l.name for l in d.layouts if l.name != 'Model'])
