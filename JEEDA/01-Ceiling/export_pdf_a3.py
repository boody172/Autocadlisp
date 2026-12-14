import sys, ezdxf, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy, LineweightPolicy
src, out = sys.argv[1], sys.argv[2]
d = ezdxf.readfile(src)
cfg = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK,
                    lineweight_policy=LineweightPolicy.ABSOLUTE, min_lineweight=0.13)
with PdfPages(out) as pdf:
    for i, name in enumerate(n for n in d.layout_names_in_taborder() if n != 'Model'):
        lay = d.layouts.get(name)
        fig = plt.figure(figsize=(297 / 25.4, 420 / 25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
        Frontend(RenderContext(d), MatplotlibBackend(ax, adjust_figure=False), config=cfg).draw_layout(lay, finalize=False)
        ax.set_xlim(0, 297); ax.set_ylim(0, 420); ax.set_aspect('equal')
        pdf.savefig(fig)
        if len(sys.argv) > 3: fig.savefig(f'{sys.argv[3]}_{i+1}.png', dpi=110)
        plt.close(fig)
print('ok', out)
