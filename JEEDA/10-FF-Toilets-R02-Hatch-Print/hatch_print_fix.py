"""Only for printing: remove the hatch background colour (HATCHBACKGROUNDCOLOR, prints solid black with
monochrome.ctb) from every tile hatch; give the layout without a plot style table monochrome.ctb.
Nothing else: same patterns, scales, boundaries, dims, shower and glass."""
import sys, ezdxf
src, dst = sys.argv[1:3]
d = ezdxf.readfile(src); n = 0
for lay in [d.modelspace()] + [b for b in d.blocks if not b.is_any_layout]:
    for h in lay.query('HATCH'):
        if h.xdata and 'HATCHBACKGROUNDCOLOR' in h.xdata.data:
            h.discard_xdata('HATCHBACKGROUNDCOLOR'); n += 1
print('background removed', n)
for l in d.layouts:
    if l.name != 'Model' and not l.dxf_layout.dxf.get('current_style_sheet'):
        l.dxf_layout.dxf.current_style_sheet = 'monochrome.ctb'; print('ctb set', l.name)
d.saveas(dst)
