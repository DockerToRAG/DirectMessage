# -*- coding: utf-8 -*-
"""캡션 귀속 라벨. **귀속만 한다.** 캡션 이동과 alt 복제는 정규화 층의 일이다.

## 판정

    caption 스타일 문단  ∧  앞 형제가 표            →  table    "앞 블록이 표"
                        ∧  앞 형제가 이미지 문단     →  figure   "앞 문단이 이미지"
                        ∧  뒤 형제가 표            →  table    "뒤 블록이 표"
                        ∧  뒤 형제가 이미지 문단     →  figure   "뒤 문단이 이미지"
                        그 외                     →  대상 없음  (target="")

차트도 대상이다. 실측: `00_test/Chart/` 다섯 문서에 `caption` 스타일 캡션이
16개 있고 전부 차트를 가리킨다. 차트를 대상에서 빼면 16개가 모두 미귀속으로
남는다. 캡션 글자가 `[그림 1] …` 이라는 **새 모양**이지만 `kind` 를 글자에서
읽지 않으므로 아무 영향이 없다 — 그 설계가 여기서 값을 낸다.


캡션인지는 **선언**에서만 온다 — `StyleRef.key == 'caption'` 이다. `styleId`
를 보면 안 된다. 실측: 같은 `w:name` 이 문서마다 다른 ID 를 갖는다
(`11_ir0_operations.md` §4).

## 앞을 먼저 보는 이유 — 실측으로 갈린다

선언 캡션 20개 중 **19개가 대상 아래**에 있고 1개만 위에 있다
(`L1_spec02 body[28]` 의 `<표 2> 부품별 재질 및 표면처리`). 그래서 앞을 먼저
본다.

순서가 실제로 갈리는 자리가 하나 있다. `L2_complex_spec body[76]`
(`표 6. 점검 구분 및 내용`) 은 **앞뒤가 모두 표**다.

    앞  body[75]   R_eff=3 cols=2      정답지의 그 캡션 아래 표가 3행
    뒤  body[77]   R_eff=1 cols=1      중첩 표를 감싼 1×1 포장

정답지와 맞는 것은 앞이다. 뒤를 먼저 보면 이 한 건이 포장 표에 붙는다.

## 대상의 종류는 **대상에서** 읽는다

`kind` 를 캡션 글자(`표`·`그림`·`Table`·`Figure`)에서 뽑지 않는다. 그러면
낱말 목록이 판정 근거가 되고, 그것이 D7b 의 일이다(아래). 구조에서 읽으면
근거가 노드 타입 하나다 — `ir0.Table` 인가, `ir0.Drawing` 을 담은 문단인가.

공짜로 교차검증이 따라온다: **구조에서 읽은 종류가 글자의 낱말과 20/20
일치**한다 (`표`·`<표` 11건 → 표, `그림` 9건 → 그림). 두 경로가 어긋나는
문서를 만나면 그때 드러난다.

대상을 못 찾으면 `target=""` 이고 `kind` 도 빈 문자열이다. **못 찾았다는
사실이 정보다** — 글자에서 종류를 추측해 채우면 그 사실이 사라진다. 실측으로
빈 것은 0건이다.

## 상수가 없다

세 근거가 전부 불리언이거나 구조에서 바로 나온다.

    style.key == 'caption'    선언 — 불리언
    형제 색인 ±1              구조 — 경로에서 유도
    노드 타입                 불리언

빈 문단을 건너뛰지 않는 이유는 **건너뛸 것이 없기 때문**이다. 20개 전부
대상이 색인 ±1 에 **붙어 있고**, 빈 문단이 끼는 사례가 0건이다. 몇 개까지
건너뛸지는 임계값이므로, 그 임계값을 떠받칠 데이터가 없는 채로 넣으면 쓰이지
않는 분기가 된다 (`tables.py` 가 장식 아이콘 판정을 미룬 것과 같은 이유).

같은 이유로 **장식 이미지를 걸러내지 않는다.** `L1_spec02` 에 300×8px 구분선
이미지가 있지만(`body[19]`) 그 뒤에 오는 캡션이 0건이다. 걸러낼 대상이 없다.

## 본문만 본다

머리말·꼬리말·각주 파트의 `caption` 스타일 문단은 **다섯 문서 전부 0건**이다.
`walk.paragraphs` 가 본문만 주므로 그대로 쓴다.

## 번호를 따로 담지 않는다

제안된 `number` 필드(`'1'` · `'2-1'`)를 넣지 않았다. 셋 다 이유다.

1. 뽑으려면 `^(표|그림|Table|Figure)\s*\d+` 꼴 패턴이 필요한데, 그 패턴이
   바로 D7b 가 쓸 낱말 목록이다. D7a 는 그것 없이 성립한다.
2. 소비자가 없다. 정답지는 캡션 글자를 **원문 그대로** 다시 내놓는다 —
   `**표 1. 기본 물리량의 정의식**` · `*그림 1-1. 하우징 외형도*`. 번호를
   따로 쥘 단계가 아직 없다 (AGENTS.md §4 의 승격 규칙).
3. 채점할 수 없다. 정답지에 "번호만" 적힌 자리가 없으므로 뽑은 번호가 맞는지
   확인할 오라클이 없다.

쓰는 단계가 생기면 그때 올린다. `text` 는 원문 그대로이므로 판정이 아니다.

## D7b (패턴 귀속) 를 지금 하지 않는 이유

`caption` 스타일 사용 실측:

    L1_spec02  9문단   L2_complex_spec  10문단   L2_math_spec  1문단
    L1_naive_spec  0문단            sample  0문단 (styles.xml 에 선언은 있다)

선언으로 덮이는 것은 **3문서 20문단**이고 그것이 그 세 문서 정답지의 캡션
**전부**(9 · 10 · 1)다. 남은 두 문서는 캡션 스타일을 쓰지 않으므로
`^(표|그림|Table|Figure)\s*\d+` 꼴 패턴 추론이 필요하다. `sample.docx` 의
`Figure 1.` 은 `heading 3` 스타일을 쓰고 있다 — 선언과 실제가 어긋나는 실측
사례다.

D7b 를 미루는 것은 **그 패턴이 낱말 목록, 즉 상수**이기 때문이다. 상수를
넣으려면 그것을 반증할 오라클이 있어야 한다. `sample.golden.md` 는 없으므로
sample 에서는 반증이 불가능하다.

다만 `L1_naive_spec` 은 다르다 — 정답지가 있고, 그 정답지의 캡션 10개가
**전부 선언 없는 평문 문단**이다 (`body[12]` `표 1. 본 문서에서 사용하는
약어` 등, `style.key` 가 빈 문자열). 즉 **D7b 는 10건의 채점 가능한 대상을
가진다.** 지금 범위가 D7a 라서 넣지 않았을 뿐이고, 할 때는 L1_naive_spec 으로
채점할 수 있다.
"""

from __future__ import annotations

import collections
import dataclasses
import re
from typing import Tuple

from .. import ir0
from . import headings as _headings
from .walk import Site, TableSite

# `StyleRef.key` 는 `w:name` 을 소문자로 모으고 공백을 없앤 값이다.
_CAPTION = "caption"

# 경로의 마지막 색인을 떼어낸다 — `body[38].r0c1[1]` → (`body[38].r0c1`, 1)
_INDEX = re.compile(r"^(.*)\[(\d+)\]$")


@dataclasses.dataclass(frozen=True)
class CaptionLabel:
    """캡션 문단 하나와 그 귀속."""

    path: str
    target: str        # 귀속 대상의 경로. 못 찾으면 빈 문자열
    kind: str          # table | figure. 대상이 없으면 빈 문자열
    source: str        # declared (D7a, 스타일 선언) | pattern (D7b, 글자)
    #                    | over (D-153, 제목을 이길 수 있는 캡션 꼴의 짝)
    evidence: str      # 어느 근거로 귀속했는가
    text: str = ""     # 캡션 원문 (판정이 아니다)
    # 캡션 번호. `_NUMBER` 의 포획값이고 **판정에 쓰지 않는다** — Materialize
    # 의 M4 가 중첩 표 라벨을 만들 때만 읽는다. 못 뽑으면 빈 문자열이다.
    number: str = ""
    # 합성한 증거의 **개수**. `ir1_schema.md` §5 의 순서형 값이다.
    # 2 = 선언(또는 패턴) + 구조. 관례로 방향을 정했으면 근거 간선 수를 더한다.
    count: int = 2


def _sibling(path: str, step: int) -> str:
    """같은 컨테이너의 `step` 칸 옆 경로. 경로가 아니면 빈 문자열."""
    found = _INDEX.match(path)
    if not found:
        return ""
    return "%s[%d]" % (found.group(1), int(found.group(2)) + step)


def _holds(para: ir0.Paragraph, kind) -> bool:
    return any(isinstance(item, kind) for item in para.inlines)


def attribute(sites: Tuple[Site, ...],
              tsites: Tuple[TableSite, ...]) -> Tuple[CaptionLabel, ...]:
    """캡션 라벨을 문서 순서로 낸다.

    경로만으로 이웃을 찾는다. 트리를 다시 훑지 않고 `sites`·`tsites` 가 이미
    낸 경로를 색인으로 쓴다 — 표 셀 안의 캡션도 같은 규칙으로 풀린다
    (`body[38].r0c1[1]` 의 앞은 `body[38].r0c1[0]`).

    이웃 경로가 두 색인 어디에도 없으면 (예: `w:sdt` 포장) 대상을 못 찾은
    것으로 남긴다. 억지로 붙이지 않는다.
    """
    paragraphs = {site.path: site for site in sites}
    tables = {site.path: site for site in tsites}

    found = []
    for site in sites:
        if site.para.style.key != _CAPTION:
            continue
        target, kind, why = "", "", "인접 대상 없음"
        for side, step in (("앞", -1), ("뒤", 1)):
            path = _sibling(site.path, step)
            if path in tables:
                target, kind, why = path, "table", "%s 블록이 표" % side
                break
            neighbour = paragraphs.get(path)
            if neighbour is None:
                continue
            # 차트를 그림보다 먼저 본다. 차트는 `w:drawing` 안에 있지만
            # `ir0.Chart` 로 따로 담기므로 둘이 겹치지 않는다. 순서를 둔 것은
            # 한 문단이 둘을 함께 담는 경우를 위한 것이고, 이 코퍼스에는 없다.
            for holds, label, what in ((ir0.Chart, "chart", "차트"),
                                       (ir0.Drawing, "figure", "이미지")):
                if _holds(neighbour.para, holds):
                    target, kind, why = path, label, "%s 문단이 %s" % (side, what)
                    break
            if target:
                break
        text = site.text.strip()
        found.append(CaptionLabel(path=site.path, target=target, kind=kind,
                                  source="declared", evidence=why,
                                  text=text, number=number_of(text)))
    return tuple(found)


# ── D7b — 패턴 귀속 ────────────────────────────────────────────────────

# **측정 때 쓴 집합 그대로다. 넓히지 않는다.** 넓히면 그 순간부터 낱말 목록이
# 자라고, 자란 만큼을 반증할 오라클이 없다.
#
# `도`·`사진` 은 이 코퍼스에서 **0 건**이다. 그래도 빼지 않는다 — 측정에
# 쓴 집합을 사후에 좁히면 측정값(13 건, 오탐 0)이 그 집합에 대한 값이
# 아니게 된다.
_PATTERN = re.compile(r"^\s*(표|그림|Table|Figure|도|사진)\s*\d")

# **같은 접두어 집합**으로 번호만 더 포획한다. 낱말을 늘리지 않는다 —
# `_PATTERN` 이 이미 맞히는 숫자를 괄호로 감싼 것뿐이다.
#
#     표 6. 점검 구분 및 내용      →  6
#     그림 2-1. 하중-변형 곡선     →  2-1
#     <표 1> 하우징 주요 치수      →  (없음) — `<` 로 시작해 접두어에 안 맞는다
#
# 못 뽑으면 **빈 문자열로 둔다.** 넓히면 그 순간부터 낱말 목록이 자라고,
# 자란 만큼을 반증할 오라클이 없다.
_NUMBER = re.compile(
    r"^\s*(?:표|그림|Table|Figure|도|사진)\s*(\d+(?:[-.]\d+)*)")


def number_of(text: str) -> str:
    """캡션 글자에서 번호를 뽑는다. **판정이 아니다** — 값을 나르기만 한다."""
    found = _NUMBER.match(text)
    return found.group(1) if found else ""

# 접두어 → 대상의 종류. **글자에서 종류를 읽는 것이 D7b 의 성격**이다
# (D7a 는 구조에서 읽는다). 그래서 provenance 가 `heuristic` 이다.
_TABLE_WORDS = ("표", "Table")

# 셀 경로의 마지막 칸 — `body[44].r1c0` → (`body[44]`, 1, 0)
_CELL = re.compile(r"^(.*)\.r(\d+)c(\d+)$")

# 이 규칙이 **어느 픽스처를 보고 만들어졌는가.**
#
# 과적합 노출을 숨기지 않고 적는다. 규칙이 늘면 여기도 늘고, 한 픽스처가 여러
# 규칙의 근거로 올라오면 그것이 **보인다** — 그때가 일반 규칙이 아니라 그
# 픽스처의 사본을 쓰고 있다는 신호다.
#
# `04_check/captions.py` 가 채점할 때 함께 출력한다. 적어 두기만 하고 아무도
# 읽지 않으면 적은 의미가 없다.
TUNED_ON = {
    # 격자 안의 캡션이 그림과 **다른 셀**에 있는 경우. 같은 열 바로 위 셀만
    # 본다 — 그 밖의 거리와 방향은 넣지 않는다.
    "grid_column_above": ("L1_naive_spec body[44]",),
    # 앞뒤 양쪽에 같은 종류의 후보가 있는 경우. 같은 문서 안의 관례로 방향을
    # 정한다.
    "caption_direction_convention": ("L1_naive_spec body[56]",),
}

# 대상의 종류 → 캡션 **계열**. 관례는 계열마다 따로 센다 — 한 문서가 표는
# 위에, 그림은 아래에 캡션을 다는 경우가 실제로 있다 (`L1_spec02`).
_FAMILY = {"table": "표 계열", "figure": "그림 계열", "chart": "그림 계열"}


def _order(path: str) -> Tuple[int, ...]:
    """문서 순서를 가르는 키. 경로의 숫자 열이다."""
    return tuple(int(x) for x in re.findall(r"\d+", path))


def _direction(caption: str, target: str) -> str:
    """캡션이 대상 **뒤**인가 앞인가."""
    return "after" if _order(caption) > _order(target) else "before"


def _expects_table(text: str) -> bool:
    found = _PATTERN.match(text)
    return bool(found) and found.group(1) in _TABLE_WORDS


def _declared(site: Site) -> bool:
    """역할이 **선언된** 문단인가 — 캡션 스타일이거나 제목 선언.

    `headings.declared_tier` 를 쓰지만 **라벨을 읽지 않는다.** IR₀ 의
    `outlineLvl` 과 `w:name` 만 보는 순수 함수이므로 패스 의존이 생기지
    않는다 (`pipeline.DEPENDS` 에 `D3 ≺ D7b` 를 적지 않는 근거).

    추론으로 붙은 제목은 여기서 걸러내지 않는다 — 선언이 아니기 때문이다.
    한 자리에 둘이 붙으면 `refined` 의 우선순위(heading > caption)가 가른다.
    그 우선순위의 예외(D-153)는 `over_heading` 이 짝을 내고
    `refined.build` 가 정한다.
    """
    return (site.para.style.key == _CAPTION
            or _headings.declared_tier(site) is not None)


def _neighbour(path: str, step: int, paragraphs, tables):
    """`step` 방향의 **인접 블록**. 빈 문단만 건너뛴다.

    `artifact/empty`(인라인이 없는 문단)는 자리를 차지할 뿐 블록이 아니므로
    건너뛴다. **거리 기준을 쓰지 않는다** — 몇 칸까지 볼지는 임계값이고,
    그것을 떠받칠 데이터가 없다. 빈 문단이 아닌 것을 만나면 거기서 멈춘다.
    """
    here = _sibling(path, step)
    while True:
        if here in tables:
            return here, "table"
        site = paragraphs.get(here)
        if site is None:
            return "", ""
        if site.para.inlines:
            break
        here = _sibling(here, step)
    for holds, label in ((ir0.Chart, "chart"), (ir0.Drawing, "figure")):
        if _holds(site.para, holds):
            return here, label
    return here, "text"


def _column_above(path: str, sites, grids) -> Tuple[str, str]:
    """**격자 안에서만** — 같은 열 바로 위 셀의 그림.

    배치용 격자는 그림과 캡션을 **다른 셀**에 나눠 담는다. 실측
    `L1_naive_spec body[44]` 가 2×2 이고 윗줄이 그림, 아랫줄이 캡션이다.
    형제 경로로는 닿지 않는다 — 캡션이 자기 셀의 유일한 문단이다.

    범위를 셋으로 **좁혀서** 연다. 넓히면 임계값이 된다.

        `table/grid` 라벨이 붙은 표 안의 셀만    배치용이라는 선언이 먼저 있어야
        같은 열, **바로 위** 한 칸만            거리를 세지 않는다
        같은 셀에 후보가 없을 때만              있으면 그쪽이 이긴다

    옆 셀도, 두 칸 위도, 아래도 보지 않는다. `TUNED_ON` 에 이 규칙이 어느
    픽스처를 보고 만들어졌는지 적어 두었다.
    """
    cell, _ = _INDEX.match(path).groups() if _INDEX.match(path) else ("", "")
    found = _CELL.match(cell)
    if not found:
        return "", ""
    table, row, col = found.group(1), int(found.group(2)), int(found.group(3))
    if table not in grids or row == 0:
        return "", ""
    above = "%s.r%dc%d" % (table, row - 1, col)
    hit = ("", "")
    for site in sites:
        if _INDEX.match(site.path).group(1) != above:
            continue
        for holds, label in ((ir0.Chart, "chart"), (ir0.Drawing, "figure")):
            if _holds(site.para, holds):
                hit = (site.path, label)       # 읽기 순서로 **가장 가까운** 것
    return hit


def convention(declared, resolved) -> dict:
    """같은 문서 안의 **캡션 방향 관례**. 계열마다 따로 센다.

    근거로 쓰는 간선은 둘뿐이다.

        D7a 선언 캡션            스타일이 역할을 말한 자리
        후보가 하나뿐이던 D7b 간선  모호하지 않았던 자리

    **양쪽 후보 간선은 근거에서 뺀다** — 지금 정하려는 것이 바로 그 자리이고,
    넣으면 자기 자신을 근거로 쓰게 된다.

    한 계열의 근거가 **전부** `after` 면 `after`, **전부** `before` 면
    `before`, 섞이거나 없으면 빈 문자열(⊥)이다. 다수결을 쓰지 않는다 — 비율에
    문턱을 두는 순간 임계값이 생긴다.

    > **다중 대상 간선은 빼지 못한다.** `표 4 및 표 5` 가 표 둘을 가리킨다는
    > 것은 **정답지에서만** 나온다. 제품이 보면 후보가 하나뿐인 평범한
    > 간선이고, 글자에서 번호 둘을 읽어내려면 새 낱말 규칙이 필요하다.
    > 실측상 판정은 바뀌지 않는다 — 넣어도 빼도 `L1_naive` 표 계열은 ⊥ 다.
    """
    seen = collections.defaultdict(list)
    for item in declared:
        if item.target and item.kind in _FAMILY:
            seen[_FAMILY[item.kind]].append(_direction(item.path, item.target))
    for path, target, kind in resolved:
        if kind in _FAMILY:
            seen[_FAMILY[kind]].append(_direction(path, target))
    found = {}
    for family, ways in seen.items():
        found[family] = (ways[0], len(ways)) if len(set(ways)) == 1 else ("", 0)
    return found


def pattern(sites: Tuple[Site, ...], tsites: Tuple[TableSite, ...],
            tables_labels=(), declared=()) -> Tuple[CaptionLabel, ...]:
    """글자 패턴으로 캡션을 찾는다. **추론이다.**

    대상: 역할이 선언되지 않았고 `_PATTERN` 에 맞는 문단. 실측 13 건.

    귀속은 **접두어 종류가 맞는 인접 블록**이다.

        표 · Table              →  ir0.Table
        그림 · Figure · 도 · 사진  →  ir0.Drawing | ir0.Chart

    **앞뒤를 대칭으로 본다.** D7a 가 앞을 먼저 보는 것은 선언 캡션 20 개 중
    19 개가 대상 아래에 있다는 실측이 있어서다. D7b 에는 그런 실측이 없으므로
    한쪽을 먼저 보면 근거 없는 편향이 된다. 그래서:

        후보가 정확히 하나   →  간선을 만든다
        양쪽 다 후보        →  **같은 문서의 관례**로 방향을 고른다
                            관례가 ⊥ 면 간선 없음. 진단으로 보고
        후보 없음           →  **격자면 같은 열 바로 위 셀**(`_column_above`)
                            그래도 없으면 간선 없음. 진단으로 보고

    모호한 자리를 **문서 밖의 추측으로 메우지 않는다.** 관례는 그 문서가 스스로
    말한 것이고, 말한 적이 없으면(⊥) 비워 둔다.

    두 단계로 돈다. 관례를 세려면 모호하지 않은 간선이 먼저 다 나와야 한다.

    `tables_labels` 가 D1, `declared` 가 D7a 의 결과다. **`D1 ≺ D7b` 와
    `D7 ≺ D7b` 는 진짜 의존**이고 `pipeline.DEPENDS` 에 적는다.
    """
    paragraphs = {site.path: site for site in sites}
    tables = {site.path: site for site in tsites}
    grids = {item.path for item in tables_labels if item.kind == "grid"}

    # 1단계 — 후보를 모은다. 아직 고르지 않는다.
    draft = _draft(sites, paragraphs, tables, grids)

    # 2단계 — 모호하지 않은 간선으로 관례를 센다
    rule = _rule(draft, declared)

    # 3단계 — 라벨을 낸다
    found = []
    for site, text, want, hits in draft:
        where, what, why, count = _choose(hits, want, rule)
        found.append(CaptionLabel(path=site.path, target=where, kind=what,
                                  source="pattern", evidence="패턴 + " + why,
                                  text=text, number=number_of(text),
                                  count=count))
    return tuple(found)


def _hits(site: Site, want, paragraphs, tables, sites, grids):
    """한 문단의 짝 후보 — 종류가 맞는 **인접 블록**. `(경로, 종류, 쪽)` 의 열.

    앞뒤를 대칭으로 보고(`_neighbour`), 둘 다 없으면 격자 같은 열 바로 위
    칸(`_column_above`)까지 본다. `pattern` 과 `over_heading` 이 함께 쓴다 —
    **인접의 뜻은 한 벌이다** (D-153).
    """
    hits = []
    for side, step in (("앞", -1), ("뒤", 1)):
        where, what = _neighbour(site.path, step, paragraphs, tables)
        if where and what in want:
            hits.append((where, what, side))
    if not hits:
        where, what = _column_above(site.path, sites, grids)
        if where and what in want:
            hits.append((where, what, "격자 같은 열 위"))
    return hits


def _draft(sites, paragraphs, tables, grids):
    """D7b 의 후보와 그 짝 후보 — `(문단, 글자, 바라는 종류, 후보)` 의 열."""
    draft = []
    for site in sites:
        text = site.text.strip()
        if _declared(site) or not _PATTERN.match(text):
            continue
        want = ("table",) if _expects_table(text) else ("figure", "chart")
        draft.append((site, text, want,
                      _hits(site, want, paragraphs, tables, sites, grids)))
    return draft


def _rule(draft, declared) -> dict:
    """D7b 후보 가운데 **모호하지 않은** 간선으로 센 관례 (`convention`)."""
    return convention(declared, [(site.path, hits[0][0], hits[0][1])
                                 for site, _, _, hits in draft
                                 if len(hits) == 1])


def _choose(hits, want, rule):
    """후보에서 짝을 고른다 — `(대상, 종류, 근거, 증거 수)`.

        후보가 정확히 하나   →  그것
        양쪽 다 후보        →  같은 문서의 관례로 방향을 고른다. ⊥ 면 없음
        후보 없음           →  없음
    """
    count = 2
    if len(hits) == 1:
        where, what, side = hits[0]
        return where, what, "%s 블록이 %s" % (side, what), count
    if len(hits) > 1:
        family = _FAMILY["table" if want == ("table",) else "figure"]
        way, basis = rule.get(family, ("", 0))
        # `after` = 캡션이 대상 **뒤**다. 그러면 대상은 캡션 **앞**에 있다.
        pick = {"after": "앞", "before": "뒤"}.get(way, "")
        chosen = next((h for h in hits if h[2] == pick), None)
        if chosen is None:
            return "", want[0], "앞뒤 양쪽이 후보, 관례 ⊥", count
        where, what, side = chosen
        return (where, what, "양쪽 후보, 관례 %s(근거 %d건) → %s"
                % (way, basis, side), count + basis)
    # **종류는 접두어가 말한다.** 대상을 못 찾았어도 `표` 인지 `그림`
    # 인지는 안다 — D7b 의 성격이 그것이다(D7a 는 구조에서 읽는다).
    # 비우면 Emitter 가 표 캡션을 그림 서식으로 낸다 (실측
    # `sample body[18]` 의 `Table 2` 가 기울임으로 나왔다).
    return "", want[0], "인접 후보 없음", count


# ── D-153 — 캡션이 제목 선언보다 우선한다 ─────────────────────────────

# 캡션 꼴. **사용자가 정한 여섯 낱말 + 숫자**이고 대소문자(키릴 포함)를
# 가리지 않는다 (D-153). `_PATTERN` 과 따로 둔다 — `_PATTERN` 은 D7b 가
# 측정 때 쓴 집합이라 넓히지 않는다(위). 이 꼴의 짝을 쓰는 곳은 **제목
# 라벨이 붙은 문단**뿐이고 정하는 곳은 `refined.build` 하나다.
_OVER = re.compile(r"^\s*(그림|표|figure|table|рисунок|таблица)\s*\d",
                   re.IGNORECASE)
# 여섯 낱말 가운데 표를 가리키는 것. `casefold` 한 글자로 견준다
_OVER_TABLE = ("표", "table", "таблица")


def over_heading(sites: Tuple[Site, ...], tsites: Tuple[TableSite, ...],
                 tables_labels=(), declared=()) -> Tuple[CaptionLabel, ...]:
    """D-153 의 **짝** — 캡션 꼴 문단이 캡션이라면 붙을 그림 · 표.

    대상은 `_OVER` 에 맞는 문단 전부다. 그 문단이 제목인지는 이 패스가
    모른다(제목 판정은 D3 이다) — **짝을 낼 뿐 이기는지는 정하지 않는다.**
    제목 라벨과 만나 캡션이 이기는지, 그 짝을 다른 캡션이 다투는지는
    `refined.build` 한 곳이 정한다.

    짝짓기는 **D7b 그대로**다 (`_hits` · `_choose`) — 빈 문단만 건너뛰는
    인접 블록, 종류는 낱말이 말한다, 양쪽이면 같은 문서의 관례, 없으면
    격자 같은 열 바로 위 칸. 관례도 `pattern` 과 **같은 근거**로 센다 — 이
    짝은 관례의 근거에 넣지 않는다. 넣으면 다른 캡션의 방향이 이 결정에
    따라 흔들린다.

    짝이 없으면 내지 않는다 — 짝 없는 캡션 꼴 제목은 제목으로 남는다.
    """
    paragraphs = {site.path: site for site in sites}
    tables = {site.path: site for site in tsites}
    grids = {item.path for item in tables_labels if item.kind == "grid"}
    rule = _rule(_draft(sites, paragraphs, tables, grids), declared)
    found = []
    for site in sites:
        text = site.text.strip()
        hit = _OVER.match(text)
        if not hit:
            continue
        want = (("table",) if hit.group(1).casefold() in _OVER_TABLE
                else ("figure", "chart"))
        where, what, why, count = _choose(
            _hits(site, want, paragraphs, tables, sites, grids), want, rule)
        if where:
            found.append(CaptionLabel(path=site.path, target=where,
                                      kind=what, source="over",
                                      evidence="캡션 꼴 + " + why, text=text,
                                      number=number_of(text), count=count))
    return tuple(found)
