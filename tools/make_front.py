# -*- coding: utf-8 -*-
"""生成封面 + 总目录（Word），供合并。"""
import json, sys
from pathlib import Path
sys.path.insert(0, 'tools'); sys.path.insert(0, 'stories')
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.section import WD_SECTION
from typeset import (set_run_font, set_line_spacing, shade, para_border,
                     keep_with_next, INK, CN_GRAY, WORD_RED, POS_GRAY,
                     TAG_BLUE, TITLE_INK, ACCENT, CN_FONT, CN_FONT_BOLD,
                     EN_FONT, EN_FONT_BOLD, add_page_number_footer)

PLAN = json.load(open('data/plan_100.json'))
import importlib

def titles():
    out = {}
    for i in range(1, 102):
        m = importlib.import_module(f'p{i:03d}')
        out[i] = (m.EN_TITLE, m.CN_TITLE, len(m.PAIRS), len(m.NOTES))
    return out

def build_cover_and_toc(out_path):
    T = titles()
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
    sec.left_margin, sec.right_margin = Cm(2.4), Cm(2.4)
    st = doc.styles['Normal']; st.font.name = EN_FONT; st.font.size = Pt(11)
    add_page_number_footer(sec, '')

    # ---------- 封面 ----------
    for _ in range(5):
        p = doc.add_paragraph(); set_line_spacing(p, before=0, after=0)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=0, after=6)
    r = p.add_run('28 考研英语词汇故事')
    set_run_font(r, cn=CN_FONT_BOLD, size=30, bold=True, color=TITLE_INK)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=0, after=22)
    r = p.add_run('101 篇 · 5530 词全覆盖')
    set_run_font(r, cn=CN_FONT, size=15, color=ACCENT, bold=True)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=0, after=4)
    r = p.add_run('每篇 55 词 · 逐句中英对照 · 熟词僻义加餐')
    set_run_font(r, cn=CN_FONT, size=11.5, color=CN_GRAY)

    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=0, after=30)
    r = p.add_run('词表来源：《全国硕士研究生招生考试英语（一）考试大纲词汇表》')
    set_run_font(r, cn=CN_FONT, size=10, color=POS_GRAY)

    # 统计块
    total_pairs = sum(v[2] for v in T.values())
    total_notes = sum(v[3] for v in T.values())
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=6, after=6)
    shade(p, 'F4F1EA')
    r = p.add_run(f'101 篇故事   ·   5530 个大纲词   ·   {total_pairs} 句双语对照   ·   {total_notes} 条僻义加餐')
    set_run_font(r, cn=CN_FONT, size=10.5, color=TITLE_INK)

    for _ in range(3):
        p = doc.add_paragraph(); set_line_spacing(p, before=0, after=0)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=10, after=0)
    r = p.add_run('使用建议：每天 1 篇，先读故事，再看加餐，最后过一遍文末词表。')
    set_run_font(r, cn=CN_FONT, size=10.5, color=CN_GRAY)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_line_spacing(p, before=4, after=0)
    r = p.add_run('101 天完成第一轮，之后按艾宾浩斯节奏复习。')
    set_run_font(r, cn=CN_FONT, size=10.5, color=CN_GRAY)

    doc.add_page_break()

    # ---------- 总目录 ----------
    p = doc.add_paragraph(); set_line_spacing(p, before=0, after=4)
    r = p.add_run('总目录')
    set_run_font(r, cn=CN_FONT_BOLD, size=20, bold=True, color=TITLE_INK)
    p = doc.add_paragraph(); set_line_spacing(p, before=0, after=12)
    r = p.add_run('每天 1 篇 · 共 101 天')
    set_run_font(r, cn=CN_FONT, size=11, color=ACCENT)
    para_border(p, edges=('bottom',), size=8, color='C08A2E', space=6)

    # 表格：篇 / 单词范围 / 首词 / 尾词 / 标题
    t = doc.add_table(rows=1, cols=5)
    t.style = 'Table Grid'
    hdr = ['篇', '单词', '首词', '尾词', '故事标题']
    widths = [Cm(1.1), Cm(2.0), Cm(2.7), Cm(2.7), Cm(7.5)]
    for i, h in enumerate(hdr):
        c = t.cell(0, i); c.text = ''
        pp = c.paragraphs[0]; set_line_spacing(pp, multiple=1.0, before=2, after=2)
        rr = pp.add_run(h); set_run_font(rr, cn=CN_FONT_BOLD, size=9, bold=True, color=TITLE_INK)
        shade(c, 'EAF1F8')
    for i in range(1, 102):
        ws = PLAN[str(i)]
        en, cn, np_, nn = T[i]
        row = t.add_row()
        vals = [str(i), f"{ws[0]['序号']}-{ws[-1]['序号']}", ws[0]['单词'], ws[-1]['单词'], f'{cn}  {en}']
        for j, v in enumerate(vals):
            c = row.cells[j]; c.text = ''
            pp = c.paragraphs[0]; set_line_spacing(pp, multiple=1.0, before=1, after=1)
            rr = pp.add_run(v)
            if j == 0:
                set_run_font(rr, size=8.5, bold=True, color=TAG_BLUE)
            elif j == 4:
                set_run_font(rr, en=EN_FONT, cn=CN_FONT, size=8, color=INK)
            else:
                set_run_font(rr, en=EN_FONT, cn=CN_FONT, size=8, color=CN_GRAY)
    for row in t.rows:
        for j, c in enumerate(row.cells):
            c.width = widths[j]
    doc.save(out_path)
    print('front:', out_path, '条目', len(T))

if __name__ == '__main__':
    build_cover_and_toc('build/00_封面与目录.docx')
