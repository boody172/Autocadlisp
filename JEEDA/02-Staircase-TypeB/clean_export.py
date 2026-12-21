import sys, ezdxf
from ezdxf import bbox
from ezdxf.addons import Importer
src, out, layname = sys.argv[1:4]
sd = ezdxf.readfile(src)
L = sd.layouts.get(layname)
wins = []
for v in L.query('VIEWPORT'):
    if v.dxf.id == 1: continue
    cx, cy, _ = v.dxf.view_center_point; h = v.dxf.view_height; w = h * v.dxf.width / v.dxf.height
    wins.append((cx - w / 2 - 0.5, cy - h / 2 - 0.5, cx + w / 2 + 0.5, cy + h / 2 + 0.5))
print('windows', [tuple(round(a, 1) for a in w) for w in wins])
def inside(e):
    try: b = bbox.extents([e], fast=True)
    except Exception: return False
    if not b.has_data: return False
    return any(not (b.extmax.x < x0 or b.extmin.x > x1 or b.extmax.y < y0 or b.extmin.y > y1) for x0, y0, x1, y1 in wins)
td = ezdxf.new('R2013', setup=False)
td.header['$INSUNITS'] = sd.header.get('$INSUNITS', 6)
imp = Importer(sd, td)
ents = [e for e in sd.modelspace() if e.dxftype() not in ('IMAGE', 'WIPEOUT', 'ACAD_PROXY_ENTITY') and inside(e)]
print('model entities', len(ents))
imp.import_entities(ents, td.modelspace())
tl = td.layouts.new('STAIRS-GF-WINDERS')
tl.page_setup(size=(L.dxf.paper_width or 420, L.dxf.paper_height or 297), margins=(0, 0, 0, 0), units='mm')
for e in tl.query('VIEWPORT'): pass
imp.import_paperspace_layout(layname) if False else None
for e in L:
    if e.dxftype() == 'VIEWPORT':
        if e.dxf.id == 1: continue
        tl.add_viewport(center=e.dxf.center, size=(e.dxf.width, e.dxf.height),
                        view_center_point=e.dxf.view_center_point, view_height=e.dxf.view_height)
    else:
        imp.import_entities([e], tl)
imp.finalize()
a = td.audit(); print('audit', len(a.errors), len(a.fixes))
td.saveas(out)
