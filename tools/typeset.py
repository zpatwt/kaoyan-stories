# -*- coding: utf-8 -*-
"""打印级排版引擎：把一篇故事渲染成 A4 Word 文档。

设计目标：平板阅读 + A4 打印双优。
- 页面：A4，页边距上下 2.2cm / 左右 2.4cm
- 页眉：右侧「第X天 · 第Y篇」+ 词范围，页脚：居中页码
- 顶部标签条：浅底色标签，醒目
- 双语标题：英文大标题 + 中文副标题
- 正文：英文句 11pt 行距 1.35，中文译句 10pt 灰色、紧贴上一句
- 目标词：加粗 + 深红，词性/释义用小号灰色括号
- 加餐：浅色底纹区块，每条一行
"""
import re
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# ---------- 颜色 ----------
INK        = RGBColor(0x1A, 0x1A, 0x1A)   # 正文黑
CN_GRAY    = RGBColor(0x5A, 0x5F, 0x66)   # 中文译句灰
WORD_RED   = RGBColor(0xB3, 0x1B, 0x1B)   # 目标词深红
POS_GRAY   = RGBColor(0x8A, 0x8F, 0x96)   # 词性释义浅灰
TAG_BLUE   = RGBColor(0x1F, 0x4E, 0x79)   # 标签蓝
TITLE_INK  = RGBColor(0x10, 0x2A, 0x43)   # 标题深蓝黑
ACCENT     = RGBColor(0xC0, 0x8A, 0x2E)   # 加餐金

# 大纲词表中的虚词/功能词：保留标注（保证 5530 词全覆盖），但用灰色弱化，
# 避免零基础读者把注意力浪费在 the/a/of 上。
FUNC_WORDS = {
    'a','an','the','in','to','of','and','be','that','it','for','on','they','you',
    'with','as','by','not','he','from','at','will','more','do','we','or','can','but',
    'what','there','than','his','which','when','should','your','all','she','who',
    'each','some','other','if','her','him','them','us','its','our','my','me',
    'was','were','been','have','had','are','is','am','this','these','those','one',
}
FUNC_GRAY = RGBColor(0x8A, 0x8F, 0x96)

CN_FONT = 'Songti SC'
CN_FONT_BOLD = 'Songti SC'
EN_FONT = 'Georgia'
EN_FONT_BOLD = 'Georgia'

# ---------- 底层工具 ----------
def set_run_font(run, en=EN_FONT, cn=CN_FONT, size=11, bold=False, color=INK, italic=False):
    run.font.name = en
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn('w:rFonts'))
    if rFonts is None:
        rFonts = OxmlElement('w:rFonts'); rPr.append(rFonts)
    rFonts.set(qn('w:ascii'), en)
    rFonts.set(qn('w:hAnsi'), en)
    rFonts.set(qn('w:eastAsia'), cn)

def shade(paragraph_or_cell, hexcolor):
    """给段落或单元格加底纹。"""
    el = paragraph_or_cell._element
    pr = el.get_or_add_pPr() if el.tag.endswith('}p') else el.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor)
    pr.append(sh)

def para_border(paragraph, edges=('bottom',), size=6, color='BFBFBF', space=4):
    pPr = paragraph._p.get_or_add_pPr()
    pbdr = pPr.find(qn('w:pBdr'))
    if pbdr is None:
        pbdr = OxmlElement('w:pBdr'); pPr.append(pbdr)
    for e in edges:
        el = OxmlElement(f'w:{e}')
        el.set(qn('w:val'), 'single'); el.set(qn('w:sz'), str(size))
        el.set(qn('w:space'), str(space)); el.set(qn('w:color'), color)
        pbdr.append(el)

def keep_with_next(paragraph, on=True):
    pPr = paragraph._p.get_or_add_pPr()
    for tag in ('w:keepNext',):
        el = pPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag); pPr.append(el)
        el.set(qn('w:val'), '1' if on else '0')

def set_line_spacing(paragraph, multiple=None, before=0, after=0):
    pf = paragraph.paragraph_format
    if multiple: pf.line_spacing = multiple
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)

def add_page_number_footer(section, left_text=''):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=2, after=0)
    if left_text:
        r = p.add_run(left_text + '    ')
        set_run_font(r, size=8, color=POS_GRAY)
    # PAGE 域
    r1 = p.add_run(); set_run_font(r1, size=9, color=POS_GRAY)
    fld1 = OxmlElement('w:fldChar'); fld1.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve'); instr.text = ' PAGE '
    fld2 = OxmlElement('w:fldChar'); fld2.set(qn('w:fldCharType'), 'end')
    r1._r.append(fld1); r1._r.append(instr); r1._r.append(fld2)

def add_header(section, text):
    header = section.header
    p = header.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_line_spacing(p, before=0, after=2)
    r = p.add_run(text)
    set_run_font(r, size=8.5, color=POS_GRAY)
    para_border(p, edges=('bottom',), size=4, color='D9D9D9', space=2)

# ---------- 段落构造 ----------
TOKEN = re.compile(r'\*\*([A-Za-z][A-Za-z\-\' ]*?)\*\*\s*\(([^)]*)\)')

def add_en_sentence(doc, line):
    """英文句：目标词加粗深红 + 词性释义浅灰。"""
    p = doc.add_paragraph()
    set_line_spacing(p, multiple=1.32, before=7, after=1)
    p.paragraph_format.left_indent = Cm(0)
    pos = 0
    for m in TOKEN.finditer(line):
        if m.start() > pos:
            r = p.add_run(line[pos:m.start()])
            set_run_font(r, size=11, color=INK)
        word = m.group(1)
        is_func = word.lower() in FUNC_WORDS
        r = p.add_run(word)
        set_run_font(r, en=EN_FONT_BOLD, size=11, bold=True,
                     color=FUNC_GRAY if is_func else WORD_RED)
        r = p.add_run(' (' + m.group(2) + ')')
        set_run_font(r, size=8.5, color=POS_GRAY)
        pos = m.end()
    if pos < len(line):
        r = p.add_run(line[pos:])
        set_run_font(r, size=11, color=INK)
    keep_with_next(p, True)   # 英文句与译句不分页
    return p

def add_cn_sentence(doc, line):
    p = doc.add_paragraph()
    set_line_spacing(p, multiple=1.25, before=0, after=3)
    p.paragraph_format.left_indent = Cm(0.0)
    r = p.add_run(line)
    set_run_font(r, en=EN_FONT, cn=CN_FONT, size=9.5, color=CN_GRAY)
    return p

def add_tag(doc, day, idx, wstart, wend, first, last):
    """顶部标签条。"""
    p = doc.add_paragraph()
    set_line_spacing(p, before=0, after=10)
    shade(p, 'EAF1F8')
    p.paragraph_format.left_indent = Cm(0)
    para_border(p, edges=('left',), size=18, color='1F4E79', space=6)
    r = p.add_run(f'第{day}天 · 第{idx}篇')
    set_run_font(r, size=11.5, bold=True, color=TAG_BLUE)
    r = p.add_run(f'   |   单词 {wstart}-{wend}  ({first} - {last})')
    set_run_font(r, size=10, color=TAG_BLUE)
    keep_with_next(p, True)
    return p

def add_titles(doc, en_title, cn_title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    set_line_spacing(p, multiple=1.15, before=6, after=2)
    r = p.add_run(en_title)
    set_run_font(r, en=EN_FONT_BOLD, size=19, bold=True, color=TITLE_INK)
    keep_with_next(p, True)

    p2 = doc.add_paragraph()
    set_line_spacing(p2, multiple=1.15, before=0, after=12)
    r = p2.add_run(cn_title)
    set_run_font(r, cn=CN_FONT_BOLD, size=14, bold=True, color=TITLE_INK)
    para_border(p2, edges=('bottom',), size=8, color='C08A2E', space=6)
    keep_with_next(p2, True)

def add_section_title(doc, text, sub=''):
    p = doc.add_paragraph()
    set_line_spacing(p, before=16, after=6)
    r = p.add_run(text)
    set_run_font(r, cn=CN_FONT_BOLD, size=12.5, bold=True, color=TITLE_INK)
    if sub:
        r = p.add_run('   ' + sub)
        set_run_font(r, size=9, color=POS_GRAY)
    para_border(p, edges=('bottom',), size=6, color='C08A2E', space=3)
    keep_with_next(p, True)
    return p

def add_note_item(doc, head, body):
    """加餐条目：词头加粗深红 + 说明。"""
    p = doc.add_paragraph()
    set_line_spacing(p, multiple=1.3, before=3, after=3)
    p.paragraph_format.left_indent = Cm(0.35)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    r = p.add_run('· ')
    set_run_font(r, size=10, color=ACCENT, bold=True)
    r = p.add_run(head)
    set_run_font(r, en=EN_FONT_BOLD, size=10, bold=True, color=WORD_RED)
    r = p.add_run('  ' + body)
    set_run_font(r, en=EN_FONT, cn=CN_FONT, size=9.5, color=INK)
    return p

def add_wordlist_table(doc, words, mode='print'):
    """文末词表。

    mode='print'  : 五栏紧凑，字号小，适合 A4 打印（每篇稳定 4 页）
    mode='tablet' : 四栏大字，适合平板阅读
    """
    if mode == 'tablet':
        cols, w_cm = 5, Cm(3.2)
        sz_no, sz_word, sz_cn, lh = 7.5, 9, 7.5, 0.95
    else:
        cols, w_cm = 5, Cm(3.2)
        sz_no, sz_word, sz_cn, lh = 6, 7.5, 6.5, 0.92
    rows = (len(words) + cols - 1) // cols
    t = doc.add_table(rows=rows, cols=cols)
    t.style = 'Table Grid'
    t.autofit = False
    for i, w in enumerate(words):
        r, c = divmod(i, cols)
        cell = t.cell(r, c)
        cell.text = ''
        p = cell.paragraphs[0]
        set_line_spacing(p, multiple=lh, before=0, after=0)
        rr = p.add_run(f"{w['序号']} ")
        set_run_font(rr, size=sz_no, color=POS_GRAY)
        rr = p.add_run(w['单词'])
        set_run_font(rr, en=EN_FONT_BOLD, size=sz_word, bold=True,
                     color=FUNC_GRAY if w['单词'].lower() in FUNC_WORDS else WORD_RED)
        rr = p.add_run(' ' + w['释义'])
        set_run_font(rr, en=EN_FONT, cn=CN_FONT, size=sz_cn, color=CN_GRAY)
    # 列宽 + 禁止行内跨页
    for row in t.rows:
        trPr = row._tr.get_or_add_trPr()
        el = OxmlElement('w:cantSplit')
        trPr.append(el)
        for cell in row.cells:
            cell.width = w_cm
    return t

# ---------- 主入口 ----------
def build_story_docx(story, out_path, with_wordlist=True, mode='print'):
    """story: dict(day, idx, wstart, wend, first, last, en_title, cn_title,
                     pairs:[(en,cn)], notes:[(head,body)], words:[...])"""
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(2.2), Cm(2.0)
    sec.left_margin, sec.right_margin = Cm(2.4), Cm(2.4)
    sec.header_distance, sec.footer_distance = Cm(1.2), Cm(1.2)

    st = doc.styles['Normal']
    st.font.name = EN_FONT
    st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), CN_FONT)

    add_header(sec, f"第{story['day']}天 · 第{story['idx']}篇  |  单词 {story['wstart']}-{story['wend']}")
    add_page_number_footer(sec, '28考研英语词汇故事')

    add_tag(doc, story['day'], story['idx'], story['wstart'], story['wend'], story['first'], story['last'])
    add_titles(doc, story['en_title'], story['cn_title'])

    for en, cn in story['pairs']:
        add_en_sentence(doc, en)
        add_cn_sentence(doc, cn)

    add_section_title(doc, '考研加餐 · 熟词僻义', '本篇真题高频僻义')
    for head, body in story['notes']:
        add_note_item(doc, head, body)

    if with_wordlist and story.get('words'):
        sp = add_section_title(doc, '本篇词表', f"{story['wstart']}-{story['wend']}  共 {len(story['words'])} 词")
        sp.paragraph_format.space_before = Pt(8)
        sp.paragraph_format.space_after = Pt(3)
        keep_with_next(sp, True)
        add_wordlist_table(doc, story['words'], mode=mode)

    doc.save(out_path)
    return out_path
