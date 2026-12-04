# -*- coding: utf-8 -*-
"""H-3 · 퇴화 절 — **같은 수준의 제목이 내용 없이 이어진 구간**을 센다.

**퇴화 절 묶음**: 같은 수준의 제목들이 사이에 내용 없이 이어진 최대 구간
가운데 제목이 **둘 이상**인 것. 빈 문단은 건너뛴다. 자리는 보지 않는다 —
문서의 어디에 있든 같은 규칙이다.

**정규화 후보**: 묶음을 **여러 줄짜리 제목 하나**로 본다. 경로에 들어가는
글자는 줄들을 이은 것이고, 출력되는 글자는 그대로 둔다.

## 무엇을 읽는가

`materialize.apply` 의 최종 평면 열(`result.nodes`)을 읽는다 — Emit 이
그리는 순서 그대로다. 트리를 세우기 **전**이므로 묶음 판정이 절 계층에
의존하지 않는다.

흐름(`container == "body"`)만 본다. 표 칸 안의 선언 제목(F-13 꼴)과
꺼낸 전폭 행(D-74)은 묶음의 대상이 아니다 — **그 수를 따로 적는다**.

## 건너뛰는 것

`artifact` 태그를 전부 건너뛴다 (빈 문단 · 쪽 나눔). 건너뛴 것의
`detail` 분포를 적어 **무엇을 건너뛰었는지 보이게** 한다.

    python3 05_external/tools/h3_runs.py <문서...> [--seed N] [--list N]
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse                     # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402

GOLDEN = ("L1_naive_spec.docx", "L1_spec02.docx",
          "L2_complex_spec.docx", "L2_math_spec.docx")
WITNESS = "textbox_sample.docx"

# 근거 이름 → 출처 갈래. `headings.declared_tier` 와 `inferred_tier` 가
# 내는 여섯을 **글자로 적는다** — 제품 상수에서 유도하지 않는다
ORIGIN = {
    "문단outlineLvl": "선언 직접",
    "스타일outlineLvl": "스타일",
    "w:name": "스타일",
    "Title": "스타일",
    "번호세그먼트": "추론",
    "번호없음": "추론",
}
_SPACE = re.compile(r"\s+")


def group_of(path: str) -> str:
    name = os.path.basename(path)
    if name == WITNESS:
        return "증인"
    if name in GOLDEN:
        return "골든"
    return "우리" if path.startswith("00_test") else "외부"


def runs_of(nodes):
    """묶음을 낸다. `(수준, [노드…])` 의 목록."""
    out, run, skipped = [], [], collections.Counter()
    for node in nodes:
        if node.container != "body":
            continue
        if node.tag == "artifact":
            if run:
                skipped[node.detail or "(없음)"] += 1
            continue
        if node.tag == "heading":
            level = node.detail
            if run and run[0].detail == level:
                run.append(node)
            else:
                if len(run) >= 2:
                    out.append(run)
                run = [node]
            continue
        if len(run) >= 2:
            out.append(run)
        run = []
    if len(run) >= 2:
        out.append(run)
    return out, skipped


def measure(path):
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), pages=labels.pages1)
    found, skipped = runs_of(result.nodes)
    outside = sum(1 for n in result.nodes
                  if n.tag == "heading" and n.container != "body")
    prop = doc.props.get("core/title")
    title = (prop or {}).get("value", "").strip() if prop else ""
    flat = {_SPACE.sub(" ", n.text or "").strip()
            for n in result.nodes if (n.text or "").strip()}
    return dict(path=path, group=group_of(path), runs=found,
                skipped=skipped, outside=outside, title=title,
                title_in_body=bool(title)
                and _SPACE.sub(" ", title).strip() in flat)


def report(rows, args, broke):
    order = ("골든", "우리", "외부", "증인")
    print("# H-3 · 퇴화 절")
    print()
    print("문서 %d개 · 파싱 실패 %d개 · 씨앗 %d"
          % (len(rows), len(broke), args.seed))
    print("대상은 **현행 출력** 하나다. H-2 (가) 의 결과는 H-2 뒤에 잰다.")
    print("묶음 판정에 서명이 들어가지 않으므로 **σ3·σ2 변형이 없다** —")
    print("수준은 제품이 낸 값이고 서명과 무관하다.")
    print()

    print("## 1. 묶음의 수 · 문서 수 · 길이 · 글자 수")
    print()
    print("%-6s %8s %8s %10s %10s" % ("집단", "문서", "묶음", "묶인 제목",
                                      "묶인 글자"))
    for name in order:
        part = [g for g in rows if g["group"] == name]
        if not part:
            continue
        runs = sum(len(g["runs"]) for g in part)
        docs = sum(1 for g in part if g["runs"])
        heads = sum(len(r) for g in part for r in g["runs"])
        chars = sum(len(n.text or "") for g in part
                    for r in g["runs"] for n in r)
        print("%-6s %8s %8d %10d %10d"
              % (name, "%d/%d" % (docs, len(part)), runs, heads, chars))
    print()
    length = collections.Counter(len(r) for g in rows for r in g["runs"])
    print("묶음 길이(줄 수) 분포")
    for size in sorted(length):
        print("   %2d줄  %4d개" % (size, length[size]))
    print()
    chars = sorted(len(n.text or "") for g in rows
                   for r in g["runs"] for n in r)
    if chars:
        mid = chars[len(chars) // 2]
        print("묶인 제목의 글자 수 — 최소 %d · 중위 %d · 최대 %d · 합 %d"
              % (chars[0], mid, chars[-1], sum(chars)))
    print()

    print("## 2. 묶음 안 제목의 출처")
    print()
    kinds = collections.Counter()
    unknown = collections.Counter()
    for got in rows:
        for run in got["runs"]:
            for node in run:
                name = ORIGIN.get(node.why)
                if name is None:
                    unknown[node.why] += 1
                else:
                    kinds[name] += 1
    total = sum(kinds.values()) or 1
    for name in ("선언 직접", "스타일", "추론"):
        print("   %-8s %6d  (%.1f%%)"
              % (name, kinds[name], 100.0 * kinds[name] / total))
    if unknown:
        print("   모르는 근거 — %s" % dict(unknown))
    print()

    print("## 3. 정규화 전후의 경로 변화 (기준 = 골든 4문서)")
    print()
    gold = [g for g in rows if g["group"] == "골든"]
    gold_runs = sum(len(g["runs"]) for g in gold)
    print("골든 4문서의 묶음 **%d개**" % gold_runs)
    if gold_runs == 0:
        print("묶음이 없으므로 정규화가 바꾸는 것이 없다 —")
        print("**W = M = N = 0 글자**다. 사슬을 따로 세우지 않았다.")
    else:
        print("묶음이 있다. 사슬 대조가 필요하다 — 이 자리는 비워 둔다.")
    print()

    print("## 4. 무작위 묶음 %d개 — 사람이 적을 자리" % args.list)
    print()
    print("판정: 진짜 형제 절(반례) / 한 제목 / 판정 불가")
    print()
    pool = [(g, r) for g in rows for r in g["runs"]]
    for got, run in _sample(pool, args.list, args.seed):
        print("   %-28s %-10s h%s  %d줄   판정 [    ]"
              % (os.path.basename(got["path"])[:28], run[0].path,
                 run[0].detail, len(run)))
        for node in run:
            print("      %-18s %-14s %r"
                  % (node.path, node.why, (node.text or "").strip()[:54]))
        print()

    print("## 5. DD-2 의 T4(빈 절)")
    print()
    print("   전문이 없다 — `05_external/results/` 에 T4 결과가 없다.")
    print()

    print("## 덧붙임 · 문서 수준 문맥 (기록만)")
    print()
    has = [g for g in rows if g["title"]]
    same = [g for g in has if g["title_in_body"]]
    print("`dc:title` 이 있는 문서 **%d/%d (%.1f%%)**"
          % (len(has), len(rows), 100.0 * len(has) / (len(rows) or 1)))
    print("그 값과 **글자가 같은 본문 블록이 있는** 문서 **%d/%d (%.1f%%)**"
          % (len(same), len(has), 100.0 * len(same) / (len(has) or 1)))
    print()
    print("불일치 예시 10개")
    for got in _sample([g for g in has if not g["title_in_body"]],
                       10, args.seed):
        print("   %-44s %r" % (got["path"][-44:], got["title"][:52]))
    print()

    print("## 부록")
    print()
    skipped = collections.Counter()
    for got in rows:
        skipped.update(got["skipped"])
    print("묶음 안에서 건너뛴 `artifact` — %s"
          % (dict(skipped) or "없다"))
    print("흐름 밖(표 칸 · 꺼낸 행)의 제목 **%d개**"
          % sum(g["outside"] for g in rows))
    for path, why in broke:
        print("실패 %s — %s" % (path, why))


def _sample(pool, count, seed):
    import random
    pool = list(pool)
    if len(pool) <= count:
        return pool
    return random.Random(seed).sample(pool, count)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="h3_runs")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--list", type=int, default=20)
    args = ap.parse_args(argv)
    rows, broke = [], []
    for path in args.paths:
        try:
            rows.append(measure(path))
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))
    report(rows, args, broke)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
