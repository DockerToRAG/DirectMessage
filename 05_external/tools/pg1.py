# -*- coding: utf-8 -*-
"""PG-1 — 쪽 경계의 **원천**과 묶음. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/pg1.py <경로...>

## 원천을 **제품 라벨에서 읽는다**

`P₀` 의 `Boundary.evidence` 가 원천을 글자로 적는다 — XML 자리에 대응시킬
필요가 없었다.

    sectPr@<n> <kind>   S   쪽을 넘기는 구역 나눔 (본문 끝은 제품이 이미
                            빼고 있다 — D-35)
    pageBreakBefore     K   문단 선언
    br type="page"      B   수동 나눔
    page_marks[<off>]   L   본문 흐름의 LRPB (캐시)

**원천은 `P₀`(사실·캐시)에서 읽고 출력 경계는 `P₁` 이 매긴 쪽에서 읽는다.**
그래서 `P₁` 이 **추론으로 더한** 경계는 어느 묶음에도 대응하지 않고 `O` 가
된다 — 그것이 이 측정이 찾는 것이다.

매긴 쪽은 출력의 쪽 표지에서 읽는다. 표지는 두 꼴이다 — `[Page_n]` 은 n,
걸친 블록의 범위 표지 `[Page_a-b]`(D-108)는 a 부터 b 까지 모두다.

## 묶음 — 사이에 내용이 없는 경계들

내용은 글자·그림·차트·수식·표다. **빈 문단은 내용이 아니다.**

    같은 블록의 이어지는 경계     `page_marks` 는 offset 을 알므로 그 뒤
                                 글자가 비었는지 본다. `br` 은 **제품이
                                 꼬리가 아님을 보장한다** (꼬리 `br` 은
                                 `head[i+1]` 로 옮겨진다) — 그래서 뒤에
                                 내용이 있다고 본다
    다른 블록                     앞 경계 뒤로 그 블록에 내용이 없고 사이
                                 블록이 전부 비었으면 묶는다
    표·sdt 블록 안의 경계          **보수적으로** 내용이 있다고 본다 —
                                 블록 안 offset 을 블록 전체 글자로 환산하는
                                 규칙을 복제하지 않는다. 그 사실을 적는다
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                                  # noqa: E402
from word2md.__main__ import convert                            # noqa: E402
from word2md.dla import pipeline, walk                          # noqa: E402

# 쪽 표지 두 꼴 — `[Page_n]` 과 걸친 블록의 범위 표지 `[Page_a-b]`(D-108)
PAGE = re.compile(r"^\[Page_(\d+)(?:-(\d+))?\]$", re.M)
BLOCK = re.compile(r"^body\[(\d+)\]$")
OFFS = re.compile(r"page_marks\[(\d+)\]")
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def letters(evidence):
    """원천 기호. 하나의 경계가 여러 원천을 접었을 수 있다."""
    out = []
    for part in evidence.split(" + "):
        if part.startswith("sectPr"):
            out.append("S")
        elif part.startswith("pageBreakBefore"):
            out.append("K")
        elif part.startswith("br"):
            out.append("B")
        elif part.startswith("page_marks"):
            out.append("L")
        else:
            out.append("?")
    return tuple(sorted(set(out)))


def has_content(block):
    """출력되는 내용을 담았는가. **빈 문단은 아니다.**"""
    if isinstance(block, ir0.Paragraph):
        if block.text.strip():
            return True
        return any(isinstance(one, (ir0.Drawing, ir0.Chart, ir0.Math))
                   for one in block.inlines)
    if isinstance(block, ir0.Table):
        return any(has_content(one) for row in block.rows
                   for cell in row.cells for one in cell.blocks)
    if isinstance(block, ir0.Sdt):
        return any(has_content(one) for one in block.blocks)
    return False


def tail_empty(bound, blocks):
    """그 경계 **뒤로** 그 블록에 내용이 남아 있지 않은가."""
    found = BLOCK.match(bound.block)
    if found is None:
        return False
    block = blocks[int(found.group(1))]
    if bound.inside == 0:
        return not has_content(block)
    offs = [int(x) for x in OFFS.findall(bound.evidence)]
    if offs and isinstance(block, ir0.Paragraph):
        return not block.text[max(offs):].strip()
    return False                       # `br` · 표·sdt — 보수적으로 본다


def index_of(bound):
    found = BLOCK.match(bound.block)
    return int(found.group(1)) if found else -1


def group(bounds, blocks):
    """묶음 열. 각 묶음은 경계 목록이다."""
    out = []
    for bound in bounds:
        if out:
            last = out[-1][-1]
            here, there = index_of(last), index_of(bound)
            gap = all(not has_content(blocks[i])
                      for i in range(here + 1, there))
            same = here == there
            if tail_empty(last, blocks) and (same or gap):
                out[-1].append(bound)
                continue
        out.append([bound])
    return out


def style_breaks(src):
    """스타일 사슬에서 온 `pageBreakBefore` — **제품은 읽지 않는다**.

    `pages._signals` 는 `block.props["pPr/pageBreakBefore"]`(문단 직접
    선언)만 본다. 스타일에서 온 것은 XML 에서 따로 읽는다.
    """
    import xml.etree.ElementTree as ET
    import zipfile
    try:
        with zipfile.ZipFile(src) as zf:
            if "word/styles.xml" not in zf.namelist():
                return 0, 0
            sty = ET.fromstring(zf.read("word/styles.xml"))
            doc = ET.fromstring(zf.read("word/document.xml"))
    except BaseException:                                       # noqa: BLE001
        return 0, 0
    raw = {}
    for node in sty.findall(W + "style"):
        ident = node.get(W + "styleId", "")
        based = node.find(W + "basedOn")
        has = node.find(W + "pPr/" + W + "pageBreakBefore")
        raw[ident] = (has is not None
                      and has.get(W + "val") not in ("0", "false"),
                      based.get(W + "val", "") if based is not None else "")

    def chain(ident, depth=0):
        if ident not in raw or depth > 20:
            return False
        here, based = raw[ident]
        return here or chain(based, depth + 1)

    direct = from_style = 0
    for para in doc.iter(W + "p"):
        pr = para.find(W + "pPr")
        if pr is None:
            continue
        own = pr.find(W + "pageBreakBefore")
        if own is not None and own.get(W + "val") not in ("0", "false"):
            direct += 1
            continue
        style = pr.find(W + "pStyle")
        if style is not None and chain(style.get(W + "val", "")):
            from_style += 1
    return direct, from_style


def one(src):
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    text, _blobs = convert(src)
    seen = sorted({page for first, last in PAGE.findall(text)
                   for page in range(int(first), int(last or first) + 1)})
    groups = group(labels.bounds0, doc.body)
    page_of = collections.defaultdict(list)
    for index, items in enumerate(groups):
        for bound in items:
            page_of[bound.page].append(index)
    out = {"src": os.path.basename(src), "mine": src.startswith("00_test"),
           "groups": groups, "pages": seen,
           "p_lrpb": sum(len(s.para.page_marks)
                         for s in walk.paragraphs(doc)
                         if s.para.origin != "textbox") + 1,
           "p_ours": max(seen) if seen else 1,
           "e1": len(groups) + 1,
           "page_of": page_of}
    got = labels.verdict
    out["provenance"] = got.provenance if got is not None else "(없음)"
    prop = doc.props.get("app/Pages")
    value = dict(prop.attrs).get("value") if prop is not None else None
    out["p_app"] = int(value) if value and value.isdigit() else None
    out["app"] = "없음"
    prop = doc.props.get("app/Application")
    if prop is not None:
        out["app"] = dict(prop.attrs).get("value") or "없음"
    # 표 칸 안의 B·S 위치
    out["in_cell"] = sum(
        1 for s in walk.paragraphs(doc) if s.in_table
        and any(isinstance(i, ir0.Break) and i.kind == "page"
                for i in s.para.inlines))
    out["direct_k"], out["style_k"] = style_breaks(src)
    # §6 — 목차 항목의 `d` 가 바뀌는 자리. 목차·책갈피를 **IR₀ 에서** 읽는다
    # (F8-1 · D-65 가 담았다 — TOC-1 처럼 XML 을 따로 읽지 않는다)
    pages = {label.path: label.page for label in labels.pages1}
    books = {}
    for site in walk.paragraphs(doc):
        for mark in site.para.bookmarks:
            if mark.kind == "start" and mark.name:
                books.setdefault(mark.name, site.path)
    items = []
    for site in walk.paragraphs(doc):
        here = [m for m in site.para.fields
                if m.kind == "TOC" and m.part == "result"]
        if not here:
            continue
        page = [m for m in site.para.fields
                if m.kind == "PAGEREF" and m.part == "result"]
        if not page:
            continue
        name = (page[0].code.split()[1]
                if len(page[0].code.split()) > 1 else "")
        said = site.para.text[page[0].start:page[0].end].strip()
        where = books.get(name)
        if where is None or not said.isdigit():
            continue
        mine = pages.get(where)
        if mine is None:
            continue
        found = BLOCK.match(where)
        items.append((int(found.group(1)) if found else -1,
                      int(said) - mine))
    out["items"] = sorted(items)
    return out


def main(argv) -> int:
    rows, skip = [], []
    for src in argv:
        try:
            rows.append(one(src))
        except BaseException as exc:                           # noqa: BLE001
            skip.append((os.path.basename(src), type(exc).__name__))
    kinds = collections.Counter()
    kind_docs = collections.defaultdict(set)
    sources = collections.Counter()
    double = collections.Counter()
    double_docs = collections.defaultdict(set)
    orphan = []
    match = collections.Counter()
    decomp = []
    for row in rows:
        for items in row["groups"]:
            key = "+".join(sorted({x for b in items
                                   for x in letters(b.evidence)}))
            kinds[key] += 1
            kind_docs[key].add(row["src"])
            for bound in items:
                for one_letter in letters(bound.evidence):
                    sources[one_letter] += 1
        # 출력 경계의 대응
        hit = collections.Counter()
        here_orphan = 0
        for page in row["pages"]:
            if page < 2:
                continue
            where = row["page_of"].get(page)
            if not where:
                here_orphan += 1
                if len(orphan) < 60:
                    orphan.append((row["src"], page))
                continue
            hit[where[0]] += 1
        for index, items in enumerate(row["groups"]):
            key = "+".join(sorted({x for b in items
                                   for x in letters(b.evidence)}))
            count = hit.get(index, 0)
            match["묶음 하나에 출력 경계 %s"
                  % ("2개 이상" if count >= 2 else str(count))] += 1
            if count >= 2:
                double[key] += count - 1
                double_docs[key].add(row["src"])
        row["orphan"] = here_orphan
        # §3 분해
        if row["p_ours"] != row["p_lrpb"]:
            extra = sum(max(0, hit.get(i, 0) - 1)
                        for i in range(len(row["groups"])))
            no_l = sum(1 for i, items in enumerate(row["groups"])
                       if hit.get(i, 0) == 1
                       and "L" not in {x for b in items
                                       for x in letters(b.evidence)})
            decomp.append((row["src"], row["p_lrpb"], row["p_ours"],
                           row["p_ours"] - row["p_lrpb"], extra, no_l,
                           here_orphan,
                           row["p_ours"] - row["p_lrpb"]
                           - extra - no_l - here_orphan))
    print("## 1. 원천과 묶음")
    print("   경계의 원천 — %s"
          % " · ".join("%s %d" % (k, sources[k]) for k in sorted(sources)))
    print("   %-10s %8s %8s" % ("묶음 유형", "묶음", "문서"))
    for key in sorted(kinds, key=lambda k: -kinds[k]):
        print("   %-10s %8d %8d" % (key, kinds[key], len(kind_docs[key])))
    print("   묶음 합 **%d** · 표 칸 안의 수동 나눔을 담은 문단 **%d**"
          % (sum(kinds.values()), sum(r["in_cell"] for r in rows)))
    print()
    print("## 2. 출력 경계의 대응")
    for key in sorted(match):
        print("   %-28s %8d" % (key, match[key]))
    print("   이중 계산 — 묶음 유형별 (곳 수 · 문서)")
    for key in sorted(double, key=lambda k: -double[k]):
        print("   %-10s %8d %8d" % (key, double[key], len(double_docs[key])))
    print("   O (어느 묶음에도 대응하지 않는다) — **%d곳**"
          % sum(r["orphan"] for r in rows))
    print()
    print("## 3. `P_ours ≠ P_lrpb` 의 분해 (%d문서)" % len(decomp))
    print("   %-28s %6s %6s %6s %8s %8s %4s %6s"
          % ("문서", "lrpb", "ours", "차이", "이중계산", "L없는묶음", "O",
             "남는차이"))
    for one_row in sorted(decomp, key=lambda r: -abs(r[3]))[:28]:
        print("   %-28s %6d %6d %6d %8d %8d %4d %6d" % one_row)
    print("   남는 차이가 0 이 아닌 문서 **%d개**"
          % sum(1 for r in decomp if r[7]))
    print()
    print("## 4. `E1` 과 `P_app` · `P_lrpb` 의 일치")
    tally = collections.Counter()
    for row in rows:
        key = ("E1=lrpb" if row["e1"] == row["p_lrpb"] else "E1≠lrpb",
               "E1=app" if row["p_app"] is not None
               and row["e1"] == row["p_app"] else
               ("app 없음" if row["p_app"] is None else "E1≠app"),
               "E1=ours" if row["e1"] == row["p_ours"] else "E1≠ours")
        tally[key] += 1
    print("   %-12s %-12s %-12s %8s" % ("", "", "", "문서"))
    for key in sorted(tally, key=lambda k: -tally[k]):
        print("   %-12s %-12s %-12s %8d"
              % (key[0], key[1], key[2], tally[key]))
    print()
    print("## 5. `O` 전부 (문서별 수 · 예시)")
    spread = collections.Counter(r["src"] for r in rows if r["orphan"])
    for name, _n in spread.most_common():
        row = next(r for r in rows if r["src"] == name)
        print("   %-44s O %3d · lrpb %3d · ours %3d · 신뢰도 %s"
              % (name[:44], row["orphan"], row["p_lrpb"], row["p_ours"],
                 row["provenance"]))
    print("   예시 (문서 · 쪽) — %s"
          % " · ".join("%s p%d" % (a[:14], b) for a, b in orphan[:10]))
    print()
    print("## 6. 목차 항목의 `d` 가 바뀌는 자리와 그 사이의 묶음")
    print("   %-28s %5s %5s %-18s %s"
          % ("문서", "앞 d", "뒤 d", "사이 묶음 유형", "이중 계산"))
    pairs = 0
    for row in rows:
        got = row.get("items") or []
        hit = collections.Counter()
        for page in row["pages"]:
            where = row["page_of"].get(page)
            if where:
                hit[where[0]] += 1
        for (a, da), (b, db) in zip(got, got[1:]):
            if da == db:
                continue
            pairs += 1
            kinds_here, twice = [], 0
            for index, items in enumerate(row["groups"]):
                spot = [index_of(one) for one in items]
                if not spot or not any(a < s <= b for s in spot):
                    continue
                kinds_here.append("+".join(sorted(
                    {x for one in items for x in letters(one.evidence)})))
                twice += 1 if hit.get(index, 0) >= 2 else 0
            if pairs <= 24:
                print("   %-28s %5d %5d %-18s %s"
                      % (row["src"][:28], da, db,
                         ",".join(kinds_here[:4]) or "(없음)",
                         "**있다 %d**" % twice if twice else "없다"))
    print("   `d` 가 바뀌는 이웃 쌍 **%d곳**" % pairs)
    print()
    print("## 7. `K` 의 출처 (기록만)")
    print("   문단 직접 선언 **%d** · 스타일 사슬에서 온 것 **%d** "
          "(제품은 스타일 쪽을 **읽지 않는다**)"
          % (sum(r["direct_k"] for r in rows),
             sum(r["style_k"] for r in rows)))
    print()
    print("## 셈에서 뺀 문서 — %d개" % len(skip))
    for name, why in skip[:6]:
        print("   %-44s %s" % (name[:44], why))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
