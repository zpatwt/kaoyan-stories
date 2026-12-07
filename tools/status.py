import json, subprocess, sys
from pathlib import Path
have = sorted(int(p.stem[1:]) for p in Path('stories').glob('p*.py'))
missing = [i for i in range(1,102) if i not in have]
print('已有', len(have), '篇; 缺', len(missing), '篇')
print('缺:', missing[:40], '...' if len(missing)>40 else '')
