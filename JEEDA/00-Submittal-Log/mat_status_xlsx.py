import sys, os
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.drawing.image import Image as XImg
from PIL import Image
IMG = sys.argv[1]; OUT = sys.argv[2]
R = True   # red text
rows = [
 ('H', 'المعماري'),
 ('جبس أرضي', 'معتمده ماعدا شبك الفاصل بين المعجون', '', [], False),
 ('جبس أول', 'معتمده ماعدا شبك الفاصل بين المعجون', '', [], False),
 ('سيراميك الأرضيات (أرضي & أول)', 'غير معتمد', '', [], R),
 ('سيراميك حوائط الحمامات الأرضي', 'متبقي اعتماد التروبيه & الزوايا في الحمامات', '', [], R),
 ('سيراميك حوائط الحمامات الأول', 'متبقي اعتماد التروبيه & الزوايا في الحمامات', '', [], R),
 ('سيراميك الخارجي (السطح - الحوش)', 'متبقي اعتماد التروبيه & الرابر (ماده فاصل التمدد)', '', [], R),
 ('الأنترلوك + البلدوره', 'غير معتمد', '', [], R),
 ('طاسه الشاور', 'غير معتمد', '', [], R),
 ('الرابر فوم & السيلانت لفواصل التمدد', 'غير معتمد', '', [], R),
 ('الوزرات الـ20 سم والـ10 سم', 'غير معتمد', '', [], R),
 ('اللوفر (ألومنيوم)', 'غير معتمد', '', [], R),
 ('باب الأفراد الخارجي', 'غير معتمد', '', [], R),
 ('باب الكراج', 'غير معتمد', '', [], R),
 ('الشبابيك الألومنيوم', 'غير معتمد', '01 شباك للمجلس و03 شباك للحمامات', [], R),
 ('سيراميك الخارجي', 'مطلوب اعتماد التروبيه & الرابر (ماده فاصل التمدد) & الوزر الـ20 سم', '', [], R),
 ('رخام السلم الخارجي', 'غير معتمد', '', [], R),
 ('هاندريل السلم', 'غير معتمد', '', [], R),
 ('أغطيه المناور (حديد مطلي)', 'غير معتمد', '', [], R),
 ('H', 'الميكانيكا'),
 ('المراوح الشفط مع الدكت المرن', 'متوقف على الشكل المروحة', '75, 150, 300 CFM', [4, 5, 6, 7], False),
 ('السخانات محتاج أكثر من مورد مع الداتا شيت للاعتماد من الاستشاري وان السخانات تكون أفقية',
  'اتوردت في فيلا العرض وتم الموافقة على التوريد، باقي ورقيات الاعتماد مثلاً زي شهادة ساسو، سابقة أعمال للمشاريع إسكان، شهادة الزكاة والمنشأة الصناعية',
  '30, 50, 80, 100 لتر تكون', [0], False),
 ('صفايات المطر مع قالب تكون ستانليس موردين', 'تم التوريد الألومنيوم، الاعتمادات باقي شهادة ساسو',
  'أبعاد الصفاية تكون 20*20 و15*15 سم - 3 بوصة و2 بوصة', [1], False),
 ('أداة مطرقة مياه', 'باقي التوريد والاعتمادات الورقية', 'نص بوصة', [2], False),
 ('الأغطية الخارجية Heavy duty', 'باقي مورد والاعتمادات', 'أبعاد الصفاية 75*75 سم', [3], False),
 ('H', 'الكهرباء'),
 ('cable cad 6', '', '', [], False),
]
wb = Workbook(); ws = wb.active; ws.title = 'المواد غير المعتمدة'; ws.sheet_view.rightToLeft = True
thin = Side(style='thin', color='000000'); B = Border(left=thin, right=thin, top=thin, bottom=thin)
peach = PatternFill('solid', fgColor='FCE4D6')
C = Alignment(horizontal='center', vertical='center', wrap_text=True)
hdr = ['الرقم التسلسلي في الـ LOG', 'البند', 'اعتماد المواد', 'ملاحظات', 'صور / مرفق']
widths = [16, 42, 40, 30, 34]
for i, (h, w) in enumerate(zip(hdr, widths), 1):
    c = ws.cell(1, i, h); c.font = Font(bold=True, size=12); c.fill = peach; c.alignment = C; c.border = B
    ws.column_dimensions[chr(64 + i)].width = w
ws.row_dimensions[1].height = 28
ws.freeze_panes = 'A2'
r = 2
for row in rows:
    if row[0] == 'H':
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=5)
        for col in range(1, 6):
            ws.cell(r, col).fill = peach; ws.cell(r, col).border = B
        c = ws.cell(r, 2, row[1]); c.font = Font(bold=True, size=12); c.alignment = C
        ws.row_dimensions[r].height = 22; r += 1; continue
    item, status, notes, imgs, red = row
    vals = ['', item, status, notes, '']
    for col, v in enumerate(vals, 1):
        c = ws.cell(r, col, v or None); c.alignment = C; c.border = B
        c.font = Font(bold=True, size=11, color='FF0000' if (col == 3 and red) else '000000')
    lines = max(len(item) // 38, len(status) // 34, len(notes) // 26) + 1
    h = max(30, 16 * lines + 8)
    if imgs: h = max(h, 75)
    ws.row_dimensions[r].height = h
    # pictures
    x_off = 4
    for k in imgs:
        p = os.path.join(IMG, f'img-{k:03d}.png'); im = Image.open(p)
        tgt_h = 80 if len(imgs) == 1 else 44
        sc = tgt_h / im.height
        xi = XImg(p); xi.width = int(im.width * sc); xi.height = int(im.height * sc)
        if len(imgs) > 1 and k in imgs[2:]:
            pass
        ws.add_image(xi, f'E{r}')
    if len(imgs) > 1:   # lay 4 pictures in 2x2 grid using offsets
        from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, AnchorMarker
        from openpyxl.drawing.xdr import XDRPositiveSize2D
        from openpyxl.utils.units import pixels_to_EMU
        pics = ws._images[-len(imgs):]
        for j, xi in enumerate(pics):
            colx = (j % 2) * 120 + 6; rowy = (j // 2) * 50 + 3
            mk = AnchorMarker(col=4, colOff=pixels_to_EMU(colx), row=r - 1, rowOff=pixels_to_EMU(rowy))
            xi.anchor = OneCellAnchor(_from=mk, ext=XDRPositiveSize2D(pixels_to_EMU(xi.width), pixels_to_EMU(xi.height)))
        ws.row_dimensions[r].height = 80
    elif imgs:
        from openpyxl.drawing.spreadsheet_drawing import OneCellAnchor, AnchorMarker
        from openpyxl.drawing.xdr import XDRPositiveSize2D
        from openpyxl.utils.units import pixels_to_EMU
        xi = ws._images[-1]
        mk = AnchorMarker(col=4, colOff=pixels_to_EMU(70), row=r - 1, rowOff=pixels_to_EMU(12))
        xi.anchor = OneCellAnchor(_from=mk, ext=XDRPositiveSize2D(pixels_to_EMU(xi.width), pixels_to_EMU(xi.height)))
        ws.row_dimensions[r].height = max(ws.row_dimensions[r].height, 85)
    r += 1
ws.print_options.horizontalCentered = True
ws.page_setup.orientation = 'portrait'; ws.page_setup.paperSize = ws.PAPERSIZE_A4
ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_title_rows = '1:1'
wb.save(OUT); print('saved', r - 2, 'rows')
