# -*- coding: utf-8 -*-
"""제목·캡션 문단 안의 그림이 **버려지는** 건수를 센다.

`03_src/word2md/emit.py` 의 `_paragraph` 는 위에서 `shots = _pictures(para)`
를 구하지만,

    361  if node.tag == "heading":  →  글자만 돌려준다 (shots 를 안 쓴다)
    352  if node.tag == "caption":  →  글자만 돌려준다 (shots 를 안 쓴다)

두 분기가 `shots` 를 쓰지 않는다. 그림은 Markdown 에서도 사라지고
`pen.media` 에 등록되지 않아 **바이트도 회수되지 않는다.**

4 케이스 코퍼스에서는 그림이 제목·캡션 문단 안에 든 적이 없어 드러나지
않았다.

제품 코드를 고치지 않는다 (과제 규칙 1).

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

그림 개체의 0번(버려짐)만 센다. **같은 그림이 두 번 나가는 것은 세지
않는다** — 이 도구의 수로 말할 수 있는 것은 손실뿐이다.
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
from word2md import parse, emit, materialize, ir0
from word2md.dla import pipeline, walk
from word2md.ir1 import tree
src = sys.argv[1]
out = {"src": os.path.basename(src)}
try:
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables, walk.tables(doc))
    rendered = emit.render(doc, labels, result)
    sites = {s.path: s for s in walk.paragraphs(doc)}
    lost = []
    for node in tree.build(result.nodes).nodes():
        if node.tag not in ("heading", "caption"):
            continue
        site = sites.get(node.path)
        if site is None:
            continue
        shots = [x for x in (getattr(site.para, "inlines", None) or ())
                 if isinstance(x, ir0.Drawing)]
        for shot in shots:
            lost.append([node.tag, node.path, shot.target])
    out["lost"] = lost
    out["emitted_media"] = len(rendered.media)
except BaseException as exc:
    out["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:120])
print(json.dumps(out, ensure_ascii=False))
'''.replace("__ROOT__", repr(ROOT))


def main(argv) -> int:
    dest, rest = argv[0], argv[1:]
    paths = ([l.strip() for l in open(rest[1], encoding="utf-8") if l.strip()]
             if rest and rest[0] == "--list" else rest)
    rows = []
    total = 0
    docs = 0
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
        if row.get("lost"):
            docs += 1
            total += len(row["lost"])
            print("   %-42s %d개  %s"
                  % (row["src"][:42], len(row["lost"]),
                     ", ".join("%s@%s" % (t, p) for t, p, _ in
                               row["lost"][:2])))
        if i % 50 == 0:
            print("  … %d/%d" % (i, len(paths)), flush=True)
    print()
    print("문서 %d개 · 제목·캡션 안에서 버려진 그림 %d개 (%d문서)"
          % (len(rows), total, docs))
    with open(dest, "w", encoding="utf-8") as out:
        json.dump(rows, out, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
