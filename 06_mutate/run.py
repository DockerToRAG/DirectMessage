# -*- coding: utf-8 -*-
"""변이 검사 실행기.

테스트가 통과하는 것만으로는 부족하다. 구현을 일부러 망가뜨렸을 때 테스트가
실패하지 않으면 그 테스트는 아무것도 보장하지 않는다. 정책마다 **정책 무력화 /
조건 반전 / 적용 범위 변경** 세 종류를 넣는다.

    python3 06_mutate/run.py            전체
    python3 06_mutate/run.py emphasis   한 묶음만

`PYTHONDONTWRITEBYTECODE=1` 을 **반드시** 붙인다. 같은 크기 편집이 같은 초에
일어나면 파이썬이 낡은 바이트코드를 재사용해 결과가 거짓이 된다. 실제로 한 번
겪었으므로 이 스크립트가 직접 환경변수를 세운다.

탈출한 변이는 실패가 아니라 **테스트 공백**이다. 출력을 믿지 말고 하나씩 보라 —
지금까지 탈출 11건이 전부 실제 공백이었고, 그중 둘은 테스트가 아니라 죽은 코드를
지워야 하는 경우였다.
"""

from __future__ import annotations

import io
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import sets  # noqa: E402  (ROOT 를 경로에 넣은 뒤여야 한다)


def _run_suite():
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    return subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "04_tests",
         "-t", "."],
        cwd=ROOT, capture_output=True, text=True, env=env)


def apply_one(name, path, old, new):
    """변이 하나를 적용하고 스위트를 돌린 뒤 **반드시** 원상 복구한다."""
    full = os.path.join(ROOT, path)
    src = io.open(full, encoding="utf-8").read()
    if src.count(old) != 1:
        return ("SKIP", "앵커 %d 회" % src.count(old))
    io.open(full, "w", encoding="utf-8").write(src.replace(old, new, 1))
    try:
        done = _run_suite()
    finally:
        io.open(full, "w", encoding="utf-8").write(src)
    if done.returncode == 0:
        return ("ESCAPE", "전 테스트 통과")
    hits = [line.split(" ")[1] for line in done.stderr.splitlines()
            if line.startswith(("FAIL: ", "ERROR: "))]
    return ("CAUGHT", "%2d건  %s" % (len(hits), ", ".join(hits[:2])))


def main(argv):
    wanted = argv[1:] or sorted(sets.SETS)
    escaped, total = [], 0
    for group in wanted:
        if group not in sets.SETS:
            print("모르는 묶음: %s (가능: %s)"
                  % (group, ", ".join(sorted(sets.SETS))))
            return 2
        print("=== %s ===" % group)
        for name, path, old, new in sets.SETS[group]:
            total += 1
            verdict, detail = apply_one(name, path, old, new)
            if verdict == "ESCAPE":
                escaped.append((group, name))
            print("%-6s %-34s %s" % (verdict, name, detail))
        print()
    print("탈출 %d / %d" % (len(escaped), total))
    for group, name in escaped:
        print("  ! %s / %s" % (group, name))
    return 1 if escaped else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
