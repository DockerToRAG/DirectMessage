# -*- coding: utf-8 -*-
"""잎 목록만 검사기 `emitted._leaves` 에서 받고, **정규형과 커서 루프는 내 코드**다.

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

검사기의 커서 루프를 그대로 돌리므로 **같은 빈자리를 물려받는다** — 0번만
보고 2번 이상(중복)은 세지 않는다.
"""
import importlib.util
import os
import sys

ROOT = os.path.abspath(sys.argv[1])
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from v_flat import flat                                      # noqa: E402

spec = importlib.util.spec_from_file_location(
    "chk_emitted", os.path.join(ROOT, "04_check", "emitted.py"))
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)
from word2md import parse                                    # noqa: E402

for case in sys.argv[2:]:
    docx = os.path.join(ROOT, "00_test", "witness", case + ".docx")
    md_path = os.path.join(os.path.dirname(HERE), "out", case + ".md")
    _, _, _, leaves = chk._leaves(parse.parse(docx))
    page = flat(open(md_path, encoding="utf-8").read())
    print("== %s 잎 %d  정규형 길이 %d" % (case, len(leaves), len(page)))
    cursor = {"body": 0, "notes": 0}
    for i, (family, path, body) in enumerate(leaves):
        where = page.find(body, cursor[family])
        if where < 0:
            print("  어긋남 자리 %d/%d  %-44s cursor=%d  find(.,0)=%d"
                  % (i, len(leaves), path, cursor[family], page.find(body)))
        else:
            cursor[family] = where + len(body)
