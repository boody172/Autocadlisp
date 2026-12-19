"""External Tiles Plan Villa Type A - R03 (answers 0046-00 / 0046-01 code C comments). Simple style, A3, 2 sheets."""
import sys, os, math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from company_tb import add_company_tb
OUT = sys.argv[1]
LOGO_DIR = os.path.dirname(os.path.abspath(OUT))
TILE, JNT = 0.45, 0.003            # FF8 ceramic 45x45, 3 mm joint
MOD = TILE + JNT
d = ezdxf.new('R2018', setup=True); d.units = 6
m = d.modelspace()
d.styles.add('AR', font='arial.ttf'); d.styles.add('ARB', font='arialbd.ttf')
for n, c, lw in [('BOUND', 7, 50), ('HOUSE', 8, 35), ('HOUSE-FILL', 254, 0), ('TILE', 40, 9), ('INTERLOCK', 32, 9),
                 ('MARBLE', 250, 0), ('MJ', 1, 40), ('STEP', 5, 35), ('LEVEL', 3, 18), ('TEXT', 7, 25), ('DIM', 5, 18),
                 ('CONC', 252, 0), ('MORT', 42, 0), ('SAND', 51, 0), ('SOIL', 33, 0), ('VP', 8, 0)]:
    d.layers.add(n, color=c, lineweight=lw)
d.layers.get('VP').dxf.plot = 0

def ds(name, txt, asz, col=5):
    s = d.dimstyles.new(name)
    s.dxf.dimtxt = txt; s.dxf.dimasz = asz; s.dxf.dimexe = txt * 0.5; s.dxf.dimexo = txt * 0.4
    s.dxf.dimgap = txt * 0.3; s.dxf.dimdec = 2; s.dxf.dimtad = 1; s.dxf.dimtih = 0; s.dxf.dimtoh = 0
    s.dxf.dimtxsty = 'ARB'; s.dxf.dimzin = 0; s.dxf.dimdsep = 46; s.dxf.dimlunit = 2
    s.dxf.dimclrd = col; s.dxf.dimclre = col; s.dxf.dimclrt = col
    return name
DS100 = ds('S-100', 0.22, 0.15)
DS75 = ds('S-75', 0.17, 0.12)
DS10 = ds('S-10', 0.024, 0.018)
DS20 = ds('S-20', 0.05, 0.035)

def PL(sp, pts, lay, closed=False, w=None, col=None, lt=None):
    e = sp.add_lwpolyline(pts, close=closed, dxfattribs={'layer': lay})
    if w: e.dxf.const_width = w
    if col is not None: e.dxf.color = col
    if lt: e.dxf.linetype = lt
    return e
def fill(sp, pts, lay, col=256, pat='SOLID', sc=1.0, ang=0):
    h = sp.add_hatch(color=col, dxfattribs={'layer': lay})
    if pat != 'SOLID': h.set_pattern_fill(pat, scale=sc, angle=ang, color=col)
    h.paths.add_polyline_path(pts, is_closed=True); return h
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def T(sp, s, p, h, al=TA.MIDDLE_CENTER, st='AR', col=None, lay='TEXT', rot=0):
    t = sp.add_text(s, height=h, dxfattribs={'layer': lay, 'style': st, 'rotation': rot}); t.set_placement(p, align=al)
    if col is not None: t.dxf.color = col
    return t
def note(sp, s, tip, at, h, al=TA.MIDDLE_LEFT, col=None):
    T(sp, s, at, h, al, col=col)
    ex = at[0] - h * 0.4 if al == TA.MIDDLE_LEFT else at[0] + h * 0.4
    sp.add_line(tip, (ex, at[1]), dxfattribs={'layer': 'TEXT', 'color': 8})
    sp.add_circle(tip, h * 0.15, dxfattribs={'layer': 'TEXT', 'color': 8})
def dim(p1, p2, base, style, ang=0):
    m.add_linear_dim(base=base, p1=p1, p2=p2, angle=ang, dimstyle=style, dxfattribs={'layer': 'DIM'}).render()
def tag(code, p, h=0.24, col=6):
    w = h * (0.75 * len(code) + 0.6)
    PL(m, rect(p[0] - w / 2, p[1] - h * 0.85, p[0] + w / 2, p[1] + h * 0.85), 'TEXT', True, col=col)
    T(m, code, p, h, st='ARB', col=col)
def level(p, s, h=0.15):
    m.add_circle(p, h * 0.45, dxfattribs={'layer': 'LEVEL'})
    fill(m, [(p[0], p[1]), (p[0] + h * .45, p[1]), (p[0] + h * .45 * math.cos(math.radians(90)), p[1] + h * .45)], 'LEVEL', 3)
    T(m, s, (p[0] + h * 0.7, p[1]), h, TA.MIDDLE_LEFT, 'ARB', col=3)

# ---------------------------------------------------------------- setting-out rule: no edge cut smaller than half a tile
def setout(L):
    n = int((L + JNT) // MOD); rem = L - (n * MOD - JNT)
    if rem < 0.005: return n, [], 0.0, 0.0
    if rem / 2 >= TILE / 2 - 1e-9: return n, ['both'], rem / 2, rem / 2
    if rem >= TILE / 2: return n, ['one'], rem, 0.0
    n -= 1; c = (rem + MOD) / 2; return n, ['both'], c, c
def lines(a0, L, _=0):
    """joint centre positions along an axis from a0, length L"""
    n, how, c1, c2 = setout(L)
    pos = []
    x = a0 + (c1 + JNT / 2 if c1 > 0 else MOD - JNT / 2)
    while x < a0 + L - 0.02:
        pos.append(x); x += MOD
    return pos, (n, c1, c2)

# ---------------------------------------------------------------- PLAN geometry (m, origin = front-left of plot, walkway side)
PW, PD = 10.0, 24.60
B_IN = (0.20, 9.79)                                     # inside faces of side boundary walls
HOUSE = [(0.20, 5.75), (8.01, 5.75), (8.01, 21.77), (4.60, 21.77), (4.60, 23.15), (2.92, 23.15), (2.92, 24.58), (0.20, 24.58)]
ZONES = {   # name: (x0, y0, x1, y1, finish)
    'FRONT YARD': (3.20, 0.0, 9.79, 5.73, 'FF8'),
    'SIDE PASSAGE': (8.01, 5.73, 9.79, 21.77, 'FF8'),
    'BACK YARD': (4.60, 21.77, 9.79, 24.58, 'FF8'),
    'BACK YARD (LEFT)': (2.92, 23.15, 4.60, 24.58, 'FF8'),
}
PARK = (0.20, 0.0, 3.20, 5.75)
# boundary walls
fill(m, rect(0, 0, 0.20, PD), 'HOUSE-FILL', 252); fill(m, rect(9.79, 0, PW, PD), 'HOUSE-FILL', 252)
fill(m, rect(0, PD - 0.02, PW, PD + 0.18), 'HOUSE-FILL', 252)
PL(m, rect(0, 0, PW, PD + 0.18), 'BOUND', True)
# house
fill(m, HOUSE, 'HOUSE-FILL', 254); PL(m, HOUSE, 'HOUSE', True)
T(m, 'VILLA', (4.1, 15.0), 0.55, st='ARB', col=8); T(m, 'INSIDE  F.F.L. +0.45', (4.1, 14.2), 0.26, col=8)
T(m, '(INTERNAL FLOORS NOT IN THIS DRAWING)', (4.1, 13.6), 0.2, col=8)
# tile grids
setout_rows = []
for name, (x0, y0, x1, y1, f) in ZONES.items():
    vx, ix = lines(x0, x1 - x0, 0); hy, iy = lines(y0, y1 - y0, 0)
    for x in vx: m.add_line((x, y0), (x, y1), dxfattribs={'layer': 'TILE'})
    for y in hy: m.add_line((x0, y), (x1, y), dxfattribs={'layer': 'TILE'})
    PL(m, rect(x0, y0, x1, y1), 'TILE', True, col=40)
    setout_rows.append((name, x1 - x0, y1 - y0, ix, iy))
# parking interlock (herringbone hatch, as tender)
h = fill(m, rect(*PARK), 'INTERLOCK', 32, 'HERRING', 0.02)
PL(m, rect(*PARK), 'INTERLOCK', True)
# kerb between parking and front yard
fill(m, rect(3.15, 0.0, 3.25, 5.75), 'CONC', 252)
# marble steps / landings
STEPS = {'ST-1': rect(3.08, 5.73, 5.53, 6.03), 'ST-2': rect(8.01, 5.73, 9.79, 6.03),
         'ST-3': rect(7.71, 12.08, 8.01, 15.55), 'ST-4': rect(3.18, 21.77, 4.60, 23.15)}
for k, r in STEPS.items():
    fill(m, r, 'MARBLE', 250); PL(m, r, 'STEP', True)
# movement joints (red dashed): bays <= 3.6 m, on tile joints
def snap(v, grid):
    return min(grid, key=lambda g: abs(g - v)) if grid else v
MJ = []
fx0, fy0, fx1, fy1, _ = ZONES['FRONT YARD']; fvx, _ = lines(fx0, fx1 - fx0, 0); fhy, _ = lines(fy0, fy1 - fy0, 0)
MJ += [((snap(6.5, fvx), fy0), (snap(6.5, fvx), fy1)), ((fx0, snap(2.9, fhy)), (fx1, snap(2.9, fhy)))]
sx0, sy0, sx1, sy1, _ = ZONES['SIDE PASSAGE']; shy, _ = lines(sy0, sy1 - sy0, 0)
nb = math.ceil((sy1 - sy0) / 3.6)
for k in range(1, nb): MJ.append(((sx0, snap(sy0 + k * (sy1 - sy0) / nb, shy)), (sx1, snap(sy0 + k * (sy1 - sy0) / nb, shy))))
bx0, by0, bx1, by1, _ = ZONES['BACK YARD']; bvx, _ = lines(bx0, bx1 - bx0, 0)
MJ.append(((snap(7.2, bvx), by0), (snap(7.2, bvx), by1)))
for a, b in MJ: PL(m, [a, b], 'MJ', w=0.05)
# perimeter joints (against all walls) - thin red
for name, (x0, y0, x1, y1, f) in ZONES.items():
    PL(m, rect(x0 + 0.02, y0 + 0.02, x1 - 0.02, y1 - 0.02), 'MJ', True, lt='DASHED')
# tags & labels
tag('FF3', (1.70, 3.6)); T(m, 'PARKING', (1.70, 2.9), 0.24, st='ARB'); T(m, 'INTERLOCK', (1.70, 2.5), 0.2)
tag('FF8', (5.0, 3.6)); T(m, 'FRONT YARD', (5.0, 2.9), 0.24, st='ARB')
tag('FF8', (8.9, 10.0)); T(m, 'SIDE', (8.9, 9.3), 0.22, st='ARB'); T(m, 'PASSAGE', (8.9, 8.95), 0.22, st='ARB')
tag('FF8', (7.0, 23.6)); T(m, 'BACK YARD', (7.0, 22.9), 0.24, st='ARB')
for k, (lx, ly) in {'ST-1': (4.3, 6.55), 'ST-2': (8.9, 6.45), 'ST-3': (7.0, 16.0), 'ST-4': (1.9, 22.45)}.items():
    T(m, k, (lx, ly), 0.24, st='ARB', col=5)
T(m, 'G. DOOR', (1.70, -0.30), 0.2, col=8); T(m, 'ENT. DOOR', (6.4, -0.30), 0.2, col=8)
T(m, 'WALKWAY  0.00', (5.0, -0.75), 0.24, st='ARB', col=3)
# levels and slopes
for p, s in [((3.6, 0.5), '+0.12'), ((6.2, 4.9), '+0.15'), ((8.2, 7.0), '+0.25'), ((8.2, 13.0), '+0.28'),
             ((8.2, 20.6), '+0.32'), ((5.4, 24.0), '+0.35'), ((0.8, 4.9), '+0.12')]:
    level(p, s)
def slope(p, q, s):
    m.add_line(p, q, dxfattribs={'layer': 'LEVEL'})
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy); ux, uy = dx / L, dy / L
    fill(m, [q, (q[0] - ux * .2 - uy * .07, q[1] - uy * .2 + ux * .07), (q[0] - ux * .2 + uy * .07, q[1] - uy * .2 - ux * .07)], 'LEVEL', 3)
    T(m, s, ((p[0] + q[0]) / 2 - uy * 0.15, (p[1] + q[1]) / 2 + ux * 0.15), 0.14, col=3, rot=math.degrees(math.atan2(dy, dx)))
slope((9.35, 20.5), (9.35, 7.5), 'FALL 0.4%'); slope((7.5, 5.2), (7.5, 1.0), 'FALL 0.5%')
slope((1.7, 5.3), (1.7, 1.0), 'FALL 1%')
# overall dims
dim((0, 0), (PW, 0), (0, -1.25), DS100)
dim((0, 0), (0, PD), (-0.7, 0), DS100, 90)
dim((3.20, 0), (9.79, 0), (0, -0.05), DS100) if False else None
dim((0.20, 5.75), (3.20, 5.75), (0, 6.35), DS100)
dim((8.01, 16.5), (9.79, 16.5), (0, 16.5), DS100)
dim((9.79, 0), (9.79, 5.73), (10.45, 0), DS100, 90)
dim((9.79, 5.73), (9.79, 21.77), (10.45, 0), DS100, 90)
dim((9.79, 21.77), (9.79, 24.58), (10.45, 0), DS100, 90)
# section marks
def secmark(p, q, s):
    PL(m, [p, q], 'STEP', w=0.04, col=1)
    for c in (p, q): m.add_circle(c, 0.28, dxfattribs={'layer': 'TEXT', 'color': 1}); T(m, s, c, 0.26, st='ARB', col=1)
secmark((4.3, 4.9), (4.3, 7.5), '3')      # ST-1 section
secmark((0.6, 1.2), (4.0, 1.2), '2')      # parking/front yard
secmark((8.6, 18.0), (11.0, 18.0), '1')

# ================================================================ DETAILS (model, x >= 40, far apart)
TXT = 0.024
def layers_section(ox, oy, width, build, label_x):
    y = oy
    for i, (t, lay, col, pat, sc, txt) in enumerate(build):
        r = rect(ox, y - t, ox + width, y)
        fill(m, r, lay, col, pat, sc); PL(m, r, 'TEXT', True, col=8)
        ly = oy + 0.03 - i * 0.075
        tip = (ox + width * (0.55 + 0.07 * i), y - t / 2)
        T(m, txt, (label_x, ly), TXT, TA.MIDDLE_LEFT)
        m.add_lwpolyline([tip, (label_x - 0.12, ly), (label_x - 0.02, ly)], dxfattribs={'layer': 'TEXT', 'color': 8})
        m.add_circle(tip, 0.004, dxfattribs={'layer': 'TEXT', 'color': 8})
        y -= t
    return y
def vdims(x, oy, build, style):
    y = oy
    for t, *_ in build:
        if t >= 0.03: dim((x, y), (x, y - t), (x - 0.07, 0), style, 90)
        y -= t
D1 = [(0.010, 'MARBLE', 254, 'SOLID', 1, 'FF8 CERAMIC 45x45, 10 mm, JOINT 3 mm'),
      (0.050, 'MORT', 42, 'AR-SAND', 0.003, 'MORTAR BED 1:4, 50 mm, TO FALLS'),
      (0.002, 'TEXT', 5, 'SOLID', 1, 'POLYETHYLENE SHEET 0.2 mm'),
      (0.100, 'CONC', 252, 'AR-CONC', 0.004, 'PLAIN CONCRETE C20, 100 mm + MESH'),
      (0.200, 'SAND', 51, 'AR-SAND', 0.006, 'SUB-BASE 200 mm, 95 %'),
      (0.080, 'SOIL', 33, 'EARTH', 0.02, 'NATURAL GROUND, COMPACTED')]
layers_section(40.0, 0.0, 0.60, D1, 40.85); vdims(40.0, 0.0, D1, DS10)
D2 = [(0.080, 'INTERLOCK', 32, 'HERRING', 0.003, 'FF3 INTERLOCK 200x100, 80 mm'),
      (0.040, 'SAND', 51, 'AR-SAND', 0.003, 'BEDDING SAND 40 mm'),
      (0.150, 'MORT', 42, 'GRAVEL', 0.01, 'AGGREGATE BASE 150 mm, 98 %'),
      (0.200, 'SAND', 51, 'AR-SAND', 0.006, 'SUB-BASE 200 mm, 95 %'),
      (0.080, 'SOIL', 33, 'EARTH', 0.02, 'NATURAL GROUND, COMPACTED')]
kerb = rect(44.60, -0.30, 44.75, 0.0)
fill(m, kerb, 'CONC', 252, 'AR-CONC', 0.004); PL(m, kerb, 'TEXT', True, col=8)
layers_section(44.0, 0.0, 0.60, D2, 44.95)
T(m, 'KERB 150', (44.675, 0.04), TXT * 0.8, st='ARB')
vdims(44.0, 0.0, D2, DS10)
# D3 step ST-1 (1:20)
ox, oy = 50.0, 0.15
yard = rect(ox - 0.8, oy - 0.06, ox, oy); fill(m, yard, 'MARBLE', 254); PL(m, yard, 'TEXT', True, col=8)
conc = [(ox - 0.8, oy - 0.06), (ox, oy - 0.06), (ox, oy + 0.09), (ox + 0.30, oy + 0.09), (ox + 0.30, oy + 0.24),
        (ox + 1.1, oy + 0.24), (ox + 1.1, oy - 0.25), (ox - 0.8, oy - 0.25)]
fill(m, conc, 'CONC', 252, 'AR-CONC', 0.008); PL(m, conc, 'TEXT', True, col=8)
mar = [(ox - 0.02, oy), (ox - 0.02, oy + 0.15), (ox + 0.30, oy + 0.15), (ox + 0.30, oy + 0.30), (ox + 1.1, oy + 0.30),
       (ox + 1.1, oy + 0.27), (ox + 0.33, oy + 0.27), (ox + 0.33, oy + 0.12), (ox + 0.01, oy + 0.12), (ox + 0.01, oy)]
fill(m, mar, 'MARBLE', 250); PL(m, mar, 'STEP', True)
dim((ox - 0.02, oy), (ox - 0.02, oy + 0.15), (ox - 0.14, 0), DS20, 90)
dim((ox + 0.30, oy + 0.15), (ox + 0.30, oy + 0.30), (ox + 0.45, 0), DS20, 90)
dim((ox - 0.02, oy + 0.30), (ox + 0.30, oy + 0.30), (0, oy + 0.40), DS20)
T(m, '+0.15  YARD', (ox - 0.45, oy + 0.07), 0.045, st='ARB', col=3)
T(m, '+0.45  PORCH', (ox + 0.85, oy + 0.38), 0.045, st='ARB', col=3)
note(m, 'FF9 MARBLE 3 cm (TREAD)', (ox + 0.7, oy + 0.285), (ox + 0.45, oy + 0.55), 0.04)
note(m, 'FF9 MARBLE 2 cm (RISER)', (ox - 0.005, oy + 0.06), (ox - 0.78, oy + 0.45), 0.04)
note(m, 'CONCRETE STEP', (ox + 0.8, oy - 0.1), (ox + 0.45, oy - 0.40), 0.04)
note(m, 'FF8 YARD TILE', (ox - 0.5, oy - 0.03), (ox - 0.78, oy - 0.40), 0.04)
# D4 movement joint (1:5)
ox, oy = 60.0, 0.0
for a, b in [(-0.12, -0.005), (0.005, 0.12)]:
    r = rect(ox + a, oy - 0.010, ox + b, oy); fill(m, r, 'MARBLE', 254); PL(m, r, 'TEXT', True, col=8)
    r = rect(ox + a, oy - 0.060, ox + b, oy - 0.010); fill(m, r, 'MORT', 42, 'AR-SAND', 0.002); PL(m, r, 'TEXT', True, col=8)
r = rect(ox - 0.12, oy - 0.162, ox + 0.12, oy - 0.062); fill(m, r, 'CONC', 252, 'AR-CONC', 0.002); PL(m, r, 'TEXT', True, col=8)
fill(m, rect(ox - 0.005, oy - 0.008, ox + 0.005, oy), 'MJ', 1)
m.add_circle((ox, oy - 0.0135), 0.0055, dxfattribs={'layer': 'MJ', 'color': 3})
fill(m, rect(ox - 0.005, oy - 0.060, ox + 0.005, oy - 0.019), 'SAND', 51)
TS = 0.011
note(m, 'PU SEALANT 10 mm', (ox, oy - 0.004), (ox + 0.15, oy + 0.075), TS)
note(m, 'BACKER ROD 12 mm', (ox, oy - 0.0135), (ox + 0.15, oy + 0.045), TS)
note(m, 'FILLER BOARD', (ox, oy - 0.04), (ox + 0.15, oy - 0.04), TS)
note(m, 'TILE + BED', (ox + 0.09, oy - 0.03), (ox + 0.15, oy - 0.09), TS)
note(m, 'CONCRETE', (ox + 0.08, oy - 0.12), (ox + 0.15, oy - 0.135), TS)
dim((ox - 0.005, oy), (ox + 0.005, oy), (0, oy + 0.025), ds('S-5', 0.011, 0.008))
# D5 perimeter joint + skirting (1:5)
ox, oy = 70.0, 0.0
wall = rect(ox - 0.10, oy - 0.162, ox, oy + 0.26); fill(m, wall, 'HOUSE-FILL', 253); PL(m, wall, 'TEXT', True, col=8)
T(m, 'WALL', (ox - 0.05, oy + 0.10), 0.012, st='ARB', col=7, rot=90)
sk = rect(ox, oy + 0.012, ox + 0.010, oy + 0.20); fill(m, sk, 'MARBLE', 254); PL(m, sk, 'TEXT', True, col=8)
r = rect(ox + 0.010, oy - 0.010, ox + 0.16, oy); fill(m, r, 'MARBLE', 254); PL(m, r, 'TEXT', True, col=8)
r = rect(ox + 0.010, oy - 0.060, ox + 0.16, oy - 0.010); fill(m, r, 'MORT', 42, 'AR-SAND', 0.002); PL(m, r, 'TEXT', True, col=8)
r = rect(ox, oy - 0.162, ox + 0.16, oy - 0.062); fill(m, r, 'CONC', 252, 'AR-CONC', 0.002); PL(m, r, 'TEXT', True, col=8)
fill(m, rect(ox, oy - 0.060, ox + 0.010, oy + 0.010), 'MJ', 1)
note(m, 'EF04 SKIRTING 20 cm', (ox + 0.005, oy + 0.15), (ox + 0.19, oy + 0.18), TS)
note(m, '10 mm JOINT', (ox + 0.005, oy + 0.004), (ox + 0.19, oy + 0.06), TS)
note(m, 'FF8 TILE', (ox + 0.12, oy - 0.005), (ox + 0.19, oy - 0.03), TS)
note(m, 'MORTAR BED 50 mm', (ox + 0.12, oy - 0.035), (ox + 0.19, oy - 0.08), TS)

# ================================================================ PAPER
def sheet(name):
    L = d.layouts.new(name); L.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units='mm')
    PL(L, rect(10, 10, 410, 287), 'TEXT', True); L.add_line((360, 10), (360, 287), dxfattribs={'layer': 'TEXT'})
    return L
def vp(L, x0, y0, x1, y1, cx_, cy_, mm_per_m):
    v = L.add_viewport(center=((x0 + x1) / 2, (y0 + y1) / 2), size=(x1 - x0, y1 - y0), view_center_point=(cx_, cy_),
                       view_height=(y1 - y0) / mm_per_m); v.dxf.layer = 'VP'
def caption(L, x0, y, mark, a, b, sc, col=1):
    L.add_circle((x0 + 4, y), 4, dxfattribs={'layer': 'TEXT', 'color': col}); T(L, mark, (x0 + 4, y), 4.5, st='ARB', col=col)
    T(L, a, (x0 + 10, y + 1.5), 3.2, TA.MIDDLE_LEFT, 'ARB')
    if b: T(L, b, (x0 + 10, y - 3.6), 2.3, TA.MIDDLE_LEFT)
    T(L, sc, (x0 + 10, y - (7.8 if b else 3.6)), 2.1, TA.MIDDLE_LEFT, col=8)
def key(L, x, y, kind, c, a, b, pat=None):
    if kind == 'fill':
        h = L.add_hatch(color=c)
        if pat: h.set_pattern_fill(pat, scale=0.15, color=c)
        h.paths.add_polyline_path(rect(x, y - 3, x + 10, y + 3), is_closed=True); PL(L, rect(x, y - 3, x + 10, y + 3), 'TEXT', True, col=8)
    elif kind == 'dash':
        e = PL(L, [(x, y), (x + 10, y)], 'TEXT', w=0.7); e.dxf.color = c
    else:
        e = PL(L, [(x, y), (x + 10, y)], 'TEXT'); e.dxf.color = c; e.dxf.linetype = 'DASHED'
    T(L, a, (x + 13, y + 1.5), 2.4, TA.MIDDLE_LEFT, 'ARB'); T(L, b, (x + 13, y - 2.0), 2.0, TA.MIDDLE_LEFT)

# ---------- SHEET 1 : PLAN
L1 = sheet('EX-01 PLAN')
T(L1, 'EXTERNAL TILES PLAN', (142, 278), 6, TA.MIDDLE_LEFT, st='ARB')
T(L1, 'VILLA TYPE (A)', (142, 270.5), 3.5, TA.MIDDLE_LEFT)
vp(L1, 13, 13, 135, 284, 4.9, 11.6, 10)
caption(L1, 142, 40, 'A', 'EXTERNAL TILES PLAN', None, 'SCALE 1:100', 1)
T(L1, 'COLOURS', (142, 258), 3.0, TA.MIDDLE_LEFT, 'ARB')
keys = [('fill', 40, 'FF8  CERAMIC 45x45 GREY', 'yards + side passage, joint 3 mm', None),
        ('fill', 32, 'FF3  INTERLOCK 100 mm', 'parking - as tender drawing', 'HERRING'),
        ('fill', 250, 'FF9  BLACK MARQUINA', 'entrance steps ST-1..ST-4', None),
        ('dash', 1, 'MOVEMENT JOINT 10 mm', 'max. bay 3.6 x 3.6 m, see detail 4', None),
        ('thin', 1, 'PERIMETER JOINT 10 mm', 'against all walls, see detail 5', None),
        ('fill', 254, 'VILLA (INSIDE)', 'not part of this drawing', None)]
for i, (k, c, a, b, p) in enumerate(keys):
    key(L1, 142, 249 - i * 10.5, k, c, a, b, p)
# setting-out table
tx, ty = 142, 178
T(L1, 'TILE SETTING-OUT  (NO CUT SMALLER THAN HALF A TILE)', (tx, ty), 3.0, TA.MIDDLE_LEFT, 'ARB')
cols = [0, 34, 52, 80, 108, 136, 160]
hdr = ['ZONE', 'SIZE (m)', 'FULL TILES', 'CUT EACH SIDE', 'FULL TILES', 'CUT EACH SIDE']
sub = ['', 'W x L', 'ACROSS', 'ACROSS (cm)', 'ALONG', 'ALONG (cm)']
y = ty - 6
PL(L1, rect(tx, y - 9, tx + 160, y + 3), 'TEXT', True)
for c, a, b in zip(cols, hdr, sub):
    T(L1, a, (tx + c + 1.5, y), 2.0, TA.MIDDLE_LEFT, 'ARB'); T(L1, b, (tx + c + 1.5, y - 4.5), 1.8, TA.MIDDLE_LEFT, col=8)
y -= 9
def cut(c1, c2):
    if c1 == 0: return '-'
    return f'{c1*100:.1f}' if abs(c1 - c2) < 1e-6 else f'{c1*100:.1f} (one side)'
for name, w, l, ix, iy in setout_rows:
    PL(L1, rect(tx, y - 7, tx + 160, y), 'TEXT', True)
    vals = [name, f'{w:.2f} x {l:.2f}', str(ix[0]), cut(ix[1], ix[2]), str(iy[0]), cut(iy[1], iy[2])]
    for c, v in zip(cols, vals): T(L1, v, (tx + c + 1.5, y - 3.5), 2.0, TA.MIDDLE_LEFT)
    y -= 7
for c in cols[1:-1]: L1.add_line((tx + c, ty - 3), (tx + c, y), dxfattribs={'layer': 'TEXT'})
T(L1, 'Half tile = 22.5 cm. Start setting-out from the zone centre line; cuts go to the walls / under skirting.', (tx, y - 5), 2.0, TA.MIDDLE_LEFT, col=8)
# step schedule
sy = y - 16
T(L1, 'ENTRANCE STEPS', (tx, sy), 3.0, TA.MIDDLE_LEFT, 'ARB')
scols = [0, 18, 62, 86, 108, 132]
sh = ['MARK', 'LOCATION', 'FROM > TO', 'RISERS', 'TREAD', 'WIDTH']
yy = sy - 6
PL(L1, rect(tx, yy - 4, tx + 160, yy + 3), 'TEXT', True)
for c, a in zip(scols, sh): T(L1, a, (tx + c + 1.5, yy), 2.0, TA.MIDDLE_LEFT, 'ARB')
yy -= 4
STEP_ROWS = [('ST-1', 'Front entrance (front yard)', '+0.15 > +0.45', '2 x 15 cm', '30 cm', '2.45 m'),
             ('ST-2', 'Front yard > side passage', '+0.15 > +0.25', '1 x 10 cm', '30 cm', '1.78 m'),
             ('ST-3', 'Side entrance (passage)', '+0.28 > +0.45', '1 x 17 cm', '30 cm', '3.47 m'),
             ('ST-4', 'Back door (back yard)', '+0.35 > +0.45', '1 x 10 cm', 'landing 1.40', '1.42 m')]
for row in STEP_ROWS:
    PL(L1, rect(tx, yy - 6.5, tx + 160, yy), 'TEXT', True)
    for c, v in zip(scols, row): T(L1, v, (tx + c + 1.5, yy - 3.3), 2.0, TA.MIDDLE_LEFT, 'ARB' if c == 0 else 'AR')
    yy -= 6.5
for c in scols[1:]: L1.add_line((tx + c, sy - 3), (tx + c, yy), dxfattribs={'layer': 'TEXT'})
T(L1, 'All steps and landings: FF9 black Marquina 3 cm, risers 2 cm. Details: sheet EX-02.', (tx, yy - 5), 2.0, TA.MIDDLE_LEFT, col=8)
T(L1, 'All dimensions in metres unless noted.  Levels from walkway 0.00.', (tx, 22), 2.2, TA.MIDDLE_LEFT, col=8)
add_company_tb(d, L1, (362, 12, 408, 285), dict(
    project='VILLA JAEEDA - TYPE ( A )', dwg_no='R - SH - JA - ARCH - 005 - R03', title='EXTERNAL TILES PLAN', dwg_type='SHOP DRAWING', date='19- DEC , 2026',
    notes=['1. PARKING FF3 INTERLOCK AS TENDER.', '2. NO CUT < HALF TILE.', '3. MOVEMENT JOINTS MAX 3.6 m.',
           '4. LAYERS & STEPS: SHEET EX-02.']), LOGO_DIR)

# ---------- SHEET 2 : SECTIONS & DETAILS
L2 = sheet('EX-02 DETAILS')
T(L2, 'EXTERNAL TILES  -  SECTIONS AND DETAILS', (185, 278), 6, st='ARB')
vp(L2, 14, 170, 180, 268, 40.72, -0.17, 100)
caption(L2, 14, 162, '1', 'YARD / PASSAGE PAVING  -  ALL LAYERS', 'FF8 ceramic on grade', 'SCALE 1:10', 5)
vp(L2, 186, 170, 352, 268, 44.72, -0.17, 100)
caption(L2, 186, 162, '2', 'PARKING PAVING  -  ALL LAYERS', 'FF3 interlock (as tender)', 'SCALE 1:10', 5)
vp(L2, 14, 50, 150, 140, 50.15, 0.20, 50)
caption(L2, 14, 42, '3', 'STEP ST-1  (FRONT ENTRANCE)', 'Riser 15 cm, tread 30 cm', 'SCALE 1:20', 5)
vp(L2, 156, 50, 250, 140, 60.10, -0.03, 200)
caption(L2, 156, 42, '4', 'MOVEMENT JOINT', 'In tile joint line, every 3.6 m max', 'SCALE 1:5', 5)
vp(L2, 256, 50, 352, 140, 70.13, 0.04, 200)
caption(L2, 256, 42, '5', 'JOINT AT WALL + SKIRTING', 'All around the yards', 'SCALE 1:5', 5)
T(L2, 'Thickness of base layers to soil report / structural engineer approval.  Dimensions in mm unless noted.', (14, 20), 2.2, TA.MIDDLE_LEFT, col=8)
add_company_tb(d, L2, (362, 12, 408, 285), dict(
    project='VILLA JAEEDA - TYPE ( A )', dwg_no='R - SH - JA - ARCH - 005 - R03', title='EXTERNAL TILES - DETAILS', dwg_type='SHOP DRAWING', date='19- DEC , 2026',
    notes=['1. JOINT WIDTH: TILES 3 mm,', '    MOVEMENT JOINTS 10 mm.', '2. SEALANT: PU, GREY.', '3. SHEET 2 OF 2.']), LOGO_DIR)
d.saveas(OUT)
print('saved'); [print(r[0], round(r[1], 3), round(r[2], 3), r[3], r[4]) for r in setout_rows]; print('MJ', len(MJ))
