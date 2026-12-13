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
       'LINEAR LIGHT GROOVE (PER MEP LIGHTING)\\PHANGERS MAX 0.30 - SEE D-001', 0.08)
bubble(39.75, -109.30, 'D-001', 'DWG 2/2')
cloud(37.70, -109.15, 39.98, -107.85); rev_tag(39.15, -108.00)

# ======================================================== 3. SHADOW GAP 20mm IN TOILETS
SG = 0.02
toilets = {
    'TOILET 02': [(32.637, -94.148), (34.987, -94.148), (34.987, -92.298), (32.637, -92.298)],
    'M. TOILET': [(32.437, -99.718), (34.937, -99.718), (34.937, -97.993), (33.337, -97.993), (33.337, -98.263), (32.437, -98.263)],
    'TOILET 01': [(37.737, -99.693), (40.037, -99.693), (40.037, -97.993), (37.737, -97.993)],
}
from ezdxf.math import offset_vertices_2d
for name, poly in toilets.items():
    inner = list(offset_vertices_2d(poly, offset=SG, closed=True))
    msp.add_lwpolyline(inner, close=True, dxfattribs={'layer': 'A-CLNG-SHDW'})
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    cloud(min(xs) - 0.32, min(ys) - 0.32, max(xs) + 0.32, max(ys) + 0.32)
# leaders
leader([(32.657, -93.60), (32.20, -93.85), (31.20, -93.85)], 'SHADOW GAP 20mm (TYP.)\\PSEE DET-A, DWG 2/2', 0.09, side='L')
leader([(32.457, -99.20), (32.10, -99.45), (31.10, -99.45)], 'SHADOW GAP 20mm (TYP.)\\PSEE DET-A, DWG 2/2', 0.09, side='L')
leader([(40.017, -98.60), (40.55, -98.35), (41.05, -98.35)], 'SHADOW GAP 20mm\\P(TYP.) SEE DET-A', 0.09)
rev_tag(32.20, -91.90); rev_tag(32.00, -97.60); rev_tag(40.45, -97.60)

# ======================================================== 4. CH1 reference
leader([(34.62, -103.10), (35.02, -102.86), (35.10, -102.86)], 'SEE D-003', 0.09)
cloud(34.04, -103.57, 35.00, -102.89)

# ======================================================== 5. SCHEDULE / TITLE BLOCK
E['3053D'].text = 'GYPSUM BOARD 12.5 mm'
E['3053F'].text = 'MOISTURE RESISTANT GYPSUM BOARD 12.5 mm'
cloud(45.95, -93.75, 47.75, -93.25); rev_tag(47.85, -93.20)
E['3051C'].text = E['3051C'].text.replace('R07', 'R08')
E['B2940'].text = '13  DEC, 2026'
text('SHEET 01 OF 02', 47.75, -111.33, 0.06, 'G-ANNO-TTLB', 'Century Gothic_2', attach=6)

# ======================================================== 6. SHEET 02 : SECTIONS & DETAILS
SX = 22.0   # sheet 2 offset in X
sheet_layers = {'G-ANNO-TTLB', 'G-ANNO-TTLB-WIDE', 'BORDER'}
for e in list(msp):
    if e.dxftype() == 'OLE2FRAME' or e.dxf.layer in sheet_layers:
        try: b = bbox.extents([e], fast=True)
        except Exception: continue
        if not b.has_data or b.extmin.x < 27.5 or b.extmax.x > 48.6 or b.extmin.y < -114.6 or b.extmax.y > -84.9:
            continue
        try:
            c = e.copy()
        except Exception as ex:
            log.append(f'skip copy {e.dxftype()} {e.dxf.handle}: {ex}'); continue
        msp.add_entity(c); c.translate(SX, 0, 0)
        if c.dxftype() == 'TEXT' and c.dxf.text == 'FIRST FLOOR CEILING PLAN':
            c.dxf.text = 'FIRST FLOOR CEILING - SECTIONS & DETAILS'
            c.dxf.height = c.dxf.height * 0.75
text('SHEET 02 OF 02', 47.75 + SX, -111.33, 0.06, 'G-ANNO-TTLB', 'Century Gothic_2', attach=6)

# ======================== SHEET 02 DETAILS - native, true dimensions, x5 (= 1:10 when sheet plotted A2 @ 1:50)
if 'JA-DETAIL' not in d.styles:
    d.styles.add('JA-DETAIL', font='arial.ttf')
S = 5.0
A = 'A-DETL-NEW'; layer(A, 7)
DET_OVR = dict(DIM_OVR); DET_OVR.update(dimtxt=0.125, dimasz=0.09, dimexe=0.09, dimexo=0.05, dimgap=0.05,
                                       dimdle=0.09, dimtxsty='JA-DETAIL', dimrnd=0.0005)
def ddim(p1, p2, base, angle=0, dec=2, txt='<>'):
    ov = dict(DET_OVR); ov['dimlfac'] = 1 / S; ov['dimdec'] = dec
    dm = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, text=txt,
                            dimstyle='ADC_Diagonal_-_2mm_Arial_Outer_Dim', override=ov,
                            dxfattribs={'layer': 'G-ANNO-DIMS'})
    dm.render()
def P(x, y): return (ox + x * S, oy + y * S)
def pl(pts, closed=False, lay=A): msp.add_lwpolyline([P(x, y) for x, y in pts], close=closed, dxfattribs={'layer': lay})
def hatch(pts, pat='ANSI31', sc=0.5):
    h = msp.add_hatch(dxfattribs={'layer': 'S-COL HATCH'}); h.set_pattern_fill(pat, scale=sc)
    h.paths.add_polyline_path([P(x, y) for x, y in pts], is_closed=True)
def key(n, x, y, kx, ky):
    a = Vec3(*P(x, y)); k = Vec3(*P(kx, ky)); r = 0.11
    v = (k - a).normalize()
    msp.add_circle(a, 0.015, dxfattribs={'layer': 'G-ANNO-TEXT'})
    msp.add_line(a, k - v * r, dxfattribs={'layer': 'G-ANNO-TEXT'})
    msp.add_circle(k, r, dxfattribs={'layer': 'G-ANNO-TEXT'})
    text(str(n), k.x, k.y, 0.11, 'G-ANNO-TEXT', 'JA-DETAIL', attach=5)
def det_title(code, title, sub, legend, x, y):
    text(f'{code}  {title}', x, y, 0.175, 'G-ANNO-SYMB', 'JA-DETAIL', attach=7)
    msp.add_line((x, y - 0.05), (x + 5.6, y - 0.05), dxfattribs={'layer': 'G-ANNO-SYMB'})
    text(sub, x, y - 0.12, 0.10, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1)
    text('\\P'.join(legend), x, y - 0.36, 0.11, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1, width=6.2)
def hanger(x, top, bot):
    pl([(x, top), (x, bot)]); pl([(x - 0.012, bot), (x - 0.012, bot + 0.02), (x + 0.012, bot + 0.02), (x + 0.012, bot)], True)
def chan(x, y0):   # furring channel section 28x27
    pl([(x - 0.014, y0), (x - 0.014, y0 + 0.027), (x + 0.014, y0 + 0.027), (x + 0.014, y0)], True)
slab_b, slab_t = 0.17, 0.37
t = 0.0125
SUB = 'SCALE 1:10 (A2) - ALL DIMENSIONS IN METERS'

# ---------- D-001 : LINEAR LIGHT GROOVE
ox, oy = 53.80, -90.30
g, hx = 0.045, 0.15
pl([(-0.55, slab_t), (0.55, slab_t)]); pl([(-0.55, slab_b), (0.55, slab_b)])
hatch([(-0.55, slab_t), (0.55, slab_t), (0.55, slab_b), (-0.55, slab_b)])
pl([(-0.55, 0.0), (-g, 0.0), (-g, t), (-0.55, t)]); pl([(g, 0.0), (0.55, 0.0), (0.55, t), (g, t)])
pl([(-g - 0.035, t), (-g, t), (-g, 0.075), (g, 0.075), (g, t), (g + 0.035, t)])
pl([(-0.035, 0.008), (0.035, 0.008), (0.035, 0.062), (-0.035, 0.062)], True)
for x in (-g - 0.045, g + 0.045, -0.45, 0.45): chan(x, t)
pl([(-0.55, t + 0.027), (0.55, t + 0.027)]); pl([(-0.55, t + 0.065), (0.55, t + 0.065)])
for x in (-hx, hx): hanger(x, slab_b, t + 0.065)
for x in (-g - 0.075, g + 0.075): pl([(x, -0.004), (x, t + 0.02)])
ddim(P(-g, 0.0), P(g, 0.0), P(0, -0.07))
ddim(P(-hx, slab_t), P(hx, slab_t), P(0, slab_t + 0.07))
ddim(P(g, 0.145), P(hx, 0.145), P(0, 0.145), dec=3)
ddim(P(0.55, 0.0), P(0.55, slab_b), P(0.63, 0), angle=90)
ddim(P(-0.55, 0.0), P(-0.55, t), P(-0.63, 0), angle=90, dec=4)
ddim(P(-g, 0.0), P(-g, 0.075), P(-0.25, 0), angle=90, dec=3)
key(1, 0.30, 0.30, 0.30, 0.47); key(2, hx, 0.10, 0.36, 0.10); key(3, 0.40, t + 0.046, 0.46, -0.10)
key(4, 0.30, 0.006, 0.28, -0.10); key(5, g, 0.04, 0.13, -0.10); key(6, -0.02, 0.035, -0.12, -0.10)
key(7, -g - 0.045, t + 0.013, -0.38, -0.10)
text('R.C.L +2.90', *P(0.58, -0.03), 0.10, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1)
det_title('D-001', 'LINEAR LIGHT GROOVE - HANGER ARRANGEMENT', SUB + ' - NEAREST HANGER MAX 0.30 (AS GF R12)',
          ['1. RC SLAB', '2. M6 THREADED ROD HANGER + CLAMP', '3. MAIN CHANNEL + FURRING CHANNEL @ 0.60 c/c',
           '4. 12.5mm GYPSUM BOARD (C-02) + PAINT', '5. ALUMINIUM PLASTER-IN (TRIMLESS) PROFILE',
           '6. LINEAR LED FIXTURE - AS APPROVED ELE R01 / DATASHEET', '7. TRIMMER FURRING CHANNEL EACH SIDE OF GROOVE'],
          50.90, -92.00)

# ---------- DET-A : 20mm SHADOW GAP
ox, oy = 59.90, -90.30
pl([(-0.25, slab_t), (0.45, slab_t)]); pl([(0.0, slab_b), (0.45, slab_b)])
hatch([(-0.25, slab_t), (0.45, slab_t), (0.45, slab_b), (-0.25, slab_b)])
pl([(-0.20, slab_b), (-0.20, -0.25)]); pl([(0.0, slab_b), (0.0, -0.25)])
hatch([(-0.20, slab_b), (0.0, slab_b), (0.0, -0.25), (-0.20, -0.25)], pat='AR-CONC', sc=0.02)
pl([(0.0, 0.045), (0.0, 0.0), (0.02, 0.0)])                                   # galv. shadow bead
pl([(0.02, 0.0), (0.45, 0.0), (0.45, t), (0.02, t), (0.02, 0.0)])           # board
pl([(0.0, t + 0.04), (0.03, t + 0.04), (0.03, t), (0.0, t)])                 # wall channel
for x in (0.15, 0.45): chan(x, t)
pl([(0.0, t + 0.027), (0.45, t + 0.027)]); pl([(0.0, t + 0.065), (0.45, t + 0.065)])
hanger(0.30, slab_b, t + 0.065)
pl([(-0.04, t + 0.02), (0.03, t + 0.02)])                                     # screw & plug
ddim(P(0.0, 0.0), P(0.02, 0.0), P(0, -0.07), dec=3)
ddim(P(0.0, slab_b), P(0.30, slab_b), P(0, slab_t + 0.07), txt='<> MAX')
ddim(P(0.45, 0.0), P(0.45, t), P(0.52, 0), angle=90, dec=4)
ddim(P(0.45, 0.0), P(0.45, slab_b), P(0.62, 0), angle=90)
key(1, 0.38, 0.30, 0.40, 0.47); key(2, -0.10, -0.10, -0.38, -0.10); key(3, 0.30, 0.12, 0.42, 0.12)
key(4, 0.015, t + 0.035, -0.38, 0.13); key(5, 0.005, 0.02, -0.38, 0.02); key(6, 0.25, 0.006, 0.30, -0.14)
key(7, 0.03, 0.006, 0.14, -0.14)
det_title('DET-A', 'SHADOW GAP 20mm - WALL / CEILING', SUB + ' - TYP. ALL TOILETS & PERIMETERS',
          ['1. RC SLAB', '2. MASONRY WALL + PLASTER + PAINT', '3. M6 THREADED ROD HANGER (MAX 0.30 FROM WALL)',
           '4. GALV. WALL CHANNEL FIXED WITH SCREW & WALL PLUG @ 0.40', '5. 1mm GALV. PRE-FORMED SHADOW BEAD (20mm GAP)',
           '6. 12.5mm MR GYPSUM BOARD (C-02) + PAINT', '7. JOINT TAPE & COMPOUND'],
          58.50, -92.00)

# ---------- D-002 : CURTAIN BOX
ox, oy = 51.90, -97.45
wall_o = -0.20
pl([(wall_o, slab_t), (0.95, slab_t), (0.95, slab_b), (0.0, slab_b)])
hatch([(wall_o, slab_t), (0.95, slab_t), (0.95, slab_b), (wall_o, slab_b)])
pl([(wall_o, slab_b), (wall_o, -0.55)]); pl([(0.0, slab_b), (0.0, -0.08)])
hatch([(wall_o, slab_b), (0.0, slab_b), (0.0, -0.08), (wall_o, -0.08)], pat='AR-CONC', sc=0.02)
pl([(wall_o, -0.08), (0.0, -0.08)])
pl([(-0.12, -0.08), (-0.12, -0.55)]); pl([(-0.08, -0.08), (-0.08, -0.55)])
pl([(0.25, slab_b), (0.25, 0.0), (0.95, 0.0)]); pl([(0.25 + t, slab_b), (0.25 + t, t), (0.95, t)])
for x in (0.55, 0.85): hanger(x, slab_b, t + 0.027); chan(x, t)
pl([(0.25 + t, 0.08), (0.25 + t + 0.03, 0.08)])
for x in (0.07, 0.17):
    pl([(x - 0.015, slab_b), (x - 0.015, slab_b - 0.025), (x + 0.015, slab_b - 0.025), (x + 0.015, slab_b)], True)
    pl([(x, slab_b - 0.025), (x, -0.45)])
ddim(P(0.0, slab_b), P(0.25, slab_b), P(0, slab_t + 0.07))
ddim(P(0.95, 0.0), P(0.95, slab_b), P(1.03, 0), angle=90)
ddim(P(0.25, -0.02), P(0.25 + t, -0.02), P(0, -0.10), dec=4)
key(1, 0.60, 0.30, 0.60, 0.47); key(2, 0.85, 0.10, 0.85, 0.22 + 0.25); key(3, 0.70, 0.006, 0.70, -0.14)
key(4, 0.25 + t, 0.10, 0.42, 0.10); key(5, 0.12, -0.30, 0.38, -0.30); key(6, -0.10, -0.45, 0.10, -0.62)
text('R.C.L +2.90', *P(0.78, -0.03), 0.10, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1)
det_title('D-002', 'CURTAIN BOX - EXTENSION 0.25 (TYP.)', SUB + ' - BED 01/02/03, MASTER BED & LOBBY',
          ['1. RC SLAB', '2. M6 HANGER + MAIN / FURRING CHANNEL', '3. 12.5mm GYPSUM BOARD (C-02) + PAINT',
           '4. CURTAIN BOX FACE: 12.5mm BOARD ON GALV. STUD & ANGLE', '5. DOUBLE CURTAIN TRACK FIXED TO SLAB SOFFIT',
           '6. WINDOW / GLAZING (BY OTHERS)'],
          50.90, -101.50)

# ---------- D-003 : CH1 SUPPORT
ox, oy = 61.00, -97.35
pl([(-0.50, slab_t), (0.50, slab_t)]); pl([(-0.50, slab_b), (0.50, slab_b)])
hatch([(-0.50, slab_t), (0.50, slab_t), (0.50, slab_b), (-0.50, slab_b)])
pl([(-0.50, 0.0), (-0.06, 0.0), (-0.06, t), (-0.50, t)]); pl([(0.06, 0.0), (0.50, 0.0), (0.50, t), (0.06, t)])
for x in (-0.20, 0.20): hanger(x, slab_b, t + 0.027); chan(x, t)
for x in (-0.10, 0.10): chan(x, t)
pl([(0.0, slab_b), (0.0, -0.09)])
pl([(-0.015, slab_b), (-0.015, slab_b + 0.06), (0.015, slab_b + 0.06), (0.015, slab_b)])
pl([(-0.09, 0.0), (0.09, 0.0), (0.07, -0.05), (-0.07, -0.05)], True)
pl([(0.0, -0.05), (0.0, -0.20)])
pl([(-0.30, -0.20), (0.30, -0.20), (0.22, -0.38), (-0.22, -0.38)], True)
ddim(P(-0.20, slab_t), P(0.20, slab_t), P(0, slab_t + 0.07))
ddim(P(0.0, 0.0), P(0.20, 0.0), P(0, -0.13))
ddim(P(0.50, 0.0), P(0.50, slab_b), P(0.58, 0), angle=90)
key(1, -0.35, 0.30, -0.35, 0.47); key(2, 0.0, slab_b + 0.04, 0.28, 0.47); key(3, 0.0, -0.10, -0.22, -0.17)
key(4, 0.10, t + 0.013, 0.30, 0.10); key(5, -0.20, 0.10, -0.40, 0.10); key(6, -0.05, -0.025, -0.25, -0.01)
key(7, 0.22, -0.29, 0.40, -0.29); key(8, -0.35, 0.006, -0.42, -0.08)
text('R.C.L +2.90', *P(0.28, -0.02), 0.10, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1)
det_title('D-003', 'CH1 CHANDELIER SUPPORT', SUB + ' - MASTER BEDROOM',
          ['1. RC SLAB', '2. M10 EXPANSION ANCHOR - INDEPENDENT SUPPORT FOR CH1', '3. THREADED ROD / HOOK - CH1 LOAD NOT ON GYPSUM',
           '4. TRIMMER CHANNEL EACH SIDE OF OPENING', '5. M6 HANGER 0.20 FROM OPENING CENTRE', '6. CANOPY',
           '7. CH1 - SIZE / WEIGHT AS PER APPROVED LIGHTING SUBMITTAL', '8. 12.5mm GYPSUM BOARD (C-02)'],
          58.50, -101.50)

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
# ---------- GENERAL NOTES
notes = ('GENERAL NOTES:\\P'
         '1. ALL DIMENSIONS ARE IN METERS UNLESS OTHERWISE NOTED. LEVELS ARE FROM F.F.L.\\P'
         '2. GYPSUM BOARD 12.5 mm THK. (MOISTURE RESISTANT IN TOILETS) ON GALV. STEEL SUSPENSION SYSTEM AS APPROVED SAMPLE.\\P'
         '3. HANGERS: M6 THREADED ROD, MAX. 0.60 c/c; NEAREST HANGER MAX. 0.30 FROM ANY GROOVE / CUT PIECE / OPENING.\\P'
         '4. CURTAIN BOX EXTENSION = 0.25 FROM WINDOW / WALL FACE (TYP.) - SEE D-002.\\P'
         '5. 20mm SHADOW GAP AT CEILING / WALL JUNCTION INCLUDING ALL TOILETS - SEE DET-A.\\P'
         '6. LIGHT FIXTURES, GRILLES, ACCESS PANELS & SPRINKLERS LOCATIONS TO BE COORDINATED WITH APPROVED MEP DRAWINGS.\\P'
         '7. ANY VARIATION FROM TENDER DRAWINGS IS SUBJECT TO CLIENT APPROVAL.\\P'
         '8. FINAL APPROVAL AFTER MOCK-UP.')
text(notes, 50.90, -104.60, 0.125, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1, width=14.5)
# revision note (sheet 1 & 2)
for sx in (0, SX):
    text('REV 08 - 13 DEC 2026: CURTAIN BOX 0.25, SEC-E2 GROOVE, SHADOW GAP IN TOILETS, CH1 DETAIL, BOARD 12.5mm, LIGHTS PER ELE R01',
         43.92 + sx, -102.95, 0.07, 'G-ANNO-TTLB', 'Century Gothic_2', attach=7, width=3.9)

# ======================== PAPER SPACE (MVSETUP equivalent): A2 portrait, 1:50, monochrome, viewport locked
FY = (-113.94 + -85.79) / 2
for lname, cx in (('SH-01 FF CEILING PLAN', (27.93 + 47.95) / 2), ('SH-02 SECTIONS & DETAILS', (27.93 + 47.95) / 2 + SX)):
    if lname in d.layouts: d.layouts.delete(lname)
    L = d.layouts.new(lname)
    L.page_setup(size=(420, 594), margins=(0, 0, 0, 0), units='mm', offset=(0, 0), rotation=0, scale=1,
                 name='ISO_full_bleed_A2_(420.00_x_594.00_MM)', device='DWG To PDF.pc3')
    L.dxf_layout.dxf.current_style_sheet = 'monochrome.ctb'
    vp = L.add_viewport(center=(210, 297), size=(420, 594), view_center_point=(cx, FY), view_height=594 / 1000 * 50,
                        dxfattribs={'layer': 'G-ANNO-VPRT'})
    vp.dxf.flags = vp.dxf.flags | 16384          # display locked
    layer('G-ANNO-VPRT', 8); d.layers.get('G-ANNO-VPRT').dxf.plot = 0
    log.append(f'layout {lname}: A2 1:50')

d.saveas(OUT)
open('rev08_log.txt', 'w').write('\n'.join(log))
print('\n'.join(log[-15:])); print('saved', OUT)
