# -*- coding: utf-8 -*-
"""I5′(선형 확장 무관성)을 **외부 문서**에 돌린다.

`04_check/order.py:same(doc)` 를 그대로 부른다 (수정하지 않는다 — 규칙 3).
의존 그래프를 지키는 모든 패스 순서(선형 확장 16개)가 **같은 출력**을
내는가를 묻는다. 이것이 이 프로젝트의 독특한 주장이고, 외부 문서에서도
서는지는 재 봐야 안다.

    python3 05_external/tools/run_order.py <결과.jsonl> --list <목록>
"""

from __future__ import annotations

import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIMIT = 180

WORKER = '''
import json, os, sys, importlib.util
ROOT = __ROOT__
sys.path.insert(0, os.path.join(ROOT, "03_src"))
spec = importlib.util.spec_from_file_location(
    "check_order", os.path.join(ROOT, "04_check", "order.py"))
mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
from word2md import parse
src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    out["same"] = bool(mod.same(parse.parse(src)))
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])
print(json.dumps(out, ensure_ascii=False))
'''.replace("__ROOT__", repr(ROOT))


def main(argv) -> int:
    dest, rest = argv[0], argv[1:]
    paths = ([l.strip() for l in open(rest[1], encoding="utf-8") if l.strip()]
             if rest and rest[0] == "--list" else rest)
    rows = []
    bad = []
    for i, src in enumerate(paths, 1):
        try:
            proc = subprocess.run([sys.executable, "-I", "-c", WORKER, src],
                                  capture_output=True, timeout=LIMIT,
                                  cwd=ROOT)
            text = proc.stdout.decode("utf-8", "replace").strip()
            row = json.loads(text.splitlines()[-1]) if text else {
                "src": os.path.basename(src), "error": "출력 없음"}
        except subprocess.TimeoutExpired:
            row = {"src": os.path.basename(src), "error": "TIMEOUT"}
        except Exception:                                  # noqa: BLE001
            row = {"src": os.path.basename(src), "error": "실패"}
        rows.append(row)
        if row.get("same") is False:
            bad.append(row["src"])
            print("   **어긋남** %s" % row["src"])
        if i % 25 == 0:
            print("  … %d/%d" % (i, len(paths)), flush=True)
    measured = [r for r in rows if "same" in r]
    print()
    print("문서 %d개 · 잰 것 %d개 · 재지 못한 것 %d개 · **I5′ 어긋남 %d개**"
          % (len(rows), len(measured), len(rows) - len(measured), len(bad)))
    with open(dest, "w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
