from ezdxf.enums import TextEntityAlignment
import math, ezdxf
from ezdxf import bbox
from ezdxf.math import Vec3, Matrix44

SRC_FF = 'FF.dxf'; SRC_GF = 'GF.dxf'; OUT = 'FF_R08.dxf'
d = ezdxf.readfile(SRC_FF); msp = d.modelspace()
gf = ezdxf.readfile(SRC_GF); gmsp = gf.modelspace()
E = d.entitydb
log = []

# ---------------------------------------------------------------- helpers
if 'JA-DETAIL' not in d.styles: d.styles.add('JA-DETAIL', font='arial.ttf')
DIM_OVR = dict(dimscale=1.0, dimtxt=0.1, dimasz=0.075, dimexe=0.075, dimexo=0.038,
               dimgap=0.05, dimdle=0.075, dimblk='OBLIQUE', dimtad=1, dimdec=2,
               dimlunit=2, dimtxsty='Century Gothic_B_2', dimclrd=252, dimclre=252, dimzin=0)

def layer(name, color=7, lt='Continuous'):
    if name not in d.layers:
        d.layers.add(name, color=color, linetype=lt)
    return name

def mvline(h, start=None, end=None):
    e = E[h]
    if start: e.dxf.start = Vec3(*start, 0)
    if end: e.dxf.end = Vec3(*end, 0)
    log.append(f'LINE {h} -> {fmt(e.dxf.start)} {fmt(e.dxf.end)}')

def setpl(h, idx, x=None, y=None):
    e = E[h]; pts = list(e.get_points('xyseb'))
    p = list(pts[idx])
    if x is not None: p[0] = x
    if y is not None: p[1] = y
    pts[idx] = tuple(p); e.set_points(pts, 'xyseb')
    log.append(f'PL {h}[{idx}] -> {p[0]:.4f},{p[1]:.4f}')

def fmt(v): return f'({v.x:.4f},{v.y:.4f})'

def redim(h, **pts):
    e = E[h]
    for k, v in pts.items():
        old = e.dxf.get(k)
        e.dxf.set(k, Vec3(v[0] if v[0] is not None else old.x, v[1] if v[1] is not None else old.y, 0))
    ov = e.override()
    for k, v in DIM_OVR.items(): ov[k] = v
    ov.render()
    log.append(f'DIM {h} = {e.get_measurement():.3f}')

def lin_dim(p1, p2, base, angle=0, lay='G-ANNO-DIMS', lfac=1.0, text='<>', dec=2):
    ov = dict(DIM_OVR); ov['dimlfac'] = lfac; ov['dimdec'] = dec; ov['dimrnd'] = 0.0005
    dim = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, text=text,
                             dimstyle='ADC_Diagonal_-_2mm_Arial_Outer_Dim', override=ov,
                             dxfattribs={'layer': lay})
    dim.render()
    return dim.dimension

def text(s, x, y, h=0.1, lay='G-ANNO-TEXT', style='JA-DETAIL', attach=7, rot=0, width=None):
    m = msp.add_mtext(s, dxfattribs={'layer': lay, 'style': style, 'char_height': h,
                                     'attachment_point': attach, 'rotation': rot})
    m.set_location((x, y))
    if width: m.dxf.width = width
    return m

def leader(pts, s, h=0.09, lay='G-ANNO-TEXT', side='R'):
    msp.add_lwpolyline(pts[1:], dxfattribs={'layer': lay})
    # arrow head (filled solid) at pts[0] pointing from pts[1]
    a, b = Vec3(*pts[0]), Vec3(*pts[1])
    v = (a - b).normalize(); n = v.orthogonal()
    L, W = 0.08, 0.025
    msp.add_solid([a, a - v * L + n * W, a - v * L - n * W], dxfattribs={'layer': lay})
    msp.add_line(b, a - v * L, dxfattribs={'layer': lay})
    x, y = pts[-1]
    if side == 'R': return text(s, x + 0.04, y + 0.0, h, lay, attach=4)
    return text(s, x - 0.04, y, h, lay, attach=6)

def cloud(x0, y0, x1, y1, lay='G-ANNO-REVS', arc=0.10):
    layer(lay, 6)
    pts = []
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for (ax, ay), (bx, by) in zip(corners, corners[1:] + corners[:1]):
        L = math.hypot(bx - ax, by - ay); n = max(1, round(L / arc))
        for i in range(n):
            t = i / n
            pts.append((ax + (bx - ax) * t, ay + (by - ay) * t, 0, 0, -0.6))
    msp.add_lwpolyline(pts, format='xyseb', close=True, dxfattribs={'layer': lay, 'const_width': 0.006})

def rev_tag(x, y, rev='8', lay='G-ANNO-REVS', s=0.16):
    layer(lay, 6)
    h = s * math.sqrt(3) / 2
    msp.add_lwpolyline([(x - s / 2, y - h / 3), (x + s / 2, y - h / 3), (x, y + 2 * h / 3)], close=True,
                       dxfattribs={'layer': lay})
    text(rev, x, y - 0.005, 0.07, lay, attach=5)

def bubble(x, y, tag, ref, r=0.17, lay='G-ANNO-SYMB'):
    msp.add_circle((x, y), r, dxfattribs={'layer': lay})
    msp.add_line((x - r, y), (x + r, y), dxfattribs={'layer': lay})
    text(tag, x, y + r * 0.45, 0.075, lay, attach=5)
    text(ref, x, y - r * 0.45, 0.05, lay, attach=5)

layer('G-ANNO-REVS', 6); layer('A-CLNG-SHDW', 8); layer('A-DETL-NEW', 7)

# ======================================================== 1. CURTAIN BOXES 0.20 -> 0.25 (PLAN)
# a) Bedroom 03 east window  (wall face x=36.237)
NX = 36.237 - 0.25
mvline('46FBD', start=(NX, -88.318), end=(NX, -89.798))
mvline('46FBE', start=(NX, -89.798))
mvline('B57E0', end=(NX, -88.318))
redim('3F5DE', defpoint2=(NX, None)); redim('424DD', defpoint2=(NX, None))
cloud(35.80, -90.00, 36.42, -88.12); rev_tag(35.70, -88.05)

# b) Bedroom 02 north window (wall face y=-90.118)
NY = -90.118 - 0.25
setpl('B4DB0', 1, y=NY); setpl('B4DB0', 2, y=NY); setpl('B5E07', 2, y=NY)
redim('3F7DA', defpoint2=(None, NY))
cloud(37.45, -90.55, 39.00, -89.95); rev_tag(39.10, -89.90)

# c) Bedroom 01 south window (wall face y=-103.639)
NY = -103.639 + 0.25
setpl('47011', 0, y=NY); setpl('47011', 1, y=NY)
mvline('30696', end=(40.037, NY))
redim('34FDC', defpoint2=(None, NY))
cloud(37.55, -103.82, 40.20, -103.20); rev_tag(40.30, -103.15)

# d) Master bedroom (sliding door, south face y=-105.068 ; east return face x=36.337)
NX = 36.337 - 0.25; NY = -105.068 + 0.25
mvline('46FB3', start=(NX, -103.868), end=(NX, NY))
setpl('45E11', 0, x=NX)
mvline('46FB4', start=(NX, NY), end=(34.237, NY))
mvline('46FB5', start=(34.237, NY))
redim('3F9C4', defpoint2=(NX, None))
redim('47066', defpoint2=(None, NY))
cloud(34.05, -105.25, 36.50, -103.70); rev_tag(33.95, -103.65)

# e) Lobby east glazing (glass face x=37.684)
NX = 37.684 - 0.25
mvline('306DA', start=(NX, -94.298), end=(NX, -98.293))
mvline('306D9', end=(NX, -94.298)); mvline('306DB', start=(NX, -98.293))
redim('423F2', defpoint3=(NX, None)); redim('42795', defpoint2=(NX, None))
redim('320C4', defpoint3=(NX, None), defpoint=(NX, None)); redim('45E72', defpoint3=(NX, None), defpoint=(NX, None))
cloud(37.25, -98.45, 37.85, -94.15); rev_tag(37.95, -94.10)

# ======================================================== 2. SEC-E2 : curtain box + groove
DX = 1.309  # plan x -> section x
WALL = 38.9917
mvline('30869', start=(WALL - 0.25, -108.8399), end=(WALL - 0.25, -108.6819))
mvline('30868', start=(WALL - 0.25 + 0.012, -108.8519), end=(WALL - 0.25 + 0.012, -108.6819))
# groove opening for linear light (LENO trimless, per MEP) = plan 36.9975..37.0835
g0, g1 = 36.9975 + DX, 37.0835 + DX
E['30855'].dxf.end = Vec3(g0, -108.8399, 0)
E['30853'].dxf.end = Vec3(g0, -108.8519, 0)
L = 'A-WALL-CUT 1'
msp.add_line((g1, -108.8399), (WALL - 0.25, -108.8399), dxfattribs={'layer': L})
msp.add_line((g1, -108.8519), (WALL - 0.25 + 0.012, -108.8519), dxfattribs={'layer': L})
redim('45ADD', defpoint2=(WALL - 0.25, None)); redim('460D1', defpoint2=(WALL - 0.25, None))
# groove returns + plaster-in profile body + trimmer channels
for x in (g0, g1):
    msp.add_line((x, -108.8519), (x, -108.8399), dxfattribs={'layer': L})
body0, body1 = g0 - 0.012, g1 + 0.012
msp.add_lwpolyline([(body0, -108.8399), (body0, -108.7699), (body1, -108.7699), (body1, -108.8399)], dxfattribs={'layer': 'E-LITE-EQPM'})
msp.add_line((g0 + 0.010, -108.8419), (g1 - 0.010, -108.8419), dxfattribs={'layer': 'E-LITE-EQPM'})
for x in (g0 - 0.07, g1 + 0.07):   # extra furring channel each side of groove
    msp.add_lwpolyline([(x - 0.014, -108.8399), (x - 0.014, -108.8149), (x + 0.014, -108.8149), (x + 0.014, -108.8399)], dxfattribs={'layer': L})
# extra hanger: nearest hangers must be <= 0.30 c/c around the groove (existing at 37.91 & 38.51)
gc = (g0 + g1) / 2
hang = E['34CC6'].copy(); msp.add_entity(hang); hang.translate(38.51 - 0.30 - 37.91, 0, 0)
lin_dim((38.21, -108.70), (38.51, -108.70), (gc, -107.98))
lin_dim((g0, -108.8519), (g1, -108.8519), (gc, -109.05))
leader([(gc, -108.86), (39.30, -107.62), (39.45, -107.62)],
       'LINEAR LIGHT GROOVE (PER ELE R01)\\PHANGERS MAX 0.30 - SEE D-01', 0.08)
bubble(39.75, -109.30, 'D-01', '1:20')
cloud(37.70, -109.15, 39.98, -107.85); rev_tag(39.15, -108.00)

# 3. (removed per consultant meeting 14-12-2026: no shadow gap in toilets)

# ======================================================== 4. CH1 reference
leader([(34.62, -103.10), (35.02, -102.86), (35.10, -102.86)], 'SEE D-03', 0.09)
cloud(34.04, -103.57, 35.00, -102.89)

# ======================================================== 5. SCHEDULE / TITLE BLOCK
E['3053D'].text = 'GYPSUM BOARD 0.0125'
E['3053F'].text = 'MOISTURE RESISTANT GYPSUM BOARD 0.0125'
for _h in ('3513D', '35143'):
    E[_h].text = 'ACCESS PANEL 0.60x0.60'; E[_h].dxf.char_height = 0.07; E[_h].dxf.width = 1.2
E['3513D'].dxf.insert = (37.42, -99.41); E['35143'].dxf.insert = (35.305, -94.46)
cloud(45.95, -93.75, 47.75, -93.25); rev_tag(47.85, -93.20)
E['3051C'].text = E['3051C'].text.replace('R07', 'R08')
E['B2940'].text = '14  DEC, 2026'
text('SHEET 01 OF 02', 47.75, -111.33, 0.06, 'G-ANNO-TTLB', 'Century Gothic_2', attach=6)

# ======================== TYPICAL DETAILS ON SHEET 01 (title-column free panel) - drawn x3.5 = 1:20 on A3 @ 1:70
S = 3.5
A = 'A-DETL-NEW'; layer(A, 7)
DET_OVR = dict(DIM_OVR); DET_OVR.update(dimtxt=0.09, dimasz=0.06, dimexe=0.05, dimexo=0.03, dimgap=0.03,
                                       dimdle=0.05, dimtxsty='JA-DETAIL', dimrnd=0.0005)
def ddim(p1, p2, base, angle=0, dec=2, txt='<>'):
    ov = dict(DET_OVR); ov['dimlfac'] = 1 / S; ov['dimdec'] = dec
    dm = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, text=txt,
                            dimstyle='ADC_Diagonal_-_2mm_Arial_Outer_Dim', override=ov,
                            dxfattribs={'layer': 'G-ANNO-DIMS'})
    dm.render()
def P(x, y): return (ox + x * S, oy + y * S)
def pl(pts, closed=False, lay=A): msp.add_lwpolyline([P(x, y) for x, y in pts], close=closed, dxfattribs={'layer': lay})
def hatch(pts, pat='ANSI31', sc=0.35):
    h = msp.add_hatch(dxfattribs={'layer': 'S-COL HATCH'}); h.set_pattern_fill(pat, scale=sc)
    h.paths.add_polyline_path([P(x, y) for x, y in pts], is_closed=True)
def hanger(x, top, bot):
    pl([(x, top), (x, bot)])
def chan(x, y0):
    pl([(x - 0.014, y0), (x - 0.014, y0 + 0.027), (x + 0.014, y0 + 0.027), (x + 0.014, y0)], True)
LX = 45.98                                    # label column
def lab(x, y, ly, s):
    a = P(x, y)
    msp.add_circle(a, 0.012, dxfattribs={'layer': 'G-ANNO-TEXT'})
    msp.add_lwpolyline([a, (LX - 0.06, ly), (LX - 0.02, ly)], dxfattribs={'layer': 'G-ANNO-TEXT'})
    text(s, LX, ly, 0.09, 'G-ANNO-TEXT', 'JA-DETAIL', attach=4)
def dtitle(code, s, y):
    text(f'{code}  {s}', 43.98, y, 0.115, 'G-ANNO-SYMB', 'JA-DETAIL', attach=1)
    msp.add_line((43.98, y - 0.15), (46.80, y - 0.15), dxfattribs={'layer': 'G-ANNO-SYMB'})
sb, st, t = 0.17, 0.30, 0.0125              # slab bottom / top (above R.C.L.), board

text('TYPICAL DETAILS - SCALE 1:20 (METERS)', 43.98, -94.40, 0.10, 'G-ANNO-SYMB', 'JA-DETAIL', attach=1)
for yy in (-96.86, -99.22):
    msp.add_line((43.92, yy), (47.88, yy), dxfattribs={'layer': 'G-ANNO-SYMB'})

# ---------- D-01 : LED STRIP INSTALLATION (worker steps 1-7, top to bottom = order of work)
ox, oy = 45.05, -96.10
g, X = 0.045, 0.22
pl([(-X, st), (X, st), (X, sb), (-X, sb)], True); hatch([(-X, st), (X, st), (X, sb), (-X, sb)])
pl([(-X, 0.0), (-g, 0.0), (-g, t), (-X, t)]); pl([(g, 0.0), (X, 0.0), (X, t), (g, t)])        # boards
pl([(-g - 0.03, t), (-g, t), (-g, 0.075), (g, 0.075), (g, t), (g + 0.03, t)])                   # alu profile
pl([(-0.03, 0.062), (0.03, 0.062), (0.03, 0.072), (-0.03, 0.072)], True)                        # LED strip
pl([(-g + 0.004, 0.0), (g - 0.004, 0.0), (g - 0.004, 0.006), (-g + 0.004, 0.006)], True)        # diffuser
pl([(-g - 0.06, -0.003), (-g, -0.003)]); pl([(g, -0.003), (g + 0.06, -0.003)])                  # tape + plaster
for x in (-g - 0.045, g + 0.045): chan(x, t)
pl([(-X, t + 0.027), (-g - 0.059, t + 0.027)]); pl([(g + 0.059, t + 0.027), (X, t + 0.027)])
pl([(-X, 0.10), (X, 0.10)])
for x in (-0.15, 0.15): hanger(x, sb, 0.10)
ddim(P(-g, 0.0), P(g, 0.0), P(0, -0.05))
ddim(P(-g, 0.0), P(-g, 0.075), P(-0.25, 0), angle=90, dec=3)
lab(0.15, 0.13, -95.00, '1. M6 HANGER - MAX 0.30')
lab(0.19, 0.10, -95.17, '2. MAIN + FURRING CHANNEL')
lab(g, 0.05, -95.34, '3. ALU. LED PROFILE')
lab(0.19, 0.006, -95.51, '4. GYPSUM BOARD 0.0125')
lab(g + 0.04, -0.003, -95.68, '5. TAPE + PLASTER JOINT')
lab(0.0, 0.067, -95.85, '6. STICK LED STRIP INSIDE')
lab(-0.02, 0.003, -96.02, '7. CLIP DIFFUSER COVER')
text('8. DRIVER: SEE ELE R01', LX, -96.19, 0.09, 'G-ANNO-TEXT', 'JA-DETAIL', attach=4)
dtitle('D-01', 'LED STRIP INSTALLATION (SEC-E2)', -96.42)

# ---------- D-02 : SHADOW GAP 0.02 (rooms only - removed from toilets 14-12-2026)
ox, oy = 44.55, -98.45
X = 0.36
pl([(-0.12, st), (X, st), (X, sb), (0.0, sb), (0.0, -0.08)]); pl([(-0.12, st), (-0.12, -0.08)])
hatch([(-0.12, st), (X, st), (X, sb), (-0.12, sb)])
hatch([(-0.12, sb), (0.0, sb), (0.0, -0.08), (-0.12, -0.08)], pat='AR-CONC', sc=0.012)
pl([(0.0, 0.045), (0.0, 0.0), (0.02, 0.0)])
pl([(0.02, 0.0), (X, 0.0), (X, t), (0.02, t)], True)
pl([(0.0, t + 0.04), (0.03, t + 0.04), (0.03, t)])
pl([(0.03, t + 0.027), (X, t + 0.027)]); pl([(0.03, 0.10), (X, 0.10)])
hanger(0.25, sb, 0.10)
ddim(P(0.0, 0.0), P(0.02, 0.0), P(0, -0.075))
ddim(P(0.0, 0.135), P(0.25, 0.135), P(0, 0.135))
lab(0.30, 0.25, -97.52, 'RC SLAB')
lab(0.25, 0.12, -97.69, 'M6 HANGER (MAX 0.30)')
lab(0.015, t + 0.035, -97.86, 'GALV. WALL CHANNEL')
lab(0.0, 0.02, -98.03, 'SHADOW BEAD - GAP 0.02')
lab(0.33, 0.006, -98.20, 'GYPSUM BOARD 0.0125')
lab(-0.06, -0.02, -98.47, 'WALL + PLASTER')
dtitle('D-02', 'SHADOW GAP 0.02 - NO TOILETS', -98.78)

# ---------- D-03 : CH1 CHANDELIER SUPPORT (master bedroom)
ox, oy = 45.05, -100.65
X = 0.22
pl([(-X, st), (X, st), (X, sb), (-X, sb)], True); hatch([(-X, st), (X, st), (X, sb), (-X, sb)])
pl([(-X, 0.0), (-0.06, 0.0), (-0.06, t), (-X, t)]); pl([(0.06, 0.0), (X, 0.0), (X, t), (0.06, t)])
for x in (-0.20, 0.20): hanger(x, sb, t + 0.027); chan(x, t)
for x in (-0.10, 0.10): chan(x, t)
pl([(-0.015, sb), (-0.015, sb + 0.05), (0.015, sb + 0.05), (0.015, sb)])
pl([(0.0, sb), (0.0, -0.06)])
pl([(-0.07, 0.0), (0.07, 0.0), (0.05, -0.03), (-0.05, -0.03)], True)
pl([(-0.15, -0.06), (0.15, -0.06), (0.10, -0.15), (-0.10, -0.15)], True)
ddim(P(0.0, 0.0), P(0.20, 0.0), P(0, -0.20))
ddim(P(-0.20, sb), P(0.0, sb), P(0, st + 0.04))
lab(0.0, sb + 0.03, -99.60, 'M10 ANCHOR TO SLAB')
lab(0.0, 0.08, -99.77, 'ROD - LOAD NOT ON GYPSUM')
lab(0.20, 0.10, -99.94, 'M6 HANGER')
lab(0.10, t + 0.014, -100.11, 'TRIMMER CHANNEL')
lab(0.21, 0.006, -100.28, 'GYPSUM BOARD 0.0125')
lab(0.13, -0.10, -101.00, 'CH1 - AS ELE R01')
dtitle('D-03', 'CH1 CHANDELIER SUPPORT', -101.50)


# ---------- COORDINATION WITH APPROVED ELECTRICAL R-SH-JA-ELE-0001-R01 (lighting FF)
SPOT_MOVES = {'31B84': (35.608, -97.167), '31B93': (35.608, -95.397), '31D28': (35.608, -93.627),
              '31D37': (35.608, -98.936), '31D19': (33.313, -96.137)}
dims = [x for x in msp.query('DIMENSION') if 27.9 < x.dxf.defpoint.x < 47.9 and -113.9 < x.dxf.defpoint.y < -85.8]
for h, (nx, ny) in SPOT_MOVES.items():
    sp = E[h]; ox, oy = sp.dxf.insert.x, sp.dxf.insert.y
    sp.dxf.insert = Vec3(nx, ny, 0); log.append(f'SPOT {h} ({ox:.3f},{oy:.3f}) -> ({nx:.3f},{ny:.3f})')
    for twin in msp.query('INSERT[layer=="E-LITE-EQPM"]'):
        if twin.dxf.name.startswith('ADC_Spot'):
            bb = ezdxf.bbox.extents([twin], fast=True); cc = bb.center
            if abs(cc.x - ox) < 0.01 and abs(cc.y - oy) < 0.01:
                twin.translate(nx - ox, ny - oy, 0)  # OCS-safe
                log.append(f'  twin {twin.dxf.handle} moved')
    for dm in dims:
        ang = round(dm.dxf.get('angle', 0)) % 180
        upd = {}
        for a in ('defpoint2', 'defpoint3'):
            q = dm.dxf.get(a)
            if ang == 0 and abs(q.x - ox) < 0.005 and abs(q.y - oy) < 0.3: upd[a] = (nx, None)
            if ang == 90 and abs(q.y - oy) < 0.005 and abs(q.x - ox) < 0.3: upd[a] = (None, ny)
        if upd:
            tm = dm.dxf.get('text_midpoint')
            for a, (vx, vy) in upd.items():
                q = dm.dxf.get(a); dm.dxf.set(a, Vec3(vx if vx is not None else q.x, vy if vy is not None else q.y, 0))
            ov = dm.override()
            for k, v in DIM_OVR.items(): ov[k] = v
            if tm is not None and dm.dxf.handle != '45F4E': ov.user_location_override(tm)
            ov.render(); log.append(f'DIM {dm.dxf.handle} = {dm.get_measurement():.3f} (text kept)')
    cloud(nx - 0.16, ny - 0.16, nx + 0.16, ny + 0.16)
# track light heads: slide along the rail to ELE R01 positions (rail line unchanged)
for h, dy in (('312E8', -0.123), ('45444', +0.089)):
    t = E[h]; t.dxf.insert = Vec3(t.dxf.insert.x, t.dxf.insert.y + dy, 0)
    log.append(f'TRACK {h} dy {dy:+.3f}')
cloud(36.90, -97.22, 37.18, -95.38)
rev_tag(35.95, -93.40); rev_tag(33.10, -95.85); rev_tag(37.30, -95.30)

# ======================== DECLUTTER (consultant meeting 14-12-2026: plan too busy, dims hard to read)
def kill(h):
    if h in E and E[h].is_alive:
        msp.delete_entity(E[h]); log.append(f'DEL {h}')
# a) plan: 0.02 shadow dims + 13 "SHADOW ANGLE" labels/leaders -> one general note (see note 5 + D-02)
for e in list(msp.query('DIMENSION')):
    p = e.dxf.defpoint
    if 28.3 < p.x < 43.9 and -105.9 < p.y < -86.2:
        try: m = e.get_measurement()
        except Exception: continue
        if isinstance(m, float) and 0.012 < m < 0.03: kill(e.dxf.handle)
for h in ('B509A', 'B50E7', 'B5279', 'B5622', 'B5625', 'B564D', 'B5756', 'B575A', 'B575E', 'B5786', 'B57AE', 'B57D6',
          'B5099', 'B50E6', 'B5278', 'B5621', 'B5624', 'B564C', 'B5755', 'B5759', 'B575D', 'B5785', 'B57AD', 'B57D5'):
    kill(h)
# b) plan: duplicated / unreadable dims
for h in ('B2786', 'B27CE', '43995', '439B6', '320D0', '426A8', '453FF', 'B05C5', '3F742'):
    kill(h)
# c) sections: keep only what the fixer needs (ceiling height, plenum, drop, curtain box, groove)
for h in ('3DD29', '3DD2A', '3DD2B', '3DDF4', '3DDF5', '3DE20', '3DE21', '3DE4C', '3DE4D', '3DE8A',
          '3DEB6', '3DEB7', '3DEB8', '3DEB9', '3DEBA', 'B5035', '45B92', '45C16', '426D7', '426FE',
          '30832', '30858', '308A3', '308CE', '45BB9', '45CF0', '45CF1', '45D1C', '45D3D', '45D55', '45D58',
          'B5013', '45ADD', 'B657A', '42779', 'B5E7D'):
    kill(h)
for x0 in (28.75, 33.65, 40.15):
    text('M6 HANGERS @ 0.60 c/c (MAX) - SEE D-01', x0, -108.10, 0.09, 'G-ANNO-TEXT', 'JA-DETAIL', attach=7)
E['B56F9'].text = 'SHADOW\\PGAP'
E['B659B'].text = 'LED GROOVE - SEE D-01'
# d) plan dims: bigger text (0.10 -> 0.13) without regenerating geometry (keeps original fixed ext. lines)
for e in list(msp.query('DIMENSION')):
    p = e.dxf.defpoint
    if not (28.3 < p.x < 43.9 and -105.9 < p.y < -86.2): continue
    blk = d.blocks.get(e.dxf.geometry)
    if blk is None: continue
    ov = e.override()
    st = d.dimstyles.get(e.dxf.dimstyle)
    dsc = ov.get('dimscale', st.dxf.get('dimscale', 1.0) if st else 1.0) or 1.0
    for t in blk:
        if t.dxftype() == 'MTEXT' and t.dxf.char_height < 0.125:
            f = 0.13 / t.dxf.char_height; t.dxf.char_height = 0.13
            if t.dxf.hasattr('width'): t.dxf.width *= f
            ov['dimtxt'] = 0.13 / dsc
    ov.commit()

# e) a few local collisions after the bigger text: move text only
def movetxt(h, dx, dy):
    e = E[h]; blk = d.blocks.get(e.dxf.geometry)
    for t in blk:
        if t.dxftype() == 'MTEXT':
            q = t.dxf.insert; t.dxf.insert = Vec3(q.x + dx, q.y + dy, 0)
            e.dxf.text_midpoint = Vec3(q.x + dx, q.y + dy, 0)
    e.dxf.dimtype = e.dxf.dimtype | 128
movetxt('320B9', 0.0, 0.14)     # toilet 01: 0.30 lifted off 0.50
movetxt('B28C8', 0.0, -0.18)     # toilet 01: 2.30 under its line, clear of 0.85 & 0.60
movetxt('471B7', -0.35, 0.0)    # bedroom 01: 2.28 clear of 0.55
movetxt('B285E', 0.81, 0.0)     # dressing: 2.56 clear of R.C.L.
kill('46291')                   # 0.20 hidden inside wall - not a ceiling dim

# f) hatches that kept an associative link to a deleted entity -> plain hatch
for hx in msp.query('HATCH'):
    for path in hx.paths:
        sbo = getattr(path, 'source_boundary_objects', None)
        if sbo and any((x not in E or not E[x].is_alive) for x in sbo):
            path.source_boundary_objects = []; hx.dxf.associative = 0

# ---------- GENERAL NOTES (free corner below plan, right of grid 04)
notes = ('GENERAL NOTES:\\P'
         '1. DIMENSIONS IN METERS, LEVELS FROM F.F.L.\\P'
         '2. BOARD 0.0125, MR IN TOILETS, GALV. SYSTEM\\P'
         '3. HANGERS 0.60 c/c, MAX 0.30 FROM GROOVE\\P'
         '4. CURTAIN BOX 0.25 FROM WINDOW (TYP.)\\P'
         '5. SHADOW GAP 0.02 ROOMS ONLY - NO TOILETS\\P'
         '6. LIGHTS & ACCESS PANELS AS ELE R01\\P'
         '7. FINAL APPROVAL AFTER MOCK-UP')
text(notes, 40.55, -104.25, 0.08, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1, width=3.1)
text('REV 08 - 14 DEC 2026: CURTAIN BOX 0.25, SEC-E2 GROOVE, SHADOW GAP (NOT TOILETS), CH1 DETAIL, BOARD 0.0125, LIGHTS PER ELE R01',
     43.92, -102.95, 0.07, 'G-ANNO-TTLB', 'Century Gothic_2', attach=7, width=3.9)

# ======================== PAPER SPACE: SH-01 whole sheet A3 1:70 ; SH-02 details only A3 1:35 (details read 1:10)
FY = (-113.94 + -85.79) / 2
layer('G-ANNO-VPRT', 8); d.layers.get('G-ANNO-VPRT').dxf.plot = 0
LAYS = (('SH-01 FF CEILING PLAN', (27.93 + 47.95) / 2, FY, 70.0, (148.5, 210.0), (297.0, 420.0)),
        ('SH-02 TYPICAL DETAILS', 45.90, -98.175, 35.0, (148.5, 211.0), (112.0, 206.0)))
for lname, cx, cy, sc, vc, vs in LAYS:
    if lname in d.layouts: d.layouts.delete(lname)
    L = d.layouts.new(lname)
    L.page_setup(size=(297, 420), margins=(0, 0, 0, 0), units='mm', offset=(0, 0), rotation=0, scale=1,
                 name='ISO_full_bleed_A3_(297.00_x_420.00_MM)', device='DWG To PDF.pc3')
    L.dxf_layout.dxf.current_style_sheet = 'monochrome.ctb'
    L.reset_main_viewport(center=(148.5, 210.0), size=(297.0, 420.0))
    mv = L.main_viewport()
    mv.dxf.view_center_point = (148.5, 210.0); mv.dxf.view_height = 420.0; mv.dxf.layer = 'G-ANNO-VPRT'
    vp = L.add_viewport(center=vc, size=vs, view_center_point=(cx, cy), view_height=vs[1] / 1000 * sc,
                        dxfattribs={'layer': 'G-ANNO-VPRT'})
    vp.dxf.status = 2
    vp.dxf.flags = 32768 | 16384                 # always enabled + display locked
    log.append(f'layout {lname}: A3 1:{sc:g}')
    if lname.startswith('SH-02'):
        a = {'layer': 'G-ANNO-TTLB'}
        L.add_lwpolyline([(10, 10), (287, 10), (287, 410), (10, 410)], close=True, dxfattribs=a)
        L.add_line((10, 388), (287, 388), dxfattribs=a); L.add_line((10, 34), (287, 34), dxfattribs=a)
        L.add_text('TYPICAL DETAILS  -  SCALE 1:10 @ A3  -  ALL DIMENSIONS IN METERS', height=5.0,
                   dxfattribs={**a, 'style': 'JA-DETAIL'}).set_placement((148.5, 399), align=TextEntityAlignment.MIDDLE_CENTER)
        L.add_text('VILLA JAEEDA - TYPE (A)  -  FIRST FLOOR CEILING  -  R-SH-JA-ARCH-0007-R08  -  SHEET 02 OF 02', height=3.5,
                   dxfattribs={**a, 'style': 'JA-DETAIL'}).set_placement((148.5, 25), align=TextEntityAlignment.MIDDLE_CENTER)
        L.add_text('D-01 / D-02 / D-03 ENLARGED FROM SHEET 01 (1:20)', height=3.0,
                   dxfattribs={**a, 'style': 'JA-DETAIL'}).set_placement((148.5, 17), align=TextEntityAlignment.MIDDLE_CENTER)

for _old in ('plan ceiling', 'SH-02 SECTIONS & DETAILS'):
    if _old in d.layouts: d.layouts.delete(_old)
layer('G-ANNO-LOGO-OLE', 7)
for _o in msp.query('OLE2FRAME'): _o.dxf.layer = 'G-ANNO-LOGO-OLE'
for _m in msp.query('MTEXT'):
    if 'ARCH - 0007 - R08' in _m.text: _m.dxf.char_height = 0.17
d.saveas(OUT)
open('rev08_log.txt', 'w').write('\n'.join(log))
print('\n'.join(log[-15:])); print('saved', OUT)
