"""Edit the user's SD file (TYPE B stairs) in place: GF corner landings -> 3 winders each (like show villa / F.F),
keeping 20 risers per floor at 0.17 and all levels. To keep 20 risers the GF flight starts 4 goings later (X 3.45 -> 2.29)."""
import sys, re, math, ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment as TA
SRC, OUT = sys.argv[1], sys.argv[2]
R = 0.17; GFL = 0.45
def lev(k): return GFL + k * R
SHIFT = 1.16                                     # 4 goings x 0.29
d = ezdxf.readfile(SRC); m = d.modelspace()
NUM = re.compile(r'\d+\.\d+')
def bb(e):
    try:
        b = bbox.extents([e], fast=True); return b if b.has_data else None
    except Exception: return None
log = []
def tf(e, f, ox, oy):
    """move entity points with f(local x,y) -> (x,y); local = world + (ox,oy)"""
    P = lambda v: tuple(a - o for a, o in zip(f(v[0] + ox, v[1] + oy), (ox, oy)))
    t = e.dxftype()
    if t == 'LINE': e.dxf.start = P(e.dxf.start) + (0,); e.dxf.end = P(e.dxf.end) + (0,)
    elif t == 'LWPOLYLINE':
        pts = list(e.get_points('xyseb')); e.set_points([P(p[:2]) + tuple(p[2:]) for p in pts], 'xyseb')
    elif t in ('ARC', 'CIRCLE', 'ELLIPSE'): e.dxf.center = P(e.dxf.center) + (0,)
    elif t in ('TEXT', 'MTEXT', 'INSERT'):
        e.dxf.insert = P(e.dxf.insert) + (0,)
        if t == 'TEXT' and e.dxf.hasattr('align_point'): e.dxf.align_point = P(e.dxf.align_point) + (0,)
    elif t in ('SOLID', 'TRACE'):
        for a in ('vtx0', 'vtx1', 'vtx2', 'vtx3'):
            if e.dxf.hasattr(a): setattr(e.dxf, a, P(getattr(e.dxf, a)) + (0,))
    elif t == 'HATCH':
        for p in e.paths:
            if hasattr(p, 'vertices'): p.vertices = [P(v[:2]) + (v[2] if len(v) > 2 else 0,) for v in p.vertices]
            else:
                for ed in p.edges:
                    if hasattr(ed, 'start') and hasattr(ed, 'end'): ed.start = P(ed.start); ed.end = P(ed.end)
                    elif hasattr(ed, 'center'): ed.center = P(ed.center)
    elif t == 'LEADER': e.vertices = [P(v) + (0,) for v in e.vertices]
    elif t == 'DIMENSION':
        for a in ('defpoint', 'defpoint2', 'defpoint3', 'defpoint4', 'text_midpoint'):
            if e.dxf.hasattr(a): setattr(e.dxf, a, P(getattr(e.dxf, a)) + (0,))
        blk = d.blocks.get(e.dxf.geometry)
        for be in (blk or []): tf(be, f, ox, oy)
def dim_text(e, val):
    blk = d.blocks.get(e.dxf.geometry)
    for be in (blk or []):
        if be.dxftype() == 'MTEXT': be.text = NUM.sub(val, be.text, count=1)
        elif be.dxftype() == 'TEXT': be.dxf.text = NUM.sub(val, be.dxf.text, count=1)
def dim_recentre_text(e, ox, oy):
    """put the dim text at the middle of its dimension line after a stretch"""
    blk = d.blocks.get(e.dxf.geometry)
    if not blk: return
    xs = [be.dxf.start.x for be in blk if be.dxftype() == 'LINE'] + [be.dxf.end.x for be in blk if be.dxftype() == 'LINE']
    for be in blk:
        if be.dxftype() in ('MTEXT', 'TEXT') and xs:
            p = be.dxf.insert; be.dxf.insert = ((min(xs) + max(xs)) / 2, p.y, 0)
            if be.dxftype() == 'TEXT' and be.dxf.hasattr('align_point'): be.dxf.align_point = be.dxf.insert

# =============== GF PLAN  (local X = x + 123.45, Y = y + 114.715)
GX, GY = 123.45, 114.715
WIN = (-123.8, -115.6, -119.3, -110.9)
def inG(b): return b.extmin.x > WIN[0] and b.extmax.x < WIN[2] and b.extmin.y > WIN[1] and b.extmax.y < WIN[3]
hid_attr = None; nos_attr = None; circ_attr = None; num_attr = None
for e in list(m):
    b = bb(e)
    if b is None or not inG(b): continue
    x0, y0, x1, y1 = b.extmin.x + GX, b.extmin.y + GY, b.extmax.x + GX, b.extmax.y + GY
    L, t, lt = e.dxf.layer, e.dxftype(), e.dxf.get('linetype', '')
    if L == 'A-DETL-GENF' and t == 'CIRCLE' and -0.1 < x0 and x1 < 3.6 and -0.1 < y0 and y1 < 3.6:
        circ_attr = circ_attr or e.dxfattribs(); m.delete_entity(e); continue
    if L == 'S-STRS-ANNO' and t == 'TEXT' and -0.1 < x0 and x1 < 3.6 and -0.1 < y0 and y1 < 3.6:
        num_attr = num_attr or e.dxfattribs(); m.delete_entity(e); continue
    # risers (red hidden) of the 4 removed lower steps
    if L == '0' and lt == 'HIDDEN' and t == 'LINE' and abs(x1 - x0) < 0.01 and y1 < 1.2 and x0 > 2.5:
        hid_attr = hid_attr or e.dxfattribs(); m.delete_entity(e); log.append(('del riser', round(x0, 2))); continue
    if L == '0' and lt == 'HIDDEN' and t == 'LINE' and hid_attr is None: hid_attr = e.dxfattribs()
    # nosing lines (green) of removed steps + the flight outline
    if L == 'DIM_LINES' and t == 'LINE' and abs(x1 - x0) < 0.01 and y1 < 1.2 and x0 > 2.5:
        nos_attr = nos_attr or e.dxfattribs(); m.delete_entity(e); continue
    if L == 'DIM_LINES' and t == 'LINE' and nos_attr is None and abs(x1 - x0) < 0.01: nos_attr = e.dxfattribs()
    if L == 'DIM_LINES' and t == 'LWPOLYLINE' and y1 < 1.2 and abs(x1 - 3.48) < 0.01:
        tf(e, lambda x, y: (min(x, 2.32), y), GX, GY); continue
    # glass balustrade along the lower flight + its posts
    if t in ('LWPOLYLINE', 'HATCH') and abs(y0 - 1.095) < 0.01 and y1 < 1.12 and x1 > 3.5 and x0 < 1.2:
        tf(e, lambda x, y: (min(x, 2.456), y), GX, GY); continue
    if L == '0' and x0 > 2.9 and x1 < 3.6 and 1.06 < y0 and y1 < 1.14:
        m.delete_entity(e); continue
    # walking-line arrow start
    if L == '0' and lt == 'PDF_IMPORT' and t == 'LWPOLYLINE' and abs(x1 - 3.659) < 0.01:
        tf(e, lambda x, y: (2.50 if abs(x - 3.659) < 0.01 else x, y), GX, GY); continue
    if t == 'DIMENSION':
        meas = e.get_measurement() if (e.dxf.dimtype & 7) in (0, 1) else None
        if meas is None: continue
        if abs(meas - 1.15) < 0.01 and x0 > 3.0:                       # flight width dim at the foot
            tf(e, lambda x, y: (x - SHIFT, y), GX, GY); continue
        if abs(meas - 0.32) < 0.01 and x0 > 3.0:                       # first going
            tf(e, lambda x, y: (x - SHIFT, y), GX, GY); continue
        if abs(meas - 3.68) < 0.01:                                    # overall: wall to first nosing
            tf(e, lambda x, y: (x - SHIFT if x > 3.3 else x, y), GX, GY); dim_text(e, '2.52'); dim_recentre_text(e, GX, GY); continue
        if abs(meas - 0.78) < 0.01:                                    # column face to first nosing
            tf(e, lambda x, y: (x - SHIFT if x > 3.3 else x, y), GX, GY); dim_text(e, '0.38'); dim_recentre_text(e, GX, GY); continue
    if t == 'TEXT' and L == 'e_text' and e.dxf.text.strip() == 'UP' and x0 > 3.3:
        tf(e, lambda x, y: (x - SHIFT, y), GX, GY); continue
    # spot levels on the corner landings -> level of the winder they stand on
    if t == 'MTEXT' and L == 'G-ANNO-DIMS' and NUM.search(e.text):
        if abs(x0 - 0.47) < 0.1 and y0 < 0.4: e.text = NUM.sub(f'{lev(6):.2f}', e.text, count=1); log.append(('tag', lev(6)))
        elif abs(x0 - 0.47) < 0.1 and 2.9 < y0 < 3.2: e.text = NUM.sub(f'{lev(13):.2f}', e.text, count=1); log.append(('tag', lev(13)))

# winders: risers radiating from the inner corner (same geometry as F.F / show villa)
D = {6: ((1.06, 1.10), (0.376, 0.0)), 7: ((1.075, 1.107), (0.0, 0.691)), 13: ((1.075, 2.388), (0.0, 2.803)), 14: ((1.058, 2.398), (0.376, 3.495))}
ha = {k: v for k, v in hid_attr.items() if k in ('layer', 'color', 'linetype', 'ltscale', 'lineweight')}
na_ = {k: v for k, v in nos_attr.items() if k in ('layer', 'color', 'linetype', 'ltscale', 'lineweight')}
for k, (a, b) in D.items():
    m.add_line((a[0] - GX, a[1] - GY), (b[0] - GX, b[1] - GY), dxfattribs=ha)
    # nosing 30 mm towards the lower tread
    dx, dy = b[0] - a[0], b[1] - a[1]; Ln = math.hypot(dx, dy); nx, ny = -dy / Ln, dx / Ln
    lower_pt = {6: (1.13, 0.3), 7: (0.2, 0.2), 13: (0.3, 2.5), 14: (0.2, 3.3)}[k]
    if (lower_pt[0] - a[0]) * nx + (lower_pt[1] - a[1]) * ny < 0: nx, ny = -nx, -ny
    m.add_line((a[0] + .03 * nx - GX, a[1] + .03 * ny - GY), (b[0] + .03 * nx - GX, b[1] + .03 * ny - GY), dxfattribs=na_)

# plan step numbers, same bubble style as the drawing
ca = {k: v for k, v in circ_attr.items() if k in ('layer', 'color', 'linetype', 'lineweight')}
nm_ = {k: v for k, v in num_attr.items() if k in ('layer', 'color', 'style', 'width')}
def bubble(x, y, r, k, ox, oy, h=None):
    m.add_circle((x - ox, y - oy), r, dxfattribs=ca)
    t = m.add_text(str(k), height=h or min(0.145, r * 1.1), dxfattribs=nm_); t.set_placement((x - ox, y - oy), align=TA.MIDDLE_CENTER)
def dist_seg(p, a, b):
    ax, ay = a; bx, by = b; px, py = p; dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy or 1)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)
def wbub(poly, k):
    c = (sum(p[0] for p in poly) / len(poly), sum(p[1] for p in poly) / len(poly))
    r = min(0.12, 0.85 * min(dist_seg(c, a, b) for a, b in zip(poly, poly[1:] + poly[:1])))
    bubble(c[0], c[1], r, k, GX, GY)
low = [2.29, 2.00, 1.71, 1.42, 1.13]
for i in range(4): bubble((low[i] + low[i + 1]) / 2, 1.018, 0.132, i + 1, GX, GY)
P1a, P1b = D[6][0], D[7][0]; P2a, P2b = D[13][0], D[14][0]
wbub([(1.13, 0), D[6][1], P1a, (1.13, 1.15)], 5)
bubble(0.20, 0.36, 0.08, 6, GX, GY)   # clear of the 1.20 / 1.15 dims
bubble(0.40, 1.10, 0.09, 7, GX, GY)   # clear of the 1.36 dim
side = [1.215, 1.505, 1.795, 2.085, 2.375]
for i in range(4): bubble(0.945, (side[i] + side[i + 1]) / 2, 0.132, 8 + i, GX, GY)
wbub([(0, 2.375), (1.15, 2.375), P2a, D[13][1]], 12)
bubble(0.16, 3.27, 0.08, 13, GX, GY)   # clear of the 1.14 dim and the level tag
wbub([D[14][1], (1.18, 3.495), (1.18, 2.345), P2b], 14)
top = [1.18, 1.47, 1.76, 2.05, 2.34, 2.63]
for i in range(5): bubble((top[i] + top[i + 1]) / 2, 2.477, 0.132, 15 + i, GX, GY)
bubble(2.744, 2.477, 0.132, 20, GX, GY)

# =============== SECTION E-E  (local = world + (120.70, 108.28)); cut at plan Y = 0.8
SX, SY = 120.70, 108.28
SEC = (-121.9, -108.9, -115.0, -99.5)
STAIRL = ('S-STRS', '0', 'A-FLOR-SKRT', 'TABLES AND SECTIONS$0$STIRR.')
scirc = None; snum = None; stack_attr = None
for e in list(m):
    b = bb(e)
    if b is None or not (b.extmin.x > SEC[0] and b.extmax.x < SEC[2] and b.extmin.y > SEC[1] and b.extmax.y < SEC[3]): continue
    x0, y0, x1, y1 = b.extmin.x + SX, b.extmin.y + SY, b.extmax.x + SX, b.extmax.y + SY
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; h = y1 - y0
    L, t = e.dxf.layer, e.dxftype()
    if L == 'A-DETL-GENF' and t == 'CIRCLE':
        if cy < 3.05 and cx < 3.6: scirc = scirc or e.dxfattribs(); m.delete_entity(e)
        continue
    if L == 'S-STRS-ANNO' and t == 'TEXT':
        if e.dxf.text.strip().isdigit() and int(e.dxf.text) <= 14: snum = snum or e.dxfattribs(); m.delete_entity(e)
        continue
    if t == 'DIMENSION':
        meas = e.get_measurement() if (e.dxf.dimtype & 7) in (0, 1) else None
        if L == 'A-ANNO-HDRM':
            X = e.dxf.defpoint2.x + SX
            ys = sorted([e.dxf.defpoint2.y + SY, e.dxf.defpoint3.y + SY])
            if abs(X - 2.851) < 0.01: new_lo = GFL                       # floor before the stair, under the bulkhead
            elif abs(X - 2.313) < 0.01: new_lo = ys[0] - 4 * R            # now over step 1
            else: continue
            lo = ys[0]
            tf(e, lambda x, y, lo=lo, new_lo=new_lo: (x, new_lo if abs(y - lo) < 0.02 else y), SX, SY)
            dim_text(e, f'{ys[1] - new_lo:.2f}'); log.append(('head', round(X, 3), round(ys[1] - new_lo, 3))); continue
        if meas is None or not (cx < 3.9 and 0.0 < cy < 2.1): continue
        if abs(meas - 0.32) < 0.01 and cx > 3.0 and cy < 0.7:
            tf(e, lambda x, y: (x - SHIFT, y), SX, SY); continue
        if abs(meas - 1.38) < 0.01:                                      # under-landing height
            tf(e, lambda x, y: (x, y - 4 * R if y > 1.0 else y), SX, SY); dim_text(e, f'{1.38 - 4 * R:.2f}'); continue
        if abs(meas - 3.167) < 0.01:                                     # flight run
            tf(e, lambda x, y: (x - SHIFT if x > 3.0 else x, y), SX, SY); dim_text(e, f'{3.167 - SHIFT:.2f}'); dim_recentre_text(e, SX, SY); continue
        if abs(meas - 3.68) < 0.01:
            tf(e, lambda x, y: (x - SHIFT if x > 3.3 else x, y), SX, SY); dim_text(e, '2.52'); dim_recentre_text(e, SX, SY); continue
        if (e.dxf.dimtype & 7) == 1:                                     # waist / landing thickness / going on slope
            tf(e, lambda x, y: (x, y - 4 * R), SX, SY); continue
        if 0.44 < cy < 2.05 and cx > 1.1:                                # riser / going dims on the lower flight
            if cx - SHIFT < 0.85: m.delete_entity(e)
            else: tf(e, lambda x, y: (x - SHIFT, y), SX, SY)
            continue
        continue
    if L not in STAIRL or t == 'INSERT': continue
    # GF stack lines (side flight beyond) - keep, remember style
    if t in ('LINE', 'LWPOLYLINE') and h < 0.004 and x0 < 0.05 and 1.1 < x1 < 1.25 and 1.9 < y0 < 2.9:
        if L == '0' and stack_attr is None: stack_attr = e.dxfattribs()
        continue
    # landing / flight soffit + walls under landing
    if L == 'S-STRS' and t == 'LINE' and abs(y1 - 1.73) < 0.01 and y0 > 0.3 and x1 < 3.3:
        if h > 0.5 and x1 > 1.0:                                         # soffit diagonal
            e.dxf.start = (0.82 - SX, 1.73 - 4 * R - SY, 0); e.dxf.end = (0.82 + (1.73 - 4 * R - 0.35) / (1.38 / 2.35) - SX, 0.35 - SY, 0)
        else: tf(e, lambda x, y: (x, y - 4 * R if y > 1.7 else y), SX, SY)
        continue
    if L == 'S-STRS' and t == 'LINE' and abs(x0 - 1.15) < 0.02 and abs(x1 - x0) < 0.01 and 1.7 < y0 < 1.8:
        tf(e, lambda x, y: (x, lev(5) - 0.05 if y < 1.8 else y), SX, SY); continue      # stack front edge down to tread 5
    if L == '0' and t == 'LWPOLYLINE' and abs(x0 - 1.15) < 0.02 and abs(y1 - 2.01) < 0.02 and x1 > 3.4:
        e.set_points([(1.15 - SX, 1.33 - SY), (2.38 - SX, 0.61 - SY)]); log.append('pitch'); continue   # nosing line of the shifted flight
    if L == '0' and abs(x0 - 2.56) < 0.02 and y0 > 1.9 and x1 < 2.6: continue                           # door handle stays
    if h > 1.0 or y1 < 0.47: 
        if L == '0' and t in ('LWPOLYLINE', 'LINE') and h < 0.004 and 0.38 < y0 < 0.46 and x0 < 0.05 and 2.9 < x1 < 3.2:
            tf(e, lambda x, y: (3.52 if x > 2.9 else x, y), SX, SY)    # G.F floor finish now continues to the old foot
        continue
    if L == '0' and t == 'LWPOLYLINE' and abs(x0 - 2.25) < 0.03 and abs(y1 - 2.42) < 0.03: continue   # door
    # lower cut flight: whole flight slides 4 goings west at the same levels; steps that fall into the corner go
    if 1.10 < cx < 3.75 and 0.44 < cy < 2.02:
        if cx - SHIFT < 0.86: m.delete_entity(e)
        else: tf(e, lambda x, y: (x - SHIFT, y), SX, SY)
        log.append('low')

sa = {k: v for k, v in (stack_attr or {'layer': '0'}).items() if k in ('layer', 'color', 'linetype', 'lineweight')}
def pl(pts, at=sa): m.add_lwpolyline([(x - SX, y - SY) for x, y in pts], dxfattribs=at)
for k in (7, 8):                                                   # side flight beyond: 2 more tread lines (winders 7, 8)
    pl([(0.006, lev(k)), (1.15, lev(k))]); pl([(0.006, lev(k) - 0.03), (1.15, lev(k) - 0.03)])
# cut winders at Y = 0.8 : riser 6 at x 0.91, riser 7 at x 0.32
pl([(0.883, lev(5)), (0.91, lev(5)), (0.91, lev(6)), (0.32, lev(6)), (0.32, lev(7)), (0.006, lev(7))])
pl([(0.94, lev(5) - 0.03), (0.94, lev(6) - 0.03), (0.35, lev(6) - 0.03), (0.35, lev(7) - 0.03), (0.006, lev(7) - 0.03)])
# section numbers 1-14
sca = {k: v for k, v in scirc.items() if k in ('layer', 'color', 'linetype', 'lineweight')}
sna = {k: v for k, v in snum.items() if k in ('layer', 'color', 'style', 'width')}
def sb(x, y, r, k):
    m.add_circle((x - SX, y - SY), r, dxfattribs=sca)
    t = m.add_text(str(k), height=r * 1.15, dxfattribs=sna); t.set_placement((x - SX, y - SY), align=TA.MIDDLE_CENTER)
oldc = [3.347, 3.077, 2.769, 2.493, 2.234]
# step numbers 1-5 of the cut flight: r 0.10, sitting above the glass spigots, clear of the glass joint (x1.625),
# the nosing line and the glass edge (x1.123) -> no line passes through any number
for k, (x, y) in enumerate([(2.215, 0.835), (1.917, 1.005), (1.74, 1.175), (1.333, 1.345)], 1): sb(x, y, 0.10, k)
sb(1.02, 1.50, 0.09, 5)
sb(0.62, lev(6) + 0.107, 0.103, 6); sb(0.30, lev(7) + 0.06, 0.09, 7)
for k in range(8, 14): sb(0.97 if k % 2 == 0 else 0.112, lev(k) - 0.01, 0.112, k)
sb(0.119, 2.938, 0.112, 14)
# concrete hatch of the GF cut flight: redraw boundary for 5 steps + 2 cut winders (no landing)
for e in m.query('HATCH'):
    if e.dxf.layer != 'A-FLOR-PATT': continue
    b = bb(e)
    if b is None: continue
    if abs(b.extmin.x + SX + 0.194) < 0.02 and abs(b.extmin.y + SY - 0.35) < 0.02 and abs(b.extmax.y + SY - 1.93) < 0.02:
        P = [(2.323, 0.35), (2.323, 0.57), (2.033, 0.57), (2.033, 0.74), (1.743, 0.74), (1.743, 0.91), (1.453, 0.91), (1.453, 1.08),
             (1.163, 1.08), (1.163, 1.25), (0.91, 1.25), (0.91, 1.42), (0.35, 1.42), (0.35, 1.59), (-0.194, 1.59), (-0.194, 1.05),
             (0.82, 1.05), (2.013, 0.35)]
        e.paths.clear(); e.paths.add_polyline_path([(x - SX, y - SY) for x, y in P], is_closed=True)
        log.append('hatch')
# ---- circled-zone cleanup: glass balustrade of the shifted flight, no stray / duplicate lines
H = lambda h: d.entitydb.get(h)
for h in ('34856', '34857',          # old glass joint, not moved -> floats over the cabinet
          '34853', '34855',          # exact duplicates of 34851 / 34854
          '2EF6C', '33AC2',          # glass edge of the removed GF landing (+1.98) -> nothing under it now
          '2DF26',                   # 0.32 tread dim drawn twice (kept the one under the floor)
          '2DF2F',                   # riser 0.17 repeated on step 2 (kept on step 1) - its text sat on the 0.20
          '2DF18',                   # waist 0.20 written over steps 2-4 (same slab 0.20 is dimensioned under winder 6)
          '34BFD'):                  # 0.138 under number 1: text over floor & nosing; same detail kept at the F.F start (0.138)
    e = H(h)
    if e is not None and e.is_alive: m.delete_entity(e); log.append('clean ' + h)
e = H('2DEF5')                        # first riser 0.17: lift its text clear of the floor line
if e is not None and e.is_alive:
    for be in d.blocks.get(e.dxf.geometry):
        if be.dxftype() in ('MTEXT', 'TEXT'):
            p0 = be.dxf.insert; be.dxf.insert = (p0.x, p0.y + 0.13, 0)
            if be.dxftype() == 'TEXT' and be.dxf.hasattr('align_point'): q = be.dxf.align_point; be.dxf.align_point = (q.x, q.y + 0.13, 0)
    t0 = e.dxf.text_midpoint; e.dxf.text_midpoint = (t0.x, t0.y + 0.13, 0)
e = H('2EF6E')                        # glass top line: follow the shifted flight, from glass edge x1.123 to the end post
if e is not None and e.is_alive:
    gt = lambda x: 1.33 + 0.761 - (x - 1.15) * (0.72 / 1.23)
    e.dxf.start = (1.123 - SX, gt(1.123) - SY, 0); e.dxf.end = (2.36 - SX, gt(2.36) - SY, 0); log.append('glass top')

def move_hdim(h, newY, origY=None):
    """horizontal dim: put its dimension line at local Y newY (ext. lines follow); origY = new local Y of both origins"""
    e = H(h)
    if e is None or not e.is_alive: return
    oY = e.dxf.defpoint.y; nY = newY - SY; dy = nY - oY
    o2, o3 = e.dxf.defpoint2, e.dxf.defpoint3
    oo = o2.y if abs(o2.y - oY) > 1e-6 else o3.y
    no = oo if origY is None else origY - SY
    sg = 1 if nY > no else -1
    for be in d.blocks.get(e.dxf.geometry):
        t = be.dxftype()
        if t == 'LINE':
            a, b = be.dxf.start, be.dxf.end
            if abs(a.y - b.y) < 1e-6: be.dxf.start = (a.x, a.y + dy, 0); be.dxf.end = (b.x, b.y + dy, 0); continue
            near, far = (a, b) if abs(a.y - oo) < abs(b.y - oo) else (b, a)
            exo, exe = abs(near.y - oo), abs(far.y - oY)
            be.dxf.start = (a.x, no + sg * exo, 0); be.dxf.end = (a.x, nY + sg * exe, 0)
        elif t in ('INSERT', 'MTEXT', 'TEXT'):
            q = be.dxf.insert; be.dxf.insert = (q.x, q.y + dy, 0)
        elif t == 'POINT':
            q = be.dxf.location; be.dxf.location = (q.x, (q.y + dy) if abs(q.y - oY) < 1e-6 else no, 0)
    e.dxf.defpoint = (e.dxf.defpoint.x, nY, 0)
    t0 = e.dxf.text_midpoint; e.dxf.text_midpoint = (t0.x, t0.y + dy, 0)
    e.dxf.defpoint2 = (o2.x, no if abs(o2.y - oY) > 1e-6 else o2.y, 0); e.dxf.defpoint3 = (o3.x, no if abs(o3.y - oY) > 1e-6 else o3.y, 0)
    log.append('dim ' + h)
# under-stair dims were written inside the slab hatch -> below the slab, readable in B/W print
move_hdim('2DF36', -0.28, 0.35)       # 2.01 : wall face -> foot of the soffit on the slab
move_hdim('2DFD6', -0.28, 0.35)       # 0.32 : tread of step 1
move_hdim('2DEB4', -0.50)             # 2.52 overall
e = H('2DF06')                        # 0.70 under the winder slab: text to the middle of its dim line
if e is not None and e.is_alive:
    for be in d.blocks.get(e.dxf.geometry):
        if be.dxftype() == 'MTEXT': q = be.dxf.insert; be.dxf.insert = (q.x, q.y + 0.34, 0)
    t0 = e.dxf.text_midpoint; e.dxf.text_midpoint = (t0.x, t0.y + 0.34, 0)
# section side level marks of the old GF landings -> levels of the middle winder (1.47 / 2.66)
for e in list(m):
    if e.dxf.layer not in ('G-ANNO-DIMS', '0'): continue
    b = bb(e)
    if b is None: continue
    x0, y0, x1, y1 = b.extmin.x + SX, b.extmin.y + SY, b.extmax.x + SX, b.extmax.y + SY
    if not (x0 > -1.2 and x1 < 0.05): continue
    for lo, hi, top, dy, old, new in ((1.975, 2.04, 2.4, lev(6) - 1.98, '+1.98', '+1.47'), (2.815, 2.92, 3.22, lev(13) - 2.82, '+2.83', '+2.66')):
        if lo <= y0 <= hi and y1 < top:
            tf(e, lambda x, y: (x, y + dy), SX, SY)
            if e.dxftype() == 'MTEXT': e.text = e.text.replace(old, new); log.append(('sec level', new))
d.saveas(OUT)
import collections
print(collections.Counter(x for x in log if isinstance(x, str)))
for x in log:
    if not isinstance(x, str): print(x)
