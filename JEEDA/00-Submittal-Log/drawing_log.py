import sys, json
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import FormulaRule
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
OUT = sys.argv[1]
DATA = json.load(open(sys.argv[2]))
wb = Workbook(); ws = wb.active; ws.title = 'Drawing Log'
thin = Side(style='thin', color='999999'); B = Border(left=thin, right=thin, top=thin, bottom=thin)
H = ['No.', 'Discipline', 'Villa Type', 'Drawing Title', 'Drawing No.', 'Rev.', 'Consultant Ref.', 'Submitted On',
     'Reply On', 'Code', 'Status', 'Consultant Comments (summary)', 'Next Action', 'Remarks']
W = [6, 11, 9, 46, 30, 6, 28, 13, 13, 7, 24, 44, 40, 28]
ws.merge_cells('A1:N1'); ws['A1'] = 'JEEDA VILLAS - HOFUF  |  SHOP DRAWINGS SUBMITTAL LOG (ARCHITECTURAL)'
ws['A1'].font = Font(bold=True, size=14, color='FFFFFF'); ws['A1'].fill = PatternFill('solid', fgColor='1F3864')
ws['A1'].alignment = Alignment(horizontal='center', vertical='center'); ws.row_dimensions[1].height = 26
ws.merge_cells('A2:N2'); ws['A2'] = 'Contractor: Rawat Alam Al Tasmem  |  Consultant: Ahmed Al-Mousa Eng. Consultants  |  Developer: Gulf Real Estate  |  Updated: 19-Dec-2026'
ws['A2'].alignment = Alignment(horizontal='center'); ws['A2'].font = Font(italic=True, size=10)
HR = 4
for j, (h, w) in enumerate(zip(H, W), 1):
    c = ws.cell(HR, j, h); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='2F5496')
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = B
    ws.column_dimensions[get_column_letter(j)].width = w
ws.row_dimensions[HR].height = 30
r = HR + 1
for i, row in enumerate(DATA, 1):
    vals = [i] + [row.get(k, '') for k in ['disc', 'type', 'title', 'no', 'rev', 'ref', 'sub', 'reply', 'code', 'status', 'comments', 'action', 'remarks']]
    for j, v in enumerate(vals, 1):
        c = ws.cell(r, j, v if v != '' else None); c.border = B
        c.alignment = Alignment(vertical='center', wrap_text=True, horizontal='center' if j in (1, 2, 3, 6, 8, 9, 10, 11) else 'left')
    r += 1
last = r - 1 + 30          # 30 spare rows for new entries
for rr in range(r, last + 1):
    ws.cell(rr, 1, f'=IF(D{rr}="","",ROW()-{HR})')
    for j in range(1, 15):
        ws.cell(rr, j).border = B
        ws.cell(rr, j).alignment = Alignment(vertical='center', wrap_text=True)
STAT = ['Approved', 'Approved as Noted', 'Rejected - Revise & Resubmit', 'Under Review', 'Ready to Submit', 'Not Submitted']
dv = DataValidation(type='list', formula1='"' + ','.join(STAT) + '"', allow_blank=True); ws.add_data_validation(dv)
dv.add(f'K{HR+1}:K{last}')
dvc = DataValidation(type='list', formula1='"A,B,C,D,-"', allow_blank=True); ws.add_data_validation(dvc); dvc.add(f'J{HR+1}:J{last}')
dvt = DataValidation(type='list', formula1='"A,B,A & B"', allow_blank=True); ws.add_data_validation(dvt); dvt.add(f'C{HR+1}:C{last}')
rng = f'A{HR+1}:N{last}'
for formula, light, strong in [('OR($K{r}="Approved",$K{r}="Approved as Noted")', 'C6EFCE', '00B050'),
                               ('$K{r}="Rejected - Revise & Resubmit"', 'FFC7CE', 'FF0000'),
                               ('$K{r}="Under Review"', 'FFE0B3', 'FF9900')]:
    f = formula.format(r=HR + 1)
    ws.conditional_formatting.add(f'K{HR+1}:K{last}', FormulaRule(formula=[f], fill=PatternFill('solid', fgColor=strong, bgColor=strong), font=Font(bold=True, color='FFFFFF'), stopIfTrue=True))
    ws.conditional_formatting.add(rng, FormulaRule(formula=[f], fill=PatternFill('solid', fgColor=light, bgColor=light)))
ws.freeze_panes = f'E{HR+1}'
ws.auto_filter.ref = f'A{HR}:N{last}'
ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
ws.sheet_properties.pageSetUpPr.fitToPage = True; ws.print_title_rows = f'{HR}:{HR}'
# ---- summary
s = wb.create_sheet('Summary')
s.column_dimensions['A'].width = 34; s.column_dimensions['B'].width = 12; s.column_dimensions['C'].width = 12; s.column_dimensions['D'].width = 12
s['A1'] = 'SUBMITTAL STATUS SUMMARY  (latest revision of each drawing counts once)'; s['A1'].font = Font(bold=True, size=13)
for j, h in enumerate(['Status', 'Villa A', 'Villa B', 'Total'], 1):
    c = s.cell(3, j, h); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='2F5496'); c.border = B
L = f"'Drawing Log'"
col = {'Approved': '00B050', 'Approved as Noted': '00B050', 'Rejected - Revise & Resubmit': 'FF0000', 'Under Review': 'FF9900'}
for i, st in enumerate(STAT + ['']):
    rr = 4 + i
    s.cell(rr, 1, st or 'TBC - status not filled yet').border = B
    for j, t in [(2, 'A'), (3, 'B')]:
        cl = get_column_letter(j)
        if st:
            fm = f'=COUNTIFS({L}!$K:$K,"{st}",{L}!$C:$C,"{t}",{L}!$O:$O,1)+COUNTIFS({L}!$K:$K,"{st}",{L}!$C:$C,"A & B",{L}!$O:$O,1)'
        else:
            fm = f'=COUNTIFS({L}!$C:$C,"{t}",{L}!$O:$O,1)+COUNTIFS({L}!$C:$C,"A & B",{L}!$O:$O,1)-SUM({cl}4:{cl}{rr-1})'
        s.cell(rr, j, fm).border = B
    s.cell(rr, 4, f'=COUNTIFS({L}!$K:$K,"{st}",{L}!$O:$O,1)' if st else f'=COUNTIF({L}!$O:$O,1)-SUM(D4:D{rr-1})').border = B
    if st in col:
        s.cell(rr, 1).fill = PatternFill('solid', fgColor=col[st]); s.cell(rr, 1).font = Font(bold=True, color='FFFFFF')
rr = 5 + len(STAT)
s.cell(rr, 1, 'TOTAL DRAWINGS').font = Font(bold=True)
for j in (2, 3, 4):
    cl = get_column_letter(j); s.cell(rr, j, f'=SUM({cl}4:{cl}{rr-1})').font = Font(bold=True)
s.cell(rr + 2, 1, 'REMAINING (not approved yet)').font = Font(bold=True, color='C00000')
s.cell(rr + 2, 4, f'=D{rr}-D4-D5').font = Font(bold=True, color='C00000')
s.cell(rr + 3, 1, 'Approval progress')
s.cell(rr + 3, 4, f'=IF(D{rr}=0,0,(D4+D5)/D{rr})').number_format = '0%'
s.cell(rr + 5, 1, 'Colours:  green = approved (A / B)   red = rejected (C)   orange = under review').font = Font(italic=True)
s.cell(rr + 6, 1, 'الألوان: أخضر = معتمد   أحمر = مرفوض   برتقالي = قيد المراجعة').font = Font(italic=True)
# helper column O: 1 if this row is the latest revision of its drawing title + type
ws.cell(HR, 15, 'Latest?').font = Font(bold=True, color='808080'); ws.column_dimensions['O'].width = 8; ws.column_dimensions['O'].hidden = True
for rr2 in range(HR + 1, last + 1):
    ws.cell(rr2, 15, f'=IF(D{rr2}="","",IF(COUNTIFS(D{rr2+1}:D${last},D{rr2},C{rr2+1}:C${last},C{rr2})=0,1,0))')
    ws.cell(rr2, 15).font = Font(color='808080')

# ---- material approvals sheet
mt = wb.create_sheet('Material Approvals', 1)
MH = ['No.', 'Priority', 'Material / Item', 'Tender Ref.', 'Specification (as per tender / shop dwg)', 'Supplier', 'Submitted On',
      'Reply On', 'Code', 'Status', 'Needed On Site Before', 'Remarks']
MW = [6, 12, 34, 12, 46, 24, 13, 13, 7, 24, 30, 34]
mt.merge_cells('A1:L1'); mt['A1'] = 'JEEDA VILLAS - HOFUF  |  MATERIAL APPROVALS LOG (تعميد المواد)'
mt['A1'].font = Font(bold=True, size=14, color='FFFFFF'); mt['A1'].fill = PatternFill('solid', fgColor='1F3864')
mt['A1'].alignment = Alignment(horizontal='center', vertical='center'); mt.row_dimensions[1].height = 26
mt.merge_cells('A2:L2'); mt['A2'] = 'Priority: 1-URGENT = needed before / with plaster   2-NEXT = with floor tiling   3-FINISHING = final stage   |  Updated: 19-Dec-2026'
mt['A2'].alignment = Alignment(horizontal='center'); mt['A2'].font = Font(italic=True, size=10)
for j, (h, w) in enumerate(zip(MH, MW), 1):
    c = mt.cell(4, j, h); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='2F5496')
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True); c.border = B
    mt.column_dimensions[get_column_letter(j)].width = w
MAT = json.load(open(sys.argv[3]))
r = 5
for i, m_ in enumerate(MAT, 1):
    vals = [i, m_['prio'], m_['item'], m_.get('ref', ''), m_.get('spec', ''), m_.get('supplier', ''), '', '', m_.get('code', ''),
            m_['status'], m_.get('before', ''), m_.get('remarks', '')]
    for j, v in enumerate(vals, 1):
        c = mt.cell(r, j, v); c.border = B
        c.alignment = Alignment(vertical='center', wrap_text=True, horizontal='center' if j in (1, 2, 4, 7, 8, 9, 10) else 'left')
    r += 1
mlast = r - 1 + 20
for rr in range(r, mlast + 1):
    mt.cell(rr, 1, f'=IF(C{rr}="","",ROW()-4)')
    for j in range(1, 13):
        mt.cell(rr, j).border = B
dvm = DataValidation(type='list', formula1='"' + ','.join(STAT[:4] + ['Not Submitted']) + '"', allow_blank=True); mt.add_data_validation(dvm); dvm.add(f'J5:J{mlast}')
dvp = DataValidation(type='list', formula1='"1-URGENT,2-NEXT,3-FINISHING,DONE"', allow_blank=True); mt.add_data_validation(dvp); dvp.add(f'B5:B{mlast}')
dvc2 = DataValidation(type='list', formula1='"A,B,C,D,-"', allow_blank=True); mt.add_data_validation(dvc2); dvc2.add(f'I5:I{mlast}')
for formula, light, strong in [('OR($J5="Approved",$J5="Approved as Noted")', 'C6EFCE', '00B050'),
                               ('$J5="Rejected - Revise & Resubmit"', 'FFC7CE', 'FF0000'),
                               ('$J5="Under Review"', 'FFE0B3', 'FF9900')]:
    mt.conditional_formatting.add(f'J5:J{mlast}', FormulaRule(formula=[formula], fill=PatternFill('solid', fgColor=strong, bgColor=strong), font=Font(bold=True, color='FFFFFF'), stopIfTrue=True))
    mt.conditional_formatting.add(f'A5:L{mlast}', FormulaRule(formula=[formula], fill=PatternFill('solid', fgColor=light, bgColor=light)))
mt.conditional_formatting.add(f'B5:B{mlast}', FormulaRule(formula=['$B5="1-URGENT"'], font=Font(bold=True, color='C00000')))
mt.freeze_panes = 'D5'; mt.auto_filter.ref = f'A4:L{mlast}'
mt.page_setup.orientation = 'landscape'; mt.sheet_properties.pageSetUpPr.fitToPage = True; mt.page_setup.fitToHeight = 0
# materials summary
y0 = s.max_row + 3
s.cell(y0, 1, 'MATERIAL APPROVALS').font = Font(bold=True, size=13)
for j, h in enumerate(['Status', '', '', 'Count'], 1):
    if h:
        c = s.cell(y0 + 1, j, h); c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='2F5496')
ML = "'Material Approvals'"
for i, st in enumerate(STAT[:4] + ['Not Submitted']):
    rr = y0 + 2 + i
    s.cell(rr, 1, st).border = B
    s.cell(rr, 4, f'=COUNTIF({ML}!$J:$J,"{st}")').border = B
    if st in col:
        s.cell(rr, 1).fill = PatternFill('solid', fgColor=col[st]); s.cell(rr, 1).font = Font(bold=True, color='FFFFFF')
rr = y0 + 7
s.cell(rr, 1, 'TOTAL MATERIALS').font = Font(bold=True); s.cell(rr, 4, f'=SUM(D{y0+2}:D{y0+6})').font = Font(bold=True)
s.cell(rr + 1, 1, 'REMAINING TO APPROVE').font = Font(bold=True, color='C00000')
s.cell(rr + 1, 4, f'=D{rr}-D{y0+2}-D{y0+3}').font = Font(bold=True, color='C00000')
s.cell(rr + 2, 1, 'URGENT remaining (1-URGENT)').font = Font(bold=True, color='C00000')
s.cell(rr + 2, 4, f'=COUNTIFS({ML}!$B:$B,"1-URGENT",{ML}!$J:$J,"<>Approved",{ML}!$J:$J,"<>Approved as Noted")').font = Font(bold=True, color='C00000')

wb.save(OUT); print('saved', len(DATA), len(MAT))
