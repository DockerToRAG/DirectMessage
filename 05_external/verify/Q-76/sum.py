# -*- coding: utf-8 -*-
"""indep.json 을 요약한다 — 독립 셈."""
import json
import os
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
docs = data["docs"]
print("경로 읽기 성공 %d · 실패 %d" % (len(docs), len(data["broken"])))
for p, why in data["broken"]:
    print("  실패: %s — %s" % (p, why))

decl_total = 0
cls_count = {}
docs_with_decl = 0
docs_with_items = 0
item_total = 0
numbered_total = 0
oracle_total = 0
confirmed_total = 0
typed_total = 0
skew_total = 0
unknown_total = 0
zero_total = 0
outside_total = 0
oracle_docs = []
per_doc = []
for d in docs:
    rows = d["rows"]
    decls = d["decls"]
    decl_total += len(decls)
    for one in decls:
        cls_count[one["class"]] = cls_count.get(one["class"], 0) + 1
    if decls:
        docs_with_decl += 1
    if rows:
        docs_with_items += 1
    item_total += len(rows)
    numbered = [r for r in rows if r["number"]]
    oracle = [r for r in numbered if r["check"] == "가름 확인"]
    numbered_total += len(numbered)
    oracle_total += len(oracle)
    confirmed_total += len([r for r in rows if r["check"] == "가름 확인"])
    typed_total += len([r for r in rows if r["check"] == "번호가 본문 글자다"])
    skew_total += len([r for r in rows if r["check"] == "어긋남"])
    unknown_total += len([r for r in rows if r["check"] == "확인 불가"])
    zero_total += len([r for r in rows if r["zero_span"]])
    outside_total += len([r for r in rows if r["kind"] == "구역 밖 링크"])
    if oracle:
        oracle_docs.append((os.path.basename(d["docx"])[:24], len(oracle)))
    if rows or decls:
        per_doc.append((os.path.basename(d["docx"])[:30], len(decls), len(rows),
                        len(numbered), len(oracle),
                        len([r for r in rows if r["kind"] == "구역 밖 링크"]),
                        len([r for r in rows if r["zero_span"]])))

print()
print("선언 합 %d" % decl_total)
for k in sorted(cls_count):
    print("  %-26s %d" % (k, cls_count[k]))
print("선언이 있는 문서 %d · 항목이 있는 문서 %d" % (docs_with_decl, docs_with_items))
print("항목 합 %d (구역 밖 링크 %d)" % (item_total, outside_total))
print("번호 있음 %d · 오라클(번호∧가름확인) %d" % (numbered_total, oracle_total))
print("가름 확인 %d · 번호가 본문 글자 %d · 어긋남 %d · 확인 불가 %d"
      % (confirmed_total, typed_total, skew_total, unknown_total))
print("길이 0 책갈피로 내린 항목 %d" % zero_total)
print("오라클 자리를 가진 문서 %d: %s" % (len(oracle_docs), oracle_docs))
print()
print("| 문서 | 선언 | 항목 | 번호 | 오라클 | 구역밖 | 길이0 |")
for row in sorted(per_doc, key=lambda x: (-x[4], x[0])):
    print("| %-30s | %d | %d | %d | %d | %d | %d |" % row)
