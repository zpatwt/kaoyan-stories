# -*- coding: utf-8 -*-
import json, sys, importlib, os
sys.path.insert(0, 'tools'); sys.path.insert(0, 'stories')
import typeset, verify
from pathlib import Path

PLAN = json.load(open('data/plan_100.json'))

def load(idx):
    mod = importlib.import_module(f'p{idx:03d}')
    words = PLAN[str(idx)]
    return dict(day=mod.DAY, idx=mod.IDX, wstart=words[0]['序号'], wend=words[-1]['序号'],
                first=words[0]['单词'], last=words[-1]['单词'],
                en_title=mod.EN_TITLE, cn_title=mod.CN_TITLE,
                pairs=mod.PAIRS, notes=mod.NOTES, words=words)

def build(idx, outdir, with_wordlist=True, pdf=True):
    s = load(idx)
    errs, warns = verify.verify(s, s['words'])
    outdir = Path(outdir); outdir.mkdir(parents=True, exist_ok=True)
    name = f"第{idx:02d}篇_{s['cn_title']}"
    p = typeset.build_story_docx(s, str(outdir / f'{name}.docx'), with_wordlist=with_wordlist)
    return s, p, errs, warns

if __name__ == '__main__':
    idx = int(sys.argv[1]); outdir = sys.argv[2]
    s, p, errs, warns = build(idx, outdir)
    print('docx:', p)
