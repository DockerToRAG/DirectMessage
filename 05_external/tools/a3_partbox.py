# -*- coding: utf-8 -*-
"""A3 가 드러낸 결함 — **파트 안 글상자 문단**이 IR₀ 에 오지 않는다.

`parse._blocks` 는 `boxes=True` 일 때 문단에 앵커된 `w:txbxContent` 를
펼치는데, 파트는 `_blocks_of` 를 지나고 그 함수가 `_textboxes` 를
부르지 않는다. 그래서 머리말·꼬리말·각주 안의 글상자 문단이 사라진다.

`tdf81345` 에서 `header1` −2 · `header2` −2 로 처음 보였다 (`roundtrip`
의 문단 178 → 174). 전수 규모를 센다.

**출력 손실은 0 이다** — 머리말·꼬리말은 정책상 출력하지 않는다
(`AGENTS.md` §5). reader 의 "원본 정보를 손실 없이 옮긴다" 약속에만
걸린다.

    python3 -I 05_external/tools/a3_partbox.py <문서...>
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
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, parse                              # noqa: E402

import h1_decl as H1                                        # noqa: E402

W = parse.W
MC = parse.MC


def count_blocks(blocks):
    got = 0
    for one in blocks:
        if isinstance(one, ir0.Paragraph):
            got += 1
        elif isinstance(one, ir0.Table):
            for row in one.rows:
                for cell in row.cells:
                    got += count_blocks(cell.blocks)
        elif isinstance(one, ir0.Sdt):
            got += count_blocks(one.blocks)
    return got


def measure(path):
    """`{파트: (원문 w:p, IR₀ 문단, 상자 안 w:p)}`."""
    doc = parse.parse(path)
    mine = {}
    for part in doc.parts:
        mine[part.name] = count_blocks(part.blocks)
    out = {}
    with zipfile.ZipFile(path) as box:
        for name in sorted(box.namelist()):
            base = os.path.basename(name)
            if not name.startswith("word/") or not name.endswith(".xml"):
                continue
            if not base.startswith(("header", "footer", "footnote",
                                    "endnote", "comment")):
                continue
            if name not in mine:
                continue
            root = ET.fromstring(box.read(name))
            blocked = set()
            for skip in root.iter(MC + "Fallback"):
                for node in skip.iter():
                    blocked.add(id(node))
            total = sum(1 for one in root.iter(W + "p")
                        if id(one) not in blocked)
            inside = 0
            for shell in root.iter(W + "txbxContent"):
                if id(shell) in blocked:
                    continue
                inside += len(list(shell.iter(W + "p")))
            out[name] = (total, mine[name], inside)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    args = ap.parse_args(argv)

    docs = collections.Counter()
    total = collections.Counter()
    shown = []
    bad = []
    for path in sorted(args.docs):
        try:
            got = measure(path)
        except Exception as why:                            # noqa: BLE001
            bad.append((path, "%s: %s" % (type(why).__name__, why)))
            continue
        gap = 0
        boxed = 0
        for name, (raw, mine, inside) in sorted(got.items()):
            gap += raw - mine
            boxed += inside
        if gap or boxed:
            docs[H1.group_of(path)] += 1
            total["빠진 문단"] += gap
            total["상자 안 문단"] += boxed
            if len(shown) < 10:
                shown.append((os.path.basename(path), gap, boxed,
                              sorted(got.items())))
    print("# A3′ · 파트 안 글상자 문단")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(args.docs) - len(bad), len(bad)))
    print()
    print("%-16s %8d" % ("빠진 문단", total["빠진 문단"]))
    print("%-16s %8d" % ("파트 상자 안 문단", total["상자 안 문단"]))
    print("문서 — %s" % (" · ".join("%s %d" % (k, v)
                                   for k, v in sorted(docs.items()))
                        or "0"))
    print()
    if shown:
        print("## 예시")
        print()
        for name, gap, boxed, parts in shown:
            print("   %-34s 빠짐 %d · 상자 안 %d" % (name[:34], gap, boxed))
            for pname, (raw, mine, inside) in parts:
                if raw != mine or inside:
                    print("      %-26s 원문 %3d · IR₀ %3d · 상자 안 %d"
                          % (os.path.basename(pname), raw, mine, inside))
        print()
    for path, why in bad:
        print("실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
