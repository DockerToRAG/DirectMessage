# -*- coding: utf-8 -*-
"""테두리 층 — **제품과 측정 도구를 대조한다** (D-90).

`blayer.py` 에만 있던 층 합성을 `dla/borders.py` 로 옮겼다. 두 구현이
갈리면 표 풀기 정책(묶음 E)이 조용히 틀린다. 그래서 **측정 도구를 독립
기준으로 두고** 코퍼스의 표 전부에서 둘을 견준다.

    보이는 선 유무     구간 수까지 같은지 본다 — 유무만 보면 한 구간이
                     어긋나도 통과한다
    머리 서식 켜짐     `tblLook` 이 켠 `firstRow`·`firstCol` 조건부

**한쪽을 다른 쪽에서 import 하지 않는다.** 그러면 이 대조가 뜻을 잃는다.
`blayer` 는 `styles.xml` 을 `zipfile` 로 직접 읽고 제품은 IR₀ 의
`table_styles` 를 읽으므로, **전사 경로까지 함께 검증된다.**

    PYTHONPATH=03_src python3 04_check/borders.py [경로...]
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, os.path.join(ROOT, "05_external", "tools"))

from word2md import parse                                    # noqa: E402
from word2md.dla import borders, walk                        # noqa: E402

import blayer                                                # noqa: E402


def _docs():
    return sorted(p for p in glob.glob(os.path.join(ROOT, "00_test", "**",
                                                     "*.docx"),
                                        recursive=True)
                  if not os.path.basename(p).startswith("~$")
                  and "_out" not in p)


def check(path, bad):
    """한 문서. 표마다 두 구현을 견준다."""
    doc = parse.parse(path)
    mine = borders.sheet_of(doc)
    theirs = blayer.styles(path)
    case = unicodedata.normalize("NFC",
                                 os.path.basename(path))[:-len(".docx")]
    tables = walk.tables(doc)
    for site in tables:
        got = borders.analyze(site.table, mine)
        layer = blayer.Layer(site.table, theirs)
        want = sum(1 for store in (layer.H, layer.V)
                   for value in store.values()
                   if value[0] == blayer.LINE)
        if got.lines != want:
            bad.append("%s %s — 보이는 선 제품 %d / 측정 %d"
                       % (case, site.path, got.lines, want))
        # 머리 서식 — 측정 도구 쪽은 `cond` 와 `look` 으로 다시 센다
        flag = blayer.look(site.table)
        ident = getattr(site.table.style, "ident", "")
        cond = theirs.get(ident, {"cond": {}})["cond"]
        said = ""
        for kind in borders.HEAD_KINDS:
            if kind in cond and flag.get(kind, False):
                said = kind
                break
        if got.head_kind != said:
            bad.append("%s %s — 머리 서식 제품 %r / 측정 %r"
                       % (case, site.path, got.head_kind, said))
    return len(tables)


def main(argv=()) -> int:
    found = list(argv) or _docs()
    bad: list = []
    total = 0
    print("%-30s %s" % ("문서", "표"))
    print("-" * 44)
    for path in found:
        try:
            count = check(path, bad)
        except Exception as why:                            # noqa: BLE001
            bad.append("%s — %s: %s"
                       % (os.path.basename(path), type(why).__name__, why))
            continue
        total += count
        print("%-30s %4d"
              % (unicodedata.normalize("NFC",
                                       os.path.basename(path))[:30], count))
    print()
    if not bad:
        print("문서 %d개 · 표 %d개 · **어긋남 0건**" % (len(found), total))
        print("제품(`dla/borders.py`)과 측정 도구(`blayer.py`)가 같다.")
        return 0
    print("── 어긋남 ──")
    for line in bad[:20]:
        print("   %s" % line)
    if len(bad) > 20:
        print("   … 외 %d건" % (len(bad) - 20))
    print()
    print("어긋남 %d건 · 표 %d개" % (len(bad), total))
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
