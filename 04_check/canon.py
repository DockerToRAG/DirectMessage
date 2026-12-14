# -*- coding: utf-8 -*-
"""정규형 격자 — **기호 격자 · 행 서명 · 분류** (T2-1 · D-49).

## 왜 기댓값을 손으로 적는가

`03_src/word2md/canon.py` 에서 값을 꺼내 비교하면 상수를 바꿔도 기대가 같이
바뀌어 변이를 잡지 못한다 (AGENTS.md §6.5). 그래서 `이력서_작성본` 의 격자
25줄과 행 서명 25개를 **글자로 적어 둔다.** 측정(T1a~T1a-5)에서 사람이
확인한 값이고 `05_external/results/CANON_*.txt` 가 그 기록이다.

## 보는 것 넷

    ① 기호 격자        25줄이 글자 그대로 같은가
    ② 행 서명          25개가 같은가
    ③ 분류와 c′        서식 후보 · c′ = 6 · 되풀이 없음
    ④ 가장자리         뗀 행이 `[0, 24]` 인가

## 전수 대조는 어디서 하는가

`660표 전수`(외부 304문서 포함)는 저장소에 문서가 없어 여기서 돌릴 수
없다 (`.gitignore` · D-26). `05_external/tools/canon_final.py` 가 그
대조를 하고 결과는 `CANON_final.txt` 다. 여기서는 `00_test` 의 표를 모두
돌려 **터지지 않는지**와 분류가 세 값뿐인지를 본다.

    PYTHONPATH=03_src python3 04_check/canon.py
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import canon, ir0, materialize, parse    # noqa: E402
from word2md import grid as _grid                    # noqa: E402
from word2md.dla import pipeline, walk                 # noqa: E402

GRID = (
    "■←←←←←←←", "■←■■←■■←", "↑↑■■←■■←", "↑↑■■←■■←", "↑↑■■←←←←",
    "■←←←←←←←", "■←■←■←■■", "■←■←■←■■", "■←↑↑■←■■", "■←■←■←■■",
    "■←←←←←←←", "■←■←■■←←", "■■↑↑↑↑↑↑", "■■■←■■←←", "■■■←■■←←",
    "■←←←←←←←", "■←■←←■←■", "■←■←←■←■", "■←■←←■←■", "■←←←←←←←",
    "■←←←←←←←", "■←←←←←←←", "■←←←←←←←", "■←■←←←←←", "■←←←←←←←",
)
SIGS = (
    [8], [2, 1, 2, 1, 2], [2, 1, 2, 1, 2], [2, 1, 2, 1, 2], [2, 1, 5],
    [8], [2, 2, 2, 1, 1], [2, 2, 2, 1, 1], [2, 2, 2, 1, 1], [2, 2, 2, 1, 1],
    [8], [2, 2, 1, 3], [1, 1, 2, 1, 3], [1, 1, 2, 1, 3], [1, 1, 2, 1, 3],
    [8], [2, 3, 2, 1], [2, 3, 2, 1], [2, 3, 2, 1], [8],
    [8], [8], [8], [2, 6], [8],
)
KINDS = ("퇴화", "레코드 후보", "서식 후보")


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def fixture(bad: list) -> None:
    """`이력서_작성본` 한 표를 글자로 적은 기댓값과 견준다."""
    path = os.path.join(ROOT, "00_test", "이력서_작성본.docx")
    if not os.path.exists(path):
        for name in _docs():
            if unicodedata.normalize("NFC",
                                     os.path.basename(name)).startswith("이력서"):
                path = name
                break
    if not os.path.exists(path):
        bad.append("픽스처 — `이력서_작성본.docx` 가 없다")
        return
    doc = parse.parse(path)
    table = walk.tables(doc)[0].table
    got = canon.analyze(table)

    if len(got.grid) != len(GRID):
        bad.append("픽스처 — 격자가 %d줄이다 (기대 %d줄)"
                   % (len(got.grid), len(GRID)))
    else:
        for index, (here, want) in enumerate(zip(got.grid, GRID)):
            if here != want:
                bad.append("픽스처 — r%d 격자 %r (기대 %r)"
                           % (index, here, want))
    if len(got.sigs) != len(SIGS):
        bad.append("픽스처 — 서명이 %d개다 (기대 %d개)"
                   % (len(got.sigs), len(SIGS)))
    else:
        for index, (here, want) in enumerate(zip(got.sigs, SIGS)):
            if list(here) != want:
                bad.append("픽스처 — r%d 서명 %s (기대 %s)"
                           % (index, list(here), want))
    if got.kind != "서식 후보":
        bad.append("픽스처 — 분류 %r (기대 '서식 후보')" % got.kind)
    if got.cprime != 6:
        bad.append("픽스처 — c′ = %s (기대 6)" % got.cprime)
    if got.repeat:
        bad.append("픽스처 — 되풀이가 참이다 (기대 거짓)")
    if list(got.edge) != [0, 24]:
        bad.append("픽스처 — 가장자리 %s (기대 [0, 24])" % list(got.edge))
    if got.width != 8:
        bad.append("픽스처 — 격자 폭 %d (기대 8)" % got.width)


def corpus(bad: list) -> int:
    """코퍼스 전체 — 터지지 않는가 · 분류가 세 값뿐인가 · 라벨에 실렸는가."""
    total = 0
    for path in _docs():
        case = unicodedata.normalize("NFC", os.path.basename(path))
        doc = parse.parse(path)
        labels = pipeline.run(doc)
        sites = {s.path: s.table for s in walk.tables(doc)}
        for label in labels.tables:
            table = sites.get(label.path)
            if table is None:
                continue
            total += 1
            got = canon.analyze(table)
            if got.kind not in KINDS:
                bad.append("%s %s — 모르는 분류 %r"
                           % (case, label.path, got.kind))
            if len(got.grid) != len(table.rows):
                bad.append("%s %s — 격자 줄이 %d (행 %d)"
                           % (case, label.path, len(got.grid),
                              len(table.rows)))
            if getattr(label, "canon", "") != got.kind:
                bad.append("%s %s — 라벨의 canon %r ≠ %r"
                           % (case, label.path,
                              getattr(label, "canon", ""), got.kind))
            for line in got.grid:
                if set(line) - set("■□←↑·"):
                    bad.append("%s %s — 모르는 기호 %r"
                               % (case, label.path, line))
    return total


def plan(bad: list) -> int:
    """**Materialize 의 가장자리가 격자의 가장자리와 같은가** (T2-2 · D-50).

    판정은 한 곳에서만 한다 — `canon.analyze` 가 내고 D1 이 적고
    Materialize 가 **읽는다.** 두 벌이면 한쪽만 고쳐져 판정이 갈린다.

    가장자리의 행은 전폭 행이거나 완전히 빈 행뿐이다. 내용이 있으면
    문단으로 꺼내고(`r1_cut`), 없으면 버린다(`r1_drop`) — 결정 1 이
    "떼어 낸다" 이므로 가장자리의 빈 행도 버린다.
    """
    total = 0
    for path in _docs():
        case = unicodedata.normalize("NFC", os.path.basename(path))
        doc = parse.parse(path)
        labels = pipeline.run(doc)
        sites = {s.path: s.table for s in walk.tables(doc)}
        done = materialize.apply(labels.refined, labels.tables,
                                 walk.tables(doc))
        node = {n.path: n for n in done.nodes}
        for label in labels.tables:
            table = sites.get(label.path)
            if table is None or label.kind != "data":
                continue
            total += 1
            got = canon.analyze(table)
            attrs = {k: v for k, v in node[label.path].attrs
                     if k.startswith("r1_")} if label.path in node else {}
            took = set()
            for key in ("r1_cut", "r1_drop"):
                took |= {int(x) for x in attrs.get(key, "").split(",") if x}
            if took != set(got.edge):
                bad.append("%s %s — Materialize 가 뗀 행 %s ≠ 격자 %s"
                           % (case, label.path, sorted(took),
                              list(got.edge)))
                continue
            for index in sorted(took):
                content = any(canon.filled(c)
                              for c in table.rows[index].cells)
                where = ("r1_cut" if index in
                         {int(x) for x in attrs.get("r1_cut", "").split(",")
                          if x} else "r1_drop")
                want = "r1_cut" if content else "r1_drop"
                if where != want:
                    bad.append("%s %s r%d — %s 인데 %s 다 (내용 %s)"
                               % (case, label.path, index, want, where,
                                  content))
    return total


def _fake(rows):
    """합성 표. `rows` 는 행마다 `(셀 수, gridSpan 합, 내용 있나)` 다."""
    made = []
    for place, (count, total, body) in enumerate(rows):
        span = [1] * count
        span[-1] += total - count
        cells = []
        for index, wide in enumerate(span):
            text = "r%dc%d" % (place, index) if body else ""
            runs = (ir0.Run(text=text),) if text else ()
            cells.append(ir0.Cell(blocks=(ir0.Paragraph(inlines=runs),),
                                  grid_span=wide))
        made.append(ir0.Row(cells=tuple(cells)))
    return ir0.Table(rows=tuple(made), grid=tuple(ir0.Length()
                                                 for _ in range(rows[0][1])))


def probe(bad: list) -> None:
    """합성 증인 — **기댓값을 손으로 적는다.**

    `plan()` 은 Materialize 와 `canon` 을 견주므로 **자기 일관성만** 본다.
    `canon` 자체가 바뀌면 둘이 함께 움직여 통과한다. 그래서 가장자리의
    규칙을 글자로 적은 증인을 따로 둔다 (AGENTS.md §6.5).

        r0  전폭 · 내용 있음     →  문단으로 꺼낸다  (r1_cut)
        r1  본문
        r2  전폭 · 내용 있음     →  표 안에 남기고 글자 한 번 (r1_keep)
        r3  본문
        r4  **완전히 빈 행**     →  **버린다** (결정 1 — 떼어 낸다)
        r5  전폭 · 빈 행         →  버린다 (r1_drop)
    """
    table = _fake([(1, 2, True), (2, 2, True), (1, 2, True),
                   (2, 2, True), (2, 2, False), (1, 2, False)])
    got = canon.analyze(table)
    if list(got.full) != [0, 2, 5]:
        bad.append("증인 — 전폭 행 %s (기대 [0, 2, 5])" % list(got.full))
    if list(got.blank) != [4, 5]:
        bad.append("증인 — 빈 행 %s (기대 [4, 5])" % list(got.blank))
    if list(got.body) != [1, 3]:
        bad.append("증인 — 본문 행 %s (기대 [1, 3])" % list(got.body))
    if list(got.edge) != [0, 4, 5]:
        bad.append("증인 — 가장자리 %s (기대 [0, 4, 5]) — **가장자리의 빈 행을"
                   " 떼지 않으면 여기서 깨진다**" % list(got.edge))
    plan_got = materialize._plan(table, set(got.edge), set(got.full))
    want = {"r1_cut": "0", "r1_drop": "4,5", "r1_keep": "2"}
    for key, value in want.items():
        if plan_got.get(key, "") != value:
            bad.append("증인 — %s = %r (기대 %r)"
                       % (key, plan_got.get(key, ""), value))

    # 둘째 증인 — **행 밖 칸(`·`)을 고려한 전폭 정의** (F-25 의 4표)
    #
    #   r0  셀 1개가 c0~c1 을 덮고 c2 는 `gridAfter` 로 행 밖    → 전폭
    #   r1  셀 3개                                           → 본문
    #   r2  셀 3개                                           → 본문
    #
    # `·` 를 빼지 않으면 r0 이 전폭이 아니게 되고 가장자리가 빈다.
    after = {"trPr/gridAfter": ir0.Prop(attrs=(("val", "1"),))}
    rows = [ir0.Row(cells=(ir0.Cell(blocks=(ir0.Paragraph(
        inlines=(ir0.Run(text="배너"),)),), grid_span=2),), props=after)]
    for place in (1, 2):
        rows.append(ir0.Row(cells=tuple(
            ir0.Cell(blocks=(ir0.Paragraph(
                inlines=(ir0.Run(text="r%dc%d" % (place, c)),)),))
            for c in range(3))))
    dotted = ir0.Table(rows=tuple(rows),
                       grid=tuple(ir0.Length() for _ in range(3)))
    shape = canon.analyze(dotted)
    if shape.dots != 1:
        bad.append("증인2 — `·` 칸이 %d개다 (기대 1)" % shape.dots)
    if list(shape.full) != [0]:
        bad.append("증인2 — 전폭 행 %s (기대 [0]) — **`·` 를 빼지 않으면"
                   " 여기서 깨진다**" % list(shape.full))
    if list(shape.edge) != [0]:
        bad.append("증인2 — 가장자리 %s (기대 [0])" % list(shape.edge))
    got2 = materialize._plan(dotted, set(shape.edge), set(shape.full))
    if got2.get("r1_cut", "") != "0":
        bad.append("증인2 — r1_cut = %r (기대 '0')" % got2.get("r1_cut", ""))


def dots(bad: list) -> None:
    """**행 밖 칸을 제자리에 놓는가** (T2-3 · F-25 · D-51).

    기댓값을 글자로 적는다 (§6.5). 3열 표에서 둘째 행만 `gridBefore=1` 로
    왼쪽 한 칸을 비운다.

        r0  [A0][A1][A2]
        r1   ·  [B1][B2]        ← `gridBefore=1`
        r2  [C0][C1][C2]

    출력은 **그 자리 그대로**여야 한다.

        | A0 | A1 | A2 |
        |    | B1 | B2 |        ← 첫 칸이 빈 칸
        | C0 | C1 | C2 |

    **변이 확인**: `gridBefore` 를 무시해 왼쪽으로 붙이면 둘째 행이
    `| B1 | B2 |  |` 이 되고 이 증인이 깨진다.
    """
    before = {"trPr/gridBefore": ir0.Prop(attrs=(("val", "1"),))}
    rows = []
    for place, (count, props) in enumerate(((3, {}), (2, before), (3, {}))):
        cells = tuple(
            ir0.Cell(blocks=(ir0.Paragraph(inlines=(
                ir0.Run(text="%s%d" % ("ABC"[place],
                                       index + (1 if props else 0))),)),),)
            for index in range(count))
        rows.append(ir0.Row(cells=cells, props=props))
    table = ir0.Table(rows=tuple(rows),
                      grid=tuple(ir0.Length() for _ in range(3)))

    shape = canon.analyze(table)
    if shape.dots != 1:
        bad.append("행 밖 — `·` 칸이 %d개다 (기대 1)" % shape.dots)
    if shape.grid[1][0] != "·":
        bad.append("행 밖 — r1 격자 %r (기대 첫 칸이 `·`)" % shape.grid[1])

    got = _grid.layout(table)
    if len(got) != 3 or any(len(line) != 3 for line in got):
        bad.append("행 밖 — layout 이 %s 꼴이다 (기대 3×3)"
                   % [len(x) for x in got])
        return
    if got[1][0] is not None:
        bad.append("행 밖 — r1 의 첫 칸이 비어 있지 않다. **`gridBefore` 를"
                   " 무시해 왼쪽으로 붙인 것이다**")
    for place, want in ((1, "B1"), (2, "B2")):
        cell = got[1][place]
        text = ("".join(b.text for b in cell.blocks
                        if isinstance(b, ir0.Paragraph)) if cell else "")
        if text != want:
            bad.append("행 밖 — r1c%d 가 %r 다 (기대 %r)"
                       % (place, text, want))


def degenerate(bad: list) -> None:
    """**퇴화 판정** (T2-4 · D-52). 기댓값을 글자로 적는다 (§6.5).

        퇴화 = 원래 행이 1개  ∨  가장자리를 뗀 뒤 본문 행이 0개

    "본문 행 1개 = 퇴화" 는 **측정으로 기각됐다** — 본문 행 1개인 23표
    가운데 **21표**(빈칸 양식 20 · 나뉜 표의 머리 1)가 표로 남아야 하는
    반례였다. 그래서 증인 다섯 가운데 둘이 **표 유지**다.
    """
    cases = (
        ("1열 표", [(1, 1, True), (1, 1, True), (1, 1, True)], "퇴화"),
        ("1행 표", [(3, 3, True)], "퇴화"),
        ("빈 행에 둘러싸인 전폭 행",                       # 28dd0ac0 꼴
         [(2, 2, False), (1, 2, True), (2, 2, False)], "퇴화"),
        ("머리 + 빈 행",                                  # 빈칸 양식 꼴
         [(3, 3, True), (3, 3, False), (3, 3, False)], "레코드 후보"),
        ("제목 + 머리 한 행",                              # 14908a53 body[3] 꼴
         [(1, 3, True), (3, 3, True)], "레코드 후보"),
    )
    for name, rows, want in cases:
        got = canon.analyze(_fake(rows))
        if got.kind != want:
            bad.append("퇴화 증인 — %s 가 %r 다 (기대 %r) · 본문 %s · 전폭 %s"
                       % (name, got.kind, want, list(got.body),
                          list(got.full)))


# 표 나누기 증인 (D-130) — `(이름, 행마다 칸의 gridSpan, 기대 R1 계획)`.
# 폭 4 이고 칸마다 글자가 있다. `[4]` 는 가운데 전폭 행이다. **기댓값을
# 글자로 적는다** (AGENTS §6.5).
#
#     이름        위 구역 열 경계 │ 아래 구역 열 경계         나누는가
#     같다        r0 {0,1,2,4}   │ r2 {0,1,2,4}            아니다 (r1 은 남긴다)
#     아래 ⊂ 위   r0 {0,1,2,3,4} │ r2 {0,2,4}              아니다
#     위 ⊂ 아래   r0 {0,2,4}     │ r2 {0,1,2,3,4}          아니다
#     아니다      r0 {0,1,4}     │ r2 {0,3,4}              r1 에서 나눈다
#     누적        r1: r0 {0,1,2,4} │ r2 {0,2,4}            아니다
#                 r3: r0~r2 {0,1,2,4} │ r4 {0,2,3,4}      r3 에서 나눈다 —
#                     위 구역을 r2 만으로 보면 {0,2,4} ⊂ 아래라 나누지 않는다
#     다시 시작   r1: r0 {0,1,4} │ r2 {0,3,4}              r1 에서 나눈다
#                 r3: r2 {0,3,4} │ r4 {0,1,4}              r3 에서 나눈다 —
#                     첫 본문 행부터 세면 {0,1,3,4} ⊇ 아래라 나누지 않는다
SPLIT_CASES = (
    ("같다", ([1, 1, 2], [4], [1, 1, 2]), {"r1_keep": "1"}),
    ("아래 ⊂ 위", ([1, 1, 1, 1], [4], [2, 2]), {"r1_keep": "1"}),
    ("위 ⊂ 아래", ([2, 2], [4], [1, 1, 1, 1]), {"r1_keep": "1"}),
    ("아니다", ([1, 3], [4], [3, 1]), {"r1_split": "1", "r1_rows": "3"}),
    ("누적", ([1, 1, 2], [4], [2, 2], [4], [2, 1, 1]),
     {"r1_keep": "1", "r1_split": "3", "r1_rows": "5"}),
    ("다시 시작", ([1, 3], [4], [3, 1], [4], [1, 3]),
     {"r1_split": "1,3", "r1_rows": "5"}),
)


def _spans(rows):
    """합성 표. `rows` 는 행마다 칸의 `gridSpan` 열이다 — 칸마다 글자가 있다."""
    made = []
    for place, spans in enumerate(rows):
        made.append(ir0.Row(cells=tuple(
            ir0.Cell(blocks=(ir0.Paragraph(inlines=(
                ir0.Run(text="r%dc%d" % (place, index)),)),), grid_span=wide)
            for index, wide in enumerate(spans))))
    return ir0.Table(rows=tuple(made), grid=tuple(
        ir0.Length() for _ in range(sum(rows[0]))))


def split(bad: list) -> None:
    """**표 나누기 판정** (D-130). `materialize._plan` 의 R1 계획을 견준다.

    포함 관계 넷 · 누적 · 다시 시작. 계획 전체를 견주므로 나누지 않아야 할
    자리에서 나누어도(`r1_split` 이 생긴다) 깨진다.
    """
    for name, rows, want in SPLIT_CASES:
        table = _spans(rows)
        shape = canon.analyze(table)
        got = materialize._plan(table, set(shape.edge), set(shape.full))
        if got != want:
            bad.append("나누기 증인 — %s · 계획 %s (기대 %s)"
                       % (name, got, want))


def main(argv=()) -> int:
    bad: list = []
    fixture(bad)
    probe(bad)
    dots(bad)
    degenerate(bad)
    split(bad)
    synthetic = len(bad)
    total = corpus(bad)
    plan(bad)
    print("표 %d개 · 픽스처 25줄 대조 · 나누기 증인 %d"
          % (total, len(SPLIT_CASES)))
    if not bad:
        print("정규형 격자 — 어긋남 0건")
        return 0
    print()
    print("── 어긋남 ──")
    for line in bad[:20]:
        print("   %s" % line)
    print()
    # 증인과 문서의 어긋남을 **한 수로 세지 않는다** — 분모가 다르다 (Q-56)
    print("어긋남 %d건 — 증인 %d건 · 문서 %d건"
          % (len(bad), synthetic, len(bad) - synthetic))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
