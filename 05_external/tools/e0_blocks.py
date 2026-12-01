# -*- coding: utf-8 -*-
"""E-0 · 공유 입력표. **한 번만 계산한다.**

E-DFS 의 모든 구성(C0~C6 × A/B/C × on/off)은 이 표만 읽는다. 같은 값을
구성마다 다시 계산하면 느릴 뿐 아니라 **구성마다 값이 갈릴 수 있다**.

열은 블록 하나당 하나다.

    문서 · 블록 · 위치
    현행 판정(제목 여부 · 수준)          제품 `labels.headings`
    M1 판정                          H-2 논리합 (가) 선언 존중
    실효 선언 수준과 출처                `headings.declared_tier` (값 9 는 없음)
    실효 numPr                       numId · abstractNumId · ilvl · 직접/스타일
    lvlText · numFmt · 자리표시 개수
    번호 세그먼트 깊이                   글자의 `1.2.3`
    σ2 = (크기, 굵음)
    H-1 문서 분류

**스타일 사슬의 `numPr` 해석은 제품이 하지 않으므로**(N-0) 이 도구 안에서
한다 — `styles.xml` 을 직접 읽고 `basedOn` 을 따라 올라간다.

표는 **gzip 으로 쓴다** (12.2MB → 1.2MB). `gzip.open(..., "rt")` 로 읽는다.
압축 머리의 시각은 `mtime=0` 으로 못박아 같은 입력이면 바이트가 같다.

    python3 05_external/tools/e0_blocks.py <문서...> [--out …tsv.gz]
"""

from __future__ import annotations

import argparse
import gzip
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md.dla import headings as _headings               # noqa: E402

import h1_decl as H1                                        # noqa: E402
import h2_recur as H2                                       # noqa: E402
import n1_census as N1                                      # noqa: E402
import n3_levels as N3                                      # noqa: E402

_PLACE = re.compile(r"%\d")
_SEGMENT = _headings._SEGMENT

COLUMNS = ("문서", "블록", "위치", "현행제목", "현행수준", "M1제목",
           "M1수준", "선언수준", "선언출처", "numId", "abstractNumId",
           "ilvl", "번호출처", "lvlText", "numFmt", "자리표시",
           "세그먼트깊이", "크기", "굵음", "문서분류", "글자")


def _abstract_map(path):
    styles = N1.styles_of(path)
    _, _, _, _, abstract_of = N1.numbering_of(path, styles)
    return styles, abstract_of


def rows_of(path):
    """문서 하나의 줄들. 실패하면 예외를 올린다."""
    got = H2.measure(path)                    # 현행 · M1 · σ · H-1 분류
    if got is None:
        return []
    styles, abstract_of = _abstract_map(path)
    table = N3.levels_of(path)
    name = os.path.basename(path)
    out = []
    # `H2.measure` 가 쓴 것과 **같은 site 목록**을 다시 만든다
    from word2md import parse
    from word2md.dla import walk as _walk
    doc = parse.parse(path)
    import collections
    miss = collections.Counter()
    now = got["plan"]["now"]
    m1 = got["plan"]["keep_or"]
    for site in _walk.paragraphs(doc):
        box = getattr(site.para, "origin", "") == "textbox"
        where = "글상자" if box else ("표 칸" if site.in_table else "본문")
        decl = _headings.declared_tier(site)
        if decl is not None and decl[0] == H1.NOT_A_HEADING:
            decl = None
        num = site.para.numbering
        chain = N1.style_num(getattr(site.para.style, "ident", ""), styles)
        if num is not None:
            num_id, ilvl, num_src = num.num_id, num.level, "직접"
        elif chain is not None:
            try:
                ilvl = int(chain[1]) if chain[1] is not None else 0
            except (TypeError, ValueError):
                ilvl = 0
            num_id, num_src = chain[0], "스타일"
        else:
            num_id, ilvl, num_src = "", "", ""
        if num_id != "":
            lvl_text, fmt = table.get(num_id, {}).get(ilvl, ("", ""))
        else:
            lvl_text, fmt = "", ""
        seg = _SEGMENT.match(site.text)
        # **모든 블록에 σ2 를 채운다.** `H2.measure` 의 `detail` 은 흐름
        # 블록만 담으므로 표 칸의 선언 제목(코퍼스 72개)이 비어 버린다
        sig = H1.shrink(H1.signature(site.para, got["stat"],
                                     got["default_size"], miss))
        out.append((
            name, site.path, where,
            "1" if site.path in now else "0", str(now.get(site.path, "")),
            "1" if site.path in m1 else "0", str(m1.get(site.path, "")),
            str(decl[0]) if decl else "", decl[1] if decl else "",
            str(num_id), abstract_of.get(str(num_id), ""), str(ilvl),
            num_src, lvl_text, fmt,
            str(len(_PLACE.findall(lvl_text))) if lvl_text else "",
            str(len(seg.group(1).split("."))) if seg else "",
            "" if sig[0] is None else str(sig[0]),
            "" if len(sig) < 2 or sig[1] is None else str(sig[1]),
            got["kind"],
            site.text.strip().replace("\t", " ").replace("\n", " ")[:80]))
    return out


def _open(path):
    """`.gz` 면 **결정적으로** 압축해 쓴다.

    12.2MB → 1.2MB 다. `gzip.open` 은 머리에 **시각을 적어** 같은 입력도
    바이트가 달라지므로(AGENTS §2-3) `mtime=0` 으로 못박는다.
    """
    import io
    if not path.endswith(".gz"):
        return open(path, "w", encoding="utf-8", newline="\n")
    raw = open(path, "wb")
    box = gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0)
    return io.TextIOWrapper(box, encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="e0_blocks")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", default="05_external/results/E0_blocks.tsv.gz")
    args = ap.parse_args(argv)

    total, docs, broke = 0, 0, []
    with _open(args.out) as handle:
        handle.write("\t".join(COLUMNS) + "\n")
        for path in args.paths:
            try:
                rows = rows_of(path)
            except Exception as exc:                        # noqa: BLE001
                broke.append((path, "%s: %s"
                              % (type(exc).__name__, exc)))
                continue
            docs += 1
            for row in rows:
                handle.write("\t".join(row) + "\n")
                total += 1
    print("문서 %d개 · 줄 %d · 실패 %d" % (docs, total, len(broke)))
    print("표 %s" % args.out)
    for path, why in broke:
        print("   실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
