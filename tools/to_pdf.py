# -*- coding: utf-8 -*-
"""批量 docx -> pdf（用 Microsoft Word via soffice 或 Word AppleScript）。"""
import subprocess, sys, os
from pathlib import Path

def convert_all():
    src = Path('build/docx'); dst = Path('build/pdf'); dst.mkdir(parents=True, exist_ok=True)
    files = sorted(src.glob('*.docx'))
    print('待转:', len(files))
    ok = 0
    for f in files:
        out = dst / (f.stem + '.pdf')
        if out.exists() and out.stat().st_mtime > f.stat().st_mtime:
            ok += 1; continue
        r = subprocess.run(['soffice','--headless','--convert-to','pdf','--outdir',str(dst),str(f)],
                           capture_output=True, text=True, timeout=180)
        if out.exists(): ok += 1
        else: print('FAIL', f.name, r.stdout[-200:], r.stderr[-200:])
    print('完成:', ok, '/', len(files))

if __name__ == '__main__':
    convert_all()
