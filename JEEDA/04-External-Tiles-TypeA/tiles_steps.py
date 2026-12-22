"""R03-FINAL-2 (user DWG of 22-12): no movement joints; step sections ST-2, ST-3, ST-4 on new sheet EX-03.
Works on the user's own file: nothing else is redrawn, user edits are kept."""
import sys, json, ezdxf
from ezdxf import bbox
src, tpl_src, out = sys.argv[1:4]
d = ezdxf.readfile(src); msp = d.modelspace(); db = d.entitydb
AL = ezdxf.enums.TextEntityAlignment
TXT = {'layer': 'TEXT', 'style': 'AR', 'color': 256}
OUT = {'layer': 'TEXT', 'color': 8}

# hatch templates = the ones used by sections 1-3 (read from the build that still had the old details)
t = ezdxf.readfile(tpl_src).entitydb
TPL = {}
for key, h in (('tile', '1C5'), ('conc', '1D4'), ('wall', '2F7'), ('marble', '28C'), ('stepconc', '28A')):
    e = t[h]
    TPL[key] = dict(layer=e.dxf.layer, color=e.dxf.color, pat=e.dxf.pattern_name, solid=bool(e.dxf.solid_fill),
                    scale=e.dxf.get('pattern_scale', 1.0), angle=e.dxf.get('pattern_angle', 0.0))
for k in TPL:
    if TPL[k]['layer'] not in d.layers: d.layers.add(TPL[k]['layer'])

class Sec:
    def __init__(s, ox, oz, u0, k):
        s.ox, s.oz, s.u0, s.k = ox, oz, u0, k
        s.h = 0.024 * k
        s.ents = []
    def P(s, u, z): return (s.ox + (u - s.u0), s.oz + z)
    def add(s, e): s.ents.append(e); return e
    def poly(s, pts, closed=False):
        return s.add(msp.add_lwpolyline([s.P(*p) for p in pts], close=closed, dxfattribs=OUT))
    def fill(s, key, pts):
        tp = TPL[key]
        h = msp.add_hatch(color=tp['color'], dxfattribs={'layer': tp['layer']})
        h.paths.add_polyline_path([s.P(*p) for p in pts], is_closed=True)
        if tp['solid']: h.set_solid_fill(color=tp['color'])
        else: h.set_pattern_fill(tp['pat'], color=tp['color'], scale=tp['scale'] * s.k, angle=tp['angle'])
        s.add(h); s.poly(pts, True)
    def rect(s, key, u1, z1, u2, z2): s.fill(key, [(u1, z1), (u2, z1), (u2, z2), (u1, z2)])
    def text(s, txt, u, z, align=None):
        e = msp.add_text(txt, dxfattribs=dict(TXT, height=s.h))
        if align: e.set_placement(s.P(u, z), align=align)
        else: e.dxf.insert = s.P(u, z)
        return s.add(e)
    def dim(s, p1, p2, base, vertical=False, text=None):
        dm = msp.add_linear_dim(base=s.P(*base), p1=s.P(*p1), p2=s.P(*p2), angle=90 if vertical else 0,
                                dimstyle='S-20', override={'dimscale': s.k / 2.0, 'dimdec': 2, 'dimzin': 0},
                                dxfattribs={'layer': 'DIM'})
        dm.dimension.dxf.text = text
        dm.render(); s.add(dm.dimension)
    def labels_x(s, items, u_lab, z_top):   # leaders go left then up; items top->bottom with target u descending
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
        s.poly([(u - a, z + 1.6 * a), (u + 6 * a, z + 1.6 * a)])
        s.text(txt, u + 1.6 * a, z + 2.2 * a)
    def zig_v(s, u, z1, z2):
        m = (z1 + z2) / 2; a = 0.01 * s.k
        return [(u, z1), (u, m - a), (u + a, m - a / 3), (u - a, m + a / 3), (u, m + a), (u, z2)]
    def zig_h(s, u1, u2, z):
        m = (u1 + u2) / 2; a = 0.01 * s.k
        return [(u1, z), (m - a, z), (m - a / 3, z + a), (m + a / 3, z - a), (m + a, z), (u2, z)]

F = 0.06     # finish + bed (as section 3-3)
def step(S, u0, uE, r, t_end, LL, LU, up_right, brk_left=True):
    """one riser. up_right: upper level on the +u side (riser faces -u). r = finished riser face,
    t_end = far edge of the FF9 tread. Returns nothing; draws concrete, finishes, marble, breaks."""
    s = 1 if up_right else -1
    rb = r + s * 0.02                                  # back of the 2 cm riser marble
    lo0, hi1 = (u0, uE) if up_right else (uE, u0)       # lower side starts at lo0, upper side ends at hi1
    S.fill('stepconc', [(lo0, -0.10), (hi1, -0.10), (hi1, LU - F), (rb, LU - F), (rb, LL - F), (lo0, LL - F)])
    S.rect('tile', min(lo0, r), LL - F, max(lo0, r), LL)                      # lower floor tile + bed
    S.fill('marble', [(t_end, LU), (r, LU), (r, LL - F), (rb, LL - F), (rb, LU - F), (t_end, LU - F)])
    if brk_left: S.poly(S.zig_v(u0, -0.16, (LL if up_right else LU) + 0.06))
    S.poly(S.zig_v(uE, -0.16, (LU if up_right else LL) + 0.06))

ents_new = []
# ======================= SECTION 5-5 : ST-2  front yard +0.15 > side passage +0.25, cut x = -19.40 =======================
S5 = Sec(130.0, 0.0, 19.70, 1.0)          # 1:10, u = plan y
u0, uE, r, te = 19.70, 20.74, 20.396, 20.696   # plan: riser line 20.351-20.401, FF9 band 20.396-20.696 (dim 0.30)
step(S5, u0, uE, r, te, 0.15, 0.25, True)
S5.rect('tile', te, 0.25 - F, uE, 0.25)                                     # FF8 passage tile + bed
S5.level(u0 + 0.07, 0.15, '+0.15 F.Y.L')
S5.level(r + 0.08, 0.25, '+0.25 F.Y.L')
S5.dim((r, 0.15), (r, 0.25), (r - 0.07, 0.0), vertical=True, text='0.10')
S5.dim((r, 0.25), (te, 0.25), (r, 0.42), text='0.30')
S5.labels_x([('FF8 PASSAGE TILE', 20.72, 0.22),
             ('CONCRETE STEP', 20.70, 0.05),
             ('FF9 MARBLE 30 cm (TREAD)', 20.58, 0.22),
             ('FF9 MARBLE 10 cm (RISER)', r + 0.01, 0.16),
             ('FF8 YARD TILE', 20.00, 0.12)], 20.83, 0.04)

# ======================= SECTION 6-6 : ST-3  side passage +0.28 > villa side door +0.45, cut y = 27.90 =======================
S6 = Sec(140.0, 0.0, -20.70, 1.0)         # 1:10, u = plan x
u0, uE, mb, r = -20.70, -19.60, -20.361, -20.086   # plan: MARBLE 30x60 -20.661..-20.361, FF9 band -20.361..-20.086 (dim 0.27)
step(S6, u0, uE, r, mb, 0.28, 0.45, False)
S6.poly([(u0, 0.45 - F), (mb, 0.45 - F), (mb, 0.45), (u0, 0.45)], True)    # MARBLE 30x60 inside the door (plan)
S6.level(u0 + 0.08, 0.45, '+0.45 F.F.L')
S6.level(r + 0.12, 0.28, '+0.28 F.Y.L')
S6.dim((r, 0.28), (r, 0.45), (r + 0.07, 0.0), vertical=True, text='0.17')
S6.dim((mb, 0.45), (r, 0.45), (mb, 0.62), text='0.27')
S6.labels_x([('FF8 PASSAGE TILE', -19.75, 0.25),
             ('FF9 MARBLE 17 cm (RISER)', r - 0.01, 0.35),
             ('FF9 MARBLE 27 cm (TREAD)', -20.20, 0.42),
             ('CONCRETE STEP', -20.30, 0.10),
             ('MARBLE 30x60 (AS PLAN)', -20.60, 0.42)], -19.54, 0.18)

# ======================= SECTION 7-7 : ST-4  back yard +0.35 > back door landing +0.45, cut x = -25.06 =======================
S7 = Sec(150.0, 0.0, 36.40, 1.0)          # 1:10, u = plan y
w, mb, r, uE = 36.626, 37.726, 37.976, 38.45   # plan: villa wall 36.626, landing MARBLE 30x60 to 37.726, FF9 band to 37.976
step(S7, w, uE, r, mb, 0.35, 0.45, False, brk_left=False)
S7.poly([(w, 0.45 - F), (mb, 0.45 - F), (mb, 0.45), (w, 0.45)], True)      # landing MARBLE 30x60 (plan)
zt = 0.65
S7.fill('wall', [(w, -0.10), (w, zt)] + list(reversed(S7.zig_h(w - 0.20, w, zt)))[1:] + [(w - 0.20, -0.10)])   # wall 0.20 (plan lines 413B/413D)
S7.level(w + 0.25, 0.45, '+0.45 F.F.L (LANDING)')
S7.level(r + 0.15, 0.35, '+0.35 F.Y.L')
S7.text('VILLA WALL', w - 0.26, 0.40, align=AL.BOTTOM_RIGHT)
S7.dim((r, 0.35), (r, 0.45), (r + 0.07, 0.0), vertical=True, text='0.10')
S7.dim((w, zt), (mb, zt), (w, zt + 0.12), text='1.10')
S7.dim((mb, zt), (r, zt), (w, zt + 0.12), text='0.25')
S7.labels_x([('FF8 YARD TILE', 38.30, 0.32),
             ('FF9 MARBLE 10 cm (RISER)', r - 0.01, 0.40),
             ('FF9 MARBLE 25 cm (TREAD)', 37.85, 0.42),
             ('MARBLE 30x60 LANDING (AS PLAN)', 37.30, 0.42),
             ('CONCRETE STEP', 37.00, 0.10)], 38.51, 0.24)
SECS = {'S5': S5, 'S6': S6, 'S7': S7}

# ======================= plan (model) =======================
for e in list(msp.query('*[layer=="A-TILE-JOINT"]')): msp.delete_entity(e)
for h in ('409C', '40A8', '40A7'): db[h].translate(-0.30, 0, 0)                     # +0.15 F.Y.L mark 30 cm left, clear of cut 5          # movement joints: removed
for h in ('78DA', '78DB', '78DC', '78DD'): msp.delete_entity(db[h])                  # callout 4 (movement joint)
db['78DF'].dxf.text = '4'                                                            # callout joint at wall -> detail 4
cutref = db['77B0']; tref = db['77B3']
LA = {'layer': cutref.dxf.layer, 'linetype': cutref.dxf.linetype, 'color': cutref.dxf.color}
if cutref.dxf.hasattr('ltscale'): LA['ltscale'] = cutref.dxf.ltscale
TA = {'layer': tref.dxf.layer, 'height': tref.dxf.height, 'style': tref.dxf.style, 'color': tref.dxf.color}
for h in ('7B0B', '7B0C', '7B0D', '7B0E', '7B0F'): msp.delete_entity(db[h])         # old cut 1 at y 27.90 (side door)
T = 0.47
def cut_y(n, y, x1, x2, dx1=-0.12, dy=0.06):          # cut along x, looking +y (as cuts 1, 2)
    msp.add_lwpolyline([(x1, y + T), (x1, y), (x2, y), (x2, y + T)], dxfattribs=LA)
    msp.add_lwpolyline([(x1, y + T), (x1 + 0.24, y)], dxfattribs=LA)
    msp.add_lwpolyline([(x2, y + T), (x2 - 0.24, y)], dxfattribs=LA)
    for x, dx in ((x1, dx1), (x2, -0.12)):
        e = msp.add_text(n, dxfattribs=TA); e.dxf.insert = (x + dx, y + T + dy)
def cut_x(n, x, y1, y2, T=0.45):                              # cut along y, looking -x (as cut 3); y1 > y2
    msp.add_lwpolyline([(x - T, y1), (x, y1), (x, y2), (x - T, y2)], dxfattribs=LA)
    msp.add_lwpolyline([(x - T, y1), (x, y1 - 0.24)], dxfattribs=LA)
    msp.add_lwpolyline([(x - T, y2), (x, y2 + 0.24)], dxfattribs=LA)
    for y in (y1 - 0.21, y2 - 0.21):
        e = msp.add_text(n, dxfattribs=TA); e.dxf.insert = (x - T - 0.27, y)  # as cut 3
CUT1_Y = float(sys.argv[4]) if len(sys.argv) > 4 else 32.30
cut_y('1', CUT1_Y, -20.75, -17.70)                    # passage wall to wall (section 1-1 unchanged)
Te = 0.30
def cut_ends_y(n, y, x1, x2):                         # cut along x, looking +y, numbers at the ends
    msp.add_lwpolyline([(x1, y + Te), (x1, y), (x2, y), (x2, y + Te)], dxfattribs=LA)
    msp.add_lwpolyline([(x1, y + Te), (x1 + 0.16, y)], dxfattribs=LA)
    msp.add_lwpolyline([(x2, y + Te), (x2 - 0.16, y)], dxfattribs=LA)
    for x, al in ((x1 - 0.06, AL.MIDDLE_RIGHT), (x2 + 0.06, AL.MIDDLE_LEFT)):
        e = msp.add_text(n, dxfattribs=TA); e.set_placement((x, y), align=al)
def cut_ends_x(n, x, y1, y2, Te=0.30, top_right=False):                         # cut along y, looking -x, numbers at the ends; y1 > y2
    msp.add_lwpolyline([(x - Te, y1), (x, y1), (x, y2), (x - Te, y2)], dxfattribs=LA)
    msp.add_lwpolyline([(x - Te, y1), (x, y1 - 0.16)], dxfattribs=LA)
    msp.add_lwpolyline([(x - Te, y2), (x, y2 + 0.16)], dxfattribs=LA)
    for y, al, xx in ((y1 + 0.06, AL.BOTTOM_LEFT if top_right else AL.BOTTOM_CENTER, x + 0.03 if top_right else x - 0.02),
                      (y2 - 0.06, AL.TOP_CENTER, x - 0.02)):
        e = msp.add_text(n, dxfattribs=TA); e.set_placement((xx, y), align=al)
cut_ends_y('6', 27.75, -20.70, -19.60)                # ST-3 side door  (section 6-6 ends)
cut_ends_x('5', -19.58, 20.74, 19.70, Te=0.12, top_right=True)                 # ST-2            (section 5-5 ends)
cut_x('7', -25.06, 38.45, 36.30)                # ST-4            (section 7-7 ends, wall 0.15)

# ======================= EX-01 legend + notes =======================
for h in ('32A', '32B', '32C'): db[h].destroy() if False else d.layouts.get('EX-01 PLAN').delete_entity(db[h])
for h in ('32D', '32E', '32F', '331', '332', '333'): db[h].translate(0, 10.0, 0)
db['32F'].dxf.text = 'against all walls, see detail 4'
db['3EE'].text = ('{\\LNOTES:}\\P1. PARKING FF3 INTERLOCK AS TENDER.\\P2. NO CUT < HALF TILE.'
                  '\\P3. LAYERS: SHEET EX-02. STEPS: SHEETS EX-02, EX-03.')

# ======================= EX-02 : detail 4 (movement joint) out, joint at wall becomes 4 =======================
ex2 = d.layouts.get('EX-02 DETAILS')
vp4 = db['414']; cx, cy, _ = vp4.dxf.view_center_point; vh = vp4.dxf.view_height; vw = vh * vp4.dxf.width / vp4.dxf.height
for e in list(msp):
    try: b = bbox.extents([e], fast=True)
    except Exception: continue
    if b.has_data and cx - vw / 2 - 0.05 < b.center.x < cx + vw / 2 + 0.05 and cy - vh / 2 - 0.05 < b.center.y < cy + vh / 2 + 0.05:
        msp.delete_entity(e)
for h in ('414', '415', '416', '417', '418', '419'): ex2.delete_entity(db[h])
dx = 203.0 - 304.0                                     # move 'joint at wall' into the free middle place
for h in ('41A', '41B', '41C', '41D', '41E', '41F'):
    e = db[h]
    if e.dxftype() == 'VIEWPORT': c0_ = e.dxf.center; e.dxf.center = (c0_[0] + dx, c0_[1], 0)
    else: e.translate(dx, 0, 0)
db['41C'].dxf.text = '4'
db['411'].dxf.text = 'SECTION 3-3  -  STEP ST-1  (FRONT ENTRANCE)'

# ======================= EX-03 : step sections =======================
lay = d.layouts.new('EX-03 STEPS')
src_l = ex2.dxf_layout.dxf
lay.page_setup(size=(420, 297), margins=(0, 0, 0, 0), units='mm', offset=(0, 0), rotation=0, scale=1)
for k in ('plot_configuration_file', 'paper_size', 'plot_layout_flags', 'plot_type', 'standard_scale_type',
          'current_style_sheet', 'shade_plot_mode', 'shade_plot_resolution_level'):
    if src_l.hasattr(k): lay.dxf_layout.dxf.set(k, src_l.get(k))
skip = {'401', '402', '403', '404', '405', '406', '407', '408', '409', '40A', '40B', '40C', '40D', '40E', '40F', '410',
        '411', '412', '413', '41A', '41B', '41C', '41D', '41E', '41F', '420'}
for e in ex2:
    if e.dxftype() in ('VIEWPORT', 'OLE2FRAME') or e.dxf.handle in skip: continue
    c = e.copy(); lay.add_entity(c)
    if c.dxftype() == 'MTEXT' and 'EXTERNAL TILES - DETAILS' in c.text: c.text = c.text.replace('EXTERNAL TILES - DETAILS', 'EXTERNAL TILES - STEPS')
def ptext(txt, x, y, h, src_h):
    c = db[src_h].copy(); lay.add_entity(c); c.dxf.text = txt; c.dxf.insert = (x, y)
    if c.dxf.hasattr('align_point'): c.dxf.align_point = (x, y)
    return c
c = db['401'].copy(); lay.add_entity(c); c.dxf.text = 'EXTERNAL TILES  -  STEP SECTIONS'
vref = db['40E']
def viewport(S, cxp, cyp, wp, hp, num, title, sub, scale):
    b = bbox.extents(S.ents, fast=True)
    v = lay.add_viewport(center=(cxp, cyp), size=(wp, hp),
                         view_center_point=((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2),
                         view_height=hp / 100.0)
    v.dxf.layer = vref.dxf.layer
    x0, y0 = cxp - wp / 2, cyp - hp / 2
    cc = db['40F'].copy(); lay.add_entity(cc); cc.dxf.center = (x0 + 4.0, y0 - 8.0)
    n = db['410'].copy(); lay.add_entity(n); n.dxf.text = num
    dxn = (x0 + 4.0) - db['40F'].dxf.center[0]; dyn = (y0 - 8.0) - db['40F'].dxf.center[1]
    for h, txt in (('410', num), ('411', title), ('412', sub), ('413', scale)):
        if h == '410': e = n
        else: e = db[h].copy(); lay.add_entity(e); e.dxf.text = txt
        e.dxf.insert = (db[h].dxf.insert[0] + dxn, db[h].dxf.insert[1] + dyn)
        if db[h].dxf.hasattr('align_point'): e.dxf.align_point = (db[h].dxf.align_point[0] + dxn, db[h].dxf.align_point[1] + dyn)
    return v
viewport(S5, 97.0, 214.0, 166.0, 96.0, '5', 'SECTION 5-5  -  STEP ST-2  (FRONT YARD > SIDE PASSAGE)',
         'Riser 10 cm, tread 30 cm.  Build-up under tiles as section 1-1', 'SCALE 1:10')
viewport(S6, 269.0, 214.0, 166.0, 96.0, '6', 'SECTION 6-6  -  STEP ST-3  (SIDE DOOR)',
         'Riser 17 cm, tread 27 cm (as plan)', 'SCALE 1:10')
viewport(S7, 184.0, 94.0, 340.0, 100.0, '7', 'SECTION 7-7  -  STEP ST-4  (BACK DOOR)',
         'Riser 10 cm, tread 25 cm, landing as plan', 'SCALE 1:10')
d.saveas(out)
res = {}
for n, S in SECS.items():
    b = bbox.extents(S.ents, fast=True); res[n] = [round(b.extmin.x, 3), round(b.extmin.y, 3), round(b.extmax.x, 3), round(b.extmax.y, 3)]
print(json.dumps(res)); print('EX03_BLOCK', lay.block_record_handle if hasattr(lay, 'block_record_handle') else lay.layout_key)
