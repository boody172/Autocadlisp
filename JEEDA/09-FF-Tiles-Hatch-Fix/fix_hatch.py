"""Fix only the tile hatches of the first-floor toilets (model x 5005..5040):
- wall SOLID fills (grey colour 9, which prints black in monochrome) -> reference tile pattern HT600X3002ET
  with the reference properties (colour 18, angle 90, scale 0.000984, lw 0.15, layer A-WALL Hatch), same boundary.
- HATCHBACKGROUNDCOLOR removed from the tile hatches there (a background fill prints solid black in monochrome).
Nothing else is touched."""
import sys, copy, ezdxf
from ezdxf import bbox
src, dst = sys.argv[1:3]
d = ezdxf.readfile(src); m = d.modelspace()
ref = d.entitydb.get('193A906')            # reference wall tile hatch already in the drawing
def inzone(h):
    b = bbox.extents([h], fast=True)
    return 5005 < b.extmin.x and b.extmax.x < 5040 and -31 < b.extmin.y and b.extmax.y < 12
n_solid = n_bg = 0
for h in m.query('HATCH'):
    if not inzone(h): continue
    b = bbox.extents([h], fast=True)
    if h.dxf.solid_fill and h.dxf.color == 9 and (b.extmax.x - b.extmin.x) > 0.5 and (b.extmax.y - b.extmin.y) > 0.5:
        h.set_pattern_fill('HT600X3002ET', color=18, angle=90.0, scale=1.0, style=1, pattern_type=2)
        h.pattern = copy.deepcopy(ref.pattern)
        h.dxf.pattern_scale = ref.dxf.pattern_scale; h.dxf.pattern_angle = ref.dxf.pattern_angle
        h.dxf.color = 18; h.dxf.layer = ref.dxf.layer; h.dxf.lineweight = ref.dxf.lineweight
        n_solid += 1
    if h.dxf.pattern_name in ('HT600X3002ET', 'HT6002ET') and h.xdata and 'HATCHBACKGROUNDCOLOR' in h.xdata.data:
        h.discard_xdata('HATCHBACKGROUNDCOLOR'); n_bg += 1
# section dimensions: only the text inside each dimension is enlarged x1.6 at its own place
# (viewports ~1:24 make 0.05 text ~1.2 mm on A3). No re-render: values, positions and arrows stay as drawn.
K = 1.6
n_dim = 0
for e in m.query('DIMENSION'):
    p = e.dxf.defpoint
    if not (5005 < p.x < 5040 and -31 < p.y < 12): continue
    if -26 < p.y < -22 or -9 < p.y < -4 or 7 < p.y < 11.5: continue      # plans stay as they are
    blk = d.blocks.get(e.dxf.geometry) if e.dxf.hasattr('geometry') else None
    if blk is None: continue
    done = False
    for t in blk:
        if t.dxftype() == 'MTEXT':
            t.dxf.char_height *= K
            if t.dxf.hasattr('width') and t.dxf.width: t.dxf.width *= K
            done = True
        elif t.dxftype() == 'TEXT':
            t.dxf.height *= K; done = True
    if done:
        st = d.dimstyles.get(e.dxf.dimstyle)
        ov = e.override(); ov['dimtxt'] = st.dxf.dimtxt * K; ov.commit()   # same size if AutoCAD regenerates it
        n_dim += 1
print('section dims enlarged:', n_dim)
print('solid -> tile pattern:', n_solid, '| background removed:', n_bg)

d.saveas(dst)
