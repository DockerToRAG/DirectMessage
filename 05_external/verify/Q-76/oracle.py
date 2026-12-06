# -*- coding: utf-8 -*-
"""오라클 97자리 전수 감사 — 분모가 쓰레기가 아님을 보인다."""
import json
import os
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
n = 0
bad_in_body = []
no_numpr = []
zero_used = []
outside_kind = []
print("| # | 문서 | 앵커 | 번호 | 제목 | 쪽 | 본문 구간 글자 | 번호가 본문에 | numPr | lvlText |")
for doc in data["docs"]:
    for r in doc["rows"]:
        if not (r["number"] and r["check"] == "가름 확인"):
            continue
        n += 1
        print("| %d | %s | %s | %r | %r | %s | %r | %s | %s(numId=%s,ilvl=%s) | %r |"
              % (n, os.path.basename(doc["docx"])[:22], r["anchor"],
                 r["number"], r["title"][:44], r["page"] or "-",
                 (r["span"] or "")[:44], "있다" if r["number_in_body"] else "없다",
                 r["numpr_src"], r["numId"], r["ilvl"], r["lvlText"]))
        if r["number_in_body"]:
            bad_in_body.append((doc["docx"], r["anchor"], r["number"]))
        if r["numId"] is None:
            no_numpr.append((os.path.basename(doc["docx"])[:22], r["anchor"],
                             r["number"], r["numpr_src"]))
        if r["zero_span"]:
            zero_used.append((doc["docx"], r["anchor"]))
        if r["kind"] != "결과 구역":
            outside_kind.append((doc["docx"], r["anchor"]))
print()
print("오라클 자리 합 %d" % n)
print("번호가 본문 글자에 들어 있는 자리 %d %s" % (len(bad_in_body), bad_in_body))
print("본문 문단에 유효 numPr 이 **없는** 자리 %d" % len(no_numpr))
for one in no_numpr:
    print("   ", one)
print("길이 0 책갈피 내림을 쓴 오라클 자리 %d %s" % (len(zero_used), zero_used))
print("구역 밖 링크에서 나온 오라클 자리 %d %s" % (len(outside_kind), outside_kind))
