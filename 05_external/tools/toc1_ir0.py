# -*- coding: utf-8 -*-
"""F8-1 전수 대조 — **XML 직접 계산 ↔ IR₀ 계산**. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/toc1_ir0.py <경로...>

F8-1 이 IR₀ 에 필드 구간과 책갈피를 담았다. 그것이 **TOC-1 이 XML 에서
직접 읽은 것과 같은가**를 315문서에서 센다. 기댓값을 상수로 적지 않고
**두 경로를 같은 실행에서 돌려 견준다** — 상수로 적으면 둘이 함께
틀렸을 때 통과한다 (§6.5).

## 두 경로

    XML 직접   `toc1.Scan` (이미 등록된 도구를 그대로 부른다)
    IR₀        `parse.parse` → `Paragraph.fields` · `Paragraph.bookmarks` ·
               `ir0.Hyperlink.anchor` · `StyleRef.key`

## 대조 항목

    ① 필드 수 · 책갈피 수          (`roundtrip` 이 우리 11문서에서만 보는 것을
                                   외부 315문서로 넓힌다)
    ② 목차 필드 수 · 스위치 조합
    ③ 목차 구역 문단 수
    ④ 연결 결과 (성공 · 연결 수단 없음 · S1 · anchor ≠ PAGEREF)

## 스타일 이름

IR₀ 쪽은 `StyleRef.key` 이고 **제품의 해석**(`basedOn` 사슬)을 따른다.
TOC-1 의 XML 지도는 `w:name` 이 없는 스타일에서 **제품보다 짧게** 읽었고
115문단이 어긋났다. `toc N` 판정이 달라지는지 따로 센다.
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, parse                                  # noqa: E402
from word2md.dla import walk                                    # noqa: E402
import toc1 as T                                                # noqa: E402

TOC_STYLE = re.compile(r"^toc(\d+)$")


def ir_fields(sites):
    """IR₀ 쪽 — `(필드 수, 책갈피 수, 목차 필드 집합, 항목 정보)`."""
    opens = books = 0
    tocs = {}
    items = []
    for index, site in enumerate(sites):
        para = site.para
        opens += sum(1 for one in para.fields if one.opens)
        books += len(para.bookmarks)
        here = [one for one in para.fields if one.kind == "TOC"
                and one.part == "result"]
        for one in para.fields:
            if one.kind == "TOC" and one.opens:
                tocs[one.ident] = one.code
        if not here:
            continue
        # **정의가 둘이다.** TOC-1 은 결과 구역에서 **글자를 낸** 문단만
        # 항목으로 셌다 (`token()` 이 글자를 볼 때 문단을 담았다). IR₀ 는
        # 필드가 **걸친** 문단을 모두 담는다 — 글자가 없는 문단(끝 표시만
        # 든 문단)이 더 들어온다. 둘을 따로 센다
        page = [one for one in para.fields
                if one.kind == "PAGEREF" and one.part == "result"]
        anchors = [one.anchor for one in para.inlines
                   if isinstance(one, ir0.Hyperlink) and one.anchor]
        found = TOC_STYLE.match(para.style.key or "")
        items.append({
            "text": bool(para.text[here[0].start:here[0].end].strip()),
            "index": index, "field": here[0].ident, "code": here[0].code,
            "l_toc": int(found.group(1)) if found else "미상",
            "anchor": anchors[0] if anchors else "",
            "pageref": (page[0].code.split()[1]
                        if page and len(page[0].code.split()) > 1 else ""),
            "p_toc": para.text[page[0].start:page[0].end].strip()
            if page else "",
        })
    return opens, books, tocs, items


def xml_side(src):
    scan = T.Scan(T.read(src, "word/document.xml"),
                  T.style_keys(T.read(src, "word/styles.xml")))
    opens = sum(1 for f in scan.fields if f.get("end") is not None
                or f.get("simple"))
    return scan, opens, len(scan.books)


def link_of(item, books):
    name = item["anchor"] or item["pageref"]
    if not name:
        return "연결 수단 없음"
    if name not in books:
        return "S1"
    if item["anchor"] and item["pageref"] and item["anchor"] != item["pageref"]:
        return "anchor ≠ PAGEREF"
    return "연결 성공"


def main(argv) -> int:
    rows, bad, skip, gaps = [], [], [], []
    xml_link = collections.Counter()
    ir_link = collections.Counter()
    tally = collections.Counter()
    style_gap = []
    for src in argv:
        name = os.path.basename(src)
        try:
            scan, x_fields, _x_books = xml_side(src)
            doc = parse.parse(src)
        except BaseException as exc:                           # noqa: BLE001
            skip.append((name, type(exc).__name__))
            continue
        sites = [s for s in walk.paragraphs(doc)
                 if s.para.origin != "textbox"]
        if len(sites) != len(scan.paras):
            skip.append((name, "정렬 실패 (XML %d · IR₀ %d)"
                         % (len(scan.paras), len(sites))))
            continue
        i_fields, i_books, i_tocs, i_items = ir_fields(sites)
        i_names = len({mark.name for site in sites
                       for mark in site.para.bookmarks
                       if mark.kind == "start" and mark.name}
                      | {mark.name for mark in doc.bookmarks
                         if mark.kind == "start" and mark.name})
        x_tocs = scan.tocs()
        x_items = []
        for number, field in enumerate(x_tocs):
            for idx in sorted(field["paras_result"]):
                para = scan.paras[idx]
                refs = para["pagerefs"]
                found = TOC_STYLE.match(para["style"] or "")
                x_items.append({
                    "index": idx, "field": number,
                    "l_toc": int(found.group(1)) if found else "미상",
                    "anchor": para["anchors"][0] if para["anchors"] else "",
                    "pageref": refs[0]["name"] if refs else "",
                    "p_toc": refs[0]["result"].strip() if refs else "",
                })
        tally["XML 필드"] += len([f for f in scan.fields])
        tally["IR₀ 필드"] += i_fields
        tally["XML 책갈피 이름"] += len(scan.books)
        tally["IR₀ 책갈피 이름"] += i_names
        tally["IR₀ 책갈피 표시"] += i_books
        tally["XML 목차 필드"] += len(x_tocs)
        tally["IR₀ 목차 필드"] += len(i_tocs)
        tally["XML 구역 문단"] += len(x_items)
        tally["IR₀ 구역 문단"] += len(i_items)
        tally["IR₀ 구역 문단 (글자 있는 것)"] += sum(1 for one in i_items
                                                     if one["text"])
        if x_tocs or i_tocs:
            rows.append((name, len(x_tocs), len(i_tocs), len(x_items),
                         len(i_items)))
        if len(scan.fields) != i_fields:
            bad.append("%s — 필드 수 XML %d · IR₀ %d"
                       % (name, len(scan.fields), i_fields))
        if len(x_tocs) != len(i_tocs):
            bad.append("%s — 목차 필드 수 XML %d · IR₀ %d"
                       % (name, len(x_tocs), len(i_tocs)))
        said = [one for one in i_items if one["text"]]
        if len(x_items) != len(said):
            bad.append("%s — 구역 문단 수(글자 있는 것) XML %d · IR₀ %d"
                       % (name, len(x_items), len(said)))
        if len(x_items) != len(i_items):
            gaps.append((name, len(x_items), len(i_items),
                         len(i_items) - len(x_items)))
        # 스위치 조합
        x_switch = sorted(T.letters(f["switch"]) for f in x_tocs)
        i_switch = sorted(T.letters(T.switches(code))
                          for code in i_tocs.values())
        if x_switch != i_switch:
            bad.append("%s — 스위치 조합 XML %s · IR₀ %s"
                       % (name, x_switch, i_switch))
        # 연결 결과
        names = set(scan.books)
        for item in x_items:
            xml_link[link_of(item, names)] += 1
        ir_books = {}
        for index, site in enumerate(sites):
            for mark in site.para.bookmarks:
                if mark.kind == "start" and mark.name:
                    ir_books.setdefault(mark.name, index)
        for item in i_items:
            ir_link[link_of(item, ir_books)] += 1
        # 수준·쪽이 같은가 (항목 단위). **글자 있는 것끼리** 견준다
        for left, right in zip(x_items, said):
            if left["l_toc"] != right["l_toc"]:
                style_gap.append((name, left["index"], left["l_toc"],
                                  right["l_toc"]))
            if left["p_toc"] != right["p_toc"]:
                bad.append("%s p%d — P_toc XML %r · IR₀ %r"
                           % (name, left["index"], left["p_toc"],
                              right["p_toc"]))
            if (left["anchor"], left["pageref"]) != (right["anchor"],
                                                     right["pageref"]):
                bad.append("%s p%d — 연결 이름 XML %r · IR₀ %r"
                           % (name, left["index"],
                              (left["anchor"], left["pageref"]),
                              (right["anchor"], right["pageref"])))
    print("## 합계 — 두 경로")
    print("   %-24s %10s %10s" % ("항목", "XML", "IR₀"))
    for key in ("필드", "목차 필드", "구역 문단"):
        print("   %-28s %10d %10d"
              % (key, tally["XML " + key], tally["IR₀ " + key]))
    print("   %-28s %10s %10d"
          % ("구역 문단 (글자 있는 것)", "—",
             tally["IR₀ 구역 문단 (글자 있는 것)"]))
    print("   %-28s %10d %10d"
          % ("책갈피 이름", tally["XML 책갈피 이름"],
             tally["IR₀ 책갈피 이름"]))
    print("   %-28s %10s %10d"
          % ("책갈피 표시 (start+end)", "—", tally["IR₀ 책갈피 표시"]))
    print()
    print("## 구역 문단의 **정의 차이** — IR₀ 가 더 세는 자리")
    print("   TOC-1 은 결과 구역에서 **글자를 낸** 문단만 셌고, IR₀ 는 필드가")
    print("   **걸친** 문단을 모두 담는다. 차이는 글자 없는 문단이다")
    print("   %-40s %8s %8s %6s" % ("문서", "XML", "IR₀", "차이"))
    for one in gaps:
        print("   %-40s %8d %8d %6d" % (one[0][:40], one[1], one[2], one[3]))
    print("   차이 합 **%d문단**" % sum(one[3] for one in gaps))
    print()
    print("## 연결 결과")
    print("   %-22s %10s %10s" % ("갈래", "XML", "IR₀"))
    for key in sorted(set(xml_link) | set(ir_link)):
        print("   %-22s %10d %10d" % (key, xml_link[key], ir_link[key]))
    print()
    print("## 목차가 있는 문서")
    print("   %-40s %6s %6s %8s %8s"
          % ("문서", "XML", "IR₀", "XML 문단", "IR₀ 문단"))
    for one in rows:
        print("   %-40s %6d %6d %8d %8d"
              % (one[0][:40], one[1], one[2], one[3], one[4]))
    print()
    print("## `toc N` 판정이 갈린 항목 — %d개 (제품의 `basedOn` 해석 때문)"
          % len(style_gap))
    for one in style_gap[:10]:
        print("   %-30s p%-5d XML %-6s IR₀ %s"
              % (one[0][:30], one[1], one[2], one[3]))
    print()
    print("## 셈에서 뺀 문서 — %d개" % len(skip))
    for name, why in skip[:8]:
        print("   %-40s %s" % (name[:40], why))
    print()
    if bad:
        print("## 어긋남 — **%d건**" % len(bad))
        for line in bad[:20]:
            print("   %s" % line)
        return 1
    print("## 어긋남 **0건**")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
