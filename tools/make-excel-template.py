"""Run: python3 tools/make-excel-template.py   (needs: pip install openpyxl)
Builds samples/exam-template.xlsx: the Excel template for Admin → Exams → Upload JSON / Excel.
Example content = the original PL-300 format demo + True/False, match, order and an image-option question."""
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.worksheet.datavalidation import DataValidation

import os
REPO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '')
OUT = sys.argv[1] if len(sys.argv) > 1 else REPO + 'samples/exam-template.xlsx'
demo = json.load(open(REPO + 'samples/pl300-format-demo.json', encoding='utf-8'))
Q = {q['id']: q for q in demo['questions']}

NAVY, TEAL, PALE, NOTE = '1F3A5F', '1A9E9A', 'EEF6F6', 'FFF7E0'
F = 'Arial'
head_font = Font(name=F, bold=True, color='FFFFFF', size=10)
head_fill = PatternFill('solid', fgColor=NAVY)
body_font = Font(name=F, size=10)
wrap = Alignment(wrap_text=True, vertical='top')
thin = Side(style='thin', color='C9D3DD')
box = Border(left=thin, right=thin, top=thin, bottom=thin)
MAXROW = 500

wb = Workbook()

# ---------------- How to use ----------------
hw = wb.active; hw.title = 'How to use'
hw.sheet_view.showGridLines = False
hw.column_dimensions['A'].width = 3; hw.column_dimensions['B'].width = 22; hw.column_dimensions['C'].width = 105
def hline(r, a, b='', bold=False, size=10, color='000000', fill=None):
    hw.cell(r, 2, a).font = Font(name=F, bold=True if bold or b else False, size=size, color=color)
    hw.cell(r, 3, b).font = Font(name=F, size=size, color=color)
    for c in (2, 3):
        hw.cell(r, c).alignment = Alignment(wrap_text=bool(b), vertical='top')
        if fill: hw.cell(r, c).fill = PatternFill('solid', fgColor=fill)
r = 2
hline(r, 'Team Academy Exam Simulator – Excel template', size=14, bold=True, color=NAVY); r += 1
hline(r, '', 'Fill in the sheets, save as .xlsx, then upload it in Admin → Exams → Upload JSON / Excel. The example rows show every question type: replace them with your own.', color='444444'); r += 2
hline(r, 'Steps', bold=True, color=TEAL); r += 1
for a, b in [
    ('1. Exam Info', 'Fill the Value column (B). id: one word, no spaces, like pl300-mock-1.'),
    ('2. Domains', 'One row per skill area: key (one word, like prepare) and its name.'),
    ('3. Questions', 'One row per question: id, type, domain, text, options and answer, explanation.'),
    ('4. Answer Areas', 'Only for hotspot, drag and drop, Yes/No, order and match questions: one row per box, slot, tile, step, statement or pair, with the question id.'),
    ('5. Case Studies', 'One row per tab of a case study. Put its caseId in the caseStudy column of each question that uses it.'),
    ('6. Upload', 'The simulator checks the file and tells you the sheet and row of anything to fix. A new exam stays hidden until you click Publish.'),
]:
    hline(r, a, b); r += 1
r += 1
hline(r, 'Question types', bold=True, color=TEAL); r += 1
for a, b in [
    ('single', 'Options in Option A … Option H. answer = one letter, like B.'),
    ('multiple', 'Options in Option A … Option H. answer = the letters, like A, C.'),
    ('truefalse', 'answer = TRUE or FALSE. No options needed.'),
    ('hotspot', 'Answer Areas: one "box" row per drop-down. text = label, options = one per line (Alt+Enter), answer = the correct option, copied exactly.'),
    ('dragdrop (boxes)', 'Answer Areas: "slot" rows (text = box label, answer = the tile that belongs there). Add "tile" rows for the full list in your own order, or "distractor" rows for extra wrong tiles. reuse = TRUE if a tile may be used more than once.'),
    ('dragdrop (sequence)', 'Answer Areas: "step" rows = the right actions, in the correct order. "distractor" rows = the wrong actions. The list is mixed automatically so it does not give the order away.'),
    ('yesno', 'Answer Areas: one "statement" row per statement, answer = Yes or No.'),
    ('order', 'Answer Areas: "step" rows in the correct order (the student puts them in order).'),
    ('match', 'Answer Areas: "pair" rows (text = item, answer = its match). "distractor" rows = extra matches that fit nothing.'),
]:
    hline(r, a, b); r += 1
r += 1
hline(r, 'Text, tables, code, images', bold=True, color=TEAL); r += 1
for a, b in [
    ('New line', 'Press Alt+Enter inside a cell (Mac: Control+Option+Return). Line breaks are kept, so tables and code work.'),
    ('Table', 'Lines like  | Column | Value |  then  |---|---|  then one line per row (see question d4).'),
    ('Code', '```dax on its own line, then the code, then ``` on its own line (see question d8).'),
    ('Exhibit image', 'Upload the picture to the images folder on GitHub first, then write its path in the image column, like images/pl300/q1.png (see d1).'),
    ('Image options', 'optionImages column, one per line:  A: images/pl300/q5-a.png  (see i1).'),
    ('Explanation image', 'explanationImage column (and explanationImageAlt for its description).'),
    ('Copy exactly', 'Answers must match their option or tile word for word: same spaces and capital letters.'),
    ('Notes', 'Empty rows are skipped. A row whose first cell starts with # is a note and is skipped too.'),
]:
    hline(r, a, b); r += 1
r += 1
hline(r, 'Colours', bold=True, color=TEAL); r += 1
hline(r, 'Navy row', 'Column names. Do not rename them.'); r += 1
hline(r, 'White rows', 'Your content (the examples are there to replace).'); r += 1

# ---------------- helpers ----------------
def sheet(title, headers, widths, notes, freeze):
    ws = wb.create_sheet(title)
    for i, (h, w) in enumerate(zip(headers, widths), 1):
        c = ws.cell(1, i, h); c.font = head_font; c.fill = head_fill
        c.alignment = Alignment(vertical='center', wrap_text=True); c.border = box
        ws.column_dimensions[c.column_letter].width = w
        if h in notes:
            cm = Comment(notes[h], 'Team Academy'); cm.width = 320; cm.height = 120; c.comment = cm
    ws.row_dimensions[1].height = 22
    ws.freeze_panes = freeze
    for row in range(2, MAXROW + 1):
        for col in range(1, len(headers) + 1):
            c = ws.cell(row, col); c.number_format = '@'; c.font = body_font; c.alignment = wrap
    ws.auto_filter.ref = f'A1:{ws.cell(1, len(headers)).column_letter}1'
    return ws

def put(ws, row, values):
    for i, v in enumerate(values, 1):
        c = ws.cell(row, i, None if v in (None, '') else str(v)); c.border = box

def dv_list(ws, items, ref, allow_other=False):
    d = DataValidation(type='list', formula1='"' + ','.join(items) + '"', allow_blank=True)
    if allow_other: d.errorStyle = 'warning'
    d.error = 'Choose from the list.'; d.errorTitle = 'Not in the list'
    ws.add_data_validation(d); d.add(ref)

# ---------------- Exam Info ----------------
ei = wb.create_sheet('Exam Info')
for i, (h, w) in enumerate([('Field', 22), ('Value', 60), ('What to write', 80)], 1):
    c = ei.cell(1, i, h); c.font = head_font; c.fill = head_fill; c.border = box
    ei.column_dimensions[c.column_letter].width = w
ei.freeze_panes = 'A2'
info = [
    ('id', 'excel-template-demo', 'Required. One word: letters, numbers, dashes. Same id again = replaces that exam.'),
    ('title', 'Excel Template Demo – All Question Types', 'Required. Shown to students.'),
    ('category', 'Power BI', 'Groups exams on the student site.'),
    ('level', 'Associate', 'Optional, like Beginner, Associate, Expert.'),
    ('provider', 'Team Academy', 'Optional.'),
    ('description', 'Original example questions showing every question type. Replace them with your own.', 'Shown on the exam card.'),
    ('durationMinutes', '270', 'Time limit in minutes. 270 = 4 h 30 min.'),
    ('passingScore', '70', 'Pass mark in %, from 1 to 100.'),
    ('shuffleQuestions', 'FALSE', 'TRUE = new question order every attempt (case-study questions stay together at the end).'),
    ('shuffleOptions', 'TRUE', 'TRUE = options in a new order every attempt (fixedOrder on a question keeps its order).'),
    ('examOnly', 'TRUE', 'TRUE = timed exam only, no Practice mode.'),
    ('practiceOnly', 'FALSE', 'TRUE = practice only: no timer, each answer checked as you go. Not both TRUE.'),
    ('breaks', '', 'Optional. One per line: "after question, minutes", like 30, 10. Empty = no break.'),
    ('instructions', 'Answer every part of each question.\nCase study questions show the case beside the question.', 'Optional. One per line (Alt+Enter). Shown on the tutorial page.'),
]
for k, (a, b, c) in enumerate(info, 2):
    ei.cell(k, 1, a).font = Font(name=F, bold=True, size=10)
    v = ei.cell(k, 2, b or None); v.number_format = '@'; v.font = body_font; v.fill = PatternFill('solid', fgColor=NOTE)
    ei.cell(k, 3, c).font = Font(name=F, size=9, color='555555')
    for col in (1, 2, 3):
        ei.cell(k, col).alignment = wrap; ei.cell(k, col).border = box
dv_list(ei, ['TRUE', 'FALSE'], 'B10:B13')

# ---------------- Domains ----------------
dm = sheet('Domains', ['key', 'name'], [18, 50], {'key': 'One word, no spaces, like prepare. Use it in the domain column of the Questions sheet.'}, 'A2')
for k, (a, b) in enumerate(demo['domains'].items(), 2):
    put(dm, k, [a, b])

# ---------------- Questions ----------------
QH = ['id', 'type', 'domain', 'caseStudy', 'text', 'image', 'imageAlt'] + [f'Option {L}' for L in 'ABCDEFGH'] + \
     ['optionImages', 'answer', 'explanation', 'explanationImage', 'explanationImageAlt', 'fixedOrder', 'tilesTitle', 'slotsTitle', 'reuse']
QW = [8, 11, 11, 11, 60, 26, 20] + [26] * 8 + [26, 12, 50, 26, 20, 10, 14, 14, 8]
qn = {
    'id': 'Unique per question, like q1. Used to link Answer Areas rows.',
    'type': 'single, multiple, truefalse, hotspot, dragdrop, yesno, order or match.',
    'domain': 'A key from the Domains sheet.',
    'caseStudy': 'Only for case-study questions: the caseId from the Case Studies sheet.',
    'text': 'The question. Alt+Enter for a new line. Tables and ```code``` blocks need line breaks.',
    'image': 'Optional exhibit, like images/pl300/q1.png (upload the file to GitHub first).',
    'optionImages': 'Optional. One per line: A: images/pl300/q5-a.png',
    'answer': 'single: one letter (B). multiple: letters (A, C). truefalse: TRUE or FALSE. Other types: leave empty (use Answer Areas).',
    'explanation': 'Shown in Review answers after the exam is submitted.',
    'fixedOrder': 'TRUE = keep options in the written order (for "All of the above" etc.).',
    'tilesTitle': 'dragdrop only: heading of the list of items, like Join kinds. Default: Items / Actions.',
    'slotsTitle': 'dragdrop only: heading of the answer boxes. Default: Answer area.',
    'reuse': 'dragdrop only: TRUE if a tile may be used in more than one box.',
}
qs = sheet('Questions', QH, QW, qn, 'C2')
AH = ['questionId', 'part', 'text', 'options', 'answer']
aa = sheet('Answer Areas', AH, [12, 12, 70, 40, 40], {
    'questionId': 'The id of the question in the Questions sheet.',
    'part': 'box (hotspot) · slot, tile, distractor, step (dragdrop) · statement (yesno) · step (order) · pair, distractor (match)',
    'text': 'box: its label · slot: its label · tile/step/distractor: the item · statement: the statement · pair: the item',
    'options': 'box only: the drop-down options, one per line (Alt+Enter).',
    'answer': 'box: the correct option · slot: the tile that belongs there · statement: Yes or No · pair: the matching answer',
}, 'C2')
cs = sheet('Case Studies', ['caseId', 'caseTitle', 'sectionTitle', 'sectionText'], [14, 30, 26, 100], {
    'caseId': 'One word, like northwind. Repeat it on every row (tab) of the same case.',
    'sectionTitle': 'The tab name, like Overview or Requirements.',
    'sectionText': 'The tab content. Alt+Enter for new lines; tables work here too.',
}, 'A2')

qrow, arow = [2], [2]
def q_line(q, **kw):
    v = {h: '' for h in QH}
    v.update({'id': q['id'], 'type': q['type'], 'domain': q.get('domain', ''), 'caseStudy': q.get('caseStudy', ''),
              'text': q['text'], 'explanation': q.get('explanation', '')})
    v.update(kw)
    put(qs, qrow[0], [v[h] for h in QH]); qrow[0] += 1
def a_line(qid, part, text, options='', answer=''):
    put(aa, arow[0], [qid, part, text, options, answer]); arow[0] += 1
def opts(q):
    o = {f'Option {"ABCDEFGH"[i]}': t for i, t in enumerate(q['options'])}
    return o
def letters(a): return ', '.join(x.upper() for x in (a if isinstance(a, list) else [a]))

# d1: exhibit written with the image column instead of inside the text
d1 = dict(Q['d1']); d1['text'] = d1['text'].replace('\n\n![Exhibit: line chart of revenue by month](images/demo/line-chart.png)', '')
q_line(d1, image='images/demo/line-chart.png', imageAlt='Exhibit: line chart of revenue by month', answer=letters(Q['d1']['answer']), **opts(Q['d1']))
q_line(Q['d2'], answer=letters(Q['d2']['answer']), **opts(Q['d2']))
q_line({'id': 'i1', 'type': 'single', 'domain': 'visualize', 'text': 'Which visual shows each region\'s share of total revenue?',
        'explanation': 'A pie chart shows how each part contributes to a whole. Column charts compare values, line charts show a trend over time, and scatter charts show the relationship between two measures.'},
       **{'Option A': 'Chart A', 'Option B': 'Chart B', 'Option C': 'Chart C', 'Option D': 'Chart D'},
       optionImages='A: images/demo/column-chart.png\nB: images/demo/line-chart.png\nC: images/demo/pie-chart.png\nD: images/demo/scatter-chart.png',
       answer='C', explanationImage='images/demo/pie-chart.png', explanationImageAlt='Pie chart: share of revenue by region', fixedOrder='TRUE')
q_line({'id': 't1', 'type': 'truefalse', 'domain': 'prepare', 'text': 'Each step you apply in Power Query Editor is recorded in the M language.',
        'explanation': 'Power Query records every applied step as M code, which you can see in the Advanced Editor.'}, answer='TRUE')
for qid in ['d3', 'd4']:
    q = Q[qid]; q_line(q)
    for b in q['boxes']: a_line(qid, 'box', b['label'], '\n'.join(b['options']), b['answer'])
q = Q['d5']; q_line(q, tilesTitle=q.get('tilesTitle', ''), reuse='TRUE')
for t in q['tiles']: a_line('d5', 'tile', t)
for s in q['slots']: a_line('d5', 'slot', s['label'], '', s['answer'])
q = Q['d6']; q_line(q, tilesTitle='Actions')
for s in q['sequence']: a_line('d6', 'step', s)
for t in q['tiles']:
    if t not in q['sequence']: a_line('d6', 'distractor', t)
q = Q['d7']; q_line(q)
for s in q['statements']: a_line('d7', 'statement', s['text'], '', s['answer'])
q_line({'id': 'm1', 'type': 'match', 'domain': 'model', 'text': 'Match each DAX function to what it does.',
        'explanation': 'CALCULATE changes the filter context, FILTER returns the rows that meet a condition, and ALL removes filters.'})
for a, b in [('CALCULATE', 'Evaluates an expression in a modified filter context'), ('FILTER', 'Returns a table with only the rows that meet a condition'),
             ('ALL', 'Returns all rows of a table, ignoring filters')]:
    a_line('m1', 'pair', a, '', b)
a_line('m1', 'distractor', 'Converts text to a number')
q_line({'id': 'o1', 'type': 'order', 'domain': 'manage', 'text': 'Put the steps to build and share a report in the correct order.',
        'explanation': 'Get and shape the data first, then model it, build the visuals and publish.'})
for s in ['Connect to the data source', 'Clean and shape the data in Power Query', 'Create relationships and measures', 'Build the visuals', 'Publish to a workspace']:
    a_line('o1', 'step', s)
q = Q['d8']; q_line(q, answer=letters(q['answer']), **opts(q))
q = Q['c1']; q_line(q, answer=letters(q['answer']), **opts(q))
q = Q['c2']; q_line(q)
for b in q['boxes']: a_line('c2', 'box', b['label'], '\n'.join(b['options']), b['answer'])
q = Q['c3']; q_line(q)
for s in q['statements']: a_line('c3', 'statement', s['text'], '', s['answer'])

crow = 2
for c in demo['caseStudies']:
    for k, sec in enumerate(c['sections']):
        put(cs, crow, [c['id'], c['title'] if k == 0 else c['title'], sec['title'], sec['text']]); crow += 1

types = ['single', 'multiple', 'truefalse', 'hotspot', 'dragdrop', 'yesno', 'order', 'match']
dv_list(qs, types, f'B2:B{MAXROW}')
dv_list(qs, ['TRUE', 'FALSE'], f'U2:U{MAXROW}'); dv_list(qs, ['TRUE', 'FALSE'], f'X2:X{MAXROW}')
d = DataValidation(type='list', formula1='Domains!$A$2:$A$60', allow_blank=True); d.errorStyle = 'warning'
d.error = 'This domain is not in the Domains sheet.'; qs.add_data_validation(d); d.add(f'C2:C{MAXROW}')
dv_list(aa, ['box', 'slot', 'tile', 'distractor', 'step', 'statement', 'pair'], f'B2:B{MAXROW}')

# tab colours and order
for ws, col in [(hw, TEAL), (ei, NAVY), (dm, NAVY), (qs, NAVY), (aa, NAVY), (cs, NAVY)]:
    ws.sheet_properties.tabColor = col
wb.active = 0
wb.save(OUT)
print('saved', OUT, '| questions', qrow[0] - 2, '| answer rows', arow[0] - 2, '| case rows', crow - 2)
