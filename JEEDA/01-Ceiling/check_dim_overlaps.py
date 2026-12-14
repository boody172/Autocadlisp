import sys, ezdxf
from ezdxf import bbox
d = ezdxf.readfile(sys.argv[1]); msp = d.modelspace()
X0, Y0, X1, Y1 = 28.3, -105.9, 43.9, -86.2
def inr(b): return b.has_data and X0 < b.center.x < X1 and Y0 < b.center.y < Y1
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
dimtx = []
for e in msp.query('DIMENSION'):
    blk = d.blocks.get(e.dxf.geometry)
    for t in blk:
        if t.dxftype() == 'MTEXT':
            b = _tbox(t)
            if inr(b): dimtx.append((e.dxf.handle, t.plain_text() if t.dxftype()=='MTEXT' else t.dxf.text, b))
others = []
for e in msp.query('MTEXT TEXT INSERT'):
    if e.dxftype() == 'INSERT':
        # only text inside blocks (tags, level marks, light labels)
        try:
            for v in e.virtual_entities():
                if v.dxftype() in ('MTEXT', 'TEXT', 'ATTRIB'):
                    b = bbox.extents([v])
                    if inr(b): others.append((e.dxf.handle, (v.plain_text() if v.dxftype()=='MTEXT' else v.dxf.text)[:14], b))
        except Exception: pass
    else:
        b = bbox.extents([e])
        if inr(b): others.append((e.dxf.handle, (e.plain_text() if e.dxftype()=='MTEXT' else e.dxf.text)[:14], b))
def ov(a, b, m=0.005):
    return a.extmin.x + m < b.extmax.x and b.extmin.x + m < a.extmax.x and a.extmin.y + m < b.extmax.y and b.extmin.y + m < a.extmax.y
n = 0
for h, s, b in dimtx:
    for h2, s2, b2 in others:
        if ov(b, b2): n += 1; print(f'DIM {h} "{s}" x TEXT {h2} "{s2}" at {b.center.x:.2f},{b.center.y:.2f}')
for i in range(len(dimtx)):
    for j in range(i + 1, len(dimtx)):
        if ov(dimtx[i][2], dimtx[j][2]): n += 1; print(f'DIM {dimtx[i][0]} "{dimtx[i][1]}" x DIM {dimtx[j][0]} "{dimtx[j][1]}" at {dimtx[i][2].center.x:.2f},{dimtx[i][2].center.y:.2f}')
print('dim texts', len(dimtx), 'other texts', len(others), 'overlaps', n)
