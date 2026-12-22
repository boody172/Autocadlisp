"""Sections 1, 2, 3 redrawn to match their cut lines on the plan (widths, walls, levels from plan).
Layer build-ups merged into the sections (old typical details 1 and 2 removed)."""
import sys, math, ezdxf
from ezdxf import bbox
from ezdxf.math import Vec2
src, out = sys.argv[1:3]
d = ezdxf.readfile(src); msp = d.modelspace(); db = d.entitydb
TXT = {'layer': 'TEXT', 'style': 'AR', 'color': 256}
OUT = {'layer': 'TEXT', 'color': 8}

# ---------- templates (hatch patterns of the old details) ----------
TPL = {}
for key, h in (('tile', '1C5'), ('mortar', '1CA'), ('poly', '1CF'), ('conc', '1D4'), ('subbase', '1D9'),
               ('soil', '1DE'), ('inter', '221'), ('sand', '226'), ('aggr', '22B'), ('sub2', '230'),
               ('soil2', '235'), ('wall', '2F7'), ('joint', '302'), ('marble', '28C'), ('stepconc', '28A')):
    e = db[h]
    TPL[key] = dict(layer=e.dxf.layer, color=e.dxf.color, pat=e.dxf.pattern_name, solid=bool(e.dxf.solid_fill),
                    scale=e.dxf.get('pattern_scale', 1.0), angle=e.dxf.get('pattern_angle', 0.0))

class Sec:
    def __init__(s, ox, oz, u0, k):   # model x = ox + (u - u0); model y = oz + z ; k = scale factor vs 1:10
        s.ox, s.oz, s.u0, s.k = ox, oz, u0, k
        s.h = 0.024 * k               # 2.4 mm paper text
        s.ents = []
    def P(s, u, z): return (s.ox + (u - s.u0), s.oz + z)
    def add(s, e): s.ents.append(e); return e
    def poly(s, pts, closed=False, attr=None):
        return s.add(msp.add_lwpolyline([s.P(*p) for p in pts], close=closed, dxfattribs=attr or OUT))
    def fill(s, key, pts):
        t = TPL[key]
        h = msp.add_hatch(color=t['color'], dxfattribs={'layer': t['layer']})
        h.paths.add_polyline_path([s.P(*p) for p in pts], is_closed=True)
        if t['solid']: h.set_solid_fill(color=t['color'])
        else: h.set_pattern_fill(t['pat'], color=t['color'], scale=t['scale'] * s.k, angle=t['angle'])
        s.add(h); s.poly(pts, True)
    def rect(s, key, u1, z1, u2, z2): s.fill(key, [(u1, z1), (u2, z1), (u2, z2), (u1, z2)])
    def text(s, txt, u, z, h=None, align=None):
        t = msp.add_text(txt, dxfattribs=dict(TXT, height=h or s.h))
        if align: t.set_placement(s.P(u, z), align=align)
        else: t.dxf.insert = s.P(u, z)
        return s.add(t)
    def dim(s, p1, p2, base, vertical=False, text=None):
        st = 'S-20'; f = s.k / 2.0
        dm = msp.add_linear_dim(base=s.P(*base), p1=s.P(*p1), p2=s.P(*p2), angle=90 if vertical else 0,
                                dimstyle=st, override={'dimscale': f, 'dimdec': 2, 'dimzin': 0}, dxfattribs={'layer': 'DIM'})
        dm.dimension.dxf.text = text or '%.2f' % (abs(p2[1]-p1[1]) if vertical else abs(p2[0]-p1[0]))
        dm.render(); s.add(dm.dimension)
    def labels(s, items, u_lab, z_top):
        sp = s.h * 1.75; g = 0.012 * s.k; step = 0.03 * s.k; r = 0.004 * s.k
        for k, (txt, zt) in enumerate(items):
            zb = z_top - k * sp
            s.text(txt, u_lab, zb)
            zm = zb + s.h / 2
            xk = u_lab - g - step * (k + 1)
            s.poly([(u_lab - g, zm), (xk, zm), (xk, zt)])
            s.add(msp.add_circle(s.P(xk, zt), r, dxfattribs=OUT))
    def labels_x(s, items, u_lab, z_top):   # items (text, u_target, z_target), u_target descending
        sp = s.h * 1.75; g = 0.012 * s.k; r = 0.004 * s.k
        for k, (txt, ut, zt) in enumerate(items):
            zb = z_top - k * sp
            s.text(txt, u_lab, zb)
            zm = zb + s.h / 2
            s.poly([(u_lab - g, zm), (ut, zm), (ut, zt)])
            s.add(msp.add_circle(s.P(ut, zt), r, dxfattribs=OUT))
    def level(s, u, z, txt):
        a = 0.012 * s.k
        s.poly([(u, z), (u - a, z + 1.6 * a), (u + a, z + 1.6 * a)], True)
        s.poly([(u - a, z + 1.6 * a), (u + 6 * a + len(txt) * 0.0 , z + 1.6 * a)])
        s.text(txt, u + 1.6 * a, z + 2.2 * a)
    def zig_v(s, u, z1, z2, sign=1):   # vertical break line
        m = (z1 + z2) / 2; a = 0.02 * s.k / 2
        return [(u, z1), (u, m - a), (u + sign * a, m - a / 3), (u - sign * a, m + a / 3), (u, m + a), (u, z2)]
    def zig_h(s, u1, u2, z):            # horizontal break (top of wall), left->right
        m = (u1 + u2) / 2; a = 0.02 * s.k / 2
        return [(u1, z), (m - a, z), (m - a / 3, z + a), (m + a / 3, z - a), (m + a, z), (u2, z)]

AL = ezdxf.enums.TextEntityAlignment

# ======================= SECTION 1-1 : side passage, cut y = 27.90 =======================
S1 = Sec(100.0, 0.0, -20.40, 2.0)        # 1:20
L0 = 0.28                                 # +0.28 F.Y.L (plan, passage)
fa, fb = -20.016, -18.266                # wall faces, clear 1.75 (plan dims 4090 / 4093)
wb = -18.016                              # boundary wall 0.25 (plan)
zt, zg = L0 + 0.52, L0 - 0.442            # wall top (break), bottom of build-up
# villa wall (thickness not given on plan -> break line)
S1.fill('wall', [(fa, zg), (fa, zt)] + list(reversed(S1.zig_h(fa - 0.15, fa, zt)))[1:]
        + list(reversed(S1.zig_v(fa - 0.15, zg, zt)))[1:])
# boundary wall 0.25 (plan)
zt, zg = L0 + 0.52, L0 - 0.442            # wall top (break), bottom of build-up
# villa wall (thickness not given on plan -> break line)
S1.fill('wall', [(fa, zg)] + [p for p in reversed(S1.zig_v(fa - 0.15, zg, zt, 1))][::-1][::-1] and
        [(fa, zg), (fa, zt)] + list(reversed(S1.zig_h(fa - 0.15, fa, zt)))[1:] + list(reversed(S1.zig_v(fa - 0.15, zg, zt)))[1:-1])
# boundary wall
S1.fill('wall', [(fb, zg), (wb, zg)] + [(wb, zt)] + list(reversed(S1.zig_h(fb, wb, zt)))[1:-1] + [(fb, zt)])
# build-up (detail 1 layers), wall face to wall face
S1.rect('soil', fa, zg, fb, L0 - 0.362)
S1.rect('subbase', fa, L0 - 0.362, fb, L0 - 0.162)
S1.rect('conc', fa, L0 - 0.162, fb, L0 - 0.062)
S1.rect('poly', fa, L0 - 0.062, fb, L0 - 0.060)
S1.rect('mortar', fa + 0.01, L0 - 0.060, fb - 0.01, L0 - 0.010)
S1.rect('tile', fa + 0.01, L0 - 0.010, fb - 0.01, L0)
for u in (fa, fb - 0.01):                 # 1 cm perimeter joints (detail 5)
    S1.rect('joint', u, L0 - 0.060, u + 0.01, L0)
for u in (fa, fb - 0.01):                 # EF04 skirting 20 cm (detail 5)
    S1.rect('tile', u, L0 + 0.012, u + 0.01, L0 + 0.20)
S1.level(-18.75, L0, '+0.28 F.Y.L')
S1.text('VILLA WALL', fa - 0.19, 0.55, align=AL.BOTTOM_RIGHT)
S1.text('BOUNDARY WALL', wb + 0.04, 0.55, align=AL.BOTTOM_LEFT)
zd = zt + 0.20
S1.dim((fa, zt), (fb, zt), (fa, zd))
S1.dim((fb, zt), (wb, zt), (fa, zd))
S1.labels([('FF8 CERAMIC 45x45, 1 CM, JOINT 0.3CM', L0 - 0.005),
           ('MORTAR BED , 5 CM, TO FALLS', L0 - 0.035),
           ('POLYETHYLENE SHEET 0.02CM', L0 - 0.061),
           ('PLAIN CONCRETE C20, 10 CM + MESH', L0 - 0.112),
           ('SUB-BASE 20 CM, 95 %%%', L0 - 0.262),
           ('NATURAL GROUND, COMPACTED', L0 - 0.402)], -19.45, zg - 0.13)

# ======================= SECTION 2-2 : parking, cut y = 16.70 =======================
S2 = Sec(110.0, 0.0, -28.30, 2.5)        # 1:25
w0, w1 = -28.066, -27.816                 # boundary wall 0.25 (plan)
pe = -24.816                              # parking edge (plan dim 3.00 = 409B)
je = -24.806                              # 1 cm joint (plan)
ue = -24.50                               # end of cut in front yard (break)
zt2, zb2 = 0.55, -0.53
S2.fill('wall', [(w0, zb2), (w1, zb2), (w1, zt2)] + list(reversed(S2.zig_h(w0, w1, zt2)))[1:-1] + [(w0, zt2)])
# interlock 10x10x6 cm (plan, confirmed by user); layers below as detail 2
cb = pe - 0.15                            # concrete curb 15 x 30 inside the 3.00 (user confirmed)
S2.rect('soil2', w1, -0.53, pe, -0.45)
S2.rect('sub2', w1, -0.45, cb, -0.25)
S2.rect('sub2', cb, -0.45, pe, -0.30)
S2.rect('aggr', w1, -0.25, cb, -0.10)
S2.rect('sand', w1, -0.10, cb, -0.06)
S2.rect('marble', w1, -0.06, w1 + 0.10, 0.0)          # black row (plan, hatch 453B)
S2.rect('inter', w1 + 0.10, -0.06, cb, 0.0)
S2.rect('conc', cb, -0.30, pe, 0.0)                    # curb
S2.rect('joint', pe, -0.06, je, 0.0)                   # 1 cm joint (plan)
# front yard start (detail 1 layers, top flush) with break line
for key, z1, z2 in (('tile', -0.01, 0.0), ('mortar', -0.06, -0.01), ('poly', -0.062, -0.06),
                    ('conc', -0.162, -0.062), ('subbase', -0.362, -0.162), ('soil', -0.53, -0.362)):
    S2.rect(key, je if z1 >= -0.06 else pe, z1, ue, z2)
S2.poly(S2.zig_v(ue, -0.62, 0.07))
S2.text('BOUNDARY WALL', w1 + 0.06, 0.38)
S2.text('FRONT YARD', je + 0.05, 0.10)
zd2 = zt2 + 0.25
S2.dim((w0, zt2), (w1, zt2), (w0, zd2))
S2.dim((w1, zt2), (pe, 0.0), (w0, zd2))
S2.dim((w1, 0.0), (cb, 0.0), (w0, zd2 - 0.16))
S2.text('CONCRETE CURB 15x30 CM', cb - 0.30, 0.20, align=AL.BOTTOM_RIGHT)
S2.poly([(cb - 0.28, 0.20 + S2.h / 2), (cb + 0.075, 0.20 + S2.h / 2), (cb + 0.075, -0.05)])
S2.add(msp.add_circle(S2.P(cb + 0.075, -0.05), 0.004 * S2.k, dxfattribs=OUT))
S2.labels([('FF3 INTERLOCK 10x10x6 CM, GRAY', -0.03),
           ('BEDDING SAND 4 CM', -0.08),
           ('AGGREGATE BASE 1.5 CM', -0.175),
           ('SUB-BASE 20CM', -0.35),
           ('NATURAL GROUND, COMPACTED', -0.49)], -27.05, -0.70)
S2.text('INTERLOCK 10x10x6 CM, BLACK', w1 + 0.30, 0.12)
S2.poly([(w1 + 0.27, 0.12 + S2.h / 2), (w1 + 0.05, 0.12 + S2.h / 2), (w1 + 0.05, -0.02)])
S2.add(msp.add_circle(S2.P(w1 + 0.05, -0.02), 0.004 * S2.k, dxfattribs=OUT))

# ======================= SECTION 3-3 : step ST-1, cut x = -21.55 =======================
S3 = Sec(120.0, 0.0, 19.80, 2.0)         # 1:20 ; u = plan y
u0, uE = 19.95, 22.45                     # cut line ends
r1, r2 = 20.571, 20.871                   # finished riser faces (plan)
mb = 21.211                               # end of FF9 band, start of MARBLE 30x60 (plan)
S3.fill('stepconc', [(u0, 0.09), (r1 + 0.02, 0.09), (r1 + 0.02, 0.24), (r2 + 0.02, 0.24), (r2 + 0.02, 0.39),
                     (uE, 0.39), (uE, -0.10), (u0, -0.10)])
S3.rect('tile', u0, 0.09, r1, 0.15)                                  # FF8 yard tile + bed
S3.fill('marble', [(r1, 0.15), (r1, 0.30), (r2, 0.30), (r2, 0.45), (mb, 0.45), (mb, 0.39), (r2 + 0.02, 0.39),
                   (r2 + 0.02, 0.24), (r1 + 0.02, 0.24), (r1 + 0.02, 0.15)])
S3.poly([(mb, 0.39), (uE, 0.39), (uE, 0.45), (mb, 0.45)], True)      # MARBLE 30x60 (landing, plan)
S3.poly(S3.zig_v(u0, -0.16, 0.21))
S3.poly(S3.zig_v(uE, -0.16, 0.51))
S3.level(u0 + 0.10, 0.15, '+0.15')
S3.level(mb + 0.45, 0.45, '+0.45 F.F.L')
S3.dim((r1, 0.15), (r1, 0.30), (r1 - 0.07, 0.0), vertical=True)
S3.dim((r2, 0.30), (r2, 0.45), (r1 + 0.06, 0.0), vertical=True)
S3.dim((r1, 0.30), (r2, 0.30), (r1, 0.62))
S3.dim((r2, 0.45), (mb, 0.45), (r1, 0.62))
S3.labels_x([('MARBLE 30x60 (AS PLAN)', 21.40, 0.42),
             ('CONCRETE STEP', 21.00, 0.05),
             ('FF9 MARBLE 3 cm (TREAD)', 20.72, 0.27),
             ('FF9 MARBLE 2 cm (RISER)', r1 + 0.01, 0.22),
             ('FF8 YARD TILE', 20.20, 0.12)], 21.55, -0.25)

import json
# ---- remove old typical details 1, 2, 3 (model) ----
for cx, cy, hw, hh in ((40.72, -0.17, 0.85, 0.55), (44.72, -0.17, 0.85, 0.55), (50.15, 0.2, 1.36, 0.9)):
    for e in list(msp):
        if e in sum([x.ents for x in (S1, S2, S3)], []): continue
        try: b = bbox.extents([e], fast=True)
        except Exception: continue
        if b.has_data and abs(b.center.x - cx) < hw and abs(b.center.y - cy) < hh:
            msp.delete_entity(e)
# ---- viewports on EX-02 ----
for h, s_, mmpm in (('402', S1, 50.0), ('408', S2, 40.0), ('40E', S3, 50.0)):
    vp = db[h]; b = bbox.extents(s_.ents, fast=True)
    vp.dxf.view_center_point = ((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2)
    vp.dxf.view_height = vp.dxf.height / mmpm
for h, t in (('405', 'SECTION 1-1  -  SIDE PASSAGE'), ('406', 'FF8 ceramic, wall to wall as plan'), ('407', 'SCALE 1:20'),
             ('40B', 'SECTION 2-2  -  PARKING'), ('40C', 'FF3 interlock 10x10x6 cm (as plan)'), ('40D', 'SCALE 1:25'),
             ('411', 'SECTION 3-3  -  STEP ST-1  (FRONT ENTRANCE)')):
    db[h].dxf.text = t
# ---- plan: new cut lines 1-1 and 2-2 (transverse), old long ones removed ----
ref = db['415C']; tref = db['4079']
LA = {'layer': ref.dxf.layer, 'linetype': ref.dxf.linetype, 'color': ref.dxf.color}
if ref.dxf.hasattr('ltscale'): LA['ltscale'] = ref.dxf.ltscale
TA = {'layer': tref.dxf.layer, 'height': tref.dxf.height, 'style': tref.dxf.style, 'color': tref.dxf.color}
for hd in ('4161', '4162', '4163', '4164', '407F', '4081', '415C', '415D', '415E', '4079', '407A'):
    msp.delete_entity(db[hd])
T = 0.47
def cut(n, y, x1, x2, dx1=-0.12, dy=0.06):
    msp.add_lwpolyline([(x1, y + T), (x1, y), (x2, y), (x2, y + T)], dxfattribs=LA)
    msp.add_lwpolyline([(x1, y + T), (x1 + 0.24, y)], dxfattribs=LA)
    msp.add_lwpolyline([(x2, y + T), (x2 - 0.24, y)], dxfattribs=LA)
    for x, dx in ((x1, dx1), (x2, -0.12)):
        t = msp.add_text(n, dxfattribs=TA); t.dxf.insert = (x + dx, y + T + dy)
cut('1', 27.90, -20.75, -17.70)
cut('2', 16.70, -28.25, -24.66, dx1=-0.14, dy=0.12)   # '2' kept clear of the interlock notes
d.saveas(out)
res = {}
for n, s in (('S1', S1), ('S2', S2), ('S3', S3)):
    b = bbox.extents(s.ents, fast=True)
    res[n] = [b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y]
print(json.dumps(res))
