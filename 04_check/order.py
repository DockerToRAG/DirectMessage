# -*- coding: utf-8 -*-
"""패스 순서를 바꿔 돌려도 출력이 같은지 확인한다.

## 왜 순열을 돌리는가

`DEPENDS` 에 적은 제약이 **정말 그것뿐인지** 확인하는 유일한 방법이다. 적어
두지 않은 숨은 의존이 있으면 어떤 순열에서 출력이 달라진다.

## 전수를 쪼갠다 (D-37)

쪽 패스(`P₀`·`P₁`)를 더하면 선형 확장이 **16 → 656** 이 된다. 확장당
약 0.6 초라 10 문서가 **약 66 분**이 되고 외부 299 문서는 33 시간이다.
상시 검사로 둘 수 없다.

    상시     ① 기존 8 패스의 16 확장 전수
             ② `ORDER` 고정에 쪽 패스를 허용 자리마다 끼움
    --full   전수

**근거**: 쪽 패스와 기존 패스 사이의 **쌍별 상대 순서를 모두 덮는다.**
**잔여 위험**: 3 자 이상 상호작용은 `--full` 에서만 잡힌다.

**전제**: 쪽 패스의 출력을 다른 패스가 읽지 않는다. 깨지면 쪼개기가
무효이므로 `DEPENDS` 로 확인하고 실패시킨다 — 사람 기억에 두지 않는다.

## 위반 검사는 **간선별**이다

전에는 제약을 어기는 순열을 **전부** 돌려 예외가 나는지 봤다. 8 패스에서
40,304 개였고 10 패스면 **362 만 개**가 된다. 그런데 "선언한 제약이
강제된다" 를 보이는 데 필요한 것은 **간선마다 하나**다. 그래서 간선마다
그 간선을 어기는 순열을 만들고, 예외 메시지가 **그 의존을 이름으로
가리키는지**까지 본다 — 전보다 좁고 날카롭다.

선형 확장의 **개수**는 순열을 세지 않고 부분집합 동적 계획으로 구한다
(`2^N` 상태). 10 패스에서 즉시 끝난다.

사용법:

    PYTHONPATH=03_src python3 04_check/order.py
    PYTHONPATH=03_src python3 04_check/order.py --full   # 태그 전
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                        # noqa: E402
from word2md.dla import pipeline                 # noqa: E402


# 쪽 패스. 이 둘의 **출력을 다른 패스가 읽지 않는다**는 것이 쪼개기의
# 전제다 (D-37)
PAGE = ("P0", "P1")


def count(depends) -> int:
    """선형 확장의 수. 순열을 세지 않고 부분집합 동적 계획으로 구한다.

    10 패스면 순열이 362 만이라 열거가 낭비다. 상태는 `2^N` 이다.
    """
    names = sorted(depends)
    index = {name: i for i, name in enumerate(names)}
    need = [sum(1 << index[d] for d in depends[name]) for name in names]
    memo = {0: 1}

    def walk(done: int) -> int:
        if done in memo:
            return memo[done]
        total = 0
        for i in range(len(names)):
            bit = 1 << i
            if not done & bit:
                continue
            rest = done ^ bit
            if need[i] & ~rest:
                continue            # 의존이 아직 안 끝났다
            total += walk(rest)
        memo[done] = total
        return total

    return walk((1 << len(names)) - 1)


def premise(depends) -> bool:
    """쪼개기의 전제 — **쪽 패스를 읽는 패스가 `P₁` 뿐인가.**

    누가 `"DR": (…, "P1")` 을 더하면 여기서 먼저 실패한다.
    """
    illegal = {name: [d for d in deps if d in PAGE]
               for name, deps in depends.items()
               if name not in PAGE and any(d in PAGE for d in deps)}
    if not illegal:
        return True
    print("  **쪼개기 전제가 깨졌다** — 쪽 패스를 읽는 패스가 있다:")
    for name, deps in sorted(illegal.items()):
        print("     %s ← %s" % (name, ", ".join(deps)))
    print("  `--full` 로 전수를 돌리거나 전제를 복원해야 한다 (D-37)")
    return False


def split(good, canonical):
    """돌릴 확장 — ① 기존 패스 전수 + ② `ORDER` 고정에 쪽 패스를 끼움.

    ①은 쪽 패스를 `ORDER` 와 같은 상대 자리에 둔 것이고, ②는 나머지를
    고정한 채 쪽 패스만 움직인 것이다. 둘이 **쌍별 상대 순서를 모두
    덮는다.**
    """
    base = tuple(n for n in canonical if n not in PAGE)
    pages = tuple(n for n in canonical if n in PAGE)
    bare = lambda o: tuple(n for n in o if n not in PAGE)   # noqa: E731

    # ① 기존 패스 전수. 쪽 패스를 **`D0` 바로 뒤에** 끼운다 — `P₀` 는
    #    의존이 없고 `P₁` 은 `P₀`·`D0` 만 보므로 언제나 허용된다.
    #
    #    **절대 자리로 걸러서는 안 된다.** `ORDER` 의 자리를 고정하면 다른
    #    패스의 순서까지 묶여 16 이 아니라 5 가 나온다 — 실측으로 겪었다
    one = []
    for item in sorted({bare(o) for o in good}):
        at = item.index("D0") + 1 if "D0" in item else 0
        order = tuple(item[:at]) + pages + tuple(item[at:])
        if _allowed(order):
            one.append(order)

    # ② `ORDER` 고정에 쪽 패스만 움직인다
    two = [o for o in good if bare(o) == base]
    seen, out = set(), []
    for order in one + two:
        if order not in seen:
            seen.add(order)
            out.append(order)
    return out, len(one), len(two)


def edge_cases(canonical):
    """간선마다 **그 간선을 어기는** 순열 하나와 어긴 의존의 이름."""
    out = []
    for name, deps in sorted(pipeline.DEPENDS.items()):
        for dep in deps:
            rest = [n for n in canonical if n not in (name, dep)]
            at = rest.index(dep) if dep in rest else 0
            # `name` 을 `dep` **바로 앞**에 끼운다
            order = tuple(rest[:at] + [name, dep] + rest[at:])
            out.append((order, name, dep))
    return out


def _allowed(order):
    """`DEPENDS` 를 만족하는 순열인가."""
    seen = []
    for name in order:
        if any(dep not in seen for dep in pipeline.DEPENDS[name]):
            return False
        seen.append(name)
    return True


def linear(names):
    """제약을 만족하는 선형 확장 **전부**. 어기는 순열은 만들지 않는다.

    전에는 `itertools.permutations(ORDER)` 를 전부 만들고 `_allowed` 로
    걸렀다. 11 패스면 순열이 **39,916,800 개**이고 그 열거만 **30.70 초**다.
    `same()` 이 그것을 **문서마다 다시** 계산해서 `robust` 가 16 문서에
    **7 분 58 초**였다 — 느린 것은 `pipeline.run` 이 아니다. 197 확장을
    실제로 돌리는 시간은 문서당 **0.90 초**이고 열거가 **97%** 였다 (Q-18).

    **같은 열을 낸다.** 둘이다.

    - `_allowed` 는 **접두사 성질**이다. 접두사가 제약을 어기면 그것을
      늘린 어떤 순열도 어긴다. 그래서 어기는 가지를 자르면 **버려질
      순열만** 사라진다.
    - `itertools.permutations` 는 자리를 **색인 순**으로 내므로, 매 자리에서
      남은 패스를 색인 순으로 고르는 깊이 우선 탐색이 같은 열을 낸다.

    확장 수가 줄면 검증력이 줄기 때문에 `main` 이 이 함수의 개수를
    `count` 의 부분집합 동적 계획과 **대조한다** — 세는 길이 둘이라
    한쪽이 틀리면 드러난다.
    """
    names = tuple(names)
    out = []
    picked = []
    used = set()

    def walk():
        if len(picked) == len(names):
            out.append(tuple(picked))
            return
        for name in names:
            if name in used:
                continue
            if any(dep not in used for dep in pipeline.DEPENDS[name]):
                continue            # 접두사가 이미 제약을 어긴다
            used.add(name)
            picked.append(name)
            walk()
            picked.pop()
            used.discard(name)

    walk()
    return out


def runs(good, full: bool = False):
    """돌릴 확장과 그 설명 — **`main` 과 `same` 이 이것 하나를 부른다** (Q-33).

    `full` 이면 전수, 아니면 쪼갠 집합이다 (D-37 · `split`). 두 자리가 각자
    `split` 을 부르면 쪼개기를 두 곳에 적은 것이 된다 — 한쪽만 고치면 상시
    검사와 `robust` 가 다른 확장을 돈다 (Q-18 이 그 꼴이었다).
    """
    if full:
        return good, "전수"
    run_on, one, two = split(good, pipeline.ORDER)
    return run_on, ("쪼갠 집합 — 기존 패스 전수 %d + 쪽 패스 자리 %d (겹침 제거 %d)"
                    % (one, two, len(run_on)))


def same(doc, full: bool = False) -> bool:
    """문서 하나가 **상시 확장에서 같은 출력**을 내는가.

    `main` 이 하는 일을 한 문서로 좁힌 것이다. `04_check/robust.py` 가
    정답지 없는 문서에도 같은 질문을 하려고 쓴다 — 순서 무관성은 정답지가
    필요 없는 성질이다.

    **`main` 과 같은 쪼개기를 쓴다 (D-37).** 전에는 여기만 전수를 돌아
    `main` 이 57 확장일 때 `same` 은 656 을 돌았다 — 같은 결정의 절반이
    빠져 있었고, 그래서 `robust.py` 가 문서마다 몇 분씩 걸렸다.
    `full=True` 면 전수다 (`--full` 과 같은 뜻).
    """
    run_on, _ = runs(linear(pipeline.ORDER), full)
    if not run_on:
        return True
    base = pipeline.dump(pipeline.run(doc, order=run_on[0]))
    return all(pipeline.dump(pipeline.run(doc, order=o)) == base
               for o in run_on[1:])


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


def main(argv=()) -> int:
    full = "--full" in tuple(argv)
    canonical = tuple(pipeline.ORDER)
    names = sorted(pipeline.DEPENDS)
    total = 1
    for k in range(1, len(names) + 1):
        total *= k
    extensions = count(pipeline.DEPENDS)

    print("패스 %d개 · 순열 %d개 — 제약 만족 %d"
          % (len(names), total, extensions))
    print("제약: %s" % ", ".join(
        "%s ≺ %s" % (dep, name)
        for name, deps in sorted(pipeline.DEPENDS.items()) for dep in deps)
        or "(없음)")
    print()

    print("── 쪼개기 전제 (D-37) ──")
    sound = premise(pipeline.DEPENDS)
    if sound:
        print("  쪽 패스를 읽는 패스가 `P1` 뿐이다 — 쪼개기가 성립한다")
    print()

    good = linear(canonical)

    # **세는 길이 둘이다** — 부분집합 동적 계획(`count`)과 열거(`linear`).
    # 열거가 선형 확장을 빠뜨리면 돌리는 확장이 줄어 **검사가 조용히
    # 약해진다.** 한쪽에서 끌어오면 그 변이를 못 잡으므로 둘을 대조한다
    # (Q-18). 명세의 수치 줄은 `_spec` 이 `count` 와 대조하므로, 셋이
    # 한 줄로 묶인다 — 명세 ↔ 셈 ↔ 열거
    print("── 열거와 셈 대조 (I5′) ──")
    counted = len(good) == extensions
    if counted:
        print("  열거 %d = 셈 %d" % (len(good), extensions))
    else:
        print("  **열거와 셈이 다르다** — 열거 %d / 셈 %d"
              % (len(good), extensions))
        print("  `linear` 가 확장을 빠뜨렸거나 `count` 가 틀렸다")
    print()

    run_on, why = runs(good, full)
    print("── 돌리는 확장: %d개 (%s) ──" % (len(run_on), why))
    print()

    ok = True
    for path in _docs():
        doc = parse.parse(path)
        base = pipeline.dump(pipeline.run(doc, order=run_on[0]))
        diff = sum(1 for order in run_on
                   if pipeline.dump(pipeline.run(doc, order=order)) != base)
        if diff:
            ok = False
        # **간선별 위반.** 예외가 나고 메시지가 그 의존을 가리켜야 한다
        caught = 0
        cases = edge_cases(canonical)
        for order, name, dep in cases:
            try:
                pipeline.run(doc, order=order)
            except ValueError as exc:
                if dep in str(exc):
                    caught += 1
        if caught != len(cases):
            ok = False
        print("  %-20s 확장 %3d개 중 다름 %d   간선 %d개 중 %d개 포획"
              % (os.path.basename(path)[:20], len(run_on), diff,
                 len(cases), caught))

    print()
    print("숨은 의존: %s" % ("없음 — 적어둔 제약이 전부다" if ok
                            else "**있음. DEPENDS 를 고쳐야 한다**"))
    print()
    print("── 명세 대조 (I5′) ──")
    told = _spec(len(names), total, extensions)
    return 0 if ok and told and sound and counted else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
