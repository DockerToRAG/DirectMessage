# -*- coding: utf-8 -*-
"""목차(`TOC N` 스타일) 문단이 **제목으로 승격**되는 건수를 센다.

`dla/headings.py:_OTHER_ROLES` 는 다른 역할을 선언한 스타일을 후보에서
뺀다. `toc1`…`toc9` 는 거기 없다. 목차 항목은 본문 제목을 **되풀이**하므로,
제목이 되면 절 경로가 두 벌 생긴다 — 청킹에서 같은 절이 두 번 나타난다.

4 케이스 코퍼스에는 목차가 없다. 측정으로 확인한다.

제품 코드를 고치지 않는다 (과제 규칙 1).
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
import json, os, re, sys
sys.path.insert(0, os.path.join(__ROOT__, "03_src"))
from word2md import parse
from word2md.dla import headings, stats as _stats, walk
TOC = re.compile("^toc[0-9]*$")
src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    doc = parse.parse(src)
    sites = walk.paragraphs(doc)
    stat = _stats.measure(tuple(s for s in sites if not s.in_table),
                          doc.default_size)
    first = next((s.path for s in sites
                  if not s.in_table and s.text.strip()), "")
    toc = promoted = 0
    examples = []
    for site in sites:
        if not TOC.match(site.para.style.key or ""):
            continue
        toc += 1
        if (headings.declared_tier(site) is not None
                or headings.is_candidate(site, stat, first)):
            promoted += 1
            if len(examples) < 3:
                examples.append(site.text.strip()[:50])
    out["toc"] = toc
    out["promoted"] = promoted
    out["examples"] = examples
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])
print(json.dumps(out, ensure_ascii=False))
'''.replace("__ROOT__", repr(ROOT))


def main(argv) -> int:
    dest, rest = argv[0], argv[1:]
    paths = ([l.strip() for l in open(rest[1], encoding="utf-8") if l.strip()]
             if rest and rest[0] == "--list" else rest)
    rows = []
    with_toc = promoted_docs = total_toc = total_promoted = 0
    for i, src in enumerate(paths, 1):
        try:
            proc = subprocess.run([sys.executable, "-I", "-c", WORKER, src],
                                  capture_output=True, timeout=LIMIT,
                                  cwd=ROOT)
            text = proc.stdout.decode("utf-8", "replace").strip()
            row = json.loads(text.splitlines()[-1]) if text else {
                "src": os.path.basename(src), "error": "출력 없음"}
        except Exception:                                  # noqa: BLE001
            row = {"src": os.path.basename(src), "error": "실패"}
        rows.append(row)
        if row.get("toc"):
            with_toc += 1
            total_toc += row["toc"]
            total_promoted += row["promoted"]
            if row["promoted"]:
                promoted_docs += 1
                print("   %-42s 목차 %-4d → 제목 %-4d  %s"
                      % (row["src"][:42], row["toc"], row["promoted"],
                         (row["examples"] or [""])[0][:34]))
        if i % 50 == 0:
            print("  … %d/%d" % (i, len(paths)), flush=True)
    print()
    print("문서 %d개 · 목차 있는 문서 %d개 · 승격이 일어난 문서 %d개"
          % (len(rows), with_toc, promoted_docs))
    print("목차 문단 %d개 중 제목으로 승격 %d개 (%.1f%%)"
          % (total_toc, total_promoted,
             100.0 * total_promoted / total_toc if total_toc else 0))
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
