import math
"""FF toilets tile drawing R01 (consultant rejection R-482-JA-SD-ARC-0056-00).
Input: cleaned AC1015 dxf of FIRST FLOOR TILES R-00 (sheets: First floor plan, Toilet 01/02/03).
Output: R01 dxf (AC1015) with associative tile hatches (wall 60x30 / floor FF5 30x30, double 2mm joints)."""
import sys, math, ezdxf
from ezdxf import bbox
from ezdxf.math import Vec2
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

src, out = sys.argv[1:3]
d = ezdxf.readfile(src); msp = d.modelspace(); db = d.entitydb
def E(h): return db.get(h)
def kill(h):
    e = db.get(h)
    if e is not None and e.is_alive: msp.delete_entity(e)
def bb(e):
    b = bbox.extents([e], fast=False)
    return (b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y) if b.has_data else None

# ---------------- layers
if 'A-TILE-BNDRY' not in d.layers:
    _l = d.layers.add('A-TILE-BNDRY', color=8); _l.dxf.plot = 0; _l.off()
for ln, c in (('A-WALL Hatch', 8), ('A-FLOR-PATT', 8), ('A-TILE-ANNO', 7)):
    if ln not in d.layers: d.layers.add(ln, color=c)

# ---------------- configuration
T12H, T3H = 2.41, 2.50
FFL = {'T1': -29.763, 'T2': -12.939, 'T3': 2.712}
# zone (old grey SOLID fill) -> toilet, axis x, mode ('tile' = tile centred on axis, 'joint' = joint on axis), vertical chain side
ZONES = {
    '190C560': ('T1', 5034.403, 'tile',  'L'),   # SEC 01 east wall: WC + window W02
    '190C559': ('T1', 5019.7295, 'tile', 'L'),   # SEC 02 north wall: niche
    '190C55A': ('T1', 5024.0535, 'joint', 'R'),  # SEC 03 south wall: wall centre
    '190C55D': ('T1', 5028.876, 'joint', 'R'),   # SEC 04 west wall: door jamb = wall centre
    '190AB63': ('T2', 5022.969, 'joint', 'R'),   # SEC 01 (was 2nd SEC 03) east wall: door jamb
    '190AB67': ('T2', 5013.8075, 'joint', 'R'),  # SEC 02 north wall: niche
    '190AB64': ('T2', 5018.823, 'joint', 'L'),   # SEC 03 south wall: wall centre
    '190AB62': ('T2', 5026.6265, 'tile', 'L'),   # SEC 04 west wall: WC (+ shower)
    '1913121': ('T3', 5024.3505, 'tile', 'L'),   # SEC 01: wall centre
    '1911D45': ('T3', 5013.6345, 'tile', 'L'),   # SEC 02 north wall: WC (+ shower)
    '1911E61': ('T3', 5019.416, 'tile', 'L'),    # SEC 03 south wall: door
    '1913F9C': ('T3', 5028.476, 'tile', 'L'),    # SEC 04: wall centre
}
SHOWER = {'190C560': 5033.444, '190AB62': 5027.468, '1911D45': 5014.493}
NICHE_EXTRA = {'1913121': [(5024.323, 3.912, 5025.021, 4.312)]}
FIX_INS = ['1904B3B', '19043D3', '1901D30', '1901D2E', '1901D2F', '191FAA7', '191FAD6', '1913242', '1913243', '1913244']

ROOMS = {   # toilet plan floor polygons (tile face) + joint origin (x0, y0)
    'T1': ([(5018.307, -25.225), (5020.564, -25.225), (5020.564, -24.365), (5020.364, -24.365), (5020.364, -23.565), (5018.307, -23.565)], (5019.1855, -24.9455)),
    'T2': ([(5012.946, -7.497), (5014.206, -7.497), (5014.206, -7.447), (5015.256, -7.447), (5015.256, -5.687), (5012.946, -5.687)], (5014.101, -6.742)),
    'T3': ([(5012.352, 8.167), (5014.812, 8.167), (5014.812, 9.752), (5014.04, 9.752), (5014.04, 9.583), (5012.352, 9.583)], (5013.432, 8.725)),
}
PLAN_FIX = {
    'T1': [(5018.300, -23.875, 5019.035, -23.560), (5020.235, -23.995, 5020.276, -23.677)],   # basin+T.S.P, shower bar
    'T2': [(5012.940, -7.160, 5013.570, -6.705), (5014.575, -6.065, 5015.262, -5.680), (5013.095, -6.222, 5013.135, -5.904)],
    'T3': [(5012.330, 8.575, 5012.700, 9.100), (5014.305, 8.160, 5014.620, 8.476), (5014.337, 9.589, 5014.655, 9.630)],
}
PLAN_INS = {'T1': ['18FBDBF', '191D23F', '18FD99F'], 'T2': [], 'T3': ['190A152', '191B5DE']}
DRAIN_T2 = (5013.359, -7.435, 5013.513, -7.281)
FFPLAN_OFF = {'T1': (-25.392, 7.499), 'T2': (-25.108, -4.684), 'T3': (-24.720, -25.849)}

# ---------------- 1. old grey fills, tile dims, big room names
for h in list(ZONES) + ['191F98A_dummy']:
    pass
ZPOLY = {}
for hz in ZONES:
    h = E(hz); ZPOLY[hz] = [(round(e.start[0], 4), round(e.start[1], 4)) for e in h.paths[0].edges]
    kill(hz)
TILE_DIMS = """1908CE2 1908CE3 1908CE4 1908CE5 1908CE6 1908CE7 1908CE8 1908CE9 1908CEA 1908CEB 1908CEC 1908DD4 1909002
1908DFD 1908DFE 1908DFF 1908E00 1908E01 1908E02 1908E03 1908E04 1908E05 1908F6F 1908F87 1908F9F 1908FEE
1907AC9 1907ACC 1907ACF 1907AD8 1907AF0 1907AF1 1907AF2 1907AF3 1907AF4 1907AF5 1907AF6 1907AF7 1907AF8 1907AF9 1909020
1906FF7 190700F 1907027 19073D7 190740E 190744C 1907462 1907478 190748E 19074A4 19074BA 19074D0 19074E6 19074FC
190119D 19011EA 1901200 1901216 190122C 1901242 1901258 190126E 1901284 190129A 1901454 1901489 1901498 19014AB
19018B7 19018B8 19018B9 19018BA 19018BB 19018BC 19018BD 19018BE 19018BF 19018C0 19018D9 1901D45 1901DAB 1901DAC 1901DAD 1901DAE
190301B 190301C 190301D 190301E 190301F 1903020 1903021 1903022 1903023 1903024 1903025 190310D 1903190 19031B8 19031CE 19031E1
1903C24 1903C25 1903C26 1903C27 1903C28 1903C29 1903C2A 1903C2B 1903C2C 1903C2D 1903C2E 1903C2F 1903C33 1903F77 1903F8A 1904BEF
191FAE0 191FB27 191FB36 191FB45 191FB54 191FB63 191FB72 191FB81 191FB90 191FBDE 191FBFF 191FC17 191FC2F 191FC47 191FE8B 191FFEC
191FD0B 191FD0E 191FD11 191FD14 191FD17 191FDD3 191FE40 191FFD6 191FE5F 191FEA1 191FEB9 191FECF 191FFC0
191FE75 191FEED 191FF5D 191FF75 191FF8B
18FC582 18FC5A6 18FC5C2 18FC5DE 18FC5FA 18FC616 18FC632 18FC6C9 18FC6EC 18FC708 18FC724 18FC740 18FC75C 18FBF75
191FA81 1905909 190A134 190AA4C 1903137 1909127 1901113 19018B0 19010E2 19018AF""".split()
for h in TILE_DIMS: kill(h)
# plan tile dims of T2/T3 (measurement < 0.35 or tile-run total 1.96, fully inside the room)
for t in ('T2', 'T3'):
    rp = Polygon(ROOMS[t][0]).buffer(0.03)
    for e in list(msp.query('DIMENSION')):
        b = bb(e)
        if b and rp.contains(box(*b)) and (e.get_measurement() < 0.35 or abs(e.get_measurement() - 1.96) < 0.005):
            msp.delete_entity(e)

# ---------------- 2. old tile joints (pairs of lines 2 mm apart) inside zones / rooms
def segs_of(e):
    if e.dxftype() == 'LINE': return [(Vec2(e.dxf.start), Vec2(e.dxf.end))]
    if e.dxftype() == 'LWPOLYLINE' and len(e) == 2 and not e.closed:
        p = [Vec2(q[:2]) for q in e.get_points()]; return [(p[0], p[1])]
    return None
lines = []
for e in msp.query('LINE LWPOLYLINE'):
    s = segs_of(e)
    if not s: continue
    a, b = s[0]
    if abs(a.y - b.y) < 1e-4: lines.append((e, 'H', a.y, min(a.x, b.x), max(a.x, b.x)))
    elif abs(a.x - b.x) < 1e-4: lines.append((e, 'V', a.x, min(a.y, b.y), max(a.y, b.y)))
regions = []
for hz, pts in ZPOLY.items():
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    regions.append((min(xs), min(ys), max(xs), max(ys)))
for t, (poly, _) in ROOMS.items():
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    regions.append((min(xs), min(ys), max(xs), max(ys)))
from collections import defaultdict
idx = defaultdict(list)
for L in lines: idx[(L[1], round(L[2], 2))].append(L)
dead = set()
for (x0, y0, x1, y1) in regions:
    for L in lines:
        e, k, c, lo, hi = L
        if k == 'H':
            if not (y0 + 0.004 < c < y1 - 0.004 and lo > x0 - 0.008 and hi < x1 + 0.008 and hi - lo > 0.04): continue
        else:
            if not (x0 + 0.004 < c < x1 - 0.004 and lo > y0 - 0.008 and hi < y1 + 0.008 and hi - lo > 0.04): continue
        # needs a partner 2 mm away overlapping
        part = False
        for key in ((k, round(c + 0.002, 2)), (k, round(c - 0.002, 2)), (k, round(c, 2))):
            for M in idx[key]:
                if M[0] is e: continue
                if 0.0012 < abs(M[2] - c) < 0.0028 and min(hi, M[4]) - max(lo, M[3]) > 0.03: part = True; break
            if part: break
        if part: dead.add(e.dxf.handle)
for h in dead: kill(h)
print('joint lines removed', len(dead))
# old dim ticks left as loose 45deg lines, and old tile-top lines at FFL+2.70
nt = 0
for e in list(msp.query('LINE')):
    a, b = Vec2(e.dxf.start), Vec2(e.dxf.end); v = b - a
    if 0.03 < v.magnitude < 0.26 and abs(abs(v.x) - abs(v.y)) < 0.01:
        m_ = a.lerp(b)
        if any(x0 - 0.02 < m_.x < x1 + 0.02 and y0 - 0.06 < m_.y < y1 + 0.06 for (x0, y0, x1, y1) in regions):
            msp.delete_entity(e); nt += 1
for hz, pts in ZPOLY.items():
    t = ZONES[hz][0]; ytop = FFL[t] + 2.70; xs = [p[0] for p in pts]
    for L in lines:
        e, k, c, lo, hi = L
        if e.is_alive and k == 'H' and abs(c - ytop) < 0.013 and lo > min(xs) - 0.03 and hi < max(xs) + 0.03: msp.delete_entity(e); nt += 1
print('ticks / tile-top lines removed', nt)
# leftover single joint lines in wall zones; stray diagonal lines in zones and rooms
zregs = []
for hz, pts in ZPOLY.items():
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]; zregs.append((min(xs), FFL[ZONES[hz][0]], max(xs), FFL[ZONES[hz][0]] + 2.71))
rpolys = [Polygon(pl).buffer(-0.01) for pl, _ in ROOMS.values()]
for e in list(msp.query('LINE LWPOLYLINE')):
    if not e.is_alive or e.dxf.layer not in ('0',): continue
    sg = segs_of(e)
    if not sg: continue
    a, b = sg[0]; L = (b - a).magnitude
    if L < 0.15: continue
    axis = abs(a.x - b.x) < 1e-4 or abs(a.y - b.y) < 1e-4
    if abs(a.y - b.y) < 2e-3:
        inz = any(x0 - 0.012 < min(a.x, b.x) and max(a.x, b.x) < x1 + 0.012 and y0 + 0.01 < a.y < y1 - 0.01 for x0, y0, x1, y1 in zregs)
    elif abs(a.x - b.x) < 2e-3:
        inz = any(y0 - 0.012 < min(a.y, b.y) < y0 + 2.3 and max(a.y, b.y) < y0 + 3.1 and x0 + 0.01 < a.x < x1 - 0.01 for x0, y0, x1, y1 in zregs)
    else:
        inz = any(x0 + 0.01 < min(a.x, b.x) and max(a.x, b.x) < x1 - 0.01 and y0 + 0.01 < min(a.y, b.y) and max(a.y, b.y) < y1 - 0.01 for x0, y0, x1, y1 in zregs)
    inr = any(rp.contains(Polygon([(a.x, a.y), (b.x, b.y), (b.x + 1e-4, b.y + 1e-4)])) for rp in rpolys)
    if (inz and (axis and L >= 0.25 or not axis)) or (inr and not axis):
        msp.delete_entity(e)
for e in list(msp.query('LWPOLYLINE LINE')):
    if e.dxf.layer == 'G-ANNO-SYMB':
        b = bb(e)
        if b and any(rp.buffer(0.05).intersects(box(*b)) for rp in rpolys): msp.delete_entity(e)
for e in list(msp.query('MTEXT')):
    if 'CERAMIC TILES' in e.plain_text():
        x, y, _ = e.dxf.insert
        if any(rp.contains(Polygon([(x, y), (x + 1e-3, y), (x, y + 1e-3)])) for rp in rpolys) or (5011.5 < x < 5036.5 and (-31 < y < -26 or -14 < y < -9 or 2 < y < 6.5)):
            for ld in list(msp.query('LEADER')):
                vs = [Vec2(v[:2]) for v in ld.vertices]
                if vs and min((v - Vec2(x, y)).magnitude for v in vs) < 0.35: msp.delete_entity(ld)
            msp.delete_entity(e)
for e in list(msp.query('DIMENSION')):
    b = bb(e)
    if b and 5012.30 < b[0] and b[2] < 5012.70 and 8.2 < b[1] and b[3] < 8.75: msp.delete_entity(e)   # old 0.16 tile dim T3 plan
for e in list(msp.query('MTEXT')):
    x, y, _ = e.dxf.insert
    if e.plain_text().strip() == 'IF06' and abs(x - 5026.93) < 0.05 and abs(y + 11.8) < 0.05: msp.delete_entity(e)
for e in list(msp.query('INSERT')):
    b = bb(e)
    if 'Wall_Tag' in e.dxf.name and b and b[0] < 5026.95 < b[2] and b[1] < -11.78 < b[3]: msp.delete_entity(e)
for e in msp.query('MTEXT'):
    if e.plain_text().startswith('BLACK CERAMIC'): e.dxf.width = 0; e.text = 'BLACK CERAMIC 30*60 (TOILET)'
for h in ('1908C69', '1908C6A'): E(h).translate(0, -0.50, 0)   # T2 SEC04 tag off the shower head
e = E('1908CB9'); e.dxf.defpoint = (5026.13, e.dxf.defpoint.y, 0); e.dxf.text_midpoint = (5026.245, e.dxf.text_midpoint.y, 0)
ezdxf.entities.DimStyleOverride(e, {'dimrnd': 0.001, 'dimzin': 0, 'dimdec': 2}).render()
E('190A34B').translate(0, -0.11, 0)   # T3 D05 tag clear of the floor chain
for e in msp.query('MTEXT TEXT'):
    pt = e.dxf.insert
    if 'D05' in (e.plain_text() if e.dxftype() == 'MTEXT' else e.dxf.text) and abs(pt[0] - 5013.69) < 0.12 and abs(pt[1] - 8.08) < 0.12: e.translate(0, -0.11, 0)
e = E('1913F9D'); e.dxf.text_midpoint = (5012.75, e.dxf.text_midpoint.y, 0)
ezdxf.entities.DimStyleOverride(e, {'dimrnd': 0.001, 'dimzin': 0, 'dimdec': 2, 'dimtmove': 1}).render()
kill('1904B46')   # old outline left from R00 fill boundary
for h, t in (('1901B61', 'T1'), ('1913241', 'T3')):
    e = E(h); top = FFL[t] + (T3H if t == 'T3' else T12H)
    e.set_points([(x, min(y, top)) for x, y in e.get_points('xy')], format='xy')

# ---------------- 3. ceilings of T1/T2 down 0.09 (2.50 -> 2.41), dims follow
DY = -0.09
moved = set()
for hz, (t, *_r) in ZONES.items():
    if t == 'T3': continue
    f = FFL[t]; xs = [p[0] for p in ZPOLY[hz]]; X0, X1 = min(xs) - 0.35, max(xs) + 0.35
    for e in list(msp):
        hd = e.dxf.handle
        if hd in moved: continue
        b = bb(e)
        if not b: continue
        typ = e.dxftype()
        if typ == 'MTEXT':
            x, y, _ = e.dxf.insert
            if X0 < x < X1 + 0.6 and f + 2.33 < y < f + 2.53 and e.plain_text().strip() in ('R.C.L', 'C-02'):
                e.translate(0, DY, 0); moved.add(hd)
            continue
        if typ == 'LEADER':
            vs = [Vec2(v[:2]) for v in e.vertices]
            if vs and X0 < vs[0].x < X1 and all(f + 2.33 < v.y < f + 2.53 for v in vs) and e.dxf.layer == 'G-ANNO-TEXT':
                e.translate(0, DY, 0); moved.add(hd)
            continue
        if b[2] < X0 or b[0] > X1: continue
        if typ == 'INSERT' and 'Spot' in e.dxf.name and f + 2.45 < b[1] < f + 2.55:
            e.translate(0, DY, 0); moved.add(hd); continue
        if typ in ('LINE', 'LWPOLYLINE', 'HATCH') and f + 2.49 < b[1] and b[3] < f + 2.52:
            e.translate(0, DY, 0); moved.add(hd); continue
        s = segs_of(e) if typ in ('LINE', 'LWPOLYLINE') else None
        if s:
            a, c = s[0]
            if abs(a.x - c.x) < 1e-4 and f + 2.49 < min(a.y, c.y) < f + 2.52 and max(a.y, c.y) > f + 2.95:
                lo = a if a.y < c.y else c
                if typ == 'LINE':
                    if e.dxf.start.y < e.dxf.end.y: e.dxf.start = (a.x, lo.y + DY)
                    else: e.dxf.end = (a.x, lo.y + DY)
                else:
                    p = list(e.get_points('xy')); i = 0 if p[0][1] < p[1][1] else 1
                    p[i] = (p[i][0], p[i][1] + DY); e.set_points(p, format='xy')
                moved.add(hd)
    for e in msp.query('DIMENSION'):
        if e.dxf.handle in moved: continue
        b = bb(e)
        if not b or b[2] < X0 or b[0] > X1 or b[3] < f - 0.4 or b[1] > f + 3.3: continue
        if abs(abs(e.dxf.get('angle', 0)) % 180 - 90) > 1: continue
        ch = False
        for a in ('defpoint2', 'defpoint3'):
            p = e.dxf.get(a)
            if p is not None and abs(p.y - (f + 2.505)) < 0.026:
                e.dxf.set(a, (p.x, p.y + DY, 0)); ch = True
        if ch:
            e.dxf.text_midpoint = (0, 0, 0)
            try: ezdxf.entities.DimStyleOverride(e, {'dimrnd': 0.001, 'dimzin': 0, 'dimdec': 2}).render()
            except Exception as ex: print('render fail', e.dxf.handle, ex)
            moved.add(e.dxf.handle)
print('ceiling items moved', len(moved))

# ---------------- 4. texts
def set_mtext(h, txt):
    e = E(h); e.text = txt
for e in msp.query('MTEXT'):
    if e.plain_text().strip() == 'IF05': e.text = 'FF5'
set_mtext('1909016', 'FF-Toilet 02- SEC 01')
for e in d.entitydb.values():
    if e.dxftype() != 'MTEXT' or not e.is_alive: continue
    tx = e.text
    if 'WALL TILE DETAILS - FF' in tx:
        own = e.dxf.owner
        n = {'1904C6E': '01', '190A436': '02', '1905729': '03'}.get(own)
        if n: e.text = 'Toilet %s - FLOOR & WALL TILES - FF' % n
set_mtext('C956', 'R - SH - JA - ARCH - 005 - R01 ')
set_mtext('C953', '\\pxt10;24  DEC , 2026')
set_mtext('C955', '\\pxqc;Eng / ABDELRAHMAN SAMY')
set_mtext('190582B', 'Finishes Schedule')
set_mtext('190582E', 'IF02')
set_mtext('190582F', 'BLACK CERAMIC 30*60 (TOILET)')
# two new legend rows under EF04
rowh = 0.452
for i, (code, desc) in enumerate((('IF06', 'CERAMIC TILES 30X60 cm\\PGREY (TOILET WALLS)'),
                                  ('C-02', 'MOISTURE RESISTANT GYPSUM\\PBOARD 12mm (CEILING)'))):
    dy = -rowh * (i + 1)
    c = E('1905845').copy(); msp.add_entity(c); c.translate(0, dy, 0); c.text = code
    t = E('1905846').copy(); msp.add_entity(t); t.translate(0, dy, 0); t.text = desc
    msp.add_line((4582.336, -19.389 + dy), (4586.182, -19.389 + dy), dxfattribs={'layer': 'A-DETL-THIN'})
for h in ('1905840', '1905841', '1905842'):
    l = E(h); s, e_ = l.dxf.start, l.dxf.end
    if s.y < e_.y: l.dxf.start = (s.x, s.y - 2 * rowh)
    else: l.dxf.end = (e_.x, e_.y - 2 * rowh)

# ---------------- helpers: dims, text holes
DIMS_NEW = []
def ldim(p1, p2, base, angle, text=None, extra=None):
    ov = {'dimtad': 0, 'dimgap': 0.012, 'dimtix': 1, 'dimtmove': 0, 'dimrnd': 0.001, 'dimzin': 0, 'dimdec': 2}
    if extra: ov.update(extra)
    dm = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, dimstyle='Standard', override=ov,
                            text=text if text else '<>', dxfattribs={'layer': '0', 'color': 6})
    dm.render(); DIMS_NEW.append(dm.dimension); return dm.dimension
def text_boxes_of_dim(dim, m=0.012):
    out_ = []
    for v in dim.virtual_entities():
        if v.dxftype() in ('MTEXT', 'TEXT'):
            b = bb(v)
            if b: out_.append(box(b[0] - m, b[1] - m, b[2] + m, b[3] + m))
    return out_
def add_text(x, y, s, h=0.045, attach=5, layer='A-TILE-ANNO'):
    t = msp.add_mtext(s, dxfattribs={'layer': layer, 'char_height': h, 'style': 'Standard', 'attachment_point': attach})
    t.dxf.insert = (x, y, 0); return t

# ---------------- 5. shower (elevations) and slope arrows (plans)
EXTRA_HOLES = defaultdict(list)    # key -> shapely polys
for hz, xs_ in SHOWER.items():
    t = ZONES[hz][0]; f = FFL[t]
    ym, yh = f + 1.10, f + 2.10
    msp.add_circle((xs_, ym), 0.035, dxfattribs={'layer': 'A-TILE-ANNO'})
    msp.add_line((xs_ - 0.035, ym), (xs_ + 0.035, ym), dxfattribs={'layer': 'A-TILE-ANNO'})
    msp.add_lwpolyline([(xs_ - 0.012, yh + 0.035), (xs_ + 0.012, yh + 0.035), (xs_ + 0.012, yh), (xs_ - 0.012, yh)], close=True, dxfattribs={'layer': 'A-TILE-ANNO'})
    msp.add_lwpolyline([(xs_ - 0.065, yh - 0.045), (xs_ + 0.065, yh - 0.045), (xs_ + 0.03, yh), (xs_ - 0.03, yh)], close=True, dxfattribs={'layer': 'A-TILE-ANNO'})
    EXTRA_HOLES[hz] += [box(xs_ - 0.05, ym - 0.05, xs_ + 0.05, ym + 0.05), box(xs_ - 0.078, yh - 0.058, xs_ + 0.078, yh + 0.048)]
    dx = 0.10 if hz == '190C560' else -0.10
    d1 = ldim((xs_, f), (xs_, ym), (xs_ + dx, f + 0.5), 90, extra={'dimexo': 0.01, 'dimexe': 0.02})
    d2 = ldim((xs_, f), (xs_, yh), (xs_ + 2 * dx, f + 0.5), 90, extra={'dimexo': 0.01, 'dimexe': 0.02})
    side = 1 if dx > 0 else -1
    tx = xs_ + 2 * dx + (0.04 if side > 0 else -0.11)
    a = 7 if side > 0 else 9
    t1 = add_text(tx, yh - 0.10, 'SHOWER HEAD', attach=a); t2 = add_text(tx, ym - 0.15, 'SHOWER MIXER', attach=a)
    for tt in (t1, t2):
        b = bb(tt); EXTRA_HOLES[hz].append(box(b[0] - 0.012, b[1] - 0.012, b[2] + 0.012, b[3] + 0.012))
ARROWS = {
    'T1': [((5018.62, -24.10), (5019.31, -24.97)), ((5019.62, -23.95), (5019.40, -24.96))],
    'T2': [((5013.98, -6.60), (5013.48, -7.24)), ((5014.85, -6.95), (5013.56, -7.33))],
    'T3': [((5014.40, 9.20), (5012.83, 8.52)), ((5013.90, 8.30), (5012.84, 8.47))],
}
for t, arr in ARROWS.items():
    for (s, e_) in arr:
        s, e_ = Vec2(s), Vec2(e_); u = (e_ - s).normalize(); hb = e_ - u * 0.09
        pl = msp.add_lwpolyline([(s.x, s.y), (hb.x, hb.y)], dxfattribs={'layer': 'A-TILE-ANNO', 'const_width': 0.008})
        q1 = hb + Vec2(-u.y, u.x) * 0.03; q2 = hb - Vec2(-u.y, u.x) * 0.03
        sh = msp.add_hatch(color=256, dxfattribs={'layer': 'A-TILE-ANNO'}); sh.paths.add_polyline_path([(q1.x, q1.y), (q2.x, q2.y), (e_.x, e_.y)], is_closed=True)
        m = s.lerp(e_, 0.45); nrm = Vec2(-u.y, u.x) * 0.07
        tt = add_text(m.x + nrm.x, m.y + nrm.y, '1%', h=0.06)
        b = bb(tt); EXTRA_HOLES[t].append(box(b[0] - 0.012, b[1] - 0.012, b[2] + 0.012, b[3] + 0.012))
        q1=hb + Vec2(-u.y, u.x) * 0.04; q2=hb - Vec2(-u.y, u.x) * 0.04; q3=e_ + u * 0.01
        EXTRA_HOLES[t].append(Polygon([(q1.x,q1.y),(q2.x,q2.y),(q3.x,q3.y)]))
# floor tag texts FF5 at a free spot (moved)
FF5POS = {'T1': (5018.70, -24.62), 'T2': (5014.55, -6.62), 'T3': (5013.00, 9.30)}
for e in msp.query('MTEXT'):
    if e.plain_text().strip() == 'FF5':
        x, y, _ = e.dxf.insert
        for t, (poly, _o) in ROOMS.items():
            if Polygon(poly).buffer(0.05).contains(Polygon([(x - .01, y - .01), (x + .01, y - .01), (x + .01, y + .01)])):
                e.dxf.insert = (*FF5POS[t], 0); e.dxf.attachment_point = 5

# ---------------- 6. pattern definitions
def pat(x0, y0, w, h):
    j = 0.002
    return [[90.0, (x0, y0 + j), (w, 0.0), [h - j, -j]], [90.0, (x0 + j, y0 + j), (w, 0.0), [h - j, -j]],
            [0.0, (x0 + j, y0), (0.0, h), [w - j, -j]], [0.0, (x0 + j, y0 + j), (0.0, h), [w - j, -j]]]
def make_hatch(outer, holes, name, defin, layer):
    h = msp.add_hatch(dxfattribs={'layer': layer, 'color': 256})
    h.set_pattern_fill(name, color=256, angle=0.0, scale=1.0, style=0, pattern_type=2, definition=defin)
    h.dxf.color = 256
    pl = msp.add_lwpolyline(outer, close=True, dxfattribs={'layer': 'A-TILE-BNDRY'})
    p = h.paths.add_polyline_path(outer, is_closed=True, flags=1); h.associate(p, [pl])
    for hol in holes:
        pl = msp.add_lwpolyline(hol, close=True, dxfattribs={'layer': 'A-TILE-BNDRY'})
        p = h.paths.add_polyline_path(hol, is_closed=True, flags=0); h.associate(p, [pl])
    h.dxf.associative = 1
    return h
def poly_pts(g):
    c = list(g.exterior.coords)[:-1]
    out_ = []
    for p in c:
        if not out_ or (abs(p[0] - out_[-1][0]) > 1e-6 or abs(p[1] - out_[-1][1]) > 1e-6): out_.append((round(p[0], 5), round(p[1], 5)))
    return out_
def holes_from(polys, outer_g):
    u = unary_union([p.intersection(outer_g.buffer(-0.0005)) for p in polys if p.intersects(outer_g)])
    gs = [u] if u.geom_type == 'Polygon' else list(getattr(u, 'geoms', []))
    return [poly_pts(g.simplify(0.0002)) for g in gs if g.area > 1e-6]
def ents_text_boxes(region, m=0.012):
    res = []
    for e in msp.query('MTEXT TEXT INSERT'):
        if e.dxftype() == 'INSERT' and not any(k in e.dxf.name for k in ('Wall_Tag', 'Window Tag', 'Door Tag', 'Spot Elev')): continue
        b = bb(e)
        if not b: continue
        g = box(b[0] - m, b[1] - m, b[2] + m, b[3] + m)
        if region.intersects(g): res.append(g)
    for e in msp.query('DIMENSION'):
        b = bb(e)
        if b and region.intersects(box(*b)): res += text_boxes_of_dim(e)
    return res

# ---------------- 7. wall tile chain dims + hatches
report = []
for hz, (t, ax, mode, side) in ZONES.items():
    f = FFL[t]; H = T3H if t == 'T3' else T12H
    cb = 0.20 if t == 'T3' else 0.15
    zp = Polygon([(x, f if y < f + 0.05 else y) for x, y in ZPOLY[hz]]).buffer(0)
    zg = zp.intersection(box(-1e9, f, 1e9, f + H))
    xs = [p[0] for p in ZPOLY[hz]]; XL, XR = min(xs), max(xs)
    if hz == '190C55A': XL = 5023.015
    x0 = ax - 0.30 if mode == 'tile' else ax
    jl = x0 - 0.6 * math.floor((x0 - XL) / 0.6)
    if jl - XL < 0.001: jl += 0.6
    jr = x0 + 0.6 * math.floor((XR - x0) / 0.6)
    if XR - jr < 0.001: jr -= 0.6
    n = round((jr - jl) / 0.6)
    report.append((hz, t, round(jl - XL, 3), n, round(XR - jr, 3)))
    # chains
    yh = f + H - (H - cb - 2.10) / 2
    ldim((XL, yh), (jl, yh), (XL, yh), 0)
    if n > 0: ldim((jl, yh), (jr, yh), (jl, yh), 0, text='%d@0.60' % n if n > 1 else None)
    ldim((jr, yh), (XR, yh), (jr, yh), 0)
    if n >= 2: xv = jl + 0.30 if side == 'L' else jr - 0.30
    else: xv = XL + 0.10 if side == 'L' else XR - 0.10
    ldim((xv, f), (xv, f + cb), (xv, f), 90)
    ldim((xv, f + cb), (xv, f + cb + 2.10), (xv, f), 90, text='7@0.30')
    ldim((xv, f + cb + 2.10), (xv, f + H), (xv, f), 90)
    # holes
    hp = []
    for e in msp.query('LWPOLYLINE'):
        if e.dxf.layer == 'A-TILE-BNDRY' or not e.closed or len(e) < 4: continue
        b = bb(e)
        if b and zg.contains(box(*b)) and (b[2] - b[0]) > 0.3 and (b[3] - b[1]) > 0.3: hp.append(box(*b))
    for r in NICHE_EXTRA.get(hz, []): hp.append(box(*r))
    for h in FIX_INS:
        e = E(h)
        if e is not None and e.is_alive:
            b = bb(e)
            if b and zg.intersects(box(*b)): hp.append(box(b[0] - 0.01, b[1] - 0.01, b[2] + 0.01, b[3] + 0.01))
    hp += EXTRA_HOLES.get(hz, [])
    hp += ents_text_boxes(zg)
    outer = poly_pts(zg.simplify(0.0002))
    make_hatch(outer, holes_from(hp, zg), 'HT600X3002ET', pat(x0, f + cb, 0.60, 0.30), 'A-WALL Hatch')
for r in report: print('wall', r)

# ---------------- 8. floor plans (toilet plans + First floor plan) hatches
FLDIM = {'T1': (-25.175, 5018.357), 'T2': (-6.43, 5015.226), 'T3': (8.202, 5014.782)}
def chain(lo, hi, o, step=0.30):
    k0 = math.ceil((lo + 0.005 - o) / step); k1 = math.floor((hi - 0.005 - o) / step)
    j0, j1 = o + k0 * step, o + k1 * step
    return [(lo, j0, None), (j0, j1, '%d@0.30' % (k1 - k0)), (j1, hi, None)]
for t, (poly, (fx, fy)) in ROOMS.items():
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    yh, xv = FLDIM[t]
    P_ = Polygon(poly)
    hx = P_.intersection(LineString([(min(xs) - 1, yh), (max(xs) + 1, yh)])).bounds
    vy = P_.intersection(LineString([(xv, min(ys) - 1), (xv, max(ys) + 1)])).bounds
    for a_, b_, tx_ in chain(hx[0], hx[2], fx): ldim((a_, yh), (b_, yh), (a_, yh), 0, tx_)
    for a_, b_, tx_ in chain(vy[1], vy[3], fy): ldim((xv, a_), (xv, b_), (xv, a_), 90, tx_)
# clear existing plan hatches (T.S.P squares) under the new floor-dim texts
fl_boxes = [bx for dm in DIMS_NEW[-18:] for bx in text_boxes_of_dim(dm, 0.01)]
for e in list(msp.query('HATCH')):
    if e.dxf.layer in ('A-FLOR-PATT', 'A-WALL Hatch'): continue
    b = bb(e)
    if not b: continue
    for bx in fl_boxes:
        if box(*b).intersects(bx):
            x0_, y0_, x1_, y1_ = bx.bounds
            e.paths.add_polyline_path([(x0_, y0_), (x1_, y0_), (x1_, y1_), (x0_, y1_)], is_closed=True, flags=0)
for t, (poly, (fx, fy)) in ROOMS.items():
    for off in ((0.0, 0.0), FFPLAN_OFF[t]):
        ox, oy = off
        P = [(x + ox, y + oy) for x, y in poly]; rg = Polygon(P)
        hp = [box(a + ox, b + oy, c + ox, d_ + oy) for a, b, c, d_ in PLAN_FIX[t]]
        if t == 'T2': hp.append(box(DRAIN_T2[0] - .01 + ox, DRAIN_T2[1] - .01 + oy, DRAIN_T2[2] + .01 + ox, DRAIN_T2[3] + .01 + oy))
        if off == (0.0, 0.0):
            for h in PLAN_INS[t]:
                b = bb(E(h)); hp.append(box(b[0] - 0.01, b[1] - 0.01, b[2] + 0.01, b[3] + 0.01))
            hp += EXTRA_HOLES.get(t, [])
        else:
            for e in msp.query('INSERT'):
                if 'Toilets' in e.dxf.name:
                    b = bb(e)
                    if b and rg.intersects(box(*b)): hp.append(box(b[0] - 0.01, b[1] - 0.01, b[2] + 0.01, b[3] + 0.01))
        hp += ents_text_boxes(rg)
        make_hatch(poly_pts(rg), holes_from(hp, rg), 'HT3002ET', pat(fx + ox, fy + oy, 0.30, 0.30), 'A-FLOR-PATT')
    # floor chain dims (toilet plan only)
print('new dims', len(DIMS_NEW))
d.dxfversion = 'AC1015'
d.saveas(out)
print('saved', out)
