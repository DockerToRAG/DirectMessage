# -*- coding: utf-8 -*-
"""I8 검사(`04_check/emitted.py`)가 **중복을 세는가**를 변이로 묻는다.

`AGENTS.md` §6.6 의 물음을 상시 게이트에 겨눈다. I8 은 IR₁ 의 잎 글자가
Markdown 의 **부분열**인지를 본다 — 부분열은 "있다/없다" 만 묻는 눈이므로
같은 글자가 **두 번** 나가도 첫 자리에서 맞고 커서가 넘어간다. 그 추론이
맞는지는 글로 정할 일이 아니라 **변이로 재는 일**이다.

## 어떻게 재는가 — 변이를 **검사기가 읽는 자리**에 넣는다

`04_check/emitted.py` 는 스스로 `sys.path.insert(0, ROOT/03_src)` 를 하므로
`PYTHONPATH` 로 겨눠도 **자기 저장소의 제품**을 본다. 그래서 저장소를
건드리지 않고 재려면 `git archive` 로 **딴 자리에 나무를 펴고** 그 안의
제품을 바꿔야 한다. 이 도구가 그 일을 한다.

    변이 M-dup   `emit._list` 가 목록 항목 줄을 **두 번** 낸다

목록 항목을 고른 까닭: `emitted.py` 의 합성 증인 둘(퇴화 표 · 꺼낸 전폭 행)
에 목록이 없다. 증인이 줄 대조로 먼저 걸리면 **셈이 무엇을 보는지**가
가려진다 — 가르려면 증인이 닿지 않는 자리를 건드려야 한다.

    python3 05_external/tools/q57_dupblind.py              # HEAD 기준
    python3 05_external/tools/q57_dupblind.py <커밋ish>

찍는 것: 변이 전·후의 **I8 셈 줄과 끝값**, 그리고 변이가 실제로 출력
바이트를 바꿨는지. 끝값은 늘 0 이다 — 판정하지 않고 재기만 한다.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

TARGET = os.path.join("03_src", "word2md", "emit.py")
OLD = ('        out.append("%s%s %s" % (pad, mark, body[0]))\n'
       "        for extra in body[1:]:")
NEW = ('        out.append("%s%s %s" % (pad, mark, body[0]))\n'
       '        out.append("%s%s %s" % (pad, mark, body[0]))   # M-dup\n'
       "        for extra in body[1:]:")
# 변이가 닿는 문서. 상시 집합 안이고 목록 네 종류를 담는다
PROBE = os.path.join("00_test", "L1_naive_spec.docx")


def _tree(commit: str, where: str) -> None:
  """`commit` 의 나무를 `where` 에 펴낸다."""
  tar = subprocess.run(["git", "archive", commit], cwd=ROOT,
                       stdout=subprocess.PIPE, check=True)
  subprocess.run(["tar", "-x", "-C", where], input=tar.stdout, check=True)


def _emitted(where: str) -> tuple:
  """`04_check/emitted.py` 를 돌려 (끝값, 줄 전부) 를 돌려준다."""
  env = dict(os.environ, PYTHONPATH=os.path.join(where, "03_src"),
             PYTHONDONTWRITEBYTECODE="1")
  done = subprocess.run([sys.executable,
                         os.path.join(where, "04_check", "emitted.py")],
                        cwd=where, capture_output=True, text=True, env=env)
  return done.returncode, done.stdout


def _convert(where: str, dest: str) -> int:
  """탐침 문서를 변환해 **바이트 수**를 돌려준다."""
  env = dict(os.environ, PYTHONPATH=os.path.join(where, "03_src"),
             PYTHONDONTWRITEBYTECODE="1")
  subprocess.run([sys.executable, "-m", "word2md", PROBE,
                  "-o", dest, "--media", dest + "_media"],
                 cwd=where, capture_output=True, text=True, env=env,
                 check=True)
  return os.path.getsize(dest)


def _mutate(where: str) -> None:
  path = os.path.join(where, TARGET)
  with open(path, encoding="utf-8") as handle:
    text = handle.read()
  if text.count(OLD) != 1:
    raise SystemExit("변이 자리를 찾지 못했다 — `emit._list` 가 바뀌었다 "
                     "(찾은 수 %d). 변이 없이는 아무것도 말하지 않는다"
                     % text.count(OLD))
  with open(path, "w", encoding="utf-8") as handle:
    handle.write(text.replace(OLD, NEW))


def _count_line(out: str) -> str:
  for line in out.splitlines():
    if line.startswith("I8 —") or line.startswith("합성 증인"):
      yield line


def main(argv=()) -> int:
  commit = argv[0] if argv else "HEAD"
  head = subprocess.run(["git", "rev-parse", commit], cwd=ROOT,
                        capture_output=True, text=True,
                        check=True).stdout.strip()
  where = tempfile.mkdtemp(prefix="q57_dupblind_")
  try:
    _tree(head, where)
    before_rc, before = _emitted(where)
    before_bytes = _convert(where, os.path.join(where, "before.md"))
    _mutate(where)
    after_rc, after = _emitted(where)
    after_bytes = _convert(where, os.path.join(where, "after.md"))
  finally:
    shutil.rmtree(where, ignore_errors=True)

  print("기준 커밋 %s" % head)
  print()
  print("## 변이가 출력을 바꿨는가 — 탐침 %s" % os.path.basename(PROBE))
  print("   Markdown 바이트  변이 전 %d → 변이 후 %d  (%+d)"
        % (before_bytes, after_bytes, after_bytes - before_bytes))
  print()
  print("## I8 검사의 셈 — 변이 전")
  for line in _count_line(before):
    print("   %s" % line)
  print("   끝값 %d" % before_rc)
  print()
  print("## I8 검사의 셈 — 변이 후 (목록 항목이 **두 번** 나간다)")
  for line in _count_line(after):
    print("   %s" % line)
  print("   끝값 %d" % after_rc)
  print()
  print("## 두 출력이 같은가")
  print("   검사 출력 전체 — %s"
        % ("**한 글자도 다르지 않다**" if before == after else "다르다"))
  print("   끝값 — %s" % ("같다" if before_rc == after_rc else "다르다"))
  return 0


if __name__ == "__main__":
  raise SystemExit(main(sys.argv[1:]))
