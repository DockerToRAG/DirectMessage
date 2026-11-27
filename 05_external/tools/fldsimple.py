# -*- coding: utf-8 -*-
"""`w:fldSimple` 안의 글자가 **IR₀ 에 들어오지 않는다**. 규모. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/fldsimple.py <경로...>

TOC-1 을 준비하며 드러난 사실이다. `parse._inlines` 의 분기는
`w:r`·`w:hyperlink`·`m:oMath(Para)`·`w:sdt` 뿐이고 **`w:fldSimple` 이
없다.** 필드를 "간단 꼴" 로 적은 문서에서는 그 필드의 **결과 글자**가 문단
`text` 에 들어오지 않는다.

    <w:p><w:fldSimple w:instr=" PAGE "><w:r><w:t>7</w:t></w:r></w:fldSimple>
    </w:p>

    IR₀ 문단 text  ''        ← 글자가 사라진다
    원문 글자       '7'

## 첫 판의 결함 — 본문만 봤다

처음에는 `word/document.xml` 의 본문만 셌고 **0 건**이 나왔다. 바이트로
훑어 보니 4건이 있었고 **전부 머리말·꼬리말 파트**였다. 이 판은
`word/*.xml` **모든 파트**를 보고, 파트 문단은 IR₀ `walk.parts` 와
견준다.

## 세는 법

파트마다 `w:fldSimple` 의 수와 그 안의 글자를 세고, 같은 파트의 IR₀ 문단
글자에 그 글자가 **들어 있는지** 본다. 본문은 `walk.paragraphs`, 파트는
`walk.parts` 로 받는다. 문단 짝을 맞추지 않고 **파트 전체 글자**에 들어
있는지로 본다 — 건수가 적고, 자리보다 "있나 없나" 가 묻는 것이다.
"""
from __future__ import annotations

import collections
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                       # noqa: E402
from word2md.dla import walk                                    # noqa: E402
import toc1 as T                                                # noqa: E402

W = T.W


def simple_text(node):
    out = []
    for item in node.iter():
        if item.tag == W + "t" and item.text:
            out.append(item.text)
        elif item.tag == W + "tab":
            out.append("\t")
    return "".join(out)


def main(argv) -> int:
    tally = collections.Counter()
    kinds = collections.Counter()
    docs, rows, bad = set(), [], []
    for path in argv:
        name = os.path.basename(path)
        try:
            with zipfile.ZipFile(path) as zf:
                parts = [n for n in sorted(zf.namelist())
                         if n.startswith("word/") and n.endswith(".xml")
                         and b"<w:fldSimple" in zf.read(n)]
                found = [(n, ET.fromstring(zf.read(n))) for n in parts]
        except BaseException as exc:                           # noqa: BLE001
            bad.append((name, type(exc).__name__))
            continue
        if not found:
            continue
        docs.add(name)
        try:
            doc = parse.parse(path)
        except BaseException as exc:                           # noqa: BLE001
            bad.append((name, type(exc).__name__))
            continue
        body = " ".join(T.flat(s.text) for s in walk.paragraphs(doc))
        shelf = collections.defaultdict(list)
        for site in walk.parts(doc):
            shelf[site.path.split("[")[0]].append(T.flat(site.text))
        for part, root in found:
            for field in root.iter(W + "fldSimple"):
                head = (field.get(W + "instr", "") or "").split()
                kind = head[0].upper() if head else "(빈 instr)"
                kinds[kind] += 1
                text = T.flat(simple_text(field))
                tally["`w:fldSimple`"] += 1
                tally["본문" if part == "word/document.xml"
                      else "파트(머리말·꼬리말 등)"] += 1
                if not text:
                    tally["글자가 없다"] += 1
                    continue
                where = (body if part == "word/document.xml"
                         else " ".join(shelf.get(part, [])))
                if text in where:
                    tally["IR₀ 에 그 글자가 있다"] += 1
                else:
                    tally["IR₀ 에서 **사라졌다**"] += 1
                    tally["사라진 글자"] += len(text)
                rows.append((name, part, kind, text,
                             "있다" if text in where else "**없다**"))
    print("## 규모 — `w:fldSimple` (파트 전체)")
    print("   필드를 담은 문서 **%d개**" % len(docs))
    for key in ("`w:fldSimple`", "본문", "파트(머리말·꼬리말 등)",
                "글자가 없다", "IR₀ 에 그 글자가 있다",
                "IR₀ 에서 **사라졌다**", "사라진 글자"):
        print("   %-34s %8d" % (key, tally[key]))
    print()
    print("## `w:instr` 의 첫 낱말")
    for key, n in kinds.most_common(14):
        print("   %-24s %8d" % (key, n))
    print()
    print("## 자리 전부")
    print("   %-30s %-20s %-10s %-10s %s"
          % ("문서", "파트", "필드", "글자", "IR₀ 에"))
    for one in rows:
        print("   %-30s %-20s %-10s %-10s %s"
              % (one[0][:30], one[1], one[2][:10], one[3][:10], one[4]))
    if bad:
        print()
        print("## 읽기 실패 **%d개**" % len(bad))
        for name, why in bad[:6]:
            print("   %-40s %s" % (name[:40], why))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
