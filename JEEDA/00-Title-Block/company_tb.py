"""Company title block (JEEDA / Rawat Alam Al Tasmem) for paper space - built from the original SD title block.
usage: add_company_tb(doc, layout, (x0, y0, x1, y1), fields, logo_dir)
fields: dwg_no, title, dwg_type, date, notes (list of str), issue ('approval' ...)
"""
import json, os
from PIL import Image
_here = os.path.dirname(os.path.abspath(__file__))
TB = json.load(open(os.path.join(_here, 'company_tb.json')))
SKIP = {'3EEC', '3EED', '3EEE', '3EEF', '3EF0', '3EF1', '3EF2', '3EF3', '3EF4', '3EF5', '3EF6', '3EF7', '3EF8', '3EF9'} | \
       {'%X' % i for i in range(0x3EFA, 0x3F1B)}
BX0, BY0, BX1, BY1 = 139.45, 53.40, 143.73, 80.13
LOGOS = {'developer': 'LOGO_DEVELOPER.png', 'consultant': 'LOGO_CONSULTANT.png', 'contractor': 'LOGO_CONTRACTOR.png'}


def add_company_tb(doc, sp, box, fields, logo_dir, style='AR', bold='ARB'):
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / (BX1 - BX0), (y1 - y0) / (BY1 - BY0))
    ox = x0 + ((x1 - x0) - (BX1 - BX0) * s) / 2
    P = lambda x, y: (ox + (x - BX0) * s, y0 + (y - BY0) * s)
    if 'TTLB' not in doc.layers:
        doc.layers.add('TTLB', color=7, lineweight=35)
    sp.add_lwpolyline([P(BX0, BY0), P(BX1, BY0), P(BX1, BY1), P(BX0, BY1)], close=True, dxfattribs={'layer': 'TTLB'})
    for xa, ya, xb, yb, lw in TB['lines']:
        sp.add_line(P(xa, ya), P(xb, yb), dxfattribs={'layer': 'TTLB'})
    for pts, closed, lw in TB['plines']:
        sp.add_lwpolyline([P(*p) for p in pts], close=closed, dxfattribs={'layer': 'TTLB'})
    rep = {'3EDF': fields.get('dwg_no'), '3F1D': fields.get('dwg_type'), '5342': fields.get('date'),
           '3EE6': '{\\LMain CONTRACTOR}', '3F1C': '{\\LDRAWING TYPE}'}
    if fields.get('project'): rep['156B4'] = fields['project']
    if fields.get('drawn_by'): rep['3EE0'] = fields['drawn_by']
    for t in TB['mtext']:
        if t['h'] in SKIP:
            continue
        txt = rep.get(t['h']) or t['text']
        ch = t['ch'] * (1.45 if t['ch'] < 0.075 else 1.0)
        if t['h'] == '3EDF':
            ch = 0.17
        if t['h'] == '156B4':
            ch = 0.19
        e = sp.add_mtext(txt, dxfattribs={'layer': 'TTLB', 'style': bold if t['ch'] > 0.14 else style,
                                          'char_height': ch * s, 'attachment_point': t['att']})
        e.set_location(P(t['x'], t['y']))
    # issue status tick (For Approval)
    h = sp.add_hatch(color=7, dxfattribs={'layer': 'TTLB'})
    h.paths.add_polyline_path([P(141.27, 63.24), P(141.39, 63.24), P(141.39, 63.35), P(141.27, 63.35)], is_closed=True)
    # title
    e = sp.add_mtext(fields.get('title', ''), dxfattribs={'layer': 'TTLB', 'style': bold, 'char_height': 0.12 * s,
                                                         'width': 3.5 * s, 'attachment_point': 5})
    e.set_location(P(141.95, 54.83))
    # notes
    notes = fields.get('notes') or []
    if notes:
        e = sp.add_mtext('{\\LNOTES:}\\P' + '\\P'.join(notes), dxfattribs={
            'layer': 'TTLB', 'style': style, 'char_height': 0.13 * s, 'width': 3.85 * s, 'attachment_point': 1})
        e.set_location(P(139.62, 79.85))
    # logos (IMAGE, file next to the DXF)
    doc.set_raster_variables(frame=0, quality=1, units='none')
    LBL = {'developer': 61.48, 'consultant': 59.23, 'contractor': 57.59}
    for key, (a, b, c, d_) in TB['logos'].items():
        d_ = min(d_, LBL[key] - 0.16)
        fn = LOGOS[key]
        w_px, h_px = Image.open(os.path.join(logo_dir, fn)).size
        bw, bh = (c - a) * s, (d_ - b) * s
        k = min(bw / w_px, bh / h_px)
        iw, ih = w_px * k, h_px * k
        idef = doc.add_image_def(filename=fn, size_in_pixel=(w_px, h_px))
        ins = P(a, b)
        sp.add_image(idef, insert=(ins[0] + (bw - iw) / 2, ins[1] + (bh - ih) / 2), size_in_units=(iw, ih),
                     dxfattribs={'layer': 'TTLB'})
    return s
