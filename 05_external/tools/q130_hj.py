# -*- coding: utf-8 -*-
"""Q-130 — HJ-0: 빈 절 없애기(묶기 · 내리기)를 HC-2 판정 위에서 잰다 (D-158). 측정 전용.

    python3 -I -B 05_external/tools/q130_hj.py --src <사본의 03_src> \\
        --tree <묶음 해시> <경로 목록 파일> <결과 .txt> [--review <검토 폴더>]

제품의 판정을 바꾸지 않는다. HJ 지시문(`02_docs/plan/HJ_지시문.md`) 2절의 묶기 ·
내리기를 HC-2(D-159 · `q129_hc2.py`)의 후보 집합 · 수준 · 꼴 판정 위에서 이
도구 안에서 계산한다. 목록의 상대 경로는 저장소 뿌리에서 연다. 문서 차례는 NFC
경로의 차례다. `--review` 를 주면 그 폴더(이미 있어야 한다 — 만들거나 지우지
않는다)에 사람 확인 목록 셋을 쓴다 — `_HJ0_묶음.md` · `_HJ0_선언내림.md` ·
`_HJ0_한글_전후.md`.

## 제품은 `git archive` 사본으로 읽는다

`q129_hc2.py` 를 파일 자리로 적재한다. 그 모듈이 `q127_classes.py` 를 적재하고,
그 모듈이 import 보다 먼저 `sys.argv` 의 `--src` · `--tree` 를 꺼내 ㉠ 저장소 안
㉡ 다시 센 묶음 해시가 다름 ㉢ `word2md` 가 사본 밖 ㉣ 사본의 C4 정의가 다름
가운데 하나면 멈춘다. 이 도구가 셋을 더 본다.

    ㉤ 결과를 쓰기 전에 적재된 `word2md.*` 모듈의 파일이 모두 사본 안이다
    ㉥ 이 도구의 꼴 판정(`_judge`)을 묶음 없이 돌리면 `q129.judge` 의 등급과
       문단마다 같다 — ㈑ 의 두 읽기 모두
    ㉦ 이 도구의 본문 흐름의 (종류, 경로, 글자 있음) 이 `q129.measure` 의
       흐름과 같다

결과 머리에는 다시 센 묶음 해시만 적고 사본의 자리는 적지 않는다.

## 차례 (HJ 2-4 — 판정은 한 번)

    후보 집합 → 수준 → 묶기 → D1 · D3 → 등급(HC-2 꼴 판정) → 빈 절 내리기
    → 내린 뒤의 빈 절 셈 (규칙상 0)

후보 집합은 묶기 전에 한 번 정한다. 꼴 판정(HC-2 2-3 의 1~4)은 묶음을 넣은
통계로 한 번 한다. 빈 절은 내리기 전의 트리에서 한꺼번에 정한다.

## 정의

**후보 집합** — `q129.judge` 가 D 를 세는 집합 그대로다: 선언 라벨(사본
`labels.headings` — 문서 제목 포함) ∪ 사본 등급이 확정 · 약함인 A 문단(A5 는
F-111) ∪ 후보 꼴(2-3 의 2)의 꼴 판정 구성원. ㈑ 의 본 값은 2-3 의 3 으로 막힌
꼴의 구성원을 넣지 않는다. 묶기 · 내리기의 대상은 그 가운데 **본문 흐름의
문단**이다 — 표 칸 · 글상자 · 파트는 흐름에 없다. 문서 제목(Title 라벨)은 후보
목록에서 뺀다 — 글자 있는 문단으로 남으므로 그 앞뒤 후보를 붙여 놓지 않는다.

**수준** — 결정 20 ② 의 값. 선언 라벨이 있는 문서는 눈금(선언 눈금 · 사본
`inferred_tier`), 없는 문서는 `headings._by_size` 의 키(크기 없음, −크기, 번호
깊이)다. 크기 순위는 촘촘한 순위라 두 후보의 같음 · 높낮이가 키의 것과 같다 —
견주는 집합이 달라도 바뀌지 않는다.

**본문 흐름** — `q129.measure` 와 같다: 본문 문단(글상자에서 펼친 것 · `w:sdt`
안 포함)과 중첩 아닌 표를 경로의 숫자 열 차례로.

**내용** (2-1) — 표, 그리고 글자가 있거나 그림(`target` 있는 `Drawing` ·
`Chart`) · 수식(`Math`) · 개체(`Embed`) · 각주 참조를 든 문단(하이퍼링크 ·
인라인 `w:sdt` 안 포함). 그 밖의 문단은 **빈 문단**이다. 후보 · 제목 문단이 제
안에 든 글자 밖 내용(그림 등)은 **그 문단 뒤의 내용**으로 센다 — 제품이 제목 안
그림을 그 줄 뒤 그림 문단으로 내기 때문이다(F-3). 그래서 그런 후보는 뒤 후보와
붙지 않고, 그런 제목의 절은 비지 않는다.

**붙어 있다** — 흐름 차례로 이웃한 두 후보 사이가 모두 빈 문단이다. **연속** —
같은 수준으로 붙어 이어진 최대 묶음.

**자기 번호로 시작** (2-1 — 넓게 잡는다). 까닭은 아래 차례로 첫째다.

    자동 번호   사본 DN 라벨(`labels.numbers`)에 글자가 있다 — `numId` 빈 값 ·
               `0` 은 라벨이 없다(F-114 와 같은 눈). 글머리표 글자도 든다
    숫자       줄 머리가 숫자
    번호 꼴    `q127.OTHER_NUM` — `(1)` · `1)` · 로마 숫자 · 한 글자 + `.` ·
               둘레 숫자
    C4         `q127.C4_WIDE` — 늘린 목록(D-159)

**묶기** (2-2) — 길이가 정확히 2 인 연속 가운데 ② 둘 다 글자가 있고 ③ 뒤가
자기 번호로 시작하지 않는 것. 까닭은 ② ③ 차례로 첫째다. ④(본문 · Title 아님)는
흐름과 문서 제목을 뺀 후보 목록이 이미 만족한다.

**묶음의 판정** — 묶음은 후보 하나다.

    D1   뒤 문단 다음부터 — 뒤 문단을 지운 흐름에 `q129.d1` 을 건다. 다른
         후보의 D1 은 바뀌지 않는다(같은 수준이라 두 문단의 눈금이 같다)
    꼴   앞 문단 꼴의 구성원 하나이고 뒤 문단은 꼴 통계에서 뺀다. 이웃 구성원
         쌍의 D3 는 앞 문단의 번호로 센다. D2 는 쓰지 않는다(HC-2)
    등급 둘 가운데 하나가 선언이면 확정. 아니면 앞 문단이 꼴로 가면 그 꼴의
         등급, A 문단이면 HC-1 규칙(D1 ∨ D2 ∨ D3 — D1 만 묶음의 것 · D2 · D3
         는 사본 신호)

**빈 절** (1절의 문법) — 등급 뒤의 제목 H(본문 흐름의 선언 라벨 · 확정 구성원 ·
확정 묶음 — 문서 제목 · 글자 없는 제목 제외)에서 다음 제목 N 까지 내용이 없고
N 이 같거나 위 수준이거나 N 이 없다. 약함 · 아님 · 확정 아닌 묶음은 글자 있는
문단이라 내용이다. 꼴은 묶음 자체 · 같은 수준 셋 이상 연속 · 같은 수준 둘 · 위
수준이 바로 옴 · 문서 끝이고, 같은 수준 연속의 길이는 내리기 전의 트리에서 센다.

## 정의가 갈리는 자리 — 두 값을 적는다 (본 값 / 다른 값)

    ㈑ D 후보 집합 — 막힌 꼴을 뺀다(사용자 2026-12-14 · D-159 보충 셋째) / 막힌
       꼴도 든다(2-3 의 6 의 처음 글자 · Q-129 의 본 값). 보고의 수를 두 읽기로
       낸다
    ⓐ 빈 절 — 1절의 문법(바로 뒤 제목이 더 깊으면 하위 절을 담았다) / 2-1 의
       글자(첫 내용 전에 같거나 위 수준 제목 — 하위 제목만 와도 빈 절)
    ⓑ 글자 없는 선언 제목 — 연속의 후보(2-2 의 ② 가 그 쌍을 뺀다) / 빈 문단
    ⓒ 묶음 D1 의 "내용" — HC 의 D1(글자 있는 비후보 문단 · 표) / 2-1 의 내용
    ⓓ 묶음 구성원의 X1 · C3 — 앞 문단의 신호 / 이은 글자(앞 + " " + 뒤)로 센 값
    ⓔ 뒤 문단 — 꼴 통계에서 뺀다(카드의 감독 해석) / 남긴다(D1 · 등급은
       묶음의 것)
    ⓕ A 문단이 앞인 묶음의 등급 — HC-1 규칙에 묶음의 D1 / 사본 등급 그대로
    ⓖ 선언을 든 묶음의 앞 구성원 — 꼴 통계에 넣는다(앞 문단 꼴의 구성원) /
       뺀다(선언처럼 꼴 판정 밖)
    ⓗ 후보 · 제목 문단 안의 글자 밖 내용 — 그 문단 뒤의 내용(F-3) / 세지
       않는다(2-1 의 "사이의 블록" 글자)

ⓐ~ⓗ 는 본 값 위에서 하나씩 바꾼 계산이다. 꼴 판정은 묶음을 넣은 통계로 다시
하지만 후보 집합은 묶기 전 값이므로, 묶음이 꼴의 후보 · 반대 증거를 바꾸면 그
꼴을 결과에 적는다.

## 곁 셈 (감독 요청 — 규칙이 아니다)

내리기 전 트리의 제목 바로 뒤(빈 문단만 사이)의 첫 블록이 후보가 아닌 글자 있는
문단이고, 그 문단의 (전체 굵음 `stats.para_bold`, 가운데 — 문단 직접 `pPr/jc`)
가 제목 앞 문단의 것과 같은 것. 본 값은 둘 가운데 하나 이상 켜진 경우이고, 켜짐을
묻지 않고 같은 수를 따로 적는다.

## 한글 문서

`walk.paragraphs` 글자 가운데 공백 아닌 글자에서 한글 음절(U+AC00–U+D7A3)이
30% 이상인 문서 — 카드의 정의다.

## 무작위 표본

`random.Random(20261214)` 하나로 ④ 의 30 을 뽑고 문서 차례로 적는다.
"""

from __future__ import annotations

import collections
import dataclasses
import importlib.util
import io
import os
import random
import re
import sys
import traceback
from typing import Optional

TOOLS = os.path.dirname(os.path.realpath(__file__))
USAGE = ("사용법: q130_hj.py --src <사본의 03_src> --tree <묶음 해시> "
         "<경로 목록 파일> <결과 .txt> [--review <검토 폴더>]")
if "--src" not in sys.argv or "--tree" not in sys.argv:
    raise SystemExit(USAGE)


def _load(name: str):
    """도구 폴더의 모듈을 파일 자리로 적재한다 — `sys.path` 에 폴더를 넣지 않는다."""
    spec = importlib.util.spec_from_file_location(
        name, os.path.join(TOOLS, name + ".py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


# 적재하면 q129 가 q127 을 적재하고 멈춤 장치 ㉠~㉣ 이 돈다 — 사본의 word2md
q129 = _load("q129_hc2")
q127 = q129.q127
ROOT, SRC, TREE, ARGV = q129.ROOT, q129.SRC, q129.TREE, q129.ARGV

from word2md import ir0, parse  # noqa: E402
from word2md.dla import headings, pages, pipeline, stats, walk  # noqa: E402

CONFIRMED, WEAK, NONE = q129.CONFIRMED, q129.WEAK, q129.NONE
NAME = q129.NAME
SEED = 20261214
SAMPLE = 30
KEEP = 60
REVIEW_KEEP = 100
TOP_DOCS = 10
EXAMPLES = 20
DIFF_ROWS = 30
SAMPLE_DOC = "00_test/sample/sample.docx"
LEGAL = q129.SHOW[0]
# 카드가 이름을 부른 legal_021 의 두 줄
LEGAL_PAIR = ("OPERATING AGREEMENT FOR", "LAW FIRM L.L.C.")
HANGUL_SHARE = 0.3
_HANGUL = re.compile(r"[가-힣]")
_DIGIT = re.compile(r"^\s*\d")
# 지시문 3절 HJ-0 의 사전 기대값 (HC 적용 전 · 인용)
EXPECTED = {"pairs": 1327, "down": 791, "same": 401, "up": 135,
            "same2": 151, "same3": 250, "two_text": 90, "two_plain": 51,
            "two_plain_docs": 27, "empty_su": 536}
CATS = ("묶음 자체", "같은 수준 셋 이상 연속", "같은 수준 둘",
        "위 수준이 바로 옴", "문서 끝", "하위 제목만")
SOURCES = ("선언", "추론", "묶음")
BUNDLE_SOURCES = ("선언+선언", "추론+추론", "섞임")
WHY = ("② 빈 글자", "③ 자동 번호", "③ 숫자", "③ 번호 꼴", "③ C4")
GAPS = ("쪽 br", "쪽 앞나눔", "구역", "캐시")


@dataclasses.dataclass(frozen=True)
class Way:
    """HJ 계산 하나의 선택. 기본값이 본 값이다."""

    cand: str = "final"      # ㈑ final 막힌 꼴을 뺀다 · step2 막힌 꼴도 든다
    empty: str = "grammar"   # ⓐ grammar 1절의 문법 · literal 2-1 의 글자
    blank: str = "cand"      # ⓑ cand 연속의 후보 · para 빈 문단
    d1: str = "hc"           # ⓒ hc HC 의 D1 · full 2-1 의 내용
    sig: str = "first"       # ⓓ first 앞 문단의 신호 · joined 이은 글자
    drop: bool = True        # ⓔ 뒤 문단을 꼴 통계에서 뺀다
    arule: str = "hc1"       # ⓕ hc1 HC-1 규칙 · copy 사본 등급
    dstats: bool = True      # ⓖ 선언을 든 묶음의 앞 구성원을 꼴 통계에
    media: bool = True       # ⓗ 문단 안의 글자 밖 내용을 그 뒤 내용으로


MAIN_NAME, REF_NAME = "본 값", "참고 ㈑ 막힌 꼴도 든다"
FORKS = (
    ("ⓐ 빈 절을 2-1 의 글자로 (하위 제목만 와도 빈 절)", Way(empty="literal")),
    ("ⓑ 글자 없는 선언 제목을 빈 문단으로", Way(blank="para")),
    ("ⓒ 묶음 D1 이 2-1 의 내용을 센다", Way(d1="full")),
    ("ⓓ 묶음 구성원의 X1 · C3 를 이은 글자로", Way(sig="joined")),
    ("ⓔ 뒤 문단을 꼴 통계에 남긴다", Way(drop=False)),
    ("ⓕ A 문단이 앞인 묶음은 사본 등급 그대로", Way(arule="copy")),
    ("ⓖ 선언을 든 묶음의 앞 구성원을 꼴 통계에서 뺀다", Way(dstats=False)),
    ("ⓗ 후보 · 제목 문단 안의 그림 등을 세지 않는다", Way(media=False)),
)
WAYS = ((MAIN_NAME, Way()), (REF_NAME, Way(cand="step2"))) + FORKS
READINGS = (("final", MAIN_NAME), ("step2", REF_NAME))
BARE = "HC-1 제목 (사본 · ⓗ 제목 안 그림 안 셈)"

Entry = collections.namedtuple(
    "Entry", "kind path text full media top lead tail before mlead mtail "
             "bold center")
Bundle = collections.namedtuple(
    "Bundle", "first second ftext stext source gap grade d1 before lead")
Head = collections.namedtuple("Head", "start end path second text key source")
_Flow = collections.namedtuple("_Flow", "flow")


@dataclasses.dataclass
class Info:
    """문서 하나에서 사본으로 읽은 값 — 흐름 · 선언 라벨 · 번호 글자."""

    rel: str
    flow: list            # [Entry] 본문 흐름 차례
    pos: dict             # 경로 → 흐름 자리
    title: str            # 문서 제목 경로 (없으면 빈 값)
    declared: dict        # 흐름의 선언 라벨 경로 → 글자 (문서 제목 뺌)
    numbers: dict         # 경로 → DN 번호 글자 (글자 있는 것만)
    sections: dict        # 최상위 블록 번호 → 그 뒤 절의 종류 열
    hangul: float         # 한글 음절의 몫


@dataclasses.dataclass
class Hj:
    """HJ 계산 하나의 결과 — 문서 하나."""

    shape: collections.Counter
    runs: list            # 같은 수준 연속의 길이 (1 포함)
    dropped: list         # [(까닭, 앞 경로, 뒤 경로)] 길이 2 인데 묶지 않음
    bundles: list         # [Bundle] 흐름 차례
    grades: dict          # 구성원 경로 → HJ 등급
    heads: list           # [Head] 내리기 전 트리
    demoted: list         # [(Head, 꼴, 다음 제목 자리 또는 -1)]
    left: int             # 내린 뒤 빈 절 수 (규칙상 0)
    beside: list          # [(Head, 다음 경로, 다음 글자, 켜짐 같음, 그대로 같음)]
    changed: list         # [(꼴 키, 묶기 전, 뒤)] (후보 · 반대 증거)가 다른 꼴
    pair_kinds: collections.Counter  # 같은 수준 붙은 쌍 — 두 후보의 HC-2 등급
    bundle_map: dict      # 묶음 앞 경로 → 뒤 경로
    runlen: dict          # 후보 경로 → 그 후보가 든 같은 수준 연속의 길이
    levels: dict = dataclasses.field(default_factory=dict)
    cache: Optional[dict] = None   # `_statuses` 가 채운다


@dataclasses.dataclass
class DocResult:
    """문서 하나 — HC-2 의 Doc 과 계산마다의 HJ 결과."""

    rel: str
    base: object          # q129.Doc
    hangul: float
    ways: dict            # 계산 이름 → Hj
    before: dict          # 읽기 → (구성원 경로 → HC-2 등급, 경로 → 수준)
    shapes: dict          # 견줌 열 이름 → Counter (①′)
    before_count: dict    # 읽기 → HC-2 트리의 제목 수 (본문 흐름 · 문서 제목 뺌)
    rows: list            # ⑤ 의 전후 목록 [(경로, 글자, 전, 후, 참고 전, 참고 후)]
    legal: list           # legal_021 의 두 줄 [(경로, 글자)]
    text: dict            # 흐름 문단 경로 → 글자
    order: dict           # 흐름 경로 → 자리
    hc1_pairs: list       # HC-1 제목의 길이 2 연속 가운데 ② ③ 을 넘는 쌍
    hc1_run: dict         # HC-1 제목 경로 → 같은 수준 연속의 길이
    hc1: dict             # 경로 → HC-1 상태 (선언 · 확정 · 약함 · 아님)


# ── 흐름 ───────────────────────────────────────────────────────────────

def _shown(inlines) -> bool:
    """글자 밖의 내용 — 그림 · 차트 · 수식 · 개체 · 각주 참조."""
    for item in inlines:
        if isinstance(item, ir0.Chart):
            return True
        if isinstance(item, ir0.Drawing) and item.target:
            return True
        if isinstance(item, (ir0.Math, ir0.Embed, ir0.FootnoteRef)):
            return True
        if isinstance(item, ir0.Hyperlink) and _shown(item.children):
            return True
        if isinstance(item, ir0.Sdt) and any(
                isinstance(block, ir0.Paragraph) and _shown(block.inlines)
                for block in item.blocks):
            return True
    return False


def _breaks(para: ir0.Paragraph):
    """(글자 앞에 `w:br page`, 마지막 `w:br page` 뒤에 글자 없음) — 런만 본다."""
    seen = lead = tail = False
    for item in para.inlines:
        if isinstance(item, ir0.Break) and item.kind == "page":
            lead = lead or not seen
            tail = True
        elif isinstance(item, ir0.Run) and item.text.strip():
            seen = True
            tail = False
    return lead, tail


def _top(path: str) -> int:
    return int(re.match(r"body\[(\d+)\]", path).group(1))


def _flow(doc, sites, tsites):
    """본문 흐름 — `q129.measure` 와 같은 차례에 내용 · 나눔 · 서식을 붙인다."""
    entries = []
    for site in sites:
        if site.container != "body":
            continue
        para, text = site.para, site.text.strip()
        lead, tail = _breaks(para)
        full_text = site.text
        jc = para.props.get("pPr/jc")
        media = _shown(para.inlines)
        entries.append((headings._order(site.path), Entry(
            kind="p", path=site.path, text=text, full=bool(text) or media,
            media=media, top=_top(site.path),
            lead=lead, tail=tail, before=pages._break_before(para),
            mlead=any(not full_text[:off].strip() for off in para.page_marks),
            mtail=any(not full_text[off:].strip() for off in para.page_marks),
            bold=stats.para_bold(para),
            center=jc is not None and jc.val == "center")))
    for one in tsites:
        if one.nested:
            continue
        entries.append((headings._order(one.path), Entry(
            kind="t", path=one.path, text="", full=True, media=False,
            top=_top(one.path),
            lead=False, tail=False, before=False, mlead=False, mtail=False,
            bold=False, center=False)))
    return [entry for _, entry in sorted(entries, key=lambda e: e[0])]


def _as_q129(flow, skip=frozenset()):
    """`q129.measure` 의 흐름 꼴 — (종류, 경로, 글자 있음 · 표는 참)."""
    return [(e.kind, e.path, e.kind == "t" or bool(e.text)) for e in flow
            if e.path not in skip]


def _gap(info: Info, first: int, second: int) -> str:
    """묶음 두 문단 사이의 쪽 · 구역 나눔 — 기록만 한다 (2-2 의 조건이 아니다)."""
    flow = info.flow
    a, b, mid = flow[first], flow[second], flow[first + 1:second]
    out = []
    if a.tail or b.lead or any(e.lead or e.tail for e in mid):
        out.append("쪽 br")
    if b.before or any(e.before for e in mid):
        out.append("쪽 앞나눔")
    kinds = [kind for top in range(a.top, b.top)
             for kind in info.sections.get(top, ())]
    if kinds:
        out.append("구역 " + ",".join(kinds))
    if a.mtail or b.mlead or any(e.mlead or e.mtail for e in mid):
        out.append("캐시")
    return " · ".join(out) or "-"


# ── 후보 · 수준 · 묶기 ─────────────────────────────────────────────────

def _candidates(doc, opts, kinds, keys, verdicts) -> dict:
    """`q129.judge` 의 D 후보 집합 — 경로 → 눈금 (판정 범위 차례)."""
    tier = dict(doc.held)
    for index, one in enumerate(doc.members):
        verdict = verdicts.get(keys[index])
        if kinds[index] == "A":
            if one.grade in (CONFIRMED, WEAK):
                tier[one.path] = one.tier
        elif (kinds[index] == "" and verdict.cand
              and (opts.cand == "step2" or not verdict.against)):
            tier[one.path] = one.tier
    return {path: tier[path] for path in sorted(tier, key=doc.rank.get)}


def _level_keys(doc) -> dict:
    """경로 → 수준 키 (결정 20 ②). 선언 라벨이 없는 문서는 크기 키다."""
    out = dict(doc.held)
    for one in doc.members:
        size = one.sig[0]
        out[one.path] = (one.tier if doc.held
                         else (size is None, -(size or 0), one.tier))
    return out


def _numbered(info: Info, entry: Entry) -> str:
    """자기 번호로 시작하는 까닭 — 아니면 빈 값."""
    if info.numbers.get(entry.path):
        return "자동 번호"
    if _DIGIT.match(entry.text):
        return "숫자"
    if q127.OTHER_NUM.match(entry.text):
        return "번호 꼴"
    if q127.C4_WIDE.match(entry.text):
        return "C4"
    return ""


def _shape(info: Info, items, media: bool = True):
    """붙은 쌍 · 같은 수준 연속 · 빈 절 셈. items = [(흐름 자리, 경로, 수준 키)].

    돌려주는 것: (Counter, 연속 목록 [[item, …]], 묶음 조건 ② ③ 을 넘는
    길이 2 연속의 (앞, 뒤) 경로 열).
    """
    flow = info.flow
    chosen = {pos for pos, _, _ in items}
    full = [e.kind == "t" or (e.full and i not in chosen)
            for i, e in enumerate(flow)]
    prefix = [0]
    for flag in full:
        prefix.append(prefix[-1] + flag)

    def has(a, b):
        """흐름 a 뒤 · b 앞에 내용이 있는가 — a 문단 안의 글자 밖 내용 포함."""
        return ((media and flow[a].media)
                or (b > a + 1 and prefix[b] - prefix[a + 1] > 0))

    out = collections.Counter(items=len(items))
    runs, current = [], []
    for k, item in enumerate(items):
        if k:
            (pa, _, ka), (pb, _, kb) = items[k - 1], item
            rel = None
            if not has(pa, pb):
                rel = "same" if ka == kb else ("down" if kb > ka else "up")
                out["pairs"] += 1
                out[rel] += 1
                if rel in ("same", "up"):
                    out["empty_su"] += 1
            if rel == "same":
                current.append(item)
                continue
            runs.append(current)
        current = [item]
    if current:
        runs.append(current)
    if items and not has(items[-1][0], len(flow)):
        out["empty_end"] += 1
    two = [run for run in runs if len(run) == 2]
    out["same2"] = len(two)
    out["same3"] = sum(len(run) - 1 for run in runs if len(run) >= 3)
    texted = [run for run in two
              if flow[run[0][0]].text and flow[run[1][0]].text]
    out["two_text"] = len(texted)
    plain = [(run[0][1], run[1][1]) for run in texted
             if not _numbered(info, flow[run[1][0]])]
    out["two_plain"] = len(plain)
    return out, runs, plain


def _source(info: Info, first: str, second: str) -> str:
    a, b = first in info.declared, second in info.declared
    if a and b:
        return "선언+선언"
    if not a and not b:
        return "추론+추론"
    return "섞임 (%s)" % ("선언+추론" if a else "추론+선언")


# ── 꼴 판정 — q129.judge 를 묶음과 함께 ─────────────────────────────────

def _rejoined(signals, text: str, median: int):
    """X1 · C3 만 이은 글자로 다시 센 신호 (ⓓ)."""
    on = set(signals) - {"X1", "C3"}
    if median and len(text) > median:
        on.add("X1")
    if text and not headings._sentence(text):
        on.add("C3")
    return tuple(name for name in headings.SIGNALS if name in on)


def _d1_full(info: Info, tier: dict, first: str, second: str) -> bool:
    """묶음 D1 을 2-1 의 내용으로 센다 (ⓒ) — `q129.d1` 과 같은 셈이다."""
    own = tier[first]
    for entry in info.flow[info.pos[second] + 1:]:
        if entry.kind == "t":
            return True
        if entry.path in tier:
            if tier[entry.path] <= own:
                return False
            continue
        if entry.full:
            return True
    return False


def _judge(doc, opts, tier, bundles, way, info, kinds):
    """`q129.judge` 를 묶음과 함께 돈다 — 묶음이 없으면 그 등급과 같다(㉥).

    `tier` 는 묶기 전에 정한 후보 집합이다. 돌려주는 것: (구성원 등급 열,
    묶음 앞 → 등급, 묶음 앞 → D1, 꼴 키 → `q129.Verdict`).
    """
    if opts.d3 != "pairs" or opts.b78 != "apart" or opts.a_stats \
            or opts.t_stats:
        raise SystemExit("이 도구는 HC-2 의 ㈑ 밖 갈래를 본 값으로만 돈다")
    members = doc.members
    seconds = set(bundles.values())
    at = {one.path: i for i, one in enumerate(members)}
    keys = [(one.plain if opts.plain else one.shape, one.sig)
            for one in members]
    held = {first for first, second in bundles.items()
            if first in info.declared or second in info.declared}
    inside = [kind == "" and not (way.drop and one.path in seconds)
              and not (not way.dstats and one.path in held)
              for kind, one in zip(kinds, members)]
    signals = [one.signals for one in members]
    if way.sig == "joined":
        for first, second in bundles.items():
            if first in at:
                signals[at[first]] = _rejoined(
                    signals[at[first]],
                    info.flow[info.pos[first]].text + " "
                    + info.flow[info.pos[second]].text, doc.median)
    classes = {}
    for index, key in enumerate(keys):
        classes.setdefault(key, []).append(index)
    verdicts, stat_of = {}, {}
    for key, indexes in classes.items():
        part = [i for i in indexes if inside[i]]
        if not part:
            continue
        stat_of[key] = part
        n = len(part)
        size, bold, center, marked, space = key[1]
        own = tuple(name for name, on in (("b", bold), ("c", center),
                                          ("u", marked), ("sp0", space == 0))
                    if on)
        b7 = sum(1 for i in part if "B7" in signals[i])
        b8 = sum(1 for i in part if "B8" in signals[i])
        extra = tuple(name for name, count in (("B7", b7), ("B8", b8))
                      if q129._major(count, n))
        family = key[0].split(":")[0]
        big = (size is not None and doc.body_size is not None
               and size > doc.body_size)
        cand = family != "auto" and (big or (family in ("dot", "head")
                                             and bool(own + extra)))
        long = sum(1 for i in part if "X1" in signals[i])
        sentence = sum(1 for i in part if "C3" not in signals[i])
        against = ((opts.long and q129._major(long, n))
                   or (opts.sentence and q129._major(sentence, n)))
        verdicts[key] = q129.Verdict(family=family, n=n, own=own, extra=extra,
                                     big=big, cand=cand, long=long,
                                     sentence=sentence, against=against)
    has1 = q129.d1(_Flow(_as_q129(info.flow, seconds)), tier)
    if way.d1 == "full":
        for first, second in bundles.items():
            has1.discard(first)
            if _d1_full(info, tier, first, second):
                has1.add(first)
    bd1 = {first: first in has1 for first in bundles}
    if not way.drop:
        # 뒤 문단을 꼴 통계에 남기면 그 D1 도 묶음의 D1 이다 (ⓔ)
        has1.update(second for first, second in bundles.items()
                    if bd1[first])
    for key, verdict in verdicts.items():
        part = stat_of[key]
        verdict.d1 = sum(1 for i in part if members[i].path in has1)
        verdict.d3 = sum(1 for a, b in zip(part, part[1:])
                         if q129._linked(members[a].nums, members[b].nums))
        verdict.pairs = verdict.n - 1
        if verdict.cand and not verdict.against:
            verdict.grade = (CONFIRMED if (q129._major(verdict.d1, verdict.n)
                                           or q129._major(verdict.d3,
                                                          verdict.pairs))
                             else WEAK)
    grades = []
    for index, one in enumerate(members):
        kind = kinds[index]
        if kind == "A":
            grades.append(one.grade)
        elif kind in ("E", "T"):
            grades.append(NONE)
        else:
            verdict = verdicts.get(keys[index])
            grades.append(verdict.grade if verdict is not None else NONE)
    bgrade = {}
    for first, second in bundles.items():
        if first in info.declared or second in info.declared:
            grade = CONFIRMED
        elif kinds[at[first]] == "A" and way.arule == "copy":
            grade = members[at[first]].grade
        elif kinds[at[first]] == "A":
            mine = members[at[first]].signals
            grade = (CONFIRMED if bd1[first] or "D2" in mine or "D3" in mine
                     else WEAK)
        else:
            grade = grades[at[first]]
        bgrade[first] = grade
        for path in (first, second):
            if path in at:
                grades[at[path]] = grade
    return grades, bgrade, bd1, verdicts


# ── 트리 · 내리기 ──────────────────────────────────────────────────────

def _heads(info: Info, level: dict, bundles: dict, bgrade: dict,
           grade_of: dict) -> list:
    """내리기 전 트리의 제목 — 흐름 차례."""
    seconds = set(bundles.values())
    out = []
    for i, entry in enumerate(info.flow):
        path = entry.path
        if entry.kind != "p" or path == info.title or path in seconds:
            continue
        if path in bundles:
            if bgrade[path] == CONFIRMED:
                second = bundles[path]
                out.append(Head(
                    start=i, end=info.pos[second], path=path, second=second,
                    text=entry.text + " " + info.flow[info.pos[second]].text,
                    key=level[path], source="묶음 " + _source(info, path,
                                                              second)))
            continue
        if not entry.text:
            continue
        if path in info.declared:
            source = "선언"
        elif grade_of.get(path) == CONFIRMED:
            source = "추론"
        else:
            continue
        out.append(Head(start=i, end=i, path=path, second="", text=entry.text,
                        key=level[path], source=source))
    return out


def _full(info: Info, heads: list) -> list:
    covered = set()
    for head in heads:
        covered.update(range(head.start, head.end + 1))
    return [e.kind == "t" or (e.full and i not in covered)
            for i, e in enumerate(info.flow)]


def _empties(info: Info, heads: list, full: list, literal: bool,
             media: bool) -> dict:
    """빈 절인 제목의 차례 → (꼴, 다음 제목 차례 또는 -1). 한꺼번에 정한다."""
    prefix = [0]
    for flag in full:
        prefix.append(prefix[-1] + flag)
    end = len(full)

    def has(a, b):
        """흐름 a 뒤 · b 앞에 내용이 있는가 — a 문단 안의 글자 밖 내용 포함."""
        return ((media and info.flow[a].media)
                or (b > a + 1 and prefix[b] - prefix[a + 1] > 0))

    n = len(heads)
    link = [k + 1 < n and not has(heads[k].end, heads[k + 1].start)
            and heads[k + 1].key == heads[k].key for k in range(n)]
    run = [1] * n
    k = 0
    while k < n:
        j = k
        while link[j]:
            j += 1
        for m in range(k, j + 1):
            run[m] = j - k + 1
        k = j + 1
    out = {}
    for k, head in enumerate(heads):
        rel, j, prev = None, k + 1, head.end
        while True:
            if j >= n:
                rel = None if has(prev, end) else "end"
                break
            if has(prev, heads[j].start):
                break
            if heads[j].key <= head.key:
                rel = "same" if heads[j].key == head.key else "up"
                break
            if not literal:
                break         # 바로 뒤가 더 깊은 제목 — 하위 절을 담았다
            prev, j = heads[j].end, j + 1
        if rel is None:
            continue
        if j > k + 1:
            cat = "하위 제목만"
        elif head.second:
            cat = "묶음 자체"
        elif rel == "same":
            cat = "같은 수준 셋 이상 연속" if run[k] >= 3 else "같은 수준 둘"
        elif rel == "up":
            cat = "위 수준이 바로 옴"
        else:
            cat = "문서 끝"
        out[k] = (cat, j if j < n else -1)
    return out


def _beside(info: Info, heads: list, tier: dict, media: bool) -> list:
    """곁 셈 — 제목 바로 뒤의 첫 블록이 후보 아닌 글자 문단인 것."""
    flow, out = info.flow, []
    for head in heads:
        if media and flow[head.end].media:
            continue          # 제목 안 그림이 그 줄 바로 뒤에 나간다
        i = head.end + 1
        while i < len(flow) and flow[i].kind == "p" and not flow[i].full:
            i += 1
        if i >= len(flow):
            continue
        nxt = flow[i]
        if nxt.kind != "p" or nxt.path in tier or not nxt.text:
            continue
        first = flow[head.start]
        same = (nxt.bold, nxt.center) == (first.bold, first.center)
        out.append((head, nxt.path, nxt.text,
                    same and (first.bold or first.center), same))
    return out


def compute(base, info: Info, way: Way):
    """HJ 계산 하나 — (Hj, 묶음 없이 돈 `_judge` 의 등급 열, `q129.judge` 의
    등급 열, 수준 키)."""
    opts = q129.Opts(cand=way.cand)
    grades0, keys0, verdicts0, _ = q129.judge(base, opts)
    kinds = [q129._kind(one, opts) for one in base.members]
    tier = _candidates(base, opts, kinds, keys0, verdicts0)
    level = _level_keys(base)
    items = [(pos, e.path, level[e.path]) for pos, e in enumerate(info.flow)
             if e.kind == "p" and e.path in tier and e.path != info.title
             and (way.blank == "cand" or e.text)]
    shape, runs, _ = _shape(info, items, way.media)
    bundles, dropped = {}, []
    for run in runs:
        if len(run) != 2:
            continue
        first, second = info.flow[run[0][0]], info.flow[run[1][0]]
        why = ""
        if not first.text or not second.text:
            why = "② 빈 글자"
        elif _numbered(info, second):
            why = "③ " + _numbered(info, second)
        if why:
            dropped.append((why, first.path, second.path))
        else:
            bundles[first.path] = second.path
    plain = _judge(base, opts, tier, {}, way, info, kinds)[0]
    grades, bgrade, bd1, verdicts = _judge(base, opts, tier, bundles, way,
                                           info, kinds)
    changed = [(key, (verdicts0[key].cand, verdicts0[key].against),
                (verdict.cand, verdict.against))
               for key, verdict in verdicts.items()
               if key in verdicts0 and (verdict.cand, verdict.against)
               != (verdicts0[key].cand, verdicts0[key].against)]
    member_grade = {one.path: g for one, g in zip(base.members, grades)}
    member_at = {one.path: i for i, one in enumerate(base.members)}
    before_grade = {one.path: g for one, g in zip(base.members, grades0)}

    def was(path):
        """HC-2 의 상태 — 선언 · 빈 선언 · 확정 · 약함 · 아님."""
        if path in info.declared:
            return "선언" if info.flow[info.pos[path]].text else "빈 선언"
        return NAME[before_grade[path]]

    made = [Bundle(first=first, second=second,
                   ftext=info.flow[info.pos[first]].text,
                   stext=info.flow[info.pos[second]].text,
                   source=_source(info, first, second),
                   gap=_gap(info, info.pos[first], info.pos[second]),
                   grade=bgrade[first], d1=bd1[first],
                   before="%s / %s" % (was(first), was(second)),
                   lead=("선언" if first in info.declared else
                         "A 문단" if kinds[member_at[first]] == "A"
                         else "꼴"))
            for first, second in bundles.items()]
    heads = _heads(info, level, bundles, bgrade, member_grade)
    literal = way.empty == "literal"
    empties = _empties(info, heads, _full(info, heads), literal, way.media)
    demoted = [(heads[k], cat, nxt) for k, (cat, nxt) in sorted(
        empties.items())]
    keep = [head for k, head in enumerate(heads) if k not in empties]
    left = len(_empties(info, keep, _full(info, keep), literal, way.media))
    pair_kinds = collections.Counter(
        " + ".join((was(a), was(b))) for run in runs
        for (_, a, _), (_, b, _) in zip(run, run[1:]))
    hj = Hj(shape=shape, runs=[len(run) for run in runs], dropped=dropped,
            bundles=made, grades=member_grade, heads=heads, demoted=demoted,
            left=left, beside=_beside(info, heads, tier, way.media),
            changed=changed,
            pair_kinds=pair_kinds, bundle_map=bundles,
            runlen={path: len(run) for run in runs for _, path, _ in run})
    return hj, plain, grades0, level


# ── 문서 하나 ──────────────────────────────────────────────────────────

def _levels(labels, scope, stat, blocked, by_path: dict) -> dict:
    graded = tuple(dataclasses.replace(item, grade=by_path.get(item.path,
                                                               item.grade))
                   for item in labels.grades)
    return {item.path: item.level for item in headings.label(
        scope, stat, blocked=blocked, graded=graded)}


def _hangul(sites) -> float:
    chars = "".join("".join(site.text.split()) for site in sites)
    return len(_HANGUL.findall(chars)) / len(chars) if chars else 0.0


def measure(rel: str) -> DocResult:
    """문서 하나 — HC-2 Doc 을 `q129.measure` 로 받고 사본을 다시 읽어 잰다."""
    base = q129.measure(rel)
    doc = parse.parse(rel)
    labels = pipeline.run(doc)
    stat = labels.stats
    sites = walk.paragraphs(doc) + walk.parts(doc)
    tsites = walk.tables(doc)
    scope = pipeline._outside_box(sites)
    blocked = frozenset(item.path for item in labels.tocs
                        if item.field >= 0 or item.style is not None)
    flow = _flow(doc, sites, tsites)
    if _as_q129(flow) != base.flow:
        raise SystemExit("흐름 확인 실패(㉦) — q129 의 흐름과 다르다: " + rel)
    pos = {e.path: i for i, e in enumerate(flow)}
    title = next((item.path for item in labels.headings if item.title), "")
    sections = {}
    for section, following in zip(doc.sections, doc.sections[1:]):
        if section.at >= 0:
            sections.setdefault(section.at, []).append(following.kind)
    info = Info(
        rel=base.rel, flow=flow, pos=pos, title=title,
        declared={item.path: item.text for item in labels.headings
                  if item.source == "declared" and item.path in pos
                  and item.path != title},
        numbers={item.path: item.text for item in labels.numbers
                 if item.text.strip()},
        sections=sections, hangul=_hangul(walk.paragraphs(doc)))
    hc1 = {path: "선언" for path in info.declared}
    hc1.update({one.path: NAME[one.grade] for one in base.members})
    out = DocResult(rel=base.rel, base=base, hangul=info.hangul, ways={},
                    before={}, shapes={}, before_count={}, rows=[], legal=[],
                    text={e.path: e.text for e in flow if e.kind == "p"},
                    order=pos, hc1_pairs=[], hc1_run={}, hc1=hc1)
    for name, way in WAYS:
        hj, plain, grades0, level = compute(base, info, way)
        if plain != grades0:
            raise SystemExit("판정 확인 실패(㉥) — 묶음 없는 판정이 "
                             "q129.judge 와 다르다: %s %s" % (rel, name))
        out.ways[name] = hj
        by_path = dict(hj.grades)
        for second in hj.bundle_map.values():
            if second in by_path:
                by_path[second] = NONE
        hj.levels = _levels(labels, scope, stat, blocked, by_path)
        if way.cand not in out.before:
            before = {one.path: g for one, g in zip(base.members, grades0)}
            out.before[way.cand] = (before, _levels(labels, scope, stat,
                                                    blocked, before))
            out.before_count[way.cand] = len(_heads(info, level, {}, {},
                                                    before))
    # ①′ — 견줌 열: HC-1 제목 · HC-2 제목 (두 읽기) · HJ 후보 (두 읽기).
    # 제목 열은 본문 흐름의 라벨 전부다(글자 없는 선언 포함 · 문서 제목 뺌)
    heads1 = [(pos[item.path], item.path, item.level)
              for item in labels.headings
              if item.path in pos and item.path != title]
    shape, runs1, out.hc1_pairs = _shape(info, sorted(heads1))
    out.hc1_run = {path: len(run) for run in runs1 for _, path, _ in run}
    out.shapes["HC-1 제목 (사본)"] = shape
    out.shapes[BARE] = _shape(info, sorted(heads1), media=False)[0]
    for cand, name in READINGS:
        level2 = out.before[cand][1]
        heads = [(pos[path], path, level2[path]) for path in level2
                 if path in pos and path != title]
        out.shapes["HC-2 제목 (%s)" % name] = _shape(info, sorted(heads))[0]
        out.shapes["HJ 후보 (%s)" % name] = out.ways[name].shape
    # ⑤ — 전후 목록 (본 값 · 참고)
    if base.rel == SAMPLE_DOC or info.hangul >= HANGUL_SHARE:
        out.rows = _rows(info, out)
    if base.rel == LEGAL:
        for entry in flow:
            if entry.kind == "p" and entry.text in LEGAL_PAIR:
                out.legal.append((entry.path, entry.text))
    return out


def _rows(info: Info, out: DocResult) -> list:
    """⑤ — 전이나 후가 제목이거나 묶음 · 내림인 문단, 흐름 차례."""
    cells = {}
    for (cand, name), slot in zip(READINGS, (0, 1)):
        hj = out.ways[name]
        before, level2 = out.before[cand]
        for entry in info.flow:
            path = entry.path
            if entry.kind != "p" or path == info.title or not entry.text:
                continue
            if path not in info.declared and path not in before:
                continue
            was = ("선언 h%s" % level2.get(path) if path in info.declared
                   else ("확정 h%s" % level2.get(path)
                         if before[path] == CONFIRMED else NAME[before[path]]))
            now = _status(hj, path)
            cells.setdefault(path, ["", "", "", ""])
            cells[path][2 * slot] = was
            cells[path][2 * slot + 1] = now
    rows = []
    for entry in info.flow:
        got = cells.get(entry.path)
        if got is None:
            continue
        marks = " ".join(got)
        if not any(word in marks
                   for word in ("선언", "확정", "제목", "묶음", "내림")):
            continue
        rows.append((entry.path, entry.text) + tuple(got))
    return rows


# ── 글자 ───────────────────────────────────────────────────────────────

_table, _show = q127._table, q127._show


def _name(rel: str) -> str:
    """문서 이름 — 데이터 앞머리 · `.docx` 를 떼고 docx-corpus 해시는 12자."""
    name = rel[:-len(".docx")] if rel.endswith(".docx") else rel
    if name.startswith("05_external/data/"):
        name = name[len("05_external/data/"):]
    corpus = "docx-corpus/files/"
    if name.startswith(corpus):
        name = "docx-corpus/" + name[len(corpus):][:12]
    return name


def _ways(docs, name):
    return [(doc, doc.ways[name]) for doc in docs]


def _count(counter, keys) -> str:
    return " · ".join("%s %d" % (key, counter.get(key, 0)) for key in keys)


def _ranked(counter) -> str:
    return " · ".join("%s %d" % kv for kv in sorted(
        counter.items(), key=lambda kv: (-kv[1], kv[0]))) or "-"


def _where(rows) -> int:
    return len({row[0].rel for row in rows})


def _bundle_rows(docs, name):
    return [(doc, one) for doc, hj in _ways(docs, name) for one in hj.bundles]


def _demoted_rows(docs, name):
    return [(doc, hj, head, cat, nxt) for doc, hj in _ways(docs, name)
            for head, cat, nxt in hj.demoted]


def _is_declared(head) -> bool:
    return head.source == "선언" or (head.source.startswith("묶음")
                                     and "선언" in head.source)


def _family(source: str) -> str:
    return "묶음" if source.startswith("묶음") else source


def _bfamily(source: str) -> str:
    return "섞임" if source.startswith("섞임") else source


def _level_text(level, grade=CONFIRMED) -> str:
    return "h%d" % level if level is not None and grade == CONFIRMED else "-"


def _statuses(hj) -> dict:
    """제목 · 내림 · 묶음인 문단의 상태 글자 — 한 번 만들어 둔다."""
    if hj.cache is None:
        out = {}
        for head in hj.heads:
            out[head.path] = "제목 " + _level_text(hj.levels.get(head.path))
        for head, cat, _ in hj.demoted:
            out[head.path] = "내림 (%s)" % cat
        for first, second in hj.bundle_map.items():
            out[first] = "묶음 " + out.get(first, NAME[hj.grades.get(first,
                                                                    NONE)])
            out[second] = "묶음의 뒤"
        hj.cache = out
    return hj.cache


def _status(hj, path) -> str:
    """HJ 뒤 한 문단의 상태 — 제목 hN · 내림 (꼴) · 묶음 … · 묶음의 뒤 · 등급."""
    return _statuses(hj).get(path) or NAME[hj.grades.get(path, NONE)]


def render(docs, skipped, total):
    out = []
    members = sum(len(doc.base.members) for doc in docs)
    counts = q129._class_counts([doc.base for doc in docs])
    out.append("# Q-130 — HJ-0: 빈 절 없애기 측정 — 묶기 · 내리기 (D-158 · HJ "
               "지시문 2절 · HC-2 위 · 측정 전용) · 묶음 해시 %s" % TREE)
    out.append("")
    out.append("만든 명령: `python3 -I -B 05_external/tools/q130_hj.py --src "
               "<git archive 사본의 03_src> --tree %s <경로 목록> "
               "05_external/results/HJ0_report.txt --review 08_output/external`"
               " — 경로 목록은 `find 05_external/data 00_test -name '*.docx' ! "
               "-name '~$*' | LC_ALL=C sort`" % TREE[:8])
    out.append("")
    out.append("경로 %d · 변환 %d · 건너뜀 %d — %s"
               % (total, len(docs), len(skipped),
                  " · ".join("%s (%s)" % item for item in skipped) or "없음"))
    grade_text = []
    for cand, name in READINGS:
        got = collections.Counter(g for doc in docs
                                  for g in doc.before[cand][0].values())
        grade_text.append("%s — 확정 %d · 약함 %d · 아님 %d"
                          % (name, got[CONFIRMED], got[WEAK], got[NONE]))
    out.append("같은 집합 (Q-129) — `q129.measure` 의 구성원 %d · Q-127 변형 A 꼴 "
               "%d · HC-2 꼴 키 %d. HC-2 등급: %s"
               % (members, counts[0], counts[1], " / ".join(grade_text)))
    out.append("확인 ㉥ — 이 도구의 꼴 판정을 묶음 없이 돌리면 `q129.judge` 와 "
               "문단마다 같다: 계산 %d × 구성원 %d · 어긋남 0. 확인 ㉦ — 본문 "
               "흐름 %d블록이 `q129.measure` 의 흐름과 같다 · 어긋남 0 "
               "(둘 다 어긋나면 멈춘다)"
               % (len(WAYS), members,
                  sum(len(doc.base.flow) for doc in docs)))
    out.append("읽는 법 — **본 값** = ㈑ 막힌 꼴을 D 후보에서 뺀 읽기(사용자 "
               "2026-12-14 · D-159 보충 셋째) · **참고** = ㈑ 막힌 꼴도 든 "
               "읽기(2-3 의 6 의 처음 글자 · Q-129 의 본 값). ⓐ~ⓗ 는 본 값 "
               "위에서 하나씩 바꾼 계산이다(맨 끝 절). 문서 이름은 "
               "`05_external/data/` · `.docx` 를 떼고 docx-corpus 해시를 12자로 "
               "줄인 것이다. 상태 글자 — `제목 hN`(내리기 전 트리의 제목 · 수준은 "
               "그 등급으로 사본 `headings.label` 을 부른 값) · `내림 (꼴)` · "
               "`묶음 …`(묶음의 앞 문단) · `묶음의 뒤` · 등급(약함 · 아님)")
    out.append("")
    for section in (_section1, _section1b, _section2, _section3, _section4,
                    _section5, _section_beside, _section_legal,
                    _section_changed, _section_forks):
        out.extend(section(docs))
    return out


def _section1(docs):
    out = ["## ① 같은 수준으로 붙은 후보 쌍 · 연속 길이", ""]
    out.append("후보 = 각 읽기의 D 후보 집합 가운데 본문 흐름의 문단(문서 제목 "
               "뺌 · 글자 없는 선언 제목 포함 — ⓑ). 붙은 쌍 = 흐름 차례로 이웃한 "
               "두 후보 사이가 모두 빈 문단")
    out.append("")
    rows = []
    names = [name for _, name in READINGS]
    labels = (("items", "후보"), ("pairs", "붙은 쌍"),
              ("down", "  수준이 내려감"), ("same", "  같은 수준"),
              ("up", "  위 수준이 바로 옴"),
              ("same2", "같은 수준 쌍 — 정확히 둘인 연속 (쌍 = 연속)"),
              ("same3", "같은 수준 쌍 — 셋 이상 연속 (쌍)"))
    for key, label in labels:
        rows.append([label] + [sum(hj.shape[key] for _, hj in _ways(docs, n))
                               for n in names])
    rows.append(["같은 수준 쌍이 있는 문서"] + [
        sum(1 for _, hj in _ways(docs, n) if hj.shape["same"]) for n in names])
    out.extend(_table(("값", "본 값", "참고"), rows))
    out.append("")
    out.append("연속 길이 분포 — 같은 수준으로 붙어 이어진 최대 묶음 (길이 1 은 "
               "이웃과 같은 수준으로 붙지 않은 후보)")
    out.append("")
    dist = [collections.Counter(n for _, hj in _ways(docs, name)
                                for n in hj.runs) for name in names]
    rows = []
    for length in sorted(set(dist[0]) | set(dist[1])):
        row = [length]
        for got in dist:
            row += [got.get(length, 0), got.get(length, 0) * length,
                    got.get(length, 0) * (length - 1)]
        rows.append(row)
    out.extend(_table(("길이", "연속 (본)", "후보 (본)", "쌍 (본)",
                       "연속 (참고)", "후보 (참고)", "쌍 (참고)"), rows))
    out.append("")
    return out


def _section1b(docs):
    out = ["## ①′ 지시문의 사전 기대값과 견줌", ""]
    out.append("사전 기대값은 지시문 3절의 글자(HC 적용 전 제목 판정 · 참고용)다. "
               "같은 셈을 이 사본(HC-1)의 제목 · HC-2 의 제목 · HJ 후보에 건다. "
               "제목 열 = 본문 흐름의 라벨(선언 — 글자 없는 것 포함 · 확정 · 문서 "
               "제목 뺌). 빈 절 줄은 1절의 문법으로 바로 뒤 제목만 본다 — 후보 "
               "열은 등급 전이라 빈 절을 세지 않는다. 둘째 열은 첫째 열을 "
               "제목 문단 안의 그림 등을 내용으로 세지 않고(ⓗ) 다시 센 것")
    out.append("")
    cols = ["HC-1 제목 (사본)", BARE]
    for _, name in READINGS:
        cols.append("HC-2 제목 (%s)" % name)
    for _, name in READINGS:
        cols.append("HJ 후보 (%s)" % name)
    labels = (("pairs", "붙은 쌍"), ("down", "  수준이 내려감"),
              ("same", "  같은 수준"), ("up", "  위 수준이 바로 옴"),
              ("same2", "같은 수준 — 정확히 둘 (쌍)"),
              ("same3", "같은 수준 — 셋 이상 연속 (쌍)"),
              ("two_text", "정확히 둘 가운데 둘 다 글자"),
              ("two_plain", "  그 가운데 뒤가 자기 번호로 시작하지 않음"),
              ("two_plain_docs", "    그 쌍의 문서"),
              ("empty_su", "앞 제목이 빈 절 (같은 수준 + 위 수준 · 문서 끝 뺌)"),
              ("empty_end", "문서 끝 빈 절"))
    rows = []
    for key, label in labels:
        if key == "two_plain_docs":
            rows.append([label, EXPECTED[key]] + [
                sum(1 for doc in docs if doc.shapes[col]["two_plain"])
                for col in cols])
            continue
        rows.append([label, EXPECTED.get(key, "-")] + [
            "-" if key.startswith("empty") and col.startswith("HJ")
            else sum(doc.shapes[col][key] for doc in docs) for col in cols])
    out.extend(_table(["값", "사전 기대 (HC 전)"] + cols, rows))
    out.append("")
    out.append("HJ 후보 열의 같은 수준 붙은 쌍 — 앞 + 뒤 의 HC-2 등급 (선언 · 빈 "
               "선언 · 확정 · 약함 · 아님)")
    out.append("")
    rows = []
    for _, name in READINGS:
        got = collections.Counter()
        for _, hj in _ways(docs, name):
            got.update(hj.pair_kinds)
        rows.append([name, sum(got.values()), _ranked(got)])
    out.extend(_table(("읽기", "같은 수준 붙은 쌍", "앞 + 뒤"), rows))
    out.append("")
    old = {(doc.rel, a): (doc, a, b) for doc in docs for a, b in doc.hc1_pairs}
    new = {(doc.rel, one.first): (doc, one.first, one.second)
           for doc, one in _bundle_rows(docs, MAIN_NAME)}
    same = [key for key in old if key in new and old[key] == new[key]]
    only_old = [old[key] for key in old if old.get(key) != new.get(key)]
    only_new = [new[key] for key in new if new.get(key) != old.get(key)]
    out.append("쌍 단위 — HC-1 제목에서 묶음 조건(정확히 둘 · 둘 다 글자 · 뒤 번호 "
               "없음)을 넘는 쌍 %d · HJ 본 값의 묶음 %d · 같은 쌍 %d · HC-1 에만 "
               "%d · HJ 에만 %d. 까닭 칸은 HJ 본 값에서 그 쌍이 묶이지 않은 "
               "까닭(후보 아님 · 연속 길이)과 HC-1 에서 쌍이 아니던 까닭"
               % (len(old), len(new), len(same), len(only_old),
                  len(only_new)))
    out.append("")
    for title, part, why in (("HC-1 에만", only_old, _why_lost),
                             ("HJ 에만", only_new, _why_new)):
        out.append("### %s — %d" % (title, len(part)))
        out.append("")
        if part:
            out.extend(_table(
                ("#", "문서", "앞 경로", "앞 글자", "뒤 글자", "HC-1",
                 "HJ 본 값", "까닭"),
                [(n, _name(doc.rel), a, _show(doc.text.get(a, ""), 40),
                  _show(doc.text.get(b, ""), 40),
                  "%s / %s" % (doc.hc1.get(a, "-"), doc.hc1.get(b, "-")),
                  "%s / %s" % (_status(doc.ways[MAIN_NAME], a),
                               _status(doc.ways[MAIN_NAME], b)),
                  why(doc, a, b))
                 for n, (doc, a, b) in enumerate(part, 1)]))
            out.append("")
    return out


def _why_lost(doc, a, b) -> str:
    run = doc.ways[MAIN_NAME].runlen
    if a not in run or b not in run:
        return "후보 아님 (%s)" % " · ".join(
            side for side, path in (("앞", a), ("뒤", b)) if path not in run)
    return "연속 길이 %d / %d" % (run[a], run[b])


def _why_new(doc, a, b) -> str:
    run = doc.hc1_run
    if a not in run or b not in run:
        return "HC-1 제목 아님 (%s)" % " · ".join(
            side for side, path in (("앞", a), ("뒤", b)) if path not in run)
    return "HC-1 연속 길이 %d / %d" % (run[a], run[b])


BUNDLE_HEAD = ("#", "문서", "앞 경로", "앞 글자", "뒤 글자", "출처", "앞 갈래",
               "사이", "HC-2", "HJ · D1", "수준")


def _bundle_table(rows, name, keep):
    return [(n, _name(doc.rel), one.first, _show(one.ftext, keep),
             _show(one.stext, keep), one.source, one.lead, one.gap,
             one.before,
             "%s · D1 %s" % (NAME[one.grade], "있음" if one.d1 else "없음"),
             _level_text(doc.ways[name].levels.get(one.first), one.grade))
            for n, (doc, one) in enumerate(rows, 1)]


def _bkey(item):
    return item[0].rel, item[1].first, item[1].second


def _dkey(row):
    return row[0].rel, row[2].path


def _bundle_diff(per, keep):
    out = []
    main = {_bkey(item) for item in per[MAIN_NAME]}
    ref = {_bkey(item) for item in per[REF_NAME]}
    for title, name, other in (("참고에만 있는 묶음", REF_NAME, main),
                               ("본 값에만 있는 묶음", MAIN_NAME, ref)):
        part = [item for item in per[name] if _bkey(item) not in other]
        out.append("### %s — %d" % (title, len(part)))
        out.append("")
        if part:
            out.extend(_table(BUNDLE_HEAD, _bundle_table(part, name, keep)))
            out.append("")
    graded = {_bkey(item): item[1].grade for item in per[REF_NAME]}
    moved = [item for item in per[MAIN_NAME] if _bkey(item) in graded
             and graded[_bkey(item)] != item[1].grade]
    out.append("두 읽기에 다 있는 묶음 %d — 그 가운데 HJ 등급이 다른 것 %d%s"
               % (len(main & ref), len(moved), "".join(
                   " · %s %s (본 값 %s · 참고 %s)"
                   % (_name(doc.rel), one.first, NAME[one.grade],
                      NAME[graded[_bkey((doc, one))]]) for doc, one in moved)))
    out.append("")
    return out


def _section2(docs):
    out = ["## ② 묶기", ""]
    rows = []
    names = [name for _, name in READINGS]
    per = {name: _bundle_rows(docs, name) for name in names}
    drop = {name: collections.Counter(why for _, hj in _ways(docs, name)
                                      for why, _, _ in hj.dropped)
            for name in names}
    rows.append(["길이 2 연속"] + [
        sum(hj.shape["same2"] for _, hj in _ways(docs, n)) for n in names])
    rows.append(["**묶음**"] + [len(per[n]) for n in names])
    rows.append(["  문서"] + [_where(per[n]) for n in names])
    for source in BUNDLE_SOURCES:
        rows.append(["  출처 " + source] + [
            sum(1 for _, one in per[n] if _bfamily(one.source) == source)
            for n in names])
    for lead in ("선언", "A 문단", "꼴"):
        rows.append(["  앞 문단의 갈래 " + lead] + [
            sum(1 for _, one in per[n] if one.lead == lead) for n in names])
    for grade in (CONFIRMED, WEAK, NONE):
        rows.append(["  묶음의 HJ 등급 " + NAME[grade]] + [
            sum(1 for _, one in per[n] if one.grade == grade) for n in names])
    rows.append(["  묶음 D1 (뒤 문단 다음부터)"] + [
        sum(1 for _, one in per[n] if one.d1) for n in names])
    for gap in GAPS:
        rows.append(["  사이 나눔 — " + gap] + [
            sum(1 for _, one in per[n] if gap in one.gap) for n in names])
    rows.append(["  사이 나눔 — 없음"] + [
        sum(1 for _, one in per[n] if one.gap == "-") for n in names])
    for why in WHY:
        rows.append(["빠짐 " + why] + [drop[n].get(why, 0) for n in names])
    out.extend(_table(("값", "본 값", "참고"), rows))
    out.append("")
    out.append("### 묶음 전체 목록 — 본 값 %d (흐름 차례)" % len(per[MAIN_NAME]))
    out.append("")
    out.append("HC-2 = 묶기 전 등급(앞 / 뒤 — 선언은 `선언`) · 앞 갈래 = 앞 문단이 "
               "선언 · A 문단 · 꼴 구성원 · HJ = 묶음의 등급 · D1 = 뒤 문단 "
               "다음부터 · 수준 = 묶음의 수준 · 사이 = 두 문단 사이의 쪽 · 구역 "
               "나눔(기록만)")
    out.append("")
    out.extend(_table(BUNDLE_HEAD, _bundle_table(per[MAIN_NAME], MAIN_NAME,
                                                 KEEP)))
    out.append("")
    out.extend(_bundle_diff(per, KEEP))
    return out


def _section3(docs):
    out = ["## ③ 내리기", ""]
    names = [name for _, name in READINGS]
    rows = []
    heads = {n: [head for _, hj in _ways(docs, n) for head in hj.heads]
             for n in names}
    per = {n: _demoted_rows(docs, n) for n in names}
    rows.append(["내리기 전 제목"] + [len(heads[n]) for n in names])
    for source in SOURCES:
        rows.append(["  출처 " + source] + [
            sum(1 for head in heads[n] if _family(head.source) == source)
            for n in names])
    rows.append(["**내림**"] + [len(per[n]) for n in names])
    rows.append(["  문서"] + [_where(per[n]) for n in names])
    for source in SOURCES:
        rows.append(["  출처 " + source] + [
            sum(1 for row in per[n] if _family(row[2].source) == source)
            for n in names])
    rows.append(["  선언을 든 것 (선언 + 선언을 든 묶음)"] + [
        sum(1 for row in per[n] if _is_declared(row[2])) for n in names])
    for cat in CATS:
        rows.append(["  꼴 " + cat] + [
            sum(1 for row in per[n] if row[3] == cat) for n in names])
    rows.append(["내린 뒤 제목"] + [len(heads[n]) - len(per[n])
                                for n in names])
    rows.append(["내린 뒤 남은 빈 절 (규칙상 0)"] + [
        sum(hj.left for _, hj in _ways(docs, n)) for n in names])
    out.extend(_table(("값", "본 값", "참고"), rows))
    out.append("")
    out.append("꼴 × 출처 — 본 값")
    out.append("")
    cross = collections.Counter((row[3], _family(row[2].source))
                                for row in per[MAIN_NAME])
    out.extend(_table(("꼴",) + SOURCES + ("합",), [
        [cat] + [cross.get((cat, s), 0) for s in SOURCES]
        + [sum(cross.get((cat, s), 0) for s in SOURCES)] for cat in CATS]))
    out.append("")
    out.append("상위 문서 %d — 본 값 (내림 수 · 같으면 이름 차례)" % TOP_DOCS)
    out.append("")
    tally = []
    for doc, hj in _ways(docs, MAIN_NAME):
        if not hj.demoted:
            continue
        got = collections.Counter(_family(head.source)
                                  for head, _, _ in hj.demoted)
        tally.append((len(hj.demoted), _name(doc.rel), got, len(hj.heads),
                      collections.Counter(cat for _, cat, _ in hj.demoted)))
    tally.sort(key=lambda item: (-item[0], item[1]))
    out.extend(_table(("#", "문서", "내림", "선언", "추론", "묶음",
                       "내리기 전 제목", "꼴"),
                      [(n, name, count, got["선언"], got["추론"], got["묶음"],
                        whole, _count(cats, [c for c in CATS if cats[c]]))
                       for n, (count, name, got, whole, cats)
                       in enumerate(tally[:TOP_DOCS], 1)]))
    out.append("")
    return out


DECL_HEAD = ("#", "문서", "경로", "글자", "수준", "출처", "꼴", "다음 제목")


def _declared_rows(docs, name):
    return [row for row in _demoted_rows(docs, name) if _is_declared(row[2])]


def _next_source(hj, nxt) -> str:
    return _family(hj.heads[nxt].source) if nxt >= 0 else "문서 끝"


def _declared_table(rows, keep):
    out = []
    for n, (doc, hj, head, cat, nxt) in enumerate(rows, 1):
        if nxt >= 0:
            other = hj.heads[nxt]
            then = "%s %s %s" % (_level_text(hj.levels.get(other.path)),
                                 other.source, _show(other.text, 30))
        else:
            then = "(문서 끝)"
        out.append((n, _name(doc.rel), head.path, _show(head.text, keep),
                    _level_text(hj.levels.get(head.path)), head.source, cat,
                    then))
    return out


def _section4(docs):
    out = ["## ④ 선언 제목이 내려가는 것", ""]
    main = _declared_rows(docs, MAIN_NAME)
    ref = _declared_rows(docs, REF_NAME)
    out.append("본 값 %d (%d문서) · 참고 %d (%d문서) — 전체 목록은 "
               "`_HJ0_선언내림.md`. 선언 = 선언 라벨 하나 또는 선언을 든 묶음. "
               "다음 제목 = 내리기 전 트리에서 그 제목을 빈 절로 만든 제목"
               "(수준 · 출처 · 글자)"
               % (len(main), _where(main), len(ref), _where(ref)))
    out.append("")
    out.append("꼴 × 다음 제목의 출처 — 본 값")
    out.append("")
    nexts = ("선언", "추론", "묶음", "문서 끝")
    cross = collections.Counter((row[3], _next_source(row[1], row[4]))
                                for row in main)
    out.extend(_table(("꼴",) + nexts + ("합",), [
        [cat] + [cross.get((cat, s), 0) for s in nexts]
        + [sum(cross.get((cat, s), 0) for s in nexts)] for cat in CATS]))
    out.append("")
    rng = random.Random(SEED)
    position = {id(row[2]): n for n, row in enumerate(main)}
    picked = sorted(rng.sample(main, min(SAMPLE, len(main))),
                    key=lambda row: position[id(row[2])])
    out.append("### 본 값 — 무작위 %d (씨앗 %d · 문서 차례)"
               % (len(picked), SEED))
    out.append("")
    out.extend(_table(DECL_HEAD, _declared_table(picked, KEEP)))
    out.append("")
    keys_main = {_dkey(row) for row in main}
    keys_ref = {_dkey(row) for row in ref}
    only_ref = [row for row in ref if _dkey(row) not in keys_main]
    only_main = [row for row in main if _dkey(row) not in keys_ref]
    out.append("참고에만 있는 것 %d · 본 값에만 있는 것 %d"
               % (len(only_ref), len(only_main)))
    out.append("")
    for title, part in (("참고에만", only_ref), ("본 값에만", only_main)):
        if part:
            out.append("### %s — %d" % (title, len(part)))
            out.append("")
            out.extend(_table(DECL_HEAD, _declared_table(part, KEEP)))
            out.append("")
    return out


ROW_HEAD = ("경로", "글자", "전 (HC-2 본 값)", "후 (HJ 본 값)",
            "전 (참고)", "후 (참고)")


def _listing_rows(doc, keep):
    return [(path, _show(text, keep), a, b,
             "=" if (c, d) == (a, b) else c, "=" if (c, d) == (a, b) else d)
            for path, text, a, b, c, d in doc.rows]


def _listed(docs):
    """⑤ 의 문서 — sample 이 먼저, 그다음 한글 문서 (sample 은 한 번)."""
    return ([doc for doc in docs if doc.rel == SAMPLE_DOC]
            + [doc for doc in docs
               if doc.rel != SAMPLE_DOC and doc.hangul >= HANGUL_SHARE])


def _moved(doc) -> bool:
    return any(hj.bundles or hj.demoted for name, hj in doc.ways.items()
               if name in (MAIN_NAME, REF_NAME))


def _section5(docs):
    out = ["## ⑤ sample · 한글 문서의 전후 제목", ""]
    listed = _listed(docs)
    korean = [doc for doc in docs if doc.hangul >= HANGUL_SHARE]
    bare = [doc for doc in listed if not doc.rows and not _moved(doc)]
    out.append("한글 문서 = 공백 아닌 본문 글자의 30%% 이상이 한글 음절 — %d문서"
               "(sample 은 %s). 전후 목록은 전이나 후가 제목(선언 · 확정) · "
               "묶음 · 내림인 문단이고, 참고 칸의 `=` 는 본 값과 같음이다. 문서 "
               "전부의 목록은 `_HJ0_한글_전후.md` 에 있고 여기에는 sample 과 "
               "묶음이나 내림이 있는 문서의 목록을 싣는다"
               % (len(korean), "그 가운데 하나다" if any(
                   doc.rel == SAMPLE_DOC for doc in korean) else "따로 든다"))
    out.append("")
    out.append("제목이 전후 모두 없는 문서 %d: %s"
               % (len(bare), " · ".join(_name(doc.rel) for doc in bare)
                  or "-"))
    out.append("")
    rows = [_listing_summary(doc) for doc in listed if doc not in bare]
    out.extend(_table(("문서", "한글", "제목 전 → 후 (본)", "묶음 (본)",
                       "내림 (본)", "제목 전 → 후 (참고)", "묶음 (참고)",
                       "내림 (참고)"), rows))
    out.append("")
    for doc in listed:
        if doc.rel != SAMPLE_DOC and not _moved(doc):
            continue
        out.append("### %s (한글 %.2f)" % (doc.rel, doc.hangul))
        out.append("")
        out.extend(_table(ROW_HEAD, _listing_rows(doc, KEEP)) if doc.rows
                   else ["(제목 없음)"])
        out.append("")
    return out


def _listing_summary(doc):
    row = [_name(doc.rel), "%.2f" % doc.hangul]
    for cand, name in READINGS:
        hj = doc.ways[name]
        row += ["%d → %d" % (doc.before_count[cand],
                             len(hj.heads) - len(hj.demoted)),
                len(hj.bundles), len(hj.demoted)]
    return row


def _section_beside(docs):
    out = ["## 곁 셈 — 제목 바로 뒤의 같은 서식 비후보 문단 (규칙이 아니다)", ""]
    names = [name for _, name in READINGS]
    rows = []
    per = {n: [(doc, row) for doc, hj in _ways(docs, n) for row in hj.beside]
           for n in names}
    rows.append(["제목 바로 뒤 첫 블록이 비후보 글자 문단"] + [
        len(per[n]) for n in names])
    rows.append(["  (굵음, 가운데) 같음 · 하나 이상 켜짐"] + [
        "%d (%d문서)" % (len([1 for _, r in per[n] if r[3]]),
                        len({d.rel for d, r in per[n] if r[3]}))
        for n in names])
    for source in SOURCES:
        rows.append(["    제목 출처 " + source] + [
            len([1 for _, r in per[n] if r[3]
                 and _family(r[0].source) == source]) for n in names])
    rows.append(["  (굵음, 가운데) 그대로 같음 (켜짐 묻지 않음)"] + [
        "%d (%d문서)" % (len([1 for _, r in per[n] if r[4]]),
                        len({d.rel for d, r in per[n] if r[4]}))
        for n in names])
    out.extend(_table(("값", "본 값", "참고"), rows))
    out.append("")
    marked = [(doc, row) for doc, row in per[MAIN_NAME] if row[3]]
    out.append("### 예 — 본 값의 처음 %d (흐름 차례) · legal_021 은 모두"
               % EXAMPLES)
    out.append("")
    picked = marked[:EXAMPLES] + [item for item in marked[EXAMPLES:]
                                  if item[0].rel == LEGAL]
    out.extend(_table(("#", "문서", "제목 경로", "제목 글자", "출처",
                       "다음 글자", "다음 경로"),
                      [(n, _name(doc.rel), row[0].path,
                        _show(row[0].text, 40), row[0].source,
                        _show(row[2], 40), row[1])
                       for n, (doc, row) in enumerate(picked, 1)]))
    out.append("")
    return out


def _section_legal(docs):
    out = ["## legal_021 — `%s` / `%s`" % LEGAL_PAIR, ""]
    doc = next((one for one in docs if one.rel == LEGAL), None)
    if doc is None:
        return out + ["(변환하지 못했거나 목록에 없다)", ""]
    rows = []
    for path, text in doc.legal:
        for cand, name in READINGS:
            hj = doc.ways[name]
            before = doc.before[cand][0]
            bundled = [one for one in hj.bundles
                       if path in (one.first, one.second)]
            rows.append((path, _show(text, 40), name,
                         NAME[before[path]] if path in before else "선언",
                         ("앞" if bundled[0].first == path else "뒤")
                         if bundled else "묶이지 않음",
                         "%s · D1 %s · %s" % (NAME[bundled[0].grade],
                                              "있음" if bundled[0].d1
                                              else "없음", bundled[0].gap)
                         if bundled else "-", _status(hj, path)))
    out.extend(_table(("경로", "글자", "읽기", "HC-2", "묶음",
                       "묶음 등급 · D1 · 사이", "HJ 뒤"), rows))
    out.append("")
    return out


def _section_changed(docs):
    out = ["## 묶기 전 · 뒤 꼴 판정이 다른 꼴", ""]
    out.append("후보 집합은 묶기 전 값이고 꼴 판정은 묶음을 넣은 통계로 한 번 "
               "한다(2-4). 그 통계에서 (꼴 후보, 반대 증거) 가 묶기 전과 다른 꼴 — "
               "계산마다")
    out.append("")
    rows = []
    for name, _ in WAYS:
        for doc, hj in _ways(docs, name):
            for key, before, after in hj.changed:
                rows.append((name, _name(doc.rel),
                             q127._key_text((doc.rel,) + key),
                             "후보 %s · 반대 %s" % before,
                             "후보 %s · 반대 %s" % after))
    out.extend(_table(("계산", "문서", "꼴 키", "묶기 전", "묶기 뒤"), rows)
               if rows else ["(없음)"])
    out.append("")
    return out


def _section_forks(docs):
    out = ["## 정의가 갈리는 자리 — 계산마다의 수와 본 값과의 차이", ""]
    rows = []
    for name, _ in WAYS:
        part = _demoted_rows(docs, name)
        bundles = _bundle_rows(docs, name)
        heads = sum(len(hj.heads) for _, hj in _ways(docs, name))
        rows.append((name, len(bundles),
                     sum(1 for _, one in bundles if one.grade == CONFIRMED),
                     len(part), sum(1 for row in part if _is_declared(row[2])),
                     heads - len(part),
                     sum(hj.left for _, hj in _ways(docs, name)),
                     sum(len(hj.changed) for _, hj in _ways(docs, name)),
                     len(_differ(docs, name))))
    out.extend(_table(("계산", "묶음", "확정 묶음", "내림", "선언 내림",
                       "내린 뒤 제목", "남은 빈 절", "묶기 전 · 뒤 판정이 다른 꼴",
                       "본 값과 상태가 다른 문단"), rows))
    out.append("")
    out.append("상태 = 제목 hN · 내림 (꼴) · 묶음 … · 묶음의 뒤 · 등급. 아래는 "
               "계산마다 본 값과 상태가 다른 문단 — 처음 %d (흐름 차례)"
               % DIFF_ROWS)
    out.append("")
    for name, _ in WAYS[1:]:
        part = _differ(docs, name)
        out.append("### %s — %d문단 · %d문서" % (name, len(part),
                                               len({doc.rel for doc, _ in
                                                    part})))
        out.append("")
        if part:
            out.extend(_table(
                ("#", "문서", "경로", "글자", "본 값", "그 값"),
                [(n, _name(doc.rel), path, _show(doc.text.get(path, ""), KEEP),
                  _status(doc.ways[MAIN_NAME], path),
                  _status(doc.ways[name], path))
                 for n, (doc, path) in enumerate(part[:DIFF_ROWS], 1)]))
            out.append("")
    return out


def _differ(docs, name):
    """계산 `name` 에서 본 값과 상태가 다른 문단 — [(문서, 경로)] 흐름 차례."""
    out = []
    for doc in docs:
        main, other = doc.ways[MAIN_NAME], doc.ways[name]
        paths = set(_statuses(main)) | set(_statuses(other))
        paths.update(path for path, grade in main.grades.items()
                     if other.grades.get(path) != grade)
        differ = [path for path in paths
                  if _status(main, path) != _status(other, path)]
        out.extend((doc, path) for path in sorted(
            differ, key=lambda path: doc.order.get(path, -1)))
    return out


# ── 사람 확인 목록 ──────────────────────────────────────────────────────

def review(docs, folder):
    """사람 확인 목록 셋 — 묶음 · 선언 내림 · 한글 문서 전후."""
    per = {name: _bundle_rows(docs, name) for _, name in READINGS}
    lines = ["# HJ-0 묶음 전체 목록 — 사본 03_src %s…" % TREE[:8], "",
             "본 값 = ㈑ 막힌 꼴을 뺀 읽기 · 참고 = 막힌 꼴도 든 읽기. 칸은 "
             "`HJ0_report.txt` ② 와 같다", "",
             "## 본 값 — %d" % len(per[MAIN_NAME]), ""]
    lines.extend(_table(BUNDLE_HEAD, _bundle_table(per[MAIN_NAME], MAIN_NAME,
                                                   REVIEW_KEEP)))
    lines.append("")
    lines.extend(_bundle_diff(per, REVIEW_KEEP))
    _write(folder, "_HJ0_묶음.md", lines)
    main = _declared_rows(docs, MAIN_NAME)
    ref = _declared_rows(docs, REF_NAME)
    keys_main = {_dkey(row) for row in main}
    keys_ref = {_dkey(row) for row in ref}
    lines = ["# HJ-0 선언 제목이 내려가는 것 — 사본 03_src %s…" % TREE[:8], "",
             "본 값 %d · 참고 %d. 칸은 `HJ0_report.txt` ④ 와 같다"
             % (len(main), len(ref)), "", "## 본 값 — 전부", ""]
    lines.extend(_table(DECL_HEAD, _declared_table(main, REVIEW_KEEP)))
    lines.append("")
    for title, part in (
            ("참고에만", [r for r in ref if _dkey(r) not in keys_main]),
            ("본 값에만", [r for r in main if _dkey(r) not in keys_ref])):
        lines.extend(["## %s — %d" % (title, len(part)), ""])
        if part:
            lines.extend(_table(DECL_HEAD, _declared_table(part,
                                                           REVIEW_KEEP)))
            lines.append("")
    _write(folder, "_HJ0_선언내림.md", lines)
    lines = ["# HJ-0 sample · 한글 문서 전후 제목 — 사본 03_src %s…"
             % TREE[:8], "",
             "한글 문서 = 공백 아닌 본문 글자의 30% 이상이 한글 음절. 전 = "
             "HC-2 등급 · 후 = HJ(묶기 · 내리기). 참고 칸의 `=` 는 본 값과 "
             "같음", ""]
    for doc in _listed(docs):
        lines.extend(["## %s (한글 %.2f)" % (doc.rel, doc.hangul), ""])
        lines.extend(_table(ROW_HEAD, _listing_rows(doc, REVIEW_KEEP))
                     if doc.rows else ["(제목 없음)"])
        lines.append("")
    _write(folder, "_HJ0_한글_전후.md", lines)


def _write(folder, filename, lines):
    with io.open(os.path.join(folder, filename), "w", encoding="utf-8",
                 newline="\n") as handle:
        handle.write("\n".join(lines))


def main() -> int:
    args, folder = list(ARGV), None
    if "--review" in args:
        at = args.index("--review")
        if at + 1 >= len(args):
            raise SystemExit(USAGE)
        folder = os.path.realpath(args[at + 1])
        del args[at:at + 2]
        if not os.path.isdir(folder):
            raise SystemExit("검토 폴더가 없다 — 만들지 않는다: " + folder)
    if len(args) != 3:
        raise SystemExit(USAGE)
    listfile, target = os.path.realpath(args[1]), os.path.realpath(args[2])
    with io.open(listfile, encoding="utf-8") as handle:
        paths = [line.rstrip("\n") for line in handle if line.strip()]
    os.chdir(ROOT)
    docs, skipped = [], []
    for count, rel in enumerate(sorted(paths, key=q127.nfc), 1):
        try:
            docs.append(measure(rel))
        except SystemExit:
            raise
        except Exception as exc:  # noqa: BLE001 — 변환 실패는 건너뛰고 센다
            traceback.print_exc(file=sys.stderr)
            why = str(exc).replace(ROOT + os.sep, "")[:80]
            skipped.append((q127.nfc(rel), "%s: %s" % (type(exc).__name__,
                                                       why)))
        if count % 50 == 0:
            sys.stderr.write("%d/%d\n" % (count, len(paths)))
    # ㉤ — 적재된 word2md 모듈이 모두 사본 안인가
    for name, module in sorted(sys.modules.items()):
        if name == "word2md" or name.startswith("word2md."):
            where = getattr(module, "__file__", None)
            if where and not os.path.realpath(where).startswith(SRC + os.sep):
                raise SystemExit("사본 밖의 모듈: %s %s" % (name, where))
    names = [_name(doc.rel) for doc in docs]
    if len(set(names)) != len(names):
        raise SystemExit("문서 이름이 겹친다 — `_name` 을 고친다")
    lines = render(docs, skipped, len(paths))
    with io.open(target, "w", encoding="utf-8", newline="\n") as out:
        out.write("\n".join(lines) + "\n")
    if folder is not None:
        review(docs, folder)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
