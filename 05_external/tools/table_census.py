# -*- coding: utf-8 -*-
"""표 분류가 외부 문서에서 어떻게 발화하는지 센다 (D-03 · D-05 범위).

D-03 의 근거는 **우리 코퍼스 35 표**다 (`ir1_schema.md` §퇴화). 그 35 표
에서는 퇴화 4 건이 전부 진짜 배치용이었다. 외부에서 같은 비율인지는
세어 봐야 안다.

분류만 센다. 옳고 그름을 여기서 정하지 않는다 — 정답이 없다.
"""

from __future__ import annotations

import collections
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
from word2md import parse
from word2md.dla import pipeline
src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    out["tables"] = [[t.kind, t.source, t.rows, t.cols] for t in labels.tables]
except BaseException as exc:
    out["error"] = type(exc).__name__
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
            rows.append(json.loads(text.splitlines()[-1]) if text
                        else {"src": os.path.basename(src),
                              "error": "출력 없음"})
        except Exception:                                  # noqa: BLE001
            rows.append({"src": os.path.basename(src), "error": "실패"})
        if i % 50 == 0:
            print("  … %d/%d" % (i, len(paths)), flush=True)
    kinds = collections.Counter()
    shape = collections.Counter()
    for row in rows:
        for kind, source, nrows, ncols in row.get("tables") or []:
            kinds[kind] += 1
            if kind.startswith("degenerate"):
                shape[(nrows, ncols)] += 1
    total = sum(kinds.values())
    print("문서 %d개 · 표 %d개" % (len(rows), total))
    for kind, n in kinds.most_common():
        print("   %-18s %5d  (%.1f%%)" % (kind, n, 100.0 * n / total
                                          if total else 0))
    if shape:
        print("   퇴화 표의 모양 (행×열) 상위:")
        for (r, c), n in shape.most_common(6):
            print("      %d×%-3d %4d" % (r, c, n))
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
