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
bubble(39.75, -109.30, '2', 'SH-02')
cloud(37.70, -109.15, 39.98, -107.85); rev_tag(39.15, -108.00)

# 3. (removed per consultant meeting 14-12-2026: no shadow gap in toilets)

# ======================================================== 4. CH1 reference
leader([(34.62, -103.10), (35.02, -102.86), (35.10, -102.86)], 'NOTE 8', 0.09)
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

# ======================== DETAILS INDEX ON SHEET 01 (title column) - details themselves are on SHEET 02
text('DETAILS ON SHEET 02 (CUT FROM SECTIONS):\\P'
     '1  SHADOW GAP - ROOMS (SEC-E1)  1:10\\P'
     '2  CURTAIN BOX + LED GROOVE (SEC-E2)  1:10\\P'
     '3  TOILET EDGE - NO SHADOW GAP (SEC-E3)  1:10\\P'
     '4  LED STRIP INSTALLATION - 4 STEPS  1:5',
     43.98, -94.40, 0.09, 'G-ANNO-SYMB', 'JA-DETAIL', attach=1, width=3.85)

# ======================== SHEET 02 DETAILS - model space x 50.0..52.67, drawn TRUE SIZE (1:10 viewport)
DL = layer('A-DETL-SH02', 7)
NEWL = layer('A-DETL-STEP-NEW', 1); d.layers.get(NEWL).dxf.lineweight = 50
Q_OVR = dict(DIM_OVR); Q_OVR.update(dimtxt=0.025, dimasz=0.018, dimexe=0.015, dimexo=0.008, dimgap=0.008,
                                   dimdle=0.012, dimtxsty='JA-DETAIL', dimrnd=0.0005, dimdec=2)
QX = QY = 0.0; QK = 1.0; QLX = 0.0
def Pq(x, y): return (QX + x * QK, QY + y * QK)
def qpl(pts, closed=False, lay=None):
    msp.add_lwpolyline([Pq(x, y) for x, y in pts], close=closed, dxfattribs={'layer': lay or DL})
def qrect(x0, y0, x1, y1, lay=None): qpl([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], True, lay)
def qhatch(pts, pat='ANSI31', sc=0.14):
    h = msp.add_hatch(dxfattribs={'layer': 'S-COL HATCH'}); h.set_pattern_fill(pat, scale=sc)
    h.paths.add_polyline_path([Pq(x, y) for x, y in pts], is_closed=True)
def qbreak(x0, y0, x1, y1):           # straight break line with a Z in the middle
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2; dx, dy = (x1 - x0), (y1 - y0); L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L; nx, ny = -uy, ux; a = 0.015
    qpl([(x0 - ux * 0.02, y0 - uy * 0.02), (mx - ux * a, my - uy * a), (mx + nx * a * 1.5, my + ny * a * 1.5),
         (mx - nx * a * 1.5, my - ny * a * 1.5), (mx + ux * a, my + uy * a), (x1 + ux * 0.02, y1 + uy * 0.02)])
def qd(p1, p2, base, angle=0, lfac=1.0, dec=2):
    ov = dict(Q_OVR); ov['dimlfac'] = lfac; ov['dimdec'] = dec
    dm = msp.add_linear_dim(base=Pq(*base), p1=Pq(*p1), p2=Pq(*p2), angle=angle,
                            dimstyle='ADC_Diagonal_-_2mm_Arial_Outer_Dim', override=ov,
                            dxfattribs={'layer': 'G-ANNO-DIMS'})
    dm.render()
def qlab(x, y, ly, s):
    a = Pq(x, y)
    msp.add_circle(a, 0.004, dxfattribs={'layer': 'G-ANNO-TEXT'})
    msp.add_lwpolyline([a, (QLX - 0.04, ly), (QLX - 0.01, ly)], dxfattribs={'layer': 'G-ANNO-TEXT'})
    text(s, QLX, ly, 0.025, 'G-ANNO-TEXT', 'JA-DETAIL', attach=4)
def qlabs(items, ytop, step):
    """labels top->bottom; slot order searched (backtracking) for the fewest crossing leaders"""
    E_ = QLX - 0.04
    slots = [ytop - i * step for i in range(len(items))]
    P_ = [Pq(x, y) for x, y, _ in items]
    def segx(p, q, r, t):
        def o(a, b, c): return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return o(p, q, r) * o(p, q, t) < 0 and o(r, t, p) * o(r, t, q) < 0
    n = len(items); best = [10 ** 9, 10 ** 9, None]; cur = []
    def rec(k, used, cr):
        if cr > best[0]: return
        if k == n:
            dev = sum(abs(P_[i][1] - slots[j]) for j, i in enumerate(cur))
            if cr < best[0] or dev < best[1]: best[:] = [cr, dev, list(cur)]
            return
        for i in range(n):
            if used & (1 << i): continue
            c = cr
            for j, i2 in enumerate(cur):
                if segx(P_[i], (E_, slots[k]), P_[i2], (E_, slots[j])): c += 1
            cur.append(i); rec(k + 1, used | (1 << i), c); cur.pop()
    rec(0, 0, 0)
    log.append(f'labels: {best[0]} crossings')
    for j, i in enumerate(best[2]): qlab(items[i][0], items[i][1], slots[j], items[i][2])
def qtitle(num, s, sc, x, y):
    msp.add_circle((x + 0.05, y), 0.05, dxfattribs={'layer': 'G-ANNO-SYMB'})
    text(num, x + 0.05, y, 0.045, 'G-ANNO-SYMB', 'JA-DETAIL', attach=5)
    text(s, x + 0.13, y + 0.012, 0.035, 'G-ANNO-SYMB', 'JA-DETAIL', attach=4)
    text(sc, x + 0.13, y - 0.032, 0.022, 'G-ANNO-SYMB', 'JA-DETAIL', attach=4)
def frame_bits(xl, xr, top, plaster_left=None):
    pass
def slab(x0, x1, yb, th=0.15):
    qrect(x0, yb, x1, yb + th); qhatch([(x0, yb), (x1, yb), (x1, yb + th), (x0, yb + th)])
def wall(x0, x1, yb, yt, finish_x=None):
    qpl([(x0, yb), (x0, yt)]); qpl([(x1, yb), (x1, yt)])
    qhatch([(x0, yb), (x1, yb), (x1, yt), (x0, yt)], 'AR-CONC', 0.004)
    if finish_x is not None: qpl([(finish_x, yb), (finish_x, yt)])
def frame(xs, y0, top):              # main channel squares + hanger rods up to slab soffit
    for c in xs:
        qrect(c - 0.019, 0.0395, c + 0.019, 0.0775); qpl([(c, 0.0775), (c, top)])
        qpl([(c - 0.012, top), (c, top - 0.012), (c + 0.012, top)])
T = 0.0125

# ---------- DETAIL 1 : SHADOW GAP AT WALL - ROOMS (cut from SEC-E1, left wall)
QX, QY, QLX = 50.40, -95.25, 51.62
slab(-0.20, 1.00, 0.17); qbreak(1.00, 0.17, 1.00, 0.32)
wall(-0.20, 0.0, -0.14, 0.17, -0.015); qbreak(-0.20, -0.14, 0.0, -0.14)
qpl([(0.0, 0.06), (0.0, 0.0), (0.02, 0.0), (0.02, T)])                       # shadow bead
qrect(0.02, 0.0, 1.00, T); qbreak(1.00, 0.0, 1.00, T)                         # board
qpl([(0.037, T), (0.002, T), (0.002, 0.045), (0.037, 0.045)])                 # wall channel
qpl([(0.002, 0.0395), (1.00, 0.0395)])                                        # furring
frame((0.30, 0.90), 0.0, 0.17)
qd((0.0, 0.0), (0.02, 0.0), (0.0, -0.06))
qd((0.0, 0.10), (0.30, 0.10), (0.0, 0.125)); qd((0.30, 0.10), (0.90, 0.10), (0.0, 0.125))
qd((1.00, 0.0), (1.00, 0.17), (1.07, 0.0), angle=90)
qlabs([(0.70, 0.27, 'RC SLAB'),
       (0.90, 0.14, 'M6 HANGER @ 0.60 - FIRST MAX 0.30'),
       (0.919, 0.06, 'MAIN CHANNEL (GALV.)'),
       (0.60, 0.0395, 'FURRING CHANNEL (GALV.)'),
       (0.02, 0.03, 'WALL CHANNEL - SCREW @ 0.60'),
       (0.01, 0.0, 'SHADOW BEAD - GAP 0.02'),
       (0.75, 0.006, 'GYPSUM BOARD 0.0125 + PAINT'),
       (-0.008, -0.09, 'WALL PLASTER + PAINT')], QY + 0.30, 0.056)
qtitle('1', 'SHADOW GAP AT WALL - ROOMS ONLY (FROM SEC-E1)', 'SCALE 1:10', 50.10, QY - 0.24)

# ---------- DETAIL 2 : CURTAIN BOX 0.25 + LED GROOVE (cut from SEC-E2, window wall)
QX, QY, QLX = 51.37, -95.97, 51.78
g0, g1 = -0.69, -0.60
slab(-1.15, 0.20, 0.17); qbreak(-1.15, 0.17, -1.15, 0.32)
wall(0.0, 0.20, -0.06, 0.17, 0.015)
qrect(0.06, -0.22, 0.14, -0.06); qpl([(0.10, -0.22), (0.10, -0.06)]); qbreak(0.0, -0.22, 0.20, -0.22)
qpl([(0.0, -0.06), (0.0, -0.22)]); qpl([(0.20, -0.06), (0.20, -0.22)])
qrect(-0.25, T, -0.2375, 0.17)                                                 # curtain box board (to slab)
qpl([(-0.2375, 0.03), (-0.21, 0.03), (-0.21, 0.15), (-0.2375, 0.15)])         # stud channel
qrect(-1.15, 0.0, g0, T); qrect(g1, 0.0, -0.25, T); qbreak(-1.15, 0.0, -1.15, T)
qpl([(-1.15, 0.0395), (g0 - 0.06, 0.0395)]); qpl([(g1 + 0.06, 0.0395), (-0.2375, 0.0395)])
for x in (g0 - 0.03, g1 + 0.03): qrect(x - 0.014, T, x + 0.014, 0.0395)        # trimmer channels
qpl([(g0 - 0.03, 0.0), (g0, 0.0), (g0, 0.075), (g1, 0.075), (g1, 0.0), (g1 + 0.03, 0.0)])  # alu profile
qrect(g0 + 0.015, 0.062, g1 - 0.015, 0.070); qrect(g0 + 0.003, 0.0, g1 - 0.003, 0.005)
qrect(-0.15, 0.15, -0.10, 0.17)                                                # curtain track
for x in (-0.13, -0.12): qpl([(x, 0.15), (x, -0.20)])
frame((-0.95, -0.42), 0.0, 0.17)
qd((g0, 0.0), (g1, 0.0), (0.0, -0.06)); qd((g1, 0.0), (-0.25, 0.0), (0.0, -0.06)); qd((-0.25, 0.0), (0.0, 0.0), (0.0, -0.06))
qd((g0, 0.10), (-0.95, 0.10), (0.0, 0.125)); qd((g1, 0.10), (-0.42, 0.10), (0.0, 0.125))
qd((-1.15, 0.0), (-1.15, 0.17), (-1.21, 0.0), angle=90)
qlabs([(-0.30, 0.27, 'RC SLAB'),
       (-0.125, 0.16, 'CURTAIN TRACK - FIX TO SLAB'),
       (-0.42, 0.14, 'M6 HANGER - MAX 0.30 FROM GROOVE'),
       (-0.244, 0.10, 'CURTAIN BOX BOARD 0.0125'),
       (g1 + 0.03, 0.026, 'TRIMMER CHANNEL EACH SIDE'),
       (g0 + 0.045, 0.066, 'LED IN ALU PROFILE - SEE DET. 4'),
       (-0.40, 0.006, 'GYPSUM BOARD 0.0125 + PAINT'),
       (-0.125, -0.15, 'CURTAIN'),
       (0.10, -0.18, 'WINDOW (AS ARCH.)')], QY + 0.30, 0.056)
qtitle('2', 'CURTAIN BOX 0.25 + LED GROOVE (FROM SEC-E2)', 'SCALE 1:10', 50.10, QY - 0.32)

# ---------- DETAIL 3 : TOILET CEILING EDGE - NO SHADOW GAP (cut from SEC-E3, right wall shown as left)
QX, QY, QLX = 50.40, -97.17, 51.62
slab(-0.20, 1.00, 0.57); qbreak(1.00, 0.57, 1.00, 0.72)
wall(-0.20, 0.0, -0.14, 0.57, -0.012); qbreak(-0.20, -0.14, 0.0, -0.14)
qrect(0.0, 0.0, 1.00, T); qbreak(1.00, 0.0, 1.00, T)                         # MR board tight to wall
qpl([(0.0, 0.0), (0.008, -0.006), (0.0, -0.006)], True)                       # sealant
qpl([(0.037, T), (0.002, T), (0.002, 0.045), (0.037, 0.045)])
qpl([(0.002, 0.0395), (1.00, 0.0395)])
frame((0.30, 0.90), 0.0, 0.57)
qd((0.0, 0.30), (0.30, 0.30), (0.0, 0.33)); qd((0.30, 0.30), (0.90, 0.30), (0.0, 0.33))
qd((1.00, 0.0), (1.00, 0.57), (1.07, 0.0), angle=90)
qlabs([(0.70, 0.67, 'RC SLAB'),
       (0.90, 0.45, 'M6 HANGER @ 0.60 - FIRST MAX 0.30'),
       (0.919, 0.06, 'MAIN CHANNEL (GALV.)'),
       (0.60, 0.0395, 'FURRING CHANNEL (GALV.)'),
       (0.02, 0.03, 'WALL CHANNEL - SCREW @ 0.60'),
       (0.004, -0.004, 'SEALANT - NO SHADOW GAP'),
       (0.75, 0.006, 'MR GYPSUM BOARD 0.0125 + PAINT'),
       (-0.006, -0.09, 'WALL TILES / PLASTER')], QY + 0.62, 0.085)
qtitle('3', 'TOILET CEILING EDGE - NO SHADOW GAP (FROM SEC-E3)', 'SCALE 1:10   R.C.L. +2.50', 50.10, QY - 0.24)

# ---------- DETAIL 4 : LED STRIP INSTALLATION - 4 STEPS (1:5, red = work of this step)
QK = 2.0
g = 0.045
STEPS = (('STEP 1', 'FIX CHANNELS - LEAVE 0.09 OPENING', 'HANGER MAX 0.30 EACH SIDE'),
         ('STEP 2', 'FIX BOARD 0.0125 BOTH SIDES', 'STOP AT OPENING EDGE'),
         ('STEP 3', 'PUSH ALU PROFILE IN + SCREW', 'TAPE + PLASTER, SAND, PAINT'),
         ('STEP 4', 'STICK LED STRIP INSIDE', 'CLIP COVER - DRIVER AS ELE R01'))
for i, (hd, l1, l2) in enumerate(STEPS):
    QX, QY = 50.36 + i * 0.65, -97.875
    n = i + 1
    L1 = NEWL if n == 1 else DL; L2 = NEWL if n == 2 else DL; L3 = NEWL if n == 3 else DL; L4 = NEWL if n == 4 else DL
    for x in (-g - 0.02, g + 0.02): qrect(x - 0.014, T, x + 0.014, T + 0.027, L1)
    qpl([(-0.13, T + 0.027), (-g - 0.034, T + 0.027)], lay=L1); qpl([(g + 0.034, T + 0.027), (0.13, T + 0.027)], lay=L1)
    qpl([(-0.13, 0.09), (0.13, 0.09)], lay=L1); qpl([(-0.10, 0.09), (-0.10, 0.11)], lay=L1); qpl([(0.10, 0.09), (0.10, 0.11)], lay=L1)
    if n >= 2:
        qrect(-0.13, 0.0, -g, T, L2); qrect(g, 0.0, 0.13, T, L2)
    if n >= 3:
        qpl([(-g - 0.03, -0.002), (-g, -0.002), (-g, 0.075), (g, 0.075), (g, -0.002), (g + 0.03, -0.002)], lay=L3)
        for x in (-g - 0.015, g + 0.015): qpl([(x, -0.004), (x, 0.03)], lay=L3)
        qpl([(-g - 0.07, -0.005), (-g, -0.005)], lay=L3); qpl([(g, -0.005), (g + 0.07, -0.005)], lay=L3)
    if n >= 4:
        qrect(-0.03, 0.062, 0.03, 0.072, L4); qrect(-g + 0.004, -0.002, g - 0.004, 0.004, L4)
    if n in (1, 4): qd((-g, 0.0), (g, 0.0), (0.0, -0.03), lfac=1 / QK)
    if n == 4: qd((g, 0.0), (g, 0.075), (0.11, 0.0), angle=90, lfac=1 / QK, dec=3)
    text(hd, QX - 0.26, QY + 0.29, 0.035, 'G-ANNO-SYMB', 'JA-DETAIL', attach=7)
    text(f'{l1}\\P{l2}', QX - 0.26, QY - 0.10, 0.022, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1)
QK = 1.0
qtitle('4', 'LED STRIP INSTALLATION - 4 STEPS (FROM SEC-E2)', 'SCALE 1:5   RED / BOLD = WORK OF THIS STEP', 50.10, -98.12)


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
    text('M6 HANGERS @ 0.60 c/c (MAX)', x0, -108.10, 0.09, 'G-ANNO-TEXT', 'JA-DETAIL', attach=7)
kill('B56F9'); kill('B56F8')
def callout(x, y, bx, by, num, r=0.12):
    msp.add_circle((x, y), r, dxfattribs={'layer': 'G-ANNO-SYMB'})
    v = Vec3(bx - x, by - y, 0).normalize()
    msp.add_line(Vec3(x, y, 0) + v * r, Vec3(bx, by, 0) - v * 0.17, dxfattribs={'layer': 'G-ANNO-SYMB'})
    bubble(bx, by, num, 'SH-02')
callout(28.80, -108.84, 28.22, -108.38, '1')
callout(42.78, -109.25, 43.35, -109.80, '3')
E['B659B'].text = 'CURTAIN BOX + LED GROOVE - DET. 2 & 4'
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
movetxt('459A6', 0.0, -0.25)    # master: 2.12 clear of R.C.L. tag
movetxt('438A9', -0.10, 0.0)    # 0.15 clear of 0.52

# f) hatches that kept an associative link to a deleted entity -> plain hatch
for hx in msp.query('HATCH'):
    for path in hx.paths:
        sbo = getattr(path, 'source_boundary_objects', None)
        if sbo and any((x not in E or not E[x].is_alive) for x in sbo):
            path.source_boundary_objects = []; hx.dxf.associative = 0

# g) automatic de-overlap of plan dim texts (vs room texts / tags / other dim texts) - text moves along its dim line
from ezdxf import bbox as _bb
from ezdxf.math import BoundingBox as _BB
def _inr(b): return b.has_data and 28.3 < b.center.x < 43.9 and -105.9 < b.center.y < -86.2
_obst = []
for e in msp.query('MTEXT TEXT INSERT'):
    if e.dxftype() == 'INSERT':
        try: vs = [v for v in e.virtual_entities() if v.dxftype() in ('MTEXT', 'TEXT', 'ATTRIB')]
        except Exception: vs = []
        for v in vs:
            b = _bb.extents([v])
            if _inr(b): _obst.append(b)
    else:
        b = _bb.extents([e])
        if _inr(b): _obst.append(b)
def _tbox(t):
    """real extent of a short dim MTEXT: digits 0.6h, dot 0.3h, attachment 5 (middle centre) assumed by attachment point"""
    from ezdxf.math import BoundingBox as _B
    import math as _m
    s = t.plain_text(); h = t.dxf.char_height
    w = sum(0.3 * h if ch in '.,' else 0.6 * h for ch in s)
    ap = t.dxf.get('attachment_point', 5); col = (ap - 1) % 3; row = (ap - 1) // 3
    x0 = {0: 0, 1: -w / 2, 2: -w}[col]; y1 = {0: 0, 1: h / 2, 2: h}[row]
    loc = [(x0, y1 - h), (x0 + w, y1 - h), (x0 + w, y1), (x0, y1)]
    r = t.get_rotation() if hasattr(t, 'get_rotation') else 0
    c, s_ = _m.cos(_m.radians(r)), _m.sin(_m.radians(r)); q = t.dxf.insert
    return _B([(q.x + x * c - y * s_, q.y + x * s_ + y * c) for x, y in loc])
_dt = []
for e in msp.query('DIMENSION'):
    blk = d.blocks.get(e.dxf.geometry)
    for t in blk:
        if t.dxftype() == 'MTEXT':
            b = _tbox(t)
            if _inr(b): _dt.append([e, t, b])
def _ov(a, b, m=0.008):
    return a.extmin.x - m < b.extmax.x and b.extmin.x - m < a.extmax.x and a.extmin.y - m < b.extmax.y and b.extmin.y - m < a.extmax.y
def _sh(b, dx, dy): return _BB([(b.extmin.x + dx, b.extmin.y + dy), (b.extmax.x + dx, b.extmax.y + dy)])
_moved = 0
for k, (e, t, b) in enumerate(_dt):
    others = _obst + [x[2] for j, x in enumerate(_dt) if j != k]
    if not any(_ov(b, o) for o in others): continue
    ang = round(e.dxf.get('angle', 0)) % 180
    p2, p3 = e.dxf.defpoint2, e.dxf.defpoint3
    if ang == 0: lo, hi, c = min(p2.x, p3.x), max(p2.x, p3.x), b.center.x
    else: lo, hi, c = min(p2.y, p3.y), max(p2.y, p3.y), b.center.y
    best = None
    for side in (0.0, -0.19, 0.19):
        for st in range(0, 13):
            for sg in (1, -1):
                a = sg * st * 0.05
                if not (lo - 0.30 <= c + a <= hi + 0.30): continue
                dx, dy = (a, side) if ang == 0 else (-side, a)
                nb = _sh(b, dx, dy)
                if not any(_ov(nb, o) for o in others):
                    cost = abs(a) + (0.25 if side else 0)
                    if best is None or cost < best[0]: best = (cost, dx, dy)
    if best:
        _, dx, dy = best
        q = t.dxf.insert; t.dxf.insert = Vec3(q.x + dx, q.y + dy, 0)
        e.dxf.text_midpoint = Vec3(q.x + dx, q.y + dy, 0); e.dxf.dimtype = e.dxf.dimtype | 128
        _dt[k][2] = _sh(b, dx, dy); _moved += 1
    else:
        log.append(f'NO FREE SPOT for dim {e.dxf.handle}')
log.append(f'dim texts moved clear: {_moved}')

# ---------- GENERAL NOTES (free corner below plan, right of grid 04)
notes = ('GENERAL NOTES:\\P'
         '1. DIMENSIONS IN METERS, LEVELS FROM F.F.L.\\P'
         '2. BOARD 0.0125, MR IN TOILETS, GALV. SYSTEM\\P'
         '3. HANGERS 0.60 c/c, MAX 0.30 FROM GROOVE\\P'
         '4. CURTAIN BOX 0.25 FROM WINDOW - DET. 2\\P'
         '5. SHADOW GAP 0.02 ROOMS ONLY - DET. 1\\P'
         '6. TOILETS: NO SHADOW GAP - DET. 3\\P'
         '7. LIGHTS / LED AS ELE R01 - LED DET. 4\\P'
         '8. CH1: OWN M10 ROD TO SLAB, NOT ON GYPSUM\\P'
         '9. DETAILS 1-4 ON SHEET 02\\P'
         '10. FINAL APPROVAL AFTER MOCK-UP')
text(notes, 40.55, -104.25, 0.08, 'G-ANNO-TEXT', 'JA-DETAIL', attach=1, width=3.1)
text('REV 08 - 14 DEC 2026: CURTAIN BOX 0.25, SEC-E2 GROOVE, SHADOW GAP (NOT TOILETS), CH1 NOTE, BOARD 0.0125, LIGHTS PER ELE R01, DETAILS 1-4 ON SHEET 02',
     43.92, -102.95, 0.07, 'G-ANNO-TTLB', 'Century Gothic_2', attach=7, width=3.9)

# ======================== PAPER SPACE: SH-01 whole sheet A3 1:70 ; SH-02 details only A3 1:35 (details read 1:10)
FY = (-113.94 + -85.79) / 2
layer('G-ANNO-VPRT', 8); d.layers.get('G-ANNO-VPRT').dxf.plot = 0
LAYS = (('SH-01 FF CEILING PLAN', (27.93 + 47.95) / 2, FY, 70.0, (148.5, 210.0), (297.0, 420.0)),
        ('SH-02 DETAILS', 51.335, -96.545, 10.0, (148.5, 211.0), (267.0, 344.0)))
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
        L.add_text('DETAILS FROM SEC-E1 / E2 / E3  -  A3  -  ALL DIMENSIONS IN METERS', height=5.0,
                   dxfattribs={**a, 'style': 'JA-DETAIL'}).set_placement((148.5, 399), align=TextEntityAlignment.MIDDLE_CENTER)
        L.add_text('VILLA JAEEDA - TYPE (A)  -  FIRST FLOOR CEILING  -  R-SH-JA-ARCH-0007-R08  -  SHEET 02 OF 02', height=3.5,
                   dxfattribs={**a, 'style': 'JA-DETAIL'}).set_placement((148.5, 25), align=TextEntityAlignment.MIDDLE_CENTER)
        L.add_text('DETAILS 1-3 SCALE 1:10  -  DETAIL 4 SCALE 1:5  -  BUBBLES ON SECTIONS, SHEET 01', height=3.0,
                   dxfattribs={**a, 'style': 'JA-DETAIL'}).set_placement((148.5, 17), align=TextEntityAlignment.MIDDLE_CENTER)

for _old in ('plan ceiling', 'SH-02 SECTIONS & DETAILS', 'SH-02 TYPICAL DETAILS'):
    if _old in d.layouts: d.layouts.delete(_old)
layer('G-ANNO-LOGO-OLE', 7)
for _o in msp.query('OLE2FRAME'): _o.dxf.layer = 'G-ANNO-LOGO-OLE'
for _m in msp.query('MTEXT'):
    if 'ARCH - 0007 - R08' in _m.text: _m.dxf.char_height = 0.17
_front = [e for e in msp if e.dxftype() == 'DIMENSION']
for e in _front:
    msp.entity_space.remove(e); msp.entity_space.add(e)
log.append(f'{len(_front)} dimensions brought to front')
d.saveas(OUT)
open('rev08_log.txt', 'w').write('\n'.join(log))
print('\n'.join(log[-15:])); print('saved', OUT)
