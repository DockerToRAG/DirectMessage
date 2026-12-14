# -*- coding: utf-8 -*-
"""Q-124 — 높이 추정기의 갈래마다 **그 갈래만 고친 변형**과 지표 M1~M4 (F-97).

측정 전용이다. 제품 · 검사기 · 정답지를 바꾸지 않는다. 제품은 `--src` 로 받은
**사본**(`git archive <커밋> 03_src`)에서 import 하고, 변형은 이 도구 안에서
사본의 `heights` 함수를 **메모리에서만** 바꿔 끼운다. 끝나면 되돌린다. 결과에는
사본의 자리가 아니라 `--tree`(묶음 해시)를 적는다.

    python3 -B q124_ablate.py --src <사본/03_src> --tree <묶음 해시> \\
        [--history <역사 목록>] <452 목록> <325 목록> <출력 .txt>
    python3 -B q124_ablate.py --src <사본/03_src> --tree <해시> --m1-only \\
        <목록> [<목록> ...]

목록은 저장소 뿌리에서 본 **상대 경로**를 한 줄에 하나씩 적은 파일이다 —
저장소 뿌리에서 돌린다. 문서 순서는 NFC 로 맞춘 경로의 정렬이다(macOS 작업
트리의 NFD 이름이 순서를 흔들지 않게). `--history` 는 줄마다
`라벨<TAB>커밋<TAB>그 커밋의 03_src 사본 자리<TAB>묶음 해시` 이고, 줄마다 이
도구를 `--m1-only` 로 다시 불러 기준 M1 을 낸다 — 결과에는 라벨 · 커밋 ·
묶음 해시만 적는다.

## 바꿔 끼우는 것 — `refine` 은 사본 그대로 부른다

`heights.frames` · `line_height` · `para_height` · `table_height` ·
`text_width` · `_indent` · `heights` 를 이 도구의 함수로 바꾼다. 모든 갈래를 끄면 그 함수들은
제품과 **같은 식**이다 — 자체 점검 ① 이 블록마다의 높이를 제품과 견준다.
`pages.label` · `pages.refine` · `heights.block_height` 는 사본의 것을 그대로
부르고, `heights.heights` 는 사본의 것을 감싸기만 한다(㉧ 이 꺼져 있으면
그대로). `q111_pages.py` 의 `refine` 재구현은 쓰지 않는다 — Q-112 뒤 제품과
어긋난다. 선언은 `q124_decls.py` 가 원문에서 읽는다.

## 갈래 (카드 Q-124 의 닫힌 목록)

    ㉠    줄 간격 — `line`·`lineRule` 을 문단 직접 > 문단 스타일 사슬 > 표 스타일
          사슬(표 안 문단) > docDefaults 로 읽는다. 표 안 문단의 스타일이 기본
          문단 스타일이면 표 스타일을 그보다 앞에 둔다(W). ㉠(E) 는 언제나 문단
          스타일이 앞이다 — 정의가 갈리는 자리(`q124_decls` 머리말)
    ㉡    앞뒤 간격 — `before`·`after` 를 같은 사슬로 읽는다. ㉡(E) 는 ㉠(E) 와
          같은 순서
    ㉢    문서 격자 — 절의 `docGrid@type ∈ {lines, linesAndChars}` 이고
          `linePitch > 0` 이면, `lineRule` 이 `exact` 가 아닌 문단의 줄 높이를
          `ceil(줄 높이 ÷ linePitch) × linePitch` 로 올린다. 실효 `snapToGrid`
          가 꺼진 문단은 뺀다
    ㉢′   (정의가 갈리는 자리) 같은 조건에서 `auto`(선언 없음 포함)는
          `ceil(한 줄 ÷ linePitch) × linePitch × (line ÷ 240)` — 격자 한 칸에
          배수를 곱한다. `atLeast` 는 ㉢ 와 같고 `exact` 는 그대로
    ㉣-1  `trHeight` 가 `hRule="exact"` 가 아니면 `max(선언, 내용)`
    ㉣-2  칸 여백 — 칸 폭에서 좌우 여백을 깎고 위아래 여백을 더한다
          (칸 `tcMar` > 표 `tblCellMar` > 표 스타일 사슬 > 기본 표 스타일)
    ㉣    ㉣-1 + ㉣-2
    ㉤-1  하이퍼링크 · 인라인 `Sdt` 안 글자를 폭에 넣는다 (F-96)
    ㉤-2  들여쓰기 `left`·`right` 를 문단 직접 > 번호 정의 > 문단 스타일 사슬 >
          표 스타일 사슬 > docDefaults 로 읽는다. ㉤-2′ 은 번호와 문단 스타일의
          순서를 바꾼 것(정의가 갈리는 자리 — `q124_decls` 머리말)
    ㉤    ㉤-1 + ㉤-2
    ㉥    `auto`(선언 없음 포함)의 한 줄 = 글자 크기 × k, k ∈ {1.0 · 1.15 · 1.2 ·
          1.3}. **상수가 필요한 갈래다 — 값을 고르지 않는다.** ㉠~㉤ 을 모두 고친
          뒤에도 남는 모자람을 보는 눈금이다
    전부  ㉠ ㉡ ㉢ ㉣ ㉤ (㉠㉡ 는 W · ㉢ 는 카드 글자 그대로의 `snap` · ㉤-2 는
          A 순서). 전부(E) 는 ㉠㉡ 만 E 로 바꾼 것

**그 밖**(카드 목록 밖에서 찾은 것 — 따로 적는다)

    ㉦    `lineRule="atLeast"` 를 **최소값**으로 — `max(line, 한 줄)`. 제품은
          `exact` 와 같이 `line` 을 그대로 쓴다(`line="0"` 이면 1 twip)
    ㉧    다단 절(`w:cols@num ≥ 2` — IR₀ `Section.columns`)의 최상위 블록 높이를
          단 수로 나눈다(올림). 제품은 단 폭으로 줄 수를 세고(D-34) 그 높이를
          한 단짜리 쪽에 쌓는다 — 한 쪽에 단 수만큼 들어가는 것을 세지 않는다.
          `heights.heights` 를 감싸 나눈다(안쪽 높이 함수는 그대로)
    ㉨    채우기 — 넘치는 블록을 다음 쪽으로 **밀지 않고** 그 블록 안에서
          넘긴다(블록 머리 경계를 만들지 않고 블록 안 경계만). 제품
          `refine` 은 "블록은 시작한 쪽에 속한다 — 넘치면 다음 쪽으로 민다"
          여서 넘친 블록 앞의 빈자리를 버린다. 높이가 아니라 쪽 수를 내는
          길이므로 M2 · M3 · M4 에만 걸린다(이 도구의 채우기 고리로 잰다)

## 지표 (변형마다 같은 표)

    M1  채움 비율 — `q111_holdout.py` 머리말의 정의 그대로. 집합 V 의 캐시 머리
        경계 `j`(`source == "cached"` · 블록 ≥ 1)마다, 앞 머리부터 `j` 앞까지의
        추정 높이 합을 `j−1` 블록 쪽의 `H` 로 나눈 `lo` 와 `j` 를 더한 `hi`.
        넘친다 `lo > 1` · 맞다 `lo ≤ 1 < hi` · 모자란다 `hi ≤ 1`. 구간 안에 블록
        안 경계가 있으면 건너뛴다. 중위는 `lo` 와 `hi` 를 둘 다 낸다 — Q-111 은
        `lo` 를, 카드는 `hi` 를 적었다(정의가 갈리는 자리). 중위의 셈은
        `q111_holdout` 과 같다 — 정렬한 열의 `n // 2` 번째
    M2  캐시를 가린 쪽 수 − `<Pages>` (V). 캐시 신호(`("cached", …)`)를
        `pages._signals` 에서 걸러 낸 뒤 사본의 `label` · `refine` 을 돈다 —
        선언 경계는 남는다
    M3  캐시 없는 문서의 추정 쪽 수 − `<Pages>` (N) — 사본의 `refine`
    M4  `au_gov/dtf_annual_2024-25`: 캐시를 가리고 추정한 쪽 수와, 블록 번호로
        잰 문서 진행 10% 지점마다 (추정 쪽 번호 − P₀ 쪽 번호).
        `au_gov/dgs_annual_2024-25`: 인쇄 목차(`body[41..67]` 의 `제목\\t쪽` 21
        항목 · 앞붙이 3쪽 → 기대 = 인쇄 + 3)와의 오차. 추정은 **마지막 캐시
        뒤만**(Q-123 · D-156 의 규칙 — 마지막 캐시 경계가 머리면 그 블록부터,
        블록 안이면 다음 블록부터 누적 0). 그 규칙은 base 제품에 없으므로 채우기
        고리를 이 도구에 옮겨 적었고, 자체 점검 ④ 가 시작 0 에서 제품 `refine`
        과 같은 쪽 라벨을 내는지 본다

**좋아짐 · 나빠짐은 기준 변형과 견준 문서 수다.** M2 · M3 은 `|오차|` 가 줄면
좋아짐, 늘면 나빠짐. M1 은 경계마다 맞음 띠까지의 거리(넘침 `lo−1` · 모자람
`1−hi` · 맞음 0)를 문서마다 더해 견준다(경계 수로도 낸다).

## 집합

    캐시 문서   경계 어디든 원천에 캐시(`pages._has_cache`) — 제품이 추정하지 않는 문서
      C2        그 가운데 머리 캐시(`Verdict.cached`) > 0
      C1        머리 캐시 0 (블록 안 · 선언과 겹친 캐시뿐)
    캐시 없음   `Verdict.provenance == "estimated"` — 제품이 추정하는 문서. Q-111 의
                "캐시 없음"(`cached == 0`)은 C1 을 넣었다 — Q-112 뒤 제품이 C1 을
                캐시 문서로 읽으므로 여기서는 뺀다
    신선        app.xml `<Characters>` 와 우리 글자 셈(본문 문단의 공백 아닌 글자 —
                `q111_pages.our_chars`)이 `|차| ≤ 5% × max(둘)`
                (`q111_report.fresh`)
    V           C2 ∧ `<Pages>` ∧ P₀ 쪽 수 = `<Pages>` (M1 · M2 참고) ·
                V 신선 = V ∧ 신선 (M2 결론)
    N           캐시 없음 ∧ 쪽 기하 ∧ `<Pages>` ∧ 신선 (M3 결론 — 카드의 정의)
    N 신호      캐시 없음 ∧ 쪽 기하 ∧ Q-111 의 신호(신선한 `<Pages>` 와 머리말 ·
                꼬리말 `NUMPAGES` 결과의 집합)가 하나 — 오차는 그 값과 (정의가
                갈리는 자리 · `q111_report.signal`)
    N 관문 없음 캐시 없음 ∧ 쪽 기하 ∧ `<Pages>` (참고)
    한글 문서   본문 글자의 30% 이상이 한글 음절
    다단 없는 V V 가운데 `Section.columns ≥ 2` 인 절이 없는 문서 (그 밖 ㉧ 의
                몫을 가려 보는 곁 집합)

## 자체 점검

① 모든 갈래를 끈 바꿔 끼운 함수의 블록 높이 = 제품 `heights.heights`
(변환된 문서 전부) · ② 기준 변형의 추정 쪽 수 = 제품 `pipeline.run` 의
`verdict.pages` (캐시 없는 문서 전부) · ③ 캐시를 가린 길(M2)의 쪽 수 = 제품
(캐시 없는 문서 — 가릴 것이 없다) · ④ 이 도구의 채우기 고리(M4 dgs 꼬리 · ㉨)를
시작 0 · 밀기로 돌린 쪽 라벨 = 제품 `pages1` (캐시 없는 문서) · ⑤ 격자
배정(`q124_decls.section_of`) = 제품 `frames` (절 기하가 같은 절을 고르는가).

## 한 방향만 세는 칸

없다 — M1 은 넘친다 · 맞다 · 모자란다를, M2 · M3 은 많게 · 적게 · 같음과 부호
있는 합 · 절대 합을, 좋아짐 · 나빠짐 · 같음을 모두 낸다. **M4 의 dgs 는 목차
21항목만 본다** — 목차에 없는 자리의 쪽 번호는 재지 않는다.

## 결정성

경로는 NFC 정렬 · `set` 순회를 출력에 쓰지 않는다 · 같은 명령 2회에서 결과
파일이 바이트로 같다.
"""

import sys

from q111_common import take_src

SRC, TREE, ARGV = take_src(sys.argv)

import collections  # noqa: E402
import dataclasses  # noqa: E402
import math  # noqa: E402
import os  # noqa: E402
import subprocess  # noqa: E402
import unicodedata  # noqa: E402
import zipfile  # noqa: E402

import q111_common as C  # noqa: E402

C.check_import(SRC)

from word2md import ir0, parse  # noqa: E402
from word2md.dla import heights as H  # noqa: E402
from word2md.dla import pages as PG  # noqa: E402
from word2md.dla import pipeline as PL  # noqa: E402

import q124_decls as D  # noqa: E402

print("적재: %s" % parse.__file__, file=sys.stderr)

ORDER = ("D0", "P0", "P1")
TOL = 0.05
DTF = "05_external/data/au_gov/dtf_annual_2024-25.docx"
DGS = "05_external/data/au_gov/dgs_annual_2024-25.docx"
# dgs 인쇄 목차 — 본문 블록 범위와 앞붙이 쪽 수 (카드 Q-124 · Q-123)
DGS_TOC = (41, 67)
DGS_TOC_SKIP = (41, 86)        # 목차 두 벌(41–67 · 70–85)을 찾는 자리에서 뺀다
DGS_FRONT = 3

ORIG = {name: getattr(H, name)
        for name in ("frames", "line_height", "para_height", "table_height",
                     "text_width", "_indent", "heights")}
ORIG_SIGNALS = getattr(PG, "_signals", None)


@dataclasses.dataclass(frozen=True)
class Variant:
    name: str
    line: str = ""            # ㉠ "W" · ㉠(E) "E"
    gap: str = ""             # ㉡ "W" · ㉡(E) "E"
    grid: str = ""            # ㉢ "snap" · ㉢′ "mult"
    row: bool = False         # ㉣-1
    pad: bool = False         # ㉣-2
    glyph: bool = False       # ㉤-1
    indent: str = ""          # ㉤-2 "A" · ㉤-2′ "B"
    k: float = 1.0            # ㉥
    atleast: bool = False     # 그 밖 ㉦
    cols: bool = False        # 그 밖 ㉧
    flow: bool = False        # 그 밖 ㉨ (쪽 수를 내는 길만)


ALL = dict(line="W", gap="W", grid="snap", row=True, pad=True, glyph=True,
           indent="A")
ALL_E = dict(ALL, line="E", gap="E")
KS = (1.15, 1.2, 1.3)
VARIANTS = (
    (Variant("기준"),
     Variant("㉠", line="W"),
     Variant("㉠(E)", line="E"),
     Variant("㉡", gap="W"),
     Variant("㉡(E)", gap="E"),
     Variant("㉢", grid="snap"),
     Variant("㉢′", grid="mult"),
     Variant("㉣", row=True, pad=True),
     Variant("㉣-1", row=True),
     Variant("㉣-2", pad=True),
     Variant("㉤", glyph=True, indent="A"),
     Variant("㉤-1", glyph=True),
     Variant("㉤-2", indent="A"),
     Variant("㉤-2′", indent="B"),
     Variant("㉠㉡", line="W", gap="W"),
     Variant("㉠㉡㉢", line="W", gap="W", grid="snap"),
     Variant("㉠㉡㉢㉣", line="W", gap="W", grid="snap", row=True, pad=True),
     Variant("전부", **ALL),
     Variant("전부(E)", **ALL_E))
    + tuple(Variant("전부 k%s" % k, k=k, **ALL) for k in KS)
    + (Variant("㉦", atleast=True),
       Variant("㉧", cols=True),
       Variant("㉨", flow=True),
       Variant("전부+㉦", atleast=True, **ALL),
       Variant("전부+㉧", cols=True, **ALL),
       Variant("전부+㉦㉧", atleast=True, cols=True, **ALL))
    + tuple(Variant("전부+㉦㉧ k%s" % k, k=k, atleast=True, cols=True, **ALL)
            for k in KS)
    + (Variant("전부+㉧㉨", cols=True, flow=True, **ALL),
       Variant("전부+㉦㉧㉨", atleast=True, cols=True, flow=True, **ALL))
    + tuple(Variant("전부+㉦㉧㉨ k%s" % k, k=k, atleast=True, cols=True,
                    flow=True, **ALL) for k in KS))
BASE = VARIANTS[0]
SINGLES = ("㉠", "㉠(E)", "㉡", "㉡(E)", "㉢", "㉢′", "㉣", "㉣-1", "㉣-2",
           "㉤", "㉤-1", "㉤-2", "㉤-2′")
CUMULATIVE = ("기준", "㉠", "㉠㉡", "㉠㉡㉢", "㉠㉡㉢㉣", "전부", "전부(E)")
K_ROWS = ("전부",) + tuple("전부 k%s" % k for k in KS)
OTHER_M1 = ("기준", "㉦", "㉧", "전부", "전부+㉦", "전부+㉧", "전부+㉦㉧") + tuple(
    "전부+㉦㉧ k%s" % k for k in KS)
OTHER_PAGES = OTHER_M1[:3] + ("㉨",) + OTHER_M1[3:] + (
    "전부+㉧㉨", "전부+㉦㉧㉨") + tuple("전부+㉦㉧㉨ k%s" % k for k in KS)
SUMMARY = SINGLES + ("㉦", "㉧", "㉨")
NARROW = ("기준", "㉠", "㉡", "㉢", "㉣", "㉤", "전부") + tuple(
    "전부 k%s" % k for k in KS)


# ── 바꿔 끼우는 함수 ────────────────────────────────────────────────────


class State(object):
    variant = BASE
    info = {}         # id(문단) → q124_decls.ParaDecl
    tinfo = {}        # id(표) → {쪽: (twip, 출처, 종류)}
    pitch = {}        # 블록 번호 → linePitch (줄 격자 절만)


@dataclasses.dataclass(frozen=True)
class GFrame(H.Frame):
    """`Frame` 에 절의 줄 격자 `linePitch` 를 더한 것. 0 이면 격자 없음."""

    pitch: int = 0


def frames_v(doc):
    got = ORIG["frames"](doc)
    if not State.variant.grid:
        return got
    return {index: GFrame(height=f.height, width=f.width, columns=f.columns,
                          usable=f.usable, pitch=State.pitch.get(index, 0))
            for index, f in got.items()}


def line_decl(para):
    """변형이 보는 `(line, lineRule)`. ㉠ 이 꺼져 있으면 제품처럼 문단 직접만."""
    if State.variant.line:
        decl = State.info[id(para)]
        value, rule, _ = decl.line if State.variant.line == "W" else \
            decl.line_e
        return value, rule
    spacing = para.props.get("pPr/spacing")
    line = H._attr(spacing, "line")
    rule = H._attr(spacing, "lineRule") or "auto"
    if line is None:
        return None, rule
    try:
        return int(line), rule
    except ValueError:
        return None, rule


def line_height_v(para, sz_half):
    single = int(sz_half / 2 * H.PT * State.variant.k)
    value, rule = line_decl(para)
    if value is None:
        return max(single, 1)
    if rule in ("exact", "atLeast"):
        if rule == "atLeast" and State.variant.atleast:
            return max(value, single, 1)
        return max(value, 1)
    return max(int(single * value / H.LINE_UNIT), 1)


def para_height_v(para, box, scale):
    variant = State.variant
    usable = max(box.width - H._indent(para), 1)
    lines = max(1, math.ceil(H.text_width(para, scale) / usable))
    size = H._size(para, scale)
    tall = H.line_height(para, size)
    pitch = getattr(box, "pitch", 0)
    if variant.grid and pitch > 0 and State.info[id(para)].snap[0]:
        value, rule = line_decl(para)
        if rule != "exact" or value is None:
            if variant.grid == "mult" and (value is None or rule == "auto"):
                single = max(int(size / 2 * H.PT * variant.k), 1)
                factor = (value / float(H.LINE_UNIT) if value is not None
                          else 1.0)
                tall = max(int(math.ceil(single / float(pitch)) * pitch
                               * factor), 1)
            else:
                tall = int(math.ceil(tall / float(pitch))) * pitch
    if variant.gap:
        decl = State.info[id(para)]
        before, after = ((decl.before, decl.after) if variant.gap == "W"
                         else (decl.before_e, decl.after_e))
        gap = max(before[0] or 0, 0) + max(after[0] or 0, 0)
    else:
        spacing = para.props.get("pPr/spacing")
        gap = max(H._int(spacing, "before", 0), 0) + max(
            H._int(spacing, "after", 0), 0)
    return lines * tall + gap + H.picture_height(para)


def runs_of(inlines):
    """`ir0.text_of` 와 같은 길로 글자를 가진 런 — 하이퍼링크 · 인라인 `Sdt` 안."""
    for item in inlines:
        if isinstance(item, ir0.Run):
            yield item
        elif isinstance(item, ir0.Hyperlink):
            for inner in item.children:
                if isinstance(inner, ir0.Run):
                    yield inner
        elif isinstance(item, ir0.Sdt):
            for block in item.blocks:
                if isinstance(block, ir0.Paragraph):
                    for inner in runs_of(block.inlines):
                        yield inner


def text_width_v(para, scale):
    total = 0.0
    for item in runs_of(para.inlines):
        single = H._size(para, scale, item) / 2 * H.PT
        for ch in item.text:
            if ch == "\t":
                continue
            total += single * H.em_ratio(ch, scale.ambiguous)
    return total


def indent_v(para):
    decl = State.info[id(para)]
    (left, _), (right, _) = (decl.ind_a if State.variant.indent == "A"
                             else decl.ind_b)
    return max(left or 0, 0) + max(right or 0, 0)


def cell_margins(table, cell):
    base = State.tinfo[id(table)]
    own = D.margins_from_prop(cell.props.get("tcPr/tcMar"))
    out = {}
    for side in D.SIDES:
        if side in own:
            out[side] = own[side][0]
        elif side in base:
            out[side] = base[side][0]
        else:
            out[side] = 0
    return out


def table_height_v(table, box, scale):
    variant = State.variant
    total = 0
    grid = [length.value for length in table.grid]
    for row in table.rows:
        prop = row.props.get("trPr/trHeight")
        told = max(H._int(prop, "val", 0), 0)
        rule = H._attr(prop, "hRule") or ""
        if told and not (variant.row and rule != "exact"):
            total += told
            continue
        tallest = 0
        at = 0
        for cell in row.cells:
            span = max(cell.grid_span, 1)
            if grid:
                wide = sum(grid[at:at + span]) or box.width
            else:
                wide = max(box.width // max(len(row.cells), 1), 1)
            at += span
            pad = 0
            if variant.pad:
                got = cell_margins(table, cell)
                wide -= got["left"] + got["right"]
                pad = got["top"] + got["bottom"]
            inner = dataclasses.replace(box, width=max(wide, 1))
            tallest = max(tallest, H.block_height(cell.blocks, inner, scale)
                          + pad)
        if told:
            tallest = max(told, tallest)
        total += tallest
    return total


def heights_v(doc, scale):
    """㉧ 이 켜져 있으면 다단 절 블록의 높이를 단 수로 나눈다(올림)."""
    got = ORIG["heights"](doc, scale)
    if not State.variant.cols:
        return got
    box = ORIG["frames"](doc)
    return [-(-tall // box[i].columns) if i in box and box[i].columns > 1
            else tall for i, tall in enumerate(got)]


def install(variant):
    State.variant = variant
    H.frames = frames_v
    H.heights = heights_v
    H.line_height = line_height_v
    H.para_height = para_height_v
    H.table_height = table_height_v
    H.text_width = text_width_v if variant.glyph else ORIG["text_width"]
    H._indent = indent_v if variant.indent else ORIG["_indent"]


def restore():
    State.variant = BASE
    for name, func in ORIG.items():
        setattr(H, name, func)


def run_variant(variant, func, *args):
    install(variant)
    try:
        return func(*args)
    finally:
        restore()


# ── 쪽 수를 내는 길 ─────────────────────────────────────────────────────


def blk(bound):
    return int(bound.block[len("body["):-1])


def signals_nocache(doc):
    """`pages._signals` 에서 캐시 신호를 걸러 낸다 — 선언 경계는 남는다."""
    head, body = ORIG_SIGNALS(doc)
    for table in (head, body):
        for index in table:
            table[index] = [s for s in table[index] if s[0] != "cached"]
    return head, body


def masked_bounds(doc):
    """캐시를 가린 `P₀` 경계 — 선언 경계만 남는다 (M2 · M4 dtf)."""
    PG._signals = signals_nocache
    try:
        _, bounds = PG.label(doc)
    finally:
        PG._signals = ORIG_SIGNALS
    return bounds


def pages_of_labels(labels):
    return max((m.span[1] for m in labels), default=1)


def estimate(doc, bounds, scale, start=None):
    """변형의 추정 `pages1`. ㉨ 이면 이 도구의 흘려 채우기, 아니면 사본 `refine`.

    `start` 를 주면 꼬리 추정(M4 dgs)이라 언제나 이 도구의 채우기다.
    """
    if start is not None or State.variant.flow:
        return tail_labels(doc, bounds, scale, start or 0,
                           State.variant.flow)
    return PG.refine(doc, bounds, scale)[0]


def tail_start(bounds):
    """Q-123 의 꼬리 시작 블록. 마지막 캐시 경계가 머리면 그 블록, 안이면 다음."""
    prefix = PG.CACHE_EVIDENCE + "["
    cache = [b for b in bounds
             if any(piece.startswith(prefix) for piece in b.sources)]
    if not cache:
        return 0
    last = max(cache, key=lambda b: (blk(b), b.inside))
    return blk(last) if last.inside == 0 else blk(last) + 1


def tail_labels(doc, bounds, scale, start, flow=False):
    """`start` 블록부터 캐시 없는 문서와 같은 채우기로 경계를 더한 쪽 라벨.

    채우기와 다시 매기기는 사본 `pages.refine` 의 줄을 옮겼다 — 자체 점검 ④ 가
    `start = 0` 에서 제품과 같은 `pages1` 을 내는지 본다. `flow` 가 참이면
    (그 밖 ㉨) 넘치는 블록을 다음 쪽으로 밀지 않고 그 블록 **안에서** 넘긴다 —
    블록 머리 경계를 만들지 않고 블록 안 경계만 만든다.
    """
    tall = H.heights(doc, scale)
    box = H.frames(doc)
    head = {blk(b) for b in bounds if b.inside == 0}
    usable = all(f.usable for f in box.values()) if box else False
    extra = []
    if usable:
        split = {blk(b) for b in bounds if b.inside}
        filled = 0
        for index in range(start, len(doc.body)):
            limit = box.get(index, H.Frame(height=1, width=1)).height
            if index in head:
                filled = 0
            elif not flow and filled and filled + tall[index] > limit:
                extra.append(PG.Boundary(
                    block="body[%d]" % index, inside=0, page=0,
                    source="estimated", sources=("height",)))
                filled = 0
            filled += tall[index]
            inside = 0
            while filled > limit:
                if index not in split:
                    inside += 1
                    extra.append(PG.Boundary(
                        block="body[%d]" % index, inside=inside, page=0,
                        source="estimated", sources=("height",)))
                filled -= limit
    merged = sorted(tuple(bounds) + tuple(extra),
                    key=lambda b: (blk(b), b.inside))
    page_no = 1
    renumber = []
    for item in merged:
        page_no = PG._advance(page_no, PG._kind_of(
            [(item.source, piece) for piece in item.sources]))
        renumber.append(dataclasses.replace(item, page=page_no))
    opened = {b.block: b for b in renumber if b.inside == 0}
    inside_of = collections.defaultdict(list)
    for item in renumber:
        if item.inside:
            inside_of[item.block].append(item)
    out = []
    page_no = 1
    for index in range(len(doc.body)):
        path = "body[%d]" % index
        if path in opened:
            page_no = opened[path].page
            source = opened[path].source
        elif out:
            source = out[-1].source
        else:
            source = "schema"
        inside = inside_of.get(path, [])
        end = inside[-1].page if inside else page_no
        out.append(PG.PageLabel(path=path, page=page_no, span=(page_no, end),
                                source=source))
        page_no = end
    return tuple(out)


def fill_ratios(doc, bounds, scale):
    """M1 — 캐시 머리 경계마다 `(lo, hi)`. `q111_holdout.fill_ratios` 와 같다."""
    tall = H.heights(doc, scale)
    box = H.frames(doc)
    heads = sorted({blk(b) for b in bounds if b.inside == 0})
    inside = collections.Counter(blk(b) for b in bounds if b.inside > 0)
    cached = sorted({blk(b) for b in bounds
                     if b.inside == 0 and b.source == "cached"
                     and blk(b) >= 1})
    got = []
    skipped = 0
    for j in cached:
        before = [h for h in heads if h < j]
        start = before[-1] if before else 0
        if any(inside[i] for i in range(start, j)):
            skipped += 1
            continue
        page = box.get(j - 1, H.Frame(height=1, width=1)).height
        cum = sum(tall[start:j])
        got.append((cum / float(page), (cum + tall[j]) / float(page)))
    return got, skipped


# ── 문서 하나 ───────────────────────────────────────────────────────────


def our_chars(doc):
    """`q111_pages.our_chars(doc, True)` — 본문 문단의 공백 아닌 글자 수."""
    return sum(sum(1 for ch in para.text if not ch.isspace())
               for para, _ in D.walk(doc.body, ir0))


def is_fresh(ours, theirs):
    return bool(ours and theirs and abs(ours - theirs) <= TOL * max(ours,
                                                                     theirs))


def signal(pages, fresh, numpages):
    """`q111_report.signal` — `(값 또는 None, 상태)`."""
    vals = set()
    if pages and fresh:
        vals.add(pages)
    for _, value in numpages:
        vals.add(value)
    if not vals:
        return None, "none"
    if len(vals) > 1:
        return None, "conflict"
    return sorted(vals)[0], "one"


def prepare(doc, decls):
    """문단 · 표 · 격자 선언을 `State` 에 싣는다."""
    State.info = {}
    for para, table in D.walk(doc.body, ir0):
        State.info[id(para)] = decls.para_decl(para, table)
    State.tinfo = {id(t): decls.table_margins(t)
                   for t in D.tables_of(doc.body, ir0)}
    State.pitch = {}
    if decls.grid_aligned:
        for index, sec in D.section_of(doc).items():
            kind, pitch, _ = decls.grids[sec]
            if kind in D.LINE_GRIDS and pitch > 0:
                State.pitch[index] = pitch


def label_of(path):
    """결과에 적는 짧은 이름 — `05_external/` 과 `.docx` 를 뗀 상대 경로.
    파일 이름이 30자를 넘으면(해시 이름) 앞 12자만 둔다."""
    name = unicodedata.normalize("NFC", path)
    if name.startswith("05_external/"):
        name = name[len("05_external/"):]
    if name.endswith(".docx"):
        name = name[:-len(".docx")]
    head, _, base = name.rpartition("/")
    if len(base) > 30:
        base = base[:12]
    return (head + "/" + base) if head else base


def measure(path):
    rec = {"path": path, "label": label_of(path)}
    with zipfile.ZipFile(path) as zf:
        app = C.app_values(zf)
        numpages = C.numpages(zf)
    doc = parse.parse(path)
    with zipfile.ZipFile(path) as zf:
        decls = D.Decls(zf, doc.sections)
    labels = PL.run(doc, order=ORDER)
    scale = H.Scale(stat=labels.stats, default_size=doc.default_size)
    told = labels.verdict
    bounds = labels.bounds0
    rec["pages_app"] = app["Pages"]
    chars = our_chars(doc)
    rec["fresh"] = is_fresh(chars, app["Characters"])
    rec["signal"] = signal(app["Pages"], rec["fresh"], numpages)
    ratio, _ = D.hangul_ratio(doc, ir0)
    rec["hangul"] = D.is_hangul(ratio)
    rec["p0"] = max((m.span[1] for m in labels.pages0), default=1)
    rec["kind"] = told.provenance
    rec["cached"] = told.cached
    rec["has_cache"] = PG._has_cache(bounds)
    rec["usable"] = told.geometry
    rec["product_pages"] = told.pages
    rec["counts"] = D.count_doc(doc, decls, ir0)

    prepare(doc, decls)
    # ── 자체 점검 ──
    product = H.heights(doc, scale)
    rec["check_heights"] = (run_variant(BASE, H.heights, doc, scale)
                            == product)
    rec["check_blocks"] = len(product)
    owner = D.section_of(doc)
    plain = ORIG["frames"](doc)
    rec["check_frames"] = all(
        H.frame(doc.sections[owner[i]]) == f for i, f in plain.items())
    estimated = told.provenance == "estimated"
    if estimated:
        got = run_variant(BASE, PG.refine, doc, bounds, scale)
        rec["check_refine"] = (got[2].pages == told.pages
                               and got[0] == labels.pages1)
        rec["check_masked"] = (pages_of_labels(run_variant(
            BASE, estimate, doc, masked_bounds(doc), scale)) == told.pages)
        rec["check_tail"] = (run_variant(BASE, tail_labels, doc, bounds,
                                         scale, 0) == labels.pages1)

    rec["V"] = bool(told.cached > 0 and app["Pages"]
                    and rec["p0"] == app["Pages"])
    rec["N_ref"] = bool(estimated and told.geometry and app["Pages"])
    rec["N"] = rec["N_ref"] and rec["fresh"]
    rec["N_sig"] = bool(estimated and told.geometry
                        and rec["signal"][1] == "one")
    rec["is_dtf"] = path == DTF
    rec["is_dgs"] = path == DGS
    wanted = (rec["V"] or rec["N_ref"] or rec["N_sig"] or rec["is_dtf"]
              or rec["is_dgs"])
    rec["v"] = {}
    if not wanted:
        return rec
    toc = dgs_toc(doc) if rec["is_dgs"] else None
    start = tail_start(bounds) if rec["is_dgs"] else None
    rec["multicol"] = any(s.columns > 1 for s in doc.sections)
    hidden = masked_bounds(doc) if (rec["V"] or rec["is_dtf"]) else None
    for variant in VARIANTS:
        out = {}
        if rec["V"]:
            out["m1"] = run_variant(variant, fill_ratios, doc, bounds, scale)
        if rec["V"] or rec["is_dtf"]:
            pages1 = run_variant(variant, estimate, doc, hidden, scale)
            out["m2"] = pages_of_labels(pages1)
            if rec["is_dtf"]:
                p0 = [m.page for m in labels.pages0]
                size = len(doc.body)
                points = [min(size - 1, size * q // 10) for q in range(1, 11)]
                out["dtf"] = (out["m2"], [pages1[i].page - p0[i]
                                          for i in points])
        if rec["N_ref"] or rec["N_sig"]:
            out["m3"] = pages_of_labels(run_variant(variant, estimate, doc,
                                                    bounds, scale))
        if rec["is_dgs"]:
            got = run_variant(variant, estimate, doc, bounds, scale, start)
            out["dgs"] = [got[j].page - (num + DGS_FRONT)
                          for _, num, j in toc]
            out["dgs_pages"] = pages_of_labels(got)
        rec["v"][variant.name] = out
    if rec["is_dgs"]:
        rec["dgs_toc"] = [(title, num) for title, num, _ in toc]
        rec["dgs_start"] = start
    State.info = {}
    State.tinfo = {}
    return rec


def dgs_toc(doc):
    """`(제목, 인쇄 쪽, 본문 블록 번호)` — 목차 두 벌 밖의 첫 같은 글자 블록."""
    texts = [b.text.strip() if isinstance(b, ir0.Paragraph) else ""
             for b in doc.body]
    out = []
    for i in range(DGS_TOC[0], DGS_TOC[1] + 1):
        text = texts[i]
        if "\t" not in text:
            continue
        title, num = text.rsplit("\t", 1)
        if not num.strip().isdigit():
            continue
        hit = next((j for j in range(len(texts))
                    if not DGS_TOC_SKIP[0] <= j <= DGS_TOC_SKIP[1]
                    and texts[j] == title.strip()), None)
        if hit is None:
            raise SystemExit("dgs 목차 제목을 본문에서 못 찾았다: %r" % title)
        out.append((title.strip(), int(num), hit))
    return out


# ── 표 ──────────────────────────────────────────────────────────────────


def median(values):
    """정렬한 열의 `n // 2` 번째 — `q111_holdout` 의 중위와 같은 셈."""
    return sorted(values)[len(values) // 2] if values else float("nan")


def dist(pair):
    lo, hi = pair
    if lo > 1:
        return lo - 1
    if hi <= 1:
        return 1 - hi
    return 0.0


def bins(errs):
    out = collections.OrderedDict(
        (("0", 0), ("±1", 0), ("±2~5", 0), ("±6 이상", 0)))
    for err in errs:
        size = abs(err)
        key = ("0" if size == 0 else "±1" if size == 1
               else "±2~5" if size <= 5 else "±6 이상")
        out[key] += 1
    return out


def m1_line(name, recs, base_name="기준"):
    pairs = []
    base_pairs = []
    better = worse = 0
    pb = pw = 0
    skipped = 0
    for rec in recs:
        got, skip = rec["v"][name]["m1"]
        ref, _ = rec["v"][base_name]["m1"]
        skipped += skip
        pairs.extend(got)
        base_pairs.extend(ref)
        now = sum(dist(p) for p in got)
        was = sum(dist(p) for p in ref)
        better += now < was
        worse += now > was
        for one, two in zip(got, ref):
            pb += dist(one) < dist(two)
            pw += dist(one) > dist(two)
    over = sum(1 for lo, _ in pairs if lo > 1)
    under = sum(1 for _, hi in pairs if hi <= 1)
    good = len(pairs) - over - under
    return ("  %-14s %4d %5d %5d %6d  %6.3f  %6.3f   %3d / %3d    %3d / %3d"
            % (name, len(pairs), over, good, under,
               median([lo for lo, _ in pairs]),
               median([hi for _, hi in pairs]), better, worse, pb, pw))


M1_HEAD = ("  %-14s %4s %5s %5s %6s  %6s  %6s   %9s    %9s"
           % ("변형", "경계", "넘친다", "맞다", "모자란다", "lo 중위", "hi 중위",
              "문서 좋/나", "경계 좋/나"))


def err_line(name, rows, key, truth, base_name="기준"):
    """rows → 한 줄. `truth(rec)` 이 견줄 값."""
    errs = []
    better = worse = 0
    for rec in rows:
        now = rec["v"][name][key] - truth(rec)
        was = rec["v"][base_name][key] - truth(rec)
        errs.append(now)
        better += abs(now) < abs(was)
        worse += abs(now) > abs(was)
    more = sum(1 for e in errs if e > 0)
    less = sum(1 for e in errs if e < 0)
    return ("  %-14s %+6d %6d   %3d %3d %3d   %s   %3d / %3d"
            % (name, sum(errs), sum(abs(e) for e in errs), more, less,
               len(errs) - more - less,
               " ".join("%4d" % v for v in bins(errs).values()),
               better, worse))


ERR_HEAD = ("  %-14s %6s %6s   %3s %3s %3s   %4s %4s %4s %4s   %9s"
            % ("변형", "부호합", "절대합", "많게", "적게", "같음", "0", "±1",
               "±2~5", "±6~", "좋/나"))


def worse_docs(name, rows, key, truth, base_name="기준"):
    out = []
    for rec in rows:
        now = rec["v"][name][key] - truth(rec)
        was = rec["v"][base_name][key] - truth(rec)
        if abs(now) > abs(was):
            out.append("%s %+d→%+d" % (rec["label"], was, now))
    return out


def m1_worse_docs(name, recs, base_name="기준"):
    out = []
    for rec in recs:
        got, _ = rec["v"][name]["m1"]
        ref, _ = rec["v"][base_name]["m1"]
        now = sum(dist(p) for p in got)
        was = sum(dist(p) for p in ref)
        if now > was:
            out.append("%s %.2f→%.2f" % (rec["label"], was, now))
    return out


def history_lines(spec, lists):
    """`--history` 의 줄마다 이 도구를 `--m1-only` 로 불러 그 출력을 싣는다."""
    out = []
    for line in C.read_paths(spec):
        label, commit, src, tree = line.split("\t")
        proc = subprocess.run(
            [sys.executable, "-B", os.path.abspath(__file__), "--src", src,
             "--tree", tree, "--m1-only"] + list(lists),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        err = proc.stderr.decode("utf-8")
        if proc.returncode != 0:
            raise SystemExit("역사 %s 실패: %s" % (label, err[-400:]))
        loaded = [ln for ln in err.splitlines() if ln.startswith("적재: ")]
        if not loaded or not os.path.abspath(
                loaded[0][len("적재: "):]).startswith(os.path.abspath(src)):
            raise SystemExit("역사 %s 의 적재 자리가 사본이 아니다" % label)
        out.append("  %s — 커밋 %s · 묶음 %s" % (label, commit, tree))
        out.extend("    " + ln for ln in
                   proc.stdout.decode("utf-8").splitlines())
    return out


def m1_only(lists):
    """기준 M1 만 — 목록마다 한 줄. 옛 커밋의 사본에서도 돈다."""
    for listfile in lists:
        paths = sorted(C.read_paths(listfile),
                       key=lambda p: unicodedata.normalize("NFC", p))
        docs = conv = 0
        pairs = []
        skipped = 0
        for path in paths:
            try:
                doc = parse.parse(path)
            except Exception:  # noqa: BLE001 — 세기만 한다
                continue
            conv += 1
            with zipfile.ZipFile(path) as zf:
                app = C.app_values(zf)
            labels = PL.run(doc, order=ORDER)
            p0 = max((m.span[1] for m in labels.pages0), default=1)
            if not (labels.verdict.cached > 0 and app["Pages"]
                    and p0 == app["Pages"]):
                continue
            docs += 1
            scale = H.Scale(stat=labels.stats, default_size=doc.default_size)
            got, skip = fill_ratios(doc, labels.bounds0, scale)
            pairs.extend(got)
            skipped += skip
        over = sum(1 for lo, _ in pairs if lo > 1)
        under = sum(1 for _, hi in pairs if hi <= 1)
        print("목록 %d · 변환 %d · V %d문서 · 경계 %d (건너뜀 %d) · 넘친다 %d · "
              "맞다 %d · 모자란다 %d · lo 중위 %.3f · hi 중위 %.3f"
              % (len(paths), conv, docs, len(pairs), skipped, over,
                 len(pairs) - over - under, under,
                 median([lo for lo, _ in pairs]),
                 median([hi for _, hi in pairs])))
    return 0


def main():
    if "--m1-only" in ARGV:
        return m1_only([a for a in ARGV[1:] if a != "--m1-only"])
    args = list(ARGV[1:])
    history = None
    if "--history" in args:
        at = args.index("--history")
        history = args[at + 1]
        del args[at:at + 2]
    if len(args) != 3:
        raise SystemExit("쓰는 법: q124_ablate.py --src S --tree T "
                         "[--history H] 452목록 325목록 출력")
    list452, list325, target = args
    paths = sorted(C.read_paths(list452),
                   key=lambda p: unicodedata.normalize("NFC", p))
    recs = []
    failed = []
    for path in paths:
        try:
            recs.append(measure(path))
        except Exception as exc:  # noqa: BLE001 — 문서별로 남긴다
            if isinstance(exc, (KeyError, AssertionError)):
                raise
            failed.append("%s (%s)" % (label_of(path), type(exc).__name__))
    lines = report(recs, failed, len(paths))
    at = lines.index("@@역사@@")
    lines[at:at + 1] = (history_lines(history, (list325, list452)) if history
                        else ["  (--history 없이 돌렸다)"])
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return 0


def top_line(title, items, total, signed=True):
    """`items` = `[(이름, 값)]` — 값의 절대값이 큰 셋과 합에서의 몫."""
    picked = sorted(items, key=lambda kv: (-abs(kv[1]), kv[0]))[:3]
    if not total:
        return "  %s: -" % title
    form = "%s %+d (%.0f%%)" if signed else "%s %d (%.0f%%)"
    return "  %s: %s" % (title, " · ".join(
        form % (name, value, 100.0 * abs(value) / total)
        for name, value in picked))


def pages_spread(rows):
    """집합의 `<Pages>` 퍼짐 — 중위(정렬한 열의 n//2 번째) · 최소 · 최대 · 1쪽."""
    vals = sorted(r["pages_app"] for r in rows)
    if not vals:
        return "-"
    return "중위 %d · 최소 %d · 최대 %d · 1쪽 %d" % (
        vals[len(vals) // 2], vals[0], vals[-1],
        sum(1 for v in vals if v == 1))


def err_tops(name, rows, key, truth):
    items = [(r["label"], r["v"][name][key] - truth(r)) for r in rows]
    return top_line("절대 합을 많이 차지하는 문서 · %s" % name, items,
                    sum(abs(v) for _, v in items))


def m1_counts(name, recs):
    pairs = [p for r in recs for p in r["v"][name]["m1"][0]]
    over = sum(1 for lo, _ in pairs if lo > 1)
    under = sum(1 for _, hi in pairs if hi <= 1)
    return over, len(pairs) - over - under, under


def err_sums(name, rows, key, truth):
    errs = [r["v"][name][key] - truth(r) for r in rows]
    return sum(errs), sum(abs(e) for e in errs)


def better_worse(name, rows, key, truth):
    better = worse = 0
    for rec in rows:
        now = abs(rec["v"][name][key] - truth(rec))
        was = abs(rec["v"]["기준"][key] - truth(rec))
        better += now < was
        worse += now > was
    return better, worse


def m1_better_worse(name, recs):
    better = worse = 0
    for rec in recs:
        now = sum(dist(p) for p in rec["v"][name]["m1"][0])
        was = sum(dist(p) for p in rec["v"]["기준"]["m1"][0])
        better += now < was
        worse += now > was
    return better, worse


def report(recs, failed, listed):
    out = []
    say = out.append
    say("# Q-124 — 높이 추정기의 갈래별 변형 (F-97 · 측정 전용) — 묶음 해시 %s"
        % TREE)
    say("")
    say("도구 `05_external/tools/q124_ablate.py` · `q124_decls.py` — 머리말이 "
        "갈래 · 지표 · 집합의 정의를 갖는다.")
    say("명령 (저장소 뿌리에서): python3 -B 05_external/tools/q124_ablate.py "
        "--src <사본/03_src> --tree <묶음 해시> --history <역사 목록> "
        "<452 목록> 05_external/results/Q22_paths.txt "
        "05_external/results/Q124_report.txt")
    say("  사본 = `git archive 3df0e86 03_src` · 452 목록 = `find 05_external/data "
        "00_test -name '*.docx' ! -name '~$*' | LC_ALL=C sort` · 역사 목록은 "
        "2절의 커밋마다 같은 꼴의 사본")
    say("목록 %d · 변환 %d · 건너뜀 %d (%s)"
        % (listed, len(recs), len(failed), " · ".join(failed)))
    say("")

    # ── 0. 자체 점검 ──
    est = [r for r in recs if r["kind"] == "estimated"]
    say("## 0. 도구 자체 점검")
    say("  ① 갈래를 모두 끈 바꿔 끼운 함수의 블록 높이 = 제품 heights — "
        "문서 %d / %d (블록 %d)"
        % (sum(r["check_heights"] for r in recs), len(recs),
           sum(r["check_blocks"] for r in recs)))
    say("  ② 기준 변형의 추정 쪽 수 · 쪽 라벨 = 제품 verdict.pages · pages1 — "
        "캐시 없는 문서 %d / %d" % (sum(r["check_refine"] for r in est),
                               len(est)))
    say("  ③ 캐시를 가린 길(M2)의 쪽 수 = 제품 — 캐시 없는 문서 %d / %d"
        % (sum(r["check_masked"] for r in est), len(est)))
    say("  ④ 이 도구의 채우기(M4 dgs 꼬리 · ㉨)를 시작 0 · 밀기로 돌린 쪽 라벨 = "
        "제품 pages1 — 캐시 없는 문서 %d / %d"
        % (sum(r["check_tail"] for r in est), len(est)))
    say("  ⑤ 격자 배정 = 제품 frames 의 절 기하 — 문서 %d / %d"
        % (sum(r["check_frames"] for r in recs), len(recs)))
    say("")

    # ── 1. 집합 ──
    cache = [r for r in recs if r["has_cache"]]
    c2 = [r for r in cache if r["cached"] > 0]
    v_all = [r for r in recs if r["V"]]
    v_fresh = [r for r in v_all if r["fresh"]]
    n_main = [r for r in recs if r["N"]]
    n_sig = [r for r in recs if r["N_sig"]]
    n_ref = [r for r in recs if r["N_ref"]]
    say("## 1. 집합 (base 에서 다시 셌다)")
    say("  캐시 문서 %d (C2 머리 캐시 있음 %d · C1 머리 캐시 없음 %d) · 캐시 없는 "
        "문서 %d (쪽 기하 없음 %d)"
        % (len(cache), len(c2), len(cache) - len(c2), len(est),
           sum(1 for r in est if not r["usable"])))
    say("  V %d문서 (그 가운데 신선 %d · 다단 절이 있는 문서 %d) · N %d · "
        "N 신호 %d (신호 어긋남 %d) · N 관문 없음 %d"
        % (len(v_all), len(v_fresh), sum(r["multicol"] for r in v_all),
           len(n_main), len(n_sig),
           sum(1 for r in est if r["usable"]
               and r["signal"][1] == "conflict"), len(n_ref)))
    say("  <Pages> — V: %s │ V 신선: %s │ N: %s │ N 관문 없음: %s"
        % (pages_spread(v_all), pages_spread(v_fresh), pages_spread(n_main),
           pages_spread(n_ref)))
    say("  한글 문서 %d (V %d · V 신선 %d · N %d · N 관문 없음 %d)"
        % (sum(r["hangul"] for r in recs), sum(r["hangul"] for r in v_all),
           sum(r["hangul"] for r in v_fresh),
           sum(r["hangul"] for r in n_main),
           sum(r["hangul"] for r in n_ref)))
    say("")

    # ── 2. 기준 M1 과 Q-111 ──
    say("## 2. 기준 M1 — Q-111(125 · 넘친다 13 · 맞다 12 · 모자란다 100 · lo 중위 "
        "0.809)과 무엇이 다른가")
    say("  커밋마다 이 도구를 `--m1-only` 로 다시 돌린 값 (목록 325 = "
        "`05_external/results/Q22_paths.txt` · 452 = 카드의 find)")
    say("@@역사@@")
    say("")

    # ── 3. 선언 분포 ──
    say("## 3. 선언 분포 (`q124_decls.py`) — 출처마다 그 선언이 실효값을 준 "
        "문단 수 / 문서 수")
    out.extend(D.distribution_lines(
        [(r["path"], r["hangul"], r["counts"]) for r in recs]))

    names = [v.name for v in VARIANTS]

    def table(title, head, rows_fn, order):
        say(title)
        say(head)
        for name in order:
            say(rows_fn(name))
        say("")

    def pages_app(rec):
        return rec["pages_app"]

    # ── 4. M1 ──
    say("## 4. M1 — 채움 비율 (V %d문서) · 중위는 정렬한 열의 n//2 번째"
        % len(v_all))
    items = [(r["label"], len(r["v"]["기준"]["m1"][0])) for r in v_all]
    say(top_line("경계를 많이 낸 문서", items, sum(v for _, v in items),
                 signed=False))
    say("")
    table("### 갈래 하나씩", M1_HEAD, lambda n: m1_line(n, v_all),
          ("기준",) + SINGLES)
    table("### 누적", M1_HEAD, lambda n: m1_line(n, v_all), CUMULATIVE)
    table("### 전부 + ㉥ (k 눈금 — 값을 고르지 않는다)", M1_HEAD,
          lambda n: m1_line(n, v_all), K_ROWS)

    # ── 5. M2 ──
    for title, rows in (("V 신선 %d문서 — 결론" % len(v_fresh), v_fresh),
                        ("V %d문서 — 참고(관문 없음)" % len(v_all), v_all)):
        say("## 5. M2 — 캐시를 가린 쪽 수 − <Pages> · %s" % title)
        for name in ("기준", "전부"):
            say(err_tops(name, rows, "m2", pages_app))
        say("")
        table("### 갈래 하나씩", ERR_HEAD,
              lambda n: err_line(n, rows, "m2", pages_app),
              ("기준",) + SINGLES)
        table("### 누적", ERR_HEAD,
              lambda n: err_line(n, rows, "m2", pages_app), CUMULATIVE)
        table("### 전부 + ㉥", ERR_HEAD,
              lambda n: err_line(n, rows, "m2", pages_app), K_ROWS)

    # ── 6. M3 ──
    for title, rows, truth in (
            ("N %d문서 — 결론" % len(n_main), n_main, pages_app),
            ("N 신호 %d문서 — Q-111 의 신호와" % len(n_sig), n_sig,
             lambda r: r["signal"][0]),
            ("N 관문 없음 %d문서 — 참고" % len(n_ref), n_ref, pages_app)):
        say("## 6. M3 — 캐시 없는 문서의 추정 쪽 수 − 신호 · %s" % title)
        for name in ("기준", "전부"):
            say(err_tops(name, rows, "m3", truth))
        say("")
        table("### 갈래 하나씩", ERR_HEAD,
              lambda n: err_line(n, rows, "m3", truth), ("기준",) + SINGLES)
        table("### 누적", ERR_HEAD,
              lambda n: err_line(n, rows, "m3", truth), CUMULATIVE)
        table("### 전부 + ㉥", ERR_HEAD,
              lambda n: err_line(n, rows, "m3", truth), K_ROWS)

    # ── 7. M4 ──
    dtf = next(r for r in recs if r["is_dtf"])
    dgs = next(r for r in recs if r["is_dgs"])
    say("## 7. M4 — 큰 문서 둘")
    say("### au_gov/dtf_annual_2024-25 — P₀ %d쪽 · <Pages> %d · 제품 %d쪽 · "
        "캐시를 가린 추정 쪽 수와 진행 10%%~100%% 지점(블록 번호)의 "
        "(추정 쪽 − P₀ 쪽)" % (dtf["p0"], dtf["pages_app"],
                              dtf["product_pages"]))
    for name in names:
        pages, diffs = dtf["v"][name]["dtf"]
        say("  %-14s %4d쪽 (−<Pages> %+4d) │ %s"
            % (name, pages, pages - dtf["pages_app"],
               " ".join("%+4d" % d for d in diffs)))
    say("")
    say("### au_gov/dgs_annual_2024-25 — 꼬리 시작 body[%d] · 인쇄 목차 %d항목 "
        "(기대 = 인쇄 + %d) · 제품 %d쪽 · <Pages> %d(낡음)"
        % (dgs["dgs_start"], len(dgs["dgs_toc"]), DGS_FRONT,
           dgs["product_pages"], dgs["pages_app"]))
    say("  인쇄 쪽:" + " " * 33 + " ".join("%4d" % num
                                          for _, num in dgs["dgs_toc"]))
    for name in names:
        errs = dgs["v"][name]["dgs"]
        say("  %-14s %4d쪽 · 절대합 %4d · 부호합 %+5d │ %s"
            % (name, dgs["v"][name]["dgs_pages"], sum(abs(e) for e in errs),
               sum(errs), " ".join("%+4d" % e for e in errs)))
    say("")

    # ── 8. 한글 문서 ──
    kv = [r for r in v_all if r["hangul"]]
    kvf = [r for r in v_fresh if r["hangul"]]
    kn = [r for r in n_main if r["hangul"]]
    knr = [r for r in n_ref if r["hangul"]]
    say("## 8. 한글 문서 — ㉢(문서 격자)의 몫")
    say("  줄 격자를 선언한 한글 문서: 전체 %d · V %d · N 관문 없음 %d"
        % (sum(1 for r in recs if r["hangul"]
               and r["counts"]["grid_sections"]),
           sum(1 for r in kv if r["counts"]["grid_sections"]),
           sum(1 for r in knr if r["counts"]["grid_sections"])))
    say("")
    order = ("기준",) + SINGLES + ("전부", "전부(E)")
    if kv:
        table("### M1 · V 의 한글 문서 %d" % len(kv), M1_HEAD,
              lambda n: m1_line(n, kv), order)
    for title, rows, key in (("M2 · V 신선의 한글 문서", kvf, "m2"),
                             ("M3 · N 의 한글 문서", kn, "m3"),
                             ("M3 · N 관문 없음의 한글 문서 (참고)", knr,
                              "m3")):
        if rows:
            table("### %s %d" % (title, len(rows)), ERR_HEAD,
                  lambda n: err_line(n, rows, key, pages_app), order)
        else:
            say("### %s 0 — 잴 문서가 없다" % title)
            say("")

    # ── 9. 나빠지는 문서 ──
    say("## 9. 나빠지는 문서 (기준보다 멀어진 문서 — 변형마다)")
    for name in SINGLES + ("전부", "전부(E)"):
        say("### %s" % name)
        got = m1_worse_docs(name, v_all)
        say("  M1 (V · 거리 합): %d — %s" % (len(got), " · ".join(got) or "-"))
        got = worse_docs(name, v_fresh, "m2", pages_app)
        say("  M2 (V 신선): %d — %s" % (len(got), " · ".join(got) or "-"))
        got = worse_docs(name, n_main, "m3", pages_app)
        say("  M3 (N): %d — %s" % (len(got), " · ".join(got) or "-"))
    say("")

    # ── 10. 그 밖 ──
    say("## 10. 그 밖 — 카드 목록 밖에서 찾은 것 (㉦ atLeast 최소값 · ㉧ 다단 · "
        "㉨ 흘려 채우기)")
    say("  ㉨ 는 쪽 수를 내는 채우기만 바꾼다 — M1 은 높이만 보므로 ㉨ 줄을 "
        "두지 않는다")
    say("")
    table("### M1 · V %d" % len(v_all), M1_HEAD, lambda n: m1_line(n, v_all),
          OTHER_M1)
    table("### M2 · V 신선 %d" % len(v_fresh), ERR_HEAD,
          lambda n: err_line(n, v_fresh, "m2", pages_app), OTHER_PAGES)
    table("### M3 · N %d" % len(n_main), ERR_HEAD,
          lambda n: err_line(n, n_main, "m3", pages_app), OTHER_PAGES)
    plain = [r for r in v_all if not r["multicol"]]
    plain_fresh = [r for r in plain if r["fresh"]]
    table("### M1 · 다단 절이 없는 V %d" % len(plain), M1_HEAD,
          lambda n: m1_line(n, plain), NARROW)
    table("### M2 · 다단 절이 없는 V 신선 %d" % len(plain_fresh), ERR_HEAD,
          lambda n: err_line(n, plain_fresh, "m2", pages_app), NARROW)
    for name in ("㉦", "㉧", "㉨"):
        got = worse_docs(name, v_fresh, "m2", pages_app) + worse_docs(
            name, n_main, "m3", pages_app)
        say("  %s 에서 나빠지는 문서 (M2 V 신선 · M3 N): %s"
            % (name, " · ".join(got) or "-"))
    say("")

    # ── 11. 효과 요약 ──
    say("## 11. 갈래별 효과 요약 — 기준과의 차 (M1 은 V · M2 는 V 신선 · M3 은 N)")
    base_m1 = m1_counts("기준", v_all)
    base_m2 = err_sums("기준", v_fresh, "m2", pages_app)
    base_m3 = err_sums("기준", n_main, "m3", pages_app)
    say("  기준: M1 넘친다 %d · 맞다 %d · 모자란다 %d │ M2 부호합 %+d · 절대합 %d"
        " │ M3 부호합 %+d · 절대합 %d" % (base_m1 + base_m2 + base_m3))
    say("  %-10s %8s %8s %9s │ %8s %8s %7s │ %8s %8s %7s"
        % ("변형", "Δ모자란다", "Δ넘친다", "문서 좋/나", "Δ부호합", "Δ절대합",
           "좋/나", "Δ부호합", "Δ절대합", "좋/나"))
    rows = []
    for name in SUMMARY + ("전부", "전부+㉧", "전부+㉧㉨"):
        m1 = m1_counts(name, v_all)
        m2 = err_sums(name, v_fresh, "m2", pages_app)
        m3 = err_sums(name, n_main, "m3", pages_app)
        rows.append((name, m1[2] - base_m1[2], m1[0] - base_m1[0],
                     m1_better_worse(name, v_all),
                     m2[0] - base_m2[0], m2[1] - base_m2[1],
                     better_worse(name, v_fresh, "m2", pages_app),
                     m3[0] - base_m3[0], m3[1] - base_m3[1],
                     better_worse(name, n_main, "m3", pages_app)))
    for row in rows:
        say("  %-10s %+8d %+8d %4d / %-3d │ %+8d %+8d %3d / %-3d │ %+8d %+8d "
            "%3d / %-3d" % (row[0], row[1], row[2], row[3][0], row[3][1],
                            row[4], row[5], row[6][0], row[6][1], row[7],
                            row[8], row[9][0], row[9][1]))
    say("")
    ranked = sorted((r for r in rows if r[0] in SINGLES),
                    key=lambda r: (r[1], r[5], r[0]))
    say("  M1 Δ모자란다 순(같으면 M2 Δ절대합): " + " > ".join(
        "%s(%+d)" % (r[0], r[1]) for r in ranked))
    say("")
    return out


if __name__ == "__main__":
    raise SystemExit(main())
