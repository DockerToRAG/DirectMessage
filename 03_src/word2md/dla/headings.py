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
"""

from __future__ import annotations

import dataclasses
import re
from typing import Optional, Tuple

from . import stats as _stats
from .walk import Site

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
