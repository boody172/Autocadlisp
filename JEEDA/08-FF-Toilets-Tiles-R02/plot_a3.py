"""Step 3b: page setup of the 3 layouts -> A3 portrait, monochrome.ctb (black only), fit to paper, centred."""
import sys, ezdxf
d = ezdxf.readfile(sys.argv[1])
for n in sys.argv[3].split(';'):
    lo = d.layouts.get(n).dxf_layout.dxf
    lo.plot_configuration_file = 'DWG To PDF.pc3'
    lo.paper_size = 'ISO_full_bleed_A3_(297.00_x_420.00_MM)'
    lo.paper_width, lo.paper_height = 297.0, 420.0
    for a in ('left_margin', 'bottom_margin', 'right_margin', 'top_margin'): lo.set(a, 0.0)
    lo.current_style_sheet = 'monochrome.ctb'
    lo.plot_paper_units = 1                     # mm
    lo.plot_type = 1                            # extents: the whole sheet
    lo.standard_scale_type = 0                  # scaled to fit
    lo.scale_numerator, lo.scale_denominator = 1.0, 1.0
    lo.plot_layout_flags = (lo.plot_layout_flags | 4 | 16 | 32 | 128) & ~2   # centred, std scale, plot styles, lineweights
    print(n, lo.plot_type, lo.plot_rotation, lo.plot_window_corner_1 if lo.hasattr('plot_window_corner_1') else '', lo.plot_layout_flags)
d.saveas(sys.argv[2])
