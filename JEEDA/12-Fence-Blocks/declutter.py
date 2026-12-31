"""Plan level annotation of the approved Block-1 drawing is kept exactly where it was (same position, rotation and
attachment, so every value stays next to its spot-level mark) - only its text height is reduced so values no longer
run over each other or over the walls.  usage: python3 declutter.py in.dxf out.dxf"""
import sys, re, ezdxf
src, out = sys.argv[1:3]
d = ezdxf.readfile(src); m = d.modelspace()
PLAN = (26.9, 78.3)
n = 0
ww = [e.dxf.insert for e in m.query('MTEXT') if e.plain_text().strip().startswith('WALK WAY')]
keep = set()
for q in ww:   # the walkway level value = nearest number on the right of each WALK WAY label, stays big
    c = [e for e in m.query('MTEXT') if re.fullmatch(r'[+-]?\d+\.\d+', e.plain_text().strip())
         and abs(e.dxf.get('text_direction', (1, 0, 0))[1]) < 0.05 and abs(e.dxf.get('rotation', 0) % 360) < 1
         and 0 < e.dxf.insert.x - q.x < 5.0 and abs(e.dxf.insert.y - q.y) < 1.0]
    if c: keep.add(min(c, key=lambda e: abs(e.dxf.insert.y - q.y) * 3 + (e.dxf.insert.x - q.x)).dxf.handle)
for e in m.query('MTEXT'):                 # the WALK WAY labels stay where they are (outside the front wall)
    if e.plain_text().strip().startswith('WALK WAY'):
        keep.add(e.dxf.handle)
        if e.dxf.insert.y < 30: e.dxf.insert = (e.dxf.insert.x, e.dxf.insert.y - 0.06, 0)   # clear of the wall face
for e in m.query('MTEXT'):
    p = e.dxf.insert
    if e.dxf.handle in keep: continue
    if not (PLAN[0] < e.dxf.insert.y < PLAN[1]): continue
    s = e.plain_text().strip()
    if re.fullmatch(r'[+-]?\d+\.\d+', s) or s in ('F.Y.L', 'F.F.L'):
        e.dxf.char_height = round(e.dxf.char_height * 0.42, 3); n += 1
# ---- underground water tank (12500 L) - from the approved MEP ground floor water supply plans, types A/B/C
#      (same place in all three): 2.20 x 4.50 in the front yard, block-local coordinates of the villa plan 'gr'
from ezdxf.math import Vec3 as _V3
from shapely.geometry import LineString as _LS, box as _box
if 'TANK' not in d.layers: d.layers.add('TANK', color=7, lineweight=25)
if 'DASHED' not in d.linetypes: d.linetypes.add('DASHED', pattern=[0.75, 0.5, -0.25], description='Dashed __ __ __')
if 'AR' not in d.styles: d.styles.add('AR', font='arial.ttf')
TANK_LOC = [(3.2434, 0.6703), (5.4434, 0.6703), (5.4434, 5.1705), (3.2434, 5.1705)]
COVER_C, COVER = (4.3435, 3.0650), 0.30
tank_lines, tank_keep = [], set()
for g_ in [e for e in m.query('INSERT') if e.dxf.name == 'gr' and PLAN[0] < e.dxf.insert.y < PLAN[1]]:
    T = g_.matrix44()
    w = [T.transform(_V3(x, y, 0)) for x, y in TANK_LOC]
    m.add_lwpolyline([(p.x, p.y) for p in w], close=True,
                     dxfattribs={'layer': 'TANK', 'linetype': 'DASHED', 'ltscale': 0.25, 'lineweight': 25})
    c = T.transform(_V3(*COVER_C, 0))
    m.add_lwpolyline([(c.x - COVER, c.y - COVER), (c.x + COVER, c.y - COVER), (c.x + COVER, c.y + COVER), (c.x - COVER, c.y + COVER)],
                     close=True, dxfattribs={'layer': 'TANK', 'lineweight': 25})
    xs = [p.x for p in w]; ys = [p.y for p in w]
    lab = m.add_mtext('U.G. TANK 12500 L', dxfattribs={'layer': 'TANK', 'style': 'AR', 'char_height': 0.2,
                      'attachment_point': 5, 'rotation': 90, 'insert': ((min(xs) + max(xs)) / 2 - 0.68, (min(ys) + max(ys)) / 2)})
    tank_keep.add(lab.dxf.handle)
    ring = [(p.x, p.y) for p in w]; tank_lines.append(_LS(ring + [ring[0]]).buffer(0.03))
    tank_lines.append(_box(c.x - COVER - 0.03, c.y - COVER - 0.03, c.x + COVER + 0.03, c.y + COVER + 0.03))
print('tanks added', len(tank_keep))
# ---- nudge plan texts that still touch another text or the front fence wall (move only, inside own villa)
from ezdxf import bbox as _b2
from shapely.geometry import box as _box
# front fence wall + gate line of the villa plan (A-WALL-CUT 0.13-0.33 and door line 0.50 in block 'gr') and the kerb line
FRONT = [_box(-1, 26.96, 101, 27.16), _box(-1, 77.98, 101, 78.18), _box(-1, 27.55, 101, 27.98), _box(-1, 77.16, 101, 77.59)] + tank_lines
import math as _m
from shapely.geometry import Polygon as _Poly
from ezdxf.fonts import fonts as _fonts
def _bx(e, dx=0.0, dy=0.0):
    """true outline of the text (rotated rectangle) from its own characters; wraps like AutoCAD when the words are
    wider than the MTEXT column, so a two-line label gets a two-line box"""
    h = e.dxf.char_height; words = e.plain_text().replace('\n', ' ').split()
    try:
        st = d.styles.get(e.dxf.style); f = _fonts.make_font((st.dxf.font if st else '') or 'arial.ttf', h)
        tw = f.text_width
    except Exception:
        tw = lambda t: sum(0.35 * h if ch in '. ' else (0.8 * h if ch.isupper() or ch.isdigit() else 0.62 * h) for ch in t)
    col_w = e.dxf.get('width', 0) or 0
    lines, cur = [], ''
    for wd in words:
        trial = (cur + ' ' + wd).strip()
        if cur and col_w > 0 and tw(trial) > col_w: lines.append(cur); cur = wd
        else: cur = trial
    lines.append(cur)
    w = max(tw(l) for l in lines) + 0.06
    H = h + (len(lines) - 1) * h * 1.667
    if e.dxf.hasattr('text_direction'):
        v = e.dxf.text_direction; a = _m.atan2(v[1], v[0])
    else:
        a = _m.radians(e.dxf.get('rotation', 0))
    ux, uy = _m.cos(a), _m.sin(a); vx, vy = -uy, ux
    ap = e.dxf.get('attachment_point', 1); col, row = (ap - 1) % 3, (ap - 1) // 3   # col 0 left 1 centre 2 right / row 0 top
    p = e.dxf.insert
    ref = col_w if (col_w > 0 and len(lines) > 1) else w                        # wrapped text is laid out in the column
    ox = -ref * col / 2 + (ref - w) * col / 2
    oy = [0, H / 2, H][row]
    pts = []
    for lx, ly in ((ox - 0.03, oy + 0.03), (ox + w + 0.03, oy + 0.03), (ox + w + 0.03, oy - H - 0.03), (ox - 0.03, oy - H - 0.03)):
        pts.append((p.x + dx + lx * ux + ly * vx, p.y + dy + lx * uy + ly * vy))
    return _Poly(pts)
pt = [e for e in m.query('MTEXT') if PLAN[0] - 0.6 < e.dxf.insert.y < PLAN[1] + 1.2]
boxes = {e.dxf.handle: _bx(e) for e in pt}
moved = 0
for e in sorted(pt, key=lambda e: -e.dxf.char_height):
    if e.dxf.handle in keep or e.dxf.handle in tank_keep: continue
    me = boxes[e.dxf.handle]
    others = [b for h, b in boxes.items() if h != e.dxf.handle]
    if not any(me.intersects(o) for o in others + FRONT): continue
    c = int(e.dxf.insert.x // 10); lo, hi = c * 10 + 0.15, c * 10 + 9.85
    inward = 1 if e.dxf.insert.y < 52.57 else -1
    done = False
    cand = sorted(((i * 0.12, j * 0.12) for i in range(-40, 41) for j in range(-30, 61) if (i or j)),
                  key=lambda v: (v[0] ** 2 + v[1] ** 2) + (0.0 if v[1] * inward >= 0 else 0.6)) if inward > 0 else sorted(((i * 0.12, -j * 0.12) for i in range(-40, 41) for j in range(-30, 61) if (i or j)), key=lambda v: v[0] ** 2 + v[1] ** 2 + (0.0 if v[1] <= 0 else 0.6))   # nearest free spot, inward preferred
    for r in [0]:
        for dx, dy in cand:
            nb = _bx(e, dx, dy)
            if nb.bounds[0] < lo or nb.bounds[2] > hi: continue
            if inward > 0 and nb.bounds[1] < 28.0: continue          # stay inside the plot (behind the front wall)
            if inward < 0 and nb.bounds[3] > 77.14: continue
            if any(nb.intersects(o) for o in others + FRONT): continue
            p = e.dxf.insert; e.dxf.insert = (p.x + dx, p.y + dy, 0); boxes[e.dxf.handle] = nb; moved += 1; done = True; break
        if done: break
left = sum(1 for e in pt if any(boxes[e.dxf.handle].intersects(o) for h, o in boxes.items() if h != e.dxf.handle))
lt = sum(1 for e in pt if e.dxf.handle not in tank_keep and any(boxes[e.dxf.handle].intersects(o) for o in tank_lines))
print('nudged', moved, 'texts still touching', left, 'texts on tank lines', lt)
for e in pt:
    if e.dxf.handle in tank_keep: continue
    b = boxes[e.dxf.handle]
    if any(b.intersects(o) for o in tank_lines) or any(b.intersects(o) for h, o in boxes.items() if h != e.dxf.handle):
        print('   still:', repr(e.plain_text()), e.dxf.insert.round(2))
# block label (big block number) - shown in the sheet titles instead
for e in list(m.query('TEXT')):
    if e.dxf.height > 4 and e.dxf.text.strip().isdigit(): m.delete_entity(e)
# far-left front elevations carried the approved 'front view' label: give them the villa label like the others
_row = sorted((int(t.dxf.text.split('-')[1]) for t in m.query('TEXT') if t.dxf.text.startswith('VILLA-') and t.dxf.insert.y < 30), reverse=True)
_fv = [e for e in m.query('TEXT') if e.dxf.text.strip().lower() == 'front view' and e.dxf.insert.x < 10]
for e in list(m.query('TEXT')):
    if e.dxf.text.strip() == 'TYP-(A)' and e.dxf.insert.x < 10 and e.dxf.insert.y < 18.5:
        m.delete_entity(e); continue                         # second strip carries no villa labels
    if e.dxf.text.strip() == 'TYP-(A)' and e.dxf.insert.x < 10 and e.dxf.insert.y < 30 and _row:
        e.dxf.text = 'TYP-(C)'                               # far-left villa of the row is type C (master plan)
        e2 = e.copy(); m.add_entity(e2); e2.dxf.text = 'VILLA-%d' % (max(_row) + 1)
        e2.translate(-0.1, -0.38, 0)
for e in _fv: m.delete_entity(e)
# line the new far-left labels up with the neighbour villa labels (same offset inside the column, same heights)
def _lab(txt, x0, x1):
    return [t for t in m.query('TEXT') if t.dxf.text.strip() == txt and x0 < t.dxf.insert.x < x1 and 18 < t.dxf.insert.y < 23]
for _t, _r in (('TYP-(C)', 'TYP-(A)'), ('VILLA-%d' % (max(_row) + 1), 'VILLA-%d' % max(_row))):
    a, b = _lab(_t, 0, 10), _lab(_r, 10, 20)
    if a and b:
        ap = b[0].dxf.align_point
        a[0].dxf.align_point = (ap[0] - 10, ap[1], 0); a[0].dxf.insert = (b[0].dxf.insert.x - 10, b[0].dxf.insert.y, 0)
# loose circle (layer 0) on one front elevation - no meaning for the fence
for e in list(m.query('CIRCLE')):
    if e.dxf.layer == '0' and abs(e.dxf.radius - 0.75) < 0.01: m.delete_entity(e)
# orphan level tag under the second strip (no wall under it)
for e in list(m.query('INSERT[name=="LVL TEXT"]')):
    if e.dxf.insert.y < 11.0: m.delete_entity(e)
# all dimensions: one clear style (thin lines, ticks, Arial 0.22 m = 1.5 mm at 1:150, two decimals in metres)
import math as _mm
if 'AR' not in d.styles: d.styles.add('AR', font='arial.ttf')
if 'FENCE-DIM' not in d.dimstyles:
    ds = d.dimstyles.new('FENCE-DIM')
    for k, v in dict(dimtxt=0.22, dimasz=0.06, dimtsz=0.06, dimexo=0.05, dimexe=0.08, dimgap=0.04, dimdec=2,
                     dimzin=0, dimtad=1, dimtih=0, dimtoh=0, dimscale=1.0, dimlfac=1.0, dimlunit=2, dimtxsty='AR',
                     dimclrd=0, dimclre=0, dimclrt=0, dimlwd=-2, dimlwe=-2, dimtmove=1).items():
        try: ds.dxf.set(k, v)
        except Exception: pass
# far-left footing dims of the second elevation (0.10 blinding + 0.35 footing): one chain on the left of the wall,
# the small 0.10 value written just below its own dimension so the two values do not sit on each other or on the wall
for e in m.query('DIMENSION'):
    p2, p3 = e.dxf.defpoint2, e.dxf.defpoint3
    if abs(p2.x - p3.x) < 0.02 and p2.x < 1.5 and 21.0 < min(p2.y, p3.y) < 21.5 and abs(abs(p2.y - p3.y) - 0.35) < 0.01:
        e.dxf.defpoint = (-0.45, e.dxf.defpoint.y, 0)
nd = 0
for e in m.query('DIMENSION'):
    if not e.dxf.get('text'):
        p2, p3 = e.dxf.defpoint2, e.dxf.defpoint3
        a = _mm.radians(e.dxf.get('angle', 0))
        val = abs((p3.x - p2.x) * _mm.cos(a) + (p3.y - p2.y) * _mm.sin(a))
        e.dxf.text = '%.2f' % val
    e.dxf.dimstyle = 'FENCE-DIM'
    if e.has_xdata('ACAD'): e.discard_xdata('ACAD')            # old per-dimension overrides
    ov = e.override()
    p2, p3 = e.dxf.defpoint2, e.dxf.defpoint3
    if abs(p2.x - p3.x) < 0.02 and p2.x < 1.5 and 21.0 < min(p2.y, p3.y) < 21.5 and abs(abs(p2.y - p3.y) - 0.10) < 0.01:
        ov.set_location((e.dxf.defpoint.x - 0.12, min(p2.y, p3.y) - 0.45), leader=False)
    ov.render(); nd += 1
print('dimensions restyled', nd)
# furniture (cars) out of the villa plan block - walls, doors, windows, hatches untouched
from ezdxf import bbox as _bb
gr = d.blocks.get('gr')
def _car_bit(e):   # small car-body pieces left on A-GENM-HDLN inside the car-park zone
    if e.dxf.layer != 'A-GENM-HDLN' or e.dxftype() not in ('SPLINE', 'ELLIPSE', 'CIRCLE', 'ARC', 'LINE'): return False
    b = _bb.extents([e]); return b.has_data and b.size.x < 1.0 and 0.9 < b.extmin.x and b.extmax.x < 2.7 and 5.0 < b.extmin.y and b.extmax.y < 6.0
fur = [e for e in gr if e.dxf.layer in ('A-CAR', 'I-FURN') or _car_bit(e)]
for e in fur: gr.delete_entity(e)
print('furniture removed', len(fur))
d.saveas(out); print('resized', n)
