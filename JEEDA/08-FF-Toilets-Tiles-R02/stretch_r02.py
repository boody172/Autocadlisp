"""Step 1 of FF toilets R02: mm-match the 12 wall sections (and T1 plan) to the approved
first-floor block plan R-SH-JA-ARCH-0004-R03, by AutoCAD-STRETCH-like moves.
usage: stretch_r02.py in.dxf out.dxf"""
import sys, ezdxf
from ezdxf.math import Vec3
src, out = sys.argv[1:3]
d = ezdxf.readfile(src); msp = d.modelspace()

def inside(p, w):
    return w[0] <= p[0] <= w[2] and w[1] <= p[1] <= w[3]

from ezdxf import bbox as _bb
def stretch(w, dx, dy=0.0, group=False):
    """move every vertex / insertion point inside window w=(x0,y0,x1,y1) by (dx,dy) (WCS).
    group=True: entities lying wholly inside the window are moved as a whole first (door groups)."""
    n = 0; done = set()
    if group:
        for e in list(msp):
            if e.dxftype() in ('DIMENSION', 'HATCH'): continue
            try: b = _bb.extents([e], fast=True)
            except Exception: continue
            if b.has_data and inside(b.extmin, w) and inside(b.extmax, w):
                e.translate(dx, dy, 0); done.add(e.dxf.handle); n += 1
    for e in list(msp):
        if e.dxf.handle in done: continue
        t = e.dxftype()
        try:
            if t == 'LINE':
                for a in ('start', 'end'):
                    p = e.dxf.get(a)
                    if inside(p, w): e.dxf.set(a, p + (dx, dy, 0)); n += 1
            elif t == 'LWPOLYLINE':
                ocs = e.ocs(); pts = list(e.get_points('xyseb')); ch = False
                for i, p in enumerate(pts):
                    wp = ocs.to_wcs(Vec3(p[0], p[1], e.dxf.elevation))
                    if inside(wp, w):
                        np_ = ocs.from_wcs(wp + (dx, dy, 0)); pts[i] = (np_.x, np_.y) + tuple(p[2:]); ch = True
                if ch: e.set_points(pts, 'xyseb'); n += 1
            elif t in ('TEXT', 'MTEXT', 'INSERT', 'CIRCLE', 'ARC', 'ELLIPSE', 'POINT'):
                if t in ('TEXT', 'INSERT', 'CIRCLE', 'ARC'):
                    k = 'insert' if t in ('TEXT', 'INSERT') else 'center'
                    p = e.ocs().to_wcs(e.dxf.get(k))
                elif t == 'ELLIPSE': p = e.dxf.center
                elif t == 'POINT': p = e.dxf.location
                else: p = e.dxf.insert
                if inside(p, w): e.translate(dx, dy, 0); n += 1
            elif t == 'SOLID' or t == 'TRACE':
                for a in ('vtx0', 'vtx1', 'vtx2', 'vtx3'):
                    p = e.ocs().to_wcs(e.dxf.get(a))
                    if inside(p, w): e.dxf.set(a, e.ocs().from_wcs(p + (dx, dy, 0))); n += 1
            elif t == 'HATCH':
                ocs = e.ocs(); ch = False
                for path in e.paths:
                    if hasattr(path, 'vertices'):
                        vs = list(path.vertices)
                        for i, v in enumerate(vs):
                            wp = ocs.to_wcs(Vec3(v[0], v[1], 0))
                            if inside(wp, w):
                                q = ocs.from_wcs(wp + (dx, dy, 0)); vs[i] = (q.x, q.y, v[2] if len(v) > 2 else 0); ch = True
                        path.vertices = vs
                    else:
                        for ed in path.edges:
                            if ed.EDGE_TYPE == 'LineEdge':
                                for a in ('start', 'end'):
                                    p = getattr(ed, a); wp = ocs.to_wcs(Vec3(p[0], p[1], 0))
                                    if inside(wp, w):
                                        q = ocs.from_wcs(wp + (dx, dy, 0)); setattr(ed, a, (q.x, q.y)); ch = True
                            elif hasattr(ed, 'center'):
                                p = ed.center; wp = ocs.to_wcs(Vec3(p[0], p[1], 0))
                                if inside(wp, w):
                                    q = ocs.from_wcs(wp + (dx, dy, 0)); ed.center = (q.x, q.y); ch = True
                if ch: n += 1
            elif t == 'LEADER':
                vs = [Vec3(v) for v in e.vertices]; ch = False
                for i, v in enumerate(vs):
                    if inside(v, w): vs[i] = v + (dx, dy, 0); ch = True
                if ch: e.vertices = vs; n += 1
            elif t == 'DIMENSION':
                ch = False
                for a in ('defpoint', 'defpoint2', 'defpoint3', 'defpoint4', 'defpoint5', 'text_midpoint'):
                    p = e.dxf.get(a)
                    if p is not None and inside(p, w): e.dxf.set(a, p + (dx, dy, 0)); ch = True
                if ch:
                    try:
                        ov_ = e.override(); ov_.update({'dimrnd': 0.001, 'dimdec': 2, 'dimzin': 0}); ov_.render(); n += 1
                    except Exception as ex: print('dim render fail', e.dxf.handle, ex)
        except Exception as ex:
            print('skip', t, e.dxf.handle, ex)
    return n

INF = 1e9
def row(ffl): return ffl - 0.80, ffl + 3.55
F1, F2, F3 = -29.7632, -12.939, 2.7116
OPS = []
def R(xl, xr_old, width, x1, ffl):          # right wall of a section to xl+width
    y0, y1 = row(ffl); OPS.append(((xr_old - 0.03, y0, x1, y1), xl + width - xr_old, 0.0, 'R %.4f' % xl))
def M(x0, x1, ffl, dx, top=2.30, dy=0.0, y0=None):   # door group / jamb
    OPS.append(((x0, ffl - 0.02 if y0 is None else y0, x1, ffl + top), dx, dy, 'G'))

# ---- Toilet 01 (tile faces: W 84.664, E 86.724 / recess 86.921, S 6.572, N 8.232; door 6.65-7.40)
R(5018.2872, 5020.3644, 2.060, 5021.59, F1)                    # SEC02 look N
R(5022.8150, 5025.0925, 2.257, 5026.55, F1)                    # SEC03 look S
M(5023.0105, 5023.0205, F1, -0.0035, top=1.19)                 #   window-recess return 0.197
OPS.append(((5022.80, F1 + 1.15, 5023.05, F1 + 1.19), 0.0, 0.0195, 'T1S03 box'))   #   WC box top +1.20 (approved '1.2 m F.F.L')
R(5028.0196, 5029.7196, 1.660, 5031.40, F1)                    # SEC04 look W
M(5028.0900, 5028.8900, F1, -0.0089)                           #   door 0.078 from S face
M(5028.8075, 5028.8775, F1, -0.0199)                           #   door width 0.75
R(5033.1523, 5034.8524, 1.660, 5036.90, F1)                    # SEC01 look E
# ---- Toilet 02 (W 79.564, E 81.874, S 12.117/12.167 step 80.824, N 13.927; door E 12.214-12.964)
R(5017.6729, 5019.9729, 2.310, 5021.04, F2)                    # SEC03 look S
R(5022.1131, 5023.9231, 1.760, 5025.00, F2)                    # SEC01 look E (door was on wrong side)
M(5022.1200, 5022.9800, F2, +0.8770)                           #   door to 0.963 from N face
M(5023.7861, 5023.8561, F2, -0.0200)                           #   door width 0.75
# ---- Toilet 03 (W 79.364, E 81.824, S 6.547, N 7.962 / 8.132 step 81.052; door S 80.339-81.089)
R(5012.3045, 5014.8625, 2.460, 5016.40, F3)                    # SEC02 look N
R(5018.0176, 5020.5756, 2.460, 5022.00, F3)                    # SEC03 look S (door was on wrong side)
M(5019.0000, 5019.8300, F3, -0.2787)                           #   door to 0.735 from E face
M(5019.4625, 5019.5325, F3, -0.0199)                           #   door width 0.75
R(5023.5423, 5025.1588, 1.585, 5026.30, F3)                    # SEC01 look E
# SEC04 look W: face 1.415, WC box recess +0.27 above +1.20
y0, y1 = row(F3)
OPS.append(((5029.3062, y0, 5031.0, y1), 5027.6424 + 1.685 - 5029.3162, 0.0, 'T3S04 back'))
OPS.append(((5029.0475, F3 - 0.05, 5029.0700, F3 + 1.17), 5027.6424 + 1.415 - 5029.0595, 0.0, 'T3S04 face'))
OPS.append(((5029.0400, F3 + 1.15, 5029.3400, F3 + 1.21), 0.0, F3 + 1.20 - (F3 + 1.1805), 'T3S04 ledge'))
OPS.append(((5027.6300, F3 - 0.05, 5027.6390, F3 + 0.30), 0.0066, 0.0, 'T3S04 left'))
# ---- Toilet 01 plan: shaft face 3 mm (tile width 2.057 -> 2.060)
OPS.append(((5020.355, -24.37, 5020.392, -23.53), 0.003, 0.0, 'T1 plan'))
OPS.append(((5020.3615, -25.24, 5020.3645, -24.36), 0.003, 0.0, 'T1 plan edge'))   # old grid edge lines: keep vertical

for w, dx, dy, tag in OPS:
    print('%-14s dx=%+.4f dy=%+.4f  n=%d' % (tag, dx, dy, stretch(w, dx, dy, group=(tag == 'G' and abs(dx) > 0.05))))
d.saveas(out)
print('saved', out)
