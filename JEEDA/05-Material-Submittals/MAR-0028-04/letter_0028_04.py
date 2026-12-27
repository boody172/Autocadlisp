# Response letter to consultant comments on R-482-JA-MAR-ARC-0028-03 (Starproof GT 120) -> Rev 04
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
HERE = os.path.dirname(os.path.abspath(__file__))
LOGO_SRC = os.path.join(HERE, '..', 'form_logos.png')
LOGO = os.path.join(HERE, 'logos_bw.png')
if os.path.exists(LOGO_SRC):
    from PIL import Image
    Image.open(LOGO_SRC).convert('L').save(LOGO)
BLANK = '__________'
d = Document()
s = d.sections[0]; s.page_height, s.page_width = Cm(29.7), Cm(21.0)
s.left_margin = s.right_margin = Cm(2.0); s.top_margin = Cm(1.5); s.bottom_margin = Cm(1.5)
st = d.styles['Normal']; st.font.name = 'Arial'; st.font.size = Pt(10); st.font.color.rgb = RGBColor(0, 0, 0)
st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Arial')
def p(text='', bold=False, size=10, align=None, after=4, italic=False):
    para = d.add_paragraph(); para.paragraph_format.space_after = Pt(after)
    if align: para.alignment = align
    r = para.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    return para
def borders(tbl):
    tblPr = tbl._tbl.tblPr; b = OxmlElement('w:tblBorders')
    for e in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        x = OxmlElement(f'w:{e}'); x.set(qn('w:val'), 'single'); x.set(qn('w:sz'), '6'); x.set(qn('w:color'), '000000'); b.append(x)
    tblPr.append(b)
    lay = OxmlElement('w:tblLayout'); lay.set(qn('w:type'), 'fixed'); tblPr.append(lay)
def widths(tbl, ws):
    grid = tbl._tbl.tblGrid
    for gc, wv in zip(grid.findall(qn('w:gridCol')), ws): gc.set(qn('w:w'), str(int(wv.twips if hasattr(wv,'twips') else wv/635)))
    for row in tbl.rows:
        for c, wv in zip(row.cells, ws): c.width = wv
def cell(c, text, bold=False, size=9, align=None):
    c.text = ''; para = c.paragraphs[0]; para.paragraph_format.space_after = Pt(0)
    if align: para.alignment = align
    for i, line in enumerate(text.split('\n')):
        if i: para = c.add_paragraph(); para.paragraph_format.space_after = Pt(0)
        r = para.add_run(line); r.bold = bold; r.font.size = Pt(size)
if os.path.exists(LOGO):
    d.add_picture(LOGO, width=Cm(15.0)); d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
p('LETTER – RESPONSE TO CONSULTANT COMMENTS', bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=8)
hdr = [('Project', 'RT0001 - JEEDA PROJECT'), ('Client', 'GULF REAL ESTATE CO'),
       ('To (Consultant)', 'Ahmed Al-Mousa Engineering Consulting'), ('Contractor', 'Athl Alkhaleejia Co'),
       ('Sub Contractor', 'RAWAT ALTASMEM Contracting Company'),
       ('Our Ref', 'R-482-JA-MAR-ARC-0028-04'), ('Your Ref', 'R-482-JA-MAR-ARC-0028-03 (Status C – Revise & Resubmit, 9-Nov-2026)'),
       ('Date', '27-Dec-2026')]
t = d.add_table(rows=len(hdr), cols=2); borders(t); t.alignment = WD_TABLE_ALIGNMENT.CENTER
widths(t, [Cm(4.0), Cm(13.0)])
for i, (a, b) in enumerate(hdr):
    cell(t.cell(i, 0), a, bold=True); cell(t.cell(i, 1), b, bold=(a == 'Our Ref'))

p('', after=2)
p('Subject: Material Submittal – Star-Proof GT 120 Non-Woven Geotextile – Resubmission (Rev 04)', bold=True, after=8)
p('Dear Sir,', after=6)
p('With reference to your comment on the above submittal (Rev 03), please find below our response. '
  'The submittal is resubmitted as Rev 04 for your review and approval.', after=8)
t = d.add_table(rows=2, cols=3); borders(t)
w = [Cm(1.2), Cm(6.3), Cm(9.5)]
for j, h in enumerate(['No.', 'Consultant Comment (Rev 03)', 'Contractor Response (Rev 04)']):
    cell(t.cell(0, j), h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
cell(t.cell(1, 0), '1', align=WD_ALIGN_PARAGRAPH.CENTER)
cell(t.cell(1, 1), '"Geotextile mass per unit area is too low and below minimum requirement as a separation and protection layer."')
cell(t.cell(1, 2),
     'Noted. The product proposed in this submittal is Starproof GT 120, as stated on the Rev 03 cover sheet. '
     'The technical data sheet attached to Rev 03 was for Starproof GT 80 (80 g/m²) and was included by mistake.\n'
     'In Rev 04 it is replaced by the manufacturer\'s technical data sheet for Starproof GT 120:\n'
     '• Mass per unit area: 120 g/m² (ASTM D 5261 / EN ISO 9864)\n'
     '• Thickness: 1.10 mm (ASTM D 5199 / EN ISO 9863-1)\n'
     '• Puncture strength (CBR): 750 N (ASTM D 6241 / EN ISO 12236)\n'
     '• Tensile strength: 4.50 kN/m (ASTM D 4595)\n'
     '• Opening size O95: 106 microns (ASTM D 4751)\n'
     f'Specification requirement: Section {BLANK}, minimum mass per unit area {BLANK} g/m².')
widths(t, w)
p('', after=2)
p('Attachments:', bold=True, after=2)
for a in ['1. Material Submittal cover sheet – R-482-JA-MAR-ARC-0028-04.',
          '2. Manufacturer\'s Technical Data Sheet – Starproof GT 120 Non-Woven Geotextile (Star Technologies).',
          '3. Copy of Rev 03 with consultant comments (for reference).']:
    p(a, after=1)
p('', after=4)
p('We trust the above is in order and look forward to your approval.', after=10)
p('Best regards,', after=14)
t = d.add_table(rows=3, cols=3); borders(t); widths(t, [Cm(7.0), Cm(5.5), Cm(4.5)])
for j, h in enumerate(['For Main Contractor', 'Signature', 'Date']):
    cell(t.cell(0, j), h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for i, nm in enumerate(['Eng. Mohamed Ibrahim', 'Project Manager (Shaaban Mohamed)'], 1):
    cell(t.cell(i, 0), nm); cell(t.cell(i, 1), ''); cell(t.cell(i, 2), '')
    t.rows[i].height = Cm(1.2)

# ---- Page 2: contractor's technical data summary (taken unchanged from the manufacturer TDS) ----
from docx.enum.text import WD_BREAK
d.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
p('ATTACHMENT – TECHNICAL DATA SUMMARY / COMPLIANCE STATEMENT', bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=4)
p('Prepared by the Contractor from the manufacturer\'s Technical Data Sheet: Starproof GT 120 Non-Woven Geotextile '
  '(Star Technologies), Revision A, dated 01.09.2022. Values are copied unchanged; the manufacturer\'s TDS is attached for reference.',
  size=9, italic=True, after=8)
hdr = [('Project', 'RT0001 - JEEDA PROJECT'), ('Submittal', 'R-482-JA-MAR-ARC-0028-04'),
       ('Product', 'Starproof GT 120 – Non-Woven Geotextile (polyester, needle punched, calendared)'),
       ('Manufacturer / Supplier', 'Star Technologies / Star'), ('Use', 'Separation and protection layer – All Project'),
       ('Specification Section', BLANK)]
t = d.add_table(rows=len(hdr), cols=2); borders(t); widths(t, [Cm(4.5), Cm(12.5)])
for i, (a, b) in enumerate(hdr): cell(t.cell(i, 0), a, bold=True); cell(t.cell(i, 1), b)
p('', after=4)
rows = [('Mass / Unit Area', 'ASTM D 5261 / EN ISO 9864', 'g/m²', '120'),
        ('Thickness', 'ASTM D 5199 / EN ISO 9863-1', 'mm', '1.10'),
        ('Tensile Strength', 'ASTM D 4595', 'kN/m', '4.50'),
        ('Tensile Elongation', 'ASTM D 4595', '%', '>50'),
        ('Puncture Strength (CBR)', 'ASTM D 6241 / EN ISO 12236', 'N', '750'),
        ('Opening Size (O95)', 'ASTM D 4751', 'microns', '106'),
        ('Permittivity', 'ASTM D 4491', 's⁻¹', '2.0'),
        ('Flow Rate – 5 cm Head', 'EN ISO 11058', 'l/m²/s', '95'),
        ('Roll Width', '–', 'm', '3.0'), ('Roll Length', '–', 'm', '100'), ('Roll Area', '–', 'm²', '300')]
t = d.add_table(rows=len(rows) + 1, cols=6); borders(t)
widths(t, [Cm(3.9), Cm(4.0), Cm(1.6), Cm(2.0), Cm(3.0), Cm(2.5)])
for j, h in enumerate(['Parameter', 'Test Method', 'Unit', 'GT 120 (TDS)', 'Spec Requirement', 'Complies']):
    cell(t.cell(0, j), h, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)
for i, r in enumerate(rows, 1):
    for j, v in enumerate(r): cell(t.cell(i, j), v, align=(WD_ALIGN_PARAGRAPH.CENTER if j >= 2 else None))
    cell(t.cell(i, 4), ''); cell(t.cell(i, 5), '')
p('', after=4)
p('Note: "Spec Requirement" and "Complies" columns to be completed from the project specification section above.', size=8, italic=True, after=2)

out = os.path.join(HERE, 'R-482-JA-MAR-ARC-0028-04_Response_Letter.docx')
d.save(out); print('saved', out)
