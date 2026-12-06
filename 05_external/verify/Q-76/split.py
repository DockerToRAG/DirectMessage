# -*- coding: utf-8 -*-
"""㉠/㉡ 를 문서 단위로 가른다 + 선언마다 지시를 찍는다."""
import json
import os
import sys

data = json.load(open(sys.argv[1], encoding="utf-8"))
print("| 문서 | 선언# | \\h | 분류 | 링크 | _Toc링크 | 런 | 결과문단 | 지시 |")
rows = []
for d in data["docs"]:
    if not d["decls"]:
        continue
    for one in d["decls"]:
        rows.append((os.path.basename(d["docx"])[:26], one["seq"],
                     "예" if one["has_h"] else "없다", one["class"],
                     one["links"], one["toc_links"], one["runs"],
                     one["paras"], one["instr"][:70]))
for r in sorted(rows):
    print("| %-26s | %d | %s | %s | %d | %d | %d | %d | %s |" % r)

print()
doc_cls = {}
for d in data["docs"]:
    if not d["decls"]:
        continue
    classes = {one["class"] for one in d["decls"]}
    old_eye = any(one["class"] == "옛 눈이 본다" for one in d["decls"])
    # 옛 눈은 문서 전체에서 `_Toc` 하이퍼링크를 본다 (결과 구역 밖도)
    outside = any(r["kind"] == "구역 밖 링크" for r in d["rows"])
    key = ("옛 눈이 본다" if (old_eye or outside)
           else ("㉡" if "㉡ 앵커가 _Toc 아니다" in classes else "㉠"))
    doc_cls.setdefault(key, []).append(os.path.basename(d["docx"])[:26])
for k in sorted(doc_cls):
    print("%s — %d 문서: %s" % (k, len(doc_cls[k]), sorted(doc_cls[k])))
