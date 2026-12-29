"""Like clean_keep.py but keeps ALL model entities and layouts (only fixes / strips what AutoCAD 2000 rejects).
Clean a LibreDWG-born DXF for AutoCAD: one sheet + model areas its viewports show, keep dims/blocks,
repair hatches, drop OLE/IMAGE/proxies/xdata."""
import sys, os, ezdxf
from ezdxf import bbox
from ezdxf.entities.boundary_paths import PolylinePath, EdgePath
src, out, layname = sys.argv[1:4]
SHEETS = layname.split(',')            # one or more sheet layouts, comma separated
d = ezdxf.readfile(src)
wins = []
for v in [v for ln in SHEETS for v in d.layouts.get(ln).query('VIEWPORT')]:
    if v.dxf.id == 1: continue
    cx, cy, _ = v.dxf.view_center_point; h = v.dxf.view_height; w = h * v.dxf.width / v.dxf.height
    wins.append((cx - w / 2 - 0.5, cy - h / 2 - 0.5, cx + w / 2 + 0.5, cy + h / 2 + 0.5))
def inside(e):
    try: b = bbox.extents([e], fast=True)
    except Exception: return False
    return b.has_data and any(not (b.extmax.x < x0 or b.extmin.x > x1 or b.extmax.y < y0 or b.extmin.y > y1) for x0, y0, x1, y1 in wins)
msp = d.modelspace(); n = 0
for e in list(msp):
    if e.dxftype() in ('OLE2FRAME', 'IMAGE', 'WIPEOUT', 'ACAD_PROXY_ENTITY'):
        msp.delete_entity(e); n += 1
print('deleted model', n, 'left', len(msp))
# MULTILEADER is not in AutoCAD 2000 -> explode to plain lines/text (same look)
for ml in list(msp.query('MULTILEADER')):
    for v in ml.virtual_entities(): msp.add_entity(v)
    msp.delete_entity(ml)
def fix_hatch(e):
    e.paths.paths[:] = [p for p in e.paths if not (p.path_type_flags & 8)]   # textbox islands -> drop
    if e.dxf.get('hatch_style', 0) == 1:   # 'outer' style: keep only outer + outermost loops, then normal style (same look)
        e.paths.paths[:] = [p for p in e.paths if p.path_type_flags & (1 | 16)]
        e.dxf.hatch_style = 0
    for p in e.paths:
        p._keep = 1
        p.path_type_flags = 3 if isinstance(p, PolylinePath) else 1
        p.source_boundary_objects = []
    e.dxf.associative = 0
    new = []
    for p in e.paths:
        if isinstance(p, PolylinePath) and not any(abs(v[2]) > 1e-12 for v in p.vertices):
            ep = EdgePath(); ep.path_type_flags = p._keep
            vs = [(v[0], v[1]) for v in p.vertices]
            for a, b in zip(vs, vs[1:] + vs[:1]):
                if a != b: ep.add_line(a, b)
            new.append(ep)
        else:
            p.path_type_flags = p._keep | (2 if isinstance(p, PolylinePath) else 0)
            new.append(p)
    e.paths.paths[:] = new
    if not e.dxf.solid_fill and e.dxf.get('pattern_type', 1) == 1:
        e.dxf.pattern_type = 2   # keep the stored lines; AutoCAD re-reads predefined ones from acad.pat and mis-parses
    if e.dxf.hasattr('pixel_size'): e.dxf.discard('pixel_size')   # group 47: AutoCAD 2023 wants 98 here
    g = e.gradient
    if g is not None and (g.kind == 0 or not e.dxf.solid_fill): e.gradient = None   # stray gradient block on pattern hatches
def walk(layout):
    c = 0
    for e in list(layout):
        if e.dxftype() in ('OLE2FRAME', 'IMAGE', 'WIPEOUT', 'ACAD_PROXY_ENTITY'):
            if os.environ.get('KEEP_OLE') and e.dxftype() in ('OLE2FRAME', 'IMAGE') and layout.name != '*Model_Space' and e.dxf.get('paperspace', 0) == 1:
                continue
            layout.delete_entity(e); continue
        if e.dxftype() == 'MLINE':
            for v in e.virtual_entities(): layout.add_entity(v)
            layout.delete_entity(e); continue
        if e.dxftype() == 'HATCH': fix_hatch(e); c += 1
        if e.dxftype() == 'DIMENSION' and e.xdata and 'ACAD' in e.xdata.data:
            keep_ = e.xdata.data['ACAD']; e.xdata = None; e.set_xdata('ACAD', [(t.code, t.value) for t in keep_ if t.code != 1001])
        elif e.dxftype() == 'HATCH' and e.xdata and 'HATCHBACKGROUNDCOLOR' in e.xdata.data:
            keep_ = e.xdata.data['HATCHBACKGROUNDCOLOR']; e.xdata = None
            e.set_xdata('HATCHBACKGROUNDCOLOR', [(t.code, t.value) for t in keep_ if t.code != 1001])
        else: e.xdata = None
        if e.has_extension_dict: e.discard_extension_dict()
    return c
h = sum(walk(b) for b in d.blocks)
print('hatches fixed', h)
for name in list(d.appids.entries.keys()) if hasattr(d.appids, 'entries') else []: pass
nb = len(d.blocks)
keep = set(); todo = []
for lay in d.layouts: todo.extend(lay)
for ds in d.dimstyles:
    for a in ('dimblk', 'dimblk1', 'dimblk2', 'dimldrblk'):
        for nm in (ds.dxf.get(a), ):
            if nm and nm in d.blocks: keep.add(nm); todo.extend(d.blocks.get(nm))
        hd = ds.dxf.get(a + '_handle')
        if hd and hd in d.entitydb:
            br = d.entitydb[hd]
            nm = br.dxf.get('name')
            if nm and nm in d.blocks: keep.add(nm); todo.extend(d.blocks.get(nm))
for e in [x for lay in d.layouts for x in lay if x.dxftype() in ('DIMENSION', 'LEADER')]:
    try:
        ov = e.override()
        for a in ('dimblk', 'dimblk1', 'dimblk2', 'dimldrblk'):
            nm = ov.get(a)
            if nm and nm in d.blocks: keep.add(nm)
    except Exception: pass
while todo:
    e = todo.pop()
    nm = None
    if e.dxftype() == 'INSERT': nm = e.dxf.name
    elif e.dxftype() == 'DIMENSION': nm = e.dxf.get('geometry')
    if nm and nm not in keep and nm in d.blocks:
        keep.add(nm); todo.extend(d.blocks.get(nm))
for b in list(d.blocks):
    nm = b.name
    if nm in keep or b.is_any_layout or nm.startswith('_') or not b.block_record_handle: continue
    if nm.upper().startswith('*') and not (nm.upper().startswith('*D') or nm.upper().startswith('*U') or nm.upper().startswith('*X')): continue
    try: d.blocks.delete_block(nm, safe=False)
    except Exception as ex: print('keep', nm, ex)
print('blocks', nb, '->', len(d.blocks))
# OBJECTS: keep only what a brand-new ezdxf document has (always opens in AutoCAD)
WL = {'DICTIONARY', 'LAYOUT', 'MATERIAL', 'MLINESTYLE', 'ACDBDICTIONARYWDFLT', 'ACDBPLACEHOLDER', 'DICTIONARYVAR', 'MLEADERSTYLE'}
dead = set()
for o in list(d.objects):
    if o.dxftype() not in WL:
        dead.add(o.dxf.handle)
for h in dead:
    o = d.entitydb.get(h)
    if o is not None and o.is_alive: d.objects.delete_entity(o)
for o in list(d.objects):
    if o.dxftype() in ('DICTIONARY', 'ACDBDICTIONARYWDFLT'):
        for k, v in list(o.items()):
            hv = v if isinstance(v, str) else getattr(getattr(v, 'dxf', None), 'handle', None)
            if hv in dead or (v is not None and not isinstance(v, str) and not v.is_alive): o.discard(k)
rootd = d.rootdict
for k in list(rootd.keys()):
    v = rootd.get(k)
    if v is None or (hasattr(v, 'is_alive') and not v.is_alive): rootd.discard(k)
print('objects removed', len(dead))
nr = 0
for e in list(d.entitydb.values()):
    if e.is_alive and e.reactors:
        alive = [h for h in e.reactors.get() if (o := d.entitydb.get(h)) is not None and o.is_alive and o.dxftype() in WL]
        if len(alive) != len(e.reactors.get()): e.set_reactors(alive); nr += 1
print('reactor lists cleaned', nr)
a = d.audit(); print('audit', len(a.errors), len(a.fixes))
d.classes.classes.clear(); d.classes.add_required_classes("AC1015")   # fresh CLASSES like a new file
d.dxfversion = "AC1015"   # AutoCAD 2000 DXF: opens in every version since 2000
d.saveas(out)
