# -*- coding: utf-8 -*-
"""제목 라벨. **라벨만 붙인다.** 승격과 번호 제거는 정규화 층의 일이다.

## 두 경로를 같은 척도에 올린다

수준을 선언에서 얻는 길과 추론하는 길이 있는데, 둘을 **같은 눈금(tier)** 으로
적고 마지막에 한 번만 정렬한다.

    outlineLvl   →  tier = 선언값
    w:name 'heading N'  →  tier = N - 1      (outlineLvl 눈금에 맞춤)
    w:name 'title'      →  tier = -1         (문서 제목은 절보다 위)
    번호 세그먼트 깊이 d  →  tier = d - 1      (`1.`→0, `1.1`→1)
    번호 없는 후보        →  tier = -1

    level = tier - min(tier) + 1

이 정렬 하나가 `Title` 기준점 문제를 없앤다. 실측: `L1_naive_spec` 은
`Title`(-1) · `Heading 1`(0) · `Heading 2`(1) · `Heading 3`(2) 를 써서
정렬 후 1·2·3·4 가 되고 정답지와 같다. `L1_spec02` 는 `outlineLvl`
0·1·2·3 을 써서 그대로 1·2·3·4 가 된다. **문서별 예외가 없다.**

눈금을 안 맞추면 어떻게 되는가: `heading 1` 을 tier 1 로 적으면 `outlineLvl`
0 과 같은 수준인데 숫자가 달라지고, 두 경로가 섞인 문서에서 계층이 어긋난다.

## 임계값이 없다

후보 선별의 관문은 전부 불리언이고, 길이만 양적인데 그것도 **그 문서의 본문
문단 중위길이**와 견준다 (`stats.median_len`). 상수가 없으므로 임계값 스윕으로
분리 불가능한 쌍을 만들 수 없다.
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
    # 풀어낸 표의 셀 안에서도 제목을 본다 (D-15 · B-01 재개)
    "in_table_unwrapped": ("sample body[1]", "sample body[5]"),
    # 번호 없는 추론 제목의 눈금 (D-16)
    "inferred_tier_번호없음": ("sample body[1]", "sample body[5]"),
}


@dataclasses.dataclass(frozen=True)
class Label:
    """문단 하나에 붙은 제목 라벨."""

    path: str
    level: int
    source: str        # declared | inferred
    evidence: str      # 수준을 준 경로의 이름
    text: str = ""


def declared_tier(site: Site) -> Optional[Tuple[int, str]]:
    """선언에서 오는 눈금. 없으면 `None`."""
    para = site.para
    if para.outline is not None:
        return para.outline, "문단outlineLvl"
    if para.style.outline is not None:
        return para.style.outline, "스타일outlineLvl"
    found = _HEADING_N.match(para.style.key)
    if found:
        return int(found.group(1)) - 1, "w:name"
    if para.style.key == "title":
        return _TOP, "Title"
    return None


def is_candidate(site: Site, stat: _stats.Stats, layout=()) -> bool:
    """추론 후보인가.

    **배제는 AND, 인정은 OR** 이다. 배제 관문은 전부 불리언이거나 문서 상대값
    (`median_len`) 이고, 인정 신호도 전부 불리언이거나 문서 내 서열이다.
    상수가 없다.

    인정 신호가 **다섯**인 이유는 **문서마다 살아 있는 신호가 다르기
    때문**이다. 실측:

        L1_spec02        keepNext 12건이 떠받친다. 간격은 전 문서가 None
        L1_naive_spec    keepNext·굵게·크기 **전부 0**. 간격 서열만 남는다
        L2_math_spec     keepNext 가 전부 떠받친다

    `L1_naive_spec` 은 서식을 깨진 `Heading N` 스타일에만 맡겨서 문단에
    직접 선언한 것이 하나도 없다. 신호를 하나로 줄이면 이 문서가 0 이 된다.

    **`첫 문단` 신호를 뺐다 (D-30).** 전에는 여섯째 신호로
    `site.path == first` 가 있었다. 다른 다섯은 문단이 **스스로 내는
    신호**인데 그것은 **자리**뿐이어서, 글자가 무엇이든 인정했다 —
    조건식 안에 반증할 조건이 없었다.

    관문을 붙여 남기는 길을 먼저 시험했다. 채택 기준을 측정 전에 적고
    (`05_external/D12_CRITERION.md`) 관문 7종을 쟀고 **일곱 모두
    미달**이다. 이 신호에 도달한 문단은 **정의상 스타일 선언이 없는
    문단**이므로(있으면 `declared_tier` 가 먼저 잡는다) 스타일로 가르려는
    관문이 작동하지 않는다.

    비용: 외부 70문서에서 제목 68개가 사라지고 그중 실문서 18건은
    **진짜 제목**이다. 우리 코퍼스 10문서는 **출력이 바뀌지 않는다** —
    이 신호 하나만으로 생긴 제목이 0건이었다.
    """
    para, text = site.para, site.text.strip()
    if not text:
        return False
    if para.numbering is not None:
        return False            # 워드 목록. 번호를 워드가 그린다
    if site.in_table and not any(site.path.startswith(p + ".")
                                 for p in layout):
        # **해체 대상 표의 셀은 본문 흐름이다.** 그 표는 표로 남지 않으므로
        # 셀 안의 제목이 판정 대상에서 빠지면 splice 뒤에 라벨 없는 제목이
        # 남는다 (`recursion_contract.md` §2-2).
        #
        # 데이터 표의 셀은 그대로 막는다 — 그 셀은 표의 칸이고 본문 흐름이
        # 아니다.
        #
        # 실측: 해체 대상 표의 셀 문단 17 개 중 후보 **2 개**, 오탐 0.
        # 굵게가 둘을 고르고 **아래의 길이 관문**이 긴 본문 셋(859·707·178 자,
        # 중위 36)을 막는다.
        return False
    if para.style.key in _OTHER_ROLES:
        return False            # 스타일이 다른 역할을 선언했다
    if stat.median_len and len(text) > stat.median_len:
        return False            # 본문보다 길면 제목이 아니다

    size = _stats.para_size(para)
    bigger = (size is not None and stat.body_size is not None
              and size > stat.body_size)
    return bool(
        para.style.keep_next                                    # 뒤 문단과 붙임
        or _stats.para_bold(para)                               # 전체가 굵음
        or bigger                                               # 본문보다 큼
        or stat.space_tier(_stats.space_before(para)) == 0      # 간격 최상위 서열
        or _SEGMENT.match(site.text))                           # 번호 세그먼트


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


def label(sites: Tuple[Site, ...], stat: _stats.Stats, *,
          declared: bool = True, inferred: bool = True,
          layout=(), blocked=()) -> Tuple[Label, ...]:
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
    """
    found = []
    for site in sites:
        if site.path in blocked:
            continue
        tier = declared_tier(site) if declared else None
        source = "declared"
        if tier is None:
            if not inferred or not is_candidate(site, stat, layout):
                continue
            tier, source = inferred_tier(site), "inferred"
        found.append((site, tier[0], tier[1], source))

    if not found:
        return ()
    base = min(tier for _, tier, _, _ in found)
    return tuple(Label(path=site.path, level=tier - base + 1, source=source,
                       evidence=evidence, text=site.text.strip())
                 for site, tier, evidence, source in found)
