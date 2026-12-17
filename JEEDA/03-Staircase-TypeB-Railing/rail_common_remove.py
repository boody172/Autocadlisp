"""Build R01 of TYPE B staircase shop drawing (marble finishes only)."""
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
gone = 0
for h in RAIL:
    e = d.entitydb.get(h)
    if e is not None and e.is_alive:
        m.delete_entity(e); gone += 1
print('railing entities removed:', gone, '/', len(RAIL))

print('plan leftovers removed:', remove_plan_rail_leftovers())
