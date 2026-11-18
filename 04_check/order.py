# -*- coding: utf-8 -*-
"""패스 순서를 바꿔 돌려도 출력이 같은지 확인한다.

## 왜 순열을 다 돌리는가

`DEPENDS` 에 적은 제약이 **정말 그것뿐인지** 확인하는 유일한 방법이다. 적어
두지 않은 숨은 의존이 있으면 어떤 순열에서 출력이 달라진다.

제약을 어기는 순열은 `pipeline.run` 이 예외를 내야 한다. 예외가 안 나면
제약이 강제되지 않는 것이므로 그것도 실패다.

사용법:

    PYTHONPATH=03_src python3 04_check/order.py
"""

from __future__ import annotations

import glob
import itertools
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                        # noqa: E402
from word2md.dla import pipeline                 # noqa: E402


def _allowed(order):
    """`DEPENDS` 를 만족하는 순열인가."""
    seen = []
    for name in order:
        if any(dep not in seen for dep in pipeline.DEPENDS[name]):
            return False
        seen.append(name)
    return True


def same(doc) -> bool:
    """문서 하나가 **모든 선형 확장에서 같은 출력**을 내는가.

    `main` 이 하는 일을 한 문서로 좁힌 것이다. `04_check/robust.py` 가
    정답지 없는 문서에도 같은 질문을 하려고 쓴다 — 순서 무관성은 정답지가
    필요 없는 성질이다.
    """
    good = [o for o in itertools.permutations(tuple(pipeline.ORDER))
            if _allowed(o)]
    base = pipeline.dump(pipeline.run(doc, order=good[0]))
    return all(pipeline.dump(pipeline.run(doc, order=o)) == base
               for o in good)


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


SPEC = os.path.join(ROOT, "02_docs", "spec", "invariants.md")

# 명세 I5′ 가 적어 둔 수치. **이 검사가 실행값과 대조한다.**
_WRITTEN = re.compile(r"패스\s*([\d,]+)개\s*·\s*순열\s*([\d,]+)개"
                      r"\s*·\s*만족\s*([\d,]+)개")


def _spec(passes: int, total: int, good: int) -> bool:
    """명세의 수치가 **실행값과 같은가.**

    실측으로 필요했다 — 패스가 6 개에서 8 개로 늘고 의존이 하나 추가되는
    동안 I5′ 절은 `패스 6개 · 순열 720개 · 만족 15개` 로 남아 있었다.
    명세를 읽은 사람은 검증력을 **2,500 배 작게** 알고 있게 된다.

    수치를 세는 자리가 여기이므로 대조도 여기서 한다. 명세를 따로 읽어
    같은 수를 다시 세면 그 계산이 또 어긋날 자리가 된다.
    """
    if not os.path.exists(SPEC):
        print("  명세를 찾지 못했다: %s" % SPEC)
        return False
    with open(SPEC, encoding="utf-8") as handle:
        found = _WRITTEN.search(handle.read())
    if found is None:
        print("  명세 I5′ 에 수치 줄이 없다 — `패스 N개 · 순열 N개 · 만족 N개`")
        return False
    want = tuple(int(x.replace(",", "")) for x in found.groups())
    got = (passes, total, good)
    if want == got:
        print("  명세 I5′ 와 같다 — 패스 %d · 순열 %d · 만족 %d" % got)
        return True
    print("  **명세 I5′ 가 다르다** — 명세 %s / 실행 %s" % (want, got))
    print("  `02_docs/spec/invariants.md` 의 그 줄을 고친다")
    return False


def main() -> int:
    names = tuple(pipeline.ORDER)
    orders = list(itertools.permutations(names))
    good, bad = [o for o in orders if _allowed(o)], [o for o in orders
                                                     if not _allowed(o)]
    print("패스 %d개 · 순열 %d개 — 제약 만족 %d · 위반 %d"
          % (len(names), len(orders), len(good), len(bad)))
    print("제약: %s" % ", ".join(
        "%s ≺ %s" % (dep, name)
        for name, deps in sorted(pipeline.DEPENDS.items()) for dep in deps)
        or "(없음)")
    print()

    ok = True
    for path in _docs():
        doc = parse.parse(path)
        base = pipeline.dump(pipeline.run(doc, order=good[0]))
        same = []
        for order in good:
            if pipeline.dump(pipeline.run(doc, order=order)) == base:
                same.append("=")
            else:
                same.append("**다름**")
                ok = False
        caught = 0
        for order in bad:
            try:
                pipeline.run(doc, order=order)
            except ValueError:
                caught += 1
        if caught != len(bad):
            ok = False
        print("  %-20s 만족 순열 %d개 %s   위반 순열 %d개 중 %d개 예외"
              % (os.path.basename(path)[:20], len(good),
                 " ".join(same), len(bad), caught))

    print()
    print("숨은 의존: %s" % ("없음 — 적어둔 제약이 전부다" if ok
                            else "**있음. DEPENDS 를 고쳐야 한다**"))
    print()
    print("── 명세 대조 (I5′) ──")
    told = _spec(len(pipeline.ORDER), len(good) + len(bad), len(good))
    return 0 if ok and told else 1


if __name__ == "__main__":
    raise SystemExit(main())
