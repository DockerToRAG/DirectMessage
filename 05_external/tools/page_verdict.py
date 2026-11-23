# -*- coding: utf-8 -*-
"""`P₁` 의 판정을 외부 코퍼스에 돌려 보고한다 (계획 §커밋 4).

제품 코드를 바꾸지 않는다 — `pipeline.run` 과 `pages.refine` 을 부른다.

보고하는 것

    ① provenance 분포                     304문서
    ② CE 와 τ 의 분포                      캐시 있는 문서
    ③ V 에서의 판정                        66문서 (캐시 ∧ Pages ∧ 캐시+1=Pages)
    ④ 2차 지표 — 추정 쪽 수 − <Pages>       캐시 없이 Pages 만 있는 문서
    ⑤ 쪽 수 불일치 |(캐시+1) − 추정|         304문서
    ⑥ 건너뜀 블록 수 · 최대 폭
    ⑦ 민감도 — `A` 등급 em비율 ∈ {0.5, 1.0}  V

    python3 05_external/tools/page_verdict.py <경로...>
"""

from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                            # noqa: E402
from word2md.dla import heights, pages, pipeline     # noqa: E402

W = parse.W
EP = ("{http://schemas.openxmlformats.org/officeDocument/2006/"
      "extended-properties}")


def _pages_told(path):
    try:
        app = ET.fromstring(zipfile.ZipFile(path).read("docProps/app.xml"))
        node = app.find(EP + "Pages")
        return int((node.text or "").strip())
    except Exception:
        return None


def _bucket(value, edges=(0, 1, 5, 20)):
    size = abs(value)
    if size == 0:
        return "0"
    if size <= 1:
        return "±1"
    if size <= 5:
        return "±2…5"
    if size <= 20:
        return "±6…20"
    return "±21 이상"


def _table(title, counts, order=None):
    print("### %s" % title)
    print()
    print("| 값 | 문서 |")
    print("|---|---:|")
    keys = order or sorted(counts)
    for key in keys:
        if key in counts:
            print("| %s | %d |" % (key, counts[key]))
    print()


def main(argv) -> int:
    rows = []
    for index, path in enumerate(sorted(argv), 1):
        try:
            doc = parse.parse(path)
            labels = pipeline.run(doc)
        except Exception:
            continue
        told = labels.verdict
        if told is None:
            continue
        rows.append((os.path.basename(path), labels, told,
                     _pages_told(path), doc))
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(argv)), flush=True)

    print()
    print("## 잰 문서 %d개" % len(rows))
    print()

    # ① provenance
    kinds = {}
    for _, _, told, _, _ in rows:
        kinds[told.provenance] = kinds.get(told.provenance, 0) + 1
    _table("① provenance 분포", kinds,
           ["cached", "cached_low", "estimated"])

    # ② CE · τ
    ce_vs = {}
    for _, _, told, _, _ in rows:
        if not told.cached:
            continue
        ce_vs["CE < τ (추정기가 기저율보다 낫다)" if told.ce < told.tau
              else "CE ≥ τ"] = ce_vs.get(
                  "CE < τ (추정기가 기저율보다 낫다)" if told.ce < told.tau
                  else "CE ≥ τ", 0) + 1
    _table("② 캐시 있는 문서의 CE 대 τ", ce_vs)
    spread = {}
    for _, _, told, _, _ in rows:
        if not told.cached:
            continue
        gap = told.ce - told.tau
        key = ("CE−τ ≤ 0" if gap <= 0 else "0 < CE−τ ≤ 0.5" if gap <= 0.5
               else "0.5 < CE−τ ≤ 2" if gap <= 2 else "CE−τ > 2")
        spread[key] = spread.get(key, 0) + 1
    _table("② CE − τ 의 분포", spread,
           ["CE−τ ≤ 0", "0 < CE−τ ≤ 0.5", "0.5 < CE−τ ≤ 2", "CE−τ > 2"])

    # ③ V · ④ P⁻ · ⑤ 쪽 수 불일치
    v_rows, minus, gap_all = [], {}, {}
    for name, labels, told, pg, doc in rows:
        est = told.pages
        if told.cached and pg and (len(
                [b for b in labels.bounds0 if b.source == "cached"]) + 1) == pg:
            v_rows.append((name, told))
        if not told.cached and pg:
            minus[_bucket(est - pg)] = minus.get(_bucket(est - pg), 0) + 1
        base = len([b for b in labels.bounds0 if b.source == "cached"]) + 1
        gap_all[_bucket(est - base)] = gap_all.get(_bucket(est - base), 0) + 1

    print("### ③ 검증 집합 V — %d문서" % len(v_rows))
    print()
    if v_rows:
        win = sum(1 for _, t in v_rows if t.ce < t.tau)
        print("`CE < τ` **%d / %d** (%.1f%%)"
              % (win, len(v_rows), 100.0 * win / len(v_rows)))
        print()
        print("| 판정 | 문서 |")
        print("|---|---:|")
        got = {}
        for _, t in v_rows:
            got[t.provenance] = got.get(t.provenance, 0) + 1
        for key in ("cached", "cached_low", "estimated"):
            if key in got:
                print("| %s | %d |" % (key, got[key]))
        print()
    _table("④ 2차 지표 — (추정 쪽 수 − `<Pages>`) · 캐시 없이 `Pages` 만",
           minus, ["0", "±1", "±2…5", "±6…20", "±21 이상"])
    _table("⑤ 쪽 수 불일치 — (추정 − (캐시+1)) · 전체",
           gap_all, ["0", "±1", "±2…5", "±6…20", "±21 이상"])

    # ⑥ 건너뜀
    skip_blocks = 0
    widest = 0
    skip_docs = set()
    for name, labels, _, _, _ in rows:
        for item in labels.pages1:
            width = item.span[1] - item.span[0]
            if width:
                skip_blocks += 1
                skip_docs.add(name)
                widest = max(widest, width + 1)
    print("### ⑥ 번호 건너뜀")
    print()
    print("두 쪽 이상 걸치는 block **%d개 · %d문서** · 최대 걸침 **%d쪽**"
          % (skip_blocks, len(skip_docs), widest))
    print()

    # ⑦ 민감도 — `A` 등급 em비율
    print("### ⑦ 민감도 — `A` 등급 em비율 (V %d문서)" % len(v_rows))
    print()
    print("| `A` em비율 | `CE < τ` 문서 | CE 중위값 |")
    print("|---|---:|---:|")
    names = {name for name, _ in v_rows}
    for ratio in (0.5, 1.0):
        wins, every = 0, []
        for name, labels, told, pg, doc in rows:
            if name not in names:
                continue
            scale = heights.Scale(stat=labels.stats,
                                  default_size=doc.default_size,
                                  ambiguous=ratio)
            _, _, again = pages.refine(doc, labels.bounds0, scale)
            every.append(again.ce)
            if again.ce < again.tau:
                wins += 1
        every.sort()
        mid = every[len(every) // 2] if every else 0.0
        print("| %.1f | %d / %d | %.4f |" % (ratio, wins, len(names), mid))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
