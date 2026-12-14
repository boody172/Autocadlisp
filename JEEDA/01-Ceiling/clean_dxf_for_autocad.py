"""Strip LibreDWG-origin objects that AutoCAD's DXF reader rejects; keep all drawing entities, OLE logos and dims."""
import sys, collections, ezdxf
d = ezdxf.readfile(sys.argv[1])
db = d.entitydb
BAD_PREFIX = ('ACDBASSOC', 'DIMASSOC', 'RAPIDRTRENDERSETTINGS', 'ACDB_DYNAMICBLOCKPURGEPREVENTER',
              'ACDBSECTIONVIEWSTYLE', 'ACDBDETAILVIEWSTYLE', 'ACDBPLACEHOLDER', 'VISUALSTYLE', 'MATERIAL',
              'SORTENTSTABLE', 'ACDBDICTIONARYWDFLT', 'XRECORD')
KEEP_DICTS = {'ACAD_GROUP', 'ACAD_LAYOUT', 'ACAD_MLINESTYLE', 'ACAD_PLOTSETTINGS', 'ACAD_PLOTSTYLENAME',
              'ACAD_SCALELIST', 'ACAD_MLEADERSTYLE', 'ACAD_TABLESTYLE', 'ACAD_COLOR'}
removed = collections.Counter()
# 1) bogus gradient on pattern hatches
for e in list(db.values()):
    if e.dxftype() == 'HATCH' and e.gradient is not None and e.gradient.kind == 0:
        e.gradient = None; removed['gradient'] += 1
# 2) drop unstable objects and their dictionary keys
def unlink(obj):
    own = db.get(obj.dxf.get('owner', '0'))
    if own is not None and own.dxftype() == 'DICTIONARY':
        for k, v in list(own.items()):
            if (v.dxf.handle if hasattr(v, 'dxf') else v) == obj.dxf.handle:
                own.discard(k)
for e in list(db.values()):
    t = e.dxftype()
    if t.startswith(BAD_PREFIX) and e.is_alive:
        if t == 'MATERIAL' and e.dxf.get('name', '').upper() in ('BYLAYER', 'BYBLOCK', 'GLOBAL'):
            continue
        unlink(e); d.objects.delete_entity(e) if e.dxf.owner in db and db[e.dxf.owner].dxftype()=='DICTIONARY' or True else None
        removed[t] += 1
# 3) entity extension dictionaries pointing to deleted stuff -> drop empty ones
for e in list(db.values()):
    if e.is_alive and e.has_extension_dict:
        xd = e.get_extension_dict()
        if len(xd) == 0: e.discard_extension_dict()

# --- editability: drop reactors that point to deleted objects, unlock all layers
db = d.entitydb; nre = 0
for e in list(db.values()):
    try:
        r = e.reactors
    except Exception:
        continue
    if r:
        keep = [h for h in r if h in db and db[h].is_alive]
        if len(keep) != len(r):
            nre += len(r) - len(keep); e.set_reactors(keep)
for l in d.layers:
    if l.is_locked(): l.unlock()
print('dangling reactors removed', nre)
# draw order: every DIMENSION on top (sort keys above all handles); fresh SORTENTSTABLE written by ezdxf
_msp = d.modelspace()
_top = max(int(h, 16) for h in d.entitydb.keys() if all(c in '0123456789ABCDEFabcdef' for c in h))
_dims = [e.dxf.handle for e in _msp if e.dxftype() == 'DIMENSION']
_msp.set_redraw_order({h: '%X' % (_top + 0x100 + i) for i, h in enumerate(_dims)})
print('draw order: dims on top', len(_dims))
a = d.audit()

d.saveas(sys.argv[2])
import subprocess, os
subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fix_handseed.py'), sys.argv[2]], check=True)
print('removed', dict(removed), '| audit errors', len(a.errors), 'fixes', len(a.fixes))
