# -*- coding: utf-8 -*-
"""每篇故事校验：词覆盖 / 词表外词 / 逐句对照 / 句首加粗 / a-an / 释义一致性。"""
import json, re, sys

TOKEN = re.compile(r'\*\*([A-Za-z][A-Za-z\-\' ]*?)\*\*\s*\(([^)]*)\)')
CN = re.compile(r'[\u4e00-\u9fff]')

def inflections(t):
    t = t.lower()
    s = {t}
    if t.endswith('e'):
        s |= {t[:-1]+'es', t[:-1]+'ed', t[:-1]+'ing'}
    if t.endswith('y'):
        s |= {t[:-1]+'ies', t[:-1]+'ied'}
    if t.endswith('s') and len(t) > 3:
        s |= {t[:-1]}
    s |= {t+'s', t+'es', t+'ed', t+'d', t+'ing', t+'er', t+'est', t+'ly'}
    return s

def verify(story, words, verbose=True):
    targets = [w['单词'] for w in words]
    gloss = {w['单词'].lower(): w['释义'] for w in words}
    errs, warns = [], []
    used, gloss_bad = [], []
    for en, cn in story['pairs']:
        for m in TOKEN.finditer(en):
            used.append(m.group(1))
            w = m.group(1).lower()
            if w in gloss:
                g = gloss[w]
                # 释义需与词表有交集（允许取词表释义的子集）
                parts = [p.strip() for p in re.split(r'[、，,；;/]', g) if p.strip()]
                pos = m.group(2)
                if not any(p in pos for p in parts) and not CN.search(pos):
                    gloss_bad.append((m.group(1), pos, g))
    low = {t.lower(): t for t in targets}
    used_low = [u.lower() for u in used]
    # 覆盖
    missing = []
    for t in targets:
        if t.lower() in used_low:
            continue
        if any(u in inflections(t) for u in used_low):
            continue
        missing.append(t)
    if missing:
        errs.append(f'缺失 {len(missing)} 词: {missing}')
    # 词表外
    extra = sorted({u for u in used_low if u not in low and u not in
                    {x for t in targets for x in inflections(t)}})
    if extra:
        errs.append(f'词表外词: {extra}')
    # 逐句对照
    for i, (en, cn) in enumerate(story['pairs']):
        if not CN.search(cn):
            errs.append(f'第{i+1}句缺中文: {en[:40]}')
        if not re.match(r'^[A-Z"\u201c]', en.strip()):
            warns.append(f'第{i+1}句英文未大写开头: {en[:40]}')
        if not re.search(r'[.!?]["\u201d]?$', en.strip()):
            warns.append(f'第{i+1}句英文缺句末标点: {en[:40]}')
        if not re.search(r'[。！？][”"”]?$', cn.strip()):
            warns.append(f'第{i+1}句中文缺句末标点: {cn[:30]}')
        if TOKEN.match(en.strip()):
            warns.append(f'第{i+1}句句首直接是加粗词: {en[:40]}')
    # a/an
    for i, (en, _) in enumerate(story['pairs']):
        for m in re.finditer(r'\b(a|an)\s+\*\*([A-Za-z][A-Za-z\-\']*)\*\*', en):
            art, w = m.group(1), m.group(2)
            vowel = w[0].lower() in 'aeiou' and not w.lower().startswith(('hour','honest','honour','honor'))
            if art == 'an' and not vowel:
                errs.append(f'第{i+1}句 a/an 错误: an {w}')
            if art == 'a' and vowel:
                errs.append(f'第{i+1}句 a/an 错误: a {w}')
    if gloss_bad:
        warns.append(f'释义与词表可能不符: {gloss_bad[:5]}')
    if len(story['pairs']) < 40:
        warns.append(f'句数偏少: {len(story["pairs"])}')
    if len(story.get('notes', [])) < 4:
        warns.append(f'加餐条数偏少: {len(story.get("notes", []))}')
    if verbose:
        print(f"[篇{story['idx']}] 词{story['wstart']}-{story['wend']} 句数{len(story['pairs'])} 加餐{len(story.get('notes',[]))}")
        for e in errs: print('  ✗', e)
        for w in warns: print('  !', w)
        if not errs and not warns: print('  ✓ 全部通过')
    return errs, warns

if __name__ == '__main__':
    pass
