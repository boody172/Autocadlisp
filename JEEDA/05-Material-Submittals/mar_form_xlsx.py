# Material submittal cover sheet (page 1 of R-482-JA-MAR-ARC-0037-00) -> Excel
import sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.drawing.image import Image as XImg
from openpyxl.worksheet.page import PageMargins
HERE = os.path.dirname(os.path.abspath(__file__))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'R-482-JA-MAR-ARC-0037-00_Form.xlsx')
NO, YES = '\u2610', '\u2612'
wb = Workbook(); ws = wb.active; ws.title = 'MAR 0037-00'
ws.sheet_view.showGridLines = False
W = {'A': 17, 'B': 2.5, 'C': 16, 'D': 14, 'E': 9, 'F': 26, 'G': 19, 'H': 8, 'I': 8, 'J': 20}
for k, v in W.items(): ws.column_dimensions[k].width = v
thin = Side(style='thin'); B = Border(left=thin, right=thin, top=thin, bottom=thin)
F = 'Arial'
def box(r1, c1, r2, c2):
    for r in range(r1, r2 + 1):
        for c in range(c1, c2 + 1):
            ws.cell(r, c).border = B
def put(ref, val, bold=False, size=9, h='left', v='center', italic=False, wrap=True, merge=None):
    if merge:
        ws.merge_cells(merge)
        r1c1, r2c2 = merge.split(':')
        a, b = ws[r1c1], ws[r2c2]
        box(a.row, a.column, b.row, b.column)
    c = ws[ref]; c.value = val
    c.font = Font(name=F, size=size, bold=bold, italic=italic)
    c.alignment = Alignment(horizontal=h, vertical=v, wrap_text=wrap)
    if not merge: c.border = B
    return c
r = 1
ws.row_dimensions[1].height = 62
lg = os.path.join(HERE, 'form_logos.png')
if os.path.exists(lg):
    im = XImg(lg); sc = 960 / im.width; im.width = 960; im.height = int(im.height * sc); ws.add_image(im, 'A1')
box(1, 1, 1, 10)
# header block
hdr = [('Project', 'RT0001 - JEEDA PROJECT', None, None),
       ('Client', 'GULF REAL ESTATE CO', 'Correspondence Ref', 'R-482-JA-MAR-ARC-0037-00'),
       ('Consultant', 'Ahmed Al-Mousa Engineering Consulting', 'Revision', '00'),
       ('Contractor', 'Athl Alkhaleejia Co', 'Date:', '4-Nov-2026'),
       ('Sup Contractor', 'RAWAT ALTASMEM  Contracting Company', None, '')]
for i, (lab, val, lab2, val2) in enumerate(hdr):
    r = 2 + i; ws.row_dimensions[r].height = 18
    put(f'A{r}', lab, bold=True); put(f'B{r}', ':', bold=True, h='center')
    if i == 0:
        put(f'C{r}', val, bold=True, merge=f'C{r}:G{r}')
        put(f'H{r}', 'MATERIAL SUBMITTAL', bold=True, size=10, h='center', merge=f'H{r}:J{r}')
    elif lab2 is None:
        put(f'C{r}', val, bold=True, merge=f'C{r}:G{r}'); put(f'H{r}', val2, merge=f'H{r}:J{r}')
    else:
        put(f'C{r}', val, bold=True, merge=f'C{r}:F{r}'); put(f'G{r}', lab2)
        put(f'H{r}', val2, bold=(i == 1), h='center', merge=f'H{r}:J{r}')
# table head
put('A7', 'Sr. No.', bold=True, h='center', merge='A7:B8')
put('C7', 'Documents', bold=True, h='center', merge='C7:D8')
put('E7', 'Description', bold=True, h='center', merge='E7:G8')
put('H7', 'Copies', bold=True, h='center', merge='H7:I7')
put('H8', 'Hard', bold=True, h='center'); put('I8', 'Soft', bold=True, h='center')
put('J7', 'Remarks', bold=True, h='center', merge='J7:J8')
ws.row_dimensions[9].height = 45
put('A9', '', merge='A9:B9'); put('C9', 'R-482-JA-MAR-ARC-0037-00', bold=True, size=8, h='center', merge='C9:D9')
put('E9', 'Jawdah Access Panel Auto 60X60', bold=True, size=10, merge='E9:G9')
put('H9', 1, h='center'); put('I9', 0, h='center'); put('J9', '')
for r, lab, val in [(10, 'Manufacturer :', 'Jawdah'), (11, 'Supplier/Subcontractor :', 'Jawdah'),
                    (12, 'Location / Area of Use :', 'All Project')]:
    put(f'A{r}', '', merge=f'A{r}:B{r}'); put(f'C{r}', lab, size=10, h='right', merge=f'C{r}:D{r}')
    put(f'E{r}', val, bold=True, size=10, merge=f'E{r}:G{r}'); put(f'H{r}', ''); put(f'I{r}', ''); put(f'J{r}', '')
r = 13
put(f'A{r}', '', merge=f'A{r}:B{r}'); put(f'C{r}', '', merge=f'C{r}:D{r}')
put(f'E{r}', 'Attachments:', bold=True, italic=True, merge=f'E{r}:G{r}'); put(f'H{r}', ''); put(f'I{r}', ''); put(f'J{r}', '')
att = ['TECHINCAL LITERATURE / TECHNICAL DATA SHEET', 'METHOD STATEMENT', 'RELATED DRAWINGS',
       'TEST REPORT / TEST CERTIFICATE', 'SAMPLE', 'OTHERS:', 'Installation Manual, Maintenance Manual and etc.']
for i, t in enumerate(att):
    r = 14 + i
    put(f'A{r}', '', merge=f'A{r}:B{r}'); put(f'C{r}', '', merge=f'C{r}:D{r}')
    put(f'E{r}', NO + ' Check', size=8, h='center'); put(f'F{r}', t, size=8, italic=(i == 6), bold=(i == 6), merge=f'F{r}:G{r}')
    put(f'H{r}', ''); put(f'I{r}', ''); put(f'J{r}', '')
r = 21; put(f'A{r}', '', merge=f'A{r}:B{r}'); put(f'C{r}', '', merge=f'C{r}:D{r}'); put(f'E{r}', ''); put(f'F{r}', '', merge=f'F{r}:G{r}'); put(f'H{r}', ''); put(f'I{r}', ''); put(f'J{r}', '')
def row_items(r, items):   # items: (col_ref_range, text)
    for rng, t in items:
        a = rng.split(':')[0]
        put(a, t, size=8, merge=rng if ':' in rng else None)
ws.row_dimensions[22].height = 22
put('A22', 'Discipline', size=9, v='top', merge='A22:B22')
row_items(22, [('C22:D22', YES + ' ARCHITECTURAL'), ('E22:F22', NO + ' STRUCTURAL'), ('G22', NO + ' MECHANICAL'),
               ('H22:I22', NO + ' ELECTRICAL'), ('J22', NO + ' OTHERS')])
put('A23', 'Relevant Specification Section:', merge='A23:E23'); put('F23', '', merge='F23:J23')
put('A24', 'THIS SUBMITTAL INTEDED FOR', size=8, merge='A24:E24')
row_items(24, [('F24', YES + ' APPROVAL'), ('G24:H24', NO + ' INFORMATION'), ('I24:J24', NO + ' RECORDS')])
put('A25', 'for Main Contractor', bold=True, merge='A25:J25')
for r, nm, dt in [(26, 'Eng. Mohamed Ibrahim', '4/11/2026'), (27, 'Project Manager ( Mahmoud ElShahawy)', '4/11/2026')]:
    ws.row_dimensions[r].height = 26
    put(f'A{r}', 'Name:', merge=f'A{r}:B{r}'); put(f'C{r}', nm, bold=True, italic=True, merge=f'C{r}:F{r}')
    put(f'G{r}', 'Signature:'); put(f'H{r}', '', merge=f'H{r}:I{r}'); put(f'J{r}', 'Date: ' + dt)
put('A28', 'For Consultant Use', bold=True, size=8, h='center', merge='A28:J28')
put('A29', 'Comments:', size=8, v='top', merge='A29:J29')
for r in range(30, 34): ws.row_dimensions[r].height = 20
put('A30', 'The submittal is poor of details. Submit all documents including full data sheet, test reports, '
           'and quality certifications including SASO.\nData about moisture / fire resistance is missing.',
    size=11, italic=True, v='top', merge='A30:J33')
def status(r, sel=None):
    lab = ['(A) Approved', '(B)Approved with Comments', '(C)Revised & Resubmit', '(D)Rejected']
    put(f'A{r}', 'Approval Status', size=8, merge=f'A{r}:B{r}')
    rr = [f'C{r}:D{r}', f'E{r}:F{r}', f'G{r}:H{r}', f'I{r}:J{r}']
    for i, (rng, t) in enumerate(zip(rr, lab)):
        put(rng.split(':')[0], (YES if sel == i else NO) + t, size=8, bold=(sel == i), merge=rng)
status(34, sel=2)
for r, nm, dt in [(35, 'Saleh Jassim', '5/11/2026'), (36, 'Project Manager (Maysara Khatmi)', '5/11/2026')]:
    ws.row_dimensions[r].height = 26
    put(f'A{r}', 'Name:', merge=f'A{r}:B{r}'); put(f'C{r}', nm, bold=True, italic=True, merge=f'C{r}:F{r}')
    put(f'G{r}', 'Signature:'); put(f'H{r}', '', merge=f'H{r}:I{r}'); put(f'J{r}', 'Date: ' + dt)
put('A37', 'For Client  / Comments', bold=True, size=8, h='center', merge='A37:J37')
put('A38', 'Comments:', size=8, v='top', merge='A38:J41')
for r in range(38, 42): ws.row_dimensions[r].height = 20
status(42)
put('A43', 'Name:', size=8, merge='A43:F43'); put('G43', 'Signature', size=8, merge='G43:I43'); put('J43', 'Date:', size=8)
ws.row_dimensions[44].height = 40
put('A44', 'Received Submittal: Consultant/Client', size=8, v='top', merge='A44:F44')
put('G44', 'Received Commented Copy: Contractor', size=8, v='top', merge='G44:J44')
# print setup: A4 portrait, fit to one page, black only
ws.print_area = 'A1:J44'
ws.page_setup.paperSize = ws.PAPERSIZE_A4; ws.page_setup.orientation = 'portrait'
ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 1; ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5)
ws.print_options.horizontalCentered = True
wb.save(out); print('saved', out)
