"""Step 3: remove duplicate texts/tags and nudge texts or dimension lines that sit on another text."""
import sys, ezdxf
from ezdxf import bbox
from shapely.geometry import box
src, dst = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); m = d.modelspace()
ZONE = (5005, -32, 5040, 12)
def inz(b): return b.has_data and ZONE[0] < b.extmin.x < ZONE[2] and ZONE[1] < b.extmin.y < ZONE[3]
def txt(e): return e.plain_text() if e.dxftype() == 'MTEXT' else e.dxf.text
# 1. exact duplicates (same text / tag at the same spot)
seen = {}; killed = 0
for e in list(m.query('TEXT MTEXT INSERT')):
    b = bbox.extents([e], fast=True)
    if not inz(b): continue
    if e.dxftype() == 'INSERT':
        key = ('I', e.dxf.name, tuple(a.dxf.text for a in e.attribs))
    else:
        key = ('T', txt(e).strip())
    p = (round(b.extmin.x / 0.03), round(b.extmin.y / 0.03), round(b.extmax.x / 0.03))
    if (key, p) in seen: m.delete_entity(e); killed += 1
    else: seen[(key, p)] = e
print('duplicates removed', killed)
# dimensions stored with angle 180/270 render upside down -> normalise
nf = 0
for e in m.query('DIMENSION'):
    a = e.dxf.get('angle', None)
    if a is not None and (abs(a - 180) < 0.01 or abs(a - 270) < 0.01):
        e.dxf.angle = a - 180
        ov = e.override(); ov.update({'dimrnd': 0.001, 'dimdec': 2, 'dimzin': 0}); ov.render(); nf += 1
print('flipped dims fixed', nf)
k_ = d.entitydb.get('19057B8')     # T1 SEC02 NICHE label was on the wall lines
if k_ is not None: k_.translate(0.10, 0, 0); k_.dxf.width = 0.40
# T2 SEC01: door tag text to fit its circle; wall tag IF06 off the door leaf; old 1.20 line (R00 wainscot) removed
t = d.entitydb.get('1908FED')
if t is not None:
    t.dxf.char_height = 0.0625; t.dxf.attachment_point = 5; t.dxf.insert = (5023.4596, -11.8964, 0)
for h_ in ('1908C23', '1908C24'):
    e_ = d.entitydb.get(h_)
    if e_ is not None: e_.translate(-0.54, 0, 0)
for h_ in ('1907AE2', '1907AE3'):
    e_ = d.entitydb.get(h_)
    if e_ is not None: m.delete_entity(e_)
# T1 SEC01 ceiling-void dim started 12 mm low -> 2.42..3.07 like the other sections (slab soffit line at FFL+3.07)
e_ = d.entitydb.get('1903BE1')
if e_ is not None:
    for a in ('defpoint2', 'defpoint3'):
        p = e_.dxf.get(a); e_.dxf.set(a, (p[0], p[1] + 0.012, p[2]))
    ov = e_.override(); ov.update({'dimrnd': 0.001, 'dimdec': 2, 'dimzin': 0}); ov.render()
# T3 (Master): section 4 moved (user) from the door line x 5013.995 to x 5012.78, just in front of the basin
DX4 = 5012.78 - 5013.9948
for h_ in ('190AA5C', '190AA71', '190AA72', '190AA73', '190AA74', '190AA58', '190AA59', '190AA5A', '190AA5B', '190AA57'):
    e_ = d.entitydb.get(h_)
    if e_ is not None: e_.translate(DX4, 0, 0)
# SEC 04 seen from the new line: WC / paper holder / hand shower are now behind the viewer,
# and the south wall is cut solid (the door D05 is behind the viewer too)
for h_ in ('1913244', '1913242', '1913243', '1913245',
           '1913283', '1913284', '1913285', '1913286', '1913287', '1913288', '1913289', '191328C', '191328D', '191328E', '191328F'):
    e_ = d.entitydb.get(h_)
    if e_ is not None: d.modelspace().delete_entity(e_)
src_ = d.entitydb.get('191312E')
if src_ is not None:
    w_ = src_.copy(); d.modelspace().add_entity(w_)
    w_.paths.clear(); w_.paths.add_polyline_path([(5027.464, 2.712), (5027.614, 2.712), (5027.614, 4.913), (5027.464, 4.913)], is_closed=True, flags=1)
    w_.dxf.associative = 0
# specific: T3 plan door tag (oversized, on the door) -> standard size, left of 'AS APPROVED'
c = d.entitydb.get('190A34B'); t = d.entitydb.get('190A149')
if c is not None and t is not None:
    c.dxf.center = (5013.25, 7.87, 0); c.dxf.radius = 0.09
    t.dxf.char_height = 0.0625; t.dxf.attachment_point = 5; t.dxf.insert = (5013.25, 7.87, 0)
n_ = d.entitydb.get('190AAD8')
if n_ is not None: n_.translate(-0.10, 0, 0); n_.dxf.width = 0.40
# 2. collect label boxes
def boxes():
    out = []
    for e in m.query('TEXT MTEXT DIMENSION INSERT'):
        t = e.dxftype()
        if t == 'DIMENSION':
            for v in e.virtual_entities():
                if v.dxftype() in ('MTEXT', 'TEXT'):
                    b = bbox.extents([v], fast=True)
                    if inz(b): out.append((e, box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)))
        elif t == 'INSERT':
            if len(e.attribs) or e.dxf.name.upper().startswith(('TAG', 'IF')):
                b = bbox.extents([e], fast=True)
                if inz(b): out.append((e, box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)))
        else:
            b = bbox.extents([e], fast=True)
            if inz(b): out.append((e, box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)))
    return out
def hit(a, b): return a.intersection(b).area > 0.10 * min(a.area, b.area) + 1e-9
def dimbox(e):
    r = None
    for v in e.virtual_entities():
        if v.dxftype() in ('MTEXT', 'TEXT'):
            b = bbox.extents([v], fast=True); r = box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
    return r
def move(e, dx, dy):
    if e.dxftype() == 'DIMENSION':
        for a in ('defpoint', 'text_midpoint'):
            if e.dxf.hasattr(a):
                p = e.dxf.get(a); e.dxf.set(a, (p[0] + dx, p[1] + dy, p[2]))
        ov = e.override(); ov.update({'dimrnd': 0.001, 'dimdec': 2, 'dimzin': 0}); ov.render()
    else:
        e.translate(dx, dy, 0)
def cur_box(e):
    if e.dxftype() == 'DIMENSION': return dimbox(e)
    b = bbox.extents([e], fast=True); return box(b.extmin.x, b.extmin.y, b.extmax.x, b.extmax.y)
fixed = 0; left = []
for it in range(3):
    B = boxes(); done = set()
    for i in range(len(B)):
        for j in range(i + 1, len(B)):
            a, b = B[i], B[j]
            if a[0] is b[0] or not hit(a[1], b[1]): continue
            if a[0].dxf.handle in done or b[0].dxf.handle in done: continue
            # move the dimension first, else the plain text, never a tag insert
            order = sorted((a[0], b[0]), key=lambda e: {'DIMENSION': 0, 'MTEXT': 1, 'TEXT': 1}.get(e.dxftype(), 9))
            def fixed_(x): return x.dxftype() == 'INSERT' or (x.dxftype() != 'DIMENSION' and (txt(x).strip().lower() == 'sec' or txt(x).strip().isdigit()))
            order = [x for x in order if not fixed_(x)]
            if not order: continue
            e = order[0]
            others = [bb for (oe, bb) in B if oe is not e]
            if e.dxftype() == 'DIMENSION':
                ang = e.dxf.get('angle', 0) % 180
                dirs = [(1, 0), (-1, 0)] if abs(ang - 90) < 1 else [(0, 1), (0, -1)]
            else:
                dirs = [(0, -1), (0, 1), (1, 0), (-1, 0)]
            ok = False
            for s in (0.04, 0.07, 0.10, 0.14, 0.18):
                for ux, uy in dirs:
                    move(e, ux * s, uy * s)
                    cb = cur_box(e)
                    if cb is not None and not any(hit(cb, o) for o in others):
                        ok = True; break
                    move(e, -ux * s, -uy * s)
                if ok: break
            done.add(e.dxf.handle)
            if ok: fixed += 1
            elif it == 2: left.append((e.dxf.handle, txt(e) if e.dxftype() != 'DIMENSION' else 'dim'))
print('nudged', fixed, 'left', left)
d.saveas(dst)
print('saved', dst)
