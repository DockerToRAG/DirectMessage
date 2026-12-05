# -*- coding: utf-8 -*-
"""`data` 표에서 **전폭 병합**(F-21)과 **다단 머리 행**(F-22)을 센다.

둘 다 `data` 로 분류된 표에서만 문제가 된다 — 다른 라벨은 `_data_table` 을
거치지 않거나(퇴화·격자는 풀린다) 행 묶음으로 나간다(`key_value`).

## `heady` 를 여기서 다시 구현한다

`dla/stats.py:header_row` 는 "첫 행이 heady ∧ **나머지 행 중 heady 가
없음**" 이다. `heady` 자체는 내보내지 않으므로 같은 규칙을 이 파일에
따로 적는다. 제품 상수를 읽어 와 기댓값을 만들지 않는다 (`AGENTS.md`
§6.5) — 규칙이 바뀌면 이 측정이 **어긋나야** 한다.

    python3 05_external/tools/table_merge_header.py <출력.json> <경로...>

## 세는 갈래 — **중복 쪽만** (AGENTS.md §6.6)

2번 이상(중복)은 센다. 0번(손실)과 1번은 **세지 않는다** — 같은 자리에서
글자가 한 번도 나가지 않아도 이 도구의 어느 칸에도 나타나지 않는다. 이
도구의 수로 말할 수 있는 것은 중복뿐이다.

`ℓ=1` 은 `span < 2` 로 걸러지므로 **0번을 묻는 칸이 아예 없다.**
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

WORKER = '''
import json, os, sys
sys.path.insert(0, os.path.join(__ROOT__, "03_src"))
sys.path.insert(0, os.path.join(__ROOT__, "05_external", "tools"))
from word2md import ir0, parse
from word2md.dla import pipeline, stats, walk
import fullrow


def cell_text(cell):
    out = []
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for inner in row.cells:
                    out.append(cell_text(inner))
        elif isinstance(block, ir0.Sdt):
            for inner in block.blocks:
                if isinstance(inner, ir0.Paragraph):
                    out.append(inner.text)
    return "".join(out)


def shaded(cell):
    shd = cell.props.get("tcPr/shd")
    if shd is None:
        return False
    return not (shd.get("fill", "auto") in ("auto", "")
                and shd.val in ("clear", "nil", ""))


def bold(cell):
    paras = [b for b in cell.blocks
             if isinstance(b, ir0.Paragraph) and b.text.strip()]
    return bool(paras) and all(stats.para_bold(p) for p in paras)


def heady(row):
    return bool(row.cells) and all(bold(c) or shaded(c) for c in row.cells)


src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    by_path = {s.path: s.table for s in walk.tables(doc)}
    full, header, tally = [], [], 0
    for label in labels.tables:
        if label.kind != "data":
            continue
        table = by_path.get(label.path)
        if table is None:
            continue
        tally += 1
        # 전폭 행의 정의는 `fullrow` 한 곳에 있다. 덮은 칸은 그 행의
        # 행 밖이 아닌 칸의 수이고 격자 폭이 아니다
        width = fullrow.width_of(table)
        wide = fullrow.full_cells(table)
        if width > 1:
            seats = {id(cell) for _r, cell, _s in wide}
            for r, cell, span in wide:
                text = cell_text(cell)
                other = [len(cell_text(c))
                         for row2 in table.rows
                         for c in row2.cells
                         if id(c) not in seats]
                other.sort()
                full.append({"path": label.path, "row": r,
                             "rows": len(table.rows),
                             "span": span, "width": width,
                             "chars": len(text),
                             "text": text[:80],
                             "median_other": (other[len(other) // 2]
                                              if other else 0),
                             "added": (span - 1) * len(text)})
        rows = table.rows
        flags = [heady(r) for r in rows]
        prefix = 0
        for flag in flags:
            if not flag:
                break
            prefix += 1
        if prefix >= 2:
            header.append({"path": label.path,
                           "prefix": prefix,
                           "heady": sum(1 for f in flags if f),
                           "later": sum(1 for f in flags[prefix:] if f),
                           "rows": len(rows),
                           "header_row": bool(stats.header_row(table))})
    out["data_tables"] = tally
    out["full_width"] = full
    out["multi_header"] = header
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, exc)
print(json.dumps(out, ensure_ascii=False))
'''.replace("__ROOT__", repr(ROOT))


def main(argv) -> int:
    if len(argv) < 2:
        print("사용: table_merge_header.py <출력.json> <경로...>")
        return 2
    dest, paths = argv[0], sorted(argv[1:])
    rows = []
    for index, src in enumerate(paths, 1):
        done = subprocess.run([sys.executable, "-I", "-c", WORKER, src],
                              capture_output=True, text=True, timeout=180)
        try:
            rows.append(json.loads(done.stdout.strip().splitlines()[-1]))
        except (ValueError, IndexError):
            rows.append({"src": os.path.basename(src), "error": "worker"})
        if index % 100 == 0:
            print("  … %d/%d" % (index, len(paths)))
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)

    ok = [r for r in rows if "error" not in r]
    docs_full = [r for r in ok if r["full_width"]]
    docs_head = [r for r in ok if r["multi_header"]]
    full = [f for r in ok for f in r["full_width"]]
    head = [h for r in ok for h in r["multi_header"]]
    print()
    print("경로 %d개 · 잰 것 %d개 · 실패 %d개"
          % (len(paths), len(ok), len(rows) - len(ok)))
    print("`data` 표 %d개" % sum(r["data_tables"] for r in ok))
    print()
    print("F-21 전폭 병합 행 %d행 · %d문서 · 더해진 글자 %d자"
          % (len(full), len(docs_full), sum(f["added"] for f in full)))
    if full:
        worst = max(full, key=lambda f: f["span"])
        print("     최대 되풀이 %d/%d (%s %s 행%d)"
              % (worst["span"], worst["width"], "",
                 worst["path"], worst["row"]))
        big = max(full, key=lambda f: f["added"])
        print("     한 행이 더한 글자 최대 %d자 (%s 행%d · %d자 × %d)"
              % (big["added"], big["path"], big["row"], big["chars"],
                 big["span"] - 1))
    miss = [h for h in head if not h["header_row"]]
    body = [h for h in miss if h["prefix"] < h["rows"]]
    print("F-22 머리 행 연속 2행 이상 %d표 · %d문서"
          % (len(head), len(docs_head)))
    print("     그중 `header_row` 거짓 %d표 · 본문 행이 남는 것 %d표"
          % (len(miss), len(body)))
    if body:
        worst = max(body, key=lambda h: h["prefix"])
        print("     최대 머리 %d행 / %d행 (%s)"
              % (worst["prefix"], worst["rows"], worst["path"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
