# -*- coding: utf-8 -*-
"""C3 · TX-1 — 글상자 묶음의 **좌표 비교 가능성**과 판정용 자료 (F-32).

`txbx_order.py` 는 역전 묶음의 **수**를 셌다 (71묶음 중 `flipped` 30 ·
`flipped_worded` 13). 이 도구는 그 13묶음을 **사람이 판정할 자료**로
펼치고, 좌표를 쓸 수 있는지를 따로 센다.

## 좌표 비교 가능성

`wp:anchor` 의 자리 선언은 두 꼴이다.

    wp:posOffset   **절대값**(EMU) — 비교할 수 있다
    wp:align       `left`·`center`·`right`·`top` 같은 **상대 낱말** —
                   같은 낱말끼리는 서열이 없고, 다른 낱말끼리도 쪽
                   너비를 알아야 견줄 수 있다

그래서 **묶음 안의 모든 상자가 `posOffset` 을 가질 때만** `(y, x)` 로
정렬할 수 있다. 그것이 "조건부 순서" 다 — 조건을 못 채운 묶음은 XML
순서를 그대로 둔다.

`align` 을 쓴 상자가 섞인 묶음은 **부분 정렬도 하지 않는다.** 일부만
옮기면 옮긴 것과 안 옮긴 것의 상대 순서가 어느 쪽 근거도 아니게 된다.

**LibreOffice 가 없으므로 렌더링 이미지는 만들지 않는다** (사용자 지시
2026-12-04). 좌표와 글자만으로 표를 낸다.

    python3 -I 05_external/tools/c3_txbx.py <문서...> [--out <경로>]
"""

from __future__ import annotations

import argparse
import collections
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)

import h1_decl as H1                                        # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
WP = ("{http://schemas.openxmlformats.org/drawingml/2006/"
      "wordprocessingDrawing}")
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
# EMU → 포인트. 914400 EMU = 1 인치 = 72 pt. **외부 표준 근거 상수**
EMU_PER_PT = 12700


def place(anchor, which):
    """`(값, 꼴)` — 꼴은 `offset` · `align` · `없음`."""
    node = anchor.find(WP + which)
    if node is None:
        return None, "없음"
    px = node.find(WP + "posOffset")
    if px is not None and (px.text or "").strip():
        try:
            return int(px.text), "offset"
        except ValueError:
            return None, "없음"
    align = node.find(WP + "align")
    if align is not None and (align.text or "").strip():
        return align.text.strip(), "align"
    return None, "없음"


def scan(path):
    """묶음 목록. 각 묶음은 상자의 좌표·글자를 담는다."""
    try:
        with zipfile.ZipFile(path) as box:
            root = ET.fromstring(box.read("word/document.xml"))
    except (zipfile.BadZipFile, KeyError, OSError, ET.ParseError):
        return []
    body = root.find(W + "body")
    if body is None:
        return []
    blocked = {id(n) for skip in body.iter(MC + "Fallback")
               for n in skip.iter()}
    out = []
    for index, block in enumerate(body):
        anchors = [a for a in block.iter(WP + "anchor")
                   if id(a) not in blocked]
        if len(anchors) < 2:
            continue
        boxes = []
        for order, anchor in enumerate(anchors):
            y, y_kind = place(anchor, "positionV")
            x, x_kind = place(anchor, "positionH")
            words = "".join(t.text or "" for t in anchor.iter(W + "t"))
            boxes.append(dict(xml=order, y=y, x=x,
                              y_kind=y_kind, x_kind=x_kind,
                              text=" ".join(words.split())[:34],
                              chars=len(words.strip())))
        can = all(one["y_kind"] == "offset" and one["x_kind"] == "offset"
                  for one in boxes)
        worded = [one for one in boxes if one["chars"]]
        order_pos = ([one["xml"] for one in
                      sorted(worded, key=lambda r: (r["y"], r["x"],
                                                    r["xml"]))]
                     if can and worded else [])
        out.append(dict(block=index, boxes=boxes, can=can,
                        worded=len(worded),
                        flipped=bool(order_pos)
                        and order_pos != sorted(order_pos),
                        order_pos=order_pos))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--cases", type=int, default=13)
    args = ap.parse_args(argv)

    total = collections.Counter()
    kinds = collections.Counter()
    docs = collections.Counter()
    flipped = []
    for path in sorted(args.docs):
        got = scan(path)
        if got:
            docs[H1.group_of(path)] += 1
        for group in got:
            total["묶음"] += 1
            total["좌표 비교 가능" if group["can"]
                  else "좌표 비교 불가"] += 1
            if group["worded"] >= 2:
                total["글자 있는 상자 2개 이상"] += 1
            for one in group["boxes"]:
                kinds[(one["y_kind"], one["x_kind"])] += 1
            if group["flipped"]:
                total["역전 (글자 있는 상자)"] += 1
                flipped.append((os.path.basename(path), group))

    print("# C3 · TX-1 — 글상자 묶음의 좌표와 순서")
    print()
    print("문서 %d개 · 묶음이 있는 문서 %d개"
          % (len(args.docs), sum(docs.values())))
    print()
    for key in ("묶음", "좌표 비교 가능", "좌표 비교 불가",
                "글자 있는 상자 2개 이상", "역전 (글자 있는 상자)"):
        print("%-24s %6d" % (key, total[key]))
    print()
    print("집단 — %s" % " · ".join("%s %d" % kv
                                  for kv in sorted(docs.items())))
    print()
    print("## 자리 선언의 꼴 — `(세로, 가로)`")
    print()
    print("**`offset` 만 비교할 수 있다.** `align` 은 상대 낱말이라 같은")
    print("낱말끼리 서열이 없고, 다른 낱말끼리도 쪽 너비를 알아야 한다.")
    print()
    for (y_kind, x_kind), count in kinds.most_common():
        print("   %-10s %-10s %6d" % (y_kind, x_kind, count))
    print()
    print("## 역전 묶음 — 판정용 자료")
    print()
    print("`XML` 은 선언 순서(= 지금 출력 순서) · `자리` 는 `(y, x)` 를 pt 로")
    print("바꾼 값 · `정렬` 은 `(y, x)` 로 매긴 순서다. **판정 칸은 사람이**")
    print("**채운다** — 어느 순서가 본문의 읽기 흐름에 맞는가.")
    print()
    for name, group in flipped[:args.cases]:
        print("### %s  body[%d] — 상자 %d개 (글자 있는 것 %d개)"
              % (name[:40], group["block"], len(group["boxes"]),
                 group["worded"]))
        print()
        print("   %-4s %-9s %-9s %-5s %s"
              % ("XML", "세로pt", "가로pt", "정렬", "글자"))
        rank = {one: k + 1 for k, one in enumerate(group["order_pos"])}
        for one in group["boxes"]:
            if not one["chars"]:
                continue
            print("   %-4d %-9.1f %-9.1f %-5s %r"
                  % (one["xml"], one["y"] / EMU_PER_PT,
                     one["x"] / EMU_PER_PT,
                     rank.get(one["xml"], "-"), one["text"]))
        print()
        print("   지금 출력 순서  %s" % " → ".join(
            str(one["xml"]) for one in group["boxes"] if one["chars"]))
        print("   `(y, x)` 순서   %s" % " → ".join(
            str(one) for one in group["order_pos"]))
        print("   판정 [            ]  (XML / 좌표 / 판정 불가)")
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
