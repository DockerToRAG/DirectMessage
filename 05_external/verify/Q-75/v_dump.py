# -*- coding: utf-8 -*-
"""검증 전용 — 제품 한 벌의 `DN` 라벨을 자리마다 TSV 로 쏟는다.

작업자 도구를 쓰지 않는다. 제품은 **인자로 받은 `03_src`** 하나만 적재하고
**한 프로세스에 한 벌**만 올린다 (모듈 지우기 실수가 끼지 않는다).
경로는 목록 파일에서 읽는다 (공백 든 이름이 있다).
TSV: 문서<TAB>자리<TAB>라벨<TAB>numId<TAB>ilvl<TAB>책갈피들
"""
import argparse, os, sys, io

ap = argparse.ArgumentParser()
ap.add_argument("--src", required=True)
ap.add_argument("--paths", required=True)
ap.add_argument("--root", default="/Users/minssu_kim/Desktop/word2md")
ap.add_argument("--out", required=True)
a = ap.parse_args()

sys.path.insert(0, a.src)
from word2md import parse
from word2md.dla import numbers, walk

docs = [l.strip() for l in io.open(a.paths, encoding="utf-8") if l.strip()]
broken = []
rows = []
for rel in docs:
    full = os.path.join(a.root, rel)
    try:
        doc = parse.parse(full)
        sites = walk.paragraphs(doc) + walk.parts(doc)
        labels = numbers.label(doc, sites)
    except Exception:
        broken.append(rel)
        continue
    marks = {}
    for s in sites:
        marks[s.path] = ",".join(getattr(m, "name", "") for m in s.para.bookmarks)
    rows.append((rel, None, None, None, None, None))   # 견준 문서 표시
    for one in labels:
        rows.append((rel, one.path, one.text, one.num_id, one.ilvl,
                     marks.get(one.path, "")))

with io.open(a.out, "w", encoding="utf-8") as h:
    h.write("# loaded\t%s\n" % numbers.__file__)
    for r in rows:
        if r[1] is None:
            h.write("DOC\t%s\n" % r[0])
        else:
            h.write("L\t%s\t%s\t%s\t%s\t%s\t%s\n"
                    % (r[0], r[1], r[2], r[3], r[4], r[5]))
    for b in broken:
        h.write("BROKEN\t%s\n" % b)
print("쏟았다 %s · 문서 %d · 터진 %d" % (a.out, len(docs) - len(broken), len(broken)))
