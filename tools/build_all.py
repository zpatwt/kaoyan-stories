# -*- coding: utf-8 -*-
"""批量构建：校验 -> docx -> (可选) pdf。"""
import json, sys, importlib, os, subprocess
from pathlib import Path
sys.path.insert(0, 'tools'); sys.path.insert(0, 'stories')
import typeset, verify

PLAN = json.load(open('data/plan_100.json'))
ROOT = Path('.')

def check_syntax(idx):
    """ast 预检：直接读源文件解析，防止 pyc 缓存掩盖源文件损坏。"""
    import ast
    src = Path(f'stories/p{idx:03d}.py')
    try:
        ast.parse(src.read_text(encoding='utf-8'), filename=str(src))
        return None
    except SyntaxError as e:
        return f'{src} 第{e.lineno}行语法错误: {e.msg}'

def load(idx):
    err = check_syntax(idx)
    if err:
        raise ValueError(err)
    mod = importlib.import_module(f'p{idx:03d}')
    words = PLAN[str(idx)]
    return dict(day=mod.DAY, idx=mod.IDX, wstart=words[0]['序号'], wend=words[-1]['序号'],
                first=words[0]['单词'], last=words[-1]['单词'],
                en_title=mod.EN_TITLE, cn_title=mod.CN_TITLE,
                pairs=mod.PAIRS, notes=mod.NOTES, words=words)

def main():
    ids = [int(x) for x in sys.argv[1:]] or list(range(1, 102))
    outdir = ROOT / 'build' / 'docx'; outdir.mkdir(parents=True, exist_ok=True)
    bad = []
    for i in ids:
        if not Path(f'stories/p{i:03d}.py').exists():
            print(f'[篇{i}] 缺故事文件，跳过'); continue
        try:
            s = load(i)
        except ValueError as e:
            bad.append((i, [str(e)])); print(f'[篇{i}] ✗ {e}'); continue
        errs, warns = verify.verify(s, s['words'], verbose=False)
        name = f"第{i:02d}篇_{s['cn_title']}"
        typeset.build_story_docx(s, str(outdir / f'{name}.docx'))
        if errs:
            bad.append((i, errs)); print(f'[篇{i}] ✗ ' + ' | '.join(errs))
        elif warns:
            print(f'[篇{i}] ! ' + ' | '.join(warns))
        else:
            print(f'[篇{i}] ✓ {name}')
    print('\n=== 汇总 ===')
    print('通过:', len([i for i in ids if Path(f'stories/p{i:03d}.py').exists()]) - len(bad), ' 有误:', len(bad))
    for i, e in bad: print(' 篇', i, e)

if __name__ == '__main__':
    main()
