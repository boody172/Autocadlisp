# revert GF winders to the original corner landings: zone-diff new vs orig, delete new-only, load orig-only
import sys, ezdxf
from ezdxf import bbox, xref
NEW, ORIG, OUT = sys.argv[1:4]
Z = (-125, -116.3, -113.5, -98.4)
KEEP_NEW = {'3D200', '3D201'}           # SAG lines = MLINE 34E06 already converted
a, b = ezdxf.readfile(ORIG), ezdxf.readfile(NEW)
def keys(d):
    out = {}
    for e in d.modelspace():
        try: bb = bbox.extents([e], fast=True)
        except Exception: continue
        if not bb.has_data: continue
        if bb.extmin.x > Z[0] and bb.extmax.x < Z[2] and bb.extmin.y > Z[1] and bb.extmax.y < Z[3]:
            k = (e.dxftype(), e.dxf.layer, round(bb.extmin.x, 2), round(bb.extmin.y, 2), round(bb.extmax.x, 2), round(bb.extmax.y, 2))
            out.setdefault(k, []).append(e)
    return out
ka, kb = keys(a), keys(b)
dele = [e for k in set(kb) - set(ka) for e in kb[k] if e.dxf.handle not in KEEP_NEW]
load = {e.dxf.handle for k in set(ka) - set(kb) for e in ka[k] if e.dxftype() != 'MLINE'}
print('delete', len(dele), 'load', len(load))
m = b.modelspace()
for e in dele: m.delete_entity(e)
ld = xref.Loader(a, b, conflict_policy=xref.ConflictPolicy.KEEP)
ld.load_modelspace(m, filter_fn=lambda e: e.dxf.handle in load)
ld.execute()
for h, t in (('36D48', '1.98 m'), ('36D4C', '2.83 m'), ('39192', '+2.83 m'), ('39199', '+1.98 m')):
    e = b.entitydb.get(h)
    if e is None or not e.is_alive: print('reloaded from orig', h); continue
    old = e.text
    e.text = old.replace({'36D48': '1.47 m', '36D4C': '2.66 m', '39192': '+2.66 m', '39199': '+1.47 m'}[h], t)
    assert e.text != old, h
b.saveas(OUT); print('saved')
