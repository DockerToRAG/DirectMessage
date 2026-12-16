# -*- coding: utf-8 -*-
"""A1 측정 — 표 칸 안 목록의 번호와 **깊이를 잃는 경우의 수**.

이 도구를 쓸 때 `emit._cell_text`(Q-90c 뒤 `lower._cell_text`)는
`_inline(para.inlines…)` 만 쓰고 `DN` 라벨을 읽지 않았다 (F-35). 칸 안에
번호 글자를 쓰기로 했으므로(사용자 결정 2026-12-03) 먼저 규모와 **잃는
것**을 센다. 지금은 `lower._cell_mark` 가 칸 안 번호 글자를 낸다.

## 무엇을 잃는가

GFM 표 칸에서는 **중첩 목록을 쓸 수 없다.** 칸 안의 여러 문단은 `<br>`
로 이어지므로 들여쓰기가 목록 계층으로 읽히지 않는다.

    번호 있는 항목     `1.` · `가.` · `(3)` 처럼 **수준마다 글자가 다르다.**
                     글자가 계층을 들고 있어 깊이가 보존된다
    글머리표 항목      본문 `_list` 가 수준과 무관하게 **`-`** 를 낸다
                     (정답지 근거). 그래서 깊이를 잃는다

그래서 **`ilvl ≥ 1` 인 글머리표 항목**의 수가 잃는 양이다.

**그 안을 한 번 더 나눈다.** 원문의 `lvlText` 는 수준마다 다를 수 있다
(`•` → `o` → `▪`). 그 경우 **정보가 있었는데 `-` 통일이 버리는** 것이고,
상위와 같은 글자였다면 애초에 구별이 없었다. 측정에서 겪었다 — 처음에
"글머리표는 수준이 달라도 같다" 고 가정했는데 예시의 절반이 `o` 였다.

    python3 -I 05_external/tools/a1_cellnum.py <문서...>

## 세는 갈래 — **출력 횟수를 세지 않는다** (AGENTS.md §6.6)

이 도구는 **출력을 읽지 않는다** — 라벨(`DN`)과 원문 번호 선언만 센다. 그래서
글자가 출력에 몇 번 나갔는가(0번 손실 · 1번 · 2번 이상 중복)는 **어느 갈래도
세지 않는다.** 세는 손실은 하나다 — **`ilvl ≥ 1` 글머리표의 깊이**(`깊이를
잃는다`)이고, 그것도 출력에서 본 것이 아니라 `-` 통일 규칙에서 미루어 센 것이다.

분모의 거름(`if one is None or not one.text`)은 **라벨** 글자를 본다 — 문단
글자가 아니다. 그래서 **글자 없는 번호 칸**(번호만 있고 몸이 없는 문단)도
`칸 안 번호 문단` · `번호` 에 든다. 그 칸의 번호가 출력에 나가는가는 이 도구가
묻지 않는다 — 그 칸에서 생기는 손실이 분모 안에 있어도 보이지 않는다.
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
from word2md.dla import pipeline as _pipeline                # noqa: E402
from word2md.dla import walk as _walk                        # noqa: E402

import h1_decl as H1                                        # noqa: E402


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    marks = {one.path: one for one in labels.numbers}
    out = collections.Counter()
    deep = collections.Counter()
    cases = []
    for site in _walk.paragraphs(doc):
        if not site.in_table:
            continue
        one = marks.get(site.path)
        if one is None or not one.text:
            continue
        out["칸 안 번호 문단"] += 1
        bullet = one.fmt == "bullet"
        out["글머리표" if bullet else "번호"] += 1
        level = one.ilvl or 0
        deep[(bullet, level)] += 1
        if bullet and level >= 1:
            out["깊이를 잃는다"] += 1
            above = _mark_at(doc, one.num_id, level - 1)
            if above and above != one.text:
                out["표지가 달랐다"] += 1
            else:
                out["표지가 같았다"] += 1
            if len(cases) < 3:
                cases.append((site.path, level, one.text,
                              above or "(없음)",
                              site.text.strip()[:36]))
    return out, deep, cases


def _mark_at(doc, num_id, level):
    """그 `numId` 의 `ilvl` 수준 표지. 없으면 빈 값."""
    for one in doc.numbering_defs:
        if one.num_id != num_id:
            continue
        for lvl in one.levels:
            if lvl.ilvl == level:
                return lvl.text or ""
    return ""


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    args = ap.parse_args(argv)

    total = collections.Counter()
    deep = collections.Counter()
    docs = collections.Counter()
    shown = []
    bad = []
    for path in sorted(args.docs):
        try:
            got, levels, cases = measure(path)
        except Exception as why:                            # noqa: BLE001
            bad.append((path, "%s: %s" % (type(why).__name__, why)))
            continue
        total.update(got)
        deep.update(levels)
        band = H1.group_of(path)
        if got["칸 안 번호 문단"]:
            docs[band] += 1
        if got["깊이를 잃는다"] and len(shown) < 9:
            shown.extend((os.path.basename(path),) + one for one in cases)
    print("# A1 · 표 칸 안 목록의 번호")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(args.docs) - len(bad), len(bad)))
    print()
    print("%-18s %8d" % ("칸 안 번호 문단", total["칸 안 번호 문단"]))
    print("%-18s %8d" % ("  번호", total["번호"]))
    print("%-18s %8d" % ("  글머리표", total["글머리표"]))
    print("%-18s %8d" % ("**깊이를 잃는다**", total["깊이를 잃는다"]))
    print("%-18s %8d" % ("  상위와 표지가 달랐다", total["표지가 달랐다"]))
    print("%-18s %8d" % ("  상위와 표지가 같았다", total["표지가 같았다"]))
    print()
    print("문서 — %s" % " · ".join("%s %d" % (k, v)
                                  for k, v in sorted(docs.items())))
    print()
    print("## 갈래 × `ilvl`")
    print()
    print("%-10s %6s %8s" % ("갈래", "ilvl", "문단"))
    for (bullet, level), count in sorted(deep.items(),
                                        key=lambda kv: (kv[0][0], kv[0][1])):
        print("%-10s %6d %8d" % ("글머리표" if bullet else "번호",
                                 level, count))
    print()
    if shown:
        print("## 깊이를 잃는 예시")
        print()
        for name, path, level, text, above, body in shown[:9]:
            print("   %-28s %-20s ilvl=%d  표지=%r  상위=%r  %r"
                  % (name[:28], path, level, text, above, body))
        print()
    for path, why in bad:
        print("실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
