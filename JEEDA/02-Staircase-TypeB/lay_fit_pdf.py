import sys, ezdxf, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ezdxf import bbox
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy
src, lay, out = sys.argv[1:4]
d = ezdxf.readfile(src); L = d.layouts.get(lay)
for e in d.modelspace():
    if e.dxf.hasattr('color') and e.dxf.color == 0: e.dxf.color = 7
fr = max(L.query('LWPOLYLINE'), key=lambda e: bbox.extents([e]).size.x * bbox.extents([e]).size.y)
b = bbox.extents([fr]); g = 0.02 * b.size.x
x0, y0, x1, y1 = b.extmin.x - g, b.extmin.y - g, b.extmax.x + g, b.extmax.y + g
print(x0, y0, x1, y1)
W = 16.54; fig = plt.figure(figsize=(W, W * (y1 - y0) / (x1 - x0))); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
import os
mono = os.environ.get('MONO') == '1'
cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK if mono else ColorPolicy.COLOR)
Frontend(RenderContext(d), MatplotlibBackend(ax, adjust_figure=False), config=cfg).draw_layout(L, finalize=False)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect('equal')
fig.savefig(out, facecolor='white'); fig.savefig(out.rsplit('.', 1)[0] + '.png', dpi=110, facecolor='white')
