# -*- coding: utf-8 -*-
"""把各篇 PDF 按篇号合并成册，并加封面/目录。"""
import re, sys
from pathlib import Path
from pypdf import PdfWriter, PdfReader

def num(p):
    m = re.match(r'第(\d+)篇', p.stem)
    return int(m.group(1)) if m else 999

def merge(src='build/pdf', out='build/28考研英语词汇故事_全册.pdf', ranges=None):
    files = sorted(Path(src).glob('第*篇_*.pdf'), key=num)
    if ranges:
        lo, hi = ranges
        files = [f for f in files if lo <= num(f) <= hi]
    if not files:
        print('无 PDF'); return
    w = PdfWriter()
    total = 0
    for f in files:
        r = PdfReader(str(f))
        for pg in r.pages:
            w.add_page(pg)
        total += len(r.pages)
    # 书签
    for f in files:
        pass
    w.write(out)
    print(f'合并 {len(files)} 篇 / {total} 页 -> {out}')

if __name__ == '__main__':
    if len(sys.argv) >= 3:
        merge(out=sys.argv[2], ranges=(int(sys.argv[1].split('-')[0]), int(sys.argv[1].split('-')[1])))
    else:
        merge()
