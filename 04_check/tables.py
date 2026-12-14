# -*- coding: utf-8 -*-
"""표 분류를 정답지로 채점한다.

## 기대값을 정답지에서 유도한다

표 목록을 손으로 적으면 정답지에 맞춘 하드코딩이 된다 (AGENTS.md §6.5).
그래서 **정답지의 GFM 표 개수**를 기대값으로 쓴다 — 정답지에 표로 남은
것이 곧 `data` 로 분류되어야 하는 것이다.

    정답지의 GFM 표 수  ==  `data` 라벨 수

양방향 오류를 다 잡는다. 데이터 표를 해체하면 `data` 수가 줄고, 레이아웃
표를 표로 남기면 늘어난다.

머리글 서명을 맞추는 방식은 쓰지 않는다 — 정답지는 `gridSpan` 을 전개하므로
(`L2_complex @17` 의 `| 항목 | 보어 (mm) | 보어 (mm) | 보어 (mm) |`) IR 의
2칸 머리글과 글자가 다르다. 그 차이는 정규화 층의 일이고 여기서 볼 것이
아니다.

`sample.docx` 는 정답지가 없으므로 채점하지 않고 라벨만 출력한다.

## 합성 증인 — **열 좌표와 셀 색인이 다른 표** (F-44 · D-98)

분류는 **격자 열**을 읽어야 한다. 그런데 `gridSpan`·`gridBefore`·`hMerge`
가 있으면 선언된 셀의 번호와 격자 열 번호가 다르고, 선언 번호로 열을 읽으면
**엉뚱한 셀**이 그 열의 답이 된다.

정답지 네 문서와 `sample` 에는 그 차이가 라벨을 가르는 표가 **없다.** 그래서
차이가 나는 표를 **합성 증인**으로 두고 기댓값을 글자로 적는다 —
`canon`·`fullrow`·`once`·`segs` 가 같은 꼴이다.

증인을 **이 검사에** 두는 까닭: 재는 것이 `canon` 의 격자가 아니라 **표
분류의 답**이다. 증인이 깨질 때 보고 싶은 것이 "격자가 틀렸다" 가 아니라
"라벨이 틀렸다" 이므로, 라벨을 채점하는 자리에 둔다.

사용법:

    PYTHONPATH=03_src python3 04_check/tables.py
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                         # noqa: E402
from word2md.dla import tables, walk                   # noqa: E402

_SEPARATOR = re.compile(r"^\|[\s:|-]*-{3,}[\s:|-]*\|?\s*$")


def _golden_tables(path: str) -> int:
    """정답지의 GFM 표 개수. 구분선 줄을 센다."""
    with open(path, "r", encoding="utf-8") as handle:
        return sum(1 for line in handle if _SEPARATOR.match(line))


def _report(case: str, docx: str, expected=None) -> bool:
    doc = parse.parse(docx)
    labels = tables.classify(walk.tables(doc))
    data = [l for l in labels if l.kind == "data"]
    other = [l for l in labels if l.kind != "data"]

    print("── %s — 표 %d개 (data %d · 해체 %d) ──"
          % (case, len(labels), len(data), len(other)))
    for item in other:
        print("   %-22s %-16s %-11s %dx%d  %s"
              % (item.path, item.kind, item.source,
                 item.rows, item.cols, item.evidence))
    if expected is None:
        print("   정답지 없음 — 채점하지 않는다")
        return True
    ok = len(data) == expected
    print("   정답지 GFM 표 %d개  vs  data 라벨 %d개   %s"
          % (expected, len(data), "일치" if ok else "**불일치**"))
    return ok


def _prop(value: int) -> ir0.Prop:
    return ir0.Prop(attrs=(("val", str(value)),))


def _cell(text: str = "", span: int = 1, picture: bool = False) -> ir0.Cell:
    inlines = (ir0.Run(text=text),) if text else ()
    if picture:
        inlines += (ir0.Drawing(rid="rId9"),)
    return ir0.Cell(blocks=(ir0.Paragraph(inlines=inlines),), grid_span=span)


def _pushed() -> ir0.Table:
    """`gridBefore` 로 선언이 밀린 표. 격자는 **2열**이다.

        r0    ·    [그림]        ← gridBefore 1. 선언한 칸은 하나다
        r1  [그림] [글자]

    두 격자 열에 **모두** 그림이 있다 — 0열은 r1 의 첫 칸, 1열은 r0 의 칸이다.
    선언 번호로 읽으면 0열의 답이 r0 의 그림 칸이 되고 1열은 답이 없는 열이
    되어, 그림 격자가 아닌 것으로 떨어진다.
    """
    return ir0.Table(
        rows=(
            ir0.Row(cells=(_cell(picture=True),),
                    props={"trPr/gridBefore": _prop(1)}),
            ir0.Row(cells=(_cell(picture=True), _cell("글자"))),
        ),
        grid=tuple(ir0.Length() for _ in range(2)))


def _spanned() -> ir0.Table:
    """`gridSpan` 으로 키 칸이 두 열을 덮은 표제부. 격자는 **4열**이다.

        r0  [문서번호      ] [:] [ABC-1]     ← 첫 칸이 2열
        r1  [담당] [부서]    [:] [총무]

    구분자 열은 **격자 2열**이다. 선언 번호로 읽으면 r0 의 `:` 가 1번 칸이고
    r1 의 1번 칸은 `부서` 라, 한 열에 둘이 섞여 구분자 열이 사라진다.
    """
    return ir0.Table(
        rows=(
            ir0.Row(cells=(_cell("문서번호", span=2), _cell(":"),
                           _cell("ABC-1"))),
            ir0.Row(cells=(_cell("담당"), _cell("부서"), _cell(":"),
                           _cell("총무"))),
        ),
        grid=tuple(ir0.Length() for _ in range(4)))


def witness(bad: list) -> int:
    """합성 증인 — **기댓값을 손으로 적는다** (AGENTS §6.5).

    셈을 코퍼스와 **섞지 않는다** — 증인은 증인으로 센다.

    라벨의 **근거 두 칸**도 본다 — 분류 근거(`evidence`)와 풀기 사유
    (`unwrap_why`)는 다른 판정의 답이다. 한 변수로 두 답을 받으면 뒤 판정이
    앞 근거를 덮어 두 칸에 같은 글자가 든다 (Q-59b A3).
    """
    cases = (
        ("밀린 선언", _pushed(), "grid", None,
         "모든 열에 그림 또는 차트", "퇴화가 아니다"),
        ("덮인 키 칸", _spanned(), "key_value", 2,
         "구분자 열 c2", "퇴화가 아니다"),
    )
    for name, table, kind, sep, evidence, unwrap_why in cases:
        site = walk.TableSite(table=table, path="body[0]", nested=False)
        got = tables.classify((site,))[0]
        if got.kind != kind:
            bad.append("증인 %s — 라벨 %r (기대 %r)" % (name, got.kind, kind))
        if got.evidence != evidence:
            bad.append("증인 %s — 분류 근거 %r (기대 %r)"
                       % (name, got.evidence, evidence))
        if got.unwrap_why != unwrap_why:
            bad.append("증인 %s — 풀기 사유 %r (기대 %r)"
                       % (name, got.unwrap_why, unwrap_why))
        here = tables.separator_column(table)
        if here != sep:
            bad.append("증인 %s — 구분자 열 %s (기대 %s)"
                       % (name, here, sep))
    return len(cases)


def main() -> int:
    good = True
    bad: list = []
    total = witness(bad)
    print("── 합성 증인 %d표 ──" % total)
    for line in bad:
        print("   %s" % line)
    print("   %s" % ("어긋남 0건" if not bad else "어긋남 %d건" % len(bad)))
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if os.path.exists(docx):
            good &= _report(case, docx, _golden_tables(golden))
    extra = os.path.join(ROOT, "00_test", "sample", "sample.docx")
    if os.path.exists(extra):
        _report("sample", extra)
    print()
    print("정답지 있는 케이스: %s" % ("전부 일치" if good else "불일치 있음"))
    print("합성 증인: %s" % ("어긋남 없음" if not bad
                             else "어긋남 %d건" % len(bad)))
    return 0 if good and not bad else 1


if __name__ == "__main__":
    raise SystemExit(main())
