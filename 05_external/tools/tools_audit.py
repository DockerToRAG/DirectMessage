# -*- coding: utf-8 -*-
"""`TOOLS.md` 의 등록(줄 수 · sha256)을 실제 파일과 전수 대조한다.

**왜 있는가.** 도구 동결만 사람의 기억에 맡겨져 있었다. 다른 동결
(Λ · IR₁ · 산출물)은 `04_check/` 가 기계로 지키는데 이것은 그렇지
않아서, 2026-11-28 의 첫 전수 대조에서 **90개 중 13개가 어긋나 있었다**
(11-23 부터 쌓인 것이다). 그 일을 되풀이하지 않기 위한 도구다.

**규약 둘을 지킨다.**

1. 이 파일은 등록을 **지우지 않고 추가한다** — 앞 절은 그 시점의 기록
   이다. 그러므로 대조는 각 도구의 **마지막 등록**만 본다.
2. 등록이 없는 도구도 어긋남이다. 측정 도구는 전부 등록돼야 한다.

    python3 05_external/tools/tools_audit.py
    python3 05_external/tools/tools_audit.py --rows <도구...>

`--rows` 는 갱신할 등록 줄을 이 파일 형식으로 낸다. 사람이 사유와 함께
`TOOLS.md` 에 붙인다 — 이 도구는 `TOOLS.md` 를 **쓰지 않는다.** 사유 없는
갱신을 기계가 하면 동결의 뜻이 사라진다.

끝값: 어긋남이 없으면 0, 있으면 1.
"""

from __future__ import annotations

import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
MD = os.path.join(ROOT, "05_external", "TOOLS.md")
ROW = re.compile(r"^\| `([a-z0-9_]+\.py)` \| (\d+) \| `([0-9a-f]{64})` \|")


def measure(name: str) -> tuple:
  """(줄 수, sha256). 파일이 없으면 (-1, "")."""
  path = os.path.join(HERE, name)
  if not os.path.isfile(path):
    return (-1, "")
  with open(path, "rb") as handle:
    blob = handle.read()
  return (blob.decode("utf-8").count("\n"), hashlib.sha256(blob).hexdigest())


def registry() -> dict:
  """도구 이름 → (줄 번호, 줄 수, sha256). **마지막 등록**만 남긴다."""
  last = {}
  with open(MD, encoding="utf-8") as handle:
    for num, line in enumerate(handle, 1):
      found = ROW.match(line)
      if found:
        last[found.group(1)] = (num, int(found.group(2)), found.group(3))
  return last


def rows(names) -> int:
  for name in sorted(names):
    stem = name if name.endswith(".py") else name + ".py"
    lines, digest = measure(stem)
    if lines < 0:
      print("| `%s` | ? | 파일이 없다 |" % stem)
    else:
      print("| `%s` | %d | `%s` |" % (stem, lines, digest))
  return 0


def main(argv) -> int:
  if argv and argv[0] == "--rows":
    return rows(argv[1:])

  last = registry()
  found = sorted(f for f in os.listdir(HERE) if f.endswith(".py"))
  bad = []
  for name in found:
    if name not in last:
      bad.append((name, "등록 없음", "", ""))
      continue
    num, lines, digest = last[name]
    real_lines, real_digest = measure(name)
    if (real_lines, real_digest) != (lines, digest):
      bad.append((name, "%d줄 → %d줄" % (lines, real_lines),
                  digest[:12], real_digest[:12]))
  for name in sorted(set(last) - set(found)):
    bad.append((name, "은퇴한 도구가 등록에 남았다", "", ""))

  print("도구 %d개 · 마지막 등록 %d개 · 어긋남 %d개"
        % (len(found), len(last), len(bad)))
  for name, why, old, new in bad:
    print("  %-28s %-26s %s%s"
          % (name, why, old, " → " + new if new else ""))
  if bad:
    print("\n어긋난 등록은 `TOOLS.md` 에 **사유와 함께** 새 절로 적는다."
          " 앞 절은 지우지 않는다.")
    print("갱신할 줄:  python3 %s --rows %s"
          % (os.path.relpath(__file__, ROOT),
             " ".join(n[:-3] for n, _, _, _ in bad[:6])))
  return 1 if bad else 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
