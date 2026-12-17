"""Staircase Type B - RAILING shop drawing R00 (separate submittal)."""
import os
_here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(_here, 'rl_common.py')).read())
exec(open(os.path.join(_here, 'rl_remove.py')).read())

DS_D20 = dimstyle('R01-DIM-D20', 0.022, 0.012, 2.0)
for name, col, lw in [('A-RAIL-GLAS', 4, 35), ('A-RAIL-POST', 6, 35), ('A-RAIL-HNDR', 1, 35), ('A-RAIL-BYND', 8, 13),
                      ('A-RAIL-WALL', 30, 35), ('A-ANNO-RAIL', 3, 18)]:
    if name not in d.layers:
        d.layers.add(name, color=col, lineweight=lw)

RH, GT, GB, GBL = 0.95, 0.85, 0.03, 0.05      # rail top / glass top / glass bottom (flight) / glass bottom (landing)
RD = 0.0508                                    # handrail & post dia
OFF = 0.075                                    # post / glass axis from well edge
GL = 0.01352                                   # 6+6 laminated
TH = 0.075; PH = 0.07
sp_layer = 'A-ANNO-RAIL'

# ======================================================= PLANS
def plan_run(tag_txt, p0, p1, nb, center, dashed=False, lay='A-RAIL-GLAS'):
    p0, p1 = Vec2(p0), Vec2(p1)
    if dashed:
        PL(m, [p0, p1], 'A-RAIL-BYND', ltype='DASHED' if 'DASHED' in d.linetypes else None)
    else:
        e = PL(m, [p0, p1], lay); e.dxf.const_width = GL
        for k in range(nb + 1):
            c = p0 + (p1 - p0) * (k / nb)
            m.add_circle(c, RD / 2, dxfattribs={'layer': 'A-RAIL-POST'})
            m.add_circle(c, 0.038, dxfattribs={'layer': 'A-RAIL-POST'})
            h = m.add_hatch(dxfattribs={'layer': 'A-RAIL-POST'}); h.set_solid_fill(); h.paths.add_edge_path().add_arc(c, RD / 2, 0, 360)
    mid = (p0 + p1) / 2
    v = (Vec2(center) - mid).normalize()
    at = mid + v * 0.17
    tag(m, tag_txt, at, PH, 'A-ANNO-RAIL')

GFC, FFC = (-121.58, -112.97), (-114.83, -112.97)
gy_b, gy_t, gx_w, gx_e = -113.565 - OFF, -112.37 + OFF, -122.30 - OFF, -120.86 + OFF
plan_run('R1', (-120.145, gy_b), (gx_w, gy_b), 3, GFC)
plan_run('R2', (gx_w, gy_b), (gx_w, gy_t), 2, GFC)
plan_run('R3', (gx_w, gy_t), (gx_e, gy_t), 2, GFC)
T(m, 'R4 AT F.F (ABOVE)', (gx_e + 0.06, -112.80), PH * 0.8, 'A-ANNO-RAIL', rot=90)
fy_b, fy_t, fx_w, fx_e = -113.567 - OFF, -112.373 + OFF, -115.548 - OFF, -114.108 + OFF
plan_run('R4', (fx_e, fy_t), (fx_e, fy_b), 2, FFC)
plan_run('R5', (fx_e, fy_b), (fx_w, fy_b), 2, FFC)
plan_run('R6', (fx_w, fy_b), (fx_w, fy_t), 2, FFC)
plan_run('R7', (fx_w, fy_t), (fx_e, fy_t), 2, FFC)
T(m, 'R8 AT ROOF +7.25 (ABOVE R4)', (fx_e + 0.10, -112.97), PH * 0.8, 'A-ANNO-RAIL', TA.MIDDLE_CENTER, rot=90)
# wall handrails (as original SD, FF - RF flights)
for tg, y, x0, x1, ty in [('WH1', -114.715 + 0.0634, -116.698, -114.598, -114.50), ('WH2', -111.22 - 0.0634, -116.698, -114.298, -111.44)]:
    e = PL(m, [(x0, y), (x1, y)], 'A-RAIL-WALL'); e.dxf.const_width = 0.012
    n = int(math.ceil((x1 - x0) / 1.0))
    for k in range(n + 1):
        x = x0 + 0.15 + (x1 - x0 - 0.30) * k / n
        m.add_line((x, y), (x, y + (0.06 if y < -113 else -0.06)), dxfattribs={'layer': 'A-RAIL-WALL'})
    tag(m, tg, ((x0 + x1) / 2 + 0.25, ty), PH, 'A-ANNO-RAIL')

# ======================================================= SECTION
K = 0.017   # arc centre -> nosing surface
def mk(xs, ls, slope_sign):
    pass
nos1 = lambda x: 0.603 + K + (-117.1849 - x) * 0.5862
nos2 = lambda x: min(2.983 + K + (x + 119.5385) * 0.5931, 3.85)
nos3 = lambda x: max(4.003 + K + (-118.1224 - x) * 0.5862, 3.85)
nos4 = lambda x: min(6.213 + K + (x + 119.616) * 0.5920, 7.25)
T1 = [-117.1849 - 0.145 - 0.29 * i for i in range(9)]
T2 = [-119.5385 + 0.145 + 0.29 * i for i in range(6)]
T3 = [-118.1224 - 0.145 - 0.29 * i for i in range(6)]
T4 = [-119.616 + 0.145 + 0.29 * i for i in range(6)]

def sec_run(name, xa, xb, nb, nos, treads, base_a, base_b, near=True, floor=None, tagdx=0.0):
    lay_g = 'A-RAIL-GLAS' if near else 'A-RAIL-BYND'
    lay_p = 'A-RAIL-POST' if near else 'A-RAIL-BYND'
    lay_h = 'A-RAIL-HNDR' if near else 'A-RAIL-BYND'
    xs = [xa + (xb - xa) * k / nb for k in range(nb + 1)]
    for k in range(1, nb):
        xs[k] = min(treads, key=lambda t: abs(t - xs[k]))
    posts = []
    for k, x in enumerate(xs):
        base = base_a if k == 0 else base_b if k == nb else nos(x) - 0.085
        top = nos(x) + RH - RD
        PL(m, [(x - RD / 2, Y(base)), (x + RD / 2, Y(base)), (x + RD / 2, Y(top)), (x - RD / 2, Y(top))], lay_p, True)
        posts.append(x)
    # handrail (band) following nosing line + RH
    n = 24
    top = [(xa + (xb - xa) * i / n, Y(nos(xa + (xb - xa) * i / n) + RH)) for i in range(n + 1)]
    bot = [(p[0], p[1] - RD) for p in top]
    PL(m, top, lay_h); PL(m, bot, lay_h)
    m.add_line(top[0], bot[0], dxfattribs={'layer': lay_h}); m.add_line(top[-1], bot[-1], dxfattribs={'layer': lay_h})
    # glass panels between posts
    s = 1 if xb > xa else -1
    for a, b in zip(posts, posts[1:]):
        g0, g1 = a + s * (RD / 2 + 0.01), b - s * (RD / 2 + 0.01)
        lo0, lo1 = nos(g0) + GB, nos(g1) + GB
        if floor is not None:
            lo0, lo1 = max(lo0, floor + 0.05), max(lo1, floor + 0.05)
        pts = [(g0, Y(lo0)), (g1, Y(lo1)), (g1, Y(nos(g1) + GT)), (g0, Y(nos(g0) + GT))]
        PL(m, pts, lay_g, True)
        for gx in (g0, g1):            # clamps
            for lv in (nos(gx) + GT - 0.12, max(nos(gx) + GB, floor + 0.05 if floor else -9) + 0.12):
                cx = gx - s * 0.012 if gx == g0 else gx + s * 0.012
                PL(m, [(cx - 0.02, Y(lv - 0.015)), (cx + 0.02, Y(lv - 0.015)), (cx + 0.02, Y(lv + 0.015)), (cx - 0.02, Y(lv + 0.015))], lay_p, True)
    # tag in middle bay
    mi = nb // 2
    xm = (posts[mi] + posts[mi + 1]) / 2 if nb > 1 else (posts[0] + posts[1]) / 2
    tag(m, name, (xm + tagdx, Y(nos(xm) + 0.45)), TH, 'A-ANNO-RAIL')
    return posts

def edge_run(name, x, lo, hi, base, tagpos):
    PL(m, [(x - GL / 2, Y(lo + GBL)), (x + GL / 2, Y(lo + GBL)), (x + GL / 2, Y(hi + GT)), (x - GL / 2, Y(hi + GT))], 'A-RAIL-GLAS', True)
    PL(m, [(x - RD / 2, Y(base)), (x + RD / 2, Y(base)), (x + RD / 2, Y(hi + RH - RD)), (x - RD / 2, Y(hi + RH - RD))], 'A-RAIL-POST', True)
    m.add_circle((x, Y(hi + RH - RD / 2)), RD / 2, dxfattribs={'layer': 'A-RAIL-HNDR'})
    tag(m, name, tagpos, TH, 'A-ANNO-RAIL')
    leader(m, [(x, Y((lo + hi) / 2 + 0.45)), (tagpos[0] - 0.10 if tagpos[0] > x else tagpos[0] + 0.10, tagpos[1])], 'A-ANNO-RAIL', 0.05)

XC1, XFF, XC2, XRF = -119.535, -118.00, -119.59, -117.75
p1 = sec_run('R1', -117.33, XC1, 3, nos1, T1, 0.62, 1.98, True, floor=0.45)
p3 = sec_run('R3', XC1, XFF, 2, nos2, T2, 2.83, 3.85, False, tagdx=-0.30)
p5 = sec_run('R5', XFF, XC2, 2, nos3, T3, 3.85, 4.87, True)
p7 = sec_run('R7', XC2, XRF, 2, nos4, T4, 6.06, 7.25, False)
edge_run('R2', XC1 - 0.045, 1.98, nos2(XC1), 1.98, (-120.05, Y(2.55)))
edge_run('R4', XFF + 0.045, 3.85, 3.85, 3.85, (-117.55, Y(4.45)))
edge_run('R6', XC2 - 0.045, nos3(XC2), nos4(XC2), 4.87, (-120.10, Y(5.55)))
edge_run('R8', XRF, 7.25, 7.25, 7.25, (-117.35, Y(8.05)))
# height dims
for x, nos in [(p1[1], nos1), (p5[1], nos3)]:
    vdim(m, x + 0.06, Y(nos(x)), Y(nos(x) + RH), DS_SEC, 0.0)
vdim(m, XFF + 0.20, Y(3.85), Y(3.85 + RH), DS_SEC, 0.0)
vdim(m, XRF + 0.20, Y(7.25), Y(7.25 + RH), DS_SEC, 0.0)
for lab, p in [('SEE DET. 2', (-117.33, Y(0.62 + 0.10))), ]:
    pass

# ======================================================= TITLE BLOCK & NOTES
def set_mtext(h, s):
    e = d.entitydb.get(h); e.text = s
set_mtext('3EDF', 'R - SH - JA - ARCH - 006- R00')
set_mtext('3F1D', 'SHOP  DRAWING')
set_mtext('5342', '17- DEC , 2026')
for h in ['3EEC', '3EED', '3EEE', '3EEF', '3EF0', '3EF1', '3EF2', '3EF3', '3EF4', '3EF5', '3EF6', '3EF7', '3EF8', '3EF9'] + \
         ['%X' % i for i in range(0x3EFA, 0x3F1B)]:
    e = d.entitydb.get(h)
    if e is not None and e.is_alive:
        m.delete_entity(e)
NOTES = [
    "GENERAL NOTES (RAILING):",
    "1. ALL DIMENSIONS ARE IN METERS AND LEVELS ARE FINISHED LEVELS IN METERS, U.O.N.",
    "2. THIS SUBMITTAL COVERS STAIRCASE RAILING ONLY (GLASS GUARD, POSTS, HANDRAILS). MARBLE FINISHES: REFER TO R-SH-JA-ARCH-005-R01.",
    "3. RAILING TYPE AS PER TENDER: GLASS HANDRAIL. SYSTEM: SS316 POSTS, 6+6mm TEMPERED LAMINATED GLASS WITH SS CLAMPS, SS316 ROUND TOP HANDRAIL.",
    "4. TOP OF HANDRAIL 0.95 ABOVE NOSING LINE ON FLIGHTS AND ABOVE F.F.L AT LANDINGS (SBC 1101: HANDRAIL 0.864-0.965, GUARD MIN. 0.914).",
    "5. NO OPENING TO ALLOW PASSAGE OF A 0.10 m SPHERE; GLASS BOTTOM 0.03 ABOVE NOSING LINE (STAIR TRIANGLE < 0.15 m).",
    "6. GUARDS & HANDRAILS TO RESIST LOADS AS PER SBC 301. SUPPLIER STRUCTURAL CALCULATIONS FOR POSTS, ANCHORAGE AND GLASS TO BE SUBMITTED.",
    "7. GLASS: HEAT-SOAKED TEMPERED, LAMINATED WITH 1.52mm PVB, POLISHED EDGES. PANELS TO BE MEASURED ON SITE AFTER MARBLE INSTALLATION.",
    "8. POSTS CORE-DRILLED INTO RC (MARBLE CUT-OUT BY CORE DRILL), EPOXY GROUTED, SS COVER ROSE OVER MARBLE.",
    "9. SUPPLIER CATALOGUE, SAMPLES (POST, CLAMP, GLASS) AND SASO/TEST CERTIFICATES TO BE SUBMITTED FOR APPROVAL.",
    "10. REV.00 - 17 DEC 2026: FIRST SUBMISSION - SEPARATED FROM SUBMITTAL R-482-JA-SD-ARC-0055 AS PER CONSULTANT COMMENT No.1.",
]
MT(m, "\\P".join(NOTES), (139.56, 79.90), 0.105, 4.05, 'A-ANNO-NOTE')

# ======================================================= SHEET 1 TABLES (model 1000,1000 ; vp scale 0.1)
OL = Vec2(1000, 1000)
def P(x, y): return (OL.x + x, OL.y + y)
TT = 0.22; rh = 0.52
def table(title_s, ytop, cols, rows, head=True):
    T(m, title_s, P(cols[0], ytop + 0.35), 0.32, 'A-ANNO-TABL', TA.MIDDLE_LEFT, 'R01-TXTB')
    n = len(rows)
    for i in range(n + 1):
        m.add_line(P(cols[0], ytop - i * rh), P(cols[-1], ytop - i * rh), dxfattribs={'layer': 'A-ANNO-TABL'})
    for x in cols:
        m.add_line(P(x, ytop), P(x, ytop - n * rh), dxfattribs={'layer': 'A-ANNO-TABL'})
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            T(m, c, P(cols[j] + 0.12, ytop - (i + 0.5) * rh), TT, 'A-ANNO-TABL', TA.MIDDLE_LEFT,
              'R01-TXTB' if (i == 0 and head) or j == 0 else 'R01-TXT')
    return ytop - n * rh

yb = table('RAILING SPECIFICATION  (TENDER: "GLASS HANDRAIL")', 12.0, [0.3, 1.3, 5.2, 16.6, 21.2, 25.0], [
    ['TAG', 'ITEM', 'SPECIFICATION', 'SIZE', 'REMARKS'],
    ['G', 'GLASS INFILL', 'HEAT-SOAKED TEMPERED LAMINATED CLEAR GLASS, POLISHED EDGES', '6+6mm + 1.52 PVB', 'SITE MEASURED'],
    ['P', 'POSTS', 'SS316 ROUND TUBE, SATIN, CORE-DRILLED & EPOXY GROUTED IN RC', 'D50.8 x 2.0mm', 'MAX 0.90 c/c'],
    ['H', 'TOP HANDRAIL', 'SS316 ROUND TUBE, CONTINUOUS, WELDED BENDS AT CORNERS', 'D50.8 x 1.5mm', 'TOP 0.95'],
    ['C', 'GLASS CLAMPS', 'SS316 D-CLAMPS WITH EPDM GASKETS', '2 PER GLASS EDGE', ''],
    ['R', 'COVER ROSE', 'SS316 ROSE OVER MARBLE CUT-OUT', 'D76mm', ''],
    ['WH', 'WALL HANDRAIL', 'SS316 ROUND TUBE ON SS WALL BRACKETS @ MAX 1.00', 'D50.8 x 1.5mm', '38mm CLEAR TO WALL'],
])
yb = table('RAILING RUNS  (SEE PLANS & SECTION E-E)', yb - 0.75, [0.3, 1.3, 9.6, 14.8, 19.0, 25.0], [
    ['RUN', 'LOCATION', 'LEVELS', 'PLAN LENGTH', 'PANELS / POSTS'],
    ['R1', 'G.F FLIGHT 1-9 - WELL SIDE', '+0.45 TO +1.98', f'{abs(gx_w + 120.145):.2f}', '3 / 4'],
    ['R2', 'FLIGHT 10-13 - WELL SIDE', '+1.98 TO +2.83', f'{abs(gy_t - gy_b):.2f}', '2 / 3'],
    ['R3', 'FLIGHT 14-20 - WELL SIDE', '+2.83 TO +3.85', f'{abs(gx_e - gx_w):.2f}', '2 / 3'],
    ['R4', 'F.F LANDING - WELL EDGE (GUARD)', '+3.85', f'{abs(fy_t - fy_b):.2f}', '2 / 3'],
    ['R5', 'FLIGHT 21-27 - WELL SIDE', '+3.85 TO +5.21', f'{abs(fx_w - fx_e):.2f}', '2 / 3'],
    ['R6', 'FLIGHT 28-33 - WELL SIDE', '+5.21 TO +6.06', f'{abs(fy_t - fy_b):.2f}', '2 / 3'],
    ['R7', 'FLIGHT 34-40 - WELL SIDE', '+6.06 TO +7.25', f'{abs(fx_w - fx_e):.2f}', '2 / 3'],
    ['R8', 'ROOF LANDING - WELL EDGE (GUARD)', '+7.25', f'{abs(fy_t - fy_b):.2f}', '2 / 3'],
    ['WH1/2', 'WALL HANDRAILS - FLIGHTS 21-40', '+3.85 TO +7.25', '2.10 / 2.40', 'AS ORIGINAL SD'],
])
print('rail tables bottom', yb)
L1 = d.layouts.get('con dim stairse')
for e in list(L1):
    if e.dxftype() == 'VIEWPORT' and e.dxf.handle in ('39209', '39213'):
        L1.delete_entity(e)
    if e.dxftype() == 'MTEXT' and 'STAIRCASE' in e.text:
        short = e.dxf.insert.x > 7.4
        e.text = e.text.replace('STAIRCASE DETAILS - GROUND FLOOR TO ROOF',
                                'STAIRCASE RAILING - GF TO ROOF' if short else 'STAIRCASE RAILING DETAILS - GROUND FLOOR TO ROOF')
VPX0, VPX1, VPY0, VPY1 = 2.41, 4.92, 2.66, 3.94
vw, vh = VPX1 - VPX0, VPY1 - VPY0
vp = L1.add_viewport(center=((VPX0 + VPX1) / 2, (VPY0 + VPY1) / 2), size=(vw, vh),
                     view_center_point=P(0.3 + vw / 0.1 / 2 - 0.05, 12.75 - vh / 0.1 / 2), view_height=vh / 0.1)
vp.dxf.status = 7

# ======================================================= SH-02 DETAILS (model area, vp 1:10 -> 3.655 x 1.814)
O2 = Vec2(1000, 1030)
DT = 0.018
CONC = ('AR-CONC', 0.02); MORT = ('ANSI31', 0.03); MRBL = ('ANSI33', 0.02); PLST = ('AR-SAND', 0.01); GRT = ('AR-SAND', 0.006)
HID = 'HIDDEN' if 'HIDDEN' in d.linetypes else None
def fill(pts, pat, lay='A-DETL-MED'):
    PL(m, pts, lay, True); hatch_poly(m, pts, 'A-DETL-HATC', *pat)
def rect(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
def note(s, tip, at, align=TA.MIDDLE_LEFT, h=DT):
    T(m, s, at, h, 'A-ANNO-NOTE', align)
    ex = at[0] - 0.008 if align == TA.MIDDLE_LEFT else at[0] + 0.008
    leader(m, [tip, (ex, at[1])], 'A-ANNO-NOTE', 0.012, dot=True)
def title(num, s, scale, at):
    bubble(m, num, 'RL-02', at, 0.05, 'A-ANNO-DETL')
    T(m, s, (at[0] + 0.075, at[1] + 0.012), 0.028, 'A-ANNO-DETL', TA.MIDDLE_LEFT, 'R01-TXTB')
    T(m, scale, (at[0] + 0.075, at[1] - 0.025), 0.020, 'A-ANNO-DETL', TA.MIDDLE_LEFT)
def frame(o, k=1.0):
    X = lambda x: o[0] + x * k
    Yl = lambda y: o[1] + y * k
    return X, Yl, (lambda x, y: (X(x), Yl(y))), (lambda a, b, c, e: rect(X(a), Yl(b), X(c), Yl(e)))
def circ(c, r, lay):
    m.add_circle(c, r, dxfattribs={'layer': lay})

# ---- D1 typical elevation along flight (x0.5 -> 1:20)
X, Yl, P_, R_ = frame((O2.x + 0.17, O2.y + 0.92), 0.5)
prof = [P_(-0.25, 0), P_(0, 0), P_(0, 0.17), P_(0.29, 0.17), P_(0.29, 0.34), P_(0.58, 0.34), P_(0.58, 0.51), P_(0.87, 0.51), P_(0.87, 0.68), P_(1.05, 0.68)]
PL(m, prof, 'A-DETL-HEVY')
nl = lambda x: 0.17 + x * 0.17 / 0.29
PL(m, [P_(-0.05, nl(-0.05)), P_(1.0, nl(1.0))], 'A-DETL-THIN', ltype=HID)
posts = [(0.145, 0.17), (0.725, 0.51)]
for x, b in posts:
    fill(R_(x - RD / 2, b, x + RD / 2, nl(x) + RH - RD), ('ANSI31', 0.035), 'A-DETL-MED')
    PL(m, R_(x - 0.038, b, x + 0.038, b + 0.015), 'A-DETL-MED', True)
hx0, hx1 = -0.05, 1.0
PL(m, [P_(hx0, nl(hx0) + RH), P_(hx1, nl(hx1) + RH), P_(hx1, nl(hx1) + RH - RD), P_(hx0, nl(hx0) + RH - RD)], 'A-DETL-MED', True)
g0, g1 = 0.145 + RD / 2 + 0.01, 0.725 - RD / 2 - 0.01
PL(m, [P_(g0, nl(g0) + GB), P_(g1, nl(g1) + GB), P_(g1, nl(g1) + GT), P_(g0, nl(g0) + GT)], 'A-DETL-MED', True)
for gx, sx in ((g0, 1), (g1, -1)):
    for lv in (nl(gx) + GT - 0.12, nl(gx) + GB + 0.12):
        PL(m, R_(gx - sx * 0.035, lv - 0.015, gx + sx * 0.03, lv + 0.015), 'A-DETL-MED', True)
for k in range(3):
    xx = g0 + 0.1 + k * 0.12
    m.add_line(P_(xx, nl(xx) + 0.40), P_(xx + 0.08, nl(xx + 0.08) + 0.55), dxfattribs={'layer': 'A-DETL-THIN'})
vdim(m, X(0.725 + 0.10), Yl(nl(0.725)), Yl(nl(0.725) + RH), DS_D20, 0.0)
vdim(m, X(0.725 - 0.18), Yl(nl(0.545) + GT), Yl(nl(0.545) + RH - RD), DS_D20, 0.0)
hdim(m, Yl(0.0) - 0.04, X(0.145), X(0.725), DS_D20, 0.0, text='<> (MAX. 0.90)')
for i, (s, tip) in enumerate([('SS316 TOP HANDRAIL D50.8 (H)', P_(0.40, nl(0.40) + RH - 0.02)),
                              ('GLASS TOP 0.05 BELOW HANDRAIL', P_(0.60, nl(0.60) + GT)),
                              ('6+6 TEMPERED LAMINATED GLASS (G)', P_(0.50, nl(0.50) + 0.50)),
                              ('SS D-CLAMPS, 2 PER EDGE (C)', P_(g1 - 0.01, nl(g1) + GT - 0.12)),
                              ('SS316 POST D50.8 (P)', P_(0.725, nl(0.725) + 0.20)),
                              ('GLASS BOTTOM 0.03 ABOVE NOSING LINE', P_(0.30, nl(0.30) + GB)),
                              ('SS COVER ROSE D76 (R) ON MARBLE TREAD', P_(0.725 + 0.03, 0.52))]):
    note(s, tip, (O2.x + 0.74, O2.y + 1.72 - i * 0.065))
T(m, 'NOSING LINE', P_(0.30, nl(0.30) - 0.09), DT * 0.85, 'A-ANNO-NOTE', TA.MIDDLE_LEFT)
title('1', 'TYPICAL RAILING ELEVATION', 'SCALE 1:20', (O2.x + 0.75, O2.y + 1.02))

# ---- D2 post base fixing (x2 -> 1:5) : section across stair
X, Yl, P_, R_ = frame((O2.x + 1.80, O2.y + 1.40), 1.0)
fill([P_(-0.30, -0.032), P_(0.0, -0.032), P_(0.0, -0.25), P_(-0.30, -0.25)], CONC, 'A-DETL-HEVY')
fill(R_(-0.30, -0.03, 0.0, 0.0), MRBL)
cx = -OFF
fill(R_(cx - 0.0325, -0.16, cx + 0.0325, -0.032), GRT, 'A-DETL-THIN')
fill(R_(cx - RD / 2, -0.15, cx + RD / 2, 0.16), ('ANSI31', 0.035), 'A-DETL-MED')
PL(m, R_(cx - 0.038, 0.0, cx + 0.038, 0.015), 'A-DETL-MED', True)
PL(m, [P_(cx - 0.007, 0.03), P_(cx + 0.007, 0.03), P_(cx + 0.007, 0.16), P_(cx - 0.007, 0.16)], 'A-DETL-THIN', True, ltype=HID)
hdim(m, Yl(0.0) + 0.0, X(cx), X(0.0), DS_D10, 0.10)
vdim(m, X(cx + 0.0325), Yl(-0.16), Yl(-0.032), DS_D10, 0.09)
for i, (s, tip) in enumerate([('SS316 POST D50.8 x 2.0 (P)', P_(cx, 0.12)),
                              ('GLASS BEYOND - BOTTOM 0.03 ABOVE NOSING', P_(cx + 0.007, 0.06)),
                              ('SS COVER ROSE D76 x 15 (R)', P_(cx + 0.03, 0.008)),
                              ('BLACK MARBLE TREAD 30mm - CORE CUT D65', P_(-0.22, -0.015)),
                              ('CORE HOLE D65 x 130 DEEP - EPOXY GROUT', P_(cx + 0.02, -0.10)),
                              ('RC STAIR (WELL EDGE)', P_(-0.20, -0.20))]):
    note(s, tip, (O2.x + 1.90, O2.y + 1.72 - i * 0.065))
title('2', 'POST BASE FIXING - SECTION', 'SCALE 1:10', (O2.x + 1.50, O2.y + 0.98))

# ---- D3 post top / handrail / clamp - elevation (x2 -> 1:5)
X, Yl, P_, R_ = frame((O2.x + 2.78, O2.y + 1.58), 1.0)
fill(R_(-RD / 2, -0.30, RD / 2, -RD / 2), ('ANSI31', 0.035), 'A-DETL-MED')
PL(m, R_(-0.12, -RD / 2, 0.30, RD / 2), 'A-DETL-HEVY', True)
PL(m, [P_(-0.12, -RD / 2 + 0.0015), P_(0.30, -RD / 2 + 0.0015)], 'A-DETL-THIN')
gx0 = RD / 2 + 0.01
PL(m, R_(gx0, -0.30, 0.30, -RD / 2 - 0.05), 'A-DETL-MED', True)
PL(m, R_(RD / 2, -RD / 2 - 0.05 - 0.12 - 0.02, gx0 + 0.035, -RD / 2 - 0.05 - 0.12 + 0.02), 'A-DETL-MED', True)
PL(m, R_(-0.012, -RD / 2 - 0.004, 0.012, -RD / 2), 'A-DETL-MED', True)
vdim(m, X(0.22), Yl(-RD / 2 - 0.05), Yl(-RD / 2), DS_D10, 0.06)
vdim(m, X(-0.12), Yl(-RD / 2), Yl(RD / 2), DS_D10, -0.05)
hdim(m, Yl(-0.27), X(RD / 2), X(gx0), DS_D10, -0.05)
for i, (s, tip) in enumerate([('SS316 HANDRAIL D50.8 x 1.5 (H)', P_(0.10, 0.0)),
                              ('WELDED SADDLE / POST CAP', P_(0.0, -RD / 2 - 0.002)),
                              ('SS D-CLAMP WITH EPDM GASKET (C)', P_(gx0 + 0.02, -RD / 2 - 0.17)),
                              ('6+6 LAMINATED GLASS (G)', P_(0.20, -0.20)),
                              ('SS316 POST D50.8 (P)', P_(0.0, -0.25))]):
    note(s, tip, (O2.x + 3.12, O2.y + 1.72 - i * 0.065))
title('3', 'POST TOP, HANDRAIL & CLAMP - ELEVATION', 'SCALE 1:10', (O2.x + 2.66, O2.y + 0.98))

# ---- D4 wall handrail bracket (x2 -> 1:5)
X, Yl, P_, R_ = frame((O2.x + 0.28, O2.y + 0.46), 1.0)
fill(R_(-0.15, -0.14, -0.02, 0.10), ('ANSI31', 0.08), 'A-DETL-HEVY')
fill(R_(-0.02, -0.14, 0.0, 0.10), PLST, 'A-DETL-THIN')
PL(m, R_(0.0, -0.10, 0.006, -0.035), 'A-DETL-MED', True)
hc = (0.038 + RD / 2, 0.0)
PL(m, [P_(0.006, -0.0675), P_(hc[0] - 0.005, -0.0675), P_(hc[0] - 0.005, -RD / 2), P_(hc[0] + 0.005, -RD / 2),
       P_(hc[0] + 0.005, -0.0775), P_(0.006, -0.0775)], 'A-DETL-MED', True)
circ(P_(*hc), RD / 2, 'A-DETL-HEVY'); circ(P_(*hc), RD / 2 - 0.0015, 'A-DETL-THIN')
for yy in (-0.085, -0.05):
    m.add_line(P_(-0.06, yy), P_(0.006, yy), dxfattribs={'layer': 'A-DETL-THIN', 'linetype': HID} if HID else {'layer': 'A-DETL-THIN'})
hdim(m, Yl(0.06), X(0.0), X(hc[0] - RD / 2), DS_D10, 0.0)
for i, (s, tip) in enumerate([('SS316 WALL HANDRAIL D50.8 (WH)', P_(hc[0] + 0.02, 0.015)),
                              ('38mm MIN. CLEAR TO WALL', P_(0.02, 0.06)),
                              ('SS WALL BRACKET @ MAX 1.00 c/c', P_(0.04, -0.072)),
                              ('BASE PLATE D65 + 2 SS ANCHORS M8', P_(0.003, -0.09)),
                              ('PLASTER + WHITE PAINT', P_(-0.01, 0.07)),
                              ('TOP 0.95 ABOVE NOSING LINE', P_(hc[0], RD / 2))]):
    note(s, tip, (O2.x + 0.52, O2.y + 0.78 - i * 0.065))
title('4', 'WALL HANDRAIL BRACKET - SECTION', 'SCALE 1:10', (O2.x + 0.08, O2.y + 0.12))

# ---- D5 corner post - plan (x2 -> 1:5)
X, Yl, P_, R_ = frame((O2.x + 1.75, O2.y + 0.38), 1.0)
fill([P_(-0.12, -0.12), P_(OFF, -0.12), P_(OFF, OFF), P_(-0.12, OFF)], ('ANSI33', 0.05), 'A-DETL-THIN')
fill([P_(OFF, -0.12), P_(0.30, -0.12), P_(0.30, OFF - 0.0), P_(OFF, OFF)], ('ANSI33', 0.05), 'A-DETL-THIN')
fill([P_(-0.12, OFF), P_(OFF, OFF), P_(OFF, 0.30), P_(-0.12, 0.30)], ('ANSI33', 0.05), 'A-DETL-THIN')
PL(m, [P_(0.30, OFF), P_(OFF, OFF), P_(OFF, 0.30)], 'A-DETL-HEVY')
circ(P_(0, 0), RD / 2, 'A-DETL-HEVY'); circ(P_(0, 0), 0.038, 'A-DETL-THIN')
PL(m, R_(RD / 2 + 0.01, -GL / 2, 0.30, GL / 2), 'A-DETL-MED', True)
PL(m, R_(-GL / 2, RD / 2 + 0.01, GL / 2, 0.30), 'A-DETL-MED', True)
PL(m, R_(RD / 2, -0.014, RD / 2 + 0.045, 0.014), 'A-DETL-MED', True)
PL(m, R_(-0.014, RD / 2, 0.014, RD / 2 + 0.045), 'A-DETL-MED', True)
T(m, 'WELL', P_(0.19, 0.19), 0.03, 'A-ANNO-NOTE', TA.MIDDLE_CENTER, 'R01-TXTB')
hdim(m, Yl(-0.10), X(0.0), X(OFF), DS_D10, 0.0)
vdim(m, X(-0.10), Yl(0.0), Yl(OFF), DS_D10, 0.0)
hdim(m, Yl(0.05), X(RD / 2), X(RD / 2 + 0.01), DS_D10, 0.03)
for i, (s, tip) in enumerate([('WELL EDGE OF MARBLE TREAD / LANDING', P_(0.20, OFF)),
                              ('6+6 LAMINATED GLASS (G)', P_(0.25, 0.0)),
                              ('SS D-CLAMP (C)', P_(RD / 2 + 0.03, 0.012)),
                              ('SS316 CORNER POST D50.8 (P)', P_(0.0, 0.0)),
                              ('HANDRAIL WELDED 90-DEG BEND OVER POST', P_(-0.02, 0.02))]):
    note(s, tip, (O2.x + 2.15, O2.y + 0.78 - i * 0.065))
title('5', 'CORNER POST AT WELL - PLAN', 'SCALE 1:10', (O2.x + 1.50, O2.y + 0.12))

# ======================================================= SH-02 LAYOUT
L2 = d.layouts.new('RL-02 RAILING DETAILS')
src = L1.dxf_layout.dxf
for k in ['plot_configuration_file', 'paper_size', 'left_margin', 'bottom_margin', 'right_margin', 'top_margin',
          'paper_width', 'paper_height', 'plot_origin_x_offset', 'plot_origin_y_offset', 'plot_window_x1',
          'plot_window_y1', 'plot_window_x2', 'plot_window_y2', 'scale_numerator', 'scale_denominator',
          'plot_layout_flags', 'plot_paper_units', 'plot_rotation', 'plot_type', 'current_style_sheet',
          'standard_scale_type', 'unit_factor', 'paper_image_origin_x', 'paper_image_origin_y', 'limmin', 'limmax',
          'extmin', 'extmax']:
    if src.hasattr(k):
        L2.dxf_layout.dxf.set(k, src.get(k))
L2.reset_main_viewport(center=(5.383937, 3.907526), size=(10.214434, 5.141369))
PL(L2, [(2.390311, 5.228), (8.150594, 5.228), (8.150594, 2.645712), (2.390311, 2.645712)], '0', True)
TBO = Vec2(0, 60)
for e in list(m):
    if e.dxftype() == 'VIEWPORT':
        continue
    try:
        b = _bbox.extents([e], fast=True)
    except Exception:
        continue
    if not b.has_data:
        continue
    ip = e.dxf.insert if e.dxftype() in ('MTEXT', 'TEXT', 'INSERT') else None
    inside = (b.extmin.x > 138.55 and b.extmax.x < 144.65 and b.extmin.y > 53.25 and b.extmax.y < 80.15) or \
             (ip is not None and 138.55 < ip.x < 144.65 and 53.25 < ip.y < 80.15)
    if inside:
        if e.dxf.layer == 'A-ANNO-NOTE' or (e.dxftype() == 'MTEXT' and e.dxf.layer == 'S-ANNO-NOTE'):
            continue
        c = e.copy(); c.translate(TBO.x, TBO.y, 0); m.add_entity(c)
        if c.dxftype() == 'MTEXT' and 'ARCH' in c.text and '006' in c.text:
            c.text = 'R-SH-JA-ARCH-006-R00 (SH 2/2)'
MT(m, "\\P".join(["NOTES:",
                  "1. ALL DIMENSIONS IN METERS U.O.N. (MEMBER SIZES IN mm).",
                  "2. DETAILS ARE TYPICAL FOR ALL RUNS R1-R8. REFER TO SH 1/2 FOR RUN LAYOUT, LEVELS AND HEIGHTS.",
                  "3. FINAL POST SPACING, ANCHORAGE AND GLASS THICKNESS SUBJECT TO SUPPLIER STRUCTURAL CALCULATION (SBC 301).",
                  "4. ALL SS WORKS GRADE 316, SATIN FINISH, WELDS GROUND AND POLISHED.",
                  "5. PROTECT MARBLE DURING CORE DRILLING AND INSTALLATION."]),
   (139.56 + TBO.x, 79.90 + TBO.y), 0.105, 4.05, 'A-ANNO-NOTE')
vp2 = L2.add_viewport(center=(7.861659, 3.936856), size=(0.577869, 2.582289),
                      view_center_point=(141.594473 + TBO.x, 66.687925 + TBO.y), view_height=26.823933)
vp2.dxf.status = 2
pu = 100 / 70.76858791464453
DVX0, DVX1, DVY0, DVY1 = 2.40, 7.565, 2.655, 5.218
dw, dh = DVX1 - DVX0, DVY1 - DVY0
vp3 = L2.add_viewport(center=((DVX0 + DVX1) / 2, (DVY0 + DVY1) / 2), size=(dw, dh),
                      view_center_point=(O2.x + dw / pu / 2, O2.y + dh / pu / 2), view_height=dh / pu)
vp3.dxf.status = 3
for e in L1:
    if e.dxftype() == 'MTEXT':
        c = e.copy(); L2.add_entity(c)
        c.text = c.text.replace('STAIRCASE RAILING DETAILS - GROUND FLOOR TO ROOF', 'STAIRCASE RAILING - TYPICAL DETAILS')
        c.text = c.text.replace('STAIRCASE RAILING - GF TO ROOF', 'STAIR RAILING DETAILS - SH 2')
d.saveas(OUT)
print('saved', OUT)
