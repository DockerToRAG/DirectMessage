# -*- coding: utf-8 -*-
"""`run_invariants.py` 의 결과 둘 이상을 **같은 분모로** 견준다.

**왜 있는가.** 코드가 바뀐 뒤 외부 문서의 불변식 위반이 줄거나 늘었는지
보려면 전후를 견줘야 하는데, 두 측정의 문서 집합이 다르면(코퍼스에 문서가
추가된다) 수만 비교해서는 **어느 쪽이 분모 탓인지 알 수 없다.** 실측으로
겪었다 — 11-19 전문 300문서와 11-28 측정 305문서를 수로만 견주어 I6
`14 → 6` 을 "U-2 가 9문서를 고쳤다" 로 읽을 뻔했다. 교집합으로 보면
11-19 → U-2직전이 `14 → 14` 였고 **U-2 의 몫은 그 뒤의 −9** 다.

그래서 이 도구는 **교집합을 분모로 고정하고** 문서 이름까지 낸다.

    python3 05_external/tools/inv_diff.py <이름>=<결과.jsonl> ...

이름은 보고에 쓰는 꼬리표다. 둘을 주면 전후, 셋을 주면 두 구간을 낸다.
**교집합 밖 문서는 따로 적는다** — 버리지 않는다.

`KNOWN`(D-61) 대조는 하지 않는다. 그것은 `04_check/invariants.py` 의
일이고, 이 도구는 외부 문서의 **변화**만 본다.
"""

from __future__ import annotations

import json
import os
import sys


def load(path: str) -> dict:
  rows = {}
  with open(path, encoding="utf-8") as handle:
    for line in handle:
      line = line.strip()
      if line:
        row = json.loads(line)
        rows[row["src"]] = row
  return rows


def violations(rows: dict, name: str, scope) -> set:
  """`name` 불변식을 어긴 문서. 메시지가 빈 문자열이면 통과다."""
  return {src for src in scope
          if (rows[src].get("notes") or {}).get(name)}


def main(argv) -> int:
  if len(argv) < 2:
    print(__doc__)
    return 2
  sets = []
  for item in argv:
    tag, _, path = item.partition("=")
    if not path:
      print("꼴이 틀렸다: %r — <이름>=<경로> 로 준다" % item)
      return 2
    sets.append((tag, load(path)))

  scope = set.intersection(*[set(rows) for _, rows in sets])
  print("교집합 분모 **%d문서** (각 %s)"
        % (len(scope), " · ".join("%s=%d" % (t, len(r)) for t, r in sets)))
  for tag, rows in sets:
    extra = sorted(set(rows) - scope)
    if extra:
      print("  %s 에만 있는 %d문서: %s"
            % (tag, len(extra), ", ".join(s[:22] for s in extra)))
    broken = sorted(s for s, r in rows.items() if r.get("error"))
    if broken:
      print("  %s 에서 재지 못한 %d문서: %s"
            % (tag, len(broken), ", ".join(broken)))

  names = sorted({n for _, rows in sets for src in scope
                  for n in (rows[src].get("notes") or {})})
  head = "".join("%8s" % tag for tag, _ in sets)
  print("\n%-24s%s   구간별 (고쳐짐 · 깨짐)" % ("불변식", head))
  for name in names:
    counts = [violations(rows, name, scope) for _, rows in sets]
    line = "".join("%8d" % len(one) for one in counts)
    spans = []
    for idx in range(len(counts) - 1):
      was, now = counts[idx], counts[idx + 1]
      spans.append("%s→%s −%d+%d" % (sets[idx][0], sets[idx + 1][0],
                                     len(was - now), len(now - was)))
    print("%-24s%s   %s" % (name, line, " · ".join(spans)))
    for idx in range(len(counts) - 1):
      was, now = counts[idx], counts[idx + 1]
      for src in sorted(was - now):
        print("    고쳐짐 [%s→%s] %s" % (sets[idx][0], sets[idx + 1][0], src[:24]))
      for src in sorted(now - was):
        note = (sets[idx + 1][1][src].get("notes") or {})[name]
        print("    깨짐!! [%s→%s] %s : %s"
              % (sets[idx][0], sets[idx + 1][0], src[:24], note[:90]))
  return 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
