# -*- coding: utf-8 -*-
"""불변식 I1′·I2·I3·I4·I6 을 **외부 문서**에 돌린다.

`04_check/invariants.py` 는 `00_test/**/*.docx` 를 자동으로 찾으므로 외부
입력을 받지 못한다. 그 파일을 **고치지 않고** (과제 규칙 3) `_INVARIANTS`
목록과 함수들만 빌려 쓴다.

문서마다 별도 프로세스로 돌린다 — 믿을 수 없는 입력이고 `_SRC` 가 모듈
전역이라 한 프로세스에 쌓으면 메모리가 는다.

    python3 05_external/tools/run_invariants.py <결과.jsonl> --list <목록>
"""

from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
LIMIT = 90

WORKER = """
import json, os, sys, importlib.util
ROOT = __ROOT__
sys.path.insert(0, os.path.join(ROOT, "03_src"))
spec = importlib.util.spec_from_file_location(
    "check_inv", os.path.join(ROOT, "04_check", "invariants.py"))
inv = importlib.util.module_from_spec(spec); spec.loader.exec_module(inv)
from word2md import parse
from word2md.dla import pipeline
src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    doc = parse.parse(src)
    inv._SRC[id(doc)] = src
    labels = pipeline.run(doc)
    out["notes"] = {name: (fn(doc, labels) or "")[:160]
                    for name, fn in inv._INVARIANTS}
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:140])
print(json.dumps(out, ensure_ascii=False))
""".replace("__ROOT__", repr(ROOT))


def main(argv) -> int:
    dest, rest = argv[0], argv[1:]
    if rest and rest[0] == "--list":
        paths = [l.strip() for l in open(rest[1], encoding="utf-8")
                 if l.strip()]
    else:
        paths = rest
    rows = []
    bad = {}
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
        except (ValueError, IndexError):
            row = {"src": os.path.basename(src), "error": "출력이 JSON 아님"}
        for name, note in (row.get("notes") or {}).items():
            if note:
                bad[name] = bad.get(name, 0) + 1
        rows.append(row)
        if i % 25 == 0:
            print("  … %d/%d" % (i, len(paths)), flush=True)
    with open(dest, "w", encoding="utf-8") as out:
        for row in rows:
            out.write(json.dumps(row, ensure_ascii=False) + "\n")
    ok = [r for r in rows if "notes" in r]
    print("문서 %d개 · 불변식을 잰 것 %d개 · 재지 못한 것 %d개"
          % (len(rows), len(ok), len(rows) - len(ok)))
    print("위반:", bad or "없음")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
