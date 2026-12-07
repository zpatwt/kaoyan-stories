import json, os
from pathlib import Path
L = json.load(open('data/netem_reranked.json'))['词汇表']
N = len(L)
PER = 55
os.makedirs('28考研英语词汇故事', exist_ok=True)
rows = []
for i in range(0, N, PER):
    ch = L[i:i+PER]
    rows.append({
        '篇': i//PER + 1,
        '天': i//PER + 1,
        '起': i+1,
        '止': i+len(ch),
        '词数': len(ch),
        '首词': ch[0]['单词'],
        '尾词': ch[-1]['单词'],
    })
md = ['# 28考研英语词汇故事（100篇版）· 总目录', '',
      f'词表来源：《全国硕士研究生招生考试英语（一）考试大纲词汇表》全部 **{N}** 词',  
      '排序：智能重排（词频 × CEFR难度 × 学术词汇 × 高级词汇），确保每篇实词密度高、可编故事',  
      f'拆分：每篇 55 词，共 **{len(rows)}** 篇（前 {len(rows)-1} 篇各 55 词，末篇 {rows[-1]["词数"]} 词）', '',
      '| 篇 | 天 | 单词范围 | 首词 | 尾词 |', '|---|---|---|---|---|']
for r in rows:
    md.append(f"| {r['篇']} | {r['天']} | {r['起']}-{r['止']} | {r['首词']} | {r['尾词']} |")
Path('28考研英语词汇故事/00_总目录.md').write_text('\n'.join(md)+'\n', encoding='utf-8')
out = {}
for i in range(0, N, PER):
    ch = L[i:i+PER]
    n = i//PER + 1
    out[str(n)] = [{
        '序号': i+j+1,
        '单词': w['单词'],
        '释义': w['释义'],
        '音标': w['英式音标'],
        '词频': w['词频'],
        'CEFR': w['CEFR等级'],
        '学术': bool(w['学术词汇']),
        '高级': bool(w['高级词汇']),
        '分类': w['分类名称'],
        '真题次数': w['真题次数'],
    } for j, w in enumerate(ch)]
Path('data/plan_100.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf-8')
print('篇数:', len(rows), ' 末篇词数:', rows[-1]['词数'], ' 总词数:', sum(r['词数'] for r in rows))
