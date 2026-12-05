# -*- coding: utf-8 -*-
"""F-1 — 각주 글자가 **다른 각주 것으로 바뀐다**. 기제와 규모. 측정 전용.

    python3 05_external/tools/f1_footnote.py <경로...>

## 기제 — 두 층에 걸쳐 있다

    ① parse._part_blocks   `w:footnote` 래퍼를 펴면서 **`w:id` 를 버린다**.
                           IR₀ 가 각주 ↔ id 의 결속을 잃는다
    ② emit.render          그 손실을 **위치**로 메운다 — 글자가 있는 문단을
                           순서대로 1·2·3… 으로 번호 매기고
                           `FootnoteRef.ident`(= **원문 id**)로 조회한다

세 조건에서 어긋난다.

    (a) 각주 본문이 **두 문단 이상**이면 그 각주가 번호 둘을 먹고 **이후가
        전부 한 칸씩 밀린다**
    (b) 각주 id 가 **1 부터 연속이 아니면** 어긋난다 (Word 는 삭제 뒤
        1·2·4 를 쓴다)
    (c) 분리선 각주(`separator`·`continuationSeparator`, 흔히 id −1·0)에
        글자가 있으면 밀린다

## 세는 법 — 원문 XML 에서 **독립으로** 센다

`parse.py` 를 쓰지 않는다 (§6.5 — 제품 코드에서 기대를 유도하지 않는다).
`footnotes.xml` 에서 `w:footnote/@w:id` 와 그 안의 글자 있는 `w:p` 수를 세고,
`document.xml` 에서 `w:footnoteReference/@w:id` 를 거둔다. 그 둘로 **올바른
매핑**을 만들고, `emit` 의 위치 매핑과 견준다.

## 세는 갈래 — **누락과 바뀜만** (AGENTS.md §6.6)

0번(빈 글자)과 '다른 각주의 글자로 바뀜'을 센다. **2번 이상(중복)은 세지
않는다** — 같은 각주 글자가 두 번 나가도 어느 칸에도 나타나지 않는다.
"""
from __future__ import annotations

import collections
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SKIP = ("separator", "continuationSeparator", "continuationNotice")


def read(src, name):
    try:
        with zipfile.ZipFile(src) as zf:
            if name not in zf.namelist():
                return None
            return ET.fromstring(zf.read(name))
    except BaseException:                                   # noqa: BLE001
        return None


def text_of(node):
    out = []
    for item in node.iter():
        if item.tag == W + "t" and item.text:
            out.append(item.text)
        elif item.tag == W + "tab":
            out.append("\t")
    return "".join(out)


def notes(root):
    """`[(id, 종류, [글자 있는 문단…])]` — 원문 순서."""
    out = []
    for note in root.findall(W + "footnote"):
        ident = note.get(W + "id", "")
        kind = note.get(W + "type", "")
        paras = []
        for para in note.findall(W + "p"):
            got = text_of(para).strip()
            if got:
                paras.append(got)
        out.append((ident, kind, paras))
    return out


def refs(root):
    """본문이 참조한 각주 id — 문서 순서."""
    return [item.get(W + "id", "")
            for item in root.iter(W + "footnoteReference")]


def main(argv) -> int:
    tally = collections.Counter()
    rows, docs, bad_docs = [], set(), set()
    shapes = collections.Counter()
    for src in argv:
        foot = read(src, "word/footnotes.xml")
        body = read(src, "word/document.xml")
        if foot is None or body is None:
            continue
        got = notes(foot)
        if not got:
            continue
        docs.add(os.path.basename(src))
        real = [(i, k, p) for i, k, p in got if k not in SKIP and p]
        # ① 올바른 매핑 — id → 그 각주의 글자
        right = {i: " ".join(p) for i, k, p in real}
        # ② `emit.render` 의 위치 매핑 — 글자 있는 문단을 **전부** 늘어놓고
        #    1 부터 번호를 준다 (분리선은 글자가 없어 저절로 빠진다)
        flat = [t for _i, _k, p in got for t in p]
        guess = {str(n): t for n, t in enumerate(flat, 1)}
        tally["각주"] += len(real)
        tally["문단 2개 이상인 각주"] += sum(1 for _i, _k, p in real
                                             if len(p) > 1)
        ids = [i for i, _k, _p in real]
        want = [str(n) for n in range(1, len(ids) + 1)]
        if ids != want:
            tally["id 가 1 부터 연속이 아닌 문서"] += 1
        shapes[tuple(sorted(collections.Counter(
            len(p) for _i, _k, p in real).items()))] += 1
        wrong = 0
        for ident in refs(body):
            if ident not in right:
                tally["참조한 id 가 각주에 없다"] += 1
                continue
            tally["참조"] += 1
            here = guess.get(ident)
            if here is None:
                wrong += 1
                tally["위치 매핑이 **아무 글자도** 주지 않는다"] += 1
            elif here.strip() != right[ident].strip():
                wrong += 1
                tally["위치 매핑이 **다른 각주**의 글자를 준다"] += 1
                if len(rows) < 40:
                    rows.append((os.path.basename(src)[:22], ident,
                                 right[ident][:46], here[:46]))
        if wrong:
            bad_docs.add(os.path.basename(src))
    print("## 규모")
    print("   각주가 있는 문서 **%d개** · 어긋나는 문서 **%d개**"
          % (len(docs), len(bad_docs)))
    for key in ("각주", "참조", "문단 2개 이상인 각주",
                "id 가 1 부터 연속이 아닌 문서",
                "위치 매핑이 **다른 각주**의 글자를 준다",
                "위치 매핑이 **아무 글자도** 주지 않는다",
                "참조한 id 가 각주에 없다"):
        print("   %-40s %6d" % (key, tally[key]))
    print()
    print("## 각주의 문단 수 모양 (문서 단위)")
    for key, n in shapes.most_common(8):
        print("   %-40s %4d문서" % (str(dict(key)), n))
    print()
    print("## 오염 예시")
    print("   %-22s %4s  %s" % ("문서", "id", "올바른 글자 → 위치 매핑의 글자"))
    for one in rows[:12]:
        print("   %-22s %4s  %r" % (one[0], one[1], one[2]))
        print("   %-22s %4s  → %r" % ("", "", one[3]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
