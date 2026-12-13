import sys, ezdxf, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf import bbox
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy, LineweightPolicy
src, out = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src); msp = d.modelspace()
SC = 70.0; PW, PH = 297.0, 420.0          # A3 portrait, 1:70
FY0, FY1 = -113.94, -85.79
sheets = [(27.93, 47.95), (49.93, 69.95)]
cache = {}
for e in msp:
    try:
        b = bbox.extents([e], fast=True)
        if b.has_data: cache[e.dxf.handle] = (b.extmin, b.extmax)
    except Exception: pass
cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK,
                    lineweight_policy=LineweightPolicy.ABSOLUTE, min_lineweight=0.13)
with PdfPages(out) as pdf:
    for x0, x1 in sheets:
        w = (x1 - x0) * 1000 / SC; h = (FY1 - FY0) * 1000 / SC
        fig = plt.figure(figsize=(PW / 25.4, PH / 25.4))
        ax = fig.add_axes([(PW - w) / 2 / PW, (PH - h) / 2 / PH, w / PW, h / PH])
        ax.set_axis_off()
        sel = [e for e in msp if e.dxf.handle in cache and cache[e.dxf.handle][1].x > x0 and cache[e.dxf.handle][0].x < x1
               and cache[e.dxf.handle][1].y > FY0 and cache[e.dxf.handle][0].y < FY1]
        Frontend(RenderContext(d), MatplotlibBackend(ax, adjust_figure=False), config=cfg).draw_entities(sel)
        ax.set_xlim(x0 - 0.02, x1 + 0.02); ax.set_ylim(FY0 - 0.02, FY1 + 0.02); ax.set_aspect('auto')
        pdf.savefig(fig); plt.close(fig)
print('ok', out)
