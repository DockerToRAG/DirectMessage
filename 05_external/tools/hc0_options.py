# -*- coding: utf-8 -*-
"""HC-0 해석 갈래별 등급 수 — 감독 측정 (D-155 · Q-122 뒤 · 측정 전용).

`hc0_signals.py` 가 낸 문단별 jsonl 을 읽어, HC 지시문 2-2 · 2-3 의 **읽는 법**이
갈리는 자리마다 현행 대비 바뀌는 수를 센다. 제품을 import 하지 않는다.

    python3 -B 05_external/tools/hc0_options.py <hc0.jsonl> > 05_external/results/HC0_options.txt

## 갈래

- **선언 문단에 E·X 를 거는가** — 지시문 글자 그대로(건다) / 선언(A1~A3)은 지금 판정 그대로
  (HC 는 선언 없는 문단만 다룬다)
- **C3(문장으로 끝나지 않음)를 글자 신호로 혼자 세는가** — 센다 / C1 · C4 만 센다
- **D2(같은 서식 서명 둘 이상)로 확정하는가** — 한다 / D1 · D3 만

## 근사

후보 여부는 jsonl 의 신호로 **정확히** 다시 낸다. 등급의 D1 · D2 · D3 은 `hc0_signals.py` 가
**원래 후보 집합**에서 센 값을 그대로 쓴다 — 후보 집합이 바뀌면 형제 관계(D1 · D3)와 같은 서명
(D2)이 조금 달라질 수 있다. 그래서 등급 수는 근사이고 후보 수는 정확하다.

## 양방향

현행 제목 → (확정 · 약함 · 아님) 과 현행 비제목 → (확정 · 약함 · 아님) 을 한 줄에 함께 적는다.
"""

import collections
import json
import sys

A_DECL = {"A1", "A2", "A3"}
A_OTHER = {"A4a", "A4b", "A5", "A6"}
B_WEAK = {"B2", "B3", "B4", "B5", "B6", "B7", "B8"}
BLOCK = {"E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "X1", "X2", "X3"}
REL = {"D1", "D2", "D3"}
PARTS = ("footnotes", "endnotes", "comments")


def load(path):
    rows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            row = json.loads(line)
            if row.get("k") == "p":
                rows.append(row)
    return rows


def grade(row, keep_declared, text, d2):
    """한 문단의 새 등급. 갈래 셋을 인자로 받는다."""
    sig = set(row["s"])
    declared = bool((sig | set(row["m"])) & A_DECL)
    if keep_declared and declared:
        return "확정" if row["cur"] else "아님"
    if sig & BLOCK:
        return "아님"
    cand = (bool(sig & (A_DECL | A_OTHER)) or "B1" in sig
            or (bool(sig & B_WEAK) and bool(sig & set(text))))
    if not cand:
        return "아님"
    rel = sig & REL
    if not d2:
        rel = rel - {"D2"}
    return "확정" if (sig & A_DECL or rel) else "약함"


def route(row):
    sig = set(row["s"])
    if sig & A_DECL:
        return "선언"
    if sig & A_OTHER:
        return "A4~A6"
    if "B1" in sig:
        return "B1"
    return "B+C"


CASES = (
    ("지시문 글자 그대로", False, ("C1", "C3", "C4"), True),
    ("선언 그대로", True, ("C1", "C3", "C4"), True),
    ("C3 를 혼자 세지 않음", False, ("C1", "C4"), True),
    ("선언 그대로 + C3 를 혼자 세지 않음", True, ("C1", "C4"), True),
    ("선언 그대로 + C3 혼자 안 셈 + D2 로 확정 안 함", True, ("C1", "C4"), False),
)


def main(argv):
    rows = load(argv[0])
    print("# HC-0 해석 갈래별 등급 수 — 문단 %d · 문서 %d" % (len(rows), len({r["d"] for r in rows})))
    print("# ㉮ 현행 비제목 → 확정 · ㉯ 현행 제목 → 약함 · ㉰ 현행 제목 → 아님 (등급은 근사 — 머리말)")
    print()
    print("| 갈래 | ㉮ | ㉮ 문서 | 비제목 → 약함 | ㉯ | ㉰ | ㉰ 문서 | 확정 합 | ㉮ 의 길 | ㉮ 가운데 스타일 사슬 번호 | ㉮ 가운데 각주·미주·메모 |")
    print("|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|")
    for name, keep, text, d2 in CASES:
        cnt = collections.Counter()
        docs = collections.defaultdict(set)
        new = []
        for row in rows:
            got = grade(row, keep, text, d2)
            key = ("제목" if row["cur"] else "비제목", got)
            cnt[key] += 1
            docs[key].add(row["d"])
            if key == ("비제목", "확정"):
                new.append(row)
        routes = collections.Counter(route(r) for r in new)
        print("| %s | %d | %d | %d | %d | %d | %d | %d | %s | %d | %d |" % (
            name, cnt[("비제목", "확정")], len(docs[("비제목", "확정")]), cnt[("비제목", "약함")],
            cnt[("제목", "약함")], cnt[("제목", "아님")], len(docs[("제목", "아님")]),
            sum(v for (_, g), v in cnt.items() if g == "확정"),
            " · ".join("%s %d" % (k, routes[k]) for k in ("선언", "A4~A6", "B1", "B+C") if routes[k]),
            sum(1 for r in new if r["numx"]), sum(1 for r in new if r["c"] in PARTS)))
    print()
    bc = [r for r in rows if not r["cur"] and grade(r, False, ("C1", "C3", "C4"), True) == "확정" and route(r) == "B+C"]
    only_c3 = sum(1 for r in bc if set(r["s"]) & {"C1", "C3", "C4"} == {"C3"})
    print("지시문 글자 그대로의 ㉮ 가운데 서식 + 글자 길 %d — 글자 신호가 C3 하나뿐 %d" % (len(bc), only_c3))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
