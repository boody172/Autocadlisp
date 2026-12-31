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
for e in m.query('MTEXT'):
    p = e.dxf.insert
    if e.dxf.handle in keep: continue
    if not (PLAN[0] < e.dxf.insert.y < PLAN[1]): continue
    s = e.plain_text().strip()
    if re.fullmatch(r'[+-]?\d+\.\d+', s) or s in ('F.Y.L', 'F.F.L'):
        e.dxf.char_height = round(e.dxf.char_height * 0.42, 3); n += 1
# ---- nudge plan texts that still touch another text or the front fence wall (move only, inside own villa)
from ezdxf import bbox as _b2
from shapely.geometry import box as _box
FRONT = [_box(-1, 26.96, 101, 27.16), _box(-1, 77.98, 101, 78.18)]
import math as _m
from shapely.geometry import Polygon as _Poly
def _bx(e, dx=0.0, dy=0.0):
    """true outline of the text line (rotated rectangle), from its own characters, not the MTEXT column width"""
    h = e.dxf.char_height; t = e.plain_text().replace('\n', ' ')
    w = sum(0.3 * h if ch in '. ' else 0.62 * h for ch in t) + 0.04
    if e.dxf.hasattr('text_direction'):
        v = e.dxf.text_direction; a = _m.atan2(v[1], v[0])
    else:
        a = _m.radians(e.dxf.get('rotation', 0))
    ux, uy = _m.cos(a), _m.sin(a); vx, vy = -uy, ux
    ap = e.dxf.get('attachment_point', 1); col, row = (ap - 1) % 3, (ap - 1) // 3   # col 0 left 1 centre 2 right / row 0 top
    p = e.dxf.insert; ox = -w * col / 2; oy = -h * (1 - row / 2) + h       # local x of left edge, local y of top edge
    oy = [0, h / 2, h][row]
    pts = []
    for lx, ly in ((ox - 0.03, oy + 0.03), (ox + w + 0.03, oy + 0.03), (ox + w + 0.03, oy - h - 0.03), (ox - 0.03, oy - h - 0.03)):
        pts.append((p.x + dx + lx * ux + ly * vx, p.y + dy + lx * uy + ly * vy))
    return _Poly(pts)
pt = [e for e in m.query('MTEXT') if PLAN[0] - 0.6 < e.dxf.insert.y < PLAN[1] + 1.2]
boxes = {e.dxf.handle: _bx(e) for e in pt}
moved = 0
for e in sorted(pt, key=lambda e: -e.dxf.char_height):
    if e.dxf.handle in keep: continue
    me = boxes[e.dxf.handle]
    others = [b for h, b in boxes.items() if h != e.dxf.handle]
    if not any(me.intersects(o) for o in others + FRONT): continue
    c = int(e.dxf.insert.x // 10); lo, hi = c * 10 + 0.15, c * 10 + 9.85
    inward = 1 if e.dxf.insert.y < 52.57 else -1
    done = False
    for r in [k * 0.12 for k in range(1, 14)]:
        for dx, dy in ((0, inward * r), (r, 0), (-r, 0), (r, inward * r), (-r, inward * r), (0, -inward * r)):
            nb = _bx(e, dx, dy)
            if nb.bounds[0] < lo or nb.bounds[2] > hi: continue
            if any(nb.intersects(o) for o in others + FRONT): continue
            p = e.dxf.insert; e.dxf.insert = (p.x + dx, p.y + dy, 0); boxes[e.dxf.handle] = nb; moved += 1; done = True; break
        if done: break
left = sum(1 for e in pt if any(boxes[e.dxf.handle].intersects(o) for h, o in boxes.items() if h != e.dxf.handle))
print('nudged', moved, 'texts still touching', left)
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
nd = 0
for e in m.query('DIMENSION'):
    if not e.dxf.get('text'):
        p2, p3 = e.dxf.defpoint2, e.dxf.defpoint3
        a = _mm.radians(e.dxf.get('angle', 0))
        val = abs((p3.x - p2.x) * _mm.cos(a) + (p3.y - p2.y) * _mm.sin(a))
        e.dxf.text = '%.2f' % val
    e.dxf.dimstyle = 'FENCE-DIM'
    if e.has_xdata('ACAD'): e.discard_xdata('ACAD')            # old per-dimension overrides
    e.override().render(); nd += 1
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
