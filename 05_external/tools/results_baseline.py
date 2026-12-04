# -*- coding: utf-8 -*-
"""`results/` 의 전문마다 **어느 코드 기준인가**를 git 으로 뽑아 표로 낸다.

**왜 있는가.** 전문 95개가 11-18 부터 쌓였고 그 사이 제품 코드가 31번
바뀌었다. 전문의 수치를 견줄 때 **어느 쪽이 코드 변화이고 어느 쪽이 분모
변화인지** 가리려면 각 전문이 어느 커밋 기준인지 알아야 한다. 실측으로
겪었다 — `TOC1_evidence.txt` 의 `toc N` 제목 **1,088 → 0** 을 U-2 규칙 ①
탓으로 의심했는데, 그 전문이 **D-67 구현 11시간 전**에 만들어진 것이었다.
1,088 → 0 은 D-67 의 정확한 실현이다.

    python3 05_external/tools/results_baseline.py [> 05_external/results/BASELINE.md]

**git 메타데이터만 읽는다.** 문서를 변환하지 않으므로 빠르고, 전문을
고치지도 않는다. 기준점(`MARKS`)은 **글자로 적는다** — 제품 코드에서
유도하면 커밋이 바뀔 때 표가 조용히 따라간다.
"""

from __future__ import annotations

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RESULTS = os.path.join(ROOT, "05_external", "results")
BRANCH = "rewrite-styled"

# 제품 코드를 바꾼 기준점. **글자로 적는다** (AGENTS.md §6.5).
MARKS = (
    ("0461685", "D-67 목차 구역 제목 해제"),
    ("1c69b1d", "D-72 U-2 규칙 ① 표 안 추론 금지"),
    ("fec9b7b", "D-73 U-2 규칙 ② 퇴화 표 ' | '"),
    ("565a791", "D-74 F-30 꺼낸 행 선언 제목"),
)
FIRST = "D-67 **전**"


def git(*args) -> str:
  got = subprocess.run(("git",) + args, capture_output=True, text=True,
                       cwd=ROOT)
  return got.stdout.strip()


def main(argv) -> int:
  log = git("log", "--format=%h %ad", "--date=format:%m-%d %H:%M",
            "--reverse", BRANCH).splitlines()
  seq = {line.split()[0]: idx for idx, line in enumerate(log)}
  when = {line.split()[0]: " ".join(line.split()[1:]) for line in log}
  missing = [mark for mark, _ in MARKS if mark not in seq]
  if missing:
    print("기준점 커밋을 찾지 못했다: %s — `MARKS` 가 낡았다" % missing)
    return 1

  rows = []
  for name in sorted(os.listdir(RESULTS)):
    if name == "BASELINE.md":
      continue
    got = git("log", "-1", "--format=%h %ad", "--date=format:%m-%d %H:%M",
              "--", os.path.join("05_external", "results", name))
    if not got:
      rows.append((name, "—", "미커밋", "지금 작업"))
      continue
    sha = got.split()[0]
    hit = [label for mark, label in MARKS if seq.get(sha, -1) >= seq[mark]]
    rows.append((name, sha, " ".join(got.split()[1:]),
                 hit[-1] if hit else FIRST))

  print("# 결과 전문의 기준 — 어느 코드로 낸 값인가")
  print()
  print("`results_baseline.py` 가 git 에서 뽑는다. **수치를 견주기 전에**")
  print("두 전문이 같은 기준인지 본다 — 다르면 코드 변화와 분모 변화가")
  print("섞인다.")
  print()
  print("## 기준점")
  print()
  print("| 커밋 | 시각 | 무엇 |")
  print("|---|---|---|")
  for mark, label in MARKS:
    print("| `%s` | %s | %s |" % (mark, when[mark], label))
  print()
  tally = {}
  for _, _, _, mark in rows:
    tally[mark] = tally.get(mark, 0) + 1
  print("## 분포")
  print()
  print("| 기준 | 전문 |")
  print("|---|---:|")
  for mark, _ in (("지금 작업", 0), (FIRST, 0)) + tuple(
      (label, 0) for _, label in MARKS):
    if mark in tally:
      print("| %s | **%d** |" % (mark, tally[mark]))
  print()
  print("## 전문별")
  print()
  print("| 전문 | 커밋 | 시각 | 반영된 마지막 기준 |")
  print("|---|---|---|---|")
  for name, sha, date, mark in rows:
    print("| `%s` | %s | %s | %s |"
          % (name, "`%s`" % sha if sha != "—" else "—", date, mark))
  return 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1:]))
