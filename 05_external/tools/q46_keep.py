# -*- coding: utf-8 -*-
"""`r1_keep` 행(표 안에 남는 전폭 행)을 세고, 그 행의 **첫 칸이 격자 몇
열에서 시작하는가**를 가른다.

왜 이 갈림인가: Emitter 는 자르지 않은 전폭 행에서 **글자를 한 번만** 낸다
(D-48 규칙 3). 남길 칸을 **격자 0열로 고정**하면 `gridBefore` 로 앞쪽이 행
밖인 행에서 0열이 비어 글자가 어느 칸에도 남지 않는다 (F-42). 그 결함이
**어느 문서의 몇 행에서 발화하는가**는 "첫 칸이 0열이 아닌 행" 의 수와 같다.

**분모를 밝힌다** — 이 센서스는 `r1_keep` 에 실린 행을 **전부**(빈 행을
포함해) 센다. `DECISIONS.md` D-43 의 전폭 행 센서스는 `canon.full` ∧
**내용 있음**을 세므로 수가 다르다. 두 센서스가 겹치는 칸은 "0열이 아닌
행" 이다. 합성 증인은 **세지 않는다** — 코퍼스 문서만 본다.

사용법:

    find 05_external/data -name '*.docx' -not -name '~$*' | sort > /tmp/list.txt
    python3 05_external/tools/q46_keep.py /tmp/list.txt
"""

from __future__ import annotations

import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse                     # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402
from word2md.emit import grid                              # noqa: E402


def _plan_rows(node) -> list:
    got = dict(node.attrs).get("r1_keep", "")
    return [int(x) for x in got.split(",") if x]


def main(argv) -> int:
    paths = [line.rstrip("\n")
             for line in io.open(argv[0], encoding="utf-8") if line.strip()]
    rows = zero = other = docs = 0
    hit = []
    for src in paths:
        try:
            doc = parse.parse(src)
            out = pipeline.run(doc)
            done = materialize.apply(out.refined, out.tables,
                                     walk.tables(doc), pages=out.pages1)
        except Exception as exc:                           # noqa: BLE001
            print("FAIL %-22s %s" % (type(exc).__name__, src))
            continue
        tables = {site.path: site.table for site in walk.tables(doc)}
        here = 0
        for node in done.nodes:
            if node.tag != "table":
                continue
            keep = _plan_rows(node)
            table = tables.get(node.path)
            if not keep or table is None:
                continue
            shape = grid.layout(table, list(range(len(table.rows))))
            if not shape or not shape[0]:
                continue
            for index in keep:
                rows += 1
                here += 1
                line = shape[index] if index < len(shape) else []
                at = next((c for c in range(len(line))
                           if line[c] is not None), None)
                if at == 0:
                    zero += 1
                else:
                    other += 1
                    hit.append((os.path.basename(src)[:28], node.path,
                                index, at))
        if here:
            docs += 1
    print("코퍼스 — r1_keep 행 %d · 문서 %d" % (rows, docs))
    print("   첫 칸이 0열 %d · **0열이 아니다 %d**" % (zero, other))
    for row in hit:
        print("   0열 아님: %-28s %s row %d → %s열" % row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
