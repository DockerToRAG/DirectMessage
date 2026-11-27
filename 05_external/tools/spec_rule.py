# -*- coding: utf-8 -*-
"""명세 충돌 규칙(`spec`)과 앞서 쓴 `or` 해석을 **나란히** 잰다. 측정 전용.

    python3 05_external/tools/spec_rule.py <경로...>

`02_docs/spec/borders.md` 가 규칙이고 근거는 ISO/IEC 29500-1 §17.4.66 ·
MS-OI29500 2.1.169 다. T1b-0·T1b-1 이 낸 수치는 `or` 로 만든 것이므로 둘을
견줘 **무엇이 바뀌는지**만 낸다.
"""
from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                   # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
import blayer                                               # noqa: E402


def main(argv) -> int:
    tally = collections.Counter()
    unknown = collections.Counter()
    flip_rows, val_rows, none_rows = [], [], []
    none_or, none_spec, docs = set(), set(), set()
    tables = 0
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            continue
        name = os.path.basename(src)
        sheet = blayer.styles(src)
        sites = {s.path: s.table for s in walk.tables(doc)}
        for label in labels.tables:
            table = sites.get(label.path)
            if table is None:
                continue
            tables += 1
            docs.add(name)
            a = blayer.Layer(table, sheet, mode="or")
            b = blayer.Layer(table, sheet, mode="spec")
            tally["어긋난 구간 (or 의 셈)"] += a.clash
            tally["   그중 없음 쪽이 `nil`"] += b.clash_nil
            tally["   그중 없음 쪽이 `none`"] += b.clash_none
            unknown.update(b.unknown)
            flip = val = 0
            for box in ("H", "V"):
                one, two = getattr(a, box), getattr(b, box)
                for key, left in one.items():
                    right = two[key]
                    if (left[0] == blayer.LINE) != (right[0] == blayer.LINE):
                        flip += 1
                        tally["선/없음이 바뀌는 구간"] += 1
                        tally["   선 → 없음" if left[0] == blayer.LINE
                              else "   없음 → 선"] += 1
                    elif left[0] == blayer.LINE:
                        if (left[3]["val"], left[3]["sz"]) != \
                                (right[3]["val"], right[3]["sz"]):
                            val += 1
                            tally["val 이 바뀌는 구간"] += 1
            lit_a = any(x[0] == blayer.LINE for x in
                        list(a.H.values()) + list(a.V.values()))
            lit_b = any(x[0] == blayer.LINE for x in
                        list(b.H.values()) + list(b.V.values()))
            if not lit_a:
                none_or.add((name, label.path))
            if not lit_b:
                none_spec.add((name, label.path))
            if lit_a != lit_b:
                none_rows.append((name, label.path, lit_a, lit_b))
            if flip:
                flip_rows.append((name, label.path, flip))
            if val:
                val_rows.append((name, label.path, val))
    print("경로 %d · 본문 표 %d · 문서 %d" % (len(argv), tables, len(docs)))
    print()
    print("## 구간 수")
    for key in ("어긋난 구간 (or 의 셈)", "   그중 없음 쪽이 `nil`",
                "   그중 없음 쪽이 `none`", "선/없음이 바뀌는 구간",
                "   선 → 없음", "   없음 → 선", "val 이 바뀌는 구간"):
        print("   %-28s %7d" % (key, tally[key]))
    print()
    print("## 표 수 — 보이는 선 없음")
    print("   `or`   **%d표**" % len(none_or))
    print("   `spec` **%d표**" % len(none_spec))
    print("   새로 선 없음이 되는 표 %d개 · 선 있음이 되는 표 %d개"
          % (len(none_spec - none_or), len(none_or - none_spec)))
    for name, path, lit_a, lit_b in sorted(none_rows)[:20]:
        print("      %-22s %-12s or %s → spec %s"
              % (name[:22], path, "선있음" if lit_a else "선없음",
                 "선있음" if lit_b else "선없음"))
    if len(none_rows) > 20:
        print("      … %d표 더" % (len(none_rows) - 20))
    print()
    print("## 표에 없는 선 종류")
    print("   %s" % (dict(unknown) or "없음"))
    print()
    print("## 선/없음이 바뀐 표 (상위)")
    for name, path, got in sorted(flip_rows, key=lambda x: -x[2])[:12]:
        print("   %-22s %-12s %d구간" % (name[:22], path, got))
    print()
    print("## `val` 이 바뀐 표 (상위)")
    for name, path, got in sorted(val_rows, key=lambda x: -x[2])[:12]:
        print("   %-22s %-12s %d구간" % (name[:22], path, got))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
