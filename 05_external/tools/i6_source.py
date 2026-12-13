# -*- coding: utf-8 -*-
"""I6(트리 적형성) 위반 자리의 제목이 **선언**인가 **추론**인가를 센다.

> **옛 정의를 잰다 — 멈춤** (Q-59a · 2026-12-13). 이 도구는 I6 을 **트리
> 적형성**(Materialize 이전 태그 열로 지은 트리에서 부모 수준 < 자식 수준)으로
> 읽고 그 판정을 여기 복제했다. I6 은 이제 **IR₁ 문서 문법**이다
> (`04_check/invariants.py` `_grammar` · D-129 · D-145 · Q-93) — 이름도
> `I6 문서 문법` 으로, 메시지도 `문법 위반 N건` 으로 바뀌어 아래 `I6` ·
> `COUNT` 가 지금 제품의 결과와 맞지 않는다. 지금 제품의 값을 내는 데 쓰지
> 않는다. 앞선 수치는 그 시점의 제품으로 낸 것이다.

**왜 있는가.** F-13 은 "표 안에 제목이 생겨 부모보다 깊지 않다" 는 결함
이다. 원인이 둘일 수 있다 — 표 칸의 문단을 **추론**으로 제목으로 본 것,
또는 그 문단에 제목이 **선언**돼 있는 것. 고치는 길이 전혀 다르다.
추론이면 판정을 좁히면 되고, 선언이면 **원문이 그렇게 적혀 있으므로**
표를 어떻게 볼 것인가의 문제가 된다.

U-2 규칙 ①(D-72)이 표 안 추론을 막은 뒤 **남은 위반이 전부 선언**임이
이 도구로 드러났다.

    python3 05_external/tools/i6_source.py <결과.jsonl> [--data <경로>]

`결과.jsonl` 은 `run_invariants.py` 의 산출이다. 거기 적힌 I6 메시지에서
블록 경로를 뽑고, 그 문서를 다시 돌려 각 자리의 `why`(판정 근거)를 센다.
문서는 `--data` 아래에서 파일 이름으로 찾는다.

**전수를 본다.** `04_check/invariants.py` 의 I6 메시지는 건수는 세지만
**자리는 앞 3곳만** 적는다(`bad[:3]`). 그래서 메시지를 믿지 않고 트리를
직접 순회해 위반 자리를 전부 찾는다. 판정식은 I6 의 정의 그대로다 —
`02_docs/spec/invariants.md`: 자식 절의 수준이 부모보다 **작거나 같으면**
깨진 것이다 (건너뜀 `1 → 3` 은 적형이다).

**복제 위험을 교차 확인한다.** 판정을 여기서 다시 쓰므로 `_i6` 와
어긋날 수 있다. 그래서 건수를 메시지의 건수와 견주고, 메시지에 적힌
자리가 이 도구의 목록에 **들어 있는지** 본다. 어긋나면 그 사실을 찍는다
— 기준은 `04_check/invariants.py` 쪽이다.
"""

from __future__ import annotations

import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

I6 = "I6 트리 적형성"

# `headings.declared_tier` 가 내는 근거 **넷**이다. 제품 코드에서 읽지 않고
# **글자로 적는다** (AGENTS.md §6.5) — 제품이 이름을 바꾸면 분류가 조용히
# 따라가는 것을 막는다. 여기 없는 근거가 나오면 "모르는 근거" 로 찍고
# 끝값 1 을 낸다.
DECLARED = ("문단outlineLvl", "스타일outlineLvl", "w:name", "Title")
# 추론은 `is_candidate` 를 통과해 붙는다. 근거 이름이 위 넷이 아니다.
SITE = re.compile(r"'([^']+?) 부모")
COUNT = re.compile(r"적형성 깨짐 (\d+)건")


def all_sites(refined) -> list:
  """I6 를 어긴 자리 **전부**. (경로, 부모수준, 자식수준) 의 목록이다.

  판정식은 I6 의 정의다 — 자식 절의 수준이 부모보다 작거나 같으면 깨진
  것이다. `04_check/invariants.py:_i6` 와 같아야 한다.
  """
  from word2md.ir1 import tree
  bad = []

  def visit(node, parent_level):
    for member in node.members:
      if not isinstance(member, tree.Group):
        continue
      if member.kind == "section":
        if member.level <= parent_level:
          bad.append((member.head, parent_level, member.level))
        visit(member, member.level)
      else:
        visit(member, parent_level)

  visit(tree.build(refined), 0)
  return bad


def find_docs(data_root: str) -> dict:
  """파일 이름 → 전체 경로. 코퍼스를 한 번만 훑는다."""
  table = {}
  for base, _, files in os.walk(data_root):
    for name in sorted(files):
      if name.endswith(".docx") and not name.startswith("~$"):
        table.setdefault(name, os.path.join(base, name))
  return table


def main(argv) -> int:
  if not argv:
    print(__doc__)
    return 2
  dest = argv[0]
  data_root = os.path.join(ROOT, "05_external", "data")
  if "--data" in argv:
    data_root = argv[argv.index("--data") + 1]

  rows = []
  with open(dest, encoding="utf-8") as handle:
    for line in handle:
      line = line.strip()
      if line:
        rows.append(json.loads(line))

  wanted, total = {}, {}
  for row in rows:
    note = (row.get("notes") or {}).get(I6)
    if note:
      wanted[row["src"]] = SITE.findall(note)
      found = COUNT.search(note)
      total[row["src"]] = int(found.group(1)) if found else -1

  docs = find_docs(data_root)
  from word2md import parse
  from word2md.dla import pipeline

  tally = collections.Counter()
  missing = collections.Counter()
  clash = []
  whole = sum(v for v in total.values() if v >= 0)
  print("I6 를 어긴 문서 **%d개** · 위반 **%d건** (메시지 기준) — 자리는 "
        "트리를 직접 순회해 **전수**로 본다" % (len(wanted), whole))
  seen_total = 0
  for src in sorted(wanted):
    path = docs.get(src)
    if path is None:
      print("  %-26s 문서를 찾지 못했다" % src[:24])
      continue
    labels = pipeline.run(parse.parse(path))
    seen = {item.path: item for item in labels.refined}
    sites = all_sites(labels.refined)
    seen_total += len(sites)
    mark = "" if len(sites) == total[src] else \
        "  ⚠ 메시지는 %d건" % total[src]
    print("== %s (%d건)%s" % (src[:24], len(sites), mark))
    if len(sites) != total[src]:
      clash.append((src, total[src], len(sites)))
    paths = {site for site, _, _ in sites}
    for site in wanted[src]:
      if site not in paths:
        clash.append((src, "메시지의 자리 %s 가 전수 목록에 없다" % site, ""))
    for site, up, down in sites:
      item = seen.get(site)
      if item is None:
        missing["트리에 없다"] += 1
        print("   %-26s 트리에 없다 (부모%d ≥ 자식%d)" % (site, up, down))
        continue
      why = getattr(item, "why", None) or "(없음)"
      tally[(item.tag, why)] += 1
      print("   %-26s 부모%d ≥ 자식%d  tag=%-8s why=%r"
            % (site, up, down, item.tag, why))

  print("\n== 근거별 집계 — **전수 %d건**" % seen_total)
  unknown = []
  by_kind = collections.Counter()
  for (tag, why), count in sorted(tally.items(), key=lambda kv: -kv[1]):
    if why in DECLARED:
      kind = "선언"
    elif why == "(없음)":
      kind = "근거 없음"
    else:
      kind = "추론"
      unknown.append(why)
    by_kind[kind] += count
    print("  %-10s %-24s %4d   (%s)" % (tag, why, count, kind))
  print("  %s" % " · ".join("%s %d건" % (k, v)
                            for k, v in sorted(by_kind.items())))
  if unknown:
    print("\n⚠ **모르는 근거** %s — `DECLARED` 가 낡았는지, 정말 추론인지"
          " 가려야 한다. `headings.declared_tier` 를 본다"
          % sorted(set(unknown)))
    clash.append(("모르는 근거", sorted(set(unknown)), ""))
  for why, count in sorted(missing.items()):
    print("  %-10s %-24s %4d" % ("—", why, count))
  if clash:
    print("\n⚠ `_i6` 와 어긋났다 — **기준은 `04_check/invariants.py` 다**")
    for row in clash:
      print("   %s" % (row,))
    return 1
  print("\n`_i6` 의 건수와 자리가 전수 목록과 **맞다**")
  return 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
