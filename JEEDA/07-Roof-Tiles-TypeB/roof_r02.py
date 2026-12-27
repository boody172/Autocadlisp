"""Roof Floor Tiles - Villa Type B - R02 (answers consultant comments R-482-JA-SD-ARC-0057-00, code C).
Input : cleaned AC1015 dxf of Roof_Floor_Tilles_1.dwg (sheet 'ROOF FINAL' only).
Output: R02 dxf, 2 sheets: 'ROOF FINAL' (plan) + 'ROOF SECTIONS' (maid room roof, sections 1-1 / 2-2, details A / B)."""
import sys, math, ezdxf
from ezdxf import bbox
from ezdxf.math import Vec2
from ezdxf.enums import TextEntityAlignment as TA
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union

src, out = sys.argv[1:3]
d = ezdxf.readfile(src); m = d.modelspace(); db = d.entitydb
def E(h): return db.get(h)
def kill(h):
    e = db.get(h)
    if e is not None and e.is_alive: m.delete_entity(e)
def bb(e):
    try: b = bbox.extents([e], fast=False)
    except Exception: return None
    return (b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y) if b.has_data else None

TILE, JNT = 0.40, 0.003; MOD = TILE + JNT          # FF10 ceramic 40x40, 3 mm joint
DRAIN_FFL, SSL = 7.40, 7.15                         # F.F.L at drains (kept), structural slab (tender)
SLOPE = 0.01
STAIR_SSL = 10.85; STAIR_FFL = STAIR_SSL + (DRAIN_FFL - SSL)   # same build-up -> +11.10 at drain
MAID_SSL = 3.75;  MAID_FFL = MAID_SSL + (DRAIN_FFL - SSL)      # -> +4.00 at drain
D1, D2, D3 = Vec2(4554.40, -26.00), Vec2(4554.43, -34.29), Vec2(4550.28, -28.00)

for n, c in (('A-TILE-BNDRY', 8), ('A-TILE-ANNO', 7), ('A-TILE-DIMS', 7), ('A-TILE-JOINT', 7), ('A-SECT', 7), ('A-SECT-HATCH', 8)):
    if n not in d.layers: d.layers.add(n, color=c)
d.layers.get('A-TILE-BNDRY').dxf.plot = 0; d.layers.get('A-TILE-BNDRY').off()
if 'DASHED' not in d.linetypes:
    d.linetypes.add('DASHED', pattern=[0.5, 0.25, -0.25], description='Dashed __ __ __')

# ======================================================================= 1. remove R01 items
P_REG = box(4546.0, -40.0, 4557.7, -20.0)
n_del = 0
for e in list(m):
    b = bb(e)
    if not b or not P_REG.intersects(box(*b)): continue
    t = e.dxftype(); L = e.dxf.layer
    if (L == 'A-FLOR' and t in ('LINE', 'LWPOLYLINE')) or (L in ('DIM_LINES', 'Dimension')) or \
       (L == 'A-DETL-HDLN' and t == 'DIMENSION'):
        m.delete_entity(e); n_del += 1
for h in ('8BA70', '8BA71', '8BAA5', '8BAA6', '937D5', '938F4', '938F5'):   # old JOINT callouts
    kill(h)
CIRC = box(4554.02, -31.52, 4557.6, -27.96)          # old enlarged-detail bubble (grid 0.44) + its leader
for e in list(m):
    b = bb(e)
    if b and b[0] > 4552.4 and CIRC.contains(box(*b)): m.delete_entity(e); n_del += 1
for h in ('941B7', '942A1', '942A5', '94183', '94184', '94181'): kill(h)
print('R01 items removed', n_del)
E('93AA8').text = 'EF04 SKIRTING'

# ======================================================================= 2. zones
P = Polygon([(ed.start[0], ed.start[1]) for ed in E('8DCEC').paths[1].edges]).buffer(0)
P = P.difference(box(4546.94, -37.702, 4550.805, -37.462))       # wall between lower roof and bottom strip
JX = 4550.724                                                      # existing vertical joint (R01)
CORR = box(4550.943, -31.601, 4552.053, -27.666)
CURB = Polygon(E('9391B').get_points('xy')).buffer(0)             # 'H' curb +7.65
TSP = box(4547.192, -22.376, 4547.642, -21.926)
THR = box(4549.842, -31.623, 4550.657, -31.343)                   # door threshold (stair house)
FIXED_HOLES = [CURB, TSP]
for h in ('753FB', '753FC', '93641', '75401'):
    b_ = bb(E(h)); FIXED_HOLES.append(box(b_[0] - 0.01, b_[1] - 0.01, b_[2] + 0.01, b_[3] + 0.01))
def biggest(g):
    if g.geom_type == 'Polygon': return g
    return max(g.geoms, key=lambda q: q.area)
def make_zones(jy1, jy2):
    zb = {'TL1': box(4546, jy1, JX, -21), 'TR1': box(JX, jy1, 4555, -21),
          'TL2': box(4546, -27.666, JX, jy1), 'TR2': box(JX, -27.666, 4555, jy1),
          'LL1': box(4546, jy2, JX, -31.601), 'LR1': box(JX, jy2, 4555, -31.601),
          'LL2': box(4546, -37.462, JX, jy2), 'LR2': box(JX, -37.462, 4555, jy2),
          'BOT': box(4546, -38.7, 4551, -37.702)}
    z = {k: biggest(P.intersection(b)).simplify(0.0005) for k, b in zb.items()}
    z['COR'] = CORR
    z['STR'] = box(4546.968, -31.341, 4550.688, -27.926)          # stair-house roof (upper roof)
    return z

# ---------- setting out: grid origin per zone; no cut smaller than half a tile along any edge >= 0.40 m
MINOR = 0.40
def piece(c, g0, side):
    """tile piece between an edge at c and the first joint line on 'side' (+1 / -1)"""
    k = (c - g0) / MOD
    nxt = g0 + (math.floor(k + 1e-9) + 1) * MOD if side > 0 else g0 + (math.ceil(k - 1e-9) - 1) * MOD
    p = abs(nxt - c) - JNT / 2
    return TILE if p > TILE - 0.004 else p
def edge_sides(z):
    """axis edges of the zone: (coord, tile side, length, kind) kind 'w' = wall/joint, 'o' = around a fixed object"""
    g = z.difference(CURB) if z.contains(CURB) else z
    vs, hs = [], []
    for ri, r in enumerate([g.exterior] + list(g.interiors)):
        kind = 'w' if ri == 0 else 'o'
        c = list(r.coords)
        for a, b in zip(c, c[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if L < 0.05: continue
            if abs(a[0] - b[0]) < 1e-3:
                ym = (a[1] + b[1]) / 2; s = 1 if g.contains(Point(a[0] + 0.02, ym)) else -1
                vs.append((a[0], s, L, kind))
            elif abs(a[1] - b[1]) < 1e-3:
                xm = (a[0] + b[0]) / 2; s = 1 if g.contains(Point(xm, a[1] + 0.02)) else -1
                hs.append((a[1], s, L, kind))
    return vs, hs
def best_origin(items):
    major = [it for it in items if it[2] >= MINOR and it[3] == 'w']
    minor = [it for it in items if not (it[2] >= MINOR and it[3] == 'w')]
    best = None
    for i in range(int(MOD / 0.001)):
        g = i * 0.001
        a = min([piece(c, g, s) for c, s, *_ in major] or [TILE]); b = min([piece(c, g, s) for c, s, *_ in minor] or [TILE])
        key = (round(min(a, TILE / 2), 3), round(min(b, TILE / 2), 3), round(a, 3), round(b, 3))
        if best is None or key > best[0]: best = (key, g, a, b)
    return best[1], best[2], best[3]
def setout(z):
    vs, hs = edge_sides(z)
    ox, cx, mx_ = best_origin(vs); oy, cy, my_ = best_origin(hs)
    return ox, oy, cx, cy, mx_, my_
# new joints near mid-span of the 5.79 m / 5.84 m bays: position chosen (+-0.30 m) for the best cuts on both sides
def score(jy1, jy2):
    z = make_zones(jy1, jy2); r = []
    for k in ('TL1', 'TR1', 'TL2', 'TR2') if jy2 is None else ('LL1', 'LR1', 'LL2', 'LR2'):
        so = setout(z[k]); r.append(min(so[2], so[3]))
    return min(r)
cand1 = [round(-24.79 + 0.01 * i, 3) for i in range(-30, 31)]
JY1 = max(cand1, key=lambda v: (round(score(v, None) if False else 0, 3), 0))
best1 = max(((min(min(setout(make_zones(v, -34.54)[k])[2:4]) + 0*0 for k in ('TL1', 'TR1', 'TL2', 'TR2')), -abs(v + 24.79), v) for v in cand1))
best2 = max(((min(min(setout(make_zones(-24.79, v)[k])[2:4]) for k in ('LL1', 'LR1', 'LL2', 'LR2')), -abs(v + 34.54), v) for v in
             [round(-34.54 + 0.01 * i, 3) for i in range(-30, 31)]))
JY1, JY2 = best1[2], best2[2]
print('joint Y1 %.3f (min cut %.3f)  joint Y2 %.3f (min cut %.3f)' % (JY1, best1[0], JY2, best2[0]))
ZONES = make_zones(JY1, JY2)
SETOUT = {}
for k, z in ZONES.items():
    SETOUT[k] = setout(z)
    so = SETOUT[k]
    print('zone', k, 'size %.2fx%.2f' % (z.bounds[2] - z.bounds[0], z.bounds[3] - z.bounds[1]),
          'min cut x %.3f y %.3f | short edges x %.3f y %.3f' % so[2:])

# ======================================================================= 3. helpers
def ds(name, txt, tsz):
    if name in d.dimstyles: return name
    s = d.dimstyles.new(name)
    s.dxf.dimtxt = txt; s.dxf.dimasz = tsz; s.dxf.dimtsz = tsz; s.dxf.dimexe = txt * 0.4; s.dxf.dimexo = txt * 0.3
    s.dxf.dimgap = txt * 0.25; s.dxf.dimdec = 2; s.dxf.dimtad = 1; s.dxf.dimtih = 0; s.dxf.dimtoh = 0
    s.dxf.dimzin = 0; s.dxf.dimdsep = 46; s.dxf.dimlunit = 2; s.dxf.dimtix = 1; s.dxf.dimtmove = 0
    s.dxf.dimclrd = 7; s.dxf.dimclre = 7; s.dxf.dimclrt = 7; s.dxf.dimtxsty = 'Standard'
    return name
DS50 = ds('R02-50', 0.065, 0.03)
DS20 = ds('R02-20', 0.045, 0.02)
NEWDIMS = []
def dim(p1, p2, base, style, ang=0, text='<>', lay='A-TILE-DIMS'):
    dm = m.add_linear_dim(base=base, p1=p1, p2=p2, angle=ang, dimstyle=style, text=text, dxfattribs={'layer': lay})
    dm.render(); NEWDIMS.append(dm.dimension); return dm.dimension
def T(s, p, h, al=TA.MIDDLE_CENTER, lay='A-TILE-ANNO', rot=0, style='Standard'):
    t = m.add_text(s, height=h, dxfattribs={'layer': lay, 'style': style, 'rotation': rot}); t.set_placement(p, align=al); return t
def PL(pts, lay='A-TILE-ANNO', closed=False, w=None, lt=None):
    e = m.add_lwpolyline(pts, close=closed, dxfattribs={'layer': lay})
    if w: e.dxf.const_width = w
    if lt: e.dxf.linetype = lt
    return e
def fill(pts, lay='A-SECT-HATCH', pat='SOLID', sc=1.0, ang=0.0):
    h = m.add_hatch(color=256, dxfattribs={'layer': lay})
    if pat != 'SOLID': h.set_pattern_fill(pat, scale=sc, angle=ang, color=256)
    h.paths.add_polyline_path(pts, is_closed=True); return h
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def text_boxes(region, m_=0.015):
    res = []
    for e in m.query('MTEXT TEXT INSERT'):
        if e.dxftype() == 'INSERT' and not any(k in e.dxf.name for k in ('Spot', 'qq')): continue
        b = bb(e)
        if not b or not region.intersects(box(*b)): continue
        rot = e.dxf.get('rotation', 0) % 180 if e.dxftype() != 'INSERT' else 0
        if e.dxftype() == 'TEXT' and 5 < rot < 175 and abs(rot - 90) > 5:
            h = e.dxf.height; a = math.radians(rot); c_, s_ = abs(math.cos(a)), abs(math.sin(a))
            W, H = b[2] - b[0], b[3] - b[1]; L = (W - h * s_) / c_
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; u = Vec2(math.cos(a), math.sin(a)); n = Vec2(-u.y, u.x)
            hl, hh = L / 2 + m_, h / 2 + m_ * 2
            res.append(Polygon([Vec2(cx, cy) + u * sx * hl + n * sy * hh for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
            continue
        if e.dxftype() == 'MTEXT' and 5 < rot < 175 and abs(rot - 90) > 5:
            h = e.dxf.char_height; a = math.radians(rot); c_, s_ = abs(math.cos(a)), abs(math.sin(a))
            W = b[2] - b[0]; L = (W - h * s_) / c_
            cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; u = Vec2(math.cos(a), math.sin(a)); n = Vec2(-u.y, u.x)
            hl, hh = L / 2 + m_, h * 0.75 + m_ * 2
            res.append(Polygon([Vec2(cx, cy) + u * sx * hl + n * sy * hh for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]))
            continue
        res.append(box(b[0] - m_, b[1] - m_, b[2] + m_, b[3] + m_))
    for e in m.query('DIMENSION'):
        b = bb(e)
        if not b or not region.intersects(box(*b)): continue
        for v in e.virtual_entities():
            if v.dxftype() in ('MTEXT', 'TEXT'):
                q = bb(v)
                if q: res.append(box(q[0] - m_, q[1] - m_, q[2] + m_, q[3] + m_))
    return res
def poly_pts(g):
    out_ = []
    for p in list(g.exterior.coords)[:-1]:
        if not out_ or abs(p[0] - out_[-1][0]) > 1e-6 or abs(p[1] - out_[-1][1]) > 1e-6: out_.append((round(p[0], 5), round(p[1], 5)))
    return out_
def tile_hatch(zone, holes, ox, oy, lay='A-FLOR-PATT'):
    if lay not in d.layers: d.layers.add(lay, color=8)
    h = m.add_hatch(dxfattribs={'layer': lay, 'color': 256})
    h.set_pattern_fill('FF10-400', color=256, angle=0.0, scale=1.0, style=0, pattern_type=2,
                       definition=[[0.0, (ox, oy), (0.0, MOD), []], [90.0, (ox, oy), (MOD, 0.0), []]])
    pl = m.add_lwpolyline(poly_pts(zone), close=True, dxfattribs={'layer': 'A-TILE-BNDRY'})
    p = h.paths.add_polyline_path(poly_pts(zone), is_closed=True, flags=1); h.associate(p, [pl])
    u = unary_union([q.intersection(zone.buffer(-0.0005)) for q in holes if q.intersects(zone)])
    for g in ([u] if u.geom_type == 'Polygon' else list(getattr(u, 'geoms', []))):
        if g.area < 1e-6: continue
        pts = poly_pts(g.simplify(0.0002))
        pl = m.add_lwpolyline(pts, close=True, dxfattribs={'layer': 'A-TILE-BNDRY'})
        p = h.paths.add_polyline_path(pts, is_closed=True, flags=0); h.associate(p, [pl])
    h.dxf.associative = 1
    return h
SPOT = (E('7409B'), E('7409C'), E('7409D')); SPOT0 = Vec2(SPOT[0].dxf.insert)
def level_tag(p, value, what='F.F.L'):
    dv = Vec2(p) - SPOT0
    for i, e in enumerate(SPOT):
        c = e.copy(); m.add_entity(c); c.translate(dv.x, dv.y, 0)
        if i == 1: c.text = what
        if i == 2: c.text = '%+.2f m' % value
def ffl(p, drain, base): return base + SLOPE * (Vec2(p) - drain).magnitude
def joint_strip(a, b, w=0.018):
    a, b = Vec2(a), Vec2(b); u = (b - a).normalize(); n = Vec2(-u.y, u.x) * (w / 2)
    h = m.add_hatch(color=256, dxfattribs={'layer': '.'})
    h.paths.add_polyline_path([a + n, b + n, b - n, a - n], is_closed=True)

# ======================================================================= 4. plan annotations (before hatching: they become holes)
# 4a new expansion joints at mid-span of the 5.79 m / 5.84 m bays
joint_strip((4546.943, JY1), (4554.503, JY1)); joint_strip((4546.943, JY2), (4554.503, JY2))
# 4b levels: existing tags show the true F.F.L at their own position, new tags at drains and high points
def retag(h_ins, h_val, drain, base):
    p = Vec2(E(h_ins).dxf.insert); E(h_val).text = '%+.2f m' % ffl(p, drain, base)
for h in ('74166', '74167', '74168'): E(h).translate(0.15, -0.22, 0)
retag('7413E', '74140', D1, DRAIN_FFL); retag('74166', '74168', D1, DRAIN_FFL); retag('7409B', '7409D', D2, DRAIN_FFL)
retag('93AFC', '93AFE', D3, STAIR_FFL)
for p, drn, base in [((4553.45, -26.55), D1, DRAIN_FFL), ((4553.35, -34.85), D2, DRAIN_FFL), ((4549.48, -28.30), D3, STAIR_FFL),
                     ((4547.30, -22.85), D1, DRAIN_FFL), ((4547.30, -36.95), D2, DRAIN_FFL)]:
    level_tag(p, round(ffl(p, drn, base), 2))
for e in m.query('MTEXT TEXT'):
    if e.dxftype() == 'MTEXT' and '1 % slope' in e.plain_text() or e.dxftype() == 'TEXT' and '1 % slope' in e.dxf.text:
        b_ = bb(e)
        if b_ and any(b_[1] - 0.05 < jy < b_[3] + 0.05 for jy in (JY1, JY2)) and b_[0] < 4555:
            e.translate(0, -(b_[3] + 0.06 - min(jy for jy in (JY1, JY2) if b_[1] - 0.05 < jy < b_[3] + 0.05)), 0)
H_TAG = [E(h) for h in ('8B7E7', '8B7E8', '8B7E9')]
hb_ = bbox.extents(H_TAG, fast=False)
for e in H_TAG: e.translate(4548.55 - hb_.extmin.x, -25.27 - hb_.extmin.y, 0)      # +7.65 tag above the curb, off its hatch
# 4c skirting tags + threshold
for p in [(4547.05, -24.30), (4553.95, -24.30), (4547.05, -33.30), (4553.95, -36.75), (4550.99, -30.75)]:
    T('EF04', p, 0.10, TA.MIDDLE_LEFT if p[0] < 4552 else TA.MIDDLE_RIGHT)
fill(rect(4549.842, -31.623, 4550.657, -31.343), 'A-TILE-ANNO', 'ANSI31', 0.004)
PL(rect(4549.842, -31.623, 4550.657, -31.343), closed=True)
T('MARBLE THRESHOLD', (4548.10, -32.25), 0.09, TA.MIDDLE_LEFT)
PL([(4549.70, -32.25), (4549.75, -32.25), (4550.05, -31.55)])
m.add_circle((4550.05, -31.55), 0.012, dxfattribs={'layer': 'A-TILE-ANNO'})
# 4d section marks (cut-plane ends only, no line across the plan)
def sec_head(p, q, num, look):
    """p = end point, q = point 0.35 inside the cut line, look = unit vector of view direction"""
    PL([p, q], 'A-SECT', w=0.025)
    c = Vec2(p) + (Vec2(p) - Vec2(q)).normalize() * 0.17
    m.add_circle(c, 0.12, dxfattribs={'layer': 'A-SECT'}); T(num, c, 0.12, lay='A-SECT')
    lk = Vec2(look); a = Vec2(p) + lk * 0.10; n = Vec2(-lk.y, lk.x) * 0.07
    fill([Vec2(p) + n, Vec2(p) - n, a], 'A-SECT', 'SOLID')
sec_head((4550.45, -26.0), (4550.69, -26.0), '1', (0, 1)); sec_head((4555.10, -26.0), (4554.75, -26.0), '1', (0, 1))
sec_head((4550.25, -30.75), (4550.25, -31.10), '2', (1, 0)); sec_head((4550.25, -38.20), (4550.25, -37.85), '2', (1, 0))

# ======================================================================= 5. chain dims per zone (cut | n x 0.40 | cut)
def joints(lo, hi, g0):
    k0 = math.ceil((lo + 0.01 - g0) / MOD); k1 = math.floor((hi - 0.01 - g0) / MOD)
    return [g0 + k * MOD for k in range(k0, k1 + 1)]
def longest(z, line):
    seg = z.intersection(line)
    segs = [seg] if seg.geom_type == 'LineString' else [g for g in getattr(seg, 'geoms', []) if g.geom_type == 'LineString']
    return max(segs, key=lambda q: q.length) if segs else None
def chains(k, z, ox, oy, xpref=None):
    """one horizontal + one vertical chain per zone, on a tile row / column centre that crosses no text"""
    x0, y0, x1, y1 = z.bounds
    tb = unary_union(text_boxes(z.buffer(0.05)))
    hb = unary_union([h.buffer(0.05) for h in FIXED_HOLES if h.intersects(z.buffer(0.1))] + [Polygon()])
    gy = joints(y0, y1, oy); gx = joints(x0, x1, ox)
    rows = [(gy[i] + gy[i + 1]) / 2 for i in range(len(gy) - 1)]          # row centres, bottom -> top
    cols = [(gx[i] + gx[i + 1]) / 2 for i in range(len(gx) - 1)]
    rows = rows[1:-1] or rows; cols = cols[1:-1] or cols                   # never the edge row/column
    def hit_h(yc):
        s = longest(z, LineString([(x0 - 1, yc), (x1 + 1, yc)]))
        if s is None: return 99
        g = box(s.bounds[0], yc - 0.01, s.bounds[2], yc + 0.12); return g.intersection(tb).area + 10 * g.intersection(hb).area
    def hit_v(xc):
        s = longest(z, LineString([(xc, y0 - 1), (xc, y1 + 1)]))
        if s is None: return 99
        g = box(xc - 0.12, s.bounds[1], xc + 0.01, s.bounds[3]); return g.intersection(tb).area + 10 * g.intersection(hb).area
    yc = min(reversed(rows), key=lambda r: (round(hit_h(r), 4), -r)) if rows else (y0 + y1) / 2   # prefer upper rows
    xc = min(cols, key=lambda c: (round(hit_v(c), 4), c)) if cols else (x0 + x1) / 2              # prefer left columns
    if xpref is not None: xc = min([(gx[i] + gx[i + 1]) / 2 for i in range(len(gx) - 1)], key=lambda c: abs(c - xpref))
    s = longest(z, LineString([(x0 - 1, yc), (x1 + 1, yc)])); a, b = s.bounds[0], s.bounds[2]
    g = joints(a, b, ox)
    if g:
        dim((a, yc), (g[0], yc), (a, yc), DS50)
        if len(g) > 1: dim((g[0], yc), (g[-1], yc), (g[0], yc), DS50, text='%d x 0.40' % round((g[-1] - g[0]) / MOD))
        dim((g[-1], yc), (b, yc), (g[-1], yc), DS50)
    s = longest(z, LineString([(xc, y0 - 1), (xc, y1 + 1)])); a, b = s.bounds[1], s.bounds[3]
    g = joints(a, b, oy)
    if g:
        dim((xc, a), (xc, g[0]), (xc, a), DS50, 90)
        if len(g) > 1: dim((xc, g[0]), (xc, g[-1]), (xc, g[0]), DS50, 90, text='%d x 0.40' % round((g[-1] - g[0]) / MOD))
        dim((xc, g[-1]), (xc, b), (xc, g[-1]), DS50, 90)
for k, z in ZONES.items():
    ox, oy, *_ = SETOUT[k]
    chains(k, z, ox, oy)

# ======================================================================= 6. tile hatches
for k, z in ZONES.items():
    ox, oy, *_ = SETOUT[k]
    holes = [h for h in FIXED_HOLES] + text_boxes(z)
    tile_hatch(z, holes, ox, oy)

# ======================================================================= 7. title block + legend
E('C956').text = 'R - SH - JA - ARCH - 005 - R02'
E('C953').text = '\\pxt10;27  DEC, 2026'
E('C955').text = '\\pxqc;Eng / ABDELRAHMAN SAMY'
RH = 0.452
for i, (sw, desc) in enumerate((('thr', 'MARBLE THRESHOLD\\P(DOOR OF STAIR HOUSE)'),
                                ('ej', 'EXPANSION JOINT 10 mm\\PBACKER ROD + PU SEALANT'))):
    yt = -14.773 - RH * i; yb = yt - RH
    m.add_line((4582.361, yb), (4586.207, yb), dxfattribs={'layer': 'A-DETL-THIN'})
    t = E('690DA').copy(); m.add_entity(t); t.translate(0, yt - (-14.321) + 0.0, 0); t.text = desc
    if sw == 'thr':
        fill(rect(4582.62, yb + 0.11, 4583.18, yt - 0.11), 'A-TILE-ANNO', 'ANSI31', 0.004); PL(rect(4582.62, yb + 0.11, 4583.18, yt - 0.11), closed=True)
    else:
        h = m.add_hatch(color=256, dxfattribs={'layer': '.'}); h.paths.add_polyline_path(rect(4582.55, (yb + yt) / 2 - 0.012, 4583.25, (yb + yt) / 2 + 0.012), is_closed=True)
for h in ('C95F', 'C960', 'C961'):
    l = E(h); s_, e_ = l.dxf.start, l.dxf.end
    if s_.y < e_.y: l.dxf.start = (s_.x, -14.773 - 2 * RH)
    else: l.dxf.end = (e_.x, -14.773 - 2 * RH)

# ======================================================================= 8. SHEET 2 model content
# ---- 8a maid room roof plan (tender A6: S.S.L +3.75, parapet 100 mm), drawn at +80 m in x
MX = 80.0
def mx(p): return (p[0] + MX, p[1])
ML = [mx(p) for p in rect(4546.903, -21.666, 4549.403, -18.816)]
MI = [mx(p) for p in rect(4547.006, -21.666, 4549.301, -18.918)]
par = Polygon(ML).difference(Polygon(MI))
for g in ([par] if par.geom_type == 'Polygon' else list(par.geoms)):
    fill(poly_pts(g), 'A-SECT-HATCH', 'SOLID'); PL(poly_pts(g), 'A-SECT', True)
wall = [mx(p) for p in rect(4546.703, -21.906, 4550.10, -21.666)]
fill(wall, 'A-SECT-HATCH', 'ANSI31', 0.006); PL(wall, 'A-SECT', True)
PL([mx(p) for p in [(4546.703, -21.666), (4546.703, -18.586), (4549.633, -18.586), (4549.633, -21.666)]], 'A-TILE-ANNO', lt='DASHED')
MZ = Polygon(MI)
SETOUT['MAID'] = setout(MZ)
print('zone MAID size %.2fx%.2f min cut x %.3f y %.3f' % (2.295, 2.748, SETOUT['MAID'][2], SETOUT['MAID'][3]))
MD = Vec2(mx((4547.26, -19.17)))       # proposed outlet: outer corner, away from the house wall
m.add_circle(MD, 0.075, dxfattribs={'layer': 'A-TILE-ANNO'}); m.add_circle(MD, 0.045, dxfattribs={'layer': 'A-TILE-ANNO'})
T('R.D', (MD.x, MD.y - 0.15), 0.07)
hi = Vec2(mx((4549.00, -21.35)))
u = (MD - hi).normalize(); e = MD - u * 0.16
PL([hi, e], w=0.006); hb = e - u * 0.08; n = Vec2(-u.y, u.x) * 0.03
fill([hb + n, hb - n, e], 'A-TILE-ANNO')
nrm = Vec2(u.y, -u.x) if u.y < 0 else Vec2(-u.y, u.x)
if nrm.x < 0: nrm = -nrm
T('1 % slope', (hi + MD) / 2 + nrm * 0.13, 0.09, rot=math.degrees(math.atan2(-u.y, -u.x)))
level_tag((MD.x + 0.40, MD.y + 0.02), MAID_FFL)
level_tag((hi.x - 1.20, hi.y + 0.10), round(MAID_FFL + SLOPE * (hi - MD).magnitude, 2))
T('FF10', (mx((4547.55, 0))[0], -20.75), 0.14)
T('EF04', (mx((4549.24, 0))[0], -19.12), 0.09, TA.MIDDLE_RIGHT)
T('FIRST FLOOR WALL', (mx((4548.40, 0))[0], -22.00), 0.07)
T('SLAB EDGE', (mx((4548.15, 0))[0], -18.52), 0.07)
T('MAID ROOM ROOF PLAN', (mx((4548.15, 0))[0], -22.35), 0.13)
T('S.S.L +3.75 (TENDER A6)  -  SCALE 1:50', (mx((4548.15, 0))[0], -22.55), 0.08)
ox, oy, *_ = SETOUT['MAID']
chains('MAID', MZ, ox, oy, xpref=mx((4548.95, 0))[0])
dim(mx((4546.903, -18.816)), mx((4549.403, -18.816)), (0, -18.30), DS50)
dim(mx((4549.403, -21.666)), mx((4549.403, -18.816)), (mx((4549.403, 0))[0] + 0.40, 0), DS50, 90)
tile_hatch(MZ, text_boxes(MZ) + [box(MD.x - 0.09, MD.y - 0.09, MD.x + 0.09, MD.y + 0.09)], ox, oy)

# ---- 8b section / detail drawing kit (true size, metres)
BUILD = DRAIN_FFL - SSL                       # 0.25 from slab to finish at the drains
LAYERS = [  # thickness, pattern, scale
    (0.012, 'SOLID', 1), (0.050, 'AR-SAND', 0.0012), (None, 'DOTS', 0), (0.030, 'AR-CONC', 0.0015),
    (0.002, 'SOLID', 1), (0.080, 'ANSI37', 0.006), (0.002, 'SOLID', 1)]
SAND = round(BUILD - sum(t for t, *_ in LAYERS if t), 3)        # balance at the drain
LAYERS[2] = (SAND, 'DOTS', 0)
th = [t for t, *_ in LAYERS]
SLAB_T = 0.16   # drawn only (break line under); slab design is not part of this drawing
def stack_y(oy, lv):
    """layer boundaries (top -> bottom) at a point whose finish level is lv"""
    ys = [oy + (lv - SSL)]
    for t in th[:3]: ys.append(ys[-1] - t)
    ys += [oy + th[6] + th[5] + th[4], oy + th[6] + th[5], oy + th[6], oy]
    return ys
def build_column(x0, x1, ffl0, ffl1, sx, oy):
    ys0, ys1 = stack_y(oy, ffl0), stack_y(oy, ffl1)
    for i, (t, pat, sc) in enumerate(LAYERS):
        pts = [(sx + x0, ys0[i + 1]), (sx + x1, ys1[i + 1]), (sx + x1, ys1[i]), (sx + x0, ys0[i])]
        if pat == 'SOLID': fill(pts, 'A-SECT-HATCH', 'SOLID')
        elif pat == 'DOTS': fill(pts, 'A-SECT-HATCH', 'AR-SAND', 0.003)
        else: fill(pts, 'A-SECT-HATCH', pat, sc)
        PL(pts, 'A-SECT', True)
def zig(xa, xb, y):
    xm = (xa + xb) / 2; z = 0.03
    PL([(xa - 0.02, y), (xm - z, y), (xm - z / 2, y + z), (xm + z / 2, y - z), (xm + z, y), (xb + 0.02, y)], 'A-SECT')
def vzig(x, ya, yb, z=0.03):
    ym = (ya + yb) / 2
    PL([(x, ya - 0.02), (x, ym - z), (x - z, ym - z / 2), (x + z, ym + z / 2), (x, ym + z), (x, yb + 0.02)], 'A-SECT')
def slab(sx, x0, x1, oy, t=SLAB_T):
    pts = rect(sx + x0, oy - t, sx + x1, oy)
    fill(pts, 'A-SECT-HATCH', 'ANSI31', 0.010 * t / SLAB_T if t < SLAB_T else 0.010)
    PL([(sx + x0, oy - t), (sx + x0, oy), (sx + x1, oy), (sx + x1, oy - t)], 'A-SECT')
    zig(sx + x0, sx + x1, oy - t)
def balloon(n, tip, at, r):
    m.add_circle(at, r, dxfattribs={'layer': 'A-SECT'}); T(str(n), at, r * 1.1, lay='A-SECT')
    v = Vec2(tip) - Vec2(at); e = Vec2(at) + v.normalize() * r
    m.add_line(e, tip, dxfattribs={'layer': 'A-SECT'}); m.add_circle(tip, r * 0.12, dxfattribs={'layer': 'A-SECT'})
def balloons(oy, lv, x_tip0, dx_tip, x_col, y_top, r, gap):
    """8 balloons stacked in a column at x_col, leaders to each layer (1..7) and the slab (8); no crossing"""
    ys = stack_y(oy, lv); mids = [(ys[i] + ys[i + 1]) / 2 for i in range(7)] + [oy - SLAB_T * 0.35]
    for i in range(8):
        balloon(i + 1, (x_tip0 + dx_tip * i, mids[i]), (x_col, y_top - gap * i), r)
def lvl(x, y, s, sub, h=0.05, left=False):
    """level mark: triangle on the line, both texts ABOVE the line (never over hatch)"""
    w = h
    PL([(x - 0.10, y), (x + 0.10, y)], 'A-SECT')
    fill([(x, y), (x - w / 2, y + w * 0.8), (x + w / 2, y + w * 0.8)], 'A-SECT', 'SOLID')
    tx = x - 0.13 if left else x + 0.13
    T(s, (tx, y + h * 1.35), h, TA.BOTTOM_RIGHT if left else TA.BOTTOM_LEFT, 'A-SECT')
    T(sub, (tx, y + h * 0.25), h * 0.8, TA.BOTTOM_RIGHT if left else TA.BOTTOM_LEFT, 'A-SECT')
def wall(sx, x0, x1, oy, top, break_top=False):
    y1 = oy + (top - SSL)
    fill(rect(sx + x0, oy, sx + x1, y1), 'A-SECT-HATCH', 'ANSI31', 0.010)
    if break_top:
        PL([(sx + x0, y1), (sx + x0, oy), (sx + x1, oy), (sx + x1, y1)], 'A-SECT'); zig(sx + x0, sx + x1, y1)
    else: PL(rect(sx + x0, oy, sx + x1, y1), 'A-SECT', True)
def skirting(sx, xface, side, oy, lv, t=0.012):
    y0 = oy + (lv - SSL)
    pts = rect(sx + xface, y0, sx + xface + t, y0 + 0.20) if side > 0 else rect(sx + xface - t, y0, sx + xface, y0 + 0.20)
    fill(pts, 'A-SECT-HATCH', 'SOLID'); PL(pts, 'A-SECT', True)
def upturn(sx, xface, oy, lv):
    PL([(sx + xface, oy), (sx + xface, oy + (lv - SSL) + 0.20)], 'A-SECT', w=0.004)
def joint_gap(sx, xj, oy, lv, w=0.010):
    """10 mm joint through tile + mortar + sand (down to the sloped concrete): sealant on backer rod"""
    yt = oy + (lv - SSL); depth = th[0] + th[1] + th[2]
    fill(rect(sx + xj - w / 2, yt - depth, sx + xj + w / 2, yt + 0.0005), 'A-SECT-HATCH', 'SOLID')
    return yt
def leader_text(s, tip, at, h, al=TA.MIDDLE_LEFT):
    T(s, at, h, al, 'A-SECT')
    end = (at[0] - h * 0.3, at[1]) if al == TA.MIDDLE_LEFT else (at[0] + h * 0.3, at[1])
    m.add_line(tip, end, dxfattribs={'layer': 'A-SECT'}); m.add_circle(tip, h * 0.12, dxfattribs={'layer': 'A-SECT'})

# ---- 8c SECTION 1-1 (E-W at y = -26.00: existing joint x 4550.724, drain D1, east parapet T.O.P +8.25) 1:20
S1X, S1Y = 4720.0, -60.0
segs1 = [(4550.45, 4551.35), (4553.30, 4554.95)]
GAP = 0.30
def s1x(px):
    if px <= segs1[0][1]: return px - segs1[0][0]
    return (segs1[0][1] - segs1[0][0]) + GAP + (px - segs1[1][0])
def lv1(px): return DRAIN_FFL + SLOPE * abs(D1.x - min(px, 4554.503))
FACE1 = 4554.503
build_column(s1x(4550.45), s1x(4551.35), lv1(4550.45), lv1(4551.35), S1X, S1Y)
build_column(s1x(4553.30), s1x(FACE1), lv1(4553.30), lv1(FACE1), S1X, S1Y)
slab(S1X, s1x(4550.45), s1x(4551.35), S1Y); slab(S1X, s1x(4553.30), s1x(4554.95), S1Y)
for px in (4550.45, 4551.35, 4553.30):
    vzig(S1X + s1x(px), S1Y - SLAB_T, S1Y + 0.25)
wall(S1X, s1x(FACE1), s1x(4554.743), S1Y, 8.25)
skirting(S1X, s1x(FACE1), -1, S1Y, lv1(FACE1)); upturn(S1X, s1x(FACE1), S1Y, lv1(FACE1))
yj = joint_gap(S1X, s1x(JX), S1Y, lv1(JX))
joint_gap(S1X, s1x(FACE1) - 0.017, S1Y, lv1(FACE1))
dx_ = S1X + s1x(D1.x); yt = S1Y + (DRAIN_FFL - SSL)
PL(rect(dx_ - 0.075, yt - 0.006, dx_ + 0.075, yt + 0.002), 'A-SECT', True)
PL([(dx_ - 0.075, yt - 0.006), (dx_ - 0.04, S1Y), (dx_ - 0.04, S1Y - SLAB_T - 0.10)], 'A-SECT')
PL([(dx_ + 0.075, yt - 0.006), (dx_ + 0.04, S1Y), (dx_ + 0.04, S1Y - SLAB_T - 0.10)], 'A-SECT')
T('R.D', (dx_, S1Y - SLAB_T - 0.17), 0.045, lay='A-SECT')
lvl(S1X + s1x(4551.20), S1Y + lv1(4551.20) - SSL, '%+.2f' % lv1(4551.20), 'F.F.L', left=True)
T('E.J', (S1X + s1x(JX), yj + 0.20), 0.045, lay='A-SECT')
m.add_line((S1X + s1x(JX), yj + 0.17), (S1X + s1x(JX), yj + 0.01), dxfattribs={'layer': 'A-SECT'})
lvl(S1X + s1x(D1.x) - 0.25, yt, '%+.2f' % DRAIN_FFL, 'F.F.L AT DRAIN', left=True)
T('1 %', (S1X + s1x(4553.40), yt + 0.07), 0.045, TA.BOTTOM_LEFT, 'A-SECT')
lvl(S1X + s1x(4554.743) + 0.12, S1Y + (8.25 - SSL), '+8.25', 'T.O.P')
lvl(S1X + s1x(4554.95) + 0.12, S1Y, '+7.15', 'S.S.L')
xf = S1X + s1x(FACE1)
leader_text('EF04 SKIRTING 20 cm', (xf - 0.006, yt + 0.15), (xf - 0.50, yt + 0.42), 0.045, TA.MIDDLE_RIGHT)
balloons(S1Y, lv1(4550.45), S1X + 0.06, 0.03, S1X - 0.30, S1Y + 0.62, 0.045, 0.105)
T('SECTION 1-1', (S1X + 1.40, S1Y - 0.47), 0.10, lay='A-SECT')
T('SCALE 1:20', (S1X + 1.40, S1Y - 0.59), 0.055, lay='A-SECT')

# ---- 8d SECTION 2-2 (N-S at x = 4550.25: stair-house door + marble threshold, new joint, wall 93D0E) 1:20
S2X, S2Y = 4740.0, -60.0
segs2 = [(-30.85, -32.20), (-34.10, -35.00), (-37.10, -37.95)]   # plan y (north -> south = left -> right)
def s2x(py):
    acc = 0.0
    for a, b in segs2:
        if b <= py <= a: return acc + (a - py)
        acc += (a - b) + GAP
    raise ValueError(py)
def lv2(py): return DRAIN_FFL + SLOPE * (Vec2(4550.25, py) - D2).magnitude
LAND = 7.50   # stair landing F.F.L (tender A7)
xw0, xw1 = s2x(-31.343), s2x(-31.623)
xa0 = s2x(-30.85)
# stair house floor (outline only - its build-up belongs to the stair drawings)
PL([(S2X + xa0, S2Y + (LAND - SSL)), (S2X + xw0, S2Y + (LAND - SSL)), (S2X + xw0, S2Y)], 'A-SECT')
T('STAIR HOUSE', (S2X + (xa0 + xw0) / 2 + 0.02, S2Y + 0.17), 0.04, lay='A-SECT')
thr = rect(S2X + xw0, S2Y + (LAND - SSL) - 0.03, S2X + xw1, S2Y + (LAND - SSL))
fill(thr, 'A-SECT-HATCH', 'ANSI31', 0.004); PL(thr, 'A-SECT', True)
PL(rect(S2X + xw0, S2Y, S2X + xw1, S2Y + (LAND - SSL) - 0.03), 'A-SECT', True)
fill(rect(S2X + xw0, S2Y, S2X + xw1, S2Y + (LAND - SSL) - 0.03), 'A-SECT-HATCH', 'ANSI31', 0.010)
slab(S2X, xa0, s2x(-32.20), S2Y)
build_column(xw1, s2x(-32.20), lv2(-31.623), lv2(-32.20), S2X, S2Y)
build_column(s2x(-34.10), s2x(-35.00), lv2(-34.10), lv2(-35.00), S2X, S2Y)
build_column(s2x(-37.10), s2x(-37.462), lv2(-37.10), lv2(-37.462), S2X, S2Y)
slab(S2X, s2x(-34.10), s2x(-35.00), S2Y); slab(S2X, s2x(-37.10), s2x(-37.95), S2Y)
for py in (-32.20, -34.10, -35.00, -37.10):
    vzig(S2X + s2x(py), S2Y - SLAB_T, S2Y + 0.25)
vzig(S2X + xa0, S2Y - SLAB_T, S2Y + 0.40)
xw2, xw3 = s2x(-37.462), s2x(-37.702)
wall(S2X, xw2, xw3, S2Y, 8.10, break_top=True)
skirting(S2X, xw2, -1, S2Y, lv2(-37.462)); upturn(S2X, xw2, S2Y, lv2(-37.462))
joint_gap(S2X, xw2 - 0.017, S2Y, lv2(-37.462))
skirting(S2X, xw1, +1, S2Y, lv2(-31.623)); upturn(S2X, xw1, S2Y, lv2(-31.623))
joint_gap(S2X, xw1 + 0.017, S2Y, lv2(-31.623))
yj2 = joint_gap(S2X, s2x(JY2), S2Y, lv2(JY2))
T('E.J', (S2X + s2x(JY2), yj2 + 0.20), 0.045, lay='A-SECT')
m.add_line((S2X + s2x(JY2), yj2 + 0.17), (S2X + s2x(JY2), yj2 + 0.01), dxfattribs={'layer': 'A-SECT'})
lvl(S2X + s2x(-30.90), S2Y + (LAND - SSL), '+7.50', 'STAIR LANDING')
lvl(S2X + s2x(-32.08), S2Y + (lv2(-32.08) - SSL), '%+.2f' % lv2(-32.08), 'F.F.L', left=True)
lvl(S2X + s2x(-34.15), S2Y + (lv2(-34.15) - SSL), '%+.2f' % lv2(-34.15), 'F.F.L')
lvl(S2X + s2x(-37.95) + 0.12, S2Y, '+7.15', 'S.S.L')
xt = S2X + (xw0 + xw1) / 2; yl = S2Y + (LAND - SSL)
leader_text('MARBLE THRESHOLD', (xt, yl - 0.012), (xt + 0.10, yl + 0.34), 0.045)
leader_text('EF04 SKIRTING 20 cm', (S2X + xw2 - 0.006, S2Y + (lv2(-37.462) - SSL) + 0.15),
            (S2X + xw2 - 0.12, S2Y + (lv2(-37.462) - SSL) + 0.42), 0.045, TA.MIDDLE_RIGHT)
T('WALL (HEIGHT AS ARCH.)', (S2X + (xw2 + xw3) / 2, S2Y + (8.10 - SSL) + 0.09), 0.04, lay='A-SECT')
T('SECTION 2-2', (S2X + 1.95, S2Y - 0.47), 0.10, lay='A-SECT')
T('SCALE 1:20', (S2X + 1.95, S2Y - 0.59), 0.055, lay='A-SECT')

# ---- 8e DETAIL A (perimeter joint + skirting at parapet) and DETAIL B (expansion joint), 1:10
HN = 0.024    # note height at 1:10 (2.4 mm)
def det_slab(sx, x0, x1, oy):
    pts = rect(sx + x0, oy - 0.10, sx + x1, oy)
    fill(pts, 'A-SECT-HATCH', 'ANSI31', 0.005)
    PL([(sx + x0, oy - 0.10), (sx + x0, oy), (sx + x1, oy), (sx + x1, oy - 0.10)], 'A-SECT'); zig(sx + x0, sx + x1, oy - 0.10)
def sealant_joint(x, ytop):
    fill(rect(x - 0.005, ytop - (th[0] + th[1] + th[2]), x + 0.005, ytop - 0.016), 'A-SECT-HATCH', 'AR-SAND', 0.0008)
    PL(rect(x - 0.005, ytop - (th[0] + th[1] + th[2]), x + 0.005, ytop), 'A-SECT', True)
    fill(rect(x - 0.005, ytop - 0.008, x + 0.005, ytop), 'A-SECT-HATCH', 'SOLID')
    m.add_circle((x, ytop - 0.012), 0.0045, dxfattribs={'layer': 'A-SECT'})
AX, AY = 4760.0, -60.0
LVA = 7.43
ya = AY + (LVA - SSL)
fill(rect(AX - 0.12, AY, AX, ya + 0.27), 'A-SECT-HATCH', 'ANSI31', 0.005)
PL([(AX - 0.12, ya + 0.27), (AX - 0.12, AY), (AX, AY), (AX, ya + 0.27)], 'A-SECT'); zig(AX - 0.12, AX, ya + 0.27)
T('PARAPET', (AX - 0.06, ya + 0.32), HN * 0.8, lay='A-SECT')
build_column(0.0, 0.40, LVA, LVA, AX, AY)
det_slab(AX, -0.12, 0.40, AY)
vzig(AX + 0.40, AY - 0.10, ya + 0.04)
fill(rect(AX, ya, AX + 0.012, ya + 0.20), 'A-SECT-HATCH', 'SOLID'); PL(rect(AX, ya, AX + 0.012, ya + 0.20), 'A-SECT', True)
PL([(AX, AY), (AX, ya + 0.20)], 'A-SECT', w=0.002)
sealant_joint(AX + 0.017, ya)
NX = AX + 0.13
leader_text('EF04 CERAMIC SKIRTING 20 cm', (AX + 0.006, ya + 0.16), (NX, ya + 0.36), HN)
leader_text('W.P. COATING TURNED UP 20 cm', (AX, ya + 0.08), (NX, ya + 0.31), HN)
leader_text('PU SEALANT', (AX + 0.017, ya - 0.004), (NX, ya + 0.26), HN)
leader_text('BACKER ROD', (AX + 0.017 + 0.004, ya - 0.012), (NX, ya + 0.21), HN)
leader_text('10 mm PERIMETER JOINT', (AX + 0.017, ya - 0.10), (NX, ya + 0.16), HN)
balloons(AY, LVA, AX + 0.22, 0.016, AX + 0.53, ya + 0.02, 0.018, 0.045)
T('DETAIL A', (AX + 0.14, AY - 0.20), 0.05, lay='A-SECT')
T('PERIMETER JOINT + SKIRTING  -  SCALE 1:10', (AX + 0.14, AY - 0.26), HN, lay='A-SECT')
BX, BY = 4770.0, -60.0
LVB = 7.44
yb = BY + (LVB - SSL)
build_column(-0.20, 0.20, LVB, LVB, BX, BY)
det_slab(BX, -0.20, 0.20, BY)
vzig(BX - 0.20, BY - 0.10, yb + 0.04); vzig(BX + 0.20, BY - 0.10, yb + 0.04)
sealant_joint(BX, yb)
leader_text('PU SEALANT (GREY)', (BX, yb - 0.004), (BX + 0.08, yb + 0.26), HN)
leader_text('BACKER ROD', (BX + 0.004, yb - 0.012), (BX + 0.08, yb + 0.21), HN)
leader_text('JOINT FILLER DOWN TO', (BX, yb - 0.10), (BX + 0.08, yb + 0.16), HN)
T('SLOPED CONCRETE', (BX + 0.08, yb + 0.125), HN, TA.MIDDLE_LEFT, 'A-SECT')
leader_text('JOINT WIDTH 10 mm', (BX - 0.005, yb + 0.002), (BX - 0.08, yb + 0.21), HN, TA.MIDDLE_RIGHT)
T('DETAIL B', (BX, BY - 0.20), 0.05, lay='A-SECT')
T('EXPANSION JOINT  -  SCALE 1:10', (BX, BY - 0.26), HN, lay='A-SECT')

# ---- 8f layers key
KX, KY = 4700.0, -60.0
KEY = [('FF10 CERAMIC TILES 40x40 cm GREY, 12 mm', 'JOINTS 3 mm'), ('CEMENT MORTAR BED 50 mm', ''),
       ('CLEAN SAND FILLING', 'BALANCE TO F.F.L (%d mm AT DRAIN)' % round(SAND * 1000)),
       ('LIGHTWEIGHT SLOPED CONCRETE 2500 psi', 'MIN. 30 mm AT DRAIN, AVG. 70 mm, SLOPE 1 %'),
       ('GEOTEXTILE GT 120 (120 g/m2)', 'PROTECTION LAYER'),
       ('SPRAY POLYURETHANE FOAM 80 mm (AVG.)', '40 kg/m3 - THERMAL INSULATION'),
       ('WATERPROOFING COATING', '2 COATS x 250 MICRON'),
       ('R.C. SLAB - S.S.L: ROOF +7.15', 'UPPER ROOF +10.85 / MAID ROOM ROOF +3.75')]
T('ROOF BUILD-UP (TOP TO BOTTOM)', (KX, KY + 0.10), 0.10, TA.MIDDLE_LEFT, 'A-SECT')
for i, (a, b) in enumerate(KEY):
    y = KY - 0.22 - 0.34 * i
    m.add_circle((KX + 0.08, y), 0.075, dxfattribs={'layer': 'A-SECT'}); T(str(i + 1), (KX + 0.08, y), 0.08, lay='A-SECT')
    T(a, (KX + 0.24, y + (0.06 if b else 0)), 0.08, TA.MIDDLE_LEFT, 'A-SECT')
    if b: T(b, (KX + 0.24, y - 0.07), 0.065, TA.MIDDLE_LEFT, 'A-SECT')
y = KY - 0.22 - 0.34 * 8
T('TOTAL AT DRAIN = %d mm (F.F.L +7.40 - S.S.L +7.15)' % round(BUILD * 1000), (KX, y), 0.07, TA.MIDDLE_LEFT, 'A-SECT')
T('E.J  = EXPANSION JOINT 10 mm (DETAIL B)', (KX, y - 0.17), 0.07, TA.MIDDLE_LEFT, 'A-SECT')
T('EF04 = CERAMIC SKIRTING 20 cm (DETAIL A)', (KX, y - 0.34), 0.07, TA.MIDDLE_LEFT, 'A-SECT')

# ======================================================================= 9. SHEET 2 layout
TBX = 60.0
for e in list(m):
    b = bb(e)
    if b and b[0] > 4581.5 and b[2] < 4590 and b[1] > -40 and b[3] < -9:
        c = e.copy(); m.add_entity(c); c.translate(TBX, 0, 0)
for e in m.query('MTEXT'):
    if e.dxf.insert.x > 4640 and e.dxf.insert.x < 4650 and 'ROOF FLOOR TILES PLAN' in e.plain_text().upper():
        e.text = e.text.replace('ROOF FLOOR TILES PLAN', 'MAID ROOM ROOF + SECTIONS')
L1 = d.layouts.get('ROOF FINAL')
L2 = d.layouts.new('ROOF SECTIONS')
skip = {'handle', 'owner', 'name', 'block_record_handle', 'viewport_handle', 'taborder'}
for k, v in L1.dxf_layout.dxfattribs().items():
    if k not in skip:
        try: L2.dxf_layout.dxf.set(k, v)
        except Exception: pass
L2.dxf_layout.dxf.taborder = 2
vp3 = [v for v in L1.query('VIEWPORT') if v.dxf.id == 3][0]
vt = L2.add_viewport(center=vp3.dxf.center, size=(vp3.dxf.width, vp3.dxf.height),
                     view_center_point=(vp3.dxf.view_center_point.x + TBX, vp3.dxf.view_center_point.y), view_height=vp3.dxf.view_height)
vt.dxf.layer = '0'; vt.frozen_layers = list(vp3.frozen_layers)
L2.add_lwpolyline(rect(-71.294, -162.728, 159.662, 261.058), close=True, dxfattribs={'layer': '0'})
tt = [e for e in L1.query('MTEXT')][0].copy(); L2.add_entity(tt); tt.text = tt.text.replace('ROOF FLOOR TILES PLAN', 'MAID ROOM ROOF + SECTIONS')
def vp(x0, y0, x1, y1, cx, cy, mm_per_m):
    v = L2.add_viewport(center=((x0 + x1) / 2, (y0 + y1) / 2), size=(x1 - x0, y1 - y0), view_center_point=(cx, cy),
                        view_height=(y1 - y0) / mm_per_m)
    v.dxf.layer = 'Defpoints'; return v
mzb = (MI[0][0], MI[0][1], MI[2][0], MI[2][1])
vp(-66, 160, 44, 256, (mzb[0] + mzb[2]) / 2 + 0.05, -20.40, 20)                  # maid plan 1:50
vp(48, 160, 156, 256, KX + 1.30, KY - 1.50, 25)                                  # key
vp(-66, 58, 156, 156, S1X + 1.45, S1Y + 0.32, 50)                                # section 1-1  1:20
vp(-66, -50, 156, 54, S2X + 2.00, S2Y + 0.12, 50)                                # section 2-2  1:20
vp(-66, -158, 44, -54, AX + 0.30, AY + 0.20, 100)                                # detail A 1:10
vp(48, -158, 156, -54, BX + 0.12, BY + 0.10, 100)                                # detail B 1:10

d.dxfversion = 'AC1015'
d.saveas(out)
print('SAND %.3f' % SAND); print('new dims', len(NEWDIMS)); print('saved', out)
