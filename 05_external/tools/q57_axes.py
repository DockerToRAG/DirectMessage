# -*- coding: utf-8 -*-
"""측정 도구가 **글자의 출력 횟수**를 어느 갈래로 세는지 전수로 가린다.

`AGENTS.md` §6.6 — 출력을 재는 도구는 **0번(손실) · 1번 · 2번 이상(중복)**
을 모두 세야 한다. 한 방향만 세는 도구는 그 방향으로만 결론을 낼 수 있다.

## 이 도구가 하는 일은 **선별과 근거 수집**이다

세 갈래 가운데 무엇을 세는가는 소스를 읽어야 답이 나온다 — 기계가 정할 수
없다. 그래서 이 도구는 **읽을 후보를 고르고, 그 도구가 수를 찍는 줄을
모아 찍는다.** 판정은 사람이 하고 `05_external/results/Q57_AXES.md` 에
줄 번호와 함께 적는다.

선별은 두 신호의 **합집합**이다.

    S1  출력을 만들거나 읽는다   `convert(` 호출 · `word2md.emit` 사용 ·
                                `.md` 읽기 · `08_output` 읽기
    S2  글자 단위로 수를 찍는다  `%d자` 꼴 서식 · `chars` 기록 칸

S1 만으로는 모자란다 — F-21 을 종결한 도구는 Markdown 을 만들지 않고
`gridSpan` 선언에서 **더해질 글자**를 미리 센다. S2 만으로도 모자란다 —
손실을 문단·잎 단위로 세는 도구는 글자 단위를 안 쓴다. 그래서 합집합이다.

    python3 05_external/tools/q57_axes.py            # 후보 · 신호 · 수 찍는 줄
    python3 05_external/tools/q57_axes.py --list     # 후보 경로만
    python3 05_external/tools/q57_axes.py --counts    # 분모만

끝값은 늘 0 이다 — 선별 도구이고 판정하지 않는다.
"""

from __future__ import annotations

import ast
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
DIRS = (os.path.join(ROOT, "05_external", "tools"),
        os.path.join(ROOT, "05_external", "verify"))

# S1 — 출력을 읽는다
MD_READ = re.compile(r"08_output|\.md[\"']")
# S2 — 글자 단위의 셈
CHAR_UNIT = re.compile(r"%[0-9]*d ?자|%s ?자|글자 %[0-9]*d|[\"']chars[\"']"
                       r"|\bchars=")
# 수를 찍는 줄 — 서식에 정수 자리가 있는 출력
COUNT_PRINT = re.compile(r"%[0-9.]*d")


def _files():
  """훑는 `.py` 전부. **하위 디렉터리까지 내려간다.**

  `05_external/verify/` 는 과업마다 하위 디렉터리를 두고 그 안에 독립 측정을
  둔다 — 위 칸만 보면 그것들이 분모에서 빠진다. 정렬해 돌려주므로 파일시스템
  순회 순서가 출력에 들어가지 않는다 (AGENTS.md §2-3).
  """
  found = []
  for where in DIRS:
    for here, _dirs, names in os.walk(where):
      if "__pycache__" in here:
        continue
      for name in names:
        if name.endswith(".py"):
          found.append(os.path.join(here, name))
  return sorted(found)


def _calls_convert(tree, text: str) -> bool:
  """변환을 부르는가. **문자열 안의 일꾼 코드도 센다.**

  여러 도구가 일꾼을 `WORKER = '''…'''` 로 품고 `python3 -c` 로 돌린다.
  구문 나무만 보면 그 안의 `convert(` 가 보이지 않는다 — 실측으로
  `determinism.py` 가 그렇게 빠졌다. 그래서 나무와 글을 함께 본다.
  """
  for node in ast.walk(tree):
    if isinstance(node, ast.Call):
      func = node.func
      name = (func.attr if isinstance(func, ast.Attribute)
              else getattr(func, "id", ""))
      if name == "convert":
        return True
  for line in text.splitlines():
    if re.search(r"\bconvert\(", line.split("#", 1)[0]):
      return True
  return False


def _uses_emit(text: str) -> bool:
  """`emit` 을 **쓰는가**. 주석의 `emit` 은 세지 않는다."""
  for line in text.splitlines():
    bare = line.split("#", 1)[0]
    if re.search(r"import .*\bemit\b|\bemit\.[a-z_]", bare):
      return True
  return False


def _hits(text: str, pattern) -> list:
  out = []
  for number, line in enumerate(text.splitlines(), 1):
    if pattern.search(line):
      out.append((number, line.strip()))
  return out


def scan(path: str) -> dict:
  with open(path, encoding="utf-8") as handle:
    text = handle.read()
  try:
    tree = ast.parse(text)
  except SyntaxError:                                      # 측정 도구가 아님
    tree = ast.parse("")
  s1 = []
  if _calls_convert(tree, text):
    s1.append("convert()")
  if _uses_emit(text):
    s1.append("emit")
  if MD_READ.search(text):
    s1.append("md")
  return {"path": path, "s1": s1,
          "s2": _hits(text, CHAR_UNIT),
          "counts": _hits(text, COUNT_PRINT)}


def main(argv=()) -> int:
  rows = [scan(p) for p in _files()]
  picked = [r for r in rows if r["s1"] or r["s2"]]
  mode = ("--list" if "--list" in argv
          else "--counts" if "--counts" in argv else "")
  for row in picked:
    rel = os.path.relpath(row["path"], ROOT)
    if mode:
      if mode == "--list":
        print(rel)
      continue
    print("## %s" % rel)
    print("   S1 %s   S2 %d줄" % (", ".join(row["s1"]) or "—", len(row["s2"])))
    for number, line in row["s2"]:
      print("   S2 %4d  %s" % (number, line[:96]))
    for number, line in row["counts"]:
      print("   셈 %4d  %s" % (number, line[:96]))
    print()
  if mode != "--list":
    print("훑은 .py %d개 · 후보 %d개 (S1 %d · S2 %d · 둘 다 %d)"
          % (len(rows), len(picked),
             sum(1 for r in rows if r["s1"]),
             sum(1 for r in rows if r["s2"]),
             sum(1 for r in rows if r["s1"] and r["s2"])))
    print("훑는 자리는 **작업 트리**다 — 미추적 도구도 분모에 들어온다")
    print("세 갈래의 판정은 사람이 읽어 `Q57_AXES.md` 에 적는다")
  return 0


if __name__ == "__main__":
  raise SystemExit(main(sys.argv[1:]))
