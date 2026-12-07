# -*- coding: utf-8 -*-
"""下载考研英语大纲词表（不随仓库分发）。

词表来源：exam-data/NETEMVocabulary
许可：CC BY-NC-SA 4.0（署名-非商业-相同方式共享）
仓库：https://github.com/exam-data/NETEMVocabulary

用法：
    python3 tools/fetch_wordlist.py

会下载两个文件到 data/：
    netem_reranked.json   智能重排版（本项目采用）
    netem_full_list.json  词频顺序版（备用）
"""
import json
import sys
import urllib.request
from pathlib import Path

BASE = "https://raw.githubusercontent.com/exam-data/NETEMVocabulary/master"
FILES = {
    "netem_reranked.json": BASE + "/netem_reranked.json",
    "netem_full_list.json": BASE + "/netem_full_list.json",
}
DATA = Path(__file__).resolve().parent.parent / "data"


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    ok = True
    for name, url in FILES.items():
        dst = DATA / name
        if dst.exists() and dst.stat().st_size > 1000000:
            print("[skip] %s 已存在 (%.1f MB)" % (name, dst.stat().st_size / 1e6))
            continue
        print("[download] %s <- %s" % (name, url))
        try:
            with urllib.request.urlopen(url, timeout=120) as r:
                blob = r.read()
            dst.write_bytes(blob)
            print("           完成 %.1f MB" % (len(blob) / 1e6))
        except Exception as e:
            print("           失败: %s" % e, file=sys.stderr)
            ok = False

    rp = DATA / "netem_reranked.json"
    if rp.exists():
        try:
            doc = json.loads(rp.read_text(encoding="utf-8"))
            words = doc["词汇表"]
            print("[check] netem_reranked.json 词数 = %d" % len(words))
            if len(words) != 5530:
                print("        警告: 词数不是 5530，文件可能不完整", file=sys.stderr)
                ok = False
        except Exception as e:
            print("[check] 失败: %s" % e, file=sys.stderr)
            ok = False

    print("\n完成。" if ok else "\n有问题，请检查上面的报错。")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
