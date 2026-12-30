"""Roof U-value calculation Rev.01 for submittal R-482-JA-DS-ARC-0015 (answers consultant comment, code C)."""
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
import os
OUT = os.path.dirname(os.path.abspath(__file__))

RSE, RSI = 0.04, 0.10          # ISO 6946 surface resistances (Rse; Rsi heat flow upward - conservative)
# name, density, k, thickness m, note-mark
L = [('Ceramic tiles (FF10, 400x400)', '2000', 1.20, 0.012, ''),
     ('Cement mortar + sand bed', '-', 1.01, 0.080, ''),
     ('Lightweight sloped concrete 2500 psi (avg.)', '-', 1.70, 0.070, '(1)'),
     ('Geotextile GT 120 (120 g/m2)', '-', 0.07, 0.002, ''),
     ('Spray PU foam STARPROOF PU-44 (avg.)', '48', 0.021, 0.080, ''),
     ('Waterproofing coating 2 x 250 micron', '-', None, 0.0005, '(2)'),
     ('Reinforced concrete roof slab', '-', 1.70, 0.150, '(3)')]
rows = []
for n, d, k, t, m in L:
    r = round(t / k + 1e-9, 3) if k else 0.0
    rows.append((n, d, k, t, r, m))
RT = RSE + RSI + sum(r[4] for r in rows)
U = 1 / RT
if __name__ == '__main__':
    print('R layers:', [(r[0][:20], r[4]) for r in rows]); print('Rt=%.4f U=%.4f' % (RT, U))

doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
sec = doc.sections[0]; sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
sec.left_margin = sec.right_margin = Cm(2.0); sec.top_margin = sec.bottom_margin = Cm(1.8)
def P(txt='', b=False, sz=None, al=None, after=4):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = b
    if sz: r.font.size = Pt(sz)
    if al: p.alignment = al
    p.paragraph_format.space_after = Pt(after); return p
P('DATE: ____ / 12 / 2026', True, al=WD_ALIGN_PARAGRAPH.RIGHT, after=0)
P('Ref: Star/CS-086/26 - Rev.01', True, al=WD_ALIGN_PARAGRAPH.RIGHT, after=10)
P('Subject: U-Value Calculation for STARPROOF PU-44 Polyurethane Roof Insulation System (80 mm average)', True, 12, after=6)
for a, b in (('Project Name', 'JEEDA PROJECT - Villas (RT0001)'), ('Consultant', 'Ahmed Al-Mousa Engineering Consulting'),
             ('Main Contractor', 'Athl Alkhaleejia Co'), ('Contractor', 'Rawat Altasmem Contracting'),
             ('Submittal', 'R-482-JA-DS-ARC-0015 - Revision 01')):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(1)
    r = p.add_run(a + ': '); r.bold = True; p.add_run(b)
P('', after=2)
P('1. ASSEMBLY & MATERIAL DETAILS', True, after=3)
for s in ('Product: STARPROOF PU-44 spray-applied polyurethane foam insulation.',
          'Foam density: 48 kg/m3 and compressive strength 0.33 MPa (test report GFC-103). Contract minimum density 40 kg/m3 (BOQ Div. 07, item 3).',
          'Insulation thickness: 80 mm average (0.080 m) as per BOQ Div. 07, item 3. (The 60 mm in Rev.00 was the test specimen dimension, not the applied thickness.)',
          'Thermal conductivity of insulation: 0.021 W/m.K.',
          'Roof build-up as per BOQ Div. 07 item 3, Div. 09 item 3 and the roof tiles shop drawing (top to bottom).',
          'Method: R = thickness / thermal conductivity for each layer; surface resistances Rse = 0.04 and Rsi = 0.10 m2.K/W (ISO 6946); U = 1 / R total.'):
    p = doc.add_paragraph(s, style='List Bullet'); p.paragraph_format.space_after = Pt(1)
P('', after=2)
P('2. COMPLETE ROOF ASSEMBLY THERMAL CALCULATION TABLE', True, after=3)
t = doc.add_table(rows=1, cols=6); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
hd = ('Sr.#', 'Layer (outside to inside)', 'Density (kg/m3)', 'Thermal conductivity k (W/m.K)', 'Thickness (cm)', 'Thermal resistance R (m2.K/W)')
for c, h in zip(t.rows[0].cells, hd):
    c.text = ''; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(9)
def row(vals, bold=False):
    cs = t.add_row().cells
    for i, (c, v) in enumerate(zip(cs, vals)):
        c.text = ''; r = c.paragraphs[0].add_run(v); r.bold = bold; r.font.size = Pt(9.5)
        if i != 1: c.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    return cs
row(('1', 'External surface resistance (Rse)', '-', '-', '-', '%.3f' % RSE))
for i, (n, d, k, tt, r, m) in enumerate(rows, 2):
    row((str(i), n + (' ' + m if m else ''), d, ('%.3f' % k).rstrip('0').rstrip('.') if k else '-',
         ('%.2f' % (tt * 100)).rstrip('0').rstrip('.'), '%.3f' % r if k else 'neglected'))
row((str(len(rows) + 2), 'Ceiling finishes (gypsum board ceiling / paint) (4)', '-', '-', '-', 'neglected'))
row((str(len(rows) + 3), 'Internal surface resistance (Rsi)', '-', '-', '-', '%.3f' % RSI))
cs = row(('', 'Total thermal resistance of ROOF assembly (R total)', '', '', '', '%.3f' % RT), True)
t.autofit = False
from docx.oxml.ns import qn
for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), (1.0, 6.4, 2.0, 2.6, 1.8, 3.2)): gc.set(qn('w:w'), str(int(w * 567)))
for rw in t.rows:
    for w, cell in zip((1.0, 6.4, 2.0, 2.6, 1.8, 3.2), rw.cells): cell.width = Cm(w)
P('', after=2)
P('Notes:', True, after=1)
for s in ('(1) Sloped concrete: average 70 mm (min. 30 mm at drains) per BOQ. k taken = 1.70 W/m.K (normal-weight concrete value) as a conservative upper bound until the lightweight mix data is confirmed; a lower k only reduces U.',
          '(2) Waterproofing coating (total 0.5 mm) is listed for completeness; its thermal resistance is negligible.',
          '(3) Slab thickness 150 mm to be confirmed with the approved structural roof drawing; 160 mm would change U by less than 0.001.',
          '(4) Suspended gypsum board ceiling, its air cavity and paint are excluded (conservative).'):
    P(s, sz=9, after=1)
P('', after=2)
P('3. CALCULATION', True, after=3)
P('R insulation = 0.080 m / 0.021 W/m.K = %.3f m2.K/W' % rows[4][4], after=1)
P('R total = ' + ' + '.join(['%.3f' % RSE] + ['%.3f' % r[4] for r in rows if r[2]] + ['%.3f' % RSI]) + ' = %.3f m2.K/W' % RT, after=1)
P('U = 1 / R total = 1 / %.3f = %.4f W/m2.K' % (RT, U), True, after=8)
P('4. CALCULATION RESULT', True, after=3)
P('Calculated roof U-value = %.3f W/m2.K' % U, True, 12, after=18)
P('Authorized Signature & Stamp:', True, after=30)
P('______________________________', after=0)
doc.save(os.path.join(OUT, 'R-482-JA-DS-ARC-0015-01_Roof_U-Value_Calculation.docx'))
