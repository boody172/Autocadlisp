"""Fence shop drawing for one JEEDA block, built from the approved Block-1 fence (SH-(D) Total Drawing For Fence).
Each 10 m villa column of Block 1 is copied to its place in the new block and shifted by the walkway-level
difference; levels / villa numbers are re-written; step dims + 2 cm filler board are placed at every level change.
usage: python3 build_block.py <b1strip.dxf> <lev.json> <block_no> <out.dxf>
"""
import sys, re, json, math, os, copy
import ezdxf
from ezdxf import bbox
from ezdxf.math import Vec3, Matrix44
from ezdxf.addons import Importer
from ezdxf.enums import TextEntityAlignment as TA

src, levf, BLK, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
LEV = json.load(open(levf)); F = {int(k): v for k, v in LEV['F'].items()}
X0 = 358357.75                       # left edge of the Block-1 fence strip
YSPLIT = 2796582.57                  # back-to-back line between the two rows of Block 1
Y_ELEV_BOT = (2796540.0, 2796556.9)  # front-row elevations (Block 1 villas 11..1)
Y_ELEV_TOP = (2796608.2, 2796630.0)  # back-row elevations (Block 1 villas 21..12)
DATUM1 = 138.74                      # Block-1 relative 0.00 (= lowest walkway)
WW = lambda v: F[v] - 0.45           # walkway level rule (checked on all Block-1 villas)

# ---- column maps: group -> list of (old_col, old_villa, new_col, new_villa)
if BLK == 2:
    TOP = [(k, 21 - k, k, 41 - k) for k in range(10)]                     # row 32..41 == Block-1 row 12..21
    BOT = [(k, 11 - k, k, 31 - k) for k in range(9)] + [(10, 1, 9, 22)]   # row 22..31 == Block-1 row 1..11 (villa 2 col dropped)
    BLOCK_LABEL = '2'
else:
    raise SystemExit('block map not defined yet')
NEWV = [n for _, _, _, n in TOP + BOT]
DATUM = min(WW(v) for v in NEWV)
rel_old = lambda v: round(WW(v) - DATUM1, 2)
rel_new = lambda v: round(WW(v) - DATUM, 2)

S = ezdxf.readfile(src)
D = ezdxf.new('R2000', setup=True); D.header['$INSUNITS'] = 6
M = D.modelspace()
imp = Importer(S, D)

def ref_pt(e):
    t = e.dxftype()
    if t == 'DIMENSION':
        return Vec3(e.dxf.defpoint3)
    if t in ('INSERT', 'TEXT', 'MTEXT'):
        if t == 'INSERT' and e.dxf.name in ('FGSDFGSFD', 'GTGBYHB', 'sghfg', 'jhtjhgtmjhgt', 'gr'):
            b = bbox.extents([e]); return Vec3((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2)
        return Vec3(e.dxf.insert)
    b = bbox.extents([e]); return Vec3((b.extmin.x + b.extmax.x) / 2, (b.extmin.y + b.extmax.y) / 2)

def group_of(y):
    if y < Y_ELEV_BOT[0] or y > Y_ELEV_TOP[1]: return None
    return 'TOP' if y >= YSPLIT else 'BOT'
def in_elev(y): return Y_ELEV_BOT[0] <= y < Y_ELEV_BOT[1] or Y_ELEV_TOP[0] <= y <= Y_ELEV_TOP[1]
def col_of(x): return int(math.floor((x - X0) / 10.0 + 1e-6))
MAPS = {'TOP': {o: (oc, ov, nc, nv) for oc, ov, nc, nv in TOP for o in [oc]},
        'BOT': {o: (oc, ov, nc, nv) for oc, ov, nc, nv in BOT for o in [oc]}}
def shift_of(g, oc, y):
    oc_, ov, nc, nv = MAPS[g][oc]
    dy = (rel_new(nv) - rel_old(ov)) if in_elev(y) else 0.0
    return Vec3((nc - oc) * 10.0, dy, 0), ov, nv

NUM = re.compile(r'^\s*([+-]?)(\d+(?:\.\d+)?)\.?(\s*)(.*)$', re.S)
def fmt(v, sign):
    s = '%.2f' % abs(v)
    return ('-' if v < 0 else ('+' if sign else '')) + s

def relevel(txt, dl, force_sign=False):
    m = NUM.match(txt)
    if not m: return txt
    sign, num, sp, rest = m.groups()
    v = float(num) * (-1 if sign == '-' else 1) + dl
    return fmt(v, sign == '+' or force_sign) + sp + rest

step_dims, pending = [], []
dropped = 0
for e in S.modelspace():
    t = e.dxftype()
    if t == 'INSERT' and e.dxf.name.startswith('A$C'):
        continue                                   # big block marker blob
    try:
        p = ref_pt(e)
    except Exception:
        continue
    g = group_of(p.y)
    if g is None: dropped += 1; continue           # the two empty long frames + their dims (street profile not given)
    oc = col_of(p.x)
    if t == 'DIMENSION':
        xs = [Vec3(e.dxf.defpoint2).x, Vec3(e.dxf.defpoint3).x]
        on_b = all(abs((x - X0) / 10 - round((x - X0) / 10)) * 10 < 0.15 for x in xs)
        kb = round((xs[0] - X0) / 10)
        if in_elev(p.y) and on_b and 0 < kb < (10 if g == 'TOP' else 11):
            step_dims.append((g, kb, e)); continue  # old step dims -> regenerated at the new joints
    if t == 'LWPOLYLINE' and g == 'BOT' and bbox.extents([e]).size.x > 50:
        dropped += 1; continue
    if oc not in MAPS[g]:
        dropped += 1; continue                       # villa-2 column (not in the new block)
    pending.append((e, g, oc, p.y))

imp.import_tables()
for e, g, oc, y in pending:
    sh, ov, nv = shift_of(g, oc, y)
    dl = rel_new(nv) - rel_old(ov)
    n0 = len(M); imp.import_entity(e, M)
    if len(M) == n0: continue
    ne = M[-1]
    ne.translate(sh.x, sh.y, 0)
    t = ne.dxftype()
    if t == 'INSERT' and ne.dxf.name == 'gr' and g == 'BOT' and oc == 1:
        cp = ne.copy(); M.add_entity(cp); cp.translate(-10.0, 0, 0)
    if t in ('TEXT', 'MTEXT'):
        txt = ne.dxf.text if t == 'TEXT' else ne.text
        plain = ne.plain_text() if t == 'MTEXT' else txt
        new = None
        if re.fullmatch(r'\s*\d{1,3}\s*', plain) and t == 'TEXT':
            new = BLOCK_LABEL if int(plain) == 1 and abs(ne.dxf.height) > 2 else str(nv)
        elif re.fullmatch(r'\s*VILLA-\d+\s*', plain):
            new = 'VILLA-%d' % nv
        elif re.fullmatch(r'\s*\d+\.\d+\s*', plain):
            new = fmt(float(plain) + dl, False)
        if new is not None:
            if t == 'TEXT': ne.dxf.text = new
            else: ne.text = new
    elif t == 'INSERT' and ne.dxf.name == 'LVL TEXT':
        for a in ne.attribs:
            if a.dxf.text.strip():
                a.dxf.text = relevel(a.dxf.text, dl)

imp.finalize()

# ---- step dims + filler board at every level change
def tpl(g, kb):
    return [e for gg, k, e in step_dims if gg == g and k == kb]
TPL = {'TOP': 6, 'BOT': 6}                         # Block-1 joint between villas 16|15 and 6|5 = boundary 6 (old cols 5|6)
joints = []
for g, rows in (('TOP', TOP), ('BOT', BOT)):
    bycol = {nc: (oc, ov, nv) for oc, ov, nc, nv in rows}
    kb0 = TPL[g]
    # template columns: left = old col kb0-1, right = old col kb0
    oL = MAPS[g][kb0 - 1][1]; oR = MAPS[g][kb0][1]
    for nc in range(1, 10):
        vl, vr = bycol[nc - 1][2], bycol[nc][2]
        step = round(rel_new(vr) - rel_new(vl), 2)
        if abs(step) < 0.005: continue
        joints.append((g, nc, vl, vr, step))
        xb = X0 + nc * 10
        for t in tpl(g, kb0):
            y2, y3 = Vec3(t.dxf.defpoint2).y, Vec3(t.dxf.defpoint3).y
            # higher point belongs to the higher villa of the template pair
            hiR = rel_old(oR) > rel_old(oL)
            yL, yR = (min(y2, y3), max(y2, y3)) if hiR else (max(y2, y3), min(y2, y3))
            yL = yL - rel_old(oL) + rel_new(vl); yR = yR - rel_old(oR) + rel_new(vr)
            off = Vec3(t.dxf.defpoint).x - Vec3(t.dxf.defpoint3).x
            dim = M.add_linear_dim(base=(xb + off, max(yL, yR)), p1=(xb, yL), p2=(xb, yR), angle=90,
                                   dimstyle=t.dxf.dimstyle if t.dxf.dimstyle in D.dimstyles else 'Standard',
                                   text='%.2f' % abs(step), dxfattribs={'layer': t.dxf.layer})
            dim.set_arrows(blk='', size=0.05) if False else None
            dim.render()

# filler board marks: short double line (2 cm) across the wall in both elevations of the row + plan tag
if 'A-FENCE-SJ' not in D.layers: D.layers.add('A-FENCE-SJ', color=7)
def leader_txt(s, tip, at, h=0.12):
    M.add_leader([tip, at, (at[0] + 0.15, at[1])], dxfattribs={'layer': 'A-FENCE-SJ'})
    tx = M.add_text(s, height=h, dxfattribs={'layer': 'A-FENCE-SJ'})
    tx.set_placement((at[0] + 0.2, at[1]), align=TA.MIDDLE_LEFT)
# wall band (bottom = walkway, top = TOP LVL) of each elevation strip, for relative level 0.00
BANDS = {'BOT': [(2796543.0, 2796546.4), (2796550.5, 2796553.9)],
         'TOP': [(2796614.0, 2796617.4), (2796622.5, 2796625.9)]}
PLAN_Y = {'BOT': 2796556.96, 'TOP': 2796608.18}
for g, nc, vl, vr, step in joints:
    xb = X0 + nc * 10
    lo, hi = min(rel_new(vl), rel_new(vr)), max(rel_new(vl), rel_new(vr))
    for yb, yt in BANDS[g]:
        for dx in (-0.01, 0.01):
            M.add_line((xb + dx, yb + lo), (xb + dx, yt + hi), dxfattribs={'layer': 'A-FENCE-SJ'})
        leader_txt('2CM FILLER BOARD', (xb, yb + lo + 0.4), (xb + 0.5, yb + lo - 0.9))
    py = PLAN_Y[g]
    leader_txt('S.J. 2CM FILLER BOARD', (xb, py), (xb + 0.6, py + (-1.0 if g == 'BOT' else 2.0)), h=0.22)

# stepped walkway line, front-row inner elevation (relative 0.00 at y=2796550.97 in Block-1 coordinates)
prev = None
for oc, ov, nc, nv in sorted(BOT, key=lambda r: r[2]):
    y = 2796550.97 + rel_new(nv); xa = X0 + nc * 10
    M.add_line((xa, y), (xa + 10, y), dxfattribs={'layer': '0', 'lineweight': 35})
    if prev is not None and abs(prev - y) > 1e-6:
        M.add_line((xa, prev), (xa, y), dxfattribs={'layer': '0', 'lineweight': 35})
    prev = y

# ---- move to a local origin
T = Matrix44.translate(-X0, -2796530.0, 0)
for e in M:
    try: e.transform(T)
    except Exception: pass
json.dump({'datum': DATUM, 'joints': joints, 'dropped': dropped,
           'villas': {nv: [ov, rel_old(ov), rel_new(nv)] for _, ov, _, nv in TOP + BOT}},
          open(os.path.splitext(out)[0] + '_info.json', 'w'), indent=1)
D.saveas(out)
print('ok', out, 'datum', DATUM, 'joints', len(joints), 'dropped', dropped, 'step-dim templates', len(step_dims))
