# -*- coding: utf-8 -*-
"""PG-SPAN — **걸친 블록**의 쪽 라벨과 그 표식. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/pgspan.py <경로...>
    PYTHONPATH=03_src python3 05_external/tools/pgspan.py -l <목록파일>

경로에 공백이 든 코퍼스가 있으므로 `-l` 로 **목록 파일**을 받는다. 제품은
`W2M_ROOT` 가 가리키는 트리에서 읽는다 — 기본은 이 파일의 상위 두 단계다.

## 세는 것 — `_carry_pages` 의 네 갈래 (분모는 **라벨 총수**)

`materialize._carry_pages` 는 쪽 라벨 하나에서 두 속성을 **독립으로** 싣는다.
그 분기를 여기서 **다시 구현한다** — 제품의 분기를 읽어 오면 분기를 바꿀 때
측정도 같이 바뀌어 아무것도 재지 못한다 (AGENTS.md §6.5).

    page 만        쪽이 올랐고 한 쪽에 담겼다
    page + span    쪽이 올랐고 두 쪽 이상에 걸쳤다
    span 만        쪽이 안 올랐는데 걸쳤다
    둘 다 없음     쪽도 안 오르고 걸치지도 않았다

## 표식은 **세 갈래로** 센다 (AGENTS.md §6.6)

`page` 를 받은 노드의 표식이 출력에 **몇 줄** 나오는가를 `0 / 1 / 2 이상`
으로 **모두** 센다. 한 갈래가 0 이어도 칸을 비우지 않는다.

    0번    표식을 낼 자리가 아니다 (셀 안 · 목록 항목 안 등)
    1번    정상
    2번+   같은 쪽 표식이 되풀이된다

표식 줄은 `^\\[Page_…\\]$` 로 찾고 **범위 꼴(`[Page_a-b]`)도 함께** 받는다.
한 꼴만 받으면 꼴이 바뀐 뒤 그 줄을 못 찾아 `0번` 으로 보인다.
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse                          # noqa: E402
from word2md.__main__ import convert                            # noqa: E402
from word2md.dla import pipeline, walk                          # noqa: E402

MARK = re.compile(r"^\[Page_(\d+)(?:-(\d+))?\]$")


def paths(argv):
    """경로 목록. `-l <파일>` 은 한 줄에 한 경로다 (공백이 든 이름 때문)."""
    out = []
    rest = list(argv)
    while rest:
        one = rest.pop(0)
        if one == "-l":
            with open(rest.pop(0), encoding="utf-8") as handle:
                out.extend(x.rstrip("\n") for x in handle if x.strip())
        else:
            out.append(one)
    return [x for x in out if not os.path.basename(x).startswith("~$")]


def census(labels):
    """네 갈래. `_carry_pages` 의 분기를 **독립으로 다시 구현한다**."""
    out = collections.Counter()
    spans = {}
    previous = 0
    for label in labels:
        rose = label.page > previous
        wide = label.span[1] > label.span[0]
        out["page+span" if rose and wide else
            "page" if rose else
            "span" if wide else "없음"] += 1
        if rose and wide:
            spans[label.path] = (label.page, label.span)
        previous = max(previous, label.page)
    return out, spans


def run(path):
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    got, spans = census(labels.pages1)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), labels.pages1)
    carried = {node.path: dict(node.attrs) for node in result.nodes}
    text, _ = convert(path)
    lines = collections.Counter(x for x in text.split("\n") if MARK.match(x))
    marks = sum(lines.values())

    # 제품이 실은 속성과 이 도구의 셈이 어긋나면 **측정 쪽을 먼저 의심한다**
    drift = 0
    for item in labels.pages1:
        attrs = carried.get(item.path, {})
        if (item.path in spans) != ("page_span" in attrs
                                    and "page" in attrs):
            drift += 1

    times = collections.Counter()
    for where, (page, _span) in sorted(spans.items()):
        del where
        count = lines.get("[Page_%d]" % page, 0)
        count += sum(n for key, n in lines.items()
                     if MARK.match(key).group(2)
                     and MARK.match(key).group(1) == str(page))
        times["0번" if not count else "1번" if count == 1 else "2번+"] += 1
    return got, marks, times, drift


def main(argv=()) -> int:
    found = paths(argv)
    if not found:
        print("경로가 없다")
        return 1
    print("제품 트리 %s" % os.path.join(ROOT, "03_src"))
    print("%-46s %5s %5s %5s %5s %6s %5s"
          % ("문서", "page", "p+s", "span", "없음", "표식", "바뀜"))
    print("-" * 86)
    total = collections.Counter()
    times = collections.Counter()
    docs = collections.Counter()
    broken = []
    for path in found:
        try:
            got, marks, each, drift = run(path)
        except Exception as oops:                      # noqa: BLE001
            broken.append((path, "%s: %s" % (type(oops).__name__, oops)))
            continue
        docs["읽음"] += 1
        total.update(got)
        total["표식"] += marks
        times.update(each)
        if drift:
            docs["속성 어긋남 문서"] += 1
            total["속성 어긋남"] += drift
        if got["page+span"]:
            docs["걸친 블록이 있는 문서"] += 1
        if each["1번"]:
            docs["표식이 바뀌는 문서"] += 1
        if got["page+span"] or got["span"]:
            print("%-46s %5d %5d %5d %5d %6d %5d"
                  % (os.path.basename(path)[:46], got["page"],
                     got["page+span"], got["span"], got["없음"], marks,
                     each["1번"]))
    labels = sum(total[k] for k in ("page", "page+span", "span", "없음"))
    print("-" * 86)
    print("문서 %d개 (주어진 %d · 읽기 실패 %d)"
          % (docs["읽음"], len(found), len(broken)))
    print("쪽 라벨 총수 %d  ← 네 갈래의 분모" % labels)
    for key in ("page", "page+span", "span", "없음"):
        print("  %-10s %6d / %d" % (key, total[key], labels))
    print("출력 표식 총수 %d" % total["표식"])
    print("`page+span` 노드의 표식 출력 횟수 (분모 %d)" % total["page+span"])
    for key in ("0번", "1번", "2번+"):
        print("  %-6s %6d / %d" % (key, times[key], total["page+span"]))
    print("표식이 바뀌는 문서 %d / %d  ·  걸친 블록이 있는 문서 %d / %d"
          % (docs["표식이 바뀌는 문서"], docs["읽음"],
             docs["걸친 블록이 있는 문서"], docs["읽음"]))
    print("속성 어긋남 %d건 · %d문서 (0 이 아니면 **측정 쪽을 먼저 의심한다**)"
          % (total["속성 어긋남"], docs["속성 어긋남 문서"]))
    for path, why in broken:
        print("  읽기 실패 %s — %s" % (os.path.basename(path), why))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
