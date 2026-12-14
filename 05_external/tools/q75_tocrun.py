# -*- coding: utf-8 -*-
"""Q-75 · `TOC` 결과 캐시를 **런 꼴**에서도 읽는다 — 셋째 오라클 자리.

## 왜 또 만드는가

`q65_cache.py` 는 캐시 항목을 **`w:hyperlink`** 로 찾는다 (`@w:anchor` 가
`_Toc` 으로 시작하는 것). 그런데 `TOC` 지시에 `\\h` 가 없으면 Word 는 항목을
**하이퍼링크로 싸지 않고** 평범한 런으로 적고 쪽 번호만 `PAGEREF` 필드로
둔다. 그 꼴의 문서는 `q65_cache.py` 가 **항목 0개**로 읽는다 — 캐시가 있는데
없다고 센다.

이 도구는 **필드 구간으로** 읽는다. `TOC` 필드의 **결과 구역**에 든 문단을
모으고, 각 문단에서 `PAGEREF` 가 든 조각을 쪽으로 떼고 남은 조각을
번호·제목으로 가른다 (`q65_cache.py` 의 규칙 N 과 같은 짜임이다). 짝은
**`PAGEREF` 가 가리키는 책갈피 이름**으로 맞춘다 — 제목 글자로 맞추지
않는다 (`'Definitions'` 가 한 문서에 두 번 나온다).

캐시 읽기는 `zipfile` + `xml.etree` 뿐이고 **제품을 import 하지 않는다.**
제품 쪽은 `--product 이름=<03_src 경로>` 로 **인자로 받는다** — 작업 트리를
읽지 않는다 (Q-64).

## 분모를 줄이지 않는다

`TOC` 필드 → 결과 구역 문단 → 앵커가 있는 항목 → 번호가 있는 항목 →
본문 라벨과 짝이 맞는 항목으로 **사다리로 찍는다** (F-47 의 눈). 번호가
없는 항목과 짝을 못 찾은 항목을 분모에서 빼지 않는다.

## 이전처 — **아직 없다** (Q-76 뒤)

`q65_cache.py` 2판(규칙 P)이 같은 자리 — `TOC` 결과 구역의 런 꼴 항목 — 를
읽고 **규칙 C**(가름을 본문 글자로 확인한다)까지 건다. 그러나 이 도구가 잡던
것을 그 판이 잡는다는 **변이 실험은 없다** — 그래서 이 도구를 지우지 않는다.
아는 차이는 하나다: 이 도구에는 규칙 C 가 없어 `다름` 에 **"번호가 본문
글자다"** 인 항목이 섞인다. 그것은 이 도구가 **더 약하다**는 말이지 두 도구가
같은 것을 잡는다는 말이 아니다.

## §6.6 — 이 도구는 **출력 횟수를 세지 않는다**

묻는 것은 **번호 값이 캐시와 같은가**이고 글자가 몇 번 나갔는가(0번 손실 ·
1번 · 2번 이상 중복)를 세지 않는다. 다만 **캐시가 번호를 말하는데 우리
라벨이 없는** 자리는 따로 센다 — 그것은 값이 아니라 **없음**이다.

사용법:

    python3 -I 05_external/tools/q75_tocrun.py \\
        --product base=/tmp/q75/base/03_src --product pA=/tmp/q75/pA/03_src \\
        --docx 05_external/data/docx-corpus/files/f6e3d1e4….docx

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOC_PREFIX = "_Toc"


def _purge() -> None:
    for name in sorted(sys.modules):
        if name == "word2md" or name.startswith("word2md."):
            del sys.modules[name]


def entries(path: str):
    """`TOC` 결과 구역의 항목 — `[(앵커, 번호, 제목, 쪽, 조각 수)]`.

    필드 구간을 **상태로** 따라간다. `w:fldChar` 의 `begin`·`separate`·`end`
    로 쌓고, 지시 글자(`w:instrText`)는 그 때 열려 있는 필드에 붙인다.
    """
    root = ET.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    stack = []
    out = []
    fields = 0
    for para in root.iter(W + "p"):
        tokens = []            # (무엇, 값, 쪽 조각인가)
        anchor = ""
        for node in para.iter():
            tag = node.tag
            if tag == W + "fldChar":
                kind = node.get(W + "fldCharType")
                if kind == "begin":
                    stack.append({"instr": "", "state": "pre"})
                elif kind == "separate":
                    if stack:
                        stack[-1]["state"] = "result"
                elif kind == "end":
                    if stack:
                        stack.pop()
                continue
            if tag == W + "instrText":
                if stack:
                    stack[-1]["instr"] += node.text or ""
                    if stack[-1]["instr"].strip().startswith("TOC"):
                        fields += 1 if stack[-1].get("counted") is None else 0
                        stack[-1]["counted"] = True
                continue
            inside_toc = any(one["instr"].strip().startswith("TOC")
                             and one["state"] == "result" for one in stack)
            if not inside_toc:
                continue
            page = any("PAGEREF" in one["instr"] for one in stack)
            if page:
                for one in stack:
                    if "PAGEREF" in one["instr"]:
                        for word in one["instr"].split():
                            if word.startswith(TOC_PREFIX):
                                anchor = word
            if tag == W + "t":
                tokens.append(("t", node.text or "", page))
            elif tag == W + "tab":
                tokens.append(("tab", "", page))
        if not tokens and not anchor:
            continue
        # 조각으로 가른다 — `w:tab` 이 가름자다
        pieces = [[]]
        for kind, value, page in tokens:
            if kind == "tab":
                pieces.append([])
            else:
                pieces[-1].append((value, page))
        texts = ["".join(value for value, _ in one) for one in pieces]
        is_page = [any(page for _, page in one) for one in pieces]
        page_text = "".join(text for text, flag in zip(texts, is_page)
                            if flag)
        # **빈 조각은 앞뒤 어디서든 버린다.** `TOC` 줄은 들여쓰기 탭으로
        # 시작하므로 앞에도 빈 조각이 생긴다 — 앞의 빈 조각을 남기면 그것이
        # 번호 자리를 차지해 "번호가 없다" 로 읽힌다 (`q65_cache.py` 의
        # 규칙 5 는 뒤쪽만 버린다)
        rest = [text for text, flag in zip(texts, is_page)
                if not flag and text.strip()]
        if not rest:
            continue
        if len(rest) >= 2:
            number, title = rest[0].strip(), "".join(rest[1:]).strip()
        else:
            number, title = "", rest[0].strip()
        out.append((anchor, number, title, page_text.strip(), len(rest)))
    return out, fields


def product_labels(src: str, docx: str):
    """제품 하나로 `(책갈피 이름 → 라벨 글자)` 와 적재한 파일."""
    _purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse                            # noqa: PLC0415
        from word2md.dla import numbers, walk                # noqa: PLC0415
        where = numbers.__file__
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc) + walk.parts(doc)
        labels = numbers.label(doc, sites)
        by_path = {site.path: site for site in sites}
        out = {}
        for one in labels:
            site = by_path.get(one.path)
            if site is None:
                continue
            for mark in site.para.bookmarks:
                name = getattr(mark, "name", "")
                if name.startswith(TOC_PREFIX):
                    out.setdefault(name, (one.text, one.path))
        return out, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        _purge()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", required=True)
    ap.add_argument("--product", action="append", required=True,
                    help="이름=<03_src 경로>")
    args = ap.parse_args()

    names, srcs = [], {}
    for one in args.product:
        name, src = one.split("=", 1)
        names.append(name)
        srcs[name] = src

    rows, fields = entries(args.docx)
    got, loaded = {}, {}
    for name in names:
        got[name], loaded[name] = product_labels(srcs[name], args.docx)

    print("# Q-75 · `TOC` 결과 캐시 (런 꼴) — `%s`"
          % os.path.basename(args.docx))
    print()
    print("| 제품 | 적재한 파일 |")
    print("|---|---|")
    for name in names:
        print("| `%s` | `%s` |" % (name, loaded[name]))
    print()

    anchored = [one for one in rows if one[0]]
    numbered = [one for one in anchored if one[1]]
    matched = [one for one in numbered if one[0] in got[names[0]]]
    print("| 칸 | 수 |")
    print("|---|---:|")
    print("| `TOC` 필드 | %d |" % fields)
    print("| 결과 구역의 항목 | %d |" % len(rows))
    print("| 앵커가 있는 항목 | %d |" % len(anchored))
    print("| **번호가 있는 항목** | %d |" % len(numbered))
    print("| 본문 라벨과 짝이 맞는 항목 | %d |" % len(matched))
    print("| 번호가 없는 항목 | %d |" % (len(anchored) - len(numbered)))
    print("| 앵커가 없는 항목 | %d |" % (len(rows) - len(anchored)))
    print()
    print("| # | 앵커 | 캐시 번호 | %s | 쪽 | 제목 |"
          % " | ".join("`%s`" % one for one in names))
    print("|---:|---|---|" + "---|" * len(names) + "---|---|")
    tally = {name: {"같다": 0, "다름": 0, "없음": 0} for name in names}
    for index, (anchor, number, title, page, _n) in enumerate(rows, 1):
        cells = []
        for name in names:
            mine = got[name].get(anchor)
            if mine is None:
                cells.append("(라벨 없음)")
                if number:
                    tally[name]["없음"] += 1
            else:
                cells.append("`%s`" % (mine[0] or "(빈 글자)"))
                if number:
                    key = "같다" if mine[0].strip() == number else "다름"
                    tally[name][key] += 1
        print("| %d | `%s` | `%s` | %s | `%s` | %s |"
              % (index, anchor or "(없다)", number or "(없다)",
                 " | ".join(cells), page, title[:60].replace("|", "\\|")))
    print()
    print("| 제품 | 같다 | 다름 | 라벨 없음 | 분모(번호 있는 항목) |")
    print("|---|---:|---:|---:|---:|")
    for name in names:
        one = tally[name]
        print("| `%s` | **%d** | **%d** | %d | %d |"
              % (name, one["같다"], one["다름"], one["없음"], len(numbered)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
