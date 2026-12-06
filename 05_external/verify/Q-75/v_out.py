# -*- coding: utf-8 -*-
"""검증 전용 — 코퍼스 전수를 변환해 `.md` 를 뜬다. 제품은 **인자로** 받는다.

경로는 목록 파일에서 읽는다 (공백 든 이름이 있다). 변환이 터진 문서는
이름을 적고 분모를 줄이지 않는다.
"""
import argparse, io, os, sys

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--paths", required=True)
ap.add_argument("--root", default="/Users/minssu_kim/Desktop/word2md")
ap.add_argument("--out", required=True)
a = ap.parse_args()
sys.path.insert(0, a.src)
from word2md.__main__ import convert

docs = [l.strip() for l in io.open(a.paths, encoding="utf-8") if l.strip()]
os.makedirs(a.out + "/md", exist_ok=True)
man = io.open(a.out + "/manifest.tsv", "w", encoding="utf-8")
broken = []
for i, rel in enumerate(docs):
    try:
        md, _ = convert(os.path.join(a.root, rel), media="media")
    except Exception as e:
        broken.append(rel)
        man.write("BROKEN\t%s\t%s\n" % (rel, type(e).__name__))
        continue
    io.open("%s/md/%04d.md" % (a.out, i), "w", encoding="utf-8",
            newline="").write(md)
    man.write("%04d\t%s\n" % (i, rel))
man.close()
print("변환 %d / 목록 %d · 터진 %d %s"
      % (len(docs) - len(broken), len(docs), len(broken), broken))
