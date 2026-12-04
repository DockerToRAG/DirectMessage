# -*- coding: utf-8 -*-
"""Q-18 검증 — `same()` 비용을 네 조각으로 가른다 (검증자 독립 측정).

작업자의 `breakdown.py` 를 쓰지 않는다. 제약 만족 판정(`allowed`)도
`order._allowed` 를 부르지 않고 `pipeline.DEPENDS` 에서 **다시 구현**한다.

    python3 05_external/verify/q18/v_breakdown.py <tree> <docx>
"""

import importlib.util
import itertools
import os
import sys
import time

ROOT, DOC = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                        # noqa: E402
from word2md.dla import pipeline                 # noqa: E402

spec = importlib.util.spec_from_file_location(
    "order_mod", os.path.join(ROOT, "04_check", "order.py"))
order = importlib.util.module_from_spec(spec)
spec.loader.exec_module(order)


def allowed(seq):
    """검증자가 다시 쓴 제약 판정. `order._allowed` 를 부르지 않는다."""
    done = set()
    for name in seq:
        for dep in pipeline.DEPENDS[name]:
            if dep not in done:
                return False
        done.add(name)
    return True


doc = parse.parse(DOC)

has_linear = hasattr(order, "linear")
if has_linear:
    good = order.linear(pipeline.ORDER)
else:
    good = [o for o in itertools.permutations(tuple(pipeline.ORDER))
            if allowed(o)]
run_on = order.split(good, pipeline.ORDER)[0]

t = time.perf_counter()
labels = [pipeline.run(doc, order=o) for o in run_on]
d_run = time.perf_counter() - t

t = time.perf_counter()
texts = [pipeline.dump(x) for x in labels]
d_dump = time.perf_counter() - t

t = time.perf_counter()
brute = [o for o in itertools.permutations(tuple(pipeline.ORDER))
         if allowed(o)]
d_brute = time.perf_counter() - t

d_fast = None
if has_linear:
    t = time.perf_counter()
    fast = order.linear(pipeline.ORDER)
    d_fast = time.perf_counter() - t

t = time.perf_counter()
sp = order.split(brute, pipeline.ORDER)
d_split = time.perf_counter() - t

whole = d_run + d_dump + d_brute + d_split
print("문서: %s" % os.path.basename(DOC))
print("확장 %d개 · 브루트포스 만족 %d개" % (len(run_on), len(brute)))
print("  run   × %-4d %8.2fs  %5.1f%%" % (len(run_on), d_run,
                                          100.0 * d_run / whole))
print("  dump  × %-4d %8.2fs  %5.1f%%" % (len(run_on), d_dump,
                                          100.0 * d_dump / whole))
print("  브루트포스 열거 %8.2fs  %5.1f%%" % (d_brute,
                                            100.0 * d_brute / whole))
print("  split          %8.2fs  %5.1f%%" % (d_split,
                                            100.0 * d_split / whole))
if d_fast is not None:
    print("  linear         %8.4fs  (몫 밖 — 새 길)" % d_fast)
print("  합(브루트포스 기준) %8.2fs" % whole)
print("dump 전부 같은가: %s" % (len(set(texts)) == 1))
