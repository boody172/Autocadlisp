"""Full resubmittal package R-482-JA-DS-ARC-0015-01 in Word: cover + lab report (original scan) + response + Star roof U-value calc Rev.01."""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import make_uvalue_r01 as C          # layer data / totals (single source)
H = os.path.dirname(os.path.abspath(__file__)); IMG = os.path.join(H, 'img')
doc = Document()
st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10)
st.paragraph_format.space_after = Pt(0)

def shade(cell, hexc='D9D9D9'):
    tcPr = cell._tc.get_or_add_tcPr(); s = OxmlElement('w:shd')
    s.set(qn('w:val'), 'clear'); s.set(qn('w:color'), 'auto'); s.set(qn('w:fill'), hexc); tcPr.append(s)
def widths(t, ws):
    t.autofit = False
    for gc, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), ws): gc.set(qn('w:w'), str(int(w * 567)))
    for r in t.rows:
        for c, w in zip(r.cells, ws): c.width = Cm(w)
def put(cell, txt, b=False, sz=9, al=None, it=False):
    cell.text = ''; p = cell.paragraphs[0]; r = p.add_run(txt); r.bold = b; r.italic = it; r.font.size = Pt(sz)
    if al: p.alignment = al
    cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    return p
def P(txt='', b=False, sz=None, al=None, after=3, it=False):
    p = doc.add_paragraph(); r = p.add_run(txt); r.bold = b; r.italic = it
    if sz: r.font.size = Pt(sz)
    if al is not None: p.alignment = al
    p.paragraph_format.space_after = Pt(after); return p
def setup(sec, lr=1.5, tb=1.2):
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin = sec.right_margin = Cm(lr); sec.top_margin = sec.bottom_margin = Cm(tb)
    sec.header_distance = sec.footer_distance = Cm(0.6)
CB, CE = '\u2611', '\u2610'
L, R_, CTR = WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.RIGHT, WD_ALIGN_PARAGRAPH.CENTER

# ================= 1. COVER (contractor submittal form) =================
s1 = doc.sections[0]; setup(s1)
doc.add_picture(os.path.join(IMG, 'cover_logos.png'), width=Cm(18.0)); doc.paragraphs[-1].alignment = CTR
P('', after=2)
t = doc.add_table(rows=5, cols=4); t.style = 'Table Grid'; widths(t, (3.0, 6.8, 3.6, 4.6))
info = [('Project', 'RT0001 - JEEDA PROJECT', None, 'DOCUMENT SUBMITTAL'),
        ('Client', 'GULF REAL ESTATE CO', 'Correspondence Ref', 'R-482-JA-DS-ARC-0015-01'),
        ('Consultant', 'Ahmed Al-Mousa Engineering Consulting', 'Revision', '01'),
        ('Main Contractor', 'Athl Alkhaleejia Co', 'Date:', '___ - Dec - 2026'),
        ('Sup Contractor', 'RAWAT ALTASMEM Contracting Company', None, None)]
for r, (a, b, c, d) in zip(t.rows, info):
    put(r.cells[0], a, True); put(r.cells[1], b)
    if c is None and d:
        m = r.cells[2].merge(r.cells[3]); put(m, d, True, 12, CTR)
    elif c is None:
        m = r.cells[1].merge(r.cells[3]); put(m, b)
    else:
        put(r.cells[2], c, True); put(r.cells[3], d, c != 'Date:', 10, CTR)
P('', after=2)
t = doc.add_table(rows=3, cols=6); t.style = 'Table Grid'; widths(t, (1.4, 4.6, 7.0, 1.2, 1.2, 2.6))
for c, h in zip(t.rows[0].cells, ('Sr. No.', 'Documents', 'Description', 'Hard', 'Soft', 'Remarks')):
    put(c, h, True, 9, CTR); shade(c)
put(t.rows[1].cells[0], '1', al=CTR); put(t.rows[1].cells[1], 'R-482-JA-DS-ARC-0015-01', True, 9, CTR)
put(t.rows[1].cells[2], 'Compressive Strength of Foam Sample (Star Proof PU 44) Polyurethane Spray Foam (U-Value)', False, 9, CTR)
put(t.rows[1].cells[3], '1', al=CTR); put(t.rows[1].cells[4], '1', al=CTR); put(t.rows[1].cells[5], 'Resubmittal', al=CTR)
put(t.rows[2].cells[1], 'Location:', True, 9, CTR); put(t.rows[2].cells[2], 'All Project', True, 9, CTR)
P('', after=2)
t = doc.add_table(rows=1, cols=1); t.style = 'Table Grid'; widths(t, (18.0,))
c = t.rows[0].cells[0]; put(c, 'Attachments:', True)
for s in ('1. Response to Consultant Comments (Rev.00, dated 06-12-2026).',
          '2. Lab Test Report GFC-103 - Compressive Strength of Foam Sample (G.F.C Laboratories).',
          '3. U-Value Calculation for STARPROOF PU-44 Roof Insulation System - Ref. Star/CS-086/26 Rev.01.'):
    p = c.add_paragraph(); r = p.add_run(s); r.font.size = Pt(9)
P('', after=2)
t = doc.add_table(rows=4, cols=1); t.style = 'Table Grid'; widths(t, (18.0,))
put(t.rows[0].cells[0], 'Discipline:    %s ARCHITECTURAL      %s STRUCTURAL      %s MECHANICAL      %s ELECTRICAL      %s OTHERS' % (CB, CE, CE, CE, CE))
put(t.rows[1].cells[0], 'Relevant Specification Section:   Division 07 - Thermal & Moisture Protection (Roofing and Deck Insulation)')
put(t.rows[2].cells[0], 'THIS SUBMITTAL INTENDED FOR:    %s APPROVAL      %s INFORMATION      %s RECORDS' % (CB, CE, CE))
put(t.rows[3].cells[0], 'for Main Contractor', True); shade(t.rows[3].cells[0])
t = doc.add_table(rows=2, cols=4); t.style = 'Table Grid'; widths(t, (2.4, 7.6, 2.4, 5.6))
for r, n in zip(t.rows, ('Eng. Mohamed Shosha', 'Project Manager ( Mohamed Abdallah)')):
    put(r.cells[0], 'Name:'); put(r.cells[1], n, True, 9, it=True); put(r.cells[2], 'Signature:'); put(r.cells[3], '')
    r.height = Cm(0.9)
t = doc.add_table(rows=1, cols=1); t.style = 'Table Grid'; widths(t, (18.0,))
put(t.rows[0].cells[0], 'For Consultant Use', True, 9, CTR); shade(t.rows[0].cells[0])
def review_block(label):
    t = doc.add_table(rows=1, cols=1); t.style = 'Table Grid'; widths(t, (18.0,))
    put(t.rows[0].cells[0], 'Comments:', sz=8); t.rows[0].height = Cm(2.4)
    t = doc.add_table(rows=1, cols=1); t.style = 'Table Grid'; widths(t, (18.0,))
    put(t.rows[0].cells[0], 'Approval Status    %s (A) Approved      %s (B) Approved with Comments      %s (C) Revise & Resubmit      %s (D) Rejected' % ((CE,) * 4), sz=8.5)
    t = doc.add_table(rows=2 if label == 'c' else 1, cols=6); t.style = 'Table Grid'; widths(t, (1.6, 6.0, 1.9, 4.4, 1.3, 2.8))
    for r in t.rows:
        for i, s in ((0, 'Name:'), (2, 'Signature:'), (4, 'Date:')): put(r.cells[i], s, sz=8.5)
        r.height = Cm(0.8)
    if label == 'c': put(t.rows[1].cells[1], 'Project Manager (Maysara Khatmi)', True, 8.5, it=True)
review_block('c')
t = doc.add_table(rows=1, cols=1); t.style = 'Table Grid'; widths(t, (18.0,))
put(t.rows[0].cells[0], 'For Client / Comments', True, 9, CTR); shade(t.rows[0].cells[0])
review_block('k')
t = doc.add_table(rows=1, cols=2); t.style = 'Table Grid'; widths(t, (9.0, 9.0))
put(t.rows[0].cells[0], 'Received Submittal: Consultant/Client', sz=8.5); put(t.rows[0].cells[1], 'Received Commented Copy: Contractor', sz=8.5)

# ================= 2. RESPONSE TO COMMENTS =================
s2 = doc.add_section(WD_SECTION.NEW_PAGE); setup(s2)
doc.add_picture(os.path.join(IMG, 'cover_logos.png'), width=Cm(18.0)); doc.paragraphs[-1].alignment = CTR
P('', after=4)
P('RESPONSE TO CONSULTANT COMMENTS', True, 13, CTR, 2)
P('Submittal: R-482-JA-DS-ARC-0015  |  Rev.00 status: (C) Revise & Resubmit, 06-12-2026  |  This submission: Rev.01', sz=9, al=CTR, after=6)
P('Consultant comment: "Recheck all layers, complete missing ones, and rectify inaccurate values."', True, 10, after=6, it=True)
rs = [('1', 'Insulation thermal conductivity 0.018 (marked 0.021)', 'Revised to k = 0.021 W/m.K.'),
      ('2', 'Insulation thickness', 'Revised to 80 mm average as per BOQ Div. 07 item 3 (60 mm in Rev.00 was the test specimen dimension).'),
      ('3', 'Ceramic tiles thickness 1.4 cm (marked 1.2)', 'Revised to 1.2 cm (12 mm external tiles, BOQ Div. 09 item 3).'),
      ('4', 'Geotextile density 1800', 'Density removed; product stated as Geotextile GT 120 (120 g/m2).'),
      ('5', 'Foamed concrete / screed to falls - missing', 'Added: lightweight sloped concrete 2500 psi, average 70 mm (min. 30 mm), k = 1.70 W/m.K (conservative).'),
      ('6', 'Waterproofing membrane - no values', 'Stated as waterproofing coating 2 x 250 micron (BOQ); thermal resistance negligible.'),
      ('7', 'Roof slab thickness 15 cm', 'Kept 150 mm (conservative); 160 mm gives U = 0.237 W/m2.K.'),
      ('8', 'Plaster / putty & paint 0.5 cm', 'Ceiling is suspended gypsum board (BOQ Div. 09); ceiling finishes neglected (conservative). No blank rows remain.'),
      ('9', 'Surface (air) resistances', 'Rse = 0.04 and Rsi = 0.10 m2.K/W as per ISO 6946 (conductivity "0" removed).'),
      ('10', 'Table title "external walls"', 'Corrected to "ROOF assembly"; totals re-checked.'),
      ('11', 'Arabic letter (other project) attached in Rev.00', 'Removed from the submittal.')]
t = doc.add_table(rows=1, cols=3); t.style = 'Table Grid'; widths(t, (1.0, 6.5, 10.5))
for c, h in zip(t.rows[0].cells, ('No.', 'Comment / item', 'Action taken in Rev.01')): put(c, h, True, 9, CTR); shade(c)
for a, b, c_ in rs:
    cs = t.add_row().cells; put(cs[0], a, sz=9, al=CTR); put(cs[1], b, sz=9); put(cs[2], c_, sz=9)
P('', after=6)
P('Result: R total = %.3f m2.K/W  ->  U = %.3f W/m2.K (Rev.00: 0.271 W/m2.K).' % (C.RT, C.U), True, 10.5)

# ================= 3. LAB REPORT (original, unchanged) =================
s3 = doc.add_section(WD_SECTION.NEW_PAGE); setup(s3, 0.5, 0.5)
doc.add_picture(os.path.join(IMG, 'GFC-103_lab_report.jpg'), width=Cm(19.6)); doc.paragraphs[-1].alignment = CTR

# ================= 4. STAR ROOF U-VALUE CALC Rev.01 =================
s4 = doc.add_section(WD_SECTION.NEW_PAGE); setup(s4, 2.0, 4.6)
s4.top_margin = Cm(5.0); s4.bottom_margin = Cm(3.0)
for sec in (s4,):
    sec.header.is_linked_to_previous = False; sec.footer.is_linked_to_previous = False
    hp = sec.header.paragraphs[0]; hp.add_run().add_picture(os.path.join(IMG, 'star_head.png'), width=Cm(17.0))
    fp = sec.footer.paragraphs[0]; fp.add_run().add_picture(os.path.join(IMG, 'star_wave.png'), width=Cm(5.0))
for sec in (s1, s2, s3):   # keep earlier sections without the supplier letterhead
    pass
P('DATE: ___ . 12 . 2026,', True, al=R_, after=2)
P('Ref: Star/CS-086/26 - Rev.01', True, al=R_, after=10)
P('Subject: U-Value Calculation for STARPROOF PU-44 Polyurethane Roof Insulation System (80 mm average)', True, 12, after=6)
for a, b in (('Consultant', 'Ahmed Al-Mousa Engineering Consulting'), ('Project Name', 'JEEDA PROJECT'),
             ('Contractor', 'Rawat Altasmem Contracting')):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(3)
    r = p.add_run(a + ': '); r.bold = True; r.font.size = Pt(11); r2 = p.add_run(b); r2.bold = True; r2.font.size = Pt(11)
P('', after=2)
P('Based on the roof build-up of the project (BOQ Div. 07 item 3, Div. 09 item 3 and the roof tiles shop drawing), '
  'the calculated thermal transmittance is shown below. All layers are listed; layers of negligible thermal resistance are stated as such.', after=6)
P('1. ASSEMBLY & MATERIAL DETAILS:', True, after=3)
for s in ('Product: STARPROOF PU-44 spray-applied polyurethane foam insulation.',
          'Foam density: 48 kg/m3; compressive strength: 0.33 MPa (test report GFC-103). Contract minimum density 40 kg/m3.',
          'Insulation thickness: 80 mm average (0.080 m) as per BOQ.',
          'Thermal conductivity used for insulation: 0.021 W/m.K.',
          'Calculation method: R = thickness / thermal conductivity for material layers; Rse = 0.04, Rsi = 0.10 m2.K/W (ISO 6946); U = 1 / total R.'):
    p = doc.add_paragraph(s, style='List Bullet'); p.paragraph_format.space_after = Pt(2)
P('', after=4)
P('2. COMPLETE ROOF ASSEMBLY THERMAL CALCULATION TABLE:', True, after=4)
t = doc.add_table(rows=1, cols=6); t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
for c, h in zip(t.rows[0].cells, ('Sr.#', 'Layer (outside to inside)', 'Density (kg/m3)', 'Thermal conductivity k (W/m.K)', 'Thickness (cm)', 'Thermal resistance (m2.K/W)')):
    put(c, h, True, 9, CTR)
def row(v, b=False):
    cs = t.add_row().cells
    for i, (c, x) in enumerate(zip(cs, v)): put(c, x, b, 9.5, None if i == 1 else CTR)
row(('1', 'External surface resistance (Rse)', '-', '-', '-', '%.3f' % C.RSE))
for i, (n, d, k, tt, r, m) in enumerate(C.rows, 2):
    row((str(i), n + (' ' + m if m else ''), d, ('%.3f' % k).rstrip('0').rstrip('.') if k else '-',
         ('%.2f' % (tt * 100)).rstrip('0').rstrip('.'), '%.3f' % r if k else 'negligible'))
row((str(len(C.rows) + 2), 'Ceiling finishes (gypsum board ceiling / paint) (4)', '-', '-', '-', 'neglected'))
row((str(len(C.rows) + 3), 'Internal surface resistance (Rsi)', '-', '-', '-', '%.3f' % C.RSI))
cs = t.add_row().cells; m = cs[0].merge(cs[4]); put(m, 'Total thermal resistance of ROOF assembly (R VALUE)', True, 10, CTR); put(cs[5], '%.3f m2.K/W' % C.RT, True, 10, CTR)
widths(t, (1.1, 6.3, 2.0, 2.6, 1.8, 3.2))
P('', after=3)
for s in ('(1) Sloped concrete average 70 mm (min. 30 mm at drains); k = 1.70 W/m.K taken as a conservative upper bound.',
          '(2) Waterproofing coating, total 0.5 mm; thermal resistance negligible.',
          '(3) Roof slab taken 150 mm (conservative); a 160 mm slab gives U = 0.237 W/m2.K.',
          '(4) Suspended gypsum board ceiling, its air cavity and paint excluded (conservative).'):
    P(s, sz=8.5, after=1)
P('', after=6)
P('3. FORMULA & THERMAL PERFORMANCE BREAKDOWN', True, after=4)
P('\u2022  Insulation Layer Resistance Calculation:', True, after=2)
P('R insulation = 0.080 m / 0.021 W/m.K = %.3f m2.K/W' % C.rows[4][4], after=6)
P('\u2022  Total Roof Assembly Resistance:', True, after=2)
P('R total = ' + ' + '.join(['%.3f' % C.RSE] + ['%.3f' % r[4] for r in C.rows if r[2]] + ['%.3f' % C.RSI]) + ' = %.3f m2.K/W' % C.RT, after=6)
P('\u2022  Overall Thermal Transmittance (U-Value):', True, after=2)
P('U = 1 / R total = 1 / %.3f = %.4f W/m2.K' % (C.RT, C.U), after=10)
P('4. CALCULATION RESULT', True, after=4)
P('Calculated U-value: %.4f W/m2.K (approximately %.3f W/m2.K)' % (C.U, C.U), True, 11, after=40)
P('Authorized Signature & Stamp:', True, after=40)
P('Star Factory Company Ltd.')
out = os.path.join(H, 'R-482-JA-DS-ARC-0015-01_Resubmittal_Package.docx'); doc.save(out); print(out)
