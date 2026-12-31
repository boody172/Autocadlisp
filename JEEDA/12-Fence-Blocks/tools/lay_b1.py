"""Render layouts the way their own page setup plots them: plot window + plot scale on A3 landscape (420x297),
centred. usage: lay_b1.py file.dxf out.pdf|- png_prefix|- dpi names..."""
import sys, os, ezdxf, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import gray
src, pdfout, pre, dpi = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); names = sys.argv[5:]
d = ezdxf.readfile(src)
pdf = PdfPages(pdfout) if pdfout != '-' else None
for name in names:
    lay = d.layouts.get(name); L = lay.dxf_layout.dxf
    if L.plot_type == 4 and L.plot_window_x2 > L.plot_window_x1:
        upm = L.scale_denominator / L.scale_numerator           # drawing units per mm of paper
        cx = (L.plot_window_x1 + L.plot_window_x2) / 2; cy = (L.plot_window_y1 + L.plot_window_y2) / 2
    else:
        upm = 1.0; cx, cy = 210, 148.5
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
    gray.setup(Frontend(RenderContext(d), MatplotlibBackend(ax), config=gray.CFG)).draw_layout(lay, finalize=False)
    ax.set_xlim(cx - 210 * upm, cx + 210 * upm); ax.set_ylim(cy - 148.5 * upm, cy + 148.5 * upm); ax.set_aspect('equal')
    if pdf: pdf.savefig(fig)
    if pre != '-': fig.savefig('%s_%s.png' % (pre, name), dpi=dpi)
    plt.close(fig); print('ok', name, flush=True)
if pdf: pdf.close()
