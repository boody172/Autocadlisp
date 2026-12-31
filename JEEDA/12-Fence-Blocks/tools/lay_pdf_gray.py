import sys, ezdxf, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy, LineweightPolicy, ImagePolicy
src, out = sys.argv[1], sys.argv[2]; names = sys.argv[3:]
d = ezdxf.readfile(src)
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gray; cfg = gray.CFG
with PdfPages(out) as pdf:
    for name in names:
        fig = plt.figure(); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
        gray.setup(Frontend(RenderContext(d), MatplotlibBackend(ax), config=cfg)).draw_layout(d.layouts.get(name), finalize=True)
        x0, x1 = ax.get_xlim(); y0, y1 = ax.get_ylim(); w, h = x1 - x0, y1 - y0
        s = min(297 / w, 420 / h) if h >= w else min(420 / w, 297 / h)
        fig.set_size_inches(w * s / 25.4, h * s / 25.4); pdf.savefig(fig); plt.close(fig); print('page', name)
print('ok', out)
