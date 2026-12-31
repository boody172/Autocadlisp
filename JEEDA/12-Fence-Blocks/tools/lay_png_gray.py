import sys, os, ezdxf, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gray
d = ezdxf.readfile(sys.argv[1]); pre = sys.argv[2]; dpi = int(sys.argv[3])
for name in sys.argv[4:]:
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
    gray.setup(Frontend(RenderContext(d), MatplotlibBackend(ax), config=gray.CFG)).draw_layout(d.layouts.get(name), finalize=False)
    ax.set_xlim(0, 420); ax.set_ylim(0, 297); ax.set_aspect('equal')
    fig.savefig('%s_%s.png' % (pre, name), dpi=dpi); plt.close(fig); print('ok', name, flush=True)
