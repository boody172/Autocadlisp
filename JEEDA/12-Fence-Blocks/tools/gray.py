"""Mono print: every line and text black; SOLID hatch fills keep their approved grey shade (lightened) so
walls read as grey and doors / text on them stay visible in black-and-white."""
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, ColorPolicy, LineweightPolicy, ImagePolicy
CFG = Configuration(image_policy=ImagePolicy.DISPLAY, background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR,
                    lineweight_policy=LineweightPolicy.ABSOLUTE, min_lineweight=0.13)
def _ov(entity, p):
    if entity.dxftype() == 'HATCH' and entity.dxf.solid_fill:
        c = p.color[1:7]; r, g, b = (int(c[i:i + 2], 16) / 255 for i in (0, 2, 4))
        lum = 0.3 * r + 0.59 * g + 0.11 * b
        v = int(255 * min(0.92, 0.45 + 0.5 * lum)); p.color = '#%02x%02x%02x' % (v, v, v)
    else:
        p.color = '#000000'
def setup(frontend):
    frontend.push_property_override_function(_ov); return frontend
