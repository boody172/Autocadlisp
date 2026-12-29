"""Only printing settings: every layout plots with mono-grey.ctb (all colours black, ACI 254 = the tile hatch
background colour at 25% = light grey). The drawing itself is not touched (hatch background 254 kept)."""
import sys, ezdxf
src, dst = sys.argv[1:3]
d = ezdxf.readfile(src)
bg = sum(1 for h in d.modelspace().query('HATCH') if h.xdata and 'HATCHBACKGROUNDCOLOR' in h.xdata.data)
print('tile hatches with background 254 kept:', bg)
for l in d.layouts:
    if l.name != 'Model':
        l.dxf_layout.dxf.current_style_sheet = 'mono-grey.ctb'; print('ctb', l.name, '-> mono-grey.ctb')
d.saveas(dst)
