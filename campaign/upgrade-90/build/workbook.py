"""python3 workbook.py   Builds the calendar and analytics workbook from records/*.csv."""
import csv, os, datetime as dt, render
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.chart import LineChart, Reference
R = render.HERE + '/../records/'; OUT = render.OUT + '/Content-Calendar'; os.makedirs(OUT, exist_ok=True)
rows = lambda f: list(csv.DictReader(open(R + f, encoding='utf-8-sig')))
NAVY, IV, YEL = PatternFill('solid', fgColor='1E2A3A'), PatternFill('solid', fgColor='F6F1E7'), PatternFill('solid', fgColor='FFF9D6')
F = lambda **k: Font(name='Arial', size=k.pop('size', 10), **k); thin = Border(bottom=Side(style='thin', color='E6DCCB')); W = Alignment(wrap_text=True, vertical='top')
wb = Workbook()
def head(ws, r, names, widths):
    for c, (n, w) in enumerate(zip(names, widths), 1):
        x = ws.cell(r, c, n); x.font = F(bold=True, color='FFFFFF'); x.fill = NAVY; x.alignment = Alignment(wrap_text=True, vertical='center'); ws.column_dimensions[L(c)].width = w
    ws.row_dimensions[r].height = 44
def put(ws, r, c, v, fmt=None, inp=False, bold=False):
    x = ws.cell(r, c, v); x.font = F(color='0000FF' if inp else '000000', bold=bold); x.alignment = W; x.border = thin
    if inp: x.fill = YEL
    if fmt: x.number_format = fmt
    return x
# How to use
ws = wb.active; ws.title = 'Start here'; ws.column_dimensions['A'].width = 110
for i, t in enumerate(['The Flavor of Inks: 90-day calendar and tracker', 'Yellow cells with blue text are for you. Everything else is worked out for you.', '1. Calendar: the plan for all 90 days. Change the Status when a day is approved or posted.',
    '2. Results: one row for each carousel and one for each Reel. Seven days after posting, copy the numbers from Instagram Insights into the yellow cells.', '3. Weekly review: fills itself in from Results. You only type followers, bio clicks, sales and your notes.', '4. Monthly review: shows which topics and formats people save and share most.', '5. Tests: what to try, one thing at a time.',
    '6. Old post audit: the scores of the 90 earlier carousels.', 'The line marked EXAMPLE in Results shows how to fill a row. The numbers in it are made up, and it is not counted anywhere.', 'Rates are divided by reach, not by followers. An empty rate means there is no reach yet.', 'Nothing in this file is scheduled. Scores are Claude\'s own judgement, not results from your audience.'], 1):
    c = ws.cell(i, 1, t); c.font = F(size=16 if i == 1 else 11, bold=i == 1); c.alignment = W; ws.row_dimensions[i].height = 30 if i == 1 else 32
# Calendar
cal = rows('calendar.csv'); ws = wb.create_sheet('Calendar'); names = list(cal[0]); wd = [6, 12, 9, 20, 34, 18, 38, 8, 24, 32, 32, 32, 24, 36, 26, 14, 26, 18, 18, 11, 10, 22]
head(ws, 1, names, wd)
for r, d in enumerate(cal, 2):
    for c, n in enumerate(names, 1):
        v = d[n]
        if n in ('Day', 'Slides'): v = int(v)
        elif n == 'Quality score': v = float(v)
        elif n == 'Date': v = dt.date.fromisoformat(v)
        put(ws, r, c, v or None, 'd mmm yyyy' if n == 'Date' else '0.0' if n == 'Quality score' else None, inp=n == 'Status')
ws.freeze_panes = 'D2'; ws.auto_filter.ref = f'A1:{L(len(names))}91'
dv = DataValidation(type='list', formula1="Tests!$H$2:$H$6"); ws.add_data_validation(dv); dv.add('V2:V91')
# Results
ws = wb.create_sheet('Results'); N = ['Day', 'Type', 'Planned date', 'Category', 'Format', 'Hook', 'Date posted', 'Reach', 'Views', 'Likes', 'Comments', 'Shares', 'Saves', 'Profile visits', 'New follows', 'Reel length (s)', 'Avg watch (s)', 'Engagement rate', 'Share rate', 'Save rate', 'Follow rate', 'Profile visit rate', 'Hold rate', 'What did you learn?']
head(ws, 1, N, [9, 11, 13, 20, 18, 38, 13] + [10] * 10 + [12] * 6 + [34])
def rates(r):
    for c, f in zip('RSTUVW', (f'(J{r}+K{r}+L{r}+M{r})/H{r}', f'L{r}/H{r}', f'M{r}/H{r}', f'O{r}/H{r}', f'N{r}/H{r}', None)):
        put(ws, r, ord(c) - 64, f'=IF(N(H{r})=0,"",{f})' if f else f'=IF(OR(B{r}<>"Reel",N(P{r})=0,N(Q{r})=0),"",Q{r}/P{r})', '0.0%')
for c, v in enumerate(['EXAMPLE', 'Example', dt.date(2026, 12, 23), 'Gratitude', 'Emotional storytelling', 'Made-up numbers, not counted', dt.date(2026, 12, 23), 240, 310, 12, 2, 6, 9, 5, 1, 17.5, 6.2], 1): x = put(ws, 2, c, v, 'd mmm yyyy' if c in (3, 7) else None); x.fill = IV; x.font = F(italic=True, color='777777')
rates(2); ws['W2'] = '=IF(N(P2)=0,"",Q2/P2)'
import json; T = json.load(open('/tmp/work/reel_len.json')) if os.path.exists('/tmp/work/reel_len.json') else {}
r = 3
for i, d in enumerate(cal):
    for ty in ('Carousel', 'Reel'):
        put(ws, r, 1, f'=Calendar!A{i+2}'); put(ws, r, 2, ty); put(ws, r, 3, f'=Calendar!B{i+2}', 'd mmm yyyy'); put(ws, r, 4, f'=Calendar!D{i+2}'); put(ws, r, 5, f'=Calendar!F{i+2}'); put(ws, r, 6, f'=Calendar!G{i+2}')
        for c in range(7, 18): put(ws, r, c, None, 'd mmm yyyy' if c == 7 else '0.0' if c > 15 else '#,##0', inp=True)
        if ty == 'Reel' and str(d['Day']) in T: ws.cell(r, 16).value = T[str(d['Day'])]
        rates(r); put(ws, r, 24, None, inp=True); r += 1
E = r - 1; ws.freeze_panes = 'G3'; ws.auto_filter.ref = f'A1:X{E}'
rg = lambda c: f'Results!${c}$3:${c}${E}'
# Weekly
ws = wb.create_sheet('Weekly review'); head(ws, 1, ['Week', 'From', 'To', 'Posts published', 'Reach', 'Shares', 'Saves', 'Share rate', 'Save rate', 'New follows from posts', 'Followers on Sunday', 'Follower change', 'Bio link clicks', 'Journal sales (all)', 'Best post and why', 'Repeat', 'Drop', 'Next test'], [8, 13, 13, 11, 11, 10, 10, 10, 10, 12, 12, 12, 11, 12, 36, 24, 24, 24])
for w in range(13):
    r = w + 2; put(ws, r, 1, w + 1)
    put(ws, r, 2, dt.date(2026, 12, 23) if not w else f'=C{r-1}+1', 'd mmm yyyy'); put(ws, r, 3, f'=B{r}+{6 if w < 12 else 5}', 'd mmm yyyy'); cond = f'{rg("G")},">="&B{r},{rg("G")},"<="&C{r}'
    put(ws, r, 4, f'=COUNTIFS({cond})', '0')
    for c, s in zip((5, 6, 7, 10), 'HLMO'): put(ws, r, c, f'=SUMIFS({rg(s)},{cond})', '#,##0')
    put(ws, r, 8, f'=IF(E{r}=0,"",F{r}/E{r})', '0.0%'); put(ws, r, 9, f'=IF(E{r}=0,"",G{r}/E{r})', '0.0%'); put(ws, r, 11, None, '#,##0', True)
    put(ws, r, 12, '' if not w else f'=IF(OR(K{r}="",K{r-1}=""),"",K{r}-K{r-1})', '+#,##0;-#,##0;0')
    for c in range(13, 19): put(ws, r, c, None, inp=True)
ws.freeze_panes = 'B2'
ch = LineChart(); ch.title = 'Reach by week'; ch.height = 7.5; ch.width = 20; ch.add_data(Reference(ws, min_col=5, min_row=1, max_row=14), titles_from_data=True); ch.set_categories(Reference(ws, min_col=1, min_row=2, max_row=14)); ch.legend = None; ch.roundedCorners = False; ch.title.overlay = False; ch.x_axis.title = 'Week'; ch.x_axis.title.overlay = False; ch.x_axis.delete = False; ch.y_axis.delete = False; ch.series[0].graphicalProperties.line.solidFill = '1E2A3A'; ws.add_chart(ch, 'B17')
# Monthly
ws = wb.create_sheet('Monthly review'); ws['A1'] = 'Count from'; ws['B1'] = dt.date(2026, 12, 23); ws['C1'] = 'to'; ws['D1'] = dt.date(2027, 3, 22); ws['E1'] = 'Change the two yellow dates to look at one month.'
for a in ('A1', 'C1', 'E1'): ws[a].font = F()
for a in ('B1', 'D1'): ws[a].font = F(color='0000FF'); ws[a].fill = YEL; ws[a].number_format = 'd mmm yyyy'
def table(r0, name, col, items):
    head(ws, r0, [name, 'Posts published', 'Reach', 'Reach per post', 'Share rate', 'Save rate', 'New follows', 'Enough to judge?'], [26, 14, 14, 14, 46, 12, 12, 24]); ws.column_dimensions['E'].width = 14
    for k, it in enumerate(items):
        r = r0 + 1 + k; put(ws, r, 1, it); cond = f'{rg(col)},A{r},{rg("G")},">="&$B$1,{rg("G")},"<="&$D$1'; put(ws, r, 2, f'=COUNTIFS({cond})', '0'); put(ws, r, 3, f'=SUMIFS({rg("H")},{cond})', '#,##0'); put(ws, r, 4, f'=IF(B{r}=0,"",C{r}/B{r})', '#,##0')
        for c, s in ((5, 'L'), (6, 'M')): put(ws, r, c, f'=IF(C{r}=0,"",SUMIFS({rg(s)},{cond})/C{r})', '0.0%')
        put(ws, r, 7, f'=SUMIFS({rg("O")},{cond})', '#,##0'); put(ws, r, 8, f'=IF(B{r}<5,"Not yet",IF(C{r}<100,"Reach too low","Yes"))')
    return r0 + len(items) + 3
r = table(3, 'Topic', 'D', sorted({d['Category'] for d in cal})); r = table(r, 'Format', 'E', sorted({d['Format'] for d in cal})); r = table(r, 'Type', 'B', ['Carousel', 'Reel'])
for q in ('Best five posts, and the first line of each', 'Worst five posts, and what they share', 'One thing to stop', 'One thing to start', 'What to test next month'):
    put(ws, r, 1, q, bold=True); ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=8); put(ws, r, 2, None, inp=True); ws.row_dimensions[r].height = 40; r += 1
# Tests
ws = wb.create_sheet('Tests'); head(ws, 1, ['Weeks', 'Test', 'A', 'B', 'Decide by', 'Result', 'Next step', 'Status list'], [10, 20, 30, 30, 28, 28, 28, 28])
for r, t in enumerate([('1 to 2', 'Posting time', '6 PM India', '8 PM India', 'Reach after 24 hours'), ('3 to 4', 'Hook', 'A statement', 'A question', 'Hold rate'), ('5 to 6', 'Topic', 'Family questions', 'Self-discovery', 'Share rate'), ('7 to 8', 'Reel length', 'Under 16 seconds', 'Over 18 seconds', 'Hold rate and reach'), ('9 to 10', 'Cover', 'Full painting', 'Painting with paper', 'Saves'), ('11', 'Carousel length', '6 slides', '8 slides', 'Save rate'), ('12', 'Call to action', 'Save this', 'Send this', 'Shares and saves'), ('13', 'Journal posts', 'Look inside', 'Teaches something', 'Profile visits, bio clicks')], 2):
    for c, v in enumerate(t, 1): put(ws, r, c, v)
    put(ws, r, 6, None, inp=True); put(ws, r, 7, None, inp=True)
for r, s in enumerate(('Ready, waiting for approval', 'Approved', 'Scheduled', 'Posted', 'Skip'), 2): put(ws, r, 8, s)
# Audit
au = rows('audit_90_old_posts.csv'); ws = wb.create_sheet('Old post audit'); names = list(au[0]); head(ws, 1, names, [6, 12, 22, 20, 36, 50] + [11] * 15 + [22, 12, 40, 40, 50])
for r, d in enumerate(au, 2):
    for c, n in enumerate(names, 1):
        v = d[n]; num = False
        try: v = float(v); num = True
        except ValueError: pass
        if n == 'Day': v = int(v)
        if n == 'Date': v = dt.date.fromisoformat(d[n])
        put(ws, r, c, v, 'd mmm yyyy' if n == 'Date' else '0.0' if num and n != 'Day' else None)
o = names.index('Overall') + 1; a = names.index('Content originality') + 1
put(ws, 92, 5, 'Average', bold=True)
for c in range(a, o + 1): put(ws, 92, c, f'=AVERAGE({L(c)}2:{L(c)}91)', '0.0', bold=True)
ws.freeze_panes = 'F2'; ws.auto_filter.ref = f'A1:{L(len(names))}91'
for ws in wb: ws.sheet_view.showGridLines = False; ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(OUT + '/TFOI_90-Day_Calendar_and_Tracker.xlsx')
