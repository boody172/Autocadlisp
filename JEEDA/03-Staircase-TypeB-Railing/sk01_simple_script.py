"""Staircase Type B railing - SIMPLE GUIDE sheet (A3, colour, minimum lines)."""
import sys, os, math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
OUT = sys.argv[1]
LOGO_DIR = sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(OUT))
d = ezdxf.new('R2018', setup=True)
d.units = 6
m = d.modelspace()
d.styles.add('AR', font='arial.ttf'); d.styles.add('ARB', font='arialbd.ttf')
for n, c, lw in [('WALL', 8, 35), ('WALL-FILL', 253, 0), ('STEP', 8, 13), ('RAIL', 1, 70), ('POST', 7, 35),
                 ('GLASS', 4, 25), ('GLASS-FILL', 151, 0), ('WHR', 30, 50), ('ARROW', 3, 25), ('TEXT', 7, 25),
                 ('DIM', 5, 18), ('CONC', 252, 0), ('MARBLE', 7, 50), ('VP', 8, 0)]:
    d.layers.add(n, color=c, lineweight=lw)
d.layers.get('VP').dxf.plot = 0

def ds(name, txt, asz):
    s = d.dimstyles.new(name)
    s.dxf.dimtxt = txt; s.dxf.dimasz = asz; s.dxf.dimexe = txt * 0.5; s.dxf.dimexo = txt * 0.4
    s.dxf.dimgap = txt * 0.3; s.dxf.dimdec = 2; s.dxf.dimtad = 1; s.dxf.dimtih = 0; s.dxf.dimtoh = 0
    s.dxf.dimtxsty = 'AR'; s.dxf.dimzin = 0; s.dxf.dimdsep = 46; s.dxf.dimlunit = 2
    s.dxf.dimclrd = 5; s.dxf.dimclre = 5; s.dxf.dimclrt = 5
    return name
DS20 = ds('SIMPLE-20', 0.06, 0.05)

def PL(sp, pts, lay, closed=False, w=None, ltype=None):
    a = {'layer': lay}
    if ltype: a['linetype'] = ltype
    e = sp.add_lwpolyline(pts, close=closed, dxfattribs=a)
    if w: e.dxf.const_width = w
    return e
def fill(sp, pts, lay, color=None):
    h = sp.add_hatch(color=color or 256, dxfattribs={'layer': lay}); h.paths.add_polyline_path(pts, is_closed=True); return h
def T(sp, s, p, h, lay='TEXT', al=TA.MIDDLE_CENTER, st='AR', col=None):
    t = sp.add_text(s, height=h, dxfattribs={'layer': lay, 'style': st}); t.set_placement(p, align=al)
    if col: t.dxf.color = col
    return t
def MT(sp, s, p, h, w, lay='TEXT', st='AR', att=1):
    e = sp.add_mtext(s, dxfattribs={'layer': lay, 'style': st, 'char_height': h, 'width': w, 'attachment_point': att})
    e.set_location(p); return e
def dot(sp, c, r, lay='POST'):
    h = sp.add_hatch(color=256, dxfattribs={'layer': lay}); h.paths.add_edge_path().add_arc(c, r, 0, 360)
    sp.add_circle(c, r, dxfattribs={'layer': lay})
def arrowhead(sp, tip, frm, size, lay):
    dx, dy = tip[0] - frm[0], tip[1] - frm[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    b = (tip[0] - ux * size, tip[1] - uy * size)
    sp.add_solid([tip, (b[0] - uy * size * .4, b[1] + ux * size * .4), (b[0] + uy * size * .4, b[1] - ux * size * .4)], dxfattribs={'layer': lay})
def bubble(sp, n, c, r):
    sp.add_circle(c, r, dxfattribs={'layer': 'TEXT', 'color': 1})
    T(sp, str(n), c, r * 1.1, st='ARB', col=1)

# ================================================================ PLANS (model, metres, 1:50)
W, H, WT = 3.68, 3.50, 0.20
def walls(ox):
    o = [(ox - WT, -WT), (ox + W + WT, -WT), (ox + W + WT, H + WT), (ox - WT, H + WT)]
    i = [(ox, 0), (ox + W, 0), (ox + W, H), (ox, H)]
    h = m.add_hatch(color=253, dxfattribs={'layer': 'WALL-FILL'})
    h.paths.add_polyline_path(o, is_closed=True, flags=1); h.paths.add_polyline_path(i, is_closed=True, flags=0)
    PL(m, o, 'WALL', True); PL(m, i, 'WALL', True)

def plan(ox, wx0, steps_bot, steps_top, rail, sides_closed, up_path, whr=None):
    walls(ox)
    wx1, wy0, wy1 = wx0 + 1.44, 1.15, 2.345
    PL(m, [(ox + wx0, wy0), (ox + wx1, wy0), (ox + wx1, wy1), (ox + wx0, wy1)], 'STEP', True)
    for x in steps_bot: m.add_line((ox + x, 0), (ox + x, wy0), dxfattribs={'layer': 'STEP'})
    for k in range(1, 4): m.add_line((ox, wy0 + k * 0.3), (ox + wx0, wy0 + k * 0.3), dxfattribs={'layer': 'STEP'})
    m.add_line((ox, wy0), (ox + wx0, wy0), dxfattribs={'layer': 'STEP'}); m.add_line((ox, wy1), (ox + wx0, wy1), dxfattribs={'layer': 'STEP'})
    m.add_line((ox + wx0, 0), (ox + wx0, wy0), dxfattribs={'layer': 'STEP'}); m.add_line((ox + wx0, wy1), (ox + wx0, H), dxfattribs={'layer': 'STEP'})
    for x in steps_top: m.add_line((ox + x, wy1), (ox + x, H), dxfattribs={'layer': 'STEP'})
    T(m, 'OPEN', (ox + (wx0 + wx1) / 2, 1.85), 0.15, st='ARB', col=8); T(m, 'WELL', (ox + (wx0 + wx1) / 2, 1.63), 0.15, st='ARB', col=8)
    pts = [(ox + x, y) for x, y in rail]
    PL(m, pts, 'RAIL', sides_closed, w=0.05)
    ring = pts if sides_closed else pts
    segs = list(zip(ring, ring[1:] + ([ring[0]] if sides_closed else [])))
    for a, b in segs:
        L = math.dist(a, b); n = max(1, math.ceil(L / 0.90 - 1e-6))
        for k in range(n + 1):
            dot(m, (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n), 0.045)
    up = [(ox + x, y) for x, y in up_path]
    for a_, b_ in zip(up, up[1:]):
        m.add_line(a_, b_, dxfattribs={'layer': 'ARROW', 'lineweight': 50})
    arrowhead(m, up[-1], up[-2], 0.18, 'ARROW')
    T(m, 'UP', (up[0][0] - 0.05, up[0][1] + 0.18), 0.16, 'ARROW', st='ARB', col=3)
    for (x0, y, x1) in (whr or []):
        PL(m, [(ox + x0, y), (ox + x1, y)], 'WHR', w=0.04)

# GF -> FF  (well x 1.15..2.59)
plan(0.0, 1.15, [3.305 - 0.29 * k for k in range(8)], [1.15 + 0.29 * k for k in range(1, 5)],
     [(3.305, 1.09), (1.09, 1.09), (1.09, 2.405), (2.65, 2.405)], False,
     [(3.25, 0.575), (0.575, 0.575), (0.575, 2.925), (2.45, 2.925)])
# FF -> RF  (well x 1.35..2.79)
plan(6.0, 1.35, [2.79 - 0.29 * k for k in range(6)], [1.35 + 0.29 * k for k in range(1, 6)],
     [(2.85, 1.09), (1.29, 1.09), (1.29, 2.405), (2.85, 2.405)], True,
     [(3.25, 0.575), (0.675, 0.575), (0.675, 2.925), (3.0, 2.925)],
     whr=[(0.2, 0.07, 2.30), (0.2, 3.43, 2.60)])

# ================================================================ ELEVATION (model origin 20,0 ; 1:20)
EX = 20.0
nl = lambda x: 0.17 + x * 0.17 / 0.29
prof = [(-0.45, 0.0), (0.0, 0.0)]
for i in range(4):
    prof += [(0.29 * i, 0.17 * (i + 1)), (0.29 * (i + 1), 0.17 * (i + 1))]
prof += [(1.60, 0.68)]
body = [(EX + x, y) for x, y in prof] + [(EX + 1.60, 0.48), (EX + 0.95, 0.48), (EX - 0.05, -0.10), (EX - 0.45, -0.10)]
fill(m, body, 'CONC'); PL(m, [(EX + x, y) for x, y in prof], 'MARBLE')
PL(m, [(EX - 0.30, nl(-0.30)), (EX + 1.20, nl(1.20))], 'DIM', ltype='DASHED')
T(m, 'STEP EDGE LINE', (EX + 1.24, nl(1.20)), 0.045, al=TA.MIDDLE_LEFT, col=5)
RD = 0.0508; RH = 0.95
P1, P2 = 0.145, 1.015
for px in (P1, P2):
    base = 0.17 if px == P1 else 0.68
    fill(m, [(EX + px - RD / 2, base), (EX + px + RD / 2, base), (EX + px + RD / 2, nl(px) + RH - RD), (EX + px - RD / 2, nl(px) + RH - RD)], 'POST', 250)
    fill(m, [(EX + px - 0.038, base), (EX + px + 0.038, base), (EX + px + 0.038, base + 0.015), (EX + px - 0.038, base + 0.015)], 'POST', 7)
hx0, hx1 = -0.10, 1.25
fill(m, [(EX + hx0, nl(hx0) + RH), (EX + hx1, nl(hx1) + RH), (EX + hx1, nl(hx1) + RH - RD), (EX + hx0, nl(hx0) + RH - RD)], 'RAIL', 1)
g0, g1 = P1 + RD / 2 + 0.012, P2 - RD / 2 - 0.012
gp = [(EX + g0, nl(g0) + 0.03), (EX + g1, nl(g1) + 0.03), (EX + g1, nl(g1) + 0.85), (EX + g0, nl(g0) + 0.85)]
fill(m, gp, 'GLASS-FILL', 151); PL(m, gp, 'GLASS', True)
for gx, s in ((g0, -1), (g1, 1)):
    for lv in (nl(gx) + 0.85 - 0.12, nl(gx) + 0.03 + 0.12):
        cx = gx + s * 0.006
        fill(m, [(EX + cx - 0.022, lv - 0.018), (EX + cx + 0.022, lv - 0.018), (EX + cx + 0.022, lv + 0.018), (EX + cx - 0.022, lv + 0.018)], 'POST', 7)
# dims (left side & bottom only)
dm = m.add_linear_dim(base=(EX - 0.22, 0.6), p1=(EX + P1, nl(P1)), p2=(EX + P1, nl(P1) + RH), angle=90, dimstyle=DS20, dxfattribs={'layer': 'DIM'}); dm.render()
dm = m.add_linear_dim(base=(EX + 0.5, -0.28), p1=(EX + P1, 0.17), p2=(EX + P2, 0.68), angle=0, dimstyle=DS20,
                      text='0.87  (MAX. 0.90)', dxfattribs={'layer': 'DIM'}); dm.render()
# bubbles on the right, top to bottom, short leaders
gx_c = (g0 + g1) / 2
bubble(m, 2, (EX + gx_c, nl(gx_c) + 0.44), 0.065)
for n, tgt, at in [(1, (1.20, nl(1.20) + RH - 0.025), (1.85, 2.05)),
                   (4, (P2 - RD / 2 - 0.006 + 0.022, nl(g1) + 0.73), (1.85, 1.62)),
                   (3, (P2 + RD / 2, 1.05), (1.85, 1.15)),
                   (5, (P2 + 0.038, 0.69), (1.85, 0.52))]:
    m.add_line((EX + tgt[0], tgt[1]), (EX + at[0] - 0.065, at[1]), dxfattribs={'layer': 'TEXT', 'color': 1})
    m.add_circle((EX + tgt[0], tgt[1]), 0.008, dxfattribs={'layer': 'TEXT', 'color': 1})
    bubble(m, n, (EX + at[0], at[1]), 0.065)

# ================================================================ PAPER (A3 mm)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from company_tb import add_company_tb
L = d.layouts.new('SIMPLE GUIDE')
L.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units='mm')
PL(L, [(10, 10), (410, 10), (410, 287), (10, 287)], 'TEXT', True)
L.add_line((360, 10), (360, 287), dxfattribs={'layer': 'TEXT'})
def vp(x0, y0, x1, y1, cx, cy, mm_per_m):
    v = L.add_viewport(center=((x0 + x1) / 2, (y0 + y1) / 2), size=(x1 - x0, y1 - y0),
                       view_center_point=(cx, cy), view_height=(y1 - y0) / mm_per_m)
    v.dxf.layer = 'VP'; return v
T(L, 'STAIRCASE RAILING  -  SIMPLE GUIDE', (185, 276), 7, st='ARB')
T(L, 'VILLA TYPE (B)  -  GLASS RAILING WITH STAINLESS STEEL POSTS AND HANDRAIL', (185, 266), 3.5)
vp(14, 150, 112, 258, 1.84, 1.75, 20)
vp(114, 150, 212, 258, 6 + 1.84, 1.75, 20)
for x0, n, a_, b_ in [(14, 1, 'GROUND FLOOR  >  FIRST FLOOR', 'Glass railing on 3 sides of the well (about 5.1 m)'),
                      (114, 2, 'FIRST FLOOR  >  ROOF', 'Glass railing on 4 sides (about 5.8 m). Side A also at roof')]:
    L.add_circle((x0 + 4, 141), 4, dxfattribs={'layer': 'TEXT', 'color': 1}); T(L, str(n), (x0 + 4, 141), 4.5, st='ARB', col=1)
    T(L, a_, (x0 + 10, 142.5), 3.4, al=TA.MIDDLE_LEFT, st='ARB'); T(L, b_, (x0 + 10, 137), 2.4, al=TA.MIDDLE_LEFT)
    T(L, 'SCALE 1:50', (x0 + 10, 132.5), 2.2, al=TA.MIDDLE_LEFT, col=8)
T(L, 'A', (163 + (2.85 + 0.25 - 1.84) * 20 + 2, 204), 3.5, st='ARB', col=1)
ly = 120
items = [('line', 1, 'GLASS RAILING'), ('dot', 7, 'POST'), ('line', 30, 'WALL HANDRAIL'), ('arrow', 3, 'GOING UP')]
for i, (k, c, s_) in enumerate(items):
    x = 16 + i * 49
    if k == 'line':
        e = PL(L, [(x, ly), (x + 12, ly)], 'TEXT', w=1.2); e.dxf.color = c
    elif k == 'dot':
        h = L.add_hatch(color=7); h.paths.add_edge_path().add_arc((x + 6, ly), 1.3, 0, 360)
    else:
        e = PL(L, [(x, ly), (x + 9, ly)], 'TEXT', w=0.4); e.dxf.color = 3
        so = L.add_solid([(x + 12, ly), (x + 9, ly + 1.5), (x + 9, ly - 1.5)]); so.dxf.color = 3
    T(L, s_, (x + 15, ly), 2.8, al=TA.MIDDLE_LEFT, st='ARB')
boxes = [('0.95 m', 'HANDRAIL HEIGHT', 'above step edge or floor'), ('0.90 m', 'MAXIMUM DISTANCE', 'between posts'),
         ('6+6 mm', 'SAFETY GLASS', 'laminated, clear'), ('SS 316', 'STAINLESS STEEL', 'posts and handrails')]
for i, (big, c1, c2) in enumerate(boxes):
    x0 = 14 + i * 50
    PL(L, [(x0, 38), (x0 + 46, 38), (x0 + 46, 100), (x0, 100)], 'TEXT', True)
    T(L, big, (x0 + 23, 82), 7, st='ARB', col=1)
    T(L, c1, (x0 + 23, 62), 2.8, st='ARB'); T(L, c2, (x0 + 23, 56), 2.6)
vp(216, 135, 356, 258, EX + 0.72, 0.92, 50)
L.add_circle((222, 126), 4, dxfattribs={'layer': 'TEXT', 'color': 1}); T(L, '3', (222, 126), 4.5, st='ARB', col=1)
T(L, 'TYPICAL RAILING ON THE STAIR', (228, 127.5), 3.4, al=TA.MIDDLE_LEFT, st='ARB')
T(L, 'Same railing on landings: 0.95 m above floor', (228, 122), 2.4, al=TA.MIDDLE_LEFT)
T(L, 'SCALE 1:20', (228, 117.5), 2.2, al=TA.MIDDLE_LEFT, col=8)
rows = [('HANDRAIL', 'Stainless steel round tube 50.8 mm'), ('GLASS', '6+6 mm laminated glass, 3 cm above steps'),
        ('POST', 'Stainless steel round tube 50.8 mm'), ('CLAMP', 'Stainless steel, 2 on each glass side'),
        ('BASE COVER', 'Stainless steel cover over the marble')]
T(L, 'PARTS', (217, 104), 3.2, al=TA.MIDDLE_LEFT, st='ARB')
for i, (a_, b_) in enumerate(rows):
    y = 95 - i * 9.5
    L.add_circle((221, y), 3.2, dxfattribs={'layer': 'TEXT', 'color': 1}); T(L, str(i + 1), (221, y), 3.4, st='ARB', col=1)
    T(L, a_, (227, y), 2.9, al=TA.MIDDLE_LEFT, st='ARB'); T(L, b_, (254, y), 2.6, al=TA.MIDDLE_LEFT)
T(L, 'For explanation only. Construction details: see R-SH-JA-ARCH-006-R00.  All dimensions in metres.', (14, 20), 2.6, al=TA.MIDDLE_LEFT, col=8)
add_company_tb(d, L, (362, 12, 408, 285), dict(
    dwg_no='R - SH - JA - ARCH - 006- SK01', title='STAIR RAILING - SIMPLE GUIDE', dwg_type='SKETCH',
    date='17- DEC , 2026', notes=['1. FOR EXPLANATION ONLY.', '2. ALL DIMENSIONS IN METRES.', '3. FOR DETAILS SEE', '    R-SH-JA-ARCH-006-R00.']),
    LOGO_DIR)
d.saveas(OUT); print('saved')
