"""Staircase Type B marble - SIMPLE GUIDE sheet SK-02 (A3, colour, minimum lines)."""
import sys, os, math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from company_tb import add_company_tb
OUT = sys.argv[1]
LOGO_DIR = os.path.dirname(os.path.abspath(OUT))
d = ezdxf.new('R2018', setup=True); d.units = 6
m = d.modelspace()
d.styles.add('AR', font='arial.ttf'); d.styles.add('ARB', font='arialbd.ttf')
for n, c, lw in [('WALL', 8, 35), ('WALL-FILL', 253, 0), ('STEP', 9, 13), ('MARBLE', 250, 0), ('TILE', 254, 0),
                 ('JUNC', 5, 70), ('SKRT', 1, 70), ('ARROW', 3, 25), ('TEXT', 7, 25), ('DIM', 5, 18),
                 ('HDRM', 3, 25), ('CONC', 252, 0), ('MORT', 42, 0), ('CEIL', 51, 0), ('BEYOND', 8, 13), ('VP', 8, 0)]:
    d.layers.add(n, color=c, lineweight=lw)
d.layers.get('VP').dxf.plot = 0

def ds(name, txt, asz, col=5):
    s = d.dimstyles.new(name)
    s.dxf.dimtxt = txt; s.dxf.dimasz = asz; s.dxf.dimexe = txt * 0.5; s.dxf.dimexo = txt * 0.4
    s.dxf.dimgap = txt * 0.3; s.dxf.dimdec = 2; s.dxf.dimtad = 1; s.dxf.dimtih = 0; s.dxf.dimtoh = 0
    s.dxf.dimtxsty = 'ARB'; s.dxf.dimzin = 0; s.dxf.dimdsep = 46; s.dxf.dimlunit = 2
    s.dxf.dimclrd = col; s.dxf.dimclre = col; s.dxf.dimclrt = col
    return name
DS50 = ds('S-50', 0.13, 0.10, 3)
DS10 = ds('S-10', 0.026, 0.02, 5)

def PL(sp, pts, lay, closed=False, w=None, col=None):
    e = sp.add_lwpolyline(pts, close=closed, dxfattribs={'layer': lay})
    if w: e.dxf.const_width = w
    if col is not None: e.dxf.color = col
    return e
def fill(sp, pts, lay, col=256, outline=False):
    h = sp.add_hatch(color=col, dxfattribs={'layer': lay}); h.paths.add_polyline_path(pts, is_closed=True)
    if outline: PL(sp, pts, lay, True)
    return h
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def T(sp, s, p, h, al=TA.MIDDLE_CENTER, st='AR', col=None, lay='TEXT', rot=0):
    t = sp.add_text(s, height=h, dxfattribs={'layer': lay, 'style': st, 'rotation': rot}); t.set_placement(p, align=al)
    if col is not None: t.dxf.color = col
    return t
def arrowhead(sp, tip, frm, size, lay, col=None):
    dx, dy = tip[0] - frm[0], tip[1] - frm[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    b = (tip[0] - ux * size, tip[1] - uy * size)
    s = sp.add_solid([tip, (b[0] - uy * size * .4, b[1] + ux * size * .4), (b[0] + uy * size * .4, b[1] - ux * size * .4)], dxfattribs={'layer': lay})
    if col is not None: s.dxf.color = col
def letter(sp, s, c, r, col=5):
    sp.add_circle(c, r, dxfattribs={'layer': 'TEXT', 'color': col}); T(sp, s, c, r * 1.1, st='ARB', col=col)
def note(sp, s, tip, at, h, al=TA.MIDDLE_LEFT):
    T(sp, s, at, h, al)
    ex = at[0] - h * 0.4 if al == TA.MIDDLE_LEFT else at[0] + h * 0.4
    sp.add_line(tip, (ex, at[1]), dxfattribs={'layer': 'TEXT', 'color': 8})
    sp.add_circle(tip, h * 0.18, dxfattribs={'layer': 'TEXT', 'color': 8})

# ================================================================ 1. SECTION  (model x' = x + 119.78 ; y = level)  1:50
SX = 40.0
X = lambda x: SX + x
K = 0.0086                                  # nosing arc centre -> top of tread
W = 3.68
fill(m, [(X(-0.2), 0.15), (X(0), 0.15), (X(0), 8.4), (X(-0.2), 8.4)], 'WALL-FILL', 253, True)
fill(m, [(X(W), 0.15), (X(W + 0.2), 0.15), (X(W + 0.2), 8.4), (X(W), 8.4)], 'WALL-FILL', 253, True)
fill(m, [(X(0), 0.15), (X(W), 0.15), (X(W), 0.40), (X(0), 0.40)], 'CONC', 252)              # GF slab
fill(m, [(X(1.30), 3.55), (X(W), 3.55), (X(W), 3.80), (X(1.30), 3.80)], 'CONC', 252)         # FF slab
fill(m, [(X(1.80), 6.95), (X(W), 6.95), (X(W), 7.20), (X(1.80), 7.20)], 'CONC', 252)         # roof slab

def near_flight(xn, z0, n, floor, wall_x=0.0, soffit=None):
    """flight rising to the LEFT. xn = first nosing x', z0 = first tread top"""
    prof = [(xn, floor), (xn, z0)]
    for k in range(n):
        x1 = max(xn - 0.29 * (k + 1), wall_x)
        prof += [(x1, z0 + 0.17 * k)]
        if k < n - 1: prof += [(x1, z0 + 0.17 * (k + 1))]
    body = [(X(a), b) for a, b in prof] + [(X(p[0]), p[1]) for p in soffit]
    fill(m, body, 'CONC', 252)
    top = [(X(a), b) for a, b in prof]
    PL(m, top, 'MARBLE', w=0.035, col=250)
    return prof
def far_flight(x0, z0, n, start_floor):
    pts = [(X(x0 - 0.29), start_floor)]
    for k in range(n):
        pts += [(X(x0 + 0.29 * k), start_floor + 0.17 * k), (X(x0 + 0.29 * k), start_floor + 0.17 * (k + 1))]
    PL(m, pts, 'BEYOND', col=8)
    return pts

# GF flight 1-9 (near): nosing x' 2.595, top 0.6028+K
z1 = 0.6028 + K
pitch1 = lambda x: z1 + (2.595 - x) * 0.17 / 0.29
near_flight(2.595, z1, 9, 0.40, soffit=[(0, 1.80), (2.32, 0.40)])
fill(m, rect(X(2.595), 0.40, X(W), 0.45), 'TILE', 254)            # GF lobby tiles
# turning steps 10-13 and 26-33 (edge-on) - light band
for zb, zt, lab in [(z1 + 8 * 0.17, 2.83, '10-13'), (4.8714, 6.06, '26-33')]:
    fill(m, rect(X(0), zb, X(0.28), zt), 'CEIL', 9, False); PL(m, rect(X(0), zb, X(0.28), zt), 'BEYOND', True, col=8)
# F2 14-20 beyond (rising to the right) up to FF
far_flight(0.2415, 2.983 + K, 6, 2.83)
# FF landing marble strip + tiles
fill(m, rect(X(1.6915), 3.80, X(2.045), 3.85), 'MARBLE', 250)
fill(m, rect(X(2.045), 3.80, X(W), 3.85), 'TILE', 254)
# F3 21-26 near, rising to left
z3 = 4.003 + K
near_flight(1.6576, z3, 6, 3.85, soffit=[(0, 4.525), (1.393, 3.66), (1.55, 3.55)])
pitch_soffit = lambda x: 4.6215 + (x + 0.155) * (3.6604 - 4.6215) / (1.393 + 0.155)
# F4 35-40 beyond up to roof
far_flight(0.164, 6.213 + K, 6, 6.06)
m.add_line((X(1.614), 6.213 + K + 0.17 * 5), (X(1.904), 6.213 + K + 0.17 * 5), dxfattribs={'layer': 'BEYOND', 'color': 8})
m.add_line((X(1.904), 6.213 + K + 0.17 * 5), (X(1.904), 7.25), dxfattribs={'layer': 'BEYOND', 'color': 8})
fill(m, rect(X(1.904), 7.20, X(W), 7.25), 'TILE', 254)
# ceilings (gypsum)
fill(m, rect(X(1.93), 3.2715, X(2.72), 3.55), 'CEIL', 51, False); PL(m, rect(X(1.93), 3.2715, X(2.72), 3.55), 'TEXT', True, col=8)
fill(m, rect(X(1.84), 6.7515, X(W), 6.95), 'CEIL', 51, False); PL(m, rect(X(1.84), 6.7515, X(W), 6.95), 'TEXT', True, col=8)
# junction marks (blue)
for xj, z in [(2.595, 0.45), (2.045, 3.85), (1.904, 7.25)]:
    m.add_line((X(xj), z - 0.10), (X(xj), z + 0.12), dxfattribs={'layer': 'JUNC', 'lineweight': 70})
# floor names
for y, a, b in [(0.75, 'GROUND FLOOR', '+0.45'), (4.20, 'FIRST FLOOR', '+3.85'), (7.60, 'ROOF', '+7.25')]:
    x = 2.66 if y < 1 else 2.15
    T(m, a, (X(x), y + 0.10), 0.105, TA.MIDDLE_LEFT, 'ARB'); T(m, b, (X(x), y - 0.10), 0.11, TA.MIDDLE_LEFT, col=1)
# clear heights (green)
H = []
xa = 1.9313; za = pitch1(xa); H.append(('A', xa, za, 3.2715))
xb = 1.3933; H.append(('B', xb, pitch1(xb), pitch_soffit(xb)))
H.append(('C', 3.35, 3.85, 6.7515))
for _, x, z0_, z1_ in H:
    dm = m.add_linear_dim(base=(X(x), (z0_ + z1_) / 2), p1=(X(x), z0_), p2=(X(x), z1_), angle=90, dimstyle=DS50,
                          text='<> m', dxfattribs={'layer': 'HDRM'}); dm.render()
HMIN = min(z1_ - z0_ for _, x, z0_, z1_ in H)
# break lines at wall tops
for x0 in (-0.2, W):
    m.add_line((X(x0 - 0.05), 8.40), (X(x0 + 0.25), 8.40), dxfattribs={'layer': 'WALL'})

# ================================================================ 2/3. PLANS  1:50
PW, PH = 3.68, 3.50
def plan(ox, well_x0, bot_end, top_end, steps_bot, steps_top, up_path, levels):
    wx1 = well_x0 + 1.44; wy0, wy1 = 1.15, 2.345
    fill(m, rect(ox, 0, ox + PW, PH), 'TILE', 254)                                 # floor tiles everywhere
    fill(m, rect(ox, 0, ox + bot_end, wy0), 'MARBLE', 250)                          # bottom run
    fill(m, rect(ox, wy0, ox + well_x0, wy1), 'MARBLE', 250)                        # turning steps
    fill(m, rect(ox, wy1, ox + top_end, PH), 'MARBLE', 250)                         # top run
    fill(m, rect(ox + well_x0, wy0, ox + wx1, wy1), 'TEXT', 255); PL(m, rect(ox + well_x0, wy0, ox + wx1, wy1), 'WALL', True)
    for x in steps_bot: m.add_line((ox + x, 0), (ox + x, wy0), dxfattribs={'layer': 'STEP', 'color': 255})
    for x in steps_top: m.add_line((ox + x, wy1), (ox + x, PH), dxfattribs={'layer': 'STEP', 'color': 255})
    for k in range(1, 4): m.add_line((ox, wy0 + k * 0.3), (ox + well_x0, wy0 + k * 0.3), dxfattribs={'layer': 'STEP', 'color': 255})
    m.add_line((ox + well_x0, 0), (ox + well_x0, wy0), dxfattribs={'layer': 'STEP'})
    m.add_line((ox + well_x0, wy1), (ox + well_x0, PH), dxfattribs={'layer': 'STEP'})
    # walls (3 sides; right side open to lobby)
    for r in [rect(ox - 0.2, -0.2, ox + PW, 0), rect(ox - 0.2, 0, ox, PH), rect(ox - 0.2, PH, ox + PW, PH + 0.2)]:
        fill(m, r, 'WALL-FILL', 253, True)
    # skirting (red) along walls of the runs
    PL(m, [(ox + bot_end, 0.03), (ox + 0.03, 0.03), (ox + 0.03, PH - 0.03), (ox + top_end, PH - 0.03)], 'SKRT', w=0.05)
    # junction lines (blue)
    m.add_line((ox + bot_end, 0), (ox + bot_end, wy0), dxfattribs={'layer': 'JUNC', 'lineweight': 70})
    m.add_line((ox + top_end, wy1), (ox + top_end, PH), dxfattribs={'layer': 'JUNC', 'lineweight': 70})
    up = [(ox + x, y) for x, y in up_path]
    for a_, b_ in zip(up, up[1:]):
        m.add_line(a_, b_, dxfattribs={'layer': 'ARROW', 'lineweight': 50})
    arrowhead(m, up[-1], up[-2], 0.18, 'ARROW')
    T(m, 'UP', (up[0][0] - 0.05, up[0][1] + 0.17), 0.14, st='ARB', col=3)
    T(m, 'OPEN', (ox + well_x0 + 0.72, 1.85), 0.14, st='ARB', col=8); T(m, 'WELL', (ox + well_x0 + 0.72, 1.64), 0.14, st='ARB', col=8)
    for s, p in levels:
        T(m, s, (ox + p[0], p[1]), 0.14, st='ARB', col=1)
plan(0.0, 1.15, 3.305, 2.89, [3.305 - 0.29 * k for k in range(1, 8)], [1.15 + 0.29 * k for k in range(1, 6)],
     [(3.20, 0.575), (0.575, 0.575), (0.575, 2.925), (2.70, 2.925)], [('+0.45', (3.15, 1.75))])
plan(6.0, 1.35, 2.76, 2.88, [2.76 - 0.29 * k for k in range(1, 6)], [1.35 + 0.29 * k for k in range(1, 6)],
     [(2.65, 0.575), (0.675, 0.575), (0.675, 2.925), (2.70, 2.925)], [('+3.85', (3.24, 1.75)), ('+7.25', (3.28, 3.05))])

# ================================================================ DETAILS 1:10
def concrete(pts): fill(m, pts, 'CONC', 252)
def black(r): fill(m, r, 'MARBLE', 250)
def mort(r): fill(m, r, 'MORT', 42)
TH = 0.024
# A - one step
A = (60.0, 0.0)
ax = lambda x: A[0] + x
concrete([(ax(-0.12), -0.15), (ax(0.04), -0.15), (ax(0.04), 0.12), (ax(0.31), 0.12), (ax(0.31), 0.29), (ax(0.45), 0.29),
          (ax(0.45), 0.05), (ax(0.04), -0.15)])
concrete(rect(ax(-0.12), -0.15, ax(0.04), -0.05))
mort(rect(ax(-0.12), -0.05, ax(0.0), -0.03)); black(rect(ax(-0.12), -0.03, ax(0.0), 0.0))
mort(rect(ax(0.02), 0.0, ax(0.04), 0.12)); black(rect(ax(0.0), 0.0, ax(0.02), 0.14))
mort(rect(ax(0.02), 0.12, ax(0.31), 0.14)); black(rect(ax(0.0), 0.14, ax(0.31), 0.17))
mort(rect(ax(0.31), 0.17, ax(0.33), 0.29)); black(rect(ax(0.29), 0.17, ax(0.31), 0.31))
mort(rect(ax(0.31), 0.29, ax(0.45), 0.31)); black(rect(ax(0.29), 0.31, ax(0.45), 0.34))
dm = m.add_linear_dim(base=(ax(-0.07), 0.08), p1=(ax(0.0), 0.0), p2=(ax(0.0), 0.17), angle=90, dimstyle=DS10, dxfattribs={'layer': 'DIM'}); dm.render()
dm = m.add_linear_dim(base=(ax(0.15), 0.25), p1=(ax(0.0), 0.17), p2=(ax(0.29), 0.17), angle=0, dimstyle=DS10, dxfattribs={'layer': 'DIM'}); dm.render()
note(m, 'MARBLE 3 cm', (ax(0.40), 0.325), (ax(0.12), 0.46), TH)
note(m, 'CONCRETE STEP', (ax(0.25), 0.05), (ax(0.15), -0.22), TH)
# B - skirting (section at wall)
B = (62.0, 0.0)
bx = lambda x: B[0] + x
fill(m, rect(bx(-0.16), -0.20, bx(-0.015), 0.45), 'WALL-FILL', 253, True)
fill(m, rect(bx(-0.015), 0.10, bx(0.0), 0.45), 'TEXT', 255); PL(m, rect(bx(-0.015), 0.10, bx(0.0), 0.45), 'WALL', True)
concrete(rect(bx(-0.015), -0.20, bx(0.30), -0.05))
mort(rect(bx(-0.015), -0.05, bx(0.30), -0.03)); black(rect(bx(-0.015), -0.03, bx(0.30), 0.0))
mort(rect(bx(-0.015), 0.0, bx(0.0), 0.10)); black(rect(bx(0.0), 0.0, bx(0.02), 0.10))
dm = m.add_linear_dim(base=(bx(0.08), 0.05), p1=(bx(0.02), 0.0), p2=(bx(0.02), 0.10), angle=90, dimstyle=DS10, dxfattribs={'layer': 'DIM'}); dm.render()
note(m, 'WALL + WHITE PAINT', (bx(-0.005), 0.30), (bx(0.06), 0.42), TH)
note(m, 'MARBLE SKIRTING', (bx(0.01), 0.07), (bx(0.06), 0.22), TH)
note(m, 'MARBLE STEP', (bx(0.20), -0.015), (bx(0.10), -0.22), TH)
# C - stair meets floor tiles
C = (64.0, 0.0)
cx = lambda x: C[0] + x
concrete(rect(cx(-0.25), -0.20, cx(0.27), -0.05))
mort(rect(cx(-0.25), -0.05, cx(0.0), -0.03)); black(rect(cx(-0.25), -0.03, cx(0.0), 0.0))
mort(rect(cx(0.0), -0.05, cx(0.27), -0.01)); fill(m, rect(cx(0.0), -0.01, cx(0.27), 0.0), 'TILE', 253)
m.add_line((cx(0.0), -0.08), (cx(0.0), 0.10), dxfattribs={'layer': 'JUNC', 'lineweight': 70})
T(m, 'SAME LEVEL', (cx(0.0), 0.14), TH, st='ARB', col=5)
T(m, 'BLACK MARBLE', (cx(-0.125), 0.05), TH); T(m, 'FLOOR TILES', (cx(0.135), 0.05), TH)
note(m, 'MARBLE 3 cm', (cx(-0.10), -0.015), (cx(-0.22), -0.30), TH)
note(m, 'TILE 1 cm', (cx(0.15), -0.005), (cx(0.04), -0.36), TH)

# ================================================================ PAPER A3
L = d.layouts.new('SIMPLE GUIDE')
L.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units='mm')
PL(L, rect(10, 10, 410, 287), 'TEXT', True)
L.add_line((360, 10), (360, 287), dxfattribs={'layer': 'TEXT'})
def vp(x0, y0, x1, y1, cx_, cy_, mm_per_m):
    v = L.add_viewport(center=((x0 + x1) / 2, (y0 + y1) / 2), size=(x1 - x0, y1 - y0),
                       view_center_point=(cx_, cy_), view_height=(y1 - y0) / mm_per_m)
    v.dxf.layer = 'VP'
def caption(x0, y, mark, a, b, sc, col=1):
    L.add_circle((x0 + 4, y), 4, dxfattribs={'layer': 'TEXT', 'color': col}); T(L, mark, (x0 + 4, y), 4.5, st='ARB', col=col)
    T(L, a, (x0 + 10, y + 1.5), 3.4, TA.MIDDLE_LEFT, 'ARB')
    if b: T(L, b, (x0 + 10, y - 4), 2.4, TA.MIDDLE_LEFT)
    T(L, sc, (x0 + 10, y - (8.5 if b else 4)), 2.2, TA.MIDDLE_LEFT, col=8)
T(L, 'STAIRCASE MARBLE  -  SIMPLE GUIDE', (185, 276), 7, st='ARB')
T(L, 'VILLA TYPE (B)  -  BLACK MARBLE STAIR FROM GROUND FLOOR TO ROOF', (185, 266), 3.5)
vp(14, 56, 110, 258, X(1.84), 4.30, 20)
caption(14, 46, '1', 'SECTION THROUGH THE STAIR', 'Green = free height above the steps', 'SCALE 1:50')
vp(114, 168, 206, 258, 1.84, 1.75, 20)
vp(210, 168, 302, 258, 6 + 1.84, 1.75, 20)
caption(114, 159, '2', 'GROUND  >  FIRST FLOOR', 'Black marble on all steps', 'SCALE 1:50')
caption(210, 159, '3', 'FIRST FLOOR  >  ROOF', 'Black marble on all steps', 'SCALE 1:50')
vp(114, 72, 176, 148, ax(0.165), 0.12, 100)
vp(180, 72, 242, 148, bx(0.12), 0.12, 100)
vp(246, 72, 302, 148, cx(0.01), -0.08, 100)
caption(114, 64, 'A', 'ONE STEP', None, 'SCALE 1:10', 5)
caption(180, 64, 'B', 'SKIRTING', None, 'SCALE 1:10', 5)
caption(246, 64, 'C', 'STAIR MEETS TILES', None, 'SCALE 1:10', 5)
# materials key
T(L, 'COLOURS', (308, 252), 3.2, TA.MIDDLE_LEFT, 'ARB')
keys = [('fill', 250, 'BLACK MARBLE', 'steps and landings'), ('line', 1, 'SKIRTING', 'black marble, 10 cm'),
        ('fill', 254, 'FLOOR TILES', 'grey porcelain 60x60'), ('line', 5, 'JUNCTION LINE', 'marble meets tiles'),
        ('fill', 51, 'CEILING', 'gypsum, white paint'), ('line', 3, 'FREE HEIGHT', 'above the steps')]
for i, (k, c, a, b) in enumerate(keys):
    y = 243 - i * 12
    if k == 'fill':
        h = L.add_hatch(color=c); h.paths.add_polyline_path(rect(308, y - 3, 318, y + 3), is_closed=True)
        PL(L, rect(308, y - 3, 318, y + 3), 'TEXT', True, col=8)
    else:
        e = PL(L, [(308, y), (318, y)], 'TEXT', w=1.2); e.dxf.color = c
    T(L, a, (321, y + 1.6), 2.6, TA.MIDDLE_LEFT, 'ARB'); T(L, b, (321, y - 2.0), 2.2, TA.MIDDLE_LEFT)
boxes = [('0.17 m', 'STEP HEIGHT'), ('0.29 m', 'STEP DEPTH'), (f'{HMIN:.2f} m', 'LOWEST FREE HEIGHT', 'minimum allowed 2.03 m - OK'),
         ('3 cm', 'MARBLE THICKNESS')]
for i, bx_ in enumerate(boxes):
    top = 170 - i * 37
    PL(L, rect(308, top - 33, 356, top), 'TEXT', True)
    T(L, bx_[0], (332, top - 11), 7, st='ARB', col=1)
    T(L, bx_[1], (332, top - 22), 2.6, st='ARB')
    if len(bx_) > 2: T(L, bx_[2], (332, top - 27.5), 2.1)
T(L, 'For explanation only. Construction details: see R-SH-JA-ARCH-005-R01.  All dimensions in metres.', (114, 22), 2.6, TA.MIDDLE_LEFT, col=8)
add_company_tb(d, L, (362, 12, 408, 285), dict(
    dwg_no='R - SH - JA - ARCH - 005- SK02', title='STAIR MARBLE - SIMPLE GUIDE', dwg_type='SKETCH',
    date='17- DEC , 2026', notes=['1. FOR EXPLANATION ONLY.', '2. ALL DIMENSIONS IN METRES.', '3. FOR DETAILS SEE', '    R-SH-JA-ARCH-005-R01.']),
    LOGO_DIR)
d.saveas(OUT); print('saved', 'free heights', [(n, round(b - a, 3)) for n, x, a, b in H])
