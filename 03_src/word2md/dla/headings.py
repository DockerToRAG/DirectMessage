# -*- coding: utf-8 -*-
"""제목 라벨. **라벨만 붙인다.** 승격과 번호 제거는 정규화 층의 일이다.

## 두 경로를 같은 척도에 올린다

수준을 선언에서 얻는 길과 추론하는 길이 있는데, 둘을 **같은 눈금(tier)** 으로
적고 마지막에 한 번만 정렬한다.

    outlineLvl   →  tier = 선언값
    w:name 'heading N'  →  tier = N - 1      (outlineLvl 눈금에 맞춤)
    w:name 'title'      →  tier = -1         (문서 제목은 절보다 위)
    번호 세그먼트 깊이 d  →  tier = d - 1      (`1.`→0, `1.1`→1)
    번호 없는 후보        →  tier = 0          (번호 절과 형제 · D-16)

    level = tier - min(tier) + 1

`title` 눈금은 **문서 제목 하나만** 받는다 — 선언된 본문 제목보다 앞의, 글자가
있는 Title 스타일 문단 가운데 첫째다. 나머지 Title 스타일 문단(글자 없는 것
포함)과 문서 제목 앞의 추론 제목은 일반 문단이다 (D-133 · D-144 · `label`).

이 정렬 하나가 `Title` 기준점 문제를 없앤다. 실측: `L1_naive_spec` 은
`Title`(-1) · `Heading 1`(0) · `Heading 2`(1) · `Heading 3`(2) 를 써서
정렬 후 1·2·3·4 가 되고 정답지와 같다. `L1_spec02` 는 `outlineLvl`
0·1·2·3 을 써서 그대로 1·2·3·4 가 된다. **문서별 예외가 없다.**

눈금을 안 맞추면 어떻게 되는가: `heading 1` 을 tier 1 로 적으면 `outlineLvl`
0 과 같은 수준인데 숫자가 달라지고, 두 경로가 섞인 문서에서 계층이 어긋난다.

## 선언 제목이 하나도 없는 문서 — 크기 순위 (D-134 ②)

선언이 없으면 견줄 눈금이 없으므로 **문서 안의 크기 순위**로 수준을 정한다.
키는 `(크기 — 큰 것이 위, 번호 깊이)` 이고 그 사전순의 **촘촘한 순위**가
눈금이다 (`_by_size`). 번호는 같은 크기를 가르는 데만 쓴다.

선언과 추론이 섞인 문서는 위의 눈금 그대로다 — 추론 제목의 수준을 크기로
바꾸지 않는다 (D-134 ②).

글자 크기가 선언되지 않은 추론 제목은 **본문 크기로 본다** (D-154 보충).
"굵게 + 점이 있는 번호" 로 인정된 제목은 본문보다 크지 않아도 되므로 크기가
없을 수 있다.

## 인정 신호는 둘이다 (D-134 ① · D-154)

    본문 최빈 크기보다 큼
    전체 굵게 **그리고** 점이 있는 번호로 시작 (마디 1~2자리 · 끝이 탭 + 숫자가 아님)

둘째는 **두 조건이 함께일 때만** 인정한다 — 굵게만, 번호만으로는 제목이
아니다 (`is_candidate`).

## 임계값이 없다

후보 선별의 관문은 전부 불리언이고, 양적인 것은 길이와 크기 둘인데 둘 다
**그 문서에서 유도한 값**과 견준다 — 길이는 본문 문단 중위길이
(`stats.median_len`), 크기는 본문 최빈 크기(`stats.body_size`)다. 상수가
없으므로 임계값 스윕으로 분리 불가능한 쌍을 만들 수 없다.

## 제목 후보와 세 등급 (D-155 · HC)

`grade` 가 문단마다 신호를 세고 등급을 매긴다 — **확정**(제목) · **약함**
(절을 열지 않는 굵은 문단) · 아님. 신호는 다섯 묶음이다.

    A  문서가 스스로 적은 것   A4 목차가 가리킨다 · A5 손으로 친 목차 항목 ·
                              A6 제목 스타일에 걸린 자동 번호
    B  서식                   B1 본문보다 큼 · B2~B8 굵게 · 글꼴/색 · 대문자/밑줄 ·
                              앞 간격 최상위 · 가운데 · keepNext · 쪽/구역 나눔
    C  글자                   C1 점 번호 · C3 문장 아님 · C4 머리 낱말
    D  관계                   D1 뒤에 본문 · D2 같은 서식 서명 · D3 번호 이어짐
    E · X  반대 증거           하나라도 있으면 후보가 아니다

    후보 = E · X 없음 ∧ (A4~A6 ∨ B1 ∨ (B2~B8 ∧ (C1 ∨ C4)))
    확정 = 후보 ∧ (D1 ∨ D2 ∨ D3)      약함 = 후보 ∧ D 없음

**선언 문단은 지금 판정 그대로다** (보충 ①) — `declared_tier` 가 잡는 문단과
Title 스타일 문단에는 E · X 도 B · C 도 걸지 않는다. **C3 은 후보를 만들지
않는다** (보충 ②) — 계산해 싣기만 한다. 자동 번호는 **실효 번호**다 (보충 ③ —
`numbers.effective`). 각주 · 미주 · 메모는 E1 이다 (보충 ④). 표 칸은 전부
E1 이다 (D-72 그대로).

D 는 **한 번** 센다. 후보 집합은 지금 판정의 선언 제목과 위의 후보를 합친
것이고, 판정을 고쳐 가며 다시 세지 않는다.

**IR₀ 에 없는 값이 있다.** B3(글꼴 · 색) · B4(대문자 · 밑줄) · B6(가운데)은
스타일 사슬의 값이 IR₀ 에 없으므로 **문단 · 런의 직접 선언만** 본다. 테마
글꼴은 테마 파트를 읽지 않으므로 속성 이름 그대로 견준다.
"""

from __future__ import annotations

import collections
import dataclasses
import re
from typing import Dict, List, Optional, Sequence, Tuple

from .. import ir0
from . import numbers as _numbers
from . import pages as _pages
from . import stats as _stats
from . import tocs as _tocs
from .walk import Site, TableSite

# `1. 개요` · `1.1 적용 범위` · `3.1.1 센서 노드 배치`
# 숫자 뒤에 **공백이 와야** 한다. `2026-09-15` · `130g/km` 은 걸리지 않는다.
_SEGMENT = re.compile(r"^\s*(\d+(?:\.\d+)*)\.?\s+\S")

# **점이 있는 번호** (D-154). `1.` · `1.1` · `12.3.` · `1.2.3` 처럼 마디가
# **1~2자리**이고 점이 하나 이상이며, 번호 뒤에 공백이나 탭이 온다. 점 없는
# 정수(`1 `) · `1)` · `가.` 는 꼴이 아니고, 마디가 셋 이상 자리인 날짜
# (`17.05.2022`)도 꼴이 아니다 — 사용자가 정한 마디 길이다
_DOTTED = re.compile(r"^\s*(\d{1,2}(?:\.\d{1,2})*)(\.?)\s+\S")
# 끝이 **탭 + 숫자**인 줄은 목차 꼴이다 (D-154) — 쪽 번호를 탭으로 띄운 줄
_TOC_TAIL = re.compile(r"\t\s*\d+\s*$")
_HEADING_N = re.compile(r"^heading(\d+)$")

# 스타일이 **제목이 아닌 역할**을 선언한 자리. 제목 후보에서 뺀다.
#
# 빼지 않으면 선언이 추론에 덮인다 (불변식 I3). 실측으로 겪었다 — 스타일의
# `b` 를 합성한 뒤 `caption` 스타일 문단이 "전체가 굵음" 으로 후보가 되어
# 제목 라벨을 받고 캡션 라벨을 덮었다 (차트 4문서 7건, `[그림 N] …`).
# 정답지가 있는 네 문서에는 `caption` 스타일에 `b` 가 없어서 채점으로는
# 보이지 않았고 I3 이 잡았다.
_OTHER_ROLES = ("caption", "quote")

# 선언 수준의 최소. 문서 제목이 절보다 위라는 것만 뜻한다
_TOP = -1

# 이 규칙이 **어느 픽스처를 보고 만들어졌는가.** `captions.TUNED_ON` 과 같은
# 뜻이고 `04_check/labels.py` 가 세 모듈의 것을 모아 낸다.
TUNED_ON = {
    # 번호 없는 추론 제목의 눈금 (D-16)
    "inferred_tier_번호없음": ("sample body[1]", "sample body[5]"),
}
# **`in_table_unwrapped` 를 지웠다** (Q-16). D-72 가 그 규칙을 없앴다 —
# "표에서 풀려 나온 블록은 **선언된 제목만** 제목이 된다" 로 바뀌면서
# 셀 안에서 추론하는 분기가 사라졌다. 규칙이 없는데 과적합 노출 표가
# 그것을 세고 있었고, 그러면 `sample` 이 떠받치는 자리가 실제보다
# 많아 보인다 (Q-07 이 찾았다)


@dataclasses.dataclass(frozen=True)
class Label:
    """문단 하나에 붙은 제목 라벨. `title` 이면 문서 제목이다 (D-133 · D-144)."""

    path: str
    level: int
    source: str        # declared | inferred
    evidence: str      # 수준을 준 경로의 이름
    text: str = ""
    title: bool = False


# **"제목 아님" 의 선언값.** ECMA-376 `ST_DecimalNumber` 에서
# `w:outlineLvl` 의 0~8 이 제목 1~9 이고 **9 가 제목 아님**이다.
# 외부 표준 근거 상수다 (D-63 (a)① · D-69)
NOT_A_HEADING = 9


def declared_tier(site: Site) -> Optional[Tuple[int, str]]:
    """선언에서 오는 눈금. 없으면 `None`.

    **값 9 는 "제목 아님" 이고 실효값에 적용한다** (D-69). 우선순위는
    **문단 직접 지정 > 스타일 사슬**이므로, 문단이 9 를 선언하면 스타일로
    내려가지 않고 바로 `None` 이다 — 그것이 "실효값" 의 뜻이다.

    전에는 9 를 그대로 돌려줘 `level 10` 짜리 제목이 됐다. 실측
    **53블록 · 7문서**(문단 직접 7 · 스타일 사슬 46)이고 **전부 제목으로
    판정됐다**. 값을 선언한 스타일은 `nzHeading5` 21 · `Ednotesubsection`
    14 · `yEdnotesubsection` 3 · `nzEdnotesection` 3 · `nzHeading2` 2 ·
    `ac` 1 이다 (`B1_outline9.txt`).
    """
    para = site.para
    if para.outline is not None:
        if para.outline == NOT_A_HEADING:
            return None
        return para.outline, "문단outlineLvl"
    if para.style.outline is not None:
        if para.style.outline == NOT_A_HEADING:
            return None
        return para.style.outline, "스타일outlineLvl"
    found = _HEADING_N.match(para.style.key)
    if found:
        return int(found.group(1)) - 1, "w:name"
    if para.style.key == "title":
        return _TOP, "Title"
    return None


def blocked_by_outline(site: Site) -> bool:
    """실효 `outlineLvl 9` 가 **추론까지** 막는가 (D-87).

    D-63 (b)는 "선언을 따른다" 를 확정했다. `outlineLvl 9` 는 "이 문단은
    제목이 아니다" 라는 **문서의 명시적 선언**이므로, 그 선언이 있는
    블록을 서식·간격 추론으로 제목으로 만드는 것은 그 원칙과 어긋난다.
    선례는 목차 항목의 `toc N` 으로, 그쪽도 선언 경로까지 막았다.

    **예외 — 스타일 이름이 `heading N` 이나 `Title` 이면 막지 않는다.**
    그 경우는 선언끼리 충돌하는 것이고(이름은 제목, `outlineLvl` 은
    아니라고 말한다) 어느 쪽이 이기는지는 따로 정할 일이다. 지금은 현행을
    유지한다 (사용자 결정 2026-12-04).

    실측 324경로에서 **예외는 0건**이다 (53블록 전부 이름이 제목을
    가리키지 않는다 — `nzHeading5` 는 `styleId` 이고 `w:name` 은 다르다).
    0건이라고 분기를 빼지 않는다 (D-79): 예외에 드는 문서를 만나면
    선언끼리의 충돌이 조용히 한쪽으로 기운다.
    """
    para = site.para
    if para.outline == NOT_A_HEADING:
        pass
    elif para.outline is None and para.style.outline == NOT_A_HEADING:
        pass
    else:
        return False
    key = para.style.key
    if _HEADING_N.match(key) or key == "title":
        return False
    return True


def is_candidate(site: Site, stat: _stats.Stats) -> bool:
    """추론 후보인가 (D-134 ① · D-154).

    **배제는 AND, 인정은 둘 가운데 하나**다. 배제 관문은 전부 불리언이거나
    문서 상대값(`median_len`)이고, 인정 신호는 둘이다.

        본문 최빈 크기(`body_size`)보다 큼
        전체 굵게(`stats.para_bold`) **그리고** 점이 있는 번호로 시작
                                    (`_DOTTED` · 끝이 탭 + 숫자인 줄은 뺀다)

    **둘째는 두 조건이 함께일 때만** 인정한다 (D-154 — D-134 의 부분
    되돌림). 굵게만 · 번호만 · keepNext · 앞 간격 최상위 서열은 여전히
    인정 신호가 아니다 (D-134). 본문보다 크지 않은데 그 신호 하나로 제목이
    된 문단은 표본에서 대부분 제목이 아니었다 — 번호만으로 된 것은 회의록
    항목 · 조항 본문 · 필드 없는 목차 줄 · 주소와 날짜 · 빈칸 양식이었다
    (회의록 §7-10 ①②). 굵은 번호 절 제목(`1. 서론` 꼴)은 둘이 함께라서
    다시 인정한다. 번호는 그 밖에 **수준의 근거로** 쓴다
    (`inferred_tier` · `_by_size`).

    그보다 먼저 **`첫 문단` 신호**를 뺐다 (D-30) — 문단이 스스로 내는
    신호가 아니라 자리뿐이어서 글자가 무엇이든 인정했다.

    **선언은 이 함수를 지나지 않는다.** `label()` 에서 `declared_tier` 가
    먼저 잡으므로 `heading N` · `outlineLvl` · `Title` 은 본문보다 작아도
    제목이다 — 선언은 크기로 막지 않는다 (D-134 ①).
    """
    # **선언이 '제목 아님' 이면 추론도 막는다** (D-87). 다른 관문보다
    # 앞에 둔다 — 뒤에 두면 신호를 먼저 세고 버리게 된다
    if blocked_by_outline(site):
        return False
    para, text = site.para, site.text.strip()
    if not text:
        return False
    if para.numbering is not None:
        return False            # 워드 목록. 번호를 워드가 그린다
    if site.in_table:
        # **표 안에서는 추론하지 않는다** (U-2 규칙 ① · D-72).
        #
        # 전에는 해체 대상 표의 셀을 통과시켰다 — "그 표는 표로 남지 않으니
        # 셀은 본문 흐름" 이라는 근거였다. 코퍼스로 재 보니 그 예외가 올린
        # 제목 **238개 · 21문서**가 **전부 추론**이고, 셋 이상을 낸 표 8개가
        # 그중 190개를 낸다 — 설문 문항 · 용어집 · 제품 표의 **라벨 목록**
        # 이다. 진짜 제목 24개를 함께 잃는 것이 받아들인 비용이다.
        #
        # 선언은 막지 않는다. `declared_tier` 가 `label()` 에서 이 함수
        # **앞에** 있으므로 `heading N` 을 선언한 셀 문단은 그대로 제목이다.
        return False
    if para.style.key in _OTHER_ROLES:
        return False            # 스타일이 다른 역할을 선언했다
    if stat.median_len and len(text) > stat.median_len:
        return False            # 본문보다 길면 제목이 아니다

    size = _stats.para_size(para)
    if (size is not None and stat.body_size is not None
            and size > stat.body_size):
        return True                                             # 본문보다 큼
    return _stats.para_bold(para) and _dotted(text)             # 굵게 + 점 번호


def _dotted(text: str) -> bool:
    """점이 있는 번호로 시작하고 목차 꼴이 아닌가 (D-154)."""
    found = _DOTTED.match(text)
    return (bool(found) and ("." in found.group(1) or found.group(2) == ".")
            and not _TOC_TAIL.search(text))


def inferred_tier(site: Site) -> Tuple[int, str]:
    """후보에서 오는 눈금. 번호가 없으면 **번호 절과 형제**로 본다.

    전에는 최상위(`-1`)로 봤다. 그 가정은 **문서 제목 하나**를 위한 것이었고,
    측정해 보니 코퍼스 전체에서 **한 번도 쓰이지 않은 분기**였다 — 문서 제목은
    전부 `heading 1` 스타일로 선언돼 있어 `declared` 경로로 간다.

    해체 대상 표의 셀까지 보게 되자 처음 쓰였고, **쓰이자마자 틀렸다.**
    `sample` 의 `보고`·`Abstract :`·`Keywords :` 셋이 전부 최상위를 주장해
    `1. 연구 배경` 이하 번호 절이 한 칸씩 밀렸다. 답안은 셋과 번호 절을
    **같은 수준**(형제)으로 둔다.

    그래서 번호세그먼트의 최상위(`1.` → 0)와 같은 눈금을 준다.
    """
    found = _SEGMENT.match(site.text)
    if found:
        return len(found.group(1).split(".")) - 1, "번호세그먼트"
    return 0, "번호없음"


def _by_size(found, stat: _stats.Stats):
    """선언 제목이 **하나도 없는** 문서의 눈금 (D-134 ②).

    키는 `(크기 — 큰 것이 위, 번호 깊이)` 이고 그 사전순의 **촘촘한 순위**를
    눈금으로 준다. 크기는 `is_candidate` 가 견준 것과 같은 `para_size` 이고,
    번호 깊이는 `inferred_tier` 의 눈금이다 — 번호가 없으면 `1.` 과 같은
    깊이다 (D-16).

    선언이 하나라도 있는 문서는 여기 오지 않는다. 크기로 선언 수준을
    대신하지 않는 이유는 선언된 수준끼리 크기가 같거나 거꾸로인 문서가
    있기 때문이다 (회의록 §7-10 ③) — 그런 문서는 표시만 하고 고치지 않는다
    (D-134 ③).

    **크기가 선언되지 않은 제목은 본문 크기로 본다** (D-154 보충). 본문
    크기도 없으면 크기를 모르는 것이므로 크기를 아는 제목들 **아래**에
    둔다 — 키의 첫 칸이 그것을 가른다. 본문 크기가 없는 문서는 본문 문단에
    크기가 하나도 없는 문서이므로, 그때는 모든 제목이 같은 칸에 들고 번호
    깊이만 남는다.
    """
    keys = []
    for site, tier, _evidence, _source in found:
        size = _stats.para_size(site.para)
        if size is None:
            size = stat.body_size
        keys.append((size is None, -(size or 0), tier))
    rank = {key: index for index, key in enumerate(sorted(set(keys)))}
    return [(site, rank[key], "크기순위", source)
            for (site, _tier, _evidence, source), key in zip(found, keys)]


def _title(sites: Tuple[Site, ...], blocked) -> str:
    """문서 제목의 경로. 없으면 빈 값 (D-133 · D-144 ①).

    **선언된 본문 제목(Title 스타일 제외)보다 앞의, 글자가 있는 Title 스타일
    문단 가운데 첫째**다. 본문 흐름만 본다 — 문서 제목은 문서의 맨 위 잎이고
    표 칸에 있지 않다. 자르는 자리도 본문 흐름의 첫 선언 본문 제목이다.

    **글자 없는 Title 스타일 문단은 건너뛴다** — 후보가 아니고 일반 문단이다.
    글자 없는 제목이 절을 열지 않는 것(D-132)과 같은 원칙이다. 건너뛰지
    않으면 빈 문단이 문서 제목 자리를 차지해, 그 앞의 추론 제목이 일반
    문단으로 내려가고 뒤의 글자 있는 Title 이 둘째가 된다 (D-144 감독 보완).

    Title 스타일은 outlineLvl 을 선언해도 본문 제목으로 세지 않는다 — 역할
    선언(Title 스타일)이 서식 템플릿 설정(outlineLvl)보다 우선한다. 그래서
    스타일을 `declared_tier` 보다 먼저 본다. 추론 제목은 자르지 않는다 —
    휴리스틱은 선언을 덮지 않는다.
    """
    for site in sites:
        if site.path in blocked or site.in_table:
            continue
        if site.para.style.key == "title":
            if site.text.strip():
                return site.path
            continue
        if declared_tier(site) is not None:
            return ""
    return ""


def label(sites: Tuple[Site, ...], stat: _stats.Stats, *,
          declared: bool = True, inferred: bool = True,
          blocked=()) -> Tuple[Label, ...]:
    """제목 라벨을 문서 순서로 낸다.

    `declared`·`inferred` 로 경로를 따로 끌 수 있다. 선언 경로를 끄면 추론만
    남으므로, **같은 정답지로 추론 경로를 채점**할 수 있다 — 추론이 필요한
    제목이 정답지에 0건이라는 측정 결과를 우회하는 유일한 길이다.

    ## `blocked` — 목차 구역 (F8-3 · D-67)

    목차 필드의 결과는 **Word 가 본문 제목을 복사해** 만든 것이므로 그 안의
    문단은 본문 제목이 아니다. `toc N` 스타일도 같다 — 그 수준은 **목차의
    수준**이다.

    **선언 경로도 막는다.** 선언을 믿는 원칙(D-63 (b))의 예외가 아니라,
    목차 항목의 선언이 말하는 것이 "본문의 제목" 이 아니기 때문이다.

    제목 판정은 이 함수 **한 곳**이다 (D-01). 그래서 해제도 여기서만 한다.

    ## 문서 제목 — Title 스타일 문단 (D-133 · D-144)

    Title 스타일 문단은 **문서 제목이거나 일반 문단**이다 — 본문 제목이 되지
    않는다. 문서 제목은 `_title` 이 고른 하나이고 눈금은 `_TOP` 이다. 나머지
    Title 스타일 문단은 라벨을 받지 않고 추론에도 들어가지 않는다 (②).
    **문서 제목보다 앞의 추론 제목도 일반 문단이다** (③).

    선언 경로를 끄면(`declared=False`) 이 규칙도 꺼진다 — Title 스타일도
    선언이다.
    """
    title = _title(sites, blocked) if declared else ""
    before = bool(title)       # 아직 문서 제목 앞이다
    found = []
    for site in sites:
        if site.path in blocked:
            continue
        if declared and site.para.style.key == "title":
            if site.path == title:
                found.append((site, _TOP, "Title", "declared"))
                before = False
            continue
        tier = declared_tier(site) if declared else None
        source = "declared"
        if tier is None:
            if before or not inferred or not is_candidate(site, stat):
                continue
            tier, source = inferred_tier(site), "inferred"
        found.append((site, tier[0], tier[1], source))

    if not found:
        return ()
    if not any(source == "declared" for _, _, _, source in found):
        found = _by_size(found, stat)
    base = min(tier for _, tier, _, _ in found)
    return tuple(Label(path=site.path, level=tier - base + 1, source=source,
                       evidence=evidence, text=site.text.strip(),
                       title=site.path == title)
                 for site, tier, evidence, source in found)


# ── 제목 후보와 세 등급 (D-155 · HC) ─────────────────────────────────

# 등급. **약함은 제목 라벨이 아니다** — 절을 열지 않는 문단에 붙는 등급이다
CONFIRMED = "confirmed"
WEAK = "weak"

# 신호의 이름. 기록(`Grade.signals`)과 덤프가 이 차례로 적는다
SIGNALS = ("A4a", "A4b", "A5", "A6", "B1", "B2", "B3", "B4", "B5", "B6",
           "B7", "B8", "C1", "C3", "C4", "D1", "D2", "D3", "E1", "E2",
           "E3", "E4", "E5", "E6", "E7", "E8", "X1", "X2", "X3")
# 하나라도 있으면 후보가 아니다
_AGAINST = ("E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "X1", "X2", "X3")
# 혼자서 후보를 만드는 신호
_ALONE = ("A4a", "A4b", "A5", "A6", "B1")
# 약한 서식. 글자 신호와 **함께일 때만** 후보를 만든다
_FORMAT = ("B2", "B3", "B4", "B5", "B6", "B7", "B8")
# 글자 신호. **C3 은 넣지 않는다** (D-155 보충 ②)
_WORDING = ("C1", "C4")
_RELATION = ("D1", "D2", "D3")

# A6 — 번호 수준이 가리키는 스타일이 제목 스타일인가 (`StyleRef.key` 꼴)
_HEADING_STYLE = re.compile(r"^(heading\d+|title|제목\d+)$")
# C4 — 머리 낱말로 시작한다 (D-155 · 지시문 2-1 의 C4). 영문은 대소문자를
# 가리지 않는다
_HEAD_WORD = re.compile(
    r"^\s*(제\s*\d+\s*[장절조항편부]|부록|Chapter|Section|Part|Appendix|Annex)\b",
    re.IGNORECASE)
# E5 — 글자가 숫자 · 기호뿐이다
_ONLY_MARKS = re.compile(r"[\W\d_]+")
# C3 — 끝에서 떼는 닫는 괄호 · 따옴표와 문장을 끝내는 부호
_CLOSERS = ")]}〉》」』】）〕\"'”’"
_SENTENCE_END = ".?!。"
# 켜고 끄는 속성의 끔 (ECMA-376 `ST_OnOff`)
_OFF = ("0", "false", "off")
# B8 — 최상위 본문 문단의 경로
_TOP_BODY = re.compile(r"^body\[(\d+)\]$")
# 글상자 · 머리말 · 꼬리말 · 각주 · 미주 · 메모 — E1 의 자리 (D-53 · 보충 ④)
_OUTSIDE = ("header", "footer", "footnotes", "endnotes", "comments")


@dataclasses.dataclass(frozen=True)
class Grade:
    """문단 하나의 제목 후보 신호와 등급 (D-155).

    `grade` 는 `CONFIRMED` · `WEAK` · 빈 값(아님)이다. `declared` 면 선언
    문단이고 등급은 지금 판정 그대로다 — 제목 라벨이면 확정이다. `tier` 는
    후보 집합의 눈금이고 후보가 아니면 `None` 이다.
    """

    path: str
    grade: str = ""
    declared: bool = False
    tier: Optional[int] = None
    signals: Tuple[str, ...] = ()


def _order(path: str) -> Tuple[int, ...]:
    """문서 순서를 가르는 키 — 경로의 숫자 열."""
    return tuple(int(x) for x in re.findall(r"\d+", path))


def _text_runs(para: ir0.Paragraph) -> List[ir0.Run]:
    return [run for run in para.inlines
            if isinstance(run, ir0.Run) and run.text.strip()]


def _run_font(run: ir0.Run) -> Tuple[Optional[str], Optional[str]]:
    """런이 **직접** 선언한 글꼴 — `(ascii 자리, eastAsia 자리)`.

    자리마다 테마 속성이 이름 속성보다 앞선다. 선언이 없으면 `None` 이다 —
    스타일 사슬의 글꼴은 IR₀ 에 없다.
    """
    prop = run.props.get("rPr/rFonts")
    if prop is None:
        return None, None
    attrs = dict(prop.attrs)

    def pick(theme: str, plain: str) -> Optional[str]:
        if theme in attrs:
            return attrs[theme]
        return attrs.get(plain)

    return pick("asciiTheme", "ascii"), pick("eastAsiaTheme", "eastAsia")


def _run_color(run: ir0.Run) -> str:
    """런이 직접 선언한 글자 색. 선언이 없거나 `auto` 면 같은 값(`auto`)이다."""
    prop = run.props.get("rPr/color")
    if prop is None:
        return "auto"
    return prop.val or "auto"


def _run_marked(run: ir0.Run) -> bool:
    """런이 직접 대문자(`caps`)나 밑줄(`u` — `none` 아님)을 켰는가."""
    caps = run.props.get("rPr/caps")
    under = run.props.get("rPr/u")
    return ((caps is not None and caps.val not in _OFF)
            or (under is not None and (under.val or "single") != "none"))


def _mode(weights: Dict) -> object:
    """글자 수로 가중한 최빈값. 동점이면 글자 표현이 작은 쪽이다."""
    if not weights:
        return None
    return sorted(weights.items(), key=lambda kv: (-kv[1], str(kv[0])))[0][0]


def _has_picture(inlines) -> bool:
    """인라인(하이퍼링크 · 인라인 `w:sdt` 안 포함)에 그림이나 차트가 있는가."""
    for item in inlines:
        if isinstance(item, (ir0.Drawing, ir0.Chart)):
            return True
        if isinstance(item, ir0.Hyperlink) and _has_picture(item.children):
            return True
        if isinstance(item, ir0.Sdt) and any(
                isinstance(block, ir0.Paragraph)
                and _has_picture(block.inlines) for block in item.blocks):
            return True
    return False


def _sentence(text: str) -> bool:
    """문장으로 끝나는가 — 끝의 닫는 괄호 · 따옴표를 떼고 문장 끝 부호인가."""
    body = text.rstrip().rstrip(_CLOSERS).rstrip()
    return not body or body[-1] in _SENTENCE_END


def _toc_key(text: str) -> str:
    """목차 줄의 항목 글자 — 끝의 탭 + 쪽 번호를 뗀다."""
    return _TOC_TAIL.sub("", text.strip()).strip()


class _Book:
    """문서 하나에서 **한 번** 유도하는 값 — 신호마다 문서를 다시 훑지 않는다.

    A4 의 목차 필드 항목 글자 · A5 의 손으로 친 목차 묶음 · A6 의 번호
    수준 → 스타일 · B3 의 본문 최빈 글꼴과 색 · B8 의 구역 나눔 자리.
    """

    def __init__(self, doc, scope: Sequence[Site], sites: Sequence[Site],
                 blocked) -> None:
        # A4 (나) — 목차 필드 결과 문단의 항목 글자
        self.toc_items = {key for key in (
            _toc_key(site.text) for site in sites
            if any(mark.kind == "TOC" and mark.part == "result"
                   for mark in site.para.fields)) if key}
        # A5 — 목차 필드 밖 · `toc N` 밖에서 끝이 탭 + 숫자인 본문 문단이
        # 셋 이상 이어진 묶음
        self.typed_items, self.typed_lines = set(), set()
        run: List[Site] = []
        for site in tuple(sites) + (None,):
            if (site is not None and site.container in ("body", "cell")
                    and site.path not in blocked
                    and _TOC_TAIL.search(site.text.strip())):
                run.append(site)
                continue
            if len(run) >= 3:
                for one in run:
                    self.typed_lines.add(one.path)
                    key = _toc_key(one.text)
                    if key:
                        self.typed_items.add(key)
            run = []
        # A6 — 번호 수준이 건 스타일(`w:pStyle` 의 styleId)과 그 이름. 스타일
        # 표가 IR₀ 에 없으므로 문서 안 문단들의 `StyleRef` 로 맞댄다
        self.level_style = {}
        if doc is not None:
            for one in doc.numbering_defs:
                self.level_style[one.num_id] = {
                    lvl.ilvl: lvl.style for lvl in one.levels}
        self.style_key: Dict[str, str] = {}
        for site in sites:
            ident = site.para.style.ident
            if ident and ident not in self.style_key:
                self.style_key[ident] = site.para.style.key
        # B3 — 본문 최빈 글꼴과 색. D0 와 같은 집합(표 밖)에서 런 글자 수로
        font, color = {}, {}
        for site in scope:
            if site.in_table:
                continue
            for run in site.para.inlines:
                if isinstance(run, ir0.Run) and run.text:
                    key = _run_font(run)
                    font[key] = font.get(key, 0) + len(run.text)
                    key = _run_color(run)
                    color[key] = color.get(key, 0) + len(run.text)
        self.font = _mode(font)
        self.color = _mode(color)
        # B8 — 구역이 끝난 블록의 **다음** 최상위 블록
        self.after_section = set()
        if doc is not None:
            self.after_section = {one.at + 1 for one in doc.sections
                                  if one.at >= 0}

    def heading_number(self, para: ir0.Paragraph) -> bool:
        """A6 — 실효 번호의 그 수준이 제목 스타일에 걸려 있는가."""
        got = _numbers.effective(para)
        if got is None:
            return False
        ident = self.level_style.get(got[0], {}).get(got[1], "")
        return bool(ident) and bool(
            _HEADING_STYLE.match(self.style_key.get(ident, "")))


def _signals(site: Site, stat: _stats.Stats, book: _Book, blocked,
             caption) -> List[str]:
    """선언 없는 문단 하나의 신호 (D 를 뺀 것). 이름의 차례는 `SIGNALS` 다."""
    para, text = site.para, site.text.strip()
    runs = _text_runs(para)
    on = set()
    # ── A ──
    if any(mark.kind == "start" and mark.name.startswith("_Toc")
           for mark in para.bookmarks):
        on.add("A4a")
    if site.path not in blocked and text:
        if text in book.toc_items:
            on.add("A4b")
        if site.path not in book.typed_lines and text in book.typed_items:
            on.add("A5")
    a6 = book.heading_number(para)
    if a6:
        on.add("A6")
    # ── B ──
    size = _stats.para_size(para)
    if (size is not None and stat.body_size is not None
            and size > stat.body_size):
        on.add("B1")
    whole = _stats.para_bold(para)
    if whole:
        on.add("B2")
    if runs and (all(_run_font(run) != book.font for run in runs)
                 or all(_run_color(run) != book.color for run in runs)):
        on.add("B3")
    if runs and all(_run_marked(run) for run in runs):
        on.add("B4")
    if stat.space_tier(_stats.space_before(para)) == 0:
        on.add("B5")
    jc = para.props.get("pPr/jc")
    if jc is not None and jc.val == "center":
        on.add("B6")
    keep = para.props.get("pPr/keepNext")
    if ((keep is not None and keep.val not in ("0", "false"))
            or para.style.keep_next):
        on.add("B7")
    top = _TOP_BODY.match(site.path)
    if _pages._break_before(para) or (
            top is not None and int(top.group(1)) in book.after_section):
        on.add("B8")
    # ── C ──
    found = _DOTTED.match(text)
    if found and ("." in found.group(1) or found.group(2) == "."):
        on.add("C1")
    if text and not _sentence(text):
        on.add("C3")
    if _HEAD_WORD.match(text):
        on.add("C4")
    # ── E · X ──
    if (site.in_table or getattr(para, "origin", "") == "textbox"
            or site.container in _OUTSIDE):
        on.add("E1")
    if site.path in blocked:
        on.add("E2")
    if caption(text):
        on.add("E3")
    if (para.style.key in _OTHER_ROLES
            or _tocs.TOC_STYLE.match(para.style.own_key)):
        on.add("E4")
    frame = para.props.get("pPr/framePr")
    if ((frame is not None and frame.get("dropCap")) or not text
            or _ONLY_MARKS.fullmatch(text)):
        on.add("E5")
    if _has_picture(para.inlines):
        on.add("E6")
    # 런 하나의 굵음은 `stats.para_bold` 의 규칙 그대로다 — 그 런 하나만 든
    # 문단으로 묻는다 (굵음의 정의를 두 벌로 적지 않는다)
    if not whole and any(
            _stats.para_bold(dataclasses.replace(para, inlines=(run,)))
            for run in runs):
        on.add("E7")
    if _TOC_TAIL.search(text):
        on.add("E8")
    if stat.median_len and len(text) > stat.median_len:
        on.add("X1")
    if blocked_by_outline(site):
        on.add("X2")
    if _numbers.effective(para) is not None and not a6:
        on.add("X3")
    return [name for name in SIGNALS if name in on]


def _caption_shape(text: str) -> bool:
    """E3 — D7b 가 캡션 라벨을 붙이는 글자 꼴인가.

    D7b 의 **라벨을 읽지 않는다** — 같은 글자 꼴(`captions._PATTERN`)을 본다.
    D7b 의 대상은 선언 없는 문단이고 HC 도 선언 없는 문단만 다루므로 두
    집합이 같다. 순수 함수라 패스 의존이 생기지 않는다 (`captions._declared`
    가 `declared_tier` 를 부르는 것과 같은 꼴). `captions` 가 이 모듈을
    import 하므로 여기서는 부를 때 import 한다.
    """
    from . import captions as _captions                    # noqa: PLC0415
    return bool(_captions._PATTERN.match(text))


def grade(doc, scope: Sequence[Site], sites: Sequence[Site],
          tsites: Sequence[TableSite], stat: _stats.Stats,
          labels: Sequence[Label], *, blocked=frozenset(),
          declared: bool = True) -> Tuple[Grade, ...]:
    """`scope` 의 문단마다 신호와 등급을 낸다 (D-155). 문서 순서다.

    `scope` 는 제목을 판정하는 문단(`label` 이 받는 것), `sites` 는 문서의
    **모든** 문단이다 — 본문 흐름(D1)에는 글상자 문단도 들고, 목차 항목
    (A4 · A5)은 문서 어디서 오든 센다. `labels` 는 지금 판정의 제목 라벨이고
    그 가운데 **선언 제목**이 후보 집합에 든다.

    `declared` 를 끄면 선언 문단도 선언 없는 문단처럼 센다 — `label` 의
    `declared` 와 같은 뜻이다.

    **문서 제목보다 앞의 문단은 후보가 아니다** — 문서 제목 앞의 추론
    제목은 일반 문단이다 (D-144 ③ 그대로).
    """
    title = _title(tuple(scope), blocked) if declared else ""
    book = _Book(doc, scope, sites, blocked)
    held = {item.path for item in labels if item.source == "declared"}
    rows = []                 # [문단, 선언인가, 신호, 후보 집합에 드는가]
    before = bool(title)
    for site in scope:
        if site.path == title:
            before = False
        if declared and (declared_tier(site) is not None
                         or site.para.style.key == "title"):
            rows.append([site, True, [], site.path in held])
            continue
        found = _signals(site, stat, book, blocked, _caption_shape)
        member = (not before
                  and not any(name in found for name in _AGAINST)
                  and (any(name in found for name in _ALONE)
                       or (any(name in found for name in _FORMAT)
                           and any(name in found for name in _WORDING))))
        rows.append([site, False, found, member])

    # ── D — 후보 집합 위에서 한 번 ──────────────────────────────────────
    tier: Dict[str, int] = {}
    members = [row for row in rows if row[3]]
    for site, own, _, _ in members:
        if own:
            got = declared_tier(site)
            tier[site.path] = got[0] if got is not None else _TOP
        else:
            tier[site.path] = inferred_tier(site)[0]
    extra: Dict[str, set] = {row[0].path: set() for row in members}

    # D2 — 같은 서식 서명 σ = (실효 크기, 전체 굵음, 앞 간격 서열)
    sigma = {}
    for site, _, _, _ in members:
        size = _stats.para_size(site.para)
        if size is None:
            size = stat.body_size
        sigma[site.path] = (size, _stats.para_bold(site.para),
                            stat.space_tier(_stats.space_before(site.para)))
    count = collections.Counter(sigma.values())
    for path, key in sigma.items():
        if count[key] >= 2:
            extra[path].add("D2")

    # D3 — 번호가 이어진다. 같은 깊이의 가장 가까운 앞 · 뒤 후보와 마지막
    # 마디가 1 차이(앞 마디 같음), 또는 바로 앞 후보가 자기 번호의 접두다
    ordered = sorted((row[0] for row in members),
                     key=lambda site: _order(site.path))
    numbers = []
    for site in ordered:
        found = _SEGMENT.match(site.text)
        numbers.append([int(x) for x in found.group(1).split(".")]
                       if found else None)

    def near(parts, others) -> bool:
        for other in others:
            if other is not None and len(other) == len(parts):
                return (other[:-1] == parts[:-1]
                        and abs(other[-1] - parts[-1]) == 1)
        return False

    for pos, site in enumerate(ordered):
        parts = numbers[pos]
        if parts is None:
            continue
        linked = (near(parts, reversed(numbers[:pos]))
                  or near(parts, numbers[pos + 1:]))
        if not linked and pos > 0:
            prev = numbers[pos - 1]
            linked = (prev is not None and len(prev) < len(parts)
                      and parts[:len(prev)] == prev)
        if linked:
            extra[site.path].add("D3")

    # D1 — 본문 흐름(본문 문단 · 중첩 아닌 표)에서 뒤에 눈금이 같거나 위인
    # 후보가 오기 전에 글자 있는 비후보 문단이나 표가 있다
    flow = sorted([(_order(site.path), site) for site in sites
                   if site.container == "body"]
                  + [(_order(one.path), one) for one in tsites
                     if not one.nested], key=lambda entry: entry[0])
    for pos, (_, item) in enumerate(flow):
        if not isinstance(item, Site) or item.path not in tier:
            continue
        for _, after in flow[pos + 1:]:
            if not isinstance(after, Site):
                extra[item.path].add("D1")
                break
            if after.path in tier:
                if tier[after.path] <= tier[item.path]:
                    break
                continue
            if after.text.strip():
                extra[item.path].add("D1")
                break

    out = []
    for site, own, found, member in rows:
        names = set(found) | extra.get(site.path, set())
        if own:
            level = CONFIRMED if member else ""
        elif member:
            level = (CONFIRMED if any(name in names for name in _RELATION)
                     else WEAK)
        else:
            level = ""
        out.append(Grade(path=site.path, grade=level, declared=own,
                         tier=tier.get(site.path),
                         signals=tuple(n for n in SIGNALS if n in names)))
    return tuple(out)
