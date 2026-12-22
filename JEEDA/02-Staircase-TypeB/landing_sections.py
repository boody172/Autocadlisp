"""Stair TYPE B - GF landings: sections F-F (+1.98) and G-G (+2.83), nosing detail 1:5, hatch key,
section marks on the GF plan, new sheet 'LANDINGS SECTIONS' with its own copy of the title block."""
import sys, ezdxf
from ezdxf import bbox
from ezdxf.enums import TextEntityAlignment as TA
SRC, OUT = sys.argv[1:3]
HS = dict(a.split('=') for a in sys.argv[3:])            # hatch scale overrides for tuning
d = ezdxf.readfile(SRC); m = d.modelspace(); db = d.entitydb
UF = 70.76858791464453                                    # mm per paper unit (layout 'con dim stairse')
def ratio(k): return 1000.0 / k / UF
for name in ('A-SECT-LINE', 'A-SECT-PATT', 'A-SECT-TEXT', 'A-SECT-DIMS', 'A-SECT-MARK'):
    if name not in d.layers: d.layers.add(name, color=7)
STY = 'LND-ARIAL'
if STY not in d.styles: d.styles.new(STY, dxfattribs={'font': 'arial.ttf', 'height': 0, 'width': 1.0})
HP = {'marble': ('ANSI37', float(HS.get('marble', 0.06))), 'mortar': ('AR-SAND', float(HS.get('mortar', 0.014))),
      'conc': ('AR-CONC', float(HS.get('conc', 0.02))), 'wall': ('ANSI31', float(HS.get('wall', 0.05))), 'skirt': ('ANSI32', float(HS.get('skirt', 0.08)))}

def dimstyle(k):
    name = 'LND-%d' % k
    ds = d.dimstyles.get(name) if name in d.dimstyles else d.dimstyles.new(name)
    th = 0.0025 * k
    for a, v in dict(dimtxt=th, dimasz=th * 0.5, dimtsz=th * 0.4, dimexe=th * 0.5, dimexo=th * 0.4, dimgap=th * 0.3,
                     dimtad=1, dimtih=0, dimtoh=0, dimdec=2, dimzin=0, dimscale=1.0, dimlfac=1.0, dimclrd=0,
                     dimclre=0, dimclrt=0, dimtofl=1, dimtix=0, dimjust=0, dimtmove=2).items():
        ds.dxf.set(a, v)
    ds.dxf.dimtxsty = STY
    return name

class Sheet:
    def __init__(s, ox, oy, k, sx=1):
        s.ox, s.oy, s.k, s.sx = ox, oy, k, sx
        s.th = 0.0025 * k; s.ds = dimstyle(k); s.ents = []
    def P(s, u, z): return (s.ox + s.sx * u, s.oy + z)
    def add(s, e): s.ents.append(e); return e
    def pl(s, pts, closed=False, lay='A-SECT-LINE', w=0):
        e = m.add_lwpolyline([s.P(*p) for p in pts], close=closed, dxfattribs={'layer': lay})
        if w: e.dxf.const_width = w
        return s.add(e)
    def fill(s, kind, pts, outline=True):
        pat, sc = HP[kind]
        h = m.add_hatch(color=256, dxfattribs={'layer': 'A-SECT-PATT'})
        h.paths.add_polyline_path([s.P(*p) for p in pts], is_closed=True)
        h.set_pattern_fill(pat, color=256, scale=sc * s.k / 15.0)
        s.add(h)
        if outline: s.pl(pts, True)
    def rect(s, kind, u1, z1, u2, z2): s.fill(kind, [(u1, z1), (u2, z1), (u2, z2), (u1, z2)])
    def text(s, t, u, z, h=None, al=TA.MIDDLE_CENTER, rot=0):
        e = m.add_text(t, dxfattribs={'layer': 'A-SECT-TEXT', 'style': STY, 'height': h or s.th, 'rotation': rot})
        e.set_placement(s.P(u, z), align=al)
        return s.add(e)
    def zig(s, p, q):                                       # break line p->q with one zig in the middle
        (u1, z1), (u2, z2) = p, q; a = 0.012 * s.k / 1.5 / 10 * 1.5
        a = 0.0018 * s.k
        mu, mz = (u1 + u2) / 2, (z1 + z2) / 2
        if abs(z2 - z1) > abs(u2 - u1):                     # vertical
            sg = 1 if z2 > z1 else -1
            pts = [p, (u1, mz - sg * a), (u1 + a, mz - sg * a / 3), (u1 - a, mz + sg * a / 3), (u1, mz + sg * a), q]
        else:
            sg = 1 if u2 > u1 else -1
            pts = [p, (mu - sg * a, z1), (mu - sg * a / 3, z1 + a), (mu + sg * a / 3, z1 - a), (mu + sg * a, z1), q]
        return s.pl(pts)
    def dim(s, p1, p2, base, vertical=False, text='<>'):
        dm = m.add_linear_dim(base=s.P(*base), p1=s.P(*p1), p2=s.P(*p2), angle=90 if vertical else 0,
                              dimstyle=s.ds, text=text, dxfattribs={'layer': 'A-SECT-DIMS'})
        dm.render(); s.add(dm.dimension)
    def tag(s, n, u, z, tu, tz):                            # numbered circle at (u,z), leader to (tu,tz)
        r = 0.002 * s.k * 1.15
        s.add(m.add_circle(s.P(u, z), r, dxfattribs={'layer': 'A-SECT-TEXT'}))
        s.text(str(n), u, z, h=r * 1.05)
        dx, dz = tu - u, tz - z; L = (dx * dx + dz * dz) ** 0.5
        if L > r * 1.05:
            s.pl([(u + dx / L * r, z + dz / L * r), (tu, tz)], lay='A-SECT-TEXT')
            s.add(m.add_circle(s.P(tu, tz), r * 0.13, dxfattribs={'layer': 'A-SECT-TEXT'}))
    def level(s, u, z, t):
        a = 0.0016 * s.k
        s.fill_tri = None
        s.pl([(u, z), (u - a, z + 1.4 * a), (u + a, z + 1.4 * a)], True, lay='A-SECT-TEXT')
        s.text(t, u, z + 1.4 * a + s.th * 0.9, al=TA.MIDDLE_CENTER)

def fmt(v):
    t = '%.3f' % v
    return t[:-1] if t.endswith('0') else t

GR = (0.03, 0.06, 0.09); GW, GD = 0.006, 0.003            # grooves: distance from nose; drawn width/depth (not dimensioned)
def strip_poly(L, z0=0.0):
    pts = [(L - 0.32, z0 - 0.03), (L - 0.32, z0)]
    for g in sorted(GR, reverse=True):
        c = L - g
        pts += [(c - GW / 2, z0), (c - GW / 2, z0 - GD), (c + GW / 2, z0 - GD), (c + GW / 2, z0)]
    pts += [(L, z0), (L, z0 - 0.03)]
    return pts

def section(S, L, joints, lev, levels):
    W, ZT, ZB, UE = 0.20, 0.30, -0.75, L + 0.58
    # wall + skirting
    S.rect('wall', -W, ZB, 0, ZT); S.zig((-W, ZT), (0, ZT)); S.zig((-W, ZB), (0, ZB))
    # concrete (landing slab + two steps), cut by break lines
    S.fill('conc', [(0, -0.06), (L - 0.02, -0.06), (L - 0.02, -0.23), (L + 0.27, -0.23), (L + 0.27, -0.40),
                    (UE, -0.40), (UE, ZB), (0, ZB)])
    S.zig((UE, -0.40), (UE, ZB)); S.zig((0, ZB), (UE, ZB))
    pitch = 0.17 / 0.29
    S.fill('skirt', [(0, 0), (L, 0), (L, -0.17), (L + 0.29, -0.17), (L + 0.29, -0.34), (UE, -0.34),
                     (UE, 0.10 - (UE - L) * pitch), (L, 0.10), (0, 0.10)])
    S.zig((UE, -0.34), (UE, 0.10 - (UE - L) * pitch))
    # mortar beds
    S.rect('mortar', 0, -0.06, L - 0.02, -0.03); S.rect('mortar', L - 0.02, -0.23, L + 0.27, -0.20)
    S.rect('mortar', L + 0.27, -0.40, UE, -0.37)
    # landing marble 30x60 (joints) + grooved nosing strip
    xs = [0.0] + joints + [L - 0.32]
    for a, b in zip(xs[:-1], xs[1:]): S.rect('marble', a, -0.03, b, 0)
    S.fill('marble', strip_poly(L))
    # risers 20 mm, treads 30 mm
    S.rect('marble', L - 0.02, -0.17, L, -0.03); S.rect('marble', L - 0.02, -0.20, L + 0.29, -0.17)
    S.rect('marble', L + 0.27, -0.34, L + 0.29, -0.20); S.rect('marble', L + 0.27, -0.37, UE, -0.34)
    # dimensions: tiles + strip (z .17), landing (z .32), risers (right)
    pts = xs + [L]
    for a, b in zip(pts[:-1], pts[1:]): S.dim((a, 0), (b, 0), (0, 0.26), text=fmt(b - a))
    S.dim((0, 0), (L, 0), (0, 0.41), text=fmt(L))
    S.dim((L, 0), (L + 0.29, -0.17), (UE + 0.10, 0), vertical=True, text='0.17')
    S.dim((L + 0.29, -0.17), (UE, -0.34), (UE + 0.10, 0), vertical=True, text='0.17')
    # levels
    S.level(L + 0.45, 0, lev)
    # tags (numbers = KEY)
    t1 = (joints[0] + joints[1]) / 2
    S.tag(1, t1, 0.165, t1, -0.015)
    S.tag(2, L - 0.22, 0.165, L - 0.22, -0.015)
    S.tag(3, 0.12, 0.165, 0.12, 0.05)
    S.tag(4, L + 0.145, 0.085, L + 0.145, -0.185)
    S.tag(5, L + 0.30, 0.085, L + 0.28, -0.27)
    S.tag(6, UE + 0.22, -0.385, UE - 0.04, -0.385)
    S.tag(7, UE + 0.12, -0.58, UE - 0.10, -0.58)
    S.tag(8, -W - 0.10, -0.30, -0.10, -0.30)
    return S

# ---------------- sections ----------------
SF = section(Sheet(-122.0, -122.0, 15, -1), 1.15, [0.265, 0.565], '+1.98', None)
SG = section(Sheet(-119.0, -122.0, 15, -1), 1.14, [0.26, 0.56], '+2.83', None)

# ---------------- nosing detail 1:5 (landing +1.98, same build-up on +2.83) ----------------
D = Sheet(-118.0, -122.0, 5); L = 1.15; a0, a1, zb = L - 0.36, L + 0.15, -0.30
D.rect('marble', a0, -0.03, L - 0.32, 0); D.fill('marble', strip_poly(L))
D.rect('mortar', a0, -0.06, L - 0.02, -0.03)
D.rect('marble', L - 0.02, -0.17, L, -0.03); D.rect('marble', L - 0.02, -0.20, a1, -0.17)
D.rect('mortar', L - 0.02, -0.23, a1, -0.20)
D.fill('conc', [(a0, -0.06), (L - 0.02, -0.06), (L - 0.02, -0.23), (a1, -0.23), (a1, zb), (a0, zb)])
D.zig((a0, 0.0), (a0, zb)); D.zig((a1, -0.17), (a1, zb)); D.zig((a0, zb), (a1, zb))
D.dim((L - 0.09, 0), (L, 0), (0, 0.055), text='3 x 0.03')
D.dim((L - 0.32, 0), (L, 0), (0, 0.10), text='0.32')
D.dim((L, 0), (a1, -0.17), (a1 + 0.035, 0), vertical=True, text='0.17')
D.tag(1, a0 - 0.035, -0.015, a0 + 0.015, -0.015)
D.tag(6, a0 - 0.035, -0.045, a0 + 0.015, -0.045)
D.tag(7, a0 - 0.035, -0.15, a0 + 0.02, -0.15)
D.tag(2, L - 0.20, 0.025, L - 0.20, 0)
D.tag(5, L + 0.06, -0.09, L, -0.09)
D.tag(4, L + 0.14, -0.09, L + 0.14, -0.17)

# ---------------- KEY (hatch legend) ----------------
K = Sheet(-115.0, -122.0, 15)
KEY = [(1, 'marble', 'MARBLE TILES 30x60 cm, 30 mm (M1)'),
       (2, 'marble', 'MARBLE NOSING STRIP 32 cm, 30 mm (M1)'),
       (None, None, 'WITH 3 ANTI-SLIP GROOVES'),
       (3, 'skirt', 'MARBLE SKIRTING 20 mm (M2), SEEN BEYOND'),
       (None, None, 'RAKED, TOP 0.10 ABOVE STEP LINE'),
       (4, 'marble', 'MARBLE TREAD 30 mm (M1)'),
       (5, 'marble', 'MARBLE RISER 20 mm (M1)'),
       (6, 'mortar', 'CEMENT MORTAR 30 mm'),
       (7, 'conc', 'R.C. (AS STRUCTURAL DWGS)'),
       (8, 'wall', 'WALL')]
rh = 0.12; z = 0.0
for n, kind, t in KEY:
    if n is not None:
        K.tag(n, 0.0, z, 0.0, z)
        K.rect(kind, 0.07, z - 0.035, 0.29, z + 0.035)
    K.text(t, 0.34, z, al=TA.MIDDLE_LEFT)
    z -= rh if n is not None or True else 0

# ---------------- section marks on the GF plan ----------------
MK = []
def mark(cx, cy, horiz_cut, view, letter, lpos):
    """thick cut segment centred (cx,cy); arrow (filled triangle) to 'view'; letter at lpos"""
    hl, tb, th, h = 0.115, 0.06, 0.12, 0.13
    if horiz_cut: seg = [(cx - hl, cy), (cx + hl, cy)]
    else: seg = [(cx, cy - hl), (cx, cy + hl)]
    e = m.add_lwpolyline(seg, dxfattribs={'layer': 'A-SECT-MARK'}); e.dxf.const_width = 0.025; MK.append(e)
    vx, vy = view
    tri = [(cx - tb * abs(vy), cy - tb * abs(vx)), (cx + tb * abs(vy), cy + tb * abs(vx)), (cx + vx * th, cy + vy * th)]
    hh = m.add_hatch(color=256, dxfattribs={'layer': 'A-SECT-MARK'}); hh.paths.add_polyline_path(tri, is_closed=True)
    hh.set_solid_fill(color=256); MK.append(hh)
    MK.append(m.add_lwpolyline(tri, close=True, dxfattribs={'layer': 'A-SECT-MARK'}))
    t = m.add_text(letter, dxfattribs={'layer': 'A-SECT-MARK', 'style': STY, 'height': h})
    t.set_placement(lpos, align=TA.MIDDLE_CENTER); MK.append(t)
yF = -114.45
mark(-123.845, yF, True, (0, -1), 'F', (-123.845, yF + 0.17))
mark(-121.575, yF, True, (0, -1), 'F', (-121.575, yF + 0.17))
xG = -122.95
mark(xG, -110.865, False, (-1, 0), 'G', (xG + 0.15, -110.865))
mark(xG, -115.05, False, (-1, 0), 'G', (xG + 0.15, -115.05))
# marble skirting (M2) on plan: 20 mm band on the wall faces of the GF flights and landings
SK = [[(-119.98, -114.705), (-123.44, -114.705), (-123.44, -111.23), (-120.85, -111.23)]]
for pts in SK:
    e = m.add_lwpolyline(pts, dxfattribs={'layer': 'A-SECT-MARK'}); e.dxf.const_width = 0.02
t = m.add_text('MARBLE SKIRTING (M2)', dxfattribs={'layer': 'A-SECT-MARK', 'style': STY, 'height': 0.09})
t.set_placement((-122.62, -110.72), align=TA.MIDDLE_LEFT)
m.add_lwpolyline([(-122.65, -110.72), (-122.72, -110.72), (-122.72, -111.23)], dxfattribs={'layer': 'A-SECT-MARK'})
m.add_circle((-122.72, -111.23), 0.012, dxfattribs={'layer': 'A-SECT-MARK'})

# ---------------- title block copy (model) for the new sheet ----------------
src_l = d.layouts.get('con dim stairse')
vtb = db['B27E']; DY = -200.0
cx, cy = vtb.dxf.view_center_point.x, vtb.dxf.view_center_point.y
hw = vtb.dxf.width / vtb.dxf.height * vtb.dxf.view_height / 2; hh_ = vtb.dxf.view_height / 2
cp = []
for e in list(m):
    if e.dxftype() in ('VIEWPORT',): continue
    try: b = bbox.extents([e], fast=True)
    except Exception: continue
    if not b.has_data: continue
    if b.extmax.x > cx - hw and b.extmin.x < cx + hw and b.extmax.y > cy - hh_ and b.extmin.y < cy + hh_: cp.append(e)
NEWH = {}
for e in cp:
    c = e.copy(); m.add_entity(c); c.translate(0, DY, 0); NEWH[e.dxf.handle] = c
NEWH['3D40D'].text = NEWH['3D40D'].text.replace('STAIRCASE - CONCRETE DIMENSION', 'STAIRCASE - LANDINGS SECTIONS')
print('title block entities copied', len(cp))

# ---------------- new layout ----------------
lay = d.layouts.new('LANDINGS SECTIONS')
sl = src_l.dxf_layout.dxf
for k in ('plot_configuration_file', 'paper_size', 'left_margin', 'bottom_margin', 'right_margin', 'top_margin',
          'paper_width', 'paper_height', 'plot_origin_x_offset', 'plot_origin_y_offset', 'plot_window_x1',
          'plot_window_y1', 'plot_window_x2', 'plot_window_y2', 'scale_numerator', 'scale_denominator',
          'plot_layout_flags', 'plot_paper_units', 'plot_rotation', 'plot_type', 'current_style_sheet',
          'standard_scale_type', 'shade_plot_mode', 'shade_plot_resolution_level', 'shade_plot_custom_dpi',
          'unit_factor', 'paper_image_origin_x', 'paper_image_origin_y', 'limmin', 'limmax', 'extmin', 'extmax'):
    if sl.hasattr(k): lay.dxf_layout.dxf.set(k, sl.get(k))
for h in ('3A014', '3A0E4'):
    c = db[h].copy(); lay.add_entity(c)
def vp(cxp, cyp, wp, hp, vc, k):
    v = lay.add_viewport(center=(cxp, cyp), size=(wp, hp), view_center_point=vc, view_height=hp / ratio(k))
    v.dxf.layer = vtb.dxf.layer; v.dxf.flags = vtb.dxf.flags
    return v
v = lay.add_viewport(center=vtb.dxf.center, size=(vtb.dxf.width, vtb.dxf.height),
                     view_center_point=(cx, cy + DY), view_height=vtb.dxf.view_height)
v.dxf.layer = vtb.dxf.layer; v.dxf.flags = vtb.dxf.flags
def centre(S):
    b = bbox.extents(S.ents, fast=True)
    return ((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2), b
TT = db['3A088']
def ptitle(t, x, y, h):
    c = TT.copy(); lay.add_entity(c); c.text = t; c.dxf.insert = (x, y); c.dxf.char_height = h
    c.dxf.width = 2.4; c.dxf.attachment_point = 5
ROWS = []
for S, cxp, title in ((SF, 3.55, 'SECTION F-F  -  LANDING +1.98'), (SG, 6.25, 'SECTION G-G  -  LANDING +2.83')):
    (vcx, vcy), b = centre(S)
    wp = (b.extmax.x - b.extmin.x) * ratio(15) + 0.10; hp = (b.extmax.y - b.extmin.y) * ratio(15) + 0.10
    vp(cxp, 5.30, wp, hp, (vcx, vcy), 15)
    ptitle(title, cxp, 5.30 - hp / 2 - 0.07, 0.06); ptitle('SCALE 1:15', cxp, 5.30 - hp / 2 - 0.16, 0.04)
    print(title, 'vp', round(wp, 3), round(hp, 3))
# key plan 1:50
vp(3.12, 3.45, 1.40, 1.13, (-121.48, -113.0), 60)
ptitle('KEY PLAN - G.F', 3.12, 2.80, 0.05); ptitle('SCALE 1:60', 3.12, 2.71, 0.04)
(vcx, vcy), b = centre(D)
wp = (b.extmax.x - b.extmin.x) * ratio(5) + 0.10; hp = (b.extmax.y - b.extmin.y) * ratio(5) + 0.10
vp(4.80, 3.40, wp, hp, (vcx, vcy), 5)
ptitle('DETAIL - GROOVED NOSING STRIP', 4.80, 3.40 - hp / 2 - 0.07, 0.05); ptitle('SCALE 1:5', 4.80, 3.40 - hp / 2 - 0.15, 0.04)
print('detail vp', round(wp, 3), round(hp, 3))
(vcx, vcy), b = centre(K)
wp = (b.extmax.x - b.extmin.x) * ratio(15) + 0.10; hp = (b.extmax.y - b.extmin.y) * ratio(15) + 0.10
vp(6.70, 3.40, wp, hp, (vcx, vcy), 15)
ptitle('KEY', 6.70, 3.40 + hp / 2 + 0.06, 0.05)
print('key vp', round(wp, 3), round(hp, 3))
c = db['3A058'].copy(); lay.add_entity(c); c.text = 'STAIRCASE LANDINGS - SECTIONS'
d.saveas(OUT)
