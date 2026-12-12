# -*- coding: utf-8 -*-
"""N-1 · 자동 번호의 코퍼스 실태 — 전수.

제품은 `numPr` 을 **문단 직접 지정만** 읽고(`parse.py:495`), `w:lvl` 의
`lvlRestart`·`isLgl`·`suff`·`pStyle` 과 `numStyleLink`·`styleLink` 를
아예 읽지 않는다 (N-0). 그래서 그 선언들이 **실제로 쓰이는지**는 IR₀ 로
알 수 없다 — `zipfile` 로 `word/numbering.xml` 과 `word/styles.xml` 을
직접 읽는다.

판정 분포(선언 제목 / 추론 제목 / 목록 / 본문)는 제품을 돌려 받는다.

    python3 05_external/tools/n1_census.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                   # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import h1_decl as H1                                        # noqa: E402

W = parse.W
_PLACE = re.compile(r"%(\d)")
_HEADING_N = re.compile(r"^heading\s*(\d+)$")


def _read(path, name):
    try:
        with zipfile.ZipFile(path) as box:
            return box.read(name)
    except (KeyError, OSError, zipfile.BadZipFile):
        return None


def _root(path, name):
    data = _read(path, name)
    if not data:
        return None
    try:
        return ET.fromstring(data)
    except ET.ParseError:
        return None


def shape_of(text):
    """`lvlText` 의 꼴. 자리표시를 `%` 로 눌러 쓴다.

    `%1.%2.` → `%.%.` · `(%1)` → `(%)` · `●` → `●`. **낱말 목록이 아니라
    자리표시의 개수와 둘레 글자로만** 가른다.
    """
    return _PLACE.sub("%", text or "")


def styles_of(path):
    """스타일 id → `(numId, ilvl, outlineLvl, 이름, basedOn)`."""
    out = {}
    root = _root(path, "word/styles.xml")
    if root is None:
        return out
    for node in root.findall(W + "style"):
        ident = node.get(W + "styleId") or ""
        num = node.find(W + "pPr/" + W + "numPr")
        num_id = ilvl = None
        if num is not None:
            one = num.find(W + "numId")
            two = num.find(W + "ilvl")
            num_id = one.get(W + "val") if one is not None else None
            ilvl = two.get(W + "val") if two is not None else None
        outline = node.find(W + "pPr/" + W + "outlineLvl")
        name = node.find(W + "name")
        based = node.find(W + "basedOn")
        out[ident] = (num_id, ilvl,
                      outline.get(W + "val") if outline is not None else None,
                      (name.get(W + "val", "") if name is not None else ""),
                      (based.get(W + "val", "") if based is not None else ""))
    return out


def heading_style(ident, styles):
    """그 스타일이 제목인가 — `outlineLvl` 또는 `heading N` 이름."""
    seen = set()
    for _ in range(8):
        if not ident or ident in seen or ident not in styles:
            return False
        seen.add(ident)
        num_id, ilvl, outline, name, based = styles[ident]
        if outline is not None:
            return True
        if _HEADING_N.match((name or "").lower().replace(" ", "")) \
                or _HEADING_N.match((name or "").lower()):
            return True
        ident = based
    return False


def style_num(ident, styles):
    """스타일 사슬에서 오는 `numPr`. 없으면 `None`."""
    seen = set()
    for _ in range(8):
        if not ident or ident in seen or ident not in styles:
            return None
        seen.add(ident)
        num_id, ilvl, _, _, based = styles[ident]
        if num_id is not None:
            return (num_id, ilvl)
        ident = based
    return None


def numbering_of(path, styles):
    """`numbering.xml` 의 수준 단위 집계."""
    out = collections.Counter()
    shapes = collections.Counter()
    fmts = collections.Counter()
    pstyle_head = 0
    abstract_of = {}
    root = _root(path, "word/numbering.xml")
    if root is None:
        return out, shapes, fmts, pstyle_head, abstract_of
    for node in root.findall(W + "abstractNum"):
        if node.find(W + "numStyleLink") is not None:
            out["numStyleLink"] += 1
        if node.find(W + "styleLink") is not None:
            out["styleLink"] += 1
        for lvl in node.findall(W + "lvl"):
            out["수준"] += 1
            fmt = lvl.find(W + "numFmt")
            fmts[fmt.get(W + "val", "") if fmt is not None else "(없음)"] += 1
            text = lvl.find(W + "lvlText")
            raw = text.get(W + "val", "") if text is not None else ""
            holes = len(_PLACE.findall(raw))
            shapes[shape_of(raw)] += 1
            out["다단 꼴" if holes >= 2 else
                ("자기 수준만" if holes == 1 else "자리표시 없음")] += 1
            for name in ("isLgl", "lvlRestart", "suff"):
                if lvl.find(W + name) is not None:
                    out[name] += 1
            ps = lvl.find(W + "pStyle")
            if ps is not None:
                out["pStyle"] += 1
                if heading_style(ps.get(W + "val", ""), styles):
                    pstyle_head += 1
    for node in root.findall(W + "num"):
        ident = node.get(W + "numId", "")
        one = node.find(W + "abstractNumId")
        abstract_of[ident] = one.get(W + "val", "") if one is not None else ""
        for item in node.findall(W + "lvlOverride"):
            if item.find(W + "startOverride") is not None:
                out["startOverride"] += 1
            if item.find(W + "lvl") is not None:
                out["lvlOverride(전체)"] += 1
    return out, shapes, fmts, pstyle_head, abstract_of


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    styles = styles_of(path)
    lvl, shapes, fmts, pstyle_head, abstract_of = numbering_of(path, styles)

    head = {h.path: h.source for h in labels.headings}
    kinds = {b.path: (b.kind, b.detail) for b in labels.blocks}
    where = collections.Counter()
    judge = collections.Counter()
    direct = chain = 0
    for site in _walk.paragraphs(doc):
        num = site.para.numbering
        from_style = style_num(getattr(site.para.style, "ident", ""), styles)
        box = getattr(site.para, "origin", "") == "textbox"
        spot = "글상자" if box else ("표 칸" if site.in_table else "본문")
        if num is not None:
            direct += 1
            where["직접 " + spot] += 1
        elif from_style is not None:
            chain += 1
            where["스타일 " + spot] += 1
        else:
            continue
        if site.path in head:
            judge["선언 제목" if head[site.path] == "declared"
                  else "추론 제목"] += 1
        elif kinds.get(site.path, ("", ""))[0] == "list_item":
            judge["목록"] += 1
        else:
            judge["본문"] += 1

    shared = collections.Counter()
    for ident, abstract in abstract_of.items():
        shared[abstract] += 1
    many = sum(1 for v in shared.values() if v >= 2)

    # 스타일의 numPr 로 번호와 연결된 **제목 스타일**
    head_num = sum(1 for ident in styles
                   if style_num(ident, styles) is not None
                   and heading_style(ident, styles))
    return dict(path=path, group=H1.group_of(path), lvl=lvl, shapes=shapes,
                fmts=fmts, pstyle_head=pstyle_head, where=where,
                judge=judge, direct=direct, chain=chain, many=many,
                head_num=head_num, nums=len(abstract_of))


def report(rows, broke):
    order = ("골든", "우리", "외부", "증인")
    print("# N-1 · 자동 번호의 코퍼스 실태")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(rows), len(broke)))
    print()
    print("`numbering.xml` 과 `styles.xml` 은 **`zipfile` 로 직접 읽는다** —")
    print("제품이 읽지 않는 선언(`lvlRestart`·`isLgl`·`suff`·`pStyle`·")
    print("`numStyleLink`·`styleLink`)과 **스타일 사슬의 `numPr`** 은 IR₀ 에")
    print("없기 때문이다 (N-0).")
    print()

    print("## 1. `numPr` 이 있는 문단 — 출처와 위치")
    print()
    print("%-6s %8s %10s %10s" % ("집단", "문서", "직접 지정", "스타일 사슬"))
    for name in order:
        part = [g for g in rows if g["group"] == name]
        if not part:
            continue
        docs = sum(1 for g in part if g["direct"] or g["chain"])
        print("%-6s %8s %10d %10d"
              % (name, "%d/%d" % (docs, len(part)),
                 sum(g["direct"] for g in part),
                 sum(g["chain"] for g in part)))
    print()
    where = collections.Counter()
    for got in rows:
        where.update(got["where"])
    print("%-16s %10s" % ("출처 · 위치", "문단"))
    for key in sorted(where):
        print("%-16s %10d" % (key, where[key]))
    print()

    print("## 2. 수준(`w:lvl`) 단위 — `numFmt`")
    print()
    fmts = collections.Counter()
    for got in rows:
        fmts.update(got["fmts"])
    print("%-26s %8s %8s" % ("numFmt", "수준", "문서"))
    for key, count in fmts.most_common():
        docs = sum(1 for g in rows if g["fmts"].get(key))
        print("%-26s %8d %8d" % (key, count, docs))
    print()

    print("## 3. 수준 단위 — `lvlText` 의 꼴")
    print()
    lvl = collections.Counter()
    for got in rows:
        lvl.update(got["lvl"])
    print("%-16s %10s %8s" % ("갈래", "수준", "문서"))
    for key in ("다단 꼴", "자기 수준만", "자리표시 없음"):
        docs = sum(1 for g in rows if g["lvl"].get(key))
        print("%-16s %10d %8d" % (key, lvl.get(key, 0), docs))
    print()
    shapes = collections.Counter()
    for got in rows:
        shapes.update(got["shapes"])
    print("자주 쓰인 꼴 20")
    print("%-18s %10s" % ("꼴", "수준"))
    for key, count in shapes.most_common(20):
        print("%-18s %10d" % (repr(key)[1:-1][:18] or "(빈 값)", count))
    print()

    print("## 4. 제품이 읽지 않는 선언이 **실제로 쓰이는가**")
    print()
    print("%-20s %10s %8s %s" % ("선언", "건수", "문서", "제품"))
    for key in ("isLgl", "lvlRestart", "suff", "pStyle",
                "startOverride", "lvlOverride(전체)",
                "numStyleLink", "styleLink"):
        docs = sum(1 for g in rows if g["lvl"].get(key))
        mark = "읽는다" if key in ("startOverride", "lvlOverride(전체)") \
            else "**안 읽는다**"
        print("%-20s %10d %8d %s" % (key, lvl.get(key, 0), docs, mark))
    print()
    print("`pStyle` 이 **제목 스타일**을 가리키는 수준 **%d개 · %d문서**"
          % (sum(g["pstyle_head"] for g in rows),
             sum(1 for g in rows if g["pstyle_head"])))
    print("스타일의 `numPr` 로 번호와 묶인 **제목 스타일** **%d개 · %d문서**"
          % (sum(g["head_num"] for g in rows),
             sum(1 for g in rows if g["head_num"])))
    print()

    print("## 5. 같은 `abstractNumId` 를 가리키는 `numId` 가 둘 이상")
    print()
    print("그런 `abstractNumId` **%d개** · 문서 **%d개** "
          "(`w:num` 전체 %d개)"
          % (sum(g["many"] for g in rows),
             sum(1 for g in rows if g["many"]),
             sum(g["nums"] for g in rows)))
    print()

    print("## 6. 번호가 붙은 문단의 **현행 판정**")
    print()
    print("%-6s %10s %10s %8s %8s" % ("집단", "선언 제목", "추론 제목",
                                      "목록", "본문"))
    for name in order:
        part = [g for g in rows if g["group"] == name]
        if not part:
            continue
        acc = collections.Counter()
        for got in part:
            acc.update(got["judge"])
        print("%-6s %10d %10d %8d %8d"
              % (name, acc["선언 제목"], acc["추론 제목"], acc["목록"],
                 acc["본문"]))
    print()
    for path, why in broke:
        print("실패 %s — %s" % (path, why))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="n1_census")
    ap.add_argument("paths", nargs="+")
    args = ap.parse_args(argv)
    rows, broke = [], []
    for path in args.paths:
        try:
            rows.append(measure(path))
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))
    report(rows, broke)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
