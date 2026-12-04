# -*- coding: utf-8 -*-
"""B3 측정 — `pageBreakBefore` 의 **스타일 사슬** 몫 (PG-1 K).

`pages.py` 는 문단이 **직접 선언한** `pPr/pageBreakBefore` 만 본다.
스타일이 건 것은 읽지 않는다 — PG-1 이 "문단 직접 101 · 스타일 사슬 38"
로 쟀다. 구현 전에 다시 센다.

`styles.xml` 을 **`zipfile` 로 직접 읽는다** — 제품이 그 선언을 IR₀ 로
옮기지 않아 IR₀ 에 없다. `basedOn` 사슬을 따라 올라간다.

**실효값의 우선순위는 문단 직접 > 스타일 사슬**이다 (D-69 와 같은 꼴).
문단이 `w:val="0"` 으로 **끈** 경우를 스타일이 되살리면 안 된다.

    python3 -I 05_external/tools/b3_kbreak.py <문서...>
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
OFF = ("0", "false", "off")


def style_breaks(path):
    """`{스타일 id: 참/거짓}` — `basedOn` 사슬을 합성한 실효값."""
    own = {}
    based = {}
    try:
        with zipfile.ZipFile(path) as box:
            root = ET.fromstring(box.read("word/styles.xml"))
    except (KeyError, OSError, ET.ParseError):
        return {}
    for style in root.iter(W + "style"):
        ident = style.get(W + "styleId", "")
        parent = style.find(W + "basedOn")
        if parent is not None:
            based[ident] = parent.get(W + "val", "")
        node = style.find(W + "pPr/" + W + "pageBreakBefore")
        if node is not None:
            own[ident] = node.get(W + "val", "") not in OFF

    def walk(ident, seen=None):
        seen = seen or set()
        if ident in own:
            return own[ident]
        if ident in seen:
            return None
        seen.add(ident)
        up = based.get(ident)
        return walk(up, seen) if up else None

    out = {}
    for ident in set(list(own) + list(based)):
        got = walk(ident)
        if got is not None:
            out[ident] = got
    return out


def measure(path):
    doc = parse.parse(path)
    table = style_breaks(path)
    out = collections.Counter()
    cases = []
    for index, block in enumerate(doc.body):
        if not isinstance(block, ir0.Paragraph):
            continue
        prop = block.props.get("pPr/pageBreakBefore")
        direct = None
        if prop is not None:
            direct = prop.val not in OFF
        ident = getattr(block.style, "ident", "") or ""
        chain = table.get(ident)
        if direct is not None:
            out["문단 직접" if direct else "문단 직접 · 끔"] += 1
            if chain is not None and chain != direct:
                out["문단이 스타일을 덮는다"] += 1
            continue
        if chain:
            out["스타일 사슬"] += 1
            if len(cases) < 3:
                cases.append((index, ident, block.text.strip()[:40]))
        elif chain is False:
            out["스타일 사슬 · 끔"] += 1
    return out, cases


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    args = ap.parse_args(argv)

    total = collections.Counter()
    docs = collections.Counter()
    shown = []
    bad = []
    for path in sorted(args.docs):
        try:
            got, cases = measure(path)
        except Exception as why:                            # noqa: BLE001
            bad.append((path, "%s: %s" % (type(why).__name__, why)))
            continue
        total.update(got)
        if got["스타일 사슬"]:
            docs[H1.group_of(path)] += 1
            if len(shown) < 9:
                shown.extend((os.path.basename(path),) + one
                             for one in cases)
    print("# B3 · `pageBreakBefore` 의 출처")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(args.docs) - len(bad), len(bad)))
    print()
    for key in ("문단 직접", "문단 직접 · 끔", "스타일 사슬",
                "스타일 사슬 · 끔", "문단이 스타일을 덮는다"):
        print("%-22s %8d" % (key, total[key]))
    print()
    print("스타일 사슬이 든 문서 — %s"
          % (" · ".join("%s %d" % (k, v) for k, v in sorted(docs.items()))
             or "0"))
    print()
    if shown:
        print("## 스타일 사슬 예시")
        print()
        for name, index, ident, text in shown[:9]:
            print("   %-30s body[%-4d] %-24s %r"
                  % (name[:30], index, ident[:24], text))
        print()
    for path, why in bad:
        print("실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
