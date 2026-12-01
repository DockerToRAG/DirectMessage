# -*- coding: utf-8 -*-
"""하네스가 **볼 수 있는 것**과 코퍼스가 **가진 것**의 차이.

하네스 점수는 정답지 네 문서로만 매긴다. 그래서 그 넷에 **없는 요소**를
고치면 점수가 움직일 수 없다 — 고친 것이 옳든 그르든 마찬가지다.

요소마다 **골든 4문서에 몇 개 있는지**와 **코퍼스 전체에 몇 개 있는지**를
세어, 그 차이를 보인다. 결정 기록이 근거로 든 요소를 고른다.

    python3 05_external/tools/cover.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import os
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, materialize, parse                 # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import h1_decl as H1                                        # noqa: E402
import n1_census as N1                                      # noqa: E402

# 요소 → 그것을 근거로 든 결정·결함
WHY = {
    "목차 필드": "F-8 · D-67",
    "텍스트 상자": "F-27 · D-53 · F-32",
    "본문 w:sdt": "F-29 · D-56 · F-31 · D-57",
    "꺼낸 전폭 행": "F-30 · D-74",
    "표 안 선언 제목": "F-13 · D-72",
    "스타일 사슬 numPr": "N-0 · N-2",
    "다단 꼴 번호": "N-3 · S-3",
    "VML 그림": "F-4",
    "각주": "F-1 · D-62",
    "mc:AlternateContent": "D-53 · roundtrip 결함",
    "병합 셀": "F-23 · D-39",
    "미주": "F-5",
}


def features(path):
    out = collections.Counter()
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               _walk.tables(doc), pages=labels.pages1)
    styles = N1.styles_of(path)

    out["목차 필드"] = sum(1 for t in labels.tocs if t.field >= 0)
    out["각주"] = sum(1 for p in doc.parts if p.kind == "footnotes"
                    for b in p.blocks
                    if isinstance(b, ir0.Paragraph) and b.text.strip())
    out["미주"] = sum(1 for p in doc.parts if p.kind == "endnotes"
                    for b in p.blocks
                    if isinstance(b, ir0.Paragraph) and b.text.strip())
    for site in _walk.paragraphs(doc):
        if getattr(site.para, "origin", "") == "textbox":
            out["텍스트 상자"] += 1
        if site.in_table and site.path in {h.path for h in labels.headings
                                           if h.source == "declared"}:
            out["표 안 선언 제목"] += 1
        if site.para.numbering is None and N1.style_num(
                getattr(site.para.style, "ident", ""), styles):
            out["스타일 사슬 numPr"] += 1
    for block in doc.body:
        if isinstance(block, ir0.Sdt):
            out["본문 w:sdt"] += 1
    for node in result.nodes:
        for key, value in node.attrs:
            if key == "r1_cut" and value:
                out["꺼낸 전폭 행"] += len(value.split(","))
    for site in _walk.tables(doc):
        for row in site.table.rows:
            for cell in row.cells:
                prop = cell.props.get("tcPr/gridSpan")
                if prop is not None and (prop.val or "1") != "1":
                    out["병합 셀"] += 1
                if cell.v_merge:
                    out["병합 셀"] += 1
    try:
        with zipfile.ZipFile(path) as box:
            data = box.read("word/document.xml")
    except (KeyError, OSError, zipfile.BadZipFile):
        data = b""
    if b"AlternateContent" in data:
        out["mc:AlternateContent"] += data.count(b"<mc:AlternateContent")
    out["VML 그림"] = data.count(b"v:imagedata")
    # 다단 꼴 번호를 **실제로 쓰는** 문단
    table = {}
    try:
        import n3_levels as N3
        table = N3.levels_of(path)
    except Exception:                                       # noqa: BLE001
        table = {}
    import re
    place = re.compile(r"%\d")
    for site in _walk.paragraphs(doc):
        num = site.para.numbering
        chain = N1.style_num(getattr(site.para.style, "ident", ""), styles)
        if num is None and chain is None:
            continue
        if num is not None:
            key, ilvl = num.num_id, num.level
        else:
            try:
                ilvl = int(chain[1]) if chain[1] is not None else 0
            except (TypeError, ValueError):
                ilvl = 0
            key = chain[0]
        text = table.get(key, {}).get(ilvl, ("", ""))[0]
        if len(place.findall(text)) >= 2:
            out["다단 꼴 번호"] += 1
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="cover")
    ap.add_argument("paths", nargs="+")
    args = ap.parse_args(argv)
    gold, rest = collections.Counter(), collections.Counter()
    gold_docs, rest_docs = collections.Counter(), collections.Counter()
    n_gold = n_rest = broke = 0
    for path in args.paths:
        try:
            got = features(path)
        except Exception:                                   # noqa: BLE001
            broke += 1
            continue
        if H1.group_of(path) == "골든":
            n_gold += 1
            gold.update(got)
            for key, value in got.items():
                if value:
                    gold_docs[key] += 1
        else:
            n_rest += 1
            rest.update(got)
            for key, value in got.items():
                if value:
                    rest_docs[key] += 1

    print("# 하네스가 보는 것과 코퍼스가 가진 것")
    print()
    print("골든 %d문서 · 나머지 %d문서 · 실패 %d" % (n_gold, n_rest, broke))
    print()
    print("하네스 점수는 **골든 4문서로만** 매긴다. 그 넷에 **0개**인")
    print("요소를 고치면 점수가 움직일 수 없다 — 옳게 고쳤든 아니든.")
    print()
    print("%-22s %10s %10s %12s %s"
          % ("요소", "골든", "골든 문서", "코퍼스", "근거"))
    for key in sorted(WHY, key=lambda k: (gold[k] != 0, k)):
        print("%-22s %10d %10d %12d %s"
              % (key, gold[key], gold_docs[key], rest[key], WHY[key]))
    print()
    blind = [k for k in WHY if not gold[k] and rest[k]]
    print("골든에 **0개**인데 코퍼스에는 있는 요소 **%d종** — %s"
          % (len(blind), " · ".join(sorted(blind))))
    print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
