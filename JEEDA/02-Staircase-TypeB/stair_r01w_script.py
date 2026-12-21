"""Build R01 of TYPE B staircase shop drawing (marble finishes only) on the WINDERS version
(input = output of stair20_winders.py). Same answers to the 5 consultant comments as R01."""
import sys, math, ezdxf
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.math import Vec2

SRC, OUT = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(SRC)
m = d.modelspace()
LV = 108.282                      # model y = level - LV  (section)
Y = lambda lvl: lvl - LV

# ------------------------------------------------------------------ setup
for name, col, lw in [('A-FLOR-SKRT', 1, 35), ('A-FLOR-JUNC', 4, 50), ('A-ANNO-MATL', 3, 18),
                      ('A-ANNO-HDRM', 6, 18), ('A-ANNO-DETL', 2, 25), ('A-ANNO-NOTE', 7, 18),
                      ('A-DETL-THIN', 8, 13), ('A-DETL-MED', 7, 25), ('A-DETL-HEVY', 7, 50),
                      ('A-DETL-HATC', 8, 9), ('A-DETL-MRBL', 250, 9), ('A-ANNO-TABL', 7, 18),
                      ('A-ANNO-TTLB', 7, 18)]:
    if name not in d.layers:
        d.layers.add(name, color=col, lineweight=lw)
if 'R01-TXT' not in d.styles:
    d.styles.add('R01-TXT', font='arial.ttf')
if 'R01-TXTB' not in d.styles:
    d.styles.add('R01-TXTB', font='arialbd.ttf')

def dimstyle(name, txt, asz, lfac=1.0):
    if name in d.dimstyles:
        return name
    ds = d.dimstyles.new(name)
    ds.dxf.dimtxt = txt; ds.dxf.dimasz = asz; ds.dxf.dimtsz = asz * 0.8
    ds.dxf.dimexe = txt * 0.4; ds.dxf.dimexo = txt * 0.3; ds.dxf.dimgap = txt * 0.25
    ds.dxf.dimdec = 2; ds.dxf.dimlfac = lfac; ds.dxf.dimdsep = 46; ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0; ds.dxf.dimtoh = 0; ds.dxf.dimtxsty = 'R01-TXT'; ds.dxf.dimzin = 0
    ds.dxf.dimclrd = 256; ds.dxf.dimclre = 256; ds.dxf.dimclrt = 256; ds.dxf.dimscale = 1
    ds.dxf.dimlunit = 2
    return name

DS_SEC = dimstyle('R01-DIM-SEC', 0.075, 0.04)
DS_D10 = dimstyle('R01-DIM-D10', 0.022, 0.012)          # details 1:10
DS_D5 = dimstyle('R01-DIM-D5', 0.022, 0.012, 0.5)       # details drawn x2 (1:5)


def T(sp, s, p, h, lay, align=TA.MIDDLE_LEFT, style='R01-TXT', rot=0):
    t = sp.add_text(s, height=h, dxfattribs={'layer': lay, 'style': style, 'rotation': rot})
    t.set_placement(p, align=align)
    return t


def MT(sp, s, p, h, w, lay, style='R01-TXT', attach=1):
    mt = sp.add_mtext(s, dxfattribs={'layer': lay, 'style': style, 'char_height': h,
                                      'width': w, 'attachment_point': attach})
    mt.set_location(p)
    return mt


def PL(sp, pts, lay, closed=False, lw=None, ltype=None):
    a = {'layer': lay}
    if ltype:
        a['linetype'] = ltype
    e = sp.add_lwpolyline(pts, close=closed, dxfattribs=a)
    if lw is not None:
        e.dxf.const_width = lw
    return e


def arrow(sp, tip, frm, size, lay):
    v = (Vec2(tip) - Vec2(frm)).normalize()
    n = v.orthogonal()
    b = Vec2(tip) - v * size
    p1, p2 = b + n * size * 0.3, b - n * size * 0.3
    sp.add_solid([tip, p1, p2], dxfattribs={'layer': lay})


def leader(sp, pts, lay, size, dot=False):
    PL(sp, pts, lay)
    if dot:
        sp.add_circle(pts[0], size * 0.25, dxfattribs={'layer': lay})
        h = sp.add_hatch(dxfattribs={'layer': lay}); h.paths.add_edge_path().add_arc(pts[0], size * 0.25, 0, 360)
    else:
        arrow(sp, pts[0], pts[1], size, lay)


def tag(sp, code, p, h, lay):
    """material key tag: rounded box with code"""
    w, hh = h * 2.6, h * 1.6
    x, y = p
    PL(sp, [(x - w / 2, y - hh / 2), (x + w / 2, y - hh / 2), (x + w / 2, y + hh / 2), (x - w / 2, y + hh / 2)], lay, True)
    T(sp, code, (x, y), h, lay, TA.MIDDLE_CENTER, 'R01-TXTB')
    return w, hh


def bubble(sp, letter, ref, p, r, lay):
    sp.add_circle(p, r, dxfattribs={'layer': lay})
    sp.add_line((p[0] - r, p[1]), (p[0] + r, p[1]), dxfattribs={'layer': lay})
    T(sp, letter, (p[0], p[1] + r * 0.45), r * 0.6, lay, TA.MIDDLE_CENTER, 'R01-TXTB')
    T(sp, ref, (p[0], p[1] - r * 0.45), r * 0.36, lay, TA.MIDDLE_CENTER)


def vdim(sp, x, y0, y1, ds, offset=0.0, text=None, side=1):
    base = (x + offset * side, (y0 + y1) / 2)
    o = {}
    dim = sp.add_linear_dim(base=base, p1=(x, y0), p2=(x, y1), angle=90, dimstyle=ds,
                            dxfattribs={'layer': sp_layer}, override=o, text=text or '<>')
    dim.render()
    return dim


def hdim(sp, y, x0, x1, ds, offset=0.0, text=None):
    dim = sp.add_linear_dim(base=((x0 + x1) / 2, y + offset), p1=(x0, y), p2=(x1, y), angle=0,
                            dimstyle=ds, dxfattribs={'layer': sp_layer}, text=text or '<>')
    dim.render()
    return dim


def hatch_poly(sp, pts, lay, pattern='SOLID', scale=1.0, angle=0, color=None):
    h = sp.add_hatch(dxfattribs={'layer': lay})
    if color is not None:
        h.dxf.color = color
    if pattern == 'SOLID':
        h.set_solid_fill(color=color if color is not None else 256)
    else:
        h.set_pattern_fill(pattern, scale=scale, angle=angle, color=color if color is not None else 256)
    h.paths.add_polyline_path(pts, is_closed=True)
    return h


from ezdxf import bbox as _bbox
BANDS = [(-122.45, -119.75, -113.66, -113.585), (-122.42, -122.325, -113.66, -112.28), (-122.45, -120.55, -112.365, -112.28),
         (-115.70, -113.98, -113.66, -113.585), (-115.67, -115.565, -113.66, -112.28), (-115.70, -113.98, -112.365, -112.28),
         (-114.09, -113.995, -113.66, -112.28)]
def remove_plan_rail_leftovers():
    n = 0
    for e in list(m):
        if e.dxf.layer != '0' or e.dxftype() not in ('LWPOLYLINE', 'LINE', 'CIRCLE', 'ARC', 'HATCH', 'POLYLINE'):
            continue
        try:
            bb = _bbox.extents([e], fast=True)
        except Exception:
            continue
        if not bb.has_data:
            continue
        bands = BANDS + ([(-122.45, -119.75, -113.66, -113.55), (-115.70, -113.98, -113.66, -113.55)] if e.dxftype() == 'CIRCLE' else [])
        for x0, x1, y0, y1 in bands:
            if bb.extmin.x >= x0 and bb.extmax.x <= x1 and bb.extmin.y >= y0 and bb.extmax.y <= y1:
                m.delete_entity(e); n += 1
                break
    return n
# ------------------------------------------------------------------ 1. remove railing (comment 1)
RAIL = """2E248 2E2DB 2EE94 3475B 34763 3477E 2E2BA 2E2DA 2EE93 3475A 34762 3477D
2E292 2E294 2E2DC 2E2DD 2EE95 2EE96 3475C 3475D 34764 34765 3477F 34780
2E2E2 2E2E3 2E2E4 2EF6C 2EF6E 3476A 3476C 34785 34788 34786 34787 33AC0 33AC1 33AC2 33ACF
2E2E6 2E2E7 2E2F8 2E2F9 34851 34853 34854 34855 34856 34857 34858 34859 3485A 3485B 3485C 3485D 3485E 3485F 34860 34861
371D3 371DC 3722C 38F57 38F58 38F59 390EC 36983 36987 2E265 34789""".split()
RAIL += ['%X' % i for i in range(0x33AC3, 0x33AD4)]          # glass spigots on cut treads (post bases)
RAIL += ['2DEF5']
RAIL += '38F6B 38F6C 38F77 38F78 38F7B 38F7C 39115 39116 39119 3911A 3911D 3911E 39147 39148'.split()   # railing posts round the F.F void (plan)
RAIL += ['2DEA6', '2DEA3']                                      # F.F side flight: 0.138 text ran into 0.17 below it; 0.17 sat on number 32 (riser 0.17 kept once)                                               # riser 0.17 at step 1 -> room for junction bubble A (riser in note 5 + det. A)
gone = 0
for h in RAIL:
    e = d.entitydb.get(h)
    if e is not None and e.is_alive:
        m.delete_entity(e); gone += 1
print('railing entities removed:', gone, '/', len(RAIL))

print('plan leftovers removed:', remove_plan_rail_leftovers())
# railing post bases / spigots left in the section (3 small stacked rectangles per post)
from ezdxf import bbox as _bx
SPIG = [(0.011, 0.082), (0.027, 0.019), (0.036, 0.013), (0.055, 0.019), (0.072, 0.013)]
nsp = 0
for e in list(m.query('LWPOLYLINE')):
    if e.dxf.layer != '0': continue
    b = _bx.extents([e], fast=True)
    if not b.has_data: continue
    x0, y0 = b.extmin.x + 120.70, b.extmin.y + 108.28
    if -0.5 < x0 < 4 and 0 < y0 < 8.5 and any(abs(b.size.x - a) < 0.003 and abs(b.size.y - c) < 0.003 for a, c in SPIG):
        m.delete_entity(e); nsp += 1
print('railing post bases removed (section):', nsp)
# ------------------------------------------------------------------ 2. section additions
sp_layer = 'A-ANNO-HDRM'
TH = 0.075     # section text height (≈1.4mm @ ~1:53)

# nosing points (ARC centres) per flight, from drawing
SHIFT = 1.16
F1 = [(-117.1849 - SHIFT - 0.29 * i, 0.603 + 0.17 * i) for i in range(5)]   # steps 1-5 (cut), then winders 6-8
F2 = [(-119.5385 + 0.29 * i, 2.983 + 0.17 * i) for i in range(6)] + [(-118.0885, 3.843)]   # 14-20 (beyond)
F4 = [(-119.616 + 0.29 * i, 6.213 + 0.17 * i) for i in range(6)] + [(-117.876, 7.243)]     # 35-40 (beyond)

# raked skirting (beyond, on far wall) 0.10 above nosing line
for F, l0, l1 in [(F2, 2.83, 3.85), (F4, 6.06, 7.25)]:
    (xa, la), (xb, lb) = F[0], F[-1]
    pts = [(xa - 0.35, Y(l0 + 0.10)), (xa - 0.153 * 0.29 / 0.17 + 0.0, Y(l0 + 0.10))]
    pts = [(xa - 0.35, Y(l0 + 0.10)), (xa - (la - l0) * 0.29 / 0.17, Y(l0 + 0.10)),
           (xb, Y(lb + 0.10)), (xb + 0.30, Y(l1 + 0.10))]
    PL(m, pts, 'A-FLOR-SKRT')

# material tags in section
def stag(code, tip, at, dot=True):
    w, hh = tag(m, code, at, TH, 'A-ANNO-MATL')
    # leader from tip to nearest box edge (left/right)
    ex = at[0] - w / 2 if tip[0] < at[0] else at[0] + w / 2
    leader(m, [tip, (ex, at[1])], 'A-ANNO-MATL', 0.06, dot)

stag('M1', (-118.37, Y(0.62)), (-118.25, Y(1.30)))                                   # tread of step 1 (GF flight)
stag('M1', (F4[3][0] + 0.12, Y(F4[3][1] + 0.005)), (-118.20, Y(6.42)))            # roof flight
stag('M2', (F2[2][0] + 0.15, Y(F2[2][1] + 0.10 + 0.088)), (-119.05, Y(3.85)))       # skirting 14-20
stag('M2', (F4[1][0] + 0.10, Y(F4[1][1] + 0.10 + 0.06)), (-119.85, Y(6.70)))       # skirting 35-40
stag('M3', (-116.75, Y(0.45)), (-116.45, Y(0.68)))                                  # GF porcelain
stag('M3', (-117.30, Y(3.85)), (-116.95, Y(4.10)))                                  # FF porcelain
stag('M6', (-117.40, Y(3.2715)), (-117.05, Y(2.95)))                                # GF ceiling / bulkhead
stag('M6', (-117.20, Y(6.7515)), (-116.85, Y(6.50)))                                # roof ceiling C-02
stag('M5', (-120.47, Y(7.75)), (-120.15, Y(7.75)))                                  # wall

# junction bubbles in section
for letter, tip, at in [('A', (-118.33, Y(0.47)), (-117.95, Y(1.10))),
                        ('B', (-117.95, Y(3.87)), (-116.66, Y(4.75))),
                        ('C', (-117.75, Y(7.27)), (-118.40, Y(7.85)))]:
    m.add_circle(tip, 0.07, dxfattribs={'layer': 'A-ANNO-DETL'})
    bubble(m, letter, 'SH-02', at, 0.11, 'A-ANNO-DETL')
    v = (Vec2(at) - Vec2(tip)).normalize()
    m.add_line(Vec2(tip) + v * 0.07, Vec2(at) - v * 0.11, dxfattribs={'layer': 'A-ANNO-DETL'})

# headroom (comment 5) – vertical clear height from the top of the tread at the nosing (pitch line)
slope = 0.17 / 0.29
nos = lambda x: 0.6028 + 0.0086 + (F1[0][0] - x) * slope      # top of tread at nosing, GF flight 1-5
soff = lambda x: 3.658 + (-118.387 - x) * 0.6214                # soffit of F.F flight 21-25 (line 2EE35)
HR = []
x1 = -118.63                                                     # at nosing of step 2 (clear of numbers 1/2 and the cabinet)
HR.append(('GF FLIGHT 1-5 UNDER SOFFIT OF FLIGHT 21-25', soff(x1) - nos(x1)))
vdim(m, x1, Y(nos(x1)), Y(soff(x1)), DS_SEC, 0.0, text='<> HEADROOM')
HR.append(('GF WINDERS 6-7 UNDER F.F LANDING (+5.04)', 4.62 - 1.64))
xw = -120.05                                                     # winder 8 (+1.81) under F.F landing soffit +4.62
HR.append(('GF WINDER 8 UNDER F.F LANDING (+5.04)', 4.62 - 1.81))
vdim(m, xw, Y(1.81), Y(4.62), DS_SEC, 0.0, text='<> MIN. HEADROOM')
H3 = 6.7515 - 3.85
vdim(m, -117.80, Y(3.85), Y(6.7515), DS_SEC, 0.0, text='<> CLEAR HEIGHT')
HR.append(('ROOF CEILING C-02 OVER F.F LANDING', H3))
print('headroom:', [(l, round(h, 3)) for l, h in HR])
hmin = min(h for _, h in HR[:3])

# ------------------------------------------------------------------ 3. plans: junction lines + tags (comment 4)
PH = 0.07
JUNC = [('A', -121.160, -114.715, -113.565, (-120.78, -113.88)),
        ('B', -120.560, -112.370, -111.220, (-120.05, -112.12)),
        ('A', -114.138, -114.715, -113.565, (-113.78, -113.85)),
        ('C', -114.018, -112.373, -111.220, (-113.62, -112.10))]
for letter, x, y0, y1, at in JUNC:
    PL(m, [(x, y0), (x, y1)], 'A-FLOR-JUNC', lw=0.025)
    bubble(m, letter, 'SH-02', at, 0.09, 'A-ANNO-DETL')
    tip = (x + 0.02, (y0 + y1) / 2)
    v = (Vec2(at) - Vec2(tip)).normalize()
    leader(m, [tip, Vec2(at) - v * 0.09], 'A-ANNO-DETL', 0.05)
# material tags in plans
for code, p in [('M1', (-121.75, -113.40)), ('M1', (-121.50, -112.62)), ('M3', (-119.45, -114.50)),
                ('M3', (-120.15, -111.42)), ('M1', (-115.10, -113.40)), ('M1', (-115.00, -112.62)),
                ('M3', (-113.45, -113.45)), ('M3', (-113.60, -111.42))]:
    tag(m, code, p, PH, 'A-ANNO-MATL')

# ------------------------------------------------------------------ 4. title block + notes
def set_mtext(h, s):
    e = d.entitydb.get(h); e.text = s
set_mtext('3EDF', 'R - SH - JA - ARCH - 005- R01')
set_mtext('3F1D', 'SHOP  DRAWING')
set_mtext('5342', '21- DEC , 2026')
for h in ['3EEC', '3EED', '3EEE', '3EEF', '3EF0', '3EF1', '3EF2', '3EF3', '3EF4', '3EF5', '3EF6', '3EF7', '3EF8', '3EF9'] + \
         ['%X' % i for i in range(0x3EFA, 0x3F1B)]:
    e = d.entitydb.get(h)
    if e is not None and e.is_alive:
        m.delete_entity(e)
NOTES = [
    "GENERAL NOTES (ARCHITECTURAL):",
    "1. ALL DIMENSIONS ARE IN METERS AND ALL LEVELS ARE FINISHED LEVELS IN METERS, U.O.N.",
    "2. THIS SUBMITTAL COVERS STAIRCASE MARBLE WORKS ONLY (TREADS, RISERS, LANDINGS & SKIRTING).",
    "3. RAILING / HANDRAIL IS NOT PART OF THIS SUBMITTAL - REFER TO SEPARATE RAILING SHOP DRAWING SUBMITTAL.",
    "4. STAIR FINISH: BLACK MARQUINA MARBLE (FF9) AS PER TENDER ROOM FINISHES SCHEDULE. TREAD 30mm, RISER 20mm, SKIRTING 20x100mm. SAMPLE TO BE APPROVED BEFORE ORDER.",
    "5. RISER 0.17 / GOING 0.29 TYPICAL FOR ALL FLIGHTS. TREAD 0.32 INCL. 10mm NOSING. 20 RISERS PER FLOOR. G.F CORNERS ARE WINDERS (3 NOS. EACH) IN MARBLE.",
    "6. ADJACENT FLOORS: LIGHT GREY PORCELAIN 60x60 (FF7) WITH PORCELAIN SKIRTING 10x60. MARBLE / PORCELAIN JUNCTIONS AS PER DETAILS A & B - SH-02.",
    f"7. MIN. CLEAR HEADROOM = {hmin:.2f} m (MEASURED VERTICALLY FROM PITCH LINE) >= 2.03 m REQUIRED BY SBC 201.",
    "8. WALLS: WHITE PLASTIC PAINT ON PLASTER. CEILINGS: GYPSUM BOARD + PLASTIC PAINT.",
    "9. ALL LEVELS AND DIMENSIONS TO BE VERIFIED ON SITE BEFORE CUTTING MARBLE.",
    "10. REV.01 - 21 DEC 2026: REVISED AS PER CONSULTANT COMMENTS ON SUBMITTAL R-482-JA-SD-ARC-0055-00 (CODE C).",
]
MT(m, "\\P".join(NOTES), (139.56, 79.90), 0.105, 4.05, 'A-ANNO-NOTE')

# ------------------------------------------------------------------ 5. legend / finishes table (sheet 1 bottom-left)
OL = Vec2(1000, 1000)
def P(x, y, o=OL): return (o.x + x, o.y + y)
# area 25.2 x 12.8 (viewport scale 0.1 paper/model)
TT = 0.24
T(m, 'STAIRCASE FINISHES SCHEDULE  (REF. TENDER ROOM FINISHES SCHEDULE)', P(0.3, 12.25), 0.40, 'A-ANNO-TABL', TA.MIDDLE_LEFT, 'R01-TXTB')
cols = [0.3, 1.3, 7.0, 15.4, 20.2, 25.0]
heads = ['TAG', 'ELEMENT', 'MATERIAL / SPECIFICATION', 'THICKNESS / SIZE', 'TENDER REF.']
rows = [
    ['M1', 'TREADS, RISERS & LANDINGS', 'BLACK MARQUINA MARBLE, POLISHED', 'TREAD 30 / RISER 20mm', 'FF9'],
    ['M2', 'STAIR SKIRTING (RAKED)', 'BLACK MARQUINA MARBLE, RAKED', '20 x 100mm', 'SCHEDULE'],
    ['M3', 'LOBBY FLOORS GF / FF / ROOF', 'LIGHT GREY PORCELAIN TILES', '60 x 60cm', 'FF7'],
    ['M4', 'SKIRTING AT LOBBY FLOORS', 'LIGHT GREY PORCELAIN TILES', '10 x 60cm', 'SCHEDULE'],
    ['M5', 'STAIR WALLS', 'WHITE PLASTIC PAINT ON CEMENT PLASTER', '-', 'SCHEDULE'],
    ['M6', 'CEILINGS / BULKHEADS', 'GYPSUM BOARD + WHITE PLASTIC PAINT', '-', 'SCHEDULE'],
]
ytop, rh = 11.8, 0.62
nrow = len(rows) + 1
for i in range(nrow + 1):
    y = ytop - i * rh
    m.add_line(P(cols[0], y), P(cols[-1], y), dxfattribs={'layer': 'A-ANNO-TABL'})
for x in cols:
    m.add_line(P(x, ytop), P(x, ytop - nrow * rh), dxfattribs={'layer': 'A-ANNO-TABL'})
for j, hd in enumerate(heads):
    T(m, hd, P(cols[j] + 0.15, ytop - rh / 2), TT, 'A-ANNO-TABL', TA.MIDDLE_LEFT, 'R01-TXTB')
for i, r in enumerate(rows):
    for j, c in enumerate(r):
        T(m, c, P(cols[j] + 0.15, ytop - (i + 1.5) * rh), TT, 'A-ANNO-TABL',
          TA.MIDDLE_LEFT, 'R01-TXTB' if j == 0 else 'R01-TXT')
# headroom table
yh = ytop - nrow * rh - 0.55
T(m, 'HEADROOM CHECK  (CLEAR HEIGHT FROM PITCH LINE - SBC 201 MIN. 2.03 m)', P(0.3, yh), 0.32, 'A-ANNO-TABL', TA.MIDDLE_LEFT, 'R01-TXTB')
hcols = [0.3, 11.0, 14.5, 18.0, 25.0]
hrows = [['LOCATION', 'CLEAR HEIGHT', 'REQUIRED', 'STATUS'],
         [HR[0][0], f'{HR[0][1]:.2f} m', '2.03 m', 'OK'],
         [HR[1][0], f'{HR[1][1]:.2f} m', '2.03 m', 'OK'],
         [HR[2][0], f'{HR[2][1]:.2f} m', '2.03 m', 'OK - GOVERNING'],
         [HR[3][0], f'{HR[3][1]:.2f} m', '2.03 m', 'OK'],
         ['ROOF FLIGHT (35-40) UNDER UPPER ROOF', 'TBC', '2.03 m', 'UPPER ROOF NOT IN SD - TBC']]
yt = yh - 0.35
for i in range(len(hrows) + 1):
    m.add_line(P(hcols[0], yt - i * rh), P(hcols[-1], yt - i * rh), dxfattribs={'layer': 'A-ANNO-TABL'})
for x in hcols:
    m.add_line(P(x, yt), P(x, yt - len(hrows) * rh), dxfattribs={'layer': 'A-ANNO-TABL'})
for i, r in enumerate(hrows):
    for j, c in enumerate(r):
        T(m, c, P(hcols[j] + 0.15, yt - (i + 0.5) * rh), TT, 'A-ANNO-TABL', TA.MIDDLE_LEFT, 'R01-TXTB' if i == 0 else 'R01-TXT')
# railing note box
yb = yt - len(hrows) * rh - 0.25
PL(m, [P(0.3, yb), P(25.0, yb), P(25.0, yb - 0.85), P(0.3, yb - 0.85)], 'A-ANNO-TABL', True)
T(m, 'RAILING / HANDRAIL: NOT PART OF THIS SUBMITTAL - SUBMITTED SEPARATELY',
  P(0.5, yb - 0.425), 0.30, 'A-ANNO-TABL', TA.MIDDLE_LEFT, 'R01-TXTB')
print('legend bottom y (rel):', yb - 0.85)

# ------------------------------------------------------------------ 6. sheet 1 paper-space changes
L1 = d.layouts.get('con dim stairse')
for e in list(L1):
    if e.dxftype() == 'VIEWPORT' and e.dxf.handle in ('39209', '39213'):
        L1.delete_entity(e)
    if e.dxftype() == 'MTEXT' and 'STAIRCASE' in e.text:
        short = e.dxf.insert.x > 7.4
        e.text = e.text.replace('STAIRCASE DETAILS - GROUND FLOOR TO ROOF',
                                'STAIRCASE MARBLE DETAILS - GF TO ROOF' if short else 'STAIRCASE MARBLE TILES DETAILS - GROUND FLOOR TO ROOF')
VPX0, VPX1, VPY0, VPY1 = 2.41, 4.92, 2.66, 3.94
vw, vh = VPX1 - VPX0, VPY1 - VPY0
sc = 0.1
vp = L1.add_viewport(center=((VPX0 + VPX1) / 2, (VPY0 + VPY1) / 2), size=(vw, vh),
                     view_center_point=P(0.3 + vw / sc / 2 - 0.05, 12.75 - vh / sc / 2), view_height=vh / sc)
vp.dxf.status = 7

# ------------------------------------------------------------------ 7. SH-02 details (model area)
O2 = Vec2(1000, 1030)
DT = 0.020     # detail text height (2mm @1:10)
CONC = ('AR-CONC', 0.02)
SAND = ('AR-SAND', 0.02)
MORT = ('ANSI31', 0.03)
PORC = ('ANSI37', 0.05)
MRBL = ('ANSI33', 0.02)
PLST = ('AR-SAND', 0.01)
HID = 'HIDDEN' if 'HIDDEN' in d.linetypes else None
sp_layer = 'A-ANNO-NOTE'


def fill(pts, pat, lay='A-DETL-MED'):
    PL(m, pts, lay, True)
    hatch_poly(m, pts, 'A-DETL-HATC' if pat is not MRBL else 'A-DETL-MRBL', *pat)


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def note(s, tip, at, align=TA.MIDDLE_LEFT, h=DT):
    T(m, s, at, h, 'A-ANNO-NOTE', align)
    ex = at[0] - 0.008 if align == TA.MIDDLE_LEFT else at[0] + 0.008
    leader(m, [tip, (ex, at[1])], 'A-ANNO-NOTE', 0.012, dot=True)


def title(letter, s, scale, at):
    bubble(m, letter, 'SH-02', at, 0.05, 'A-ANNO-DETL')
    T(m, s, (at[0] + 0.075, at[1] + 0.012), 0.028, 'A-ANNO-DETL', TA.MIDDLE_LEFT, 'R01-TXTB')
    T(m, scale, (at[0] + 0.075, at[1] - 0.025), 0.020, 'A-ANNO-DETL', TA.MIDDLE_LEFT)


def frame(o, k=1.0):
    X = lambda x: o[0] + x * k
    Yl = lambda y: o[1] + y * k
    P_ = lambda x, y: (X(x), Yl(y))
    R_ = lambda x0, y0, x1, y1: rect(X(x0), Yl(y0), X(x1), Yl(y1))
    return X, Yl, P_, R_


# ---------------- DETAIL A : start of flight (true size, 1:10)
X, Yl, P_, R_ = frame((O2.x + 0.62, O2.y + 1.20))
fill([P_(-0.50, -0.10), P_(0.02, -0.10), P_(0.02, 0.138), P_(0.31, 0.138), P_(0.31, 0.308), P_(0.60, 0.308),
      P_(0.60, 0.05), P_(0.33, -0.22), P_(-0.50, -0.22)], CONC, 'A-DETL-HEVY')
fill(R_(-0.50, -0.10, -0.003, -0.04), SAND, 'A-DETL-THIN')
fill(R_(-0.50, -0.04, -0.003, -0.01), MORT, 'A-DETL-THIN')
fill(R_(-0.50, -0.01, -0.003, 0.0), PORC)
fill(R_(0.0, 0.0, 0.02, 0.138), MRBL)           # riser 1
fill(R_(-0.01, 0.14, 0.31, 0.17), MRBL)          # tread 1
fill(R_(0.29, 0.17, 0.31, 0.308), MRBL)          # riser 2
fill(R_(0.28, 0.31, 0.60, 0.34), MRBL)           # tread 2
PL(m, [P_(-0.50, 0.10), P_(-0.003, 0.10), P_(-0.003, 0.0)], 'A-DETL-THIN', ltype=HID)     # porcelain skirting beyond
PL(m, [P_(0.0, 0.17), P_(0.0, 0.276), P_(0.30, 0.452)], 'A-FLOR-SKRT', ltype=HID)       # marble skirting beyond
m.add_circle(P_(-0.0015, 0.0), 0.03, dxfattribs={'layer': 'A-ANNO-DETL'})
hdim(m, Yl(0.48), X(-0.01), X(0.28), DS_D10, 0.0, text='<> GOING')
hdim(m, Yl(0.48), X(0.28), X(0.60), DS_D10, 0.0, text='<> TREAD')
vdim(m, X(0.60), Yl(0.17), Yl(0.34), DS_D10, 0.09)
vdim(m, X(-0.50), Yl(-0.10), Yl(0.0), DS_D10, -0.05)
T(m, 'F.F.L +0.45 (G.F) / +3.85 (F.F)', P_(-0.49, 0.025), DT * 0.9, 'A-ANNO-NOTE')
for i, (s, tip) in enumerate([('SAND FILL 60mm', P_(-0.41, -0.07)),
                              ('CEMENT MORTAR 30mm', P_(-0.33, -0.025)),
                              ('PORCELAIN 60x60 (M3) 10mm', P_(-0.25, -0.005)),
                              ('PORC. SKIRTING (M4) - BEYOND', P_(-0.20, 0.10)),
                              ('3mm JOINT - BLACK SEALANT', P_(-0.002, 0.004))]):
    note(s, tip, P_(-0.06, 0.45 - i * 0.065), TA.MIDDLE_RIGHT)
for i, (s, tip) in enumerate([('MARBLE SKIRTING (M2) - BEYOND', P_(0.25, 0.423)),
                              ('MARBLE TREAD 30mm (M1)', P_(0.50, 0.325)),
                              ('10mm NOSING, ROUNDED EDGE', P_(0.28, 0.325)),
                              ('MARBLE RISER 20mm (M1)', P_(0.30, 0.25)),
                              ('ADHESIVE BED (32mm ZONE)', P_(0.45, 0.139)),
                              ('RC STAIR / SLAB (STRUCTURE)', P_(0.40, -0.05))]):
    note(s, tip, P_(0.72, 0.45 - i * 0.07))
title('A', 'START OF FLIGHT - MARBLE / PORCELAIN JUNCTION', 'SCALE 1:10  -  AT G.F +0.45 (STEP 1) & F.F +3.85 (STEP 21)', P_(-0.55, -0.29))

# ---------------- DETAIL B : top of flight (true size, 1:10)
X, Yl, P_, R_ = frame((O2.x + 2.55, O2.y + 1.48))
fill([P_(-0.29, -0.10), P_(0.45, -0.10), P_(0.45, -0.33), P_(-0.25, -0.33), P_(-0.65, -0.564), P_(-0.65, -0.372),
      P_(-0.58, -0.372), P_(-0.58, -0.202), P_(-0.29, -0.202)], CONC, 'A-DETL-HEVY')
fill(R_(-0.32, -0.03, 0.0, 0.0), MRBL)           # last tread, flush with FFL
fill(R_(-0.31, -0.17, -0.29, -0.03), MRBL)       # riser
fill(R_(-0.61, -0.20, -0.29, -0.17), MRBL)       # tread below
fill(R_(-0.60, -0.34, -0.58, -0.20), MRBL)       # riser below
fill(R_(-0.29, -0.10, -0.003, -0.03), MORT, 'A-DETL-THIN')
fill(R_(0.003, -0.10, 0.45, -0.04), SAND, 'A-DETL-THIN')
fill(R_(0.003, -0.04, 0.45, -0.01), MORT, 'A-DETL-THIN')
fill(R_(0.003, -0.01, 0.45, 0.0), PORC)
PL(m, [P_(-0.65, 0.10 - 0.33 * slope), P_(-0.32, 0.10), P_(0.0, 0.10), P_(0.0, 0.0)], 'A-FLOR-SKRT', ltype=HID)
PL(m, [P_(0.003, 0.10), P_(0.45, 0.10)], 'A-DETL-THIN', ltype=HID)
m.add_circle(P_(0.0015, 0.0), 0.03, dxfattribs={'layer': 'A-ANNO-DETL'})
hdim(m, Yl(0.20), X(-0.32), X(0.0), DS_D10, 0.0)
vdim(m, X(0.45), Yl(-0.10), Yl(0.0), DS_D10, 0.05)
vdim(m, X(-0.61), Yl(-0.17), Yl(0.0), DS_D10, -0.10)
T(m, 'F.F.L +3.85 / +7.25', P_(0.20, 0.025), DT * 0.9, 'A-ANNO-NOTE')
for i, (s, tip) in enumerate([('SKIRTINGS M2 / M4 MEET HERE - BEYOND', P_(0.0, 0.07)),
                              ('3mm JOINT - BLACK SEALANT', P_(0.002, 0.004)),
                              ('PORCELAIN 60x60 (M3) 10mm', P_(0.25, -0.005)),
                              ('MARBLE ENDS AT BACK OF LAST TREAD', P_(-0.06, -0.012)),
                              ('MORTAR 30mm + SAND FILL 60mm', P_(0.33, -0.05)),
                              ('MORTAR BED UNDER LAST TREAD', P_(-0.15, -0.07)),
                              ('RC SLAB T.O.S = F.F.L - 0.10', P_(0.30, -0.22))]):
    note(s, tip, P_(0.52, 0.17 - i * 0.075))
T(m, 'LAST TREAD (0.32) IN MARBLE, FLUSH WITH F.F.L', P_(-0.32, 0.29), DT, 'A-ANNO-NOTE')
title('B', 'TOP OF FLIGHT - MARBLE / PORCELAIN JUNCTION', 'SCALE 1:10  -  AT F.F +3.85 (STEP 20) & ROOF +7.25 (STEP 40)', P_(-0.10, -0.45))

# ---------------- DETAIL C : skirting section (drawn x2 -> 1:5)
X, Yl, P_, R_ = frame((O2.x + 0.38, O2.y + 0.30), 2.0)
fill(R_(-0.12, -0.05, -0.02, 0.24), ('ANSI31', 0.08), 'A-DETL-HEVY')
fill(R_(-0.02, 0.10, 0.0, 0.24), PLST, 'A-DETL-THIN')
fill(R_(-0.017, 0.0, 0.003, 0.10), MRBL)
fill(R_(-0.02, -0.03, 0.20, 0.0), MRBL)
fill(R_(-0.02, -0.05, 0.20, -0.032), CONC, 'A-DETL-HEVY')
vdim(m, X(0.003), Yl(0.0), Yl(0.10), DS_D5, 0.10)
hdim(m, Yl(0.10), X(-0.017), X(0.003), DS_D5, 0.0)
vdim(m, X(0.20), Yl(-0.03), Yl(0.0), DS_D5, 0.06)
for i, (s, tip) in enumerate([('PLASTER + WHITE PLASTIC PAINT (M5)', P_(-0.01, 0.20)),
                              ('FACE 3mm PROUD OF PLASTER', P_(0.003, 0.11)),
                              ('TOP EDGE ROUNDED, FIXED WITH ADHESIVE', P_(-0.007, 0.098)),
                              ('BLACK MARQUINA SKIRTING 20x100 (M2)', P_(-0.007, 0.06)),
                              ('MARBLE TREAD 30mm (M1)', P_(0.15, -0.015)),
                              ('RC STAIR', P_(0.17, -0.042))]):
    note(s, tip, (O2.x + 0.83, O2.y + 0.76 - i * 0.07))
title('C', 'MARBLE SKIRTING SECTION - TYP.', 'SCALE 1:5', (O2.x + 0.08, O2.y + 0.09))

# ---------------- DETAIL D : skirting elevation along flight (1:10)
X, Yl, P_, R_ = frame((O2.x + 1.92, O2.y + 0.24))
prof = [P_(-0.35, 0), P_(0, 0), P_(0, 0.17), P_(0.29, 0.17), P_(0.29, 0.34), P_(0.75, 0.34)]
PL(m, prof, 'A-DETL-MED')
fill([P_(0.0, 0.17), P_(0.0, 0.276), P_(0.28, 0.44), P_(0.75, 0.44), P_(0.75, 0.34),
      P_(0.29, 0.34), P_(0.29, 0.17)], MRBL, 'A-FLOR-SKRT')
fill(R_(-0.35, 0.0, -0.003, 0.10), PORC, 'A-DETL-THIN')
PL(m, [P_(-0.01, 0.17), P_(0.28, 0.34)], 'A-DETL-THIN', ltype=HID)
vdim(m, X(0.60), Yl(0.34), Yl(0.44), DS_D10, 0.05)
# labels placed next to what they point at: no leader crosses another leader or a label
note('MARBLE SKIRTING (M2), RAKED, TOP 0.10 ABOVE NOSINGS', P_(0.20, 0.276 + 0.20 * slope), P_(0.13, 0.56))
note('BOTTOM EDGE CUT TO STEP PROFILE', P_(0.29, 0.26), P_(0.37, 0.26))
note('JOINT AT FACE OF 1st RISER (DET. A)', P_(-0.002, 0.095), P_(-0.38, 0.12), TA.MIDDLE_RIGHT)
note('PORCELAIN SKIRTING 10x60 (M4), HEIGHT 0.10', P_(-0.30, 0.04), P_(-0.38, 0.03), TA.MIDDLE_RIGHT)
T(m, 'SAME ARRANGEMENT AT TOP OF FLIGHTS AND AT LANDINGS', P_(-0.35, -0.06), DT * 0.9, 'A-ANNO-NOTE')
title('D', 'SKIRTING ELEVATION ALONG FLIGHT - TYP.', 'SCALE 1:10', (O2.x + 1.53, O2.y + 0.07))

# ---------------- LEGEND
lx, ly = O2.x + 3.03, O2.y + 0.86
T(m, 'LEGEND', (lx, ly), 0.026, 'A-ANNO-DETL', TA.MIDDLE_LEFT, 'R01-TXTB')
for i, (s, pat) in enumerate([('BLACK MARQUINA MARBLE (M1/M2)', MRBL), ('LIGHT GREY PORCELAIN (M3/M4)', PORC),
                              ('CEMENT MORTAR / ADHESIVE', MORT), ('SAND FILL', SAND), ('RC CONCRETE', CONC),
                              ('PLASTER', PLST)]):
    y = ly - 0.08 - i * 0.075
    fill(rect(lx, y - 0.025, lx + 0.09, y + 0.025), pat, 'A-DETL-THIN')
    T(m, s, (lx + 0.11, y), DT * 0.85, 'A-ANNO-NOTE')
y = ly - 0.08 - 6 * 0.075
PL(m, [(lx, y), (lx + 0.09, y)], 'A-FLOR-SKRT', ltype=HID)
T(m, 'SKIRTING BEYOND', (lx + 0.11, y), DT * 0.85, 'A-ANNO-NOTE')
m.add_circle((lx + 0.045, y - 0.075), 0.025, dxfattribs={'layer': 'A-ANNO-DETL'})
T(m, 'MARBLE / PORCELAIN JOINT', (lx + 0.11, y - 0.075), DT * 0.85, 'A-ANNO-NOTE')

# ------------------------------------------------------------------ 8. SH-02 layout
L2 = d.layouts.new('SH-02 STAIR DETAILS')
src = L1.dxf_layout.dxf
for k in ['plot_configuration_file', 'paper_size', 'left_margin', 'bottom_margin', 'right_margin', 'top_margin',
          'paper_width', 'paper_height', 'plot_origin_x_offset', 'plot_origin_y_offset', 'plot_window_x1',
          'plot_window_y1', 'plot_window_x2', 'plot_window_y2', 'scale_numerator', 'scale_denominator',
          'plot_layout_flags', 'plot_paper_units', 'plot_rotation', 'plot_type', 'current_style_sheet',
          'standard_scale_type', 'unit_factor', 'paper_image_origin_x', 'paper_image_origin_y', 'limmin', 'limmax',
          'extmin', 'extmax']:
    if src.hasattr(k):
        L2.dxf_layout.dxf.set(k, src.get(k))
L2.reset_main_viewport(center=(5.383937, 3.907526), size=(10.214434, 5.141369))
# frame
PL(L2, [(2.390311, 5.228), (8.150594, 5.228), (8.150594, 2.645712), (2.390311, 2.645712)], '0', True)
# copy title block (model) to offset and edit
TBO = Vec2(0, 60)
for e in list(m):
    if e.dxftype() in ('VIEWPORT',):
        continue
    try:
        from ezdxf import bbox as _bb
        b = _bb.extents([e], fast=True)
    except Exception:
        continue
    if not b.has_data:
        continue
    ip = e.dxf.insert if e.dxftype() in ('MTEXT', 'TEXT', 'INSERT') else None
    inside = (b.extmin.x > 138.55 and b.extmax.x < 144.65 and b.extmin.y > 53.25 and b.extmax.y < 80.15) or \
             (ip is not None and 138.55 < ip.x < 144.65 and 53.25 < ip.y < 80.15)
    if inside:
        if e.dxf.layer in ('A-ANNO-NOTE',) or (e.dxftype() == 'MTEXT' and e.dxf.layer == 'S-ANNO-NOTE'):
            continue
        c = e.copy(); c.translate(TBO.x, TBO.y, 0); m.add_entity(c)
        if c.dxftype() == 'MTEXT':
            if 'R01' in c.text and 'ARCH' in c.text:
                c.text = 'R-SH-JA-ARCH-005-R01 (SH 2/2)'
MT(m, "\\P".join(["NOTES:",
                  "1. ALL DIMENSIONS IN METERS U.O.N. (MARBLE THICKNESSES IN mm).",
                  "2. DETAILS COVER MARBLE / PORCELAIN JUNCTIONS AND SKIRTING ONLY. RAILING IS SUBMITTED SEPARATELY.",
                  "3. MATERIAL TAGS M1-M6 AS PER FINISHES SCHEDULE ON SH-01.",
                  "4. JOINTS BETWEEN MARBLE AND PORCELAIN: 3mm, BLACK FLEXIBLE SEALANT, FLUSH FINISH (NO LEVEL STEP).",
                  "5. G.F WINDERS AND F.F MID-LANDINGS (+5.04, +6.06) ARE FULLY IN MARBLE (M1) WITH MARBLE SKIRTING (M2).",
                  "6. REFER TO SH-01 FOR PLANS, SECTION E-E, LEVELS AND HEADROOM."]),
   (139.56 + TBO.x, 79.90 + TBO.y), 0.105, 4.05, 'A-ANNO-NOTE')
vp2 = L2.add_viewport(center=(7.861659, 3.936856), size=(0.577869, 2.582289),
                      view_center_point=(141.594473 + TBO.x, 66.687925 + TBO.y), view_height=26.823933)
vp2.dxf.status = 2
# details viewport 1:10  (1 paper unit = 70.7686 mm -> 1 m model @1:10 = 100mm = 1.41306 pu)
pu = 100 / 70.76858791464453
DVX0, DVX1, DVY0, DVY1 = 2.40, 7.565, 2.655, 5.218
dw, dh = DVX1 - DVX0, DVY1 - DVY0
vp3 = L2.add_viewport(center=((DVX0 + DVX1) / 2, (DVY0 + DVY1) / 2), size=(dw, dh),
                      view_center_point=(O2.x + dw / pu / 2, O2.y + dh / pu / 2), view_height=dh / pu)
vp3.dxf.status = 3
print('detail vp model window:', round(dw / pu, 3), 'x', round(dh / pu, 3))
for e in L1:
    if e.dxftype() == 'MTEXT' and e.dxf.insert.x > 7.4:        # title-block text only (the big sheet title would sit on detail A)
        c = e.copy(); L2.add_entity(c)
        c.text = c.text.replace('STAIRCASE MARBLE TILES DETAILS - GROUND FLOOR TO ROOF', 'STAIRCASE MARBLE DETAILS - JUNCTIONS & SKIRTING')
        c.text = c.text.replace('STAIRCASE MARBLE DETAILS - GF TO ROOF', 'STAIR MARBLE DETAILS - SH-02')
d.saveas(OUT)
print('saved', OUT)
