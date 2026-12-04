# -*- coding: utf-8 -*-
"""B1 측정 — 실효 `outlineLvl 9` 는 **제목이 아니다** (D-63 (a)① · D-69).

ECMA-376 `ST_DecimalNumber` 에서 `w:outlineLvl` 의 0~8 이 제목 1~9 이고
**9 가 "제목 아님"** 이다. `headings.declared_tier` 는 그 값을 그대로
돌려주므로 9 가 `level 10` 짜리 제목이 된다.

D-69 는 그 규칙을 **실효값**에 적용하기로 했다 — 우선순위는 **문단 직접
지정 > 스타일 사슬**이다. 구현 전에 규모와 **값의 출처**를 센다.

    ① 문단 직접 `outlineLvl 9`
    ② 스타일 사슬이 준 `outlineLvl 9`  — 어느 스타일이 선언했는가
    ③ 그 블록이 지금 제목으로 판정되는가 · 지금 수준

D-69 가 "보고할 것" 으로 적은 것은 **영향 블록의 목록**이다 (문서 ID ·
글자 · 값의 출처).

    python3 -I 05_external/tools/b1_outline9.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                   # noqa: E402
from word2md.dla import headings as _headings               # noqa: E402
from word2md.dla import pipeline as _pipeline                # noqa: E402
from word2md.dla import walk as _walk                        # noqa: E402

import h1_decl as H1                                        # noqa: E402

# "제목 아님". **글자로 적는다** — 제품 상수에서 유도하면 그것이 바뀔 때
# 측정도 같이 움직여 변이를 못 잡는다 (AGENTS §6.5)
NOT_A_HEADING = 9

# 추론 차단의 **예외** — 스타일 이름이 제목을 가리키면 선언끼리 충돌이다
# (사용자 결정 2026-12-04). 꼴을 글자로 적는다
_HEADING_NAME = __import__("re").compile(r"^heading(\d+)$")


def _declares_heading(para) -> str:
    """스타일 **이름**이 제목을 가리키는가. 가리키면 그 이름."""
    key = getattr(para.style, "key", "")
    if _HEADING_NAME.match(key) or key == "title":
        return key
    return ""


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    heads = {one.path: one for one in labels.headings}
    out = collections.Counter()
    rows = []
    for site in _walk.paragraphs(doc):
        para = site.para
        direct = para.outline == NOT_A_HEADING
        chain = (para.outline is None
                 and para.style.outline == NOT_A_HEADING)
        if not direct and not chain:
            continue
        where = "문단 직접" if direct else "스타일 사슬"
        out[where] += 1
        got = heads.get(site.path)
        if got is not None:
            out["지금 제목"] += 1
            out["지금 제목 · " + where] += 1
        out["이름이 제목을 가리킨다" if _declares_heading(para)
            else "이름이 제목이 아니다"] += 1
        if got is not None:
            out[("제목 · 이름 제목" if _declares_heading(para)
                 else "제목 · 이름 아님")] += 1
        rows.append((site.path, where,
                     getattr(para.style, "ident", "") or "(없음)",
                     getattr(para.style, "key", ""),
                     got.level if got is not None else None,
                     got.source if got is not None else "",
                     site.in_table,
                     site.text.strip()[:40]))
    return out, rows


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--list", type=int, default=24)
    args = ap.parse_args(argv)

    total = collections.Counter()
    docs = collections.Counter()
    styles = collections.Counter()
    shown = []
    bad = []
    for path in sorted(args.docs):
        try:
            got, rows = measure(path)
        except Exception as why:                            # noqa: BLE001
            bad.append((path, "%s: %s" % (type(why).__name__, why)))
            continue
        total.update(got)
        if rows:
            docs[H1.group_of(path)] += 1
        for row in rows:
            if row[1] == "스타일 사슬":
                styles[row[2] or row[3]] += 1
            shown.append((os.path.basename(path),) + row)

    print("# B1 · 실효 `outlineLvl 9`")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(args.docs) - len(bad), len(bad)))
    print()
    print("%-18s %8d" % ("문단 직접", total["문단 직접"]))
    print("%-18s %8d" % ("스타일 사슬", total["스타일 사슬"]))
    print("%-18s %8d" % ("합", total["문단 직접"] + total["스타일 사슬"]))
    print()
    print("%-18s %8d" % ("**지금 제목으로 판정**", total["지금 제목"]))
    print("%-18s %8d" % ("  문단 직접", total["지금 제목 · 문단 직접"]))
    print("%-18s %8d" % ("  스타일 사슬", total["지금 제목 · 스타일 사슬"]))
    print()
    print("## 추론 차단의 예외 — 스타일 **이름**이 제목을 가리키는가")
    print()
    print("%-26s %8d" % ("이름이 제목 (예외 · 막지 않는다)",
                         total["이름이 제목을 가리킨다"]))
    print("%-26s %8d" % ("이름이 제목 아님 (막는다)",
                         total["이름이 제목이 아니다"]))
    print("%-26s %8d" % ("  그중 지금 제목 · 이름 제목",
                         total["제목 · 이름 제목"]))
    print("%-26s %8d" % ("  그중 지금 제목 · 이름 아님",
                         total["제목 · 이름 아님"]))
    print()
    print("문서 — %s" % (" · ".join("%s %d" % (k, v)
                                   for k, v in sorted(docs.items()))
                        or "0"))
    print()
    print("## 값을 선언한 스타일 (스타일 사슬 가지)")
    print()
    for name, count in styles.most_common(12):
        print("   %-44s %d" % (name[:44], count))
    print()
    print("## 영향 블록 — 지금 제목으로 판정되는 것만 (D-69 가 요구한 목록)")
    print()
    hits = [one for one in shown if one[5] is not None]
    print("   %d개" % len(hits))
    for row in hits[:args.list]:
        name, path, where, ident, key, level, source, in_table, text = row
        print("   %-28s %-20s %-6s %-22s level=%-3s %-9s %s %r"
              % (name[:28], path, where, (ident or key)[:22], level,
                 source, "표칸" if in_table else "본문", text))
    print()
    for path, why in bad:
        print("실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
