# -*- coding: utf-8 -*-
"""N-3 · 자동 번호와 제목 계층.

다단 꼴(`lvlText` 가 다른 수준을 참조하는 꼴)의 번호가 붙은 문단이 제목이
되는가를 센다.

## "관문 때문에 빠졌다" 를 어떻게 재는가

`headings.is_candidate` 의 둘째 줄이 `para.numbering is not None` 이면
거짓을 돌려준다. 그래서 **번호만 지운 문단**으로 같은 술어를 다시 불러,
관문이 없었다면 후보가 됐을지 본다. 술어를 베끼지 않고 **제품의 것을
그대로 쓴다** — 베끼면 두 벌이 되어 한쪽만 바뀐다.

스타일 사슬에서 오는 번호는 IR₀ 에 없으므로 **관문에 걸리지도 않는다**.
그 문단이 제목이 못 된 이유는 다른 데 있다 — 둘을 가려서 센다.

    python3 05_external/tools/n3_levels.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                   # noqa: E402
from word2md.dla import headings as _headings               # noqa: E402
from word2md.dla import pipeline as _pipeline               # noqa: E402
from word2md.dla import walk as _walk                       # noqa: E402

import h1_decl as H1                                        # noqa: E402
import n1_census as N1                                      # noqa: E402

W = parse.W
_PLACE = re.compile(r"%\d")


def levels_of(path):
    """`numId` → `ilvl` → `(lvlText, numFmt)`. **XML 에서 직접 읽는다.**"""
    out = {}
    root = N1._root(path, "word/numbering.xml")
    if root is None:
        return out
    abstract = {}
    for node in root.findall(W + "abstractNum"):
        ident = node.get(W + "abstractNumId", "")
        here = {}
        for lvl in node.findall(W + "lvl"):
            try:
                index = int(lvl.get(W + "ilvl", ""))
            except (TypeError, ValueError):
                continue
            text = lvl.find(W + "lvlText")
            fmt = lvl.find(W + "numFmt")
            here[index] = (text.get(W + "val", "") if text is not None else "",
                           fmt.get(W + "val", "") if fmt is not None else "")
        abstract[ident] = here
    for node in root.findall(W + "num"):
        ident = node.get(W + "numId", "")
        one = node.find(W + "abstractNumId")
        out[ident] = abstract.get(
            one.get(W + "val", "") if one is not None else "", {})
    return out


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    stat = labels.stats
    styles = N1.styles_of(path)
    table = levels_of(path)

    head = {h.path: (h.source, h.level) for h in labels.headings}
    kinds = {b.path: b.kind for b in labels.blocks}

    judge = collections.Counter()
    gate = collections.Counter()
    cross = collections.Counter()
    multi_docs = 0
    for site in _walk.paragraphs(doc):
        num = site.para.numbering
        chain = N1.style_num(getattr(site.para.style, "ident", ""), styles)
        if num is None and chain is None:
            continue
        if num is not None:
            num_id, ilvl, source = num.num_id, num.level, "직접"
        else:
            try:
                ilvl = int(chain[1]) if chain[1] is not None else 0
            except (TypeError, ValueError):
                ilvl = 0
            num_id, source = chain[0], "스타일 사슬"
        lvl_text, fmt = table.get(num_id, {}).get(ilvl, ("", ""))
        holes = len(_PLACE.findall(lvl_text))
        if holes < 2:
            continue                       # 다단 꼴만 본다
        multi_docs = 1
        depth = holes
        got = head.get(site.path)
        if got is not None:
            judge[("선언 제목" if got[0] == "declared" else "추론 제목",
                   source)] += 1
            cross[(depth, got[1])] += 1
            continue
        if kinds.get(site.path) == "list_item":
            judge[("목록", source)] += 1
        else:
            judge[("본문", source)] += 1
        # 관문이 없었다면 후보가 됐을까
        if num is not None:
            bare = dataclasses.replace(site.para, numbering=None)
            twin = dataclasses.replace(site, para=bare)
            if _headings.is_candidate(twin, stat):
                gate[("관문에 걸렸다", source)] += 1
            else:
                gate[("관문이 아니어도 아니다", source)] += 1
        else:
            gate[("관문에 걸리지도 않는다(IR₀ 에 없다)", source)] += 1

    # 수준과 제목 스타일이 선언으로 묶인 자리
    tie = collections.Counter()
    root = N1._root(path, "word/numbering.xml")
    if root is not None:
        for node in root.findall(W + "abstractNum"):
            for lvl in node.findall(W + "lvl"):
                ps = lvl.find(W + "pStyle")
                if ps is None:
                    continue
                ident = ps.get(W + "val", "")
                if not N1.heading_style(ident, styles):
                    continue
                try:
                    ilvl = int(lvl.get(W + "ilvl", ""))
                except (TypeError, ValueError):
                    continue
                outline = styles.get(ident, (None,) * 5)[2]
                try:
                    declared = int(outline) if outline is not None else None
                except ValueError:
                    declared = None
                if declared is None:
                    tie["제목 스타일인데 outlineLvl 선언 없음"] += 1
                elif declared == ilvl:
                    tie["맞는다"] += 1
                else:
                    tie["어긋난다 (ilvl %d ↔ outlineLvl %d)"
                        % (ilvl, declared)] += 1
    # H-1 의 문서 분류를 여기서 바로 낸다 — (다) 는 σ2, (라) 는 σ3
    miss = collections.Counter()
    sites = {s.path: s for s in _walk.paragraphs(doc)}
    flow = [s for s in sites.values()
            if s.container == "body"
            and getattr(s.para, "origin", "") != "textbox"
            and s.text.strip()]
    sig = {s.path: H1.signature(s.para, stat, doc.default_size, miss)
           for s in sites.values()}
    beta = H1.mode_signature([(sig[s.path], len(s.text)) for s in flow])
    rows = []
    for item in labels.headings:
        if item.source != "declared" or item.path not in sites:
            continue
        got = _headings.declared_tier(sites[item.path])
        if got is None or got[0] == H1.NOT_A_HEADING:
            continue
        rows.append((item.path, got[0], got[1], sig[item.path],
                     "", sig[item.path][:2]))
    s3p = H1.symptoms(rows, beta, 3, H1.dominates)
    s2p = H1.symptoms(rows, beta[:2] if beta else None, 5, H1.dominates)
    if not rows:
        kind = "선언없음"
    elif s2p["inverted"] or s3p["unseen"]:
        kind = "충돌"
    elif s3p["many"] or s3p["shared"]:
        kind = "정보추가"
    else:
        kind = "일관"
    return dict(path=path, group=H1.group_of(path), judge=judge,
                gate=gate, cross=cross, tie=tie, multi=multi_docs,
                kind=kind)


def report(rows, broke):
    print("# N-3 · 자동 번호와 제목 계층")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(rows), len(broke)))
    print("대상은 **다단 꼴**(`lvlText` 가 다른 수준을 참조하는 꼴)의 "
          "번호가 붙은 문단이다.")
    print()

    print("## 1. 다단 꼴 번호가 붙은 문단의 현행 판정")
    print()
    judge = collections.Counter()
    for got in rows:
        judge.update(got["judge"])
    print("%-12s %10s %14s %8s" % ("판정", "직접", "스타일 사슬", "합"))
    for name in ("선언 제목", "추론 제목", "목록", "본문"):
        one = judge[(name, "직접")]
        two = judge[(name, "스타일 사슬")]
        print("%-12s %10d %14d %8d" % (name, one, two, one + two))
    print("%-12s %10d %14d %8d"
          % ("합", sum(v for k, v in judge.items() if k[1] == "직접"),
             sum(v for k, v in judge.items() if k[1] == "스타일 사슬"),
             sum(judge.values())))
    print()

    print("## 2. 제목이 못 된 문단 — **왜 못 됐나**")
    print()
    gate = collections.Counter()
    for got in rows:
        gate.update(got["gate"])
    print("%-34s %10s" % ("사유", "문단"))
    for key in sorted(gate, key=lambda k: -gate[k]):
        print("%-34s %10d" % ("%s / %s" % (key[0], key[1]), gate[key]))
    print()
    blocked = sum(v for k, v in gate.items() if k[0] == "관문에 걸렸다")
    print("**`numPr` 관문 때문에 제목 후보에서 빠진 문단 %d개** — "
          "관문을 지우면" % blocked)
    print("곧바로 후보가 되는 것들이다 (제품의 `is_candidate` 를 "
          "번호만 지워 다시 불렀다).")
    print()

    print("## 3. 번호 깊이 × 현행 제목 수준")
    print()
    cross = collections.Counter()
    for got in rows:
        cross.update(got["cross"])
    if not cross:
        print("   (다단 꼴 번호가 붙은 제목이 없다)")
    else:
        depths = sorted({k[0] for k in cross})
        levels = sorted({k[1] for k in cross})
        print("%-8s %s" % ("깊이",
                           " ".join("h%-4d" % one for one in levels)))
        for depth in depths:
            print("%-8d %s" % (depth, " ".join(
                "%-5d" % cross.get((depth, one), 0) for one in levels)))
    print()

    print("## 4. 수준과 제목 스타일이 선언으로 묶인 자리")
    print()
    tie = collections.Counter()
    for got in rows:
        tie.update(got["tie"])
    if not tie:
        print("   (없다)")
    for key in sorted(tie, key=lambda k: -tie[k]):
        print("   %-44s %6d" % (key, tie[key]))
    print()

    print("## 5. H-1 문서 분류별 — 다단 꼴 번호를 쓰는 문서")
    print()
    print("%-10s %10s %14s" % ("분류", "문서", "다단 꼴 씀"))
    for name in ("선언없음", "일관", "정보추가", "충돌"):
        part = [g for g in rows if g["kind"] == name]
        print("%-10s %10d %14d"
              % (name, len(part), sum(1 for g in part if g["multi"])))
    print()
    for path, why in broke:
        print("실패 %s — %s" % (path, why))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="n3_levels")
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
