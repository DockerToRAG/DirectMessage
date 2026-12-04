# -*- coding: utf-8 -*-
"""Q-18 검증 — `order.linear` 이 브루트포스와 **같은 열**인가 (독립 재현).

작업자의 `equiv.py` 를 쓰지 않는다. 제약 판정(`allowed`)과 확장 **셈**을
`pipeline.DEPENDS` 에서 다시 구현한다 — `order._allowed` 도 `order.count`
도 부르지 않는다. 기댓값 7216 · 197 · 144 · 54 는 **글자로** 적는다
(제품·검사기 상수에서 끌어오지 않는다. AGENTS §6.5).

    python3 05_external/verify/q18/v_equiv.py <tree>
"""

import hashlib
import importlib.util
import itertools
import os
import sys
import time

ROOT = sys.argv[1]
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md.dla import pipeline                 # noqa: E402

spec = importlib.util.spec_from_file_location(
    "order_mod", os.path.join(ROOT, "04_check", "order.py"))
order = importlib.util.module_from_spec(spec)
spec.loader.exec_module(order)

fail = 0


def bad(msg):
    global fail
    fail += 1
    print("  ** %s" % msg)


def allowed(seq):
    """검증자가 다시 쓴 제약 판정."""
    done = set()
    for name in seq:
        for dep in pipeline.DEPENDS[name]:
            if dep not in done:
                return False
        done.add(name)
    return True


def tally(depends):
    """검증자가 다시 쓴 선형 확장 셈 — 위상 순서 메모 재귀 (접두사 집합).

    `order.count` 는 완성 집합에서 뒤로 내려가는 부분집합 동적 계획이다.
    이쪽은 **앞에서 늘려 가는** 방향이라 다른 식이다.
    """
    names = tuple(sorted(depends))
    memo = {}

    def walk(done):
        if len(done) == len(names):
            return 1
        if done in memo:
            return memo[done]
        got = 0
        for name in names:
            if name in done:
                continue
            if any(dep not in done for dep in depends[name]):
                continue
            got += walk(done | frozenset((name,)))
        memo[done] = got
        return got

    return walk(frozenset())


names = tuple(pipeline.ORDER)
print("패스 %d개 — %s" % (len(names), ", ".join(names)))
if set(names) != set(pipeline.DEPENDS):
    bad("ORDER 와 DEPENDS 의 이름 집합이 다르다")

t = time.perf_counter()
brute = [o for o in itertools.permutations(names) if allowed(o)]
print("브루트포스(검증자 구현) %d개 · %.2fs" % (len(brute),
                                              time.perf_counter() - t))
t = time.perf_counter()
fast = list(order.linear(names))
print("order.linear           %d개 · %.4fs" % (len(fast),
                                               time.perf_counter() - t))
print("검증자 셈(앞으로 늘리는 메모 재귀) %d개" % tally(pipeline.DEPENDS))

print("── 1. 개수 ──")
for tag, got in (("브루트포스", brute), ("linear", fast),
                 ("검증자 셈", tally(pipeline.DEPENDS))):
    n = got if isinstance(got, int) else len(got)
    if n != 7216:
        bad("%s 가 7,216 이 아니다: %d" % (tag, n))
    else:
        print("  %s = 7216" % tag)

print("── 2. 리스트가 같은가 (순서까지) ──")
if fast == brute:
    print("  linear == 브루트포스 (리스트 동등 · 순서 포함)")
else:
    bad("리스트가 다르다")
    if set(fast) == set(brute):
        bad("집합은 같고 **순서만** 다르다")
        for i, (a, b) in enumerate(zip(fast, brute)):
            if a != b:
                bad("첫 어긋남 색인 %d: linear %s / brute %s" % (i, a, b))
                break
    else:
        only_f = [o for o in fast if o not in set(brute)]
        only_b = [o for o in brute if o not in set(fast)]
        bad("linear 에만 %d개 · 브루트포스에만 %d개" % (len(only_f),
                                                      len(only_b)))

print("── 3. 생성물의 성질 ──")
if len(set(fast)) != len(fast):
    bad("중복이 있다")
else:
    print("  중복 없음")
if not all(len(o) == len(names) and set(o) == set(names) for o in fast):
    bad("11패스 전부를 담지 않은 확장이 있다")
else:
    print("  모든 확장이 11패스 전부를 담는다")
if not all(allowed(o) for o in fast):
    bad("제약을 어기는 확장이 있다")
else:
    print("  모든 확장이 제약을 만족한다 (검증자 판정)")

print("── 4. split 뒤 상시 확장 ──")
sb, b1, b2 = order.split(brute, names)
sf, f1, f2 = order.split(fast, names)
if sb != sf:
    bad("split(브루트포스) != split(linear)")
else:
    print("  split 결과가 같다")
if (len(sf), f1, f2) != (197, 144, 54):
    bad("상시 확장이 (197, 144, 54) 가 아니다: (%d, %d, %d)"
        % (len(sf), f1, f2))
else:
    print("  197확장 = 기존 패스 전수 144 + 쪽 패스 자리 54 (겹침 1 제거)")

print("── 5. 결정성 ──")
again = list(order.linear(names))
if again != fast:
    bad("linear 을 두 번 불렀더니 다르다")
else:
    print("  두 번 호출이 같다")
digest = hashlib.sha256(
    "\n".join(" ".join(o) for o in sf).encode("utf-8")).hexdigest()
print("  197확장 목록 sha256 = %s" % digest)
digest7 = hashlib.sha256(
    "\n".join(" ".join(o) for o in fast).encode("utf-8")).hexdigest()
print("  7216확장 목록 sha256 = %s" % digest7)

print("── 6. 다른 이름 순서에서도 같은 열인가 ──")
other = tuple(sorted(pipeline.DEPENDS))
t = time.perf_counter()
brute2 = [o for o in itertools.permutations(other) if allowed(o)]
fast2 = list(order.linear(other))
if fast2 != brute2:
    bad("이름 순서를 바꾸면 열이 다르다 (%d / %d)" % (len(fast2),
                                                    len(brute2)))
else:
    print("  sorted(DEPENDS) 입력에서도 같다 (%d개 · %.2fs)"
          % (len(fast2), time.perf_counter() - t))

print()
print("실패 %d" % fail)
raise SystemExit(1 if fail else 0)
