import re, os, io, docx
from PIL import Image
from docx.shared import Pt, Cm, RGBColor, Twips
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.enum.text import WD_ALIGN_PARAGRAPH as AL, WD_LINE_SPACING as LS
from pygments import lex
from pygments.lexers import PythonLexer, BatchLexer
from pygments.token import Token

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = docx.Document(os.path.join(ROOT, '..', '..', 'ПЗ2', 'report', 'ПЗ2_ММС_Тимбота.docx'))
body = d.element.body
kids = list(body.iterchildren())
sect = kids[-1]
proto = d.tables[0]._tbl
for e in kids[35:-1]:
    body.remove(e)
for rid, r in list(d.part.rels.items()):
    if r.reltype == RT.IMAGE:
        d.part.drop_rel(rid)
for e in body.iter(qn('w:lastRenderedPageBreak')):
    e.getparent().remove(e)

def settext(i, t):
    ts = list(kids[i].iter(qn('w:t')))
    ts[0].text = t
    for x in ts[1:]:
        x.text = ''
settext(11, 'до лабораторної роботи №2')
settext(12, 'на тему: «Основи комп’ютерного зору з бібліотекою ImageAI:')
settext(13, 'класифікація, виявлення об’єктів та робота з відео»')

def runs(p, text, bold=False, size=None):
    for i, seg in enumerate(text.split('**')):
        for part in re.split(r'(`[^`]+`)', seg):
            if not part:
                continue
            r = p.add_run(part.strip('`').replace(' – ', '\u00a0– '))
            r.bold = bold or bool(i % 2)
            if part.startswith('`'):
                r.font.name = 'Menlo'
                r.font.size = Pt((size or 14) - 2)
            elif size:
                r.font.size = Pt(size)

def para(text='', align=AL.JUSTIFY, before=0, after=6, keep=False, bold=False, left=None, first=None):
    p = d.add_paragraph()
    f = p.paragraph_format
    f.alignment = align
    f.space_before, f.space_after = Pt(before), Pt(after)
    f.keep_with_next = keep
    if left is not None:
        f.left_indent = Cm(left)
    if first is not None:
        f.first_line_indent = Cm(first)
    runs(p, text, bold)
    return p

def item(mark, text):
    p = para('', AL.LEFT, left=0.75, first=-0.75, after=3)
    p.paragraph_format.tab_stops.add_tab_stop(Cm(0.75))
    runs(p, mark + '\t' + text)

COLORS = [(Token.Comment, '8B949E'), (Token.Keyword, 'FF7B72'), (Token.Operator.Word, 'FF7B72'),
          (Token.Name.Function, 'D2A8FF'), (Token.Name.Class, 'D2A8FF'), (Token.Literal.String, 'A5D6FF'),
          (Token.Literal.Number, '79C0FF'), (Token.Name.Builtin, '79C0FF')]

def code(src, lexer=None):
    lines = [[]]
    for tok, val in lex(src.strip('\n') + '\n', lexer or PythonLexer()):
        color = next((c for t, c in COLORS if tok in t), 'C9D1D9')
        for k, piece in enumerate(val.split('\n')):
            if k:
                lines.append([])
            if piece:
                lines[-1].append((piece, color))
    while lines and not lines[-1]:
        lines.pop()
    for n, line in enumerate(lines):
        p = d.add_paragraph()
        f = p.paragraph_format
        f.keep_with_next = n < len(lines) - 1 and len(lines) <= 35
        sh = OxmlElement('w:shd')
        sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), '121314')
        p._p.get_or_add_pPr().insert_element_before(sh, 'w:tabs', 'w:spacing', 'w:ind', 'w:jc', 'w:rPr')
        f.alignment = AL.LEFT
        f.space_before = f.space_after = Pt(0)
        f.line_spacing_rule, f.line_spacing = LS.EXACTLY, Pt(12)
        for text, color in line or [(' ', 'C9D1D9')]:
            r = p.add_run(text)
            r.font.name = 'Menlo'
            r._r.rPr.rFonts.set(qn('w:cs'), 'Menlo')
            r._r.rPr.rFonts.set(qn('w:eastAsia'), 'Menlo')
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor.from_string(color)
    gap = para('', after=0)
    gap.paragraph_format.line_spacing = Pt(8)

def table(rows):
    n = len(rows[0])
    # ширини колонок пропорційно довжині тексту
    weight = [min(32, max(10 if c == 0 else 7, max(len(r[c].replace('`', '')) for r in rows))) for c in range(n)]
    widths = [9354 * w // sum(weight) for w in weight]
    t = d.add_table(rows=len(rows), cols=n)
    t._tbl.replace(t._tbl.tblPr, __import__('copy').deepcopy(proto.tblPr))
    for g, w in zip(t._tbl.tblGrid.findall(qn('w:gridCol')), widths):
        g.set(qn('w:w'), str(w))
    for ri, (row, data) in enumerate(zip(t.rows, rows)):
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement('w:cantSplit'))
        if ri == 0:
            trPr.append(OxmlElement('w:tblHeader'))
        for ci, (c, txt) in enumerate(zip(row.cells, data)):
            c.width = Twips(widths[ci])
            if ri == 0:
                sh = OxmlElement('w:shd')
                sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), 'E7E6E6')
                c._tc.get_or_add_tcPr().append(sh)
            p = c.paragraphs[0]
            f = p.paragraph_format
            f.space_after, f.line_spacing = Pt(0), 1.0
            f.alignment = AL.CENTER if ri == 0 or re.fullmatch(r'[\d,×]+', txt) else AL.LEFT
            f.keep_with_next = ri < len(rows) - 1
            runs(p, txt, bold=(ri == 0), size=11)
    gap = para('', after=0)
    gap.paragraph_format.line_spacing = Pt(8)

fig = [0]
def picture(name, caption):
    path = os.path.join(ROOT, name)
    im = Image.open(path).convert('RGB')
    if name.endswith('show_1.jpg'):
        im = im.crop((0, 0, im.width, 205))
    if name.endswith('show_2.jpg'):
        px = im.crop((0, 40, im.width - 25, im.height)).convert('L').point(lambda v: 255 if v > 90 else 0)
        im = im.crop((0, 0, im.width, min(im.height, 40 + px.getbbox()[3] + 12)))
    im.thumbnail((1600, 1600))
    buf = io.BytesIO(); im.save(buf, 'JPEG', quality=90); buf.seek(0)
    w, h = im.size
    if name.startswith('screenshots/') and w >= 1000:
        width = 14.5
    elif name.endswith('player_2.jpg'):
        width = 11.0
    else:
        width = min(11.5, 8.0 * w / h)
    p = para('', AL.CENTER, 3, 0, True)
    p.paragraph_format.line_spacing = 1.0
    p.add_run().add_picture(buf, width=Cm(width))
    fig[0] += 1
    para('Рисунок %d – %s' % (fig[0], caption), AL.CENTER, 3, 8)

def render(name):
    L = open(os.path.join(ROOT, 'report', name), encoding='utf-8').read().split('\n')
    i = 0
    while i < len(L):
        s = L[i].strip()
        nxt = next((x.strip() for x in L[i + 1:] if x.strip()), '')
        i += 1
        if not s:
            continue
        pic = re.match(r'\[РИСУНОК: (\S+) – (.+)\]$', s)
        src = re.match(r'\[КОД: (\S+\.py)\]$', s)
        if pic:
            picture(*pic.groups())
        elif src:
            para(src.group(1) + ':', AL.LEFT, 0, 3, True)
            code(open(os.path.join(ROOT, src.group(1)), encoding='utf-8').read())
        elif s.startswith('[КОД:'):
            continue
        elif s.startswith('```'):
            block = []
            while not L[i].strip().startswith('```'):
                block.append(L[i]); i += 1
            i += 1
            code('\n'.join(block), BatchLexer() if '.venv' in block[0] else None)
        elif s.startswith('|'):
            i -= 1
            rows = []
            while i < len(L) and L[i].strip().startswith('|'):
                c = [x.strip() for x in L[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r':?-+:?', x) for x in c):
                    rows.append(c)
                i += 1
            table(rows)
        elif s.startswith('Таблиця '):
            para(s, AL.LEFT, 6, 3, True)
        elif s.startswith('#'):
            para(s.lstrip('# '), AL.LEFT, 6, 6, True, True)
        elif re.match(r'\*\*\d+\. .*\*\*$', s):
            para(s.strip('*'), AL.LEFT, 6, 3, True, True)
        elif s.startswith('- '):
            item('–', s[2:])
        elif re.match(r'\d+\. ', s):
            item(*s.split(' ', 1))
        elif s.startswith('https://'):
            p = para('', AL.LEFT)
            h = OxmlElement('w:hyperlink')
            h.set(qn('r:id'), d.part.relate_to(s, RT.HYPERLINK, is_external=True))
            r = p.add_run(s)
            r.underline = True
            r.font.color.rgb = RGBColor(0x05, 0x63, 0xC1)
            h.append(r._r); p._p.append(h)
        else:
            para(s, keep=s.endswith(':') or nxt.startswith(('[РИСУНОК', '[КОД', '```', 'Таблиця')))

render('etap4_hid_roboty.md')
render('etap4_vysnovky_vidpovidi.md')

body.remove(sect); body.append(sect)
d.core_properties.title = 'ЛБ 2 ММС'
d.save(os.path.join(ROOT, 'report', 'ЛБ2_ММС_Тимбота.docx'))
print('figures', fig[0])
