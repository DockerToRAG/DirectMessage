# -*- coding: utf-8 -*-
"""결정 항목 4건의 **근거를 센다.** 고치지 않는다 (과제 규칙 1).

`DEFECTS.md` §7 의 D-9 · D-10 · D-2 · D-12 는 "무엇이 옳은지" 를 정해야
고칠 수 있다. 정하려면 **각 선택이 무엇을 바꾸는지** 알아야 한다. 이
파일은 그것만 센다.

조건식을 복제하지 않는다 — `dla/tables.py` 와 `dla/headings.py` 의 공개
함수를 그대로 불러 **바깥에서 다시 평가**한다.

    D-9   `글자 있는 행=1` 규칙을 빼면 어느 표가 어떻게 바뀌는가
          — **D-27 로 규칙을 뺐다.** `dla/tables.filled_rows` 가 없어졌고
          이 갈래는 은퇴했다. 아래 수치는 규칙이 있던 때의 것이다
    D-10  `outlineLvl` 과 스타일 이름이 **충돌**하는 문단이 몇 개인가
    D-2   `abstract` 로 분류된 표가 **요약 박스인가 키-값 표인가**
    D-12  `첫 문단` 신호 하나로 생긴 제목이 **진짜 제목인가**
          — **D-30 으로 신호를 없앴다.** 이 갈래는 이제 항상 0 이다

    python3 05_external/tools/decide.py <결과.json> --list <목록>
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIMIT = 90

WORKER = '''
import json, os, sys
sys.path.insert(0, os.path.join(__ROOT__, "03_src"))
from word2md import parse, ir0
from word2md.dla import headings, stats as _stats, tables as dtab, walk

src = sys.argv[1]
out = {"src": os.path.basename(src), "d9": [], "d10": [], "d2": [],
       "d12": []}
try:
    doc = parse.parse(src)
    sites = walk.paragraphs(doc)
    tsites = walk.tables(doc)
    labels = dtab.classify(tsites)
    byid = {t.path: t for t in labels}

    def cell_texts(table):
        out = []
        for row in table.rows:
            for cell in row.cells:
                txt = "".join(
                    b.text for b in cell.blocks
                    if isinstance(b, ir0.Paragraph)).strip()
                out.append(txt)
        return out

    for site in tsites:
        table = site.table
        rows, cols = dtab.dimensions(table)
        # D-27 로 `filled_rows` 가 사라졌다. 없으면 이 갈래를 건너뛴다
        filled = (dtab.filled_rows(table)
                  if hasattr(dtab, "filled_rows") else None)
        label = byid.get(site.path)
        if label is None:
            continue
        texts = [t for t in cell_texts(table) if t]

        # D-9 — `글자 있는 행=1` 만으로 퇴화가 된 표
        if (filled is not None and rows != 1 and filled == 1
                and label.kind == "degenerate_row"):
            out["d9"].append({
                "path": site.path, "rows": rows, "cols": cols,
                "filled": filled, "texts": texts[:6],
                "nonempty_cells": len(texts)})

        # D-2 — abstract 로 분류된 표
        if label.kind == "abstract":
            first_col = []
            for row in table.rows:
                if not row.cells:
                    continue
                txt = "".join(b.text for b in row.cells[0].blocks
                              if isinstance(b, ir0.Paragraph)).strip()
                first_col.append(txt)
            out["d2"].append({
                "path": site.path, "rows": rows, "cols": cols,
                "nonempty_cells": len(texts),
                "first_col": [t[:40] for t in first_col if t],
                "texts": [t[:60] for t in texts[:6]]})

    # D-10 — outlineLvl 과 스타일 이름이 충돌하는 문단
    for site in sites:
        style = site.para.style
        found = headings._HEADING_N.match(style.key or "")
        if not found:
            continue
        by_name = int(found.group(1)) - 1
        declared = site.para.outline
        if declared is None:
            declared = style.outline
        if declared is None or declared == by_name:
            continue
        out["d10"].append({"path": site.path, "style": style.key,
                           "by_name": by_name, "outline": declared,
                           "text": site.text.strip()[:60]})

    # D-12 — **은퇴했다 (D-30).** 재는 대상인 `site.path == first` 신호가
    # `is_candidate` 에서 사라졌다. 조건을 다시 쓰면 "다른 다섯 중 아무것도
    # 걸리지 않은 첫 문단" 을 세는 것이 되는데, 그것은 이제 제목이 아니므로
    # 셀 것이 없다. 과거 수치는 `DEFECTS.md` F-12 와 `D12_CRITERION.md` 에 있다.
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])
print(json.dumps(out, ensure_ascii=False))
'''.replace("__ROOT__", repr(ROOT))


def main(argv) -> int:
    dest, rest = argv[0], argv[1:]
    paths = ([l.strip() for l in open(rest[1], encoding="utf-8") if l.strip()]
             if rest and rest[0] == "--list" else rest)
    rows = []
    for i, src in enumerate(paths, 1):
        try:
            proc = subprocess.run([sys.executable, "-I", "-c", WORKER, src],
                                  capture_output=True, timeout=LIMIT,
                                  cwd=ROOT)
            text = proc.stdout.decode("utf-8", "replace").strip()
            row = json.loads(text.splitlines()[-1]) if text else {
                "src": os.path.basename(src), "error": "출력 없음"}
        except Exception:                                  # noqa: BLE001
            row = {"src": os.path.basename(src),
                   "error": proc.stderr.decode("utf-8", "replace")[-120:]
                   if "proc" in dir() else "실패"}
        rows.append(row)
        if i % 50 == 0:
            print("  … %d/%d" % (i, len(paths)), flush=True)
    done = [r for r in rows if "error" not in r]
    print("파일 %d개 · 잰 것 %d개 · 재지 못한 것 %d개"
          % (len(rows), len(done), len(rows) - len(done)))
    for key, name in (("d9", "D-9  `글자 있는 행=1` 만으로 퇴화"),
                      ("d10", "D-10 outlineLvl ↔ 스타일 이름 충돌"),
                      ("d2", "D-2  abstract 로 분류된 표"),
                      ("d12", "D-12 `첫 문단` 신호 하나로 생긴 제목")):
        n = sum(len(r.get(key) or []) for r in done)
        d = sum(1 for r in done if r.get(key))
        print("   %-34s %4d건 · %3d문서" % (name, n, d))
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    print("→", os.path.relpath(dest, ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
